#!/usr/bin/env python3
"""Measure sampled contact, flight and rotation traces. See ../references/motion-data.md."""
import argparse
import json
import math
from pathlib import Path
import sys


def fields(obj, required, optional, loc):
    if not isinstance(obj, dict):
        raise ValueError(loc + ' must be an object.')
    missing = set(required) - obj.keys()
    extra = obj.keys() - set(required) - set(optional)
    if missing:
        raise ValueError(f'{loc} is missing {sorted(missing)}.')
    if extra:
        raise ValueError(f'{loc} has unexpected fields {sorted(extra)}.')


def label(s, loc):
    if not isinstance(s, str) or not s.strip():
        raise ValueError(loc + ' must be a nonempty string.')
    return s


def items(obj, loc):
    if not isinstance(obj, dict):
        raise ValueError(loc + ' must be an object indexed by name.')
    for k, value in obj.items():
        yield label(k, loc), value, f'{loc}[{k!r}]'


def number(v, loc):
    if type(v) not in (float, int) or not math.isfinite(v):
        raise ValueError(loc + ' must contain finite numbers.')
    return float(v)


def vector(v, loc, n=3):
    if not isinstance(v, list) or len(v) != n:
        raise ValueError(f'{loc} needs {n} numbers.')
    return tuple(number(x, loc) for x in v)


def unit(v, loc):
    q = vector(v, loc, 4)
    size = max(map(abs, q))
    if size == 0:
        raise ValueError(loc + ' cannot be the zero quaternion.')
    q = [x / size for x in q]
    length = math.sqrt(sum(x*x for x in q))
    return tuple(x / length for x in q)


def support_poses(raw, loc):
    out = {}
    for k, v, key in items(raw, loc):
        fields(v, ['p'], ['q'], key)
        out[k] = (vector(v['p'], key+'.p'), unit(v.get('q', [1, 0, 0, 0]), key+'.q'))
    return out


def local_position(p, pose):
    origin, (w, x, y, z) = pose
    a, b, c = (v - o for v, o in zip(p, origin))
    # Transpose the local-to-world rotation. Local XY spans the plane.
    return (
        a*(1-2*(y*y+z*z)) + b*2*(x*y+w*z) + c*2*(x*z-w*y),
        a*2*(x*y-w*z) + b*(1-2*(x*x+z*z)) + c*2*(y*z+w*x),
        a*2*(x*z+w*y) + b*2*(y*z-w*x) + c*(1-2*(x*x+y*y)),
    )


def length(v):
    return math.sqrt(math.fsum(x*x for x in v))


def stats(values, first):
    """Magnitude statistics. Peak frame is the first maximizing sample."""
    if not values:
        return None
    peak = max(values)
    return {'max': peak, 'peak_frame': first + values.index(peak),
            'rms': math.sqrt(math.fsum(v*v for v in values) / len(values))}


def plane_step(a, b):
    return math.hypot(a[0]-b[0], a[1]-b[1])


def contact(v, first):
    h = [p[2] for p in v]
    have_pair = len(v) > 1
    return {
        'start_xy_m': list(v[0][:2]),
        'tangent_radius_m': stats([math.hypot(p[0], p[1]) for p in v], first),
        'net_drift_m': plane_step(v[0], v[-1]) if have_pair else None,
        'slip_m': math.fsum(plane_step(a, b) for a, b in zip(v, v[1:])) if have_pair else None,
        'excursion_m': stats([plane_step(v[0], p) for p in v], first) if have_pair else None,
        'normal_min_m': min(h), 'normal_max_m': max(h),
        'normal_abs_m': stats(list(map(abs, h)), first),
    }


