#!/usr/bin/env python3
"""Audit a rigid runner gliding, rolling or pivoting on a plane.
See ../references/gliding.md. Requires sibling measure_motion.py.
"""
import argparse
import json
import math
from pathlib import Path
import sys

if __package__:
    from . import measure_motion as mm
else:
    import measure_motion as mm


WORLD = ((0,0,0),(1,0,0,0))
STATES = ('glide','pivot','brake','plant','free','scrape')


def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def mean(a):
    return tuple(math.fsum(c)/len(a) for c in zip(*a))


def xy(v):
    return math.hypot(*v[:2])


def basis(q):
    w,x,y,z = q
    return ((1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)),
            (2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)),
            (2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)))


class Pose:
    """Map material points directly into support coordinates."""
    def __init__(self,item,loc,support,pts,tie):
        p = mm.vector(item['p'],loc+'.p')
        q = mm.unit(item['q'],loc+'.q')
        self.p = mm.local_position(p,support)
        cols = basis(q)
        self.m = [tuple(dot(ax,col) for col in cols) for ax in basis(support[1])]
        # Blade plane (runner XZ) intersected with support XY.
        x,y = self.m[0][1],self.m[1][1]
        r = math.hypot(x,y)
        self.heading = (y/r,-x/r) if r>1e-9 else None
        a,b,c = self.m[2]
        zs = [a*x+b*y+c*z for x,y,z in pts]
        low = min(zs)
        self.h = self.p[2]+low
        self.tied = [p for p,z in zip(pts,zs) if z-low<=tie]
        self.c = mean(self.tied)
        self.locus = self.at(self.c)

    def at(self,v):
        return tuple(o+dot(ax,v) for o,ax in zip(self.p,self.m))


def step(a,b):
    """Exact displacement decomposition, approximate velocity on sampled traces."""
    midpoint = mean((a.c,b.c))
    material = sub(b.at(midpoint),a.at(midpoint))
    total = sub(b.locus,a.locus)
    candidates = [sub(b.at(v),a.at(v)) for v in set(a.tied+b.tied)]
    u,v = a.heading,b.heading
    heading = None
    yaw = None
    if u is not None and v is not None:
        m = mean((u,v))
        if xy(m)>1e-9:
            heading = (m[0]/xy(m),m[1]/xy(m))
            yaw = math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0],dot(u,v)))
    def across(p):
        return -heading[1]*p[0]+heading[0]*p[1]
    return dict(material_xy_m=material[:2], locus_xy_m=total[:2],
                migration_xy_m=sub(total,material)[:2],
                along_m=dot(heading,material[:2]) if heading else None,
                across_m=across(material) if heading else None,
                yaw_deg=yaw, origin_m=xy(sub(b.p,a.p)),
                candidate_cross_m=max(abs(across(p)) for p in candidates) if heading else None,
                candidate_travel_m=max(xy(p) for p in candidates))


def segment(poses,first,fps,state,detail):
    heights = [p.h for p in poses]
    out = dict(height_min_m=min(heights), height_max_m=max(heights),
               height_abs_m=mm.stats(list(map(abs,heights)),first),
               min_height_frame=first+heights.index(min(heights)),
               max_candidates=max(len(p.tied) for p in poses),
               lowest_local_x_range_m=[min(p.c[0] for p in poses),max(p.c[0] for p in poses)],
               motion=None)
    if detail:
        out['samples'] = [dict(frame=f,height_m=p.h,local_m=p.c,
                               locus_m=p.locus,candidates=len(p.tied),heading_xy=p.heading)
                          for f,p in enumerate(poses,first)]
    if len(poses)<2 or state=='free':
        return out
    steps = [step(a,b) for a,b in zip(poses,poses[1:])]
    if detail:
        for sample,interval in zip(out['samples'][1:],steps):
            sample['previous_step'] = interval

    def speed(values):
        return mm.stats([abs(v)*fps for v in values],first+1)

    def travel(key):
        return math.fsum(xy(s[key]) for s in steps)

    length = [xy(s['material_xy_m']) for s in steps]
    missing = [f for f,s in enumerate(steps,first+1) if s['along_m'] is None]
    result = dict(unresolved_heading_frames=missing, material_path_m=sum(length),
                  material_speed_m_s=speed(length), first_material_speed_m_s=length[0]*fps,
                  last_material_speed_m_s=length[-1]*fps,
                  locus_path_m=travel('locus_xy_m'), migration_path_m=travel('migration_xy_m'),
                  origin_path_m=sum(s['origin_m'] for s in steps),
                  candidate_speed_m_s=speed([s['candidate_travel_m'] for s in steps]),
                  direction=None)
    if not missing:
        along = [s['along_m'] for s in steps]
        cross = [s['across_m'] for s in steps]
        yaw = [s['yaw_deg'] for s in steps]
        result['direction'] = dict(along_signed_m=sum(along),along_abs_m=sum(map(abs,along)),
                                   cross_signed_m=sum(cross),cross_abs_m=sum(map(abs,cross)),
                                   cross_speed_m_s=speed(cross),
                                   candidate_cross_speed_m_s=speed([s['candidate_cross_m'] for s in steps]),
                                   yaw_signed_deg=sum(yaw),yaw_abs_deg=sum(map(abs,yaw)),
                                   yaw_speed_deg_s=speed(yaw))
    if state in ('pivot','plant'):
        anchor = poses[0].c
        track = [p.at(anchor) for p in poses]
        result['fixed_anchor'] = dict(local_m=anchor, **mm.contact(track,first))
        result['locus_excursion_m'] = mm.stats([xy(sub(p.locus,track[0])) for p in poses],first)
    out['motion'] = result
    return out


