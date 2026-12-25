"""Correct ovalization and shear of each thigh using the fitted action curves."""

import bpy, numpy as np
from pathlib import Path


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def apply(o, r=None, amount=0.95):
    curves = np.load(Path(__file__).resolve().parent / "aniso.npy")
    sk = o.data.shape_keys
    data = sk.animation_data
    bag = data.action.layers[0].strips[0].channelbag(data.action_slot)
    Q = np.empty((len(o.data.vertices), 3), "f")
    sk.reference_key.data.foreach_get("co", Q.ravel())
    for j, side in enumerate("RL"):
        x, y, z = Q.T
        sgn = 2 * j - 1
        hmask = sm((z - 0.763) / 0.213) * sm((1.148 - z) / 0.143)
        # Do not inflate the inseam, fly, other limb, wrist or dangling gear.
        halo = hmask * sm((y * sgn - 0.009) / 0.091) * sm((0.48 - y * sgn) / 0.11)
        q = x - 0.037
        u = y - sgn * 0.171
        for k, (uv, vv) in enumerate(((q, -u), (u, q))):
            nm = ["Stride Oval", "Stride Shear"][k] + "." + side
            if sk.key_blocks.get(nm):
                raise ValueError("Already installed")
            key = o.shape_key_add(name=nm, from_mix=False)
            key.slider_min = -1.0
            key.slider_max = 1.0
            v = Q + np.stack([uv, vv, x * 0], axis=-1) * halo[:, None] * 0.30
            key.data.foreach_set("co", v.astype("f").ravel())
            fc = bag.fcurves.new(
                key.path_from_id("value"), index=0, group_name="Hip profile"
            )
            val = curves[:, j, k] * amount * (0.60 if k == 0 else 1.0) / 0.30
            pp = np.stack([np.arange(1, 2401), val], axis=1).astype("f")
            fc.keyframe_points.add(len(pp))
            fc.keyframe_points.foreach_set("co", pp.ravel())
            fc.update()
    o.data.update()
    bpy.context.scene.frame_set(bpy.context.scene.frame_current)
