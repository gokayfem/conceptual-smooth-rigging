# Film, compare and deliver an animated performance

Start with the user's requested format and inspection needs. For a timed performance, derive any views, slow motion and comparisons from one approved scene timeline. For a rig, pose study or simulation cache, go directly to [portability](#test-portability). Test the delivered controls, geometry or time samples in their target application. Use the film checks for encoded video. A playable film answers questions about timing and mood. An editable scene or interactive view answers questions about hidden contacts and deformation.

**Contents** · [Cameras](#match-and-stage-the-cameras) · [Edit](#edit-with-an-explicit-time-map) · [Render](#render-in-recoverable-passes) · [Remote jobs](#sequence-optional-remote-work) · [Portability](#test-portability) · [Film checks](#check-the-encoded-film)

## Match and stage the cameras

For a matched shot, settle the image crop, pixel aspect, sensor fit, lens and horizon before refining the body silhouette. Use stable scenery at several depths to distinguish camera translation from zoom. Test the match at the beginning, middle and end of each shot. A good fit to a single pose can conceal depth errors. See [footage and camera fitting](evidence.md) when the views disagree.

Keep the same performance time for simultaneous views. Label alternate takes separately. On a reverse angle, check which limb carries the load and what hides it. If a close shot crops the release, lengthen the shot or finish the movement in a wider view. Ease the camera target and focus independently of the head and pelvis to prevent footfall jitter. Inspect the final crop with titles, blur and depth of field enabled.

For a before-and-after comparison, lock the camera, image scale, lighting, exposure, time and playback speed. Use a common framing target so automatic tracking does not hide a shift in the body. Match the pose by event when the timelines differ and disclose any retiming. Show a continuous approach and recovery. Mark a deliberate hold and include the source frame. Use a shared soundtrack if the comparison concerns motion alone. Check version labels against a known differing frame. In a switchable preview, switching away and back while paused should restore the same view.

## Edit with an explicit time map

Record each shot's source take, camera, first and last source times, playback speed and first output frame. Count inclusive ranges as `last − first + 1`. At constant rate `p/q` frames per second, output frame `n` begins at `(n − 1)q/p` seconds. The film ends one frame interval after its final frame begins.

Exposing each 60 Hz source sample once at 24 fps gives 40% speed. A hold that displays one source pose for 48 output frames adds 47 frames to an otherwise one-to-one edit. Map contact sounds and captions through that same edit. Test the last frame before a cut and the first after it for screen direction, eyeline, hand position and duplicated action. Prevent motion blur from sampling a camera jump across the cut.

## Render in recoverable passes

Save a versioned scene with resolvable textures, fonts, sound and simulation caches. Reopen it in a fresh process. Render representative frames at final settings, including a fast turn, a close face and the most expensive effect. Compare contiguous frames for denoising flicker, contour breakup, texture shimmer and motion-blur artifacts. Record actual source resolution separately from output size, padding and any upscale.

For long jobs, assign nonoverlapping output ranges. Include simulation preroll and shutter handles outside those ranges when needed. Keep seeds tied to scene time. Cache stateful dynamics across job boundaries. Generate a manifest with scene and settings hashes, camera, range, expected count, dimensions and rate. Complete a short range and inspect the handoff to the next before dispatching the rest.

Verify each returned range before accepting it. Assemble in numeric order and discard handles. Prefer exact rational timestamps. If a format accepts only integer microseconds, compute chunk duration as the difference of rounded cumulative endpoints to prevent drift. For stream copy, confirm that codec settings match and each chunk can decode independently. Mux one continuous audio track. Check the final file even if every chunk passed.

## Sequence optional remote work

Use a remote service such as fal only within the authorized upload scope and budget. Verify current model availability, input schema, license, per-job limits and price before submission. Keep credentials in the environment or an approved credential store. Exclude secrets and signed URLs from manifests and user-facing logs.

Run dependent jobs in order. Inspect the design before using it for a mesh or movement study. Check the mesh and motion locally before sending a render pilot. Estimate the remaining cost from the pilot and available quota. Bound concurrency, retries and total spend. Record each request ID immediately. After a timeout, query that request before considering resubmission. Respect retry delays. Stop on exhausted quota, uncertain billing or a persistent validation error. Preserve completed ranges and continue independent local work.

Download authorized results to temporary paths. Verify identity, completeness, dimensions, timing and representative content, then promote verified files to the delivery folder. A successful job status alone cannot establish which take was returned.

## Test portability

Reopen each requested artifact independently. In a rig-only delivery, exercise the controls on a copy and verify neutral and extreme states. For an exported animation, load it without the authoring scene. Check orientation, scale, frame origin, clip names, shape curves, moving props and attachment transforms. Sample the extremes of a bend and both sides of an impact. Compare evaluated surfaces with the authoring scene. Test offline playback with networking disabled if self-contained access is promised.

Inspect transparency, light response, foliage and hair from behind and below. A transparent effect can become a solid wall in a different renderer. Provide a way to hide scenery for rig inspection. State which assets, shaders, physics or effects were simplified and which file contains the editable source.

## Check the encoded film

Run [check_film.py](../scripts/check_film.py) with Python 3 and local `ffmpeg` and `ffprobe` on the executable path. FFmpeg must support `-fps_mode passthrough`. Commands below use the skill folder as the working directory. The checker opens a regular local file, allows common video containers and the file protocol, writes JSON to standard output and leaves the film untouched.

```sh
python3 scripts/check_film.py film.mp4 --fps 30000/1001 --size 1920x1080 \
  --frames 900 --duration 30.03 --audio required --sample-rate 48000 \
  --channels 2 --cut 301 --cut 601 --chunk-frames 100 --strict

python3 scripts/check_film.py comparison.mp4 --fps 24 --frames 141 \
  --size 1920x1080 --audio absent --hold 40-87 --strict
```

Supply the actual delivery expectations. Cuts and joins name the **first output frame after the boundary**. Use repeated `--join` for irregular chunks. Holds are inclusive. Mark a cut and join together if they coincide. A join by itself still gets checked for abrupt or repeated images. An allowed hold suppresses near-repeat warnings only inside its range. It cannot waive timing errors.

| Result | How to use it |
|---|---|
| `pass` | The requested checks passed. Review the film at delivery size and listen through the edit. |
| `review` | Inspect listed frames, metadata or stream offsets. Default exit code is 0. With `--strict` it is 1. |
| `fail` | An expectation, constant cadence or decode failed. Exit code is 1. |
| `invalid` or `unavailable` | Check input, options and local tools. Exit code is 2. Argument syntax errors print usage to standard error. |

The checker decodes the first video and first audio stream. It reports extra streams for review. It checks adjacent and cumulative presentation times against a rational grid, allowing one clock tick for inexact grids. Packet presentation times can arrive out of order with B-frames. The report compares sorted video packet times with decoded frame times when a one-to-one comparison is possible. It identifies missing timestamps and packet flags. Audio timing uses decoded sample counts and accounts for a shortened final block. Matching start and end times cannot prove that individual sounds are synchronized.

The checker compares adjacent 64 × 36 grayscale images. Inspect near-still intervals, sudden changes and boundary differences against surrounding motion. Small gestures, changes in hue, static titles, flashes and fast pans can mislead this test. A declared cut records intent without proving a change of shot. Use `--min-still 2` to search for isolated repeats, and tune `--still-mae` or `--cut-mae` only after examining flagged frames. Variable-rate footage requires a separate source-time analysis.

Verify the decoded film's color, channel balance, peaks, transitions and first and last cues by watching and listening. Keep hashes of the checked deliverables. Rerun affected checks after replacing a take, remuxing or re-encoding.

## Catch missing materials in distributed renders

A valid movie can contain black clothing or prop parts for only part of a worker's run. One wardrobe change began dozens of frames into a chunk and the whole-frame difference test missed it. A new process rendering the same source recovered the correct material. Do not diagnose a missing texture from this pattern alone.

1. Read out a few rest-space sample points inside distinctive props and costume regions. For rigid objects, project through the evaluated bone and camera at every frame. For cloth use evaluated surface samples. Sample the decoded image in a small neighborhood at each projected point.
2. Test color and value separately. For a colored costume use chroma dominance across several points. For white boots use the highest luminance of small patches on either boot. For faces or pale hair use an explicit region independent of the boots. Tabulate suspicious runs with source hash, camera, first and last frame and worker. Check all frames, including those inside one chunk.
3. Inspect the original pixels. A shadow, color grade, motion blur, extreme foreshortening, the top of the head in an overhead shot or a legitimate occluder can trigger a false alarm. A whole-frame red count can pass when the red coat fails because a skin highlight looks red. Confirm against a fresh single-frame render from the same file.
4. Preserve the defective interval locally for diagnosis. Render just the affected range plus handles in a fresh process. Try disabling persistent render data, preserving the original frame numbers, sample count, grade and camera. Store the result separately, verify actual repair and explicitly record the replacement ranges.
5. Check both ends of every patch. Rerun frame count, cadence, joins, visible parts and sound on the final file. Replace any inputs generated from faulty footage before sending them to a dependent video job. Apply the same standards to the earlier version in a comparison.

