# Set the level of detail before building the scene

Use this route for a finished character film. Allow internal sketches, proxy tests and solver experiments. Spend the first production effort on the shortest complete action that could reveal a weakness in the proposed rig or world. Make this part of the finished film. If the brief calls for videos first, find the action in the studies and do this at the start of 3D implementation.

## Choose what must read on screen

Use the [input workflow](inputs.md) to decide what can carry over to this film. The two camera clips for review come from the new build. No source footage, source camera pair or particular native file format is required. Use the user’s finish target first. For a calibration example, watch the [finished sample](../assets/umbra.mp4) and the [same motion from the reverse side](../assets/reverse.mp4). Inspect the [earlier and revised frames](../assets/standard.jpg). These compact clips show 18.5–23.5 seconds of the film at 48 fps. The grip closes about 2.9 seconds into the sample. Release is at 4 seconds. Notice the head anticipating the turn, the fingers finding the handle, the cloth trailing the torso, both feet clear of the mount, and the clear line between the weapon and the departing bolt. On a new project, find equally specific moments. A strong new reference can replace these samples. Keep the scale, style, timebase and premise appropriate to the brief.

1. Sketch the intended full sequence and mark the closest view of each important feature. At the intended output size, estimate how large the head, hand, garment, support or prop will appear. Model and articulate those regions to survive the closest view. Use the remaining budget on silhouette, weight and timing, depth and light. A hidden belt buckle can be simple. An eye filling the frame needs a lid edge, a gaze target, a readable opening and a moving reflection.
2. Choose the hardest transition, including preparation, commitment and visible consequence. Aim for 4–8 seconds. Extend this if a slower movement needs it. For rapid action use several uninterrupted strides, a load transfer and recovery. Select a second event that will stress the same setup differently. If the first sample omits an important feature, add a short insert or a separate test before extending to shots that depend on it.
3. Write a positive target and a rejection condition for each row below. Identify the reference moment or the designed event, what the camera must show, and which part of the rig, costume, set, lighting or sound provides it. Record the camera scale and tolerances in the targets. Measure a length in scene units and relate it to pixels on screen. Use intended fabrication and surface relief to decide acceptable overlap. Do not inherit the previous actor's millimeter values.
4. Freeze units, timebase, event numbering and ownership of each shared transform. Name the production versions of the character, controls, collision surfaces, materials, camera, renderer, time map and audio. Verify that the proposed tools can deliver those controls and reopen the result. Identify any detail exclusive to a separate renderer. Plan for a native render too if native parity is important.

| Review | What to design up front | Reason to revise the first sequence |
|---|---|---|
| Performance | Give the actor a visible decision, a characteristic way to load and release weight, and a recovery. Time shoulder, hip and limb drives together. | A run repeats across changing terrain, the free arm swings with the reaching leg without a reason, or the body arrives without absorbing the landing. |
| Model and acting | Fit body and garment proportions in front, side and three-quarter views. Add controls where the shot demands them, including lids, brows, jaw, ears, fingers or their equivalents. | The neck length changes with pose, an eyelid misses the eye, or a rigid fist arrives already closed on the prop. |
| Interaction | Use the actual finite contact patch, the correct moving reference frame and a continuous approach. Identify who owns each prop through a transfer. | A planted toe hangs over empty space, a rider slips as the mount banks, or the palm passes through the handle before grasping it. |
| Deformation | Inspect measured rings and neighboring surfaces on a strongly bent limb, plus meaningful compression, stretch, cloth inertia and settling. | A joint loses bulk, a fold cuts into armor, or cloth carries velocity across a teleport and spans the scene. |
| World and lighting | Set up strong foreground, middle distance and background. Model the contact zone. Align cast light, shadows, material response and environmental reactions. | Bright background edges obscure anatomy, objects lack contact shadows or the set fails to react to an impact. |
| Camera and timing | Frame the approach, action and consequence. Check lens clearance, focus, shutter, readable silhouettes and event-aligned sound where requested. | The decisive moment is cropped, hidden by foreground geometry, smeared across a cut, or audible before the visible contact. |

Adapt each row to the subject. For a rigid mechanism, inspect the trigger and response as performance, pivot placement as model detail, and lack of unwanted flex as deformation. For a silent film, check event timing visually and require an absent audio track. For example, a glider without hands might flex its membranes as it banks through a narrow gap. Check the tips against the structure and the changing contour against the sky. Avoid adding human gestures or a prop to satisfy a generic checklist.

## Review in two passes