def audit(trace,detail=False):
    """Read an in-memory JSON trace without mutating it. Return measurements."""
    mm.fields(trace,['fps','vertices','samples'],['source','supports','tie_m'],'trace')
    fps = mm.number(trace['fps'],'fps')
    tie = mm.number(trace.get('tie_m',1e-9),'tie_m')
    if fps<=0 or tie<0:
        raise ValueError('fps must be positive and tie_m nonnegative.')
    source = mm.label(trace['source'],'source') if 'source' in trace else None
    geometry = {}
    for name,v,key in mm.items(trace['vertices'],'vertices'):
        if not isinstance(v,list) or not v:
            raise ValueError(key+' needs a nonempty vertex array.')
        geometry[name] = list(dict.fromkeys(mm.vector(list(p) if isinstance(p,tuple) else p,key)
                                            for p in v))
    fixed = mm.support_poses(trace.get('supports',{}),'supports')
    frames = trace['samples']
    if not isinstance(frames,list) or not frames:
        raise ValueError('samples must be a nonempty array.')
    report = dict(source=source,fps=fps,tie_m=tie,segments=[],transitions=[],breaks=[])
    active = {}

    def finish(name):
        idx,f,surface,state,rows = active.pop(name)
        report['segments'].append(dict(start_index=idx,runner=name,first_frame=f,
                                       last_frame=f+len(rows)-1,support=surface,state=state,
                                       **segment(rows,f,fps,state,detail)))

    last = None
    for i,row in enumerate(frames):
        loc = f'samples[{i}]'
        mm.fields(row,['frame','runners'],['reset','supports'],loc)
        f = row['frame']
        reset = row.get('reset',False)
        if type(f)!=int or type(reset)!=bool:
            raise ValueError(loc+' requires an integer frame and boolean reset.')
        if last is not None and (f!=last+1 or reset):
            if f<=last and not reset:
                raise ValueError(loc+' decreases or repeats a frame without reset.')
            report['breaks'].append(dict(index=i,frame=f,reason='reset' if reset else 'gap'))
            for name in list(active):
                finish(name)
        last = f
        supports = mm.support_poses(row.get('supports',{}),loc+'.supports')
        if fixed.keys() & supports.keys():
            raise ValueError(loc+' redefines a fixed support.')
        supports.update(fixed)
        supports[None] = WORLD
        for name,item,key in mm.items(row['runners'],loc+'.runners'):
            if name not in geometry:
                raise ValueError(key+' has no runner vertices.')
            mm.fields(item,['p','q','state'],['support'],key)
            state = item['state']
            if state not in STATES:
                raise ValueError(key+' requires state in '+', '.join(STATES))
            sf = mm.label(item['support'],key+'.support') if 'support' in item else None
            if sf not in supports:
                raise ValueError(key+' has no current support pose.')
            p = Pose(item,key,supports[sf],geometry[name],tie)
            if name in active and active[name][2:4]!=(sf,state):
                _,_,prev_sf,prev_state,previous = active[name]
                delta = step(previous[-1],p) if prev_sf==sf else None
                report['transitions'].append(dict(index=i,runner=name,frame=f,from_state=prev_state,
                                                  to_state=state,from_support=prev_sf,to_support=sf,
                                                  step=delta))
                finish(name)
            active.setdefault(name,(i,f,sf,state,[]))[-1].append(p)
        for name in list(active):
            if name not in row['runners']:
                finish(name)
    for name in list(active):
        finish(name)
    if not report['segments']:
        raise ValueError('No runner poses to measure.')
    report['segments'].sort(key=lambda r:(r['start_index'],r['runner']))
    return report


