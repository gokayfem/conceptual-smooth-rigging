---
name: conceptual-smooth-rigging
description: Design, animate or repair an editable 3D performance, rig or scene from any combination of a brief, images, motion, audio, geometry, a native project or other evidence. Use for original animation, cinematic detail, character and costume fit, expressive motion, joint smoothing, topology and seam repair across a full action, contact with moving scenery, volume preservation and matched views. Choose the work and checks from the requested result and the properties each source establishes. Applies to creatures, articulated objects and groups as well as people.
---

# Conceptual Smooth Rigging

## Start from the requested result

Use the same [internal workflow](references/inputs.md) for any starting material. Do this work for the user. A plain request is sufficient to begin. Use concise notes for simple tasks and the [input plan checker](scripts/resolve_inputs.py) when several sources, tools or stages must agree.

1. Identify the deliverable, constraints and what may change. Inspect available material safely. A repair starts with a copy and the failing state. An original design can start with no media.
2. Describe the relevant entities, properties, relationships and events. Assign authority **per property** and keep its source. Separate requested, observed, inferred and authored values. Mark missing evidence and conflicting readings. Normalize units, spaces and clocks only where needed.
3. Choose each operation by the properties it needs. Use the native data directly when it supports the test. Map the actual controls and surfaces by role. Require neither a particular file type, anatomy, skeleton naming convention, generator nor host application for the overall workflow.
4. Carry uncertainties forward. Author missing details when the brief permits. Defer only dependent claims or operations when an input is inaccessible, contradictory or insufficient. Choose a proof appropriate to the result and repeat affected checks after changes.

## First implementation of a finished 3D film

**Start with a short sequence at delivery quality.** Before modeling or selecting a generator, use the [first sequence guide](references/first-sequence.md) to specify the visible details, required controls and hardest interaction. If the brief supplies no finish reference, calibrate the level of detail with [Umbra in motion](assets/umbra.mp4), its [continuous second camera](assets/reverse.mp4) and the [comparison with the earlier cut](assets/standard.jpg). These samples are optional. Derive look, anatomy, mechanics and timing from the new project.

Build the hardest 4–8 seconds first with the intended production rig, set, lighting, timing and any requested sound. Keep cheap diagnostic tests internal. The first creative review should show the finished sequence and the same motion from a revealing, uncut angle. Record a separate visual and technical judgment. Before extending the sequence or scheduling a full render, run the [first sequence check](scripts/first_sequence.py). Revise failures and retest. Carry the reviewed setup into production and check a second, different action. Do not require a user sign-off unless one was requested.

Apply this workflow to a new finished film or a substantial redesign. Honor requests for references first, rough tests, static assets, isolated repairs, or another quality target without expanding their scope.

## Choose the smallest useful route

- **New scene** — Start with [performance design](references/design.md). Turn the premise into anatomy, events, functional geometry and a test of the hardest interaction. Build an editable performance when requested.
- **Video to 3D** — Use [reference and tool selection](references/evidence.md) to separate observed cues from invented depth, timing and occluded motion. Refilm the same 3D timeline for true alternate views.
- **Convincing from only one angle, or highlights stuck to skin** — Use [withheld camera and material tests](references/views-and-light.md). Fit a few genuine second-view anchors, withhold a third projection, then isolate shape, colour, normal and lighting on one pose.
- **Character looks wrong from one angle** — Use [multi-view modeling and clothing](references/modeling.md) and the [studio turntable](references/turntable.md). Compare the same face, anatomy, costume and drape in front, profile, rear and a held-out three-quarter view. Separate camera, posture and shape before recutting fabric.
- **Unnatural movement** — Use [movement](references/movement.md). Watch an uninterrupted neutral view. Test support, momentum, joint timing and recovery before adding tissue response.
- **Rig interacting with the set** — Use [rig–environment interaction](references/interaction.md) for moving or deforming supports, foot roll, weight transfer, two-handed props, clearance and synchronized reactions. Assign ownership of each transform at each event.
- **Snapping knees, stiff wrists or choppy transitions** — Compare [joint motion](references/dynamics.md) at the same time and camera. For near-straight legs, [refine pelvis height](references/hip-fit.md) against both knees while keeping the loaded feet on their supports. Inspect skin and garment folds separately.
- **Skating, skiing or sliding along a guide** — Follow [directional contact](references/gliding.md). Decide which motion the surface permits. Track a consistent material point during each velocity estimate even if the active patch migrates.
- **Facial acting or a new model** — Use [model trials and facial reconstruction](references/model-trials.md). Choose a baseline and hold out a difficult pose or angle. Distinguish model cues, authored responses and observations on the finished rig.
- **Bad binding, joined limbs or lost bulk** — Use [deformation](references/deformation.md). Find the exact pose and distinguish a rest-mesh bridge, wrong weights, pose-dependent strain and collision. Measure local cross-sections if the complaint is about fullness.
- **Weak environment or cinematic finish** — Use [world and interaction](references/world.md) for the physical set, light, surfaces and sound. Use [cameras and delivery](references/delivery.md) for framing, rendering, portability and verification.
- **A complaint about an existing result** — Reproduce the frame, camera, crop and surrounding motion. Save a baseline. Change the smallest responsible layer on a copy. Show a matched comparison and a test outside the original failure.

