"""Scan a pair's swing, twist, axis ambiguity and half-turn crossings in Blender."""
import argparse,sys,math,json,numpy as np,bpy
from mathutils import Vector
def run(args):
 arm=bpy.data.objects[args.rig];sc=bpy.context.scene
 if args.last<args.first or args.step<=0:raise ValueError("Range must increase")
 parent,child=map(arm.data.bones.get,[args.anchor,args.moving])
 if not child or not parent:raise ValueError("No such deform bone")
 end=arm.data.bones[args.endpoint].head_local if args.endpoint else child.tail_local
 axis=(end-child.head_local)
 if axis.length<1e-8:raise ValueError("Degenerate limb axis")
 axis.normalize()
 previous=sc.frame_current,sc.frame_subframe
 stamps=[];turns=[];swings=[];bad=[]
 try:
  for f in np.arange(args.first,args.last+1e-7,args.step):
   sc.frame_set(int(math.floor(f)),subframe=f%1.)
   def skin(b):
    M=(arm.pose.bones[b.name].matrix@b.matrix_local.inverted()).to_3x3()
    a=np.array(M)
    if np.max(abs(a.T@a-np.eye(3)))>2.e-4 or np.linalg.det(a)<0:raise ValueError('Rigid positively oriented bones required')
    return M
   Q=skin(parent).transposed()@skin(child)
   s=math.degrees(math.acos(np.clip(axis.dot(Q@axis),-1.,1.)))
   q=Q.to_quaternion();a=q.w;b=Vector(q[1:]).dot(axis)
   if a*a+b*b<1e-8:bad.append(float(f))
   turns.append(math.atan2(2*a*b,a*a-b*b))
   stamps.append(float(f));swings.append(s)
 finally:sc.frame_set(previous[0],subframe=previous[1])
 wrap=np.where(abs(np.diff(turns))>np.pi)[0]
 unwrapped=np.degrees(np.unwrap(turns));d=np.degrees(turns)
 return dict(anchor=args.anchor,moving=args.moving,endpoint=args.endpoint,samples=len(stamps),
  swing_range_deg=[min(swings),max(swings)],twist_range_deg=[d.min(),d.max()],
  continuous_twist_change_deg=float(unwrapped[-1]-unwrapped[0]) if not bad else None,
  branch_intervals=[[stamps[i],stamps[i+1]]for i in wrap],
  singular_axis_samples=bad,guard_active=[k for k,t,s in zip(stamps,d,swings) if abs(t)>150 or s>150],
  note='Unwrapping assumes changes smaller than 180 degrees per sample. A branch crossing alone does not establish an unwanted spin. Check the physical motion and contact state.')
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('rig','anchor','moving','json'):p.add_argument('--'+k,required=True)
 p.add_argument('--endpoint');p.add_argument('--first',type=float,required=True);p.add_argument('--last',type=float,required=True);p.add_argument('--step',type=float,default=1.)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 result=run(a)
 with open(a.json,'x')as o:json.dump(result,o,indent=2,allow_nan=False)
 print('branch intervals',result['branch_intervals'])
