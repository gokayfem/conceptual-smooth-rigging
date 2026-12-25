# Rebuild the orc warrior

To see the corrected rig, open [Warrior.blend](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Warrior.blend) in Blender. The action runs for 2,400 frames at 60 fps. The correction nodes and shape keys are saved inside the scene. Playback needs no Python scripts.

## Build from the earlier rig

Use Blender 5.2.2 LTS and its bundled NumPy. Download [Weir.blend](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Weir.blend) into the root of this checkout. Keep the file unchanged. It already contains the animation, materials, armature and earlier corrections. The builder checks its SHA-256 digest because the supplied fields rely on this mesh's exact vertex order, bones and contact schedule.

Run this command from the repository root with Blender on your path.

```sh
blender --factory-startup --disable-autoexec -b Weir.blend \
  --python-exit-code 1 --python examples/orc/build.py -- Rebuilt.blend
```

Pick a new output filename each time. The script refuses to overwrite an existing file. You can also use absolute paths for the input, script and output. This builds the final character rig. The showcase camera edit and video overlays are separate.

## Check the result

Place the released `Warrior.blend` beside `Rebuilt.blend` and run the following command.

```sh
blender --factory-startup --disable-autoexec -b Rebuilt.blend \
  --python-exit-code 1 --python examples/orc/verify.py -- Warrior.blend
```

The check compares the two files at 13 poses, including two fractional frames. It compares the ordered triangle indices, all 187,399 body vertices in world space and the world matrices of the weighted bones. It fails above 0.1 mm of point displacement or an absolute matrix element difference of 0.0001. The scenes can have different file hashes even when their poses agree.

See the [frame review](../../docs/review/Review.md) for the full-run measurements and remaining hip folds, arm compression and armor intersections. Matching a sampled pose reproduces its defects too.

## How the build works

| Files | Role |
| --- | --- |
| [build.py](build.py) | Checks the source scene, inserts the corrections in modifier order and saves a new file. |
| [axis_motion.py](axis_motion.py) | Redistributes arm roll at both vault releases and before the final brace. Updates adjacent bones to preserve joint positions. |
| [spindle.py](spindle.py), [mantle.py](mantle.py) | Create live Geometry Nodes groups to distribute swing and twist along a limb. Hidden probe objects provide bone transforms. Keep them available for dependency graph evaluation. |
| [ankle.py](ankle.py) | Limits excess boot roll during unsupported vault intervals and blends the boot and shin rotations through the ankle. |
| [hip.py](hip.py) | Adds two animated shape keys per thigh to reduce flattening and shear while tapering off near the inseam and waist. |
| [verify.py](verify.py) | Compares sampled geometry and motion against the released character. |

`bind.npz` contains rest bone heads, vectors, names and parent indices. Its `right` and `left` arrays supply per-vertex arm influence, roll, swing and elbow blend factors in that order. `aniso.npy` holds 2,400 frames of fit coefficients indexed by frame, side (right, left) and mode (oval, shear). The coefficients come from estimates of directional stretch around the dressed upper thigh of the earlier rig.

These fields, masks, frame windows and gains are specific to this performance. To adapt the method, use the [deformation guide](../../skills/conceptual-smooth-rigging/references/deformation.md) and remeasure the new character and action.
