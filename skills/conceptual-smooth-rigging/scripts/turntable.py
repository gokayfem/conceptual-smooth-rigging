"""Review selected objects in an unsaved Blender studio, in background mode.

blender -b --factory-startup --disable-autoexec File.blend --python-exit-code 1 -P turntable.py -- review --subject Rig --frames 1 68
Use --help after -- for other options. No blend save, download or installation.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector

GEOMETRY={'MESH','CURVE','SURFACE','FONT','META','CURVES','POINTCLOUD','VOLUME'}
VIEWS={'front':0,'three-quarter-left':45,'profile-left':90,'rear':180,
       'profile-right':-90,'three-quarter-right':-45}


def options():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path,help='New directory for PNG files and manifest.json')
    p.add_argument('--subject',action='append',default=[],help='Object including descendants. Repeat to add more.')
    p.add_argument('--collection',action='append',default=[],help='Include all objects in a named collection. Repeatable.')
    p.add_argument('--frames',nargs='+',type=float,default=[],help='Blender frames, including fractional frames')
    p.add_argument('--rest',action='store_true',help='Also render rest pose with relative shape keys muted, at the first selected frame')
    p.add_argument('--front',nargs=2,metavar=('X','Y'),type=float,help='Horizontal direction from subject towards front camera. Default 0 -1.')
    p.add_argument('--bone',help='Orient from this posed bone of a selected armature')
    p.add_argument('--armature',help='Resolve a duplicate bone name')
    p.add_argument('--axis',choices=['X','Y','Z','-X','-Y','-Z'],default='Y',help='Bone-local forward axis. Use --axis=-Z for a negative sign.')
    p.add_argument('--origin',nargs=3,type=float,help='World XYZ focus in Blender units. Default is centre of bounds.')
    p.add_argument('--bounds',nargs=6,type=float,metavar=('X0','Y0','Z0','X1','Y1','Z1'),
                   help='World box to frame. Replaces measured bounds, e.g. for close-ups.')
    p.add_argument('--height',type=float,help='Override vertical field of view at the focus plane in Blender units. Can crop.')
    p.add_argument('--elevation',type=float,default=4,help='Degrees above horizontal')
    p.add_argument('--margin',type=float,default=1.12,help='Framing scale above the minimum. Ignored with --height.')
    p.add_argument('--orbit',type=int,default=0,help='Number of images for a full frozen-pose orbit. No repeated endpoint.')
    p.add_argument('--start-angle',type=float,default=0,help='Initial angle around Z, in degrees, for orbit only')
    p.add_argument('--angles',nargs='+',type=float,help='Replace named views with these angles around Z')
    p.add_argument('--floor',type=float,help='Fixed world Z in Blender units. Defaults to bottom of subject bounds.')
    p.add_argument('--no-floor',action='store_true')
    p.add_argument('--look',choices=['neutral','jade'],default='neutral',help='Studio palette')
    p.add_argument('--size',nargs=2,type=int,metavar=('WIDTH','HEIGHT'),default=[1200,1200])
    p.add_argument('--lens',type=float,default=65,help='Focal length in mm for a 36 mm sensor')
    p.add_argument('--ortho',action='store_true',help='Use parallel projection')
    p.add_argument('--samples',type=int,default=16)
    p.add_argument('--device',choices=['CPU','METAL','CUDA','OPTIX','HIP','ONEAPI'],default='CPU')
    p.add_argument('--limit',type=int,default=500,help='Maximum number of images allowed. Check disk and runtime first.')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if not bpy.app.background or not bpy.data.filepath:
        p.error('Open a saved file in a fresh background Blender session.')
    if a.out.exists() or not (a.subject or a.collection):
        p.error('Provide a new directory and at least one subject or collection.')
    if not (a.rest or a.frames):p.error('Supply --rest, --frames or both.')
    if a.bone and a.front:p.error('Choose either --bone or --front.')
    if a.armature and not a.bone:p.error('--armature needs --bone.')
    if a.orbit and a.angles:p.error('Choose --orbit or --angles.')
    if a.orbit<0 or a.samples<1 or min(a.size)<4 or max(a.size)>16384 or a.lens<1:
        p.error('Invalid sample count, dimensions, orbit length or lens.')
    if a.margin<1 or abs(a.elevation)>=90 or (a.height is not None and a.height<=0):
        p.error('Use a positive height, margin >= 1 and an elevation between -90 and +90 degrees.')
    if a.bounds and any(i>=j for i,j in zip(a.bounds[:3],a.bounds[3:])):
        p.error('Bounds must have positive size along all axes.')
    for k,v in vars(a).items():
        for n in v if isinstance(v,list) else [v]:
            if isinstance(n,float) and not math.isfinite(n):p.error('Invalid number for '+k)
    if (a.orbit or len(a.angles or VIEWS))*(len(a.frames)+a.rest)>a.limit:
        p.error('Image count exceeds --limit.')
    return a


def device(sc,name):
    if name=='CPU':return 'CPU'
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type=name
    pref.refresh_devices()
    chosen=None
    for d in pref.devices:
        d.use=d.type==name and not chosen
        if d.use:chosen=d.name
    if not chosen:raise ValueError('No local '+name+' device available.')
    sc.cycles.device='GPU'
    return chosen


def isolate(sc,src,args):
    keep=set()
    for key in args.subject:
        obj=src.objects[key]
        keep.update([obj,*obj.children_recursive])
    for key in args.collection:
        keep.update(bpy.data.collections[key].all_objects)
    keep={o for o in keep if o.type not in {'CAMERA','LIGHT','LIGHT_PROBE','SPEAKER'}}
    for o in sorted(keep,key=lambda v:v.name):
        sc.collection.objects.link(o)
    if not any(o.type in GEOMETRY or o.instance_type=='COLLECTION' for o in keep):
        raise ValueError('Include the renderable objects explicitly.')
    return keep


def point_cloud(graph,chosen):
    """Measure visible meshes in world space and bounds of other geometry."""
    groups=[]
    for inst in graph.object_instances:
        obj=inst.object
        if obj.type not in GEOMETRY or obj.hide_render:continue
        root=inst.parent if inst.is_instance else obj
        if not root or root.original not in chosen:continue
        mat=np.array(inst.matrix_world)
        if obj.type=='MESH' and 0<len(obj.data.vertices)<=350000:
            v=np.empty((len(obj.data.vertices),3),'f')
            obj.data.vertices.foreach_get('co',v.ravel())
        else:
            v=np.array(obj.bound_box)
            if np.all(v==-1):continue
        groups.append(v@mat[:3,:3].T+mat[:3,3])
    if not groups:raise ValueError('Cannot measure the subject. Supply explicit --bounds.')
    return np.vstack(groups)


def rotate(angle):
    return Vector((math.cos(angle),math.sin(angle),0))


def direction(graph,chosen,args):
    xy=args.front or [0,-1]
    if args.bone:
        rigs=[r for r in chosen if r.type=='ARMATURE' and args.bone in r.data.bones
              and (not args.armature or args.armature==r.name)]
        if len(rigs)!=1:raise ValueError('Expected one selected armature with bone '+args.bone)
        r=rigs[0].evaluated_get(graph)
        mat=r.matrix_world@r.pose.bones[args.bone].matrix
        axis=mat.to_3x3().col['XYZ'.index(args.axis[-1])].normalized()
        if args.axis[0]=='-':axis.negate()
        xy=axis[:2]
    if math.hypot(*xy)<.00001:
        raise ValueError('Front direction has no reliable XY projection. Try another bone axis.')
    return math.atan2(xy[1],xy[0])


def framing(points,args,cam):
    lo,hi=points.min(0),points.max(0)
    span=float(np.linalg.norm(hi-lo))
    if span<1e-6:raise ValueError('Subject has zero extent.')
    target=np.array(args.origin) if args.origin else (lo+hi)*.5
    ray=points-target
    radius=np.hypot(ray[:,0],ray[:,1]);z=ray[:,2]
    cp,sp=np.cos(np.deg2rad(args.elevation)),np.sin(np.deg2rad(args.elevation))
    aspect=args.size[0]/args.size[1]
    hx=args.margin*args.lens/18
    hy=hx*aspect
    if args.ortho:
        # Largest projected radius over every azimuth.
        half=max(radius.max(),(radius*abs(sp)+abs(z*cp)).max()*aspect)
        cam.data.type='ORTHO'
        cam.data.ortho_scale=args.height*aspect if args.height else 2*args.margin*half
        distance=float(np.linalg.norm(ray,axis=1).max()+span*2.5)
    else:
        # Horizontal and vertical frustum inequalities, maximized over a full
        # revolution. A fixed distance per pose avoids camera pumping.
        wide=radius*math.hypot(cp,hx)+z*sp
        tall=[radius*abs(cp-sign*hy*sp)+z*(sp+sign*hy*cp) for sign in [-1,1]]
        distance=float(max(np.max(wide),np.max(tall)))
        if args.height:distance=args.height*aspect*args.lens/36
    cam.data.clip_start=max(.00001,span*.0003)
    cam.data.clip_end=max(distance+span*120,1.)
    return lo,hi,Vector(target),distance


def aim(obj,loc,target):
    obj.location=loc
    obj.rotation_euler=(target-loc).to_track_quat('-Z','Y').to_euler()


def studio(sc,args,lo,hi,angle):
    jade=args.look=='jade'
    origin=Vector((lo+hi)*.5)
    scale=float(max(hi-lo))
    bg=(.007,.030,.032) if jade else (.098,.098,.098)
    world=bpy.data.worlds.new('Review backdrop');world.use_nodes=True
    world.node_tree.nodes.get('Background').inputs['Color'].default_value=(*bg,1)
    sc.world=world
    added=[]
    def create(name,data):
        obj=bpy.data.objects.new(name,data)
        sc.collection.objects.link(obj);added.append(obj)
        return obj
    def light(name,az,z,power,size,color,stretch):
        area=bpy.data.lights.new('Review '+name,'AREA')
        area.energy=power*scale*scale
        area.shape='RECTANGLE'
        area.size=scale*size;area.size_y=scale*size*stretch
        area.color=color if jade else (1,1,1)
        loc=origin+scale*(rotate(angle+math.radians(az))*1.28+Vector((0,0,z)))
        aim(create(area.name,area),loc,origin)
    light('key',-42,1.03,52,.90,(1,.83,.68),1.08)
    light('fill',41,.31,19,1.13,(.79,.87,1),.86)
    light('edge',119,.58,57,.43,(.68,.88,1),2.75)
    light('back',-148,.67,39,.65,(1,.80,.61),1.72)
    if not args.no_floor:
        plane=bpy.data.meshes.new('Studio floor')
        n=scale*60
        plane.from_pydata([(-n,-n,0),(n,-n,0),(n,n,0),(-n,n,0)],[],[(0,1,2,3)])
        create(plane.name,plane).location=(origin.x,origin.y,lo[2] if args.floor is None else args.floor)
        m=bpy.data.materials.new('Studio reflection');m.use_nodes=True
        nt=m.node_tree;link=nt.links.new
        bsdf=nt.nodes.get('Principled BSDF')
        bsdf.inputs['Base Color'].default_value=(.024,.055,.056,1) if jade else (.14,.14,.14,1)
        bsdf.inputs['Roughness'].default_value=.17 if jade else .55
        bsdf.inputs['Specular IOR Level'].default_value=.11
        # Blend a distant floor into the same colour as the cyclorama.
        coord=nt.nodes.new('ShaderNodeTexCoord')
        length=nt.nodes.new('ShaderNodeVectorMath');length.operation='LENGTH'
        link(coord.outputs['Object'],length.inputs[0])
        fade=nt.nodes.new('ShaderNodeMapRange');fade.interpolation_type='SMOOTHERSTEP'
        fade.inputs[1].default_value=scale*.53
        fade.inputs[2].default_value=scale*2.13
        link(length.outputs['Value'],fade.inputs[0])
        wall=nt.nodes.new('ShaderNodeEmission');wall.inputs[0].default_value=(*bg,1)
        diffuse=nt.nodes.new('ShaderNodeBsdfDiffuse')
        diffuse.inputs[0].default_value=bsdf.inputs['Base Color'].default_value
        damp=nt.nodes.new('ShaderNodeMixShader');damp.inputs[0].default_value=.095
        link(diffuse.outputs[0],damp.inputs[1]);link(bsdf.outputs[0],damp.inputs[2])
        blend=nt.nodes.new('ShaderNodeMixShader')
        link(fade.outputs[0],blend.inputs[0]);link(damp.outputs[0],blend.inputs[1]);link(wall.outputs[0],blend.inputs[2])
        link(blend.outputs[0],nt.nodes.get('Material Output').inputs[0])
        plane.materials.append(m)
    return added


def sha256(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()


def render(args):
    src=bpy.context.scene
    sc=bpy.data.scenes.new('Temporary studio')
    sc.render.engine='CYCLES'
    sc.render.fps=src.render.fps;sc.render.fps_base=src.render.fps_base
    sc.render.resolution_x,sc.render.resolution_y=args.size
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.compression=15
    sc.render.use_motion_blur=False
    sc.render.use_persistent_data=True
    sc.render.use_sequencer=False;sc.render.use_compositing=False
    sc.view_settings.view_transform='AgX'
    sc.cycles.samples=args.samples;sc.cycles.use_denoising=True
    sc.cycles.max_bounces=5;sc.cycles.sample_clamp_indirect=3.2
    chosen=isolate(sc,src,args)
    bpy.context.window.scene=sc
    cam=bpy.data.objects.new('Review camera',bpy.data.cameras.new('Review camera'))
    cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36;cam.data.lens=args.lens
    sc.collection.objects.link(cam);sc.camera=cam
    angles=VIEWS
    if args.orbit:
        angles={f'orbit_{i:04d}':args.start_angle+360*i/args.orbit for i in range(args.orbit)}
    elif args.angles:
        angles={f'angle_{i:04d}':u for i,u in enumerate(args.angles)}
    poses=[(f'f{i:03d}',v) for i,v in enumerate(args.frames)]
    if args.rest:poses.append(('rest',args.frames[0] if args.frames else src.frame_start))
    summary=dict(blender=bpy.app.version_string,scene=src.name,sha256=sha256(bpy.data.filepath),
                 subject_objects=sorted(o.name for o in chosen),device=device(sc,args.device),
                 angles_degrees=angles,poses={},settings={k:v for k,v in vars(args).items() if k!='out'})
    folder=args.out.resolve()
    folder.mkdir(parents=True)
    for tag,frame in poses:
        if tag=='rest':
            for o in chosen:
                if o.type=='ARMATURE':o.data.pose_position='REST'
                keys=getattr(o.data,'shape_keys',None)
                if keys:
                    if keys.use_relative:
                        for key in list(keys.key_blocks)[1:]:key.mute=True
                    else:
                        raise ValueError('Absolute shape keys need a user-prepared neutral frame.')
        sc.frame_set(math.floor(frame),subframe=frame%1)
        graph=bpy.context.evaluated_depsgraph_get()
        phi=direction(graph,chosen,args)
        pts=(np.array(np.meshgrid(*zip(args.bounds[:3],args.bounds[3:]))).reshape(3,-1).T
             if args.bounds else point_cloud(graph,chosen))
        lo,hi,focus,dist=framing(pts,args,cam)
        group=studio(sc,args,lo,hi,phi)
        pitch=math.radians(args.elevation)
        entry=dict(frame=frame,focus=list(focus),low=lo.tolist(),high=hi.tolist(),
                   front=list(rotate(phi)),distance=dist,images=[])
        summary['poses'][tag]=entry
        for name,angle in angles.items():
            xy=rotate(phi+math.radians(angle))
            aim(cam,focus+dist*(xy*math.cos(pitch)+Vector((0,0,math.sin(pitch)))),focus)
            name=tag+'_'+name+'.png'
            sc.render.filepath=str(folder/name)
            result=bpy.ops.render.render(scene=sc.name,write_still=True)
            if 'FINISHED' not in result or not (folder/name).is_file():
                raise RuntimeError('Could not render '+name)
            entry['images'].append(name)
        for o in group:bpy.data.objects.remove(o,do_unlink=True)
    with (folder/'manifest.json').open('x',encoding='utf8') as f:
        json.dump(summary,f,indent=2,allow_nan=False)
    print('Review complete in '+str(folder),flush=True)


if __name__=='__main__':render(options())