def flight(v, first, fps, gravity):
    acceleration, position = [], []
    n = len(v)-1
    for j in range(1, n):
        prev, p, nex = v[j-1:j+2]
        t = j/fps
        # Deviation from user gravity and from the constant-acceleration
        # arc through both endpoints. Interior samples only.
        acceleration.append(length(
            ((nex[k]-p[k]) - (p[k]-prev[k]))*fps*fps - gravity[k]
            for k in range(3)))
        position.append(length(
            (p[k]-v[0][k]) - (v[n][k]-v[0][k])*(j/n) - .5*gravity[k]*t*((j-n)/fps)
            for k in range(3)))
    return {'interior_samples': len(acceleration),
            'acceleration_residual_m_s2': stats(acceleration, first+1),
            'arc_residual_m': stats(position, first+1)}


def angle(a, b):
    # q and -q denote the same orientation. Taking the shorter chord
    # also avoids loss of precision in acos(dot) near a zero step.
    u = length(x-y for x, y in zip(a, b))
    v = length(x+y for x, y in zip(a, b))
    return math.degrees(4*math.atan2(min(u, v), max(u, v)))


def rotations(q, first, fps):
    steps = [angle(a, b) for a, b in zip(q, q[1:])]
    return {'step_deg': stats(steps, first+1),
            'peak_speed_deg_s': max(steps)*fps if steps else None}


def audit(trace):
    """Measure continuous runs independently. Never infer support or flight."""
    provenance = ['source', 'com_source', 'rotation_space']
    fields(trace, ['fps', 'samples'], provenance+['gravity', 'supports'], 'trace')
    fps = number(trace['fps'], 'fps')
    if fps <= 0:
        raise ValueError('fps must be positive.')
    gravity = vector(trace['gravity'], 'gravity') if 'gravity' in trace else None
    fixed = support_poses(trace.get('supports', {}), 'supports')
    samples = trace['samples']
    if not isinstance(samples, list) or not samples:
        raise ValueError('samples must be a nonempty array.')
    result = {k: label(trace[k], k) if k in trace else None for k in provenance}
    result.update(fps=fps, gravity=gravity, samples=len(samples),
                  breaks=[], contacts=[], flights=[], rotations=[])
    active = {}

    def finish(channel):
        kind, name, surface = channel
        start, first, vals = active.pop(channel)
        row = {'start_index': start, 'first_frame': first,
               'last_frame': first + len(vals)-1, 'samples': len(vals)}
        if kind == 'contacts':
            row.update(point=name, support=surface, **contact(vals, first))
        elif kind == 'flights':
            row.update(flight(vals, first, fps, gravity))
        else:
            row.update(joint=name, **rotations(vals, first, fps))
        result[kind].append(row)

    prev = None
    for i, sample in enumerate(samples):
        loc = f'samples[{i}]'
        fields(sample, ['frame'], ['reset', 'supports', 'contacts', 'com',
                                   'flight', 'rotations'], loc)
        f = sample['frame']
        if type(f) is not int:
            raise ValueError(loc+'.frame must be an integer.')
        reset = sample.get('reset', False)
        flying = sample.get('flight', False)
        if not isinstance(reset, bool) or not isinstance(flying, bool):
            raise ValueError(loc+' requires booleans for reset and flight.')
        if prev is not None and (f != prev + 1 or reset):
            if f <= prev and not reset:
                raise ValueError(loc+' restarts frame numbering without reset.')
            result['breaks'].append({'index':i,'previous_frame':prev,'frame':f,
                                     'reason':'reset' if reset else 'gap'})
            for key in list(active):
                finish(key)
        prev = f
        surfaces = support_poses(sample.get('supports', {}), loc+'.supports')
        if fixed.keys() & surfaces.keys():
            raise ValueError(loc+' overrides a fixed support. Use a separate moving support ID.')
        surfaces.update(fixed)
        now = {}
        for point, item, key in items(sample.get('contacts', {}), loc+'.contacts'):
            fields(item, ['support','p'], [], key)
            surface = label(item['support'], key+'.support')
            if surface not in surfaces:
                raise ValueError(key+' has no pose for support '+repr(surface)+'.')
            xyz = vector(item['p'], key+'.p')
            now['contacts', point, surface] = local_position(xyz, surfaces[surface])
        com = vector(sample['com'], loc+'.com') if 'com' in sample else None
        if flying:
            if com is None or gravity is None or now:
                raise ValueError(loc+' marks flight, which requires com, gravity and no contacts.')
            now['flights', '', ''] = com
        for joint, q, key in items(sample.get('rotations', {}), loc+'.rotations'):
            now['rotations', joint, ''] = unit(q, key)
        # An absent channel ends its run, even if it returns next frame.
        for key in list(active):
            if key not in now:
                finish(key)
        for key, value in now.items():
            active.setdefault(key, (i, f, []))[2].append(value)
    for key in list(active):
        finish(key)
    for name in ['contacts','flights','rotations']:
        result[name].sort(key=lambda row:row['start_index'])
    if not any(result[k] for k in ('contacts','flights','rotations')):
        raise ValueError('No contacts, explicit flight or rotations to measure.')
    return result


