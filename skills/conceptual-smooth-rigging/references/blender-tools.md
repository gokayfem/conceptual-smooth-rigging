# Blender recipes for inspecting a performance

[Setup](#prepare-the-file) · [Moving-contact example](#prove-the-workflow-without-a-scene) · [Data extraction](#extract-a-measurement-window) · [Point types](#choose-the-probe) · [Flight](#add-a-mass-model) · [Binding and volume](#inspect-and-bake-a-biped) · [Failure recovery](#if-the-evidence-is-wrong)

## Prepare the file

Use an absolute path to this skill. Set `SKILL` manually if it lives outside the usual personal skills location. Run the commands from a scratch directory owned by this production. Replace filenames, names, indices and times with values inspected in the actual scene. Commands below use a POSIX shell. Supply the path to the Blender executable if it is outside PATH.

```sh
export SKILL="${CODEX_HOME:-$HOME/.codex}/skills/conceptual-smooth-rigging"
blender --version
python3 "$SKILL/scripts/measure_motion.py" --self-test
```

The Blender scripts use bpy and Blender's Python with NumPy. The separate motion audit uses standard Python. Blender 5.2.2 was tested. Use a local copy of a trusted .blend and keep a baseline. Factory startup avoids dependency on personal preferences. Disabling automatic script execution can disable custom drivers and rig scripts. If the evaluated pose differs from the working scene, stop and produce a trusted baked diagnostic copy. Resolve libraries, preroll, packed resources and simulation caches first. Background loading with autoexec disabled is no security sandbox.

Save the intended scene and view layer as active. Excluded collections and viewport-disabled modifiers may be absent from evaluated data. Render-only geometry, displacement and visibility can differ. Use measured dimensions to check meters per Blender unit (BU). Changing the scene's display units alone does not rescale geometry.

## Prove the workflow without a scene

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P "$SKILL/scripts/contact_lab.py"
```

This creates a rotating, translating handhold, a two-link IK chain, an oriented terminal joint and a pad skinned to that joint. Read the [lab source](../scripts/contact_lab.py) for a short constraint and probe example. It runs in memory and refuses a loaded .blend. Examine both the center and the corner. In Blender 5.2.2 at 120 samples/s for one second, accumulated center slip was about 0.007 mm for the support-attached grip and 239 mm for the deliberately world-locked grip. Minute changes near floating-point precision can accumulate over long samples. These results establish sensitivity to this mistake on this fixture. Force balance, limb volume, grip strength, reach limits and the user's rig still need independent checks.

## Extract a measurement window

On a copy identify a toe-pad vertex by rest index and a moving deck with its origin on its top face. Inspect local axes. The deck's +Z should point out toward the toe. Put this example in `probes.json`, replacing the sample names and indices.

```json
{
  "start": 40, "end": 68, "substeps": 4, "meters_per_unit": 1,
  "source": "rev07, Toe.L mid-pad on Turntable, evaluated mesh, fixed patch",
  "supports": {
    "deck": {"object":"Turntable", "local":[0,0,0], "q":[1,0,0,0]}
  },
  "contacts": [
    {"id":"toe.L.step2", "support":"deck", "frames":[48,63],
     "point":{"object":"Boot.L","vertex":221}}
  ],
  "rotations": {
    "knee.L":{"object":"Actor","bone":"Shin.L"},
    "turntable":{"object":"Turntable"}
  }
}
```

```sh
blender -b --factory-startup --disable-autoexec scene.blend --python-exit-code 1 \
  -P "$SKILL/scripts/sample_blender.py" -- probes.json trace.json &&
python3 "$SKILL/scripts/measure_motion.py" trace.json -o report.json
```

Check process exit status. Use new paths for trace and report. Keep the config with them. The sampler visits the viewport dependency graph forward in time and restores the current frame. It writes no .blend. To call it in a trusted custom Blender process, put the scripts directory on the Python module path, then call `sample_blender.extract(config_dict)` followed by `measure_motion.audit(trace_dict)`. Use small windows for high-rate or long-scene checks. Both traces and reports are held in memory.

### Read times correctly

- `start` and `end` are inclusive integer Blender frames. Omission uses the active scene range. `substeps` defaults to 1. The example visits 113 samples, from frame 40 to 68 exactly. Last tick equals `(end − start) × substeps`. The last frame has no extra tail samples.
- `frames` and `flight` intervals use native Blender frame numbers with the start included and the stop excluded. Use `end + 1` to include the last sample. Fractional interval boundaries must lie on the chosen grid. The example plant spans 48.00 through 62.75, or ticks 32 through 91.
- Report frame numbers are ticks. Convert back with `scene_frame = start + tick / substeps`. Seconds per tick equal `fps_base / (fps × substeps)` from Blender render settings. If motion was retimed, record both playback time and physical time.
- Give each new plant a unique ID even if it uses the same vertex. `"resets":[51.5]` splits all intervals at that native frame. Use resets for actual discontinuities in the measurement. A camera cut on continuous action does not reset physics.
- The audit needs at least two consecutive samples to detect motion and enough unsupported samples to constrain a flight fit. Compare the reported counts with the planned ledger. A short plant, missing channel or empty report gives no reassurance.

## Choose the probe

| JSON descriptor | Meaning |
|---|---|
| `{"object":"Skin","vertex":90}` | Evaluated material vertex in a topology-stable mesh. Point only. |
| `{"object":"Skin","face":16,"barycentric":[0.5,0.2,0.3]}` | Evaluated point in a triangular polygon, in its stored vertex order. Omitted weights give the centroid. For a support, +X follows the first edge and +Z follows vertex winding. |
| `{"object":"Rail","local":[0.3,0,0.1]}` | Object-local point in BU. Missing offset means object origin. |
| `{"object":"Actor","bone":"Toe.L","local":[0,0.07,0]}` | Offset from the posed bone origin in bone axes, in BU. A proxy unless its relation to the evaluated skin is verified. |
| `{"object":"Rail","q":[0.70710678,0,0.70710678,0]}` | Support with local plane rotated +90 degrees about Y. Add `local` for origin offset and `bone` if bone-mounted. |

Use `q` only on object/bone supports. It is a scalar-first quaternion, multiplied on the right of the parent basis. Positive uniform, unchanging scale is allowed. Origin and point offsets scale with the transform. Tangent distances in the output are physical lengths. Rotations accept object and optional bone only. They describe world orientation for an object and effective posed orientation relative to the bone's posed parent, or rig for a root bone. They include the rest orientation. They can differ from raw channel values after constraints.

Polygon IDs are **mesh polygon indices**, independent of tessellation order. For a quad support use a rigid proxy or pre-triangulate a duplicate once and re-identify the feature. The sampler rejects visible modifiers outside its topology-preserving allowlist. Constant counts alone cannot prove stable vertex identities. Preserve a rest correspondence or export a trace from the system that owns the final surface. A deforming triangle supplies an instantaneous tangent frame. See [interaction](interaction.md) for the limits of a planar test.

### Find a triangle probe from a known grip

Place a marker at the visible, intended grip. Inspect it from two sides at a well-established hold. If the actor's surface is triangulated and its world transform has positive uniform scale, suggest a probe on the nearest surface. Put the following in a local script and run it with Blender against the scene, as for the sampler. Set the object names and frame number. The marker must be at the actual surface.

```python
import bpy, json, os, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(os.environ["SKILL"]) / "scripts"))
from sample_blender import pick_surface
scene = bpy.context.scene
scene.frame_set(52)
dg = bpy.context.evaluated_depsgraph_get()
anchor = bpy.context.view_layer.objects["GripMarker"].evaluated_get(dg)
point = pick_surface("Glove.L", anchor.matrix_world.translation.copy(),
                     max_distance=0.01 / scene.unit_settings.scale_length)
