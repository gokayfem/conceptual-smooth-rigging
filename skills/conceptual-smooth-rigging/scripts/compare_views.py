"""Compare signed 2D distances in paired, like-for-like views.
Use --self-test, or supply a JSON manifest. Read references/modeling.md.
"""
import argparse
import json
import math
from pathlib import Path


def diff(points, pair):
    a, b = map(points.get, pair)
    if a is None or b is None:
        return None
    if len(a) != 2 or len(b) != 2 or not all(math.isfinite(v) for v in (*a, *b)):
        raise ValueError('Use finite [x, y] points or null for hidden landmarks')
    return b[0]-a[0], b[1]-a[1]


def component(points, record):
    v = diff(points, record['pair'])
    if v is None:
        return None
    axis = record.get('axis', 'distance')
    if axis == 'distance':
        return math.hypot(*v)
    if axis in ('x', 'y'):
        return v[axis == 'y']
    if axis not in ('along', 'across'):
        raise ValueError('Unknown measurement axis ' + str(axis))
    u = diff(points, record['direction'])
    if u is None:
        return None
    x,y = u
    if math.hypot(x,y) < 1e-7:
        raise ValueError('Collapsed orientation landmark pair')
    if axis == 'across':
        x,y = -y,x
    return (x*v[0]+y*v[1])/math.hypot(x,y)


def measure(view, part, scale, specs):
    pts = view[part]
    d = component(pts, scale)
    if d is None or d < 1e-7:
        raise ValueError(f"{view['view']} needs a positive visible scale in {part}")
    out = {}
    for key,spec in specs.items():
        y = component(pts,spec)
        out[key] = None if y is None else y/d
    return out


def compare(data):
    rows = []
    for v in data['views']:
        scale = v.get('scale', data.get('scale'))
        specs = v.get('measures', data.get('measures'))
        if not scale or not specs:
            raise ValueError('Supply a scale and named measures')
        ref = measure(v,'reference',scale,specs)
        trial = measure(v,'trial',scale,specs)
        for key,spec in specs.items():
            a,b = ref[key],trial[key]
            band = spec.get('review_band')
            if band is not None and (not math.isfinite(band) or band < 0):
                raise ValueError('Review bands must be finite and nonnegative')
            delta = None if a is None or b is None else b-a
            outside = None if delta is None or band is None else abs(delta)>band
            rows.append(dict(view=v['view'],measure=key,reference=a,trial=b,
                             residual=delta,review_band=band,outside=outside))
    if not rows:
        raise ValueError('Supply at least one view')
    return dict(readable=sum(v['residual'] is not None for v in rows),
                unavailable=sum(v['residual'] is None for v in rows), measurements=rows)


def self_test():
    p = dict(a=[0,1], b=[0,3], c=[1,2])
    q = {k:[-5*y+300, 5*x-30] for k,(x,y) in p.items()}
    data = dict(views=[dict(view='side',reference=p,trial=q)],
                scale=dict(pair=['a','b']),measures=dict(
                    shift=dict(pair=['a','c'],axis='across',direction=['a','b'],review_band=.1),
                    hidden=dict(pair=['a','d'])))
    out=compare(data)
    r=out['measurements'][0]
    assert r['reference']==r['trial']==-.5 and out['unavailable']==1
    q['c'][1]+=3
    r=compare(data)['measurements'][0]
    assert r['outside'] and abs(r['residual']+.3)<1e-9
    p['a']=p['b']
    try:
        compare(data)
    except ValueError:
        return
    raise AssertionError('Collapsed scale was accepted')


if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('manifest',type=Path,nargs='?')
    cli.add_argument('--self-test',action='store_true')
    args=cli.parse_args()
    if args.self_test:
        self_test()
        print("Paired-view fixtures passed")
    elif args.manifest:
        print(json.dumps(compare(json.loads(args.manifest.read_text())),indent=2,allow_nan=False))
    else:
        cli.error('Supply a manifest or --self-test')