**Visual review.** Play the delivery clip at normal speed with sound muted. Can a viewer follow what the actor wants, what carries the load and what changes? Listen in sync if there is a soundtrack. Compare at the same display size with the chosen reference. Inspect the most exposed detail at 100% scale and the hardest transition at half speed. Write down a specific visible observation. If the actor feels wooden, revise the acting even when the contact numbers pass. If the reviewer cannot play the movie, disclose this and use a timed frame sequence for inspection. Leave any unverified judgment open.

**Technical review.** Use an uninterrupted second camera of the same take with clean lighting, little blur and no concealing effects. Match the clip interval, frame cadence and any retiming. Inspect the source motion before retiming too. Reopen the editable scene. Sample the evaluated vertices through contact and at the worst neighboring times. Check for missed surfaces, drift, penetrations, changing cross-sections and camera obstructions. Test closure and transitions between states. Use [interaction](interaction.md), [deformation](deformation.md) and [joint motion](dynamics.md) for specific methods.

A still, a beauty shot from another generator, a small joint error, a high triangle count and a fast frame rate cannot individually establish the finish. If one row is weak, change the layer responsible, render the affected span from both angles and reassess it. Keep a dated comparison. Show a rough test when the user asks for one, and label unfinished work accurately.

## Make the review a condition of production

Use [first_sequence.py](../scripts/first_sequence.py) and [check_film.py](../scripts/check_film.py) with Python 3, FFmpeg and ffprobe. Work from the project directory. Keep the reviewed first sequence in a separate folder while extending the timeline. Set SKILL to the extracted or installed skill directory.

```sh
SKILL="$HOME/.codex/skills/conceptual-smooth-rigging"
python3 "$SKILL/scripts/first_sequence.py" init pilot
```

Fill in `pilot/targets.json` before modeling. Set the requested film size, rate, local frame count and audio requirement. The starter values describe six seconds at 1080p and 48 fps with sound. Replace them with the project settings. For an original action, the reference field may describe the intended finish in words. For an untimed or non-film deliverable, use the proof appropriate to it in the [input workflow](inputs.md). Identify the same upstream animation range for both views in `shared_build`. For external assets record exact versions and include each critical dependency or validate a file manifest separately. Keep the review in the project.

For a project with a structured input plan, add an optional field such as `"input_plan": {"file": "../inputs.json", "step": "film"}` to the targets. Preparation and checking require that step to have its declared evidence and pin the plan by hash. Use `--include` for critical local source files. The input checker reads their labels only. Existing plans without the field work unchanged.

Render the film and second camera from the production build. Record measurements and evidence for any extra insert in a local file. Prepare the review, using actual paths.

```sh
python3 "$SKILL/scripts/first_sequence.py" prepare pilot pilot/film.mp4 pilot/second.mp4 pilot/scene.blend --include pilot/measurements.json
```

In `pilot/review.json` identify the reviewer, confirm the shared timeline and uninterrupted second view, inspect each flagged cut or hold, and explain the warnings. For each row enter a local frame number starting at 1 and an observation comparing the target with the result. Name the camera, neighboring range and measurement when relevant. Include the result of reopening the native file. Mark each row `pass` or `revise` and list unresolved problems in `blockers`. A pass requires evidence. Never treat a filled-in form as the user's acceptance. If the user requested approval, wait for it separately.

Put this command in the project's build runner before extending the motion or submitting a batch. Stop on a nonzero exit code. For a manual workflow, run it before starting the full job.

```sh
python3 "$SKILL/scripts/first_sequence.py" check pilot || exit 1
```

The script checks decode and timing during preparation, records file hashes, flags missing or stale evidence and requires a finding in every category. It cannot recognize good acting, prove the views came from one take, inspect the scene format, discover unlisted dependencies or launch or control an unrelated render queue. The reviewer verifies the claims. Unresolved visual or technical issues keep the project at the short-sequence stage. Use a fresh folder for the next review.

For a timing example, the compact reference clips are 1280 × 720 and 240 frames each. Local frame 141 is the grip, and frame 193 is the release. Check the next two frames to see separation. The cinematic clip's large image changes at local frames 25, 87, 145, 163 and 211 coincide with camera cuts. The continuous view has no such changes. These are observations on the bundled samples. Review each new project's warnings against its own edit list and images.

## Carry the finish through production

Reuse the actual reviewed assets, material settings, render process and motion controls. Before committing a large batch, render the planned second action and compare it to the first. For each new class of shot test its highest-risk moment, such as a close-up, deep bend, night exterior or moving landing. If a shared asset or setting changes, rerender the first test from the changed build and repeat the review. At delivery, inspect the full edit and the least convincing sequence. A single successful shot establishes a target and demonstrates feasibility. It does not certify a whole film.
