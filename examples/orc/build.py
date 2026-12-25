"""Apply the final shoulder, arm, ankle and thigh corrections to Weir.blend."""

import argparse
import hashlib
from pathlib import Path
import sys

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent
BASE_SHA256 = "46fbd3e24e165face5f45a6c2a1b6dadde45f47808da606075af9ad13db3f008"


def add_arm_frames(body, rig, bind):
    import spindle

    rest = np.empty((len(body.data.vertices), 3), np.float32)
    body.data.shape_keys.reference_key.data.foreach_get("co", rest.ravel())
    for arm, bone_id, field, strength in [
        ("R", 7, "right", 0.89),
        ("L", 18, "left", 0.93),
    ]:
        node_name = f"Frame.{arm}"
        node_tree = spindle.install(
            body,
            rig,
            bind["keys"][[bone_id + 6, bone_id, bone_id + 7]],
            bind["K"][bone_id],
            bind["K"][bone_id + 1],
            rest,
            bind[field],
            node_name,
            strength,
        )
        if arm == "R":
            # The right elbow is a separate modifier in the released scene.
            mod = body.modifiers.new(node_name, "NODES")
            mod.node_group = node_tree
            slot = body.modifiers.find("Biceps | Elbow transition")
            if slot == -1:
                raise RuntimeError("Missing right elbow correction")
            body.modifiers.move(len(body.modifiers) - 1, slot)
        else:
            # The armored left elbow lives inside MantleL. Inherit its control.
            tree = body.modifiers["MantleL"].node_group
            elbow = next(
                n for n in tree.nodes if n.label == "Elbow transition on the loaded arm"
            )
            prev = elbow.inputs["Skin"].links[0].from_socket
            node = tree.nodes.new("GeometryNodeGroup")
            node.node_tree = node_tree
            node.location = elbow.location.copy()
            node.location.y += 255
            node.width = 200
            tree.links.new(prev, node.inputs[0])
            tree.links.new(node.outputs[0], elbow.inputs[0])
            control = next(n for n in tree.nodes if n.type == "GROUP_INPUT").outputs[1]
            gain = tree.nodes.new("ShaderNodeMath")
            gain.operation = "MULTIPLY"
            gain.location = (node.location.x - 220, node.location.y + 160)
            gain.inputs[1].default_value = strength
            tree.links.new(control, gain.inputs[0])
            tree.links.new(gain.outputs[0], node.inputs[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output", type=Path, help="New .blend file in an existing directory"
    )
    args = parser.parse_args(
        sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    )
    target = args.output.expanduser().absolute()
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"Refusing to overwrite {target}")
    if target.suffix != ".blend" or not target.parent.is_dir():
        raise ValueError(
            f"Expected a .blend filename in an existing directory, got {target}"
        )
    if not bpy.data.filepath:
        raise ValueError("Open the release's Weir.blend with -b before --python")
    with open(bpy.data.filepath, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != BASE_SHA256:
            raise ValueError("Expected the unmodified v0.1.0 Weir.blend")

    sys.path.insert(0, str(ROOT))
    import axis_motion
    import ankle
    import hip

    scene = bpy.context.scene
    body, rig = scene.objects["Weir"], scene.objects["Weir | Rig"]
    axis_motion.apply(body, rig)
    with np.load(ROOT / "bind.npz") as bind:
        add_arm_frames(body, rig, bind)
    ankle.apply(body, rig)
    hip.apply(body, rig)
    scene.frame_set(133)
    if bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True) != {"FINISHED"}:
        raise RuntimeError("Blender did not save the rig")


if __name__ == "__main__":
    main()
