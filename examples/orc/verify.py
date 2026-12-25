"""Compare the reopened body mesh and weighted bones with the release at stress poses."""

import argparse
import hashlib
from pathlib import Path
import sys

import bpy
import numpy as np

POSES = (1, 123, 142, 163.25, 411, 1194, 1201, 1222, 1241.5, 1952, 2227, 2241, 2400)


def sample(k):
    scene = bpy.context.scene
    scene.frame_set(int(k), subframe=k % 1)
    dg = bpy.context.evaluated_depsgraph_get()
    body = scene.objects["Weir"].evaluated_get(dg)
    rig = scene.objects["Weir | Rig"].evaluated_get(dg)
    mesh = body.data
    if (len(mesh.vertices), len(mesh.polygons), len(mesh.loops)) != (
        187399,
        320000,
        960000,
    ):
        raise ValueError(f"Mesh dimensions changed at pose {k}")
    verts = np.empty((len(mesh.vertices), 3), dtype=np.float32)
    mesh.vertices.foreach_get("co", verts.ravel())
    faces = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.loops.foreach_get("vertex_index", faces)
    mat = np.asarray(body.matrix_world)
    xyz = verts @ mat[:3, :3].T + mat[:3, 3]
    names = list(body.vertex_groups.keys())
    bones = np.stack(
        [np.asarray(rig.matrix_world @ rig.pose.bones[n].matrix) for n in names]
    )
    return xyz, bones, names, hashlib.sha256(faces).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, help="Warrior.blend from the release")
    args = parser.parse_args(
        sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    )
    ref = args.reference.expanduser().resolve(strict=True)
    if not bpy.data.filepath or ref.samefile(bpy.data.filepath):
        raise ValueError("Provide two distinct Blender files")
    samples = {k: sample(k) for k in POSES}
    if bpy.ops.wm.open_mainfile(filepath=str(ref), use_scripts=False) != {"FINISHED"}:
        raise IOError(f"Could not open {ref}")
    for k, (x, b, names, faces) in samples.items():
        y, c, other, indices = sample(k)
        if faces != indices or names != other:
            raise ValueError(f"Ordered faces or bone list differ at pose {k}")
        point_err = np.max(np.linalg.norm(x - y, axis=1))
        bone_err = np.max(np.abs(b - c))
        print(
            f"{k:g}: max point offset {1000 * point_err:.6f} mm, max bone matrix difference {bone_err:.8g}"
        )
        if not (point_err <= 0.0001 and bone_err <= 0.0001):
            raise ValueError(f"Tolerance exceeded at pose {k}")
    print("Sampled reconstruction checks passed")


if __name__ == "__main__":
    main()
