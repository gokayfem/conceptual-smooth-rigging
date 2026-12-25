# Inspect a pose from several sides

Use the [Blender studio script](../scripts/turntable.py) when you need to distinguish a silhouette problem, an actual intersection and a camera illusion. Inspect both profile views as well as the front and rear. Then view the moving performance. A good frozen pose alone cannot establish timing, balance or continuous clearance.

## Start with six stills

Use a fresh background process in Blender 5.2. The script reads the active saved scene, links selected objects into an unsaved studio, and writes PNGs plus a manifest. It never saves a blend or preferences. Start from a trusted file. Leave automatic script execution disabled. Rig drivers that require Python may need a separately prepared bake.

Run from this skill directory. Substitute a real object name, frame and new output directory.

```sh
blender -b --factory-startup --disable-autoexec /path/to/character.blend \
  --python-exit-code 1 -P scripts/turntable.py -- /path/to/review \
  --subject "Rig" --frames 47 --front 0 -1 --size 640 640 --samples 4
```

A subject includes all descendants. Repeat `--subject` for hair or garments outside that hierarchy. Select a whole collection with `--collection "Costume"`. Check the manifest and first render for missing or unwanted objects. Original object materials and render modifiers remain in use. Collections are flattened when their contents are linked, so collection-level exclusions can change. An object's own render visibility still applies. A material or constraint that depends on the previous scene or camera also deserves a check.

The default lights are white. The view transform is AgX. The six azimuths measure front, left three-quarter, left profile, rear, right profile and right three-quarter relative to the supplied front direction. Use `--angles 0 45 90` for fewer views. Each pose keeps a fixed camera distance while changing angles. Output identifiers such as `f000` are zero-based **pose indices**. Read the Blender frame and scene SHA-256 from `manifest.json`.

| Need | Settings |
|---|---|
| Check more poses | `--frames 47 48.25 52` uses the actual Blender timeline, including fractional frames. |
| Inspect binding | `--rest` uses selected armatures in rest position and mutes relative shape keys. Used alone it samples the scene start. Used with poses it adds a rest sample at the first supplied frame. Select the armature itself. Object and simulation animation can remain active. |
| Follow a turning character | Replace `--front` with `--bone "Chest" --axis=-Z` if its negative bone-local Z points forward. The projected XY direction must be nonzero. Specify `--armature "Rig"` for ambiguous bone names. |
| Frame the head | Use `--origin X Y Z --height H` with the head centre and desired field height in Blender units. Supply a stable world `--floor Z` or remove it with `--no-floor`. |
| Compare proportions | Use `--ortho --elevation 0`. Keep the same direction and height across revisions. Compare a perspective view with `--lens 65` before judging screen appearance. |
| Fix framing | Use `--bounds X0 Y0 Z0 X1 Y1 Z1` for the same world box across poses. Automatic framing uses evaluated viewport geometry and bounds of curve hair and large meshes. Render-only geometry, generated instances, displacement or strand thickness may require more `--margin`. |
| Check a foot contact | Supply the known surface height with `--floor Z`. The automatic floor follows the bottom of the subject in each pose and can conceal floating. |
| Speed up local rendering | Select an installed backend with `--device METAL`, `OPTIX`, `CUDA`, `HIP` or `ONEAPI`. The default is CPU. One local device is selected. |

Check external caches, mapped driver targets, lights embedded in instanced collections and linked assets. An isolated studio can evaluate differently from the production scene. For any discrepancy, compare with the same frame in the original scene. The studio assumes world Z is up and a horizontal floor. Choose world bounds for hair or instances that viewport bounds cannot describe. Inspect all six directions for cropping before committing to a long sequence.

## Orbit a frozen pose

The camera turns one full revolution around a fixed subject and stationary lights. There is no repeated endpoint, motion blur or temporal simulation update. Use a short orbit first to check render time and clearance.

```sh
blender -b --factory-startup --disable-autoexec /path/to/character.blend \
  --python-exit-code 1 -P scripts/turntable.py -- /path/to/orbit \
  --subject "Rig" --frames 47 --orbit 192 --start-angle -75 \
  --size 1920 1080 --look jade --floor 0 --samples 16
```

Allow disk space for all PNGs. Each requested pose gets a separate sequence. The default cap is 500 images. An incomplete directory without a manifest indicates an interrupted or failed run. Use another output directory when retrying.

If FFmpeg is installed, encode the first sequence into a new silent eight-second movie.

```sh
ffmpeg -n -framerate 24 -i "/path/to/orbit/f000_orbit_%04d.png" \
  -c:v libx264 -pix_fmt yuv420p -preset slow -crf 16 \
  -movflags +faststart /path/to/study.mp4
```

Watch the first and last frames together for a smooth loop. Check hair, reflective trim and shadow edges for denoising flicker. Keep a link to the source scene and label the result as a camera move around one frozen pose.
