"""Ankle corrections for the two unsupported, mirrored Weir vaults and the live gait.

Run once on Weir.blend. Sibling mantle.install is needed at authoring only.
Keep AnkleR | Probe and AnkleL | Probe enabled in the depsgraph.
"""

import math
import bpy, numpy as np
from mathutils import Quaternion
import mantle


def sm(a):
    a = np.clip(a, 0, 1)
    return a * a * (3 - 2 * a)


def clean(r, name, ax, lo, hi):
    data = r.animation_data
    bag = data.action.layers[0].strips[0].channelbag(data.action_slot)
    p = r.pose.bones[name]
    a = p.bone.matrix_local.to_quaternion().inverted() @ ax.normalized()
    curves = [
        bag.fcurves.find(p.path_from_id("rotation_quaternion"), index=i)
        for i in range(4)
    ]
    dest = []
    for k in range(lo, hi + 1):
        q = Quaternion([c.evaluate(k) for c in curves])
        v = q.x * a.x + q.y * a.y + q.z * a.z
        t = math.degrees(math.atan2(2 * v * q.w, q.w * q.w - v * v))
        excess = max(abs(t) - 18, 0)
        damp = -np.sign(t) * (excess - 7 * np.tanh(excess / 7))
        damp *= sm((k - lo) / 4) * sm((hi - k) / 4)
        dest.append(
            tuple(q @ Quaternion(a, math.radians(damp))) if damp != 0 else tuple(q)
        )
    for i, c in enumerate(curves):
        ids = {float(x.co.x): j for j, x in enumerate(c.keyframe_points)}
        assert min(hi - lo + 1, 2) <= len(ids) and lo in ids and hi in ids
        assert not any(f % 1 and lo < f < hi for f in ids)
        for k in (lo, hi):
            x = c.keyframe_points[ids[k]]
            l = x.handle_left.copy()
            rr = x.handle_right.copy()
            x.handle_left_type = x.handle_right_type = "FREE"
            x.handle_left = l
            x.handle_right = rr
        for k in range(lo + 1, hi):
            if k in ids:
                c.keyframe_points[ids[k]].co.y = dest[k - lo][i]
        for k in range(lo + 1, hi):
            if k not in ids:
                c.keyframe_points.insert(k, dest[k - lo][i], options={"FAST"})
        c.update()
        ids = {float(x.co.x): j for j, x in enumerate(c.keyframe_points)}
        for k in range(lo + 1, hi):
            x = c.keyframe_points[ids[k]]
            x.interpolation = "BEZIER"
            x.handle_left_type = x.handle_right_type = "AUTO_CLAMPED"
        c.update()


def apply(o, r, pose=True):
    scene = bpy.context.scene
    if r.get("Ankle roll limited"):
        raise ValueError("Apply once only")
    if not np.allclose(
        np.array(r.matrix_world.inverted() @ o.matrix_world), np.eye(4), atol=1e-6
    ):
        raise ValueError("Expected Weir character space")
    Q = np.empty((len(o.data.vertices), 3), "f")
    o.data.vertices.foreach_get("co", Q.ravel())
    z = Q[:, 2]
    for side in ("R", "L"):
        b, c = "Tibia." + side, "Boot." + side
        origin = r.pose.bones[c].bone.head_local
        axis = origin - r.pose.bones[b].bone.head_local
        if pose:
            at = 1080 if side == "R" else 0
            clean(r, c, axis, 120 + at, 169 + at)
        t = np.zeros(len(Q))
        m = np.zeros(len(Q))
        group = o.vertex_groups[b].index
        child = o.vertex_groups[c].index
        for h in np.flatnonzero((z > 0.113) & (z < 0.40) & (Q[:, 1] * origin.y > 0)):
            w = {x.group: x.weight for x in o.data.vertices[h].groups}
            total = w.get(group, 0) + w.get(child, 0)
            t[h] = w.get(child, 0) / max(total, 1e-9)
            m[h] = total / max(sum(w.values()), 1e-9)
        m *= sm((z - 0.113) / 0.046) * sm((0.40 - z) / 0.049)
        u = 1.0 - sm((z - 0.125) / 0.218)
        name = "Ankle" + side
        mantle.install(o, r, b, c, origin, axis, t, t, u, m, name=name)
        last = next(
            (i for i, x in enumerate(o.modifiers) if x.name.startswith("Suit")), None
        )
        if last is None:
            raise ValueError("Missing seam correction")
        o.modifiers.move(o.modifiers.find(name), last)
    r["Ankle roll limited"] = True
    r.update_tag()
    scene.frame_set(scene.frame_current)