print(json.dumps(point))
```

The search radius here is 10 mm at the scene's declared scale. Substitute the calibrated scale if it differs. Inspect the suggested face and select a second feature on the same side. A closer surface could belong to the opposite glove, a cuff, an interior fold or another layer. Copy the chosen descriptor into `contacts[].point`. Freeze that correspondence for the plant. Repeating nearest-point search at each sample allows the actor to slide invisibly through an ever-changing probe.

## Add a mass model

Merge a block like this into the config only for an explicitly unsupported window. This example describes a two-part mechanical body whose measured centers are represented by two parented objects. Use the actual jointed segments and loads for another actor.

```json
{
  "com": [
    {"mass":8.0, "point":{"object":"HousingMassCenter"}},
    {"mass":2.0, "point":{"object":"PayloadMassCenter"}}
  ],
  "com_source":"Housing and payload centers from CAD, fixed masses in kg",
  "gravity":[0,0,-9.81],
  "flight":[[64,69]]
}
```

Mass weights must be positive. Gravity is explicit world acceleration in m/s². A trajectory in a rotating reference frame, flight with thrust or drag, or a tethered swing needs different dynamics. The sampler rejects flight overlapping any marked contact. Keep annotated per-contact gaps for the launch and catch impulses. For nonballistic motion use the COM positions for a custom acceleration or force check. See [reported quantities](motion-data.md).

## Inspect and bake a biped

Check [Stride Skin prerequisites and failure cases](deformation.md#use-stride-skin) first. The headless wrapper checks the bundled ZIP digest, loads it temporarily and registers its operators for this process. There is no permanent Blender installation. Select a visible, already bound mesh in Object Mode by name.

```sh
skin() {
  input="$1"
  shift
  blender -b --factory-startup --disable-autoexec "$input" --python-exit-code 1 \
    -P "$SKILL/scripts/stride_skin.py" -- "$@"
}
skin scene.blend analyze --object Body --frame 82
skin scene.blend measure --object Body --frame 82
```

Read `STRIDE_RESULT`. Check the mapping, `blocked` status, details and exit code. A missing result is a failure. For incorrect autodetection pass `--map bones.json` on every invocation. Supply only fields requiring overrides. For example,

```json
{
  "pelvis":"Hips",
  "left_thigh":"UpperLeg.L","left_shin":"LowerLeg.L","left_foot":"Foot.L",
  "right_thigh":"UpperLeg.R","right_shin":"LowerLeg.R","right_foot":"Foot.R",
  "left_hip_helper":"","right_hip_helper":"",
  "left_knee_helper":"","right_knee_helper":""
}
```

Keep the existing weights when testing volume. For a first comparison set optional muscle contour to zero. Choose a window that includes the complaint and several neighboring poses. For a separate test of weight errors use paint on the original file with a reviewed influence mask.

```sh
skin scene.blend bake --object Body --start 65 --end 99 --contour 0 \
  --output volume_trial.blend