def self_test():
    identity = [1,0,0,0]

    def trace(states,xyz,q=None,v=None):
        return {'fps':10,'vertices':{'S':v or [[0,0,0]]},
                'samples':[{'frame':i,'runners':{'S':dict(p=p,state=state,
                             q=q[i] if q else identity)}} for i,(p,state) in enumerate(zip(xyz,states))]}

    def check(cond,name):
        if not cond:
            raise ValueError('Self-test failed for '+name)

    def motion(data):
        return audit(data)['segments'][0]['motion']

    rows = trace(['glide']*3,[[0,0,0],[1,.02,0],[2,0,-.01]])
    summary = audit(rows,True)['segments'][0]
    d = summary['motion']['direction']
    check(summary['height_min_m']==-.01 and d['along_abs_m']==2 and
          d['cross_signed_m']==0 and d['cross_abs_m']==.04,'out-and-back slide')

    # Tilt, turn and translate the deck while gliding backward on it.
    q = [identity,[.5,.5,.5,.5],[-1,0,0,0]]
    rows = trace(['glide']*3,[[1,0,0],[0,.9,1],[.8,0,2]],q)
    for i,s in enumerate(rows['samples']):
        s['runners']['S']['support']='deck'
        s['supports']={'deck':{'p':[0,0,i],'q':q[i]}}
    d = motion(rows)['direction']
    check(d['cross_abs_m']<1e-12 and abs(d['along_signed_m']+.2)<1e-12,'moving deck')
    rows['samples'][1]['runners']['S']['p']=[1,0,0]
    check(motion(rows)['direction']['cross_abs_m']>1,'world lock on moving deck')

    # Pitch about the tangent point on a circular rocker. Arc lengths shrink
    # into finite chords, leaving a small third-order discretization residual.
    tilt = [-.025,0,.025]
    q = [[math.cos(t/2),0,math.sin(t/2),0] for t in tilt]
    v = [[math.sin(t),0,-math.cos(t)] for t in tilt]
    rows = trace(['glide']*3,[[t,0,1] for t in tilt],q,v)
    r = motion(rows)
    check(r['material_path_m']<6e-6 and r['migration_path_m']>.04999,'rolling contact')
    for s in rows['samples']:
        s['runners']['S']['p'][0]=0
    check(motion(rows)['material_path_m']>.04999,'rocker with locked origin')

    # Spin around a selected pick. Moving the pin is a negative control.
    ang = [i*.18 for i in range(41)]
    q = [[math.cos(t/2),0,0,math.sin(t/2)] for t in ang]
    rows = trace(['pivot']*len(ang),[[-.2*math.cos(t),-.2*math.sin(t),0] for t in ang],
                 q,[[.2,0,0]])
    r = motion(rows)
    check(r['origin_path_m']>1 and r['fixed_anchor']['slip_m']<1e-12 and
          r['direction']['yaw_signed_deg']>360,'pivot')
    rows['samples'][8]['runners']['S']['p'][1]+=.1
    check(motion(rows)['fixed_anchor']['slip_m']>.19,'wandering pin')

    rows = trace(['brake']*3+['plant','free'],[[0,i,0] for i in [0,.1,.12,.12,.12]])
    r = motion(rows)
    check(r['direction']['cross_abs_m']==.12 and
          r['first_material_speed_m_s']>r['last_material_speed_m_s'],'braking')
    rows['samples'].extend([dict(frame=1,reset=True,runners={}),dict(frame=6,runners={})])
    m = audit(rows)
    check(len(m['transitions'])==2 and len(m['breaks'])==2 and
          m['segments'][1]['motion'] is None,'boundaries')
    print('Gliding self-test passed.')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('input',nargs='?',type=Path,help='UTF-8 JSON trace')
    cli.add_argument('-o','--output',type=Path,help='New JSON report. Defaults to stdout.')
    cli.add_argument('--detail',action='store_true',help='Include sample and interval measurements')
    cli.add_argument('--self-test',action='store_true')
    args = cli.parse_args()
    if args.self_test:
        if args.input or args.output or args.detail:
            cli.error('--self-test takes no other arguments.')
        self_test()
        return
    if not args.input:
        cli.error('Provide an input path or use --self-test.')
    try:
        with args.input.open(encoding='utf-8-sig') as src:
            data = json.load(src,object_pairs_hook=mm.unique_fields)
        result = json.dumps(audit(data,args.detail),indent=2,allow_nan=False)+'\n'
        if args.output:
            with args.output.open('x',encoding='utf-8') as dst:
                dst.write(result)
        else:
            sys.stdout.write(result)
    except (ValueError,OSError,OverflowError,RecursionError) as exc:
        cli.exit(2,f'{cli.prog} failed. {exc}\n')


if __name__=='__main__':
    main()
