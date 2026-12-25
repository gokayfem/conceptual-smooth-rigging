"""Check a skinned pad on a moving handhold, entirely in memory.

Run from the skill directory
    blender --factory-startup -b --python-exit-code 1 -P scripts/contact_lab.py

The wrist target is a support-local point one pad thickness above the
contact plane. A two-bone IK chain reaches the wrist. A separate hand
bone matches the support rotation. Keep the elbow bent, the support within
reach and all scales at one. A larger motion may need an explicit pole.
"""
import json
import math
import sys
from pathlib import Path

import bpy


def lab(scene, extract, audit):
    def make(name, data=None):
        ob = bpy.data.objects.new(name, data)
        scene.collection.objects.link(ob)
        return ob

    def block(name, x, y, low, high):
        data = bpy.data.meshes.new(name)
        data.from_pydata(
            [(i*x,j*y,z) for z in (low,high) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
            [], [(0,2,1),(0,3,2),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        return make(name, data)

    scene.render.fps = 60
    scene.frame_start, scene.frame_end = 1, 61
    scene.unit_settings.scale_length = 1.
    pad_height = .038
    support = block('Handhold', .244, .19, -.04, 0.)
    for i in range(0,61,5):
        t = i / 60
        sweep = math.sin(2*math.pi*t)
        support.location = (.384+.044*sweep, .081*t, .28+.026*sweep)
        support.rotation_euler = (0., .20*sweep, .91*t)
        for channel in ('location','rotation_euler'):
            support.keyframe_insert(data_path=channel,frame=i+1)

    grip = make('Wrist anchor')
    grip.parent = support
    grip.location = (.074,0.,pad_height)
    scene.frame_set(1)
    # The negative control starts at the same world pose but stays there.
    fixed = make('World lock')
    fixed.matrix_world = grip.matrix_world.copy()
    wrist = tuple(grip.matrix_world.translation)

    rig = make('Arm',bpy.data.armatures.new('Arm'))
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    points = [(0.,0.,.6),(.278,-.19,.54),wrist,(wrist[0],wrist[1]+.08,wrist[2])]
    parent = None
    for name, a, b in zip(('Upper','Lower','Hand'),points,points[1:]):
        bone = rig.data.edit_bones.new(name)
        bone.head, bone.tail = a,b
        if parent:
            bone.parent = parent
            bone.use_connect = True
        parent = bone
    bpy.ops.object.mode_set(mode='OBJECT')

    ik = rig.pose.bones['Lower'].constraints.new('IK')
    ik.chain_count = 2
    ik.use_tail = True
    ik.use_stretch = False
    ik.iterations = 128
    floor_rotation = rig.pose.bones['Hand'].constraints.new('COPY_ROTATION')
    floor_rotation.owner_space = floor_rotation.target_space = 'WORLD'

    # In this rest pose the hand axes match the anchor axes. A different
    # hand rest orientation needs a constant local rotation on the anchor.
    pad = block('Palm', .034, .043, -pad_height, 0.)
    pad.parent = rig
    pad.location = wrist
    pad.vertex_groups.new(name='Hand').add(list(range(8)),1.,'REPLACE')
    pad.modifiers.new('Skin','ARMATURE').object = rig

    # Probe a material point halfway along the diagonal of the bottom
    # triangle, plus an outer corner sensitive to a rotating contact.
    probes = {'center': {'object':pad.name, 'face':0, 'barycentric':[.5,.5,0.]},
              'corner': {'object':pad.name, 'vertex':1}}
    config = {
        'substeps':2, 'supports':{'hold':{'object':support.name}},
        'contacts':[dict(id=k,point=v,support='hold',frames=[1,62]) for k,v in probes.items()],
        'source':'Evaluated palm surface on the handhold plane',
    }
    results = {}
    for name, target in [('support_lock',grip),('world_lock',fixed)]:
        ik.target = floor_rotation.target = target
        bpy.context.view_layer.update()
        report = audit(extract(config))
        pairs = report['contacts']
        if len(pairs)!=len(probes) or any(p['samples']!=121 for p in pairs):
            raise RuntimeError('Incomplete contact samples.')
        results[name] = {p['point']:{
            'net_drift_mm':1000*p['net_drift_m'],
            'slip_mm':1000*p['slip_m'],
            'max_excursion_mm':1000*p['excursion_m']['max'],
            'max_normal_error_mm':1000*p['normal_abs_m']['max'],
        } for p in pairs}
    print(json.dumps(results,indent=2,allow_nan=False))
    # Regression bounds for this reachable, rigid metre-scale example only.
    for point in probes:
        good = results['support_lock'][point]
        bad = results['world_lock'][point]
        if good['max_excursion_mm']>.1 or good['max_normal_error_mm']>.1 or good['slip_mm']>2.:
            raise RuntimeError('The support-local anchor lost contact.')
        if bad['slip_mm']<50. or bad['max_normal_error_mm']<1.:
            raise RuntimeError('The deliberate world-lock error was not detected.')
    print('Contact lab passed.')


def main():
    if (not bpy.app.background or not bpy.app.factory_startup
            or bpy.data.filepath or bpy.data.is_dirty):
        raise RuntimeError('Start background Blender with --factory-startup and no scene file.')
    sys.dont_write_bytecode = True
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from sample_blender import extract
    from measure_motion import audit
    win = bpy.context.window
    prev = win.scene
    scene = bpy.data.scenes.new('Contact lab')
    try:
        win.scene = scene
        lab(scene,extract,audit)
    finally:
        win.scene = prev
        bpy.data.scenes.remove(scene)


if __name__ == '__main__':
    main()