skin volume_trial.blend measure --object 'Body | Volume' --frame 82
skin scene.blend paint --object Body --mask RepairRegion --smoothing 0 \
  --output weight_trial.blend
```

Use the exact corrected name printed in `object`. Blender may append a suffix. Paint and bake hide the original object inside a new file. The input file stays unchanged. Relative paths are remapped on save. Reopen and test linked assets, other objects referencing the hidden source and the export selection. If both interventions are justified, bake again from the original with `--repair`. Optional `--smoothing` and `--contour` range from 0 to 1. Default contour is 0.45. `--depth` defaults to 0.38. Reserve `--match-splits` for confirmed duplicates. A predictive RMS summary comes from the fit. Run `measure` on the reopened copy and inspect the moving surface before accepting it.

## If the evidence is wrong

- **Zero slip despite visible sliding** — Check for a controller probe, stale hand cache, too few samples, a support parented to the actor, or a displaced render surface. Add a material probe at a second corner.
- **All contacts float by a constant amount** — Inspect the local plane origin, pad offset, sole thickness and units. Calibrate on a known neutral plant.
- **Many angular spikes** — Check sampling gaps, parent changes, shear, negative scale and true fast turns. Raise sample rate to resolve rotations approaching half a turn per step.
- **Good volume, new collision** — Compare skin, armor and support at the same subframe. Reduce local shaping, remask protected patches or change the available clearance. Rerun the contact test.
- **Perfect preview, broken reopen** — Inspect autorun dependencies, remapped files, active scene, NLA, caches and viewport/render modifier differences. Retain the original until the delivered artifact is verified.