Read only the branches needed. For a multi-stage production, select the applicable checks below. Return to an earlier one when its evidence changes.

## Carry the performance through the scene

1. **Identify the hard case.** Choose the most exposed feature, load or transition. In timed work, retain each source clock and map events to a common timeline. In untimed work, use named states.
2. **Fit the model and prove the hard move cheaply.** [Validate shape in multiple views](references/modeling.md), at rest and at the critical pose. Check folds, shell clearance or mechanical limits where they apply. Fit the set to the subject's dimensions. Include approach, load, release and recovery. Try a plain material, a fixed or following side view and a revealing second angle. Keep unresolved depth visible. A readable held pose alone does not establish believable motion.
3. **Build the rig and solve continuity.** Choose a representation that supports the intended edits. Use persistent topology for material-point tests and local frames for joints or attachments. [Connect the rig to the set](references/interaction.md) and fit trajectories and local articulation to the active supports. Preserve purposeful impacts and asymmetry. Add gaze, expression, flesh, cloth, hair and gear only where they improve the read.
4. **Test the deformed surface.** Check material points at contact, local thickness or strain, self-intersections, prop clearance and the worst neighboring frames. Include quiet motions as well as extremes. Separate intended contact and slide from drift. Compare predictions with the actual evaluated mesh.
5. **For a film, finish the world and edit.** Drive scenery, effects and sound from the same event times. Test sightlines and parallax during motion. Keep art direction, atmosphere and the edit from concealing a rig defect. Lock an inspected preview before expensive batches.
6. **Deliver the requested scope.** Reopen the native file, check the actual export or encoded film, and show the result at an informative moment. State what is editable, baked, estimated, tested and unresolved. Publish only when requested or already authorized. A previous project's settings or credentials grant no new permissions.
7. **Improve the method.** Identify the most consequential uncertainty on each project. Research relevant alternatives in primary sources, review access and license, and try a bounded comparison where feasible. Keep an evidence record with a negative control and any cases where the new method failed. When authorized to update this skill, promote only transferable instructions and verified tools. Re-run earlier tests, validate the installed skill and keep the portable copy in sync.

## Optional executable tools

Resolve resources from this skill's directory. Put project outputs elsewhere. Each tool has its own prerequisites. Use an equivalent native measurement when those prerequisites do not hold. The [motion data format](references/motion-data.md) accepts traces from different applications.

| Need | Read and run |
|---|---|
| Review a frozen pose or neutral asset from multiple angles | [Studio guide](references/turntable.md) · [Blender turntable](scripts/turntable.py) |
| Measure proportion and garment fit against paired views | [Modeling guide](references/modeling.md) · [landmark comparison](scripts/compare_views.py) |
| Locate stretching or rotation problems across a performance | [Body checks](references/deformation.md#check-deformation-across-the-body) · [surface audit](scripts/scan_skin.py) · [rotation audit](scripts/audit_roll.py) |
| Shape twisting or folded skin from the pose | [Correction guide](references/deformation.md#apply-a-live-correction) · [Mantle Skin for Blender](assets/mantle_skin-1.0.1.zip) · [pose examples](assets/pose_examples.zip) |
| Repair separating borders and verify a whole action | [Action guide](references/deformation.md#repair-a-complete-action) · [seam repair and checks](assets/seam_tools.zip) |
| Diagnose or bake a supported biped thigh | [Blender tools](references/blender-tools.md) · [Stride Skin extension](assets/stride_skin-1.0.0.zip) · [headless wrapper](scripts/stride_skin.py) |
| Track actual skin, a moving support or a bone chain | [Blender tools](references/blender-tools.md) · [Blender sampler](scripts/sample_blender.py) |
| Reproduce and fix slip on a moving surface | [Rig–environment interaction](references/interaction.md) · [Blender contact lab](scripts/contact_lab.py) |
| Check moving-frame slip, free flight or rotation continuity | [Data contract](references/motion-data.md) · [motion audit](scripts/measure_motion.py) |
| Compare angular speed, acceleration and jerk before and after editing | [Joint guide](references/dynamics.md) · [Blender audit](scripts/dynamics.py) |
| Reduce knee snaps while respecting foot targets | [Contact and hip fit](references/hip-fit.md) · [two-link fit](scripts/hip_fit.py) |
| Measure travel, lateral slip, lift, pivot and brake on a curved runner | [Gliding guide](references/gliding.md) · [directional contact audit](scripts/gliding.py) |
| Verify final frame cadence, decode, sound and suspicious transitions | [Delivery guide](references/delivery.md) · [film audit](scripts/check_film.py) |

**Transfer the tests, then rederive the solution.** The thigh extension is for an already bound, roughly upright biped. Keep good weights by default. A tentacle, wing, mechanism or swimming animal needs its own deformation and force model. Use the generic contact and orientation tests where their assumptions hold. Do not carry over body masses, gravity, joint limits, a color grade, a frame rate, a GPU count or a measured tolerance as defaults for another world.
