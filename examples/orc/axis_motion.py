"""Roll-only cleanup for unsupported intervals of Weir. No key-time or joint-target edits."""

from pathlib import Path
import numpy as np

base = np.load(Path(__file__).parent / "bind.npz")
K = base["K"]
D = base["D"]
names = base["keys"]
parent = base["parents"]


def sm(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2 * t)


def pulse(k, a, b, c):
    return sm((k - a) / (b - a)) * sm((c - k) / (c - b))


def angle(k, i):
    left = i >= 18
    v = i - 11 * left
    first = {7: 38.0, 8: 11.0, 9: 0.0, 13: 0.0, 14: 24.0}
    last = {7: 23.0, 8: 56.0, 9: 54.0, 13: 0.0, 14: 39.0}
    t = k - 1080 * left
    out = (-1 if left else 1) * pulse(t, 153.0, 168.0, 179.0) * first.get(v, 0.0)
    if not left:
        out += last.get(v, 0.0) * pulse(k, 2209.0, 2227.0, 2236.0)
    return np.deg2rad(out)


def axis(i):
    x = K[i - 5] - K[i - 7] if i in (14, 25) else D[i]
    return x / np.linalg.norm(x)


def apply(o=None, r=None, windows=(1, 2, 3)):
    """Apply once to the primary action on a fresh copy of Weir.blend."""
    import bpy
    from mathutils import Quaternion, Vector

    s = bpy.context.scene
    r = s.objects["Weir | Rig"] if r is None else r
    data = r.animation_data
    bag = data.action.layers[0].strips[0].channelbag(data.action_slot)
    if r.get("Roll redistributed"):
        raise ValueError("Duplicate application")
    poses = [r.pose.bones[key] for key in names]
    ranges = {1: (153, 179), 2: (1233, 1259), 3: (2209, 2236)}
    step = 1 / 8
    for window in windows:
        lo, hi = ranges[window]
        frames = np.arange(lo, hi + step / 2, step)
        am = np.array([angle(frames, j) for j in range(len(poses))])
        for j, v in enumerate(poses):
            p = int(parent[j])
            if not (am[j].any() or am[p].any()):
                continue
            curves = [
                bag.fcurves.find(v.path_from_id(a), index=t)
                for a, m in [("rotation_quaternion", 4), ("location", 3)]
                for t in range(m)
            ]
            assert all(c is not None for c in curves[:4])
            tmp = np.array(
                [
                    [
                        c.evaluate(float(t)) if c is not None else v.location[jj - 4]
                        for jj, c in enumerate(curves)
                    ]
                    for t in frames
                ]
            )
            rest = v.bone.matrix_local.to_quaternion().inverted()
            ax = rest @ Vector(axis(j))
            pa = rest @ Vector(axis(p))
            shift = rest @ Vector(K[j] - K[p])
            for h in range(1, len(frames) - 1):
                orig = Quaternion(tmp[h, :4])
                unroll = Quaternion(pa, -float(am[p, h]))
                dest = unroll @ orig @ Quaternion(ax, float(am[j, h]))
                if orig.dot(dest) < 0:
                    dest.negate()
                tmp[h, :4] = np.array(dest)
                if am[p, h] != 0:
                    tmp[h, 4:] = np.array(unroll @ (Vector(tmp[h, 4:]) + shift) - shift)
            for col, c in enumerate(curves):
                if c is None:
                    # Parent compensations for collinear child and origin are zero.
                    assert np.max(np.abs(tmp[:, col] - tmp[0, col])) <= 3e-7
                    continue
                if col >= 4 and not am[p].any():
                    continue
                old = c.keyframe_points
                xyz = np.empty((len(old), 2), "f")
                old.foreach_get("co", xyz.ravel())
                ids = {v: i for i, v in enumerate(xyz[:, 0])}
                # Freeze the bordering external tangents to isolate this interval.
                for f in (lo, hi):
                    q = old[ids[f]]
                    left, right = tuple(q.handle_left), tuple(q.handle_right)
                    q.handle_left_type = q.handle_right_type = "FREE"
                    q.handle_left = left
                    q.handle_right = right
                for a, y in zip(frames[1:-1], tmp[1:-1, col]):
                    if a in ids:
                        old[ids[a]].co.y = float(y)
                for a, y in zip(frames[1:-1], tmp[1:-1, col]):
                    if a not in ids:
                        old.insert(float(a), float(y), options={"FAST"})
                c.update()
                xyz = np.empty((len(old), 2), "f")
                old.foreach_get("co", xyz.ravel())
                ids = {v: i for i, v in enumerate(xyz[:, 0])}
                slope = np.gradient(tmp[:, col], step, edge_order=2)
                for f, y, h in zip(frames, tmp[:, col], slope):
                    q = old[ids[f]]
                    if f < hi:
                        q.interpolation = "BEZIER"
                        q.handle_right_type = "FREE"
                        q.handle_right = (f + step / 3, y + h * step / 3)
                    if f > lo:
                        q.handle_left_type = "FREE"
                        q.handle_left = (f - step / 3, y - h * step / 3)
                c.update()
    r["Roll redistributed"] = list(windows)
    r.update_tag()
    s.frame_set(s.frame_current)