def self_test():
    rows = []
    # Tilt a rising platform as the tracked point moves out and back.
    for i, x in enumerate([1.,1.25,1.]):
        a = (i+1)*.36
        rows.append({'frame':i, 'supports':{'lift':{'p':[0,0,i],
                     'q':[math.cos(a/2),0,math.sin(a/2),0]}},
                     'contacts':{'sole':{'support':'lift',
                                'p':[x*math.cos(a),0,i-x*math.sin(a)]}},
                     'rotations':{'shin':[(-1)**i,0,0,0]}})
    rows.extend({'frame':i+5, 'flight':True, 'com':[i,2,3-i*i/2]} for i in range(4))
    rows.extend([{'frame':1,'reset':True,'rotations':{'shin':[1,0,0,0]}},
                 {'frame':2,'rotations':{'shin':[0,0,-1,0]}}])
    report = audit({'fps':2,'samples':rows,'gravity':[0,0,-4]})
    foot = report['contacts'][0]
    tests = [foot['net_drift_m']<1e-12, abs(foot['slip_m']-.5)<1e-12,
             foot['normal_abs_m']['max']<1e-12, len(report['breaks'])==2,
             report['flights'][0]['arc_residual_m']['max']<1e-12,
             report['flights'][0]['acceleration_residual_m_s2']['max']==0,
             [v['step_deg']['max'] for v in report['rotations']]==[0,180]]
    roll = [{'frame':i,'contacts':{point:{'support':'floor','p':[x,0,0]}}}
            for i, (point, x) in enumerate([('heel',0), ('toe',.2), ('toe',.2)])]
    trace = {'fps':60, 'samples':roll, 'supports':{'floor':{'p':[0,0,0]}}}
    tests.append([p['slip_m'] for p in audit(trace)['contacts']] == [None,0.])
    stuck = audit(trace)['contacts'][1]
    tests.extend([stuck['start_xy_m'] == [.2,0.], stuck['tangent_radius_m']['max'] == .2])
    if not all(tests):
        raise ValueError('Self-test failed.')
    print('Motion self-test passed.')


def unique_fields(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError('Duplicate JSON field '+repr(k)+'.')
        obj[k] = v
    return obj


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, nargs='?', help='UTF-8 JSON sample file')
    parser.add_argument('-o','--output',type=Path,help='New JSON file. Defaults to stdout.')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        if args.input or args.output:
            parser.error('--self-test takes no paths.')
        self_test()
        return
    if args.input is None:
        parser.error('Provide a trace file or use --self-test.')
    try:
        with args.input.open(encoding='utf-8-sig') as src:
            trace = json.load(src,object_pairs_hook=unique_fields)
        report = json.dumps(audit(trace),indent=2,allow_nan=False)+'\n'
        if args.output:
            with args.output.open('x',encoding='utf-8') as dst:
                dst.write(report)
        else:
            sys.stdout.write(report)
    except (ValueError, OSError, OverflowError, RecursionError) as err:
        parser.exit(2, f'{parser.prog} failed. {err}\n')


if __name__ == '__main__':
    main()
