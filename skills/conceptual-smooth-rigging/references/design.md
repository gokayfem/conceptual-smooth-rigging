# Design an original performance and keep it coherent

[Brief](#write-a-shootable-brief) · [Identity](#make-character-observable) · [Long scenes](#build-one-continuous-action) · [Shared time](#keep-one-event-clock) · [Iteration](#plan-the-iterations) · [Case history](#what-changed-in-the-original-project) · [Transfer](#adapt-the-method)

## Write a shootable brief

Inspect the workspace and the request before choosing a pipeline. Preserve existing work. Establish whether the requested result is a rig, a repair, a recalibrated take, an editable scene, a demo, an inspection tool or a film. A request for a skill or a local test ends there. Keep publishing and paid jobs within their authorized scope.

For a repair, name the failing state and what must stay unchanged. For a mechanism, name its trigger, permitted travel and visible response. For character action, write one sentence joining a subject, an immediate goal, a property of the place and a visible decision. “The courier feels the walkway sway, checks the next handhold and commits before the rails separate.” State which instant would expose a fake. Include the preceding and following events in the first test.

Use the [input guide](inputs.md) to identify the source for each relevant decision. Leave unrelated fields out. Mark missing evidence explicitly.

| Decision | Record |
|---|---|
| Subject | Rest asset and rights, dimensions, segment proportions, range of articulation, sight and grip, clothing and load, material behavior |
| Performance | Start and end state, motive, dominant side, movement habits, deliberate exaggeration, response to success or failure |
| Place | Distances, slope, physical units, gravity or other field, local dimensions, guides, moving machinery, surface conditions |
| Reference | Source of each constraint on form, timing, motion or placement, available calibration, measurements, assumptions and inventions |
| Format | Duration, native and delivery rates, framing, pixel dimensions, continuous take or edit, alternate angles, sound and export platform |
| Constraints | Existing files to preserve, edits allowed, external services and assets permitted, resource ceiling, delivery location |
| Review | Critical event, second angle that exposes the risk, worst neighboring pose and independent test on another event |

If a fact can be recovered from a scene file, measure it. Choose reversible defaults for aesthetic gaps. Record assumptions that affect motion or cost. In a reconstruction with no scale reference, mark gravity-based validation conditional on the assumed scale and timing.

## Make character observable

Sketch an economical neutral pose, a loaded pose and a failed or interrupted version of the action. Account for joint centers beneath surface bulk. Trace the silhouette with the actor facing both directions. Clock the time from seeing a cue to making a choice, starting the action and returning to readiness. Give each change in timing a cause.

| Trait or feature | Decision it can motivate | Evidence to animate |
|---|---|---|
| Rigid shell on one shoulder | Turn that side into falling debris, keep the other arm free | Smaller range at the armored shoulder, changed torso yaw, protective glance, recover the free hand first |
| Heavy load held away from the spine | Use a closer shelf, shift the stance first | Earlier foot placement, counterweight of hips, careful finger release after the shelf bears weight |
| Precise articulated machine | Commit to the next grip only after a latch signal | Independent sensing, bounded approach, brief pad compression, unload the previous clamp |
| Anxious actor at a quiet table | Delay handing over a key | Eyes follow the recipient, fingers close again, elbow returns slightly, a second release succeeds |

A heavier actor can move quickly. Convey weight through momentum, support duration, braking distance, counterrotation, material response and recovery. Separate repeatable habits from imposed physical constraints. A character that favors one side can still use the other when the route forces it. Avoid random asymmetry, constant body bob, uniform easing and identical gestures on every strike.

Pick the anatomy model. For a digitigrade leg identify the actual knee, hock, extended foot and toes. For a fin, continuous spine or many-legged mechanism specify the driven sections, rigid limits, local frames and permitted stretch. Choose center-of-mass estimates and force assumptions for this individual. Human pose tools are most useful where visible landmarks and joint meanings actually correspond.

## Build one continuous action

1. Sketch the space in which the action unfolds. For travel on foot, draw a floor plan and elevation with entry and exit headings. Place visible cues before the actor must react. Place the last safe change of course and the first recoverable stance after each hard move.
2. Budget distance and duration together. For a stride sequence measure feasible reach on the bound actor. For a leap under constant gravity and no external support, an initial velocity estimate is `(landing_COM − launch_COM − 0.5 g Δt²) / Δt`. Compute both endpoints at their actual times on moving supports. Check the approach speed, implied takeoff and landing velocities, headroom and braking distance.
3. Plan distinct phases such as approach, failed choice, adaptation, commitment, release and consequence. When designing a new course, vary the obstacles enough to require new solutions. On a fixed set, adapt the action within the permitted space. Use slow sections where the audience can perceive decision and fatigue. Reserve a genuinely quiet transition.
4. Define a shared boundary state at each phase join. Include root pose and velocity, approximate mass center and momentum, occupied contact patches and loads, joint bend direction, gaze, gear state and moving mechanisms. Fit from both ends of the transition. Keep continuous velocities where there is no impact. Preserve localized impulses.
5. Reuse motion only where the support sequence and intent match. Fit stride placement and timing to the next obstacle. Choose a common contact phase before blending clips, unwrap rotations and reproject the active constraints. Re-simulate loose gear through joins.
6. Play the entire sequence in one uncut neutral view. Mark sections that look rushed, frozen, mechanical or aimless. Improve transitions before lengthening shots or generating more material. A longer scene needs more decisions and recoveries.

When generating new studies, request the missing action and its entry/exit state. Keep the same identity, equipment and desired scale. Check each study for swapped sides, impossible terrain and vanishing props. Align corresponding event phases with separate time maps. Rebuild a continuous path on the authoritative set. See [evidence and tools](evidence.md) for what the source can establish.

## Keep one event clock

Give every source, beat, support, actor and camera a persistent ID. Keep native timestamps on timed observations. For untimed sources, record any chosen event time separately as authored. For interactive rigs use event order or control values until playback timing is defined. Use rational rates or integer ticks and an explicit origin. For a scene starting at frame `a` at `p/q` frames per second, native frame `f` begins at `(f−a)q/p` seconds. Preserve subframe positions until a deliverable requires rounding.

Example of a production ledger entry for a single beat. This is planning data, independent of the scripts' input formats.

```yaml
event: transfer_02
revision: 7
actor: courier
source: take_b
source_cue_seconds: 2.47
evidence: visible thumb contact, hidden heel inferred
scene_rate: [48, 1]
scene_origin_frame: 1
catch_frame: 193
release_frame_exclusive: 205
point: palm.L.index_pad
support: lift.handle03
surface_revision: handle03_v4
mode: grasp
world_owner: lift_motion
load_curve: grip02
cue_ids: [fabric_tension_02, lever_tick_02]
review_cameras: [profile_locked, lift_close]
```

Here scene contact starts at 4.00 s and ends at 4.25 s. At 48 kHz audio it starts at zero-based sample 192,000. For real-time delivery at 24 fps beginning at frame 1 the visible contact starts at frame 97. The reference cue at 2.47 s is a different clock. Recompute these times after retiming. Include propagation delay for distant sounds when desired. Preserve impact timing across views. Each shot's camera can vary independently.

Keep the original observations and each resulting trajectory, event schedule, evaluated result or delivery edit the project uses. Label any sampled copy with revision, origin, coordinate system, sampling rate, units and interpolation. On a revision of the rig or topology, expire all dependent index maps. Build long simulations on the scene clock with preroll, then sample from the cache in any shot order.

## Plan the iterations

For a complete animated scene, choose the relevant passes below. A bind repair can go straight from the rig and surface tests to reopening the requested file.

| Pass | Evidence needed before expanding | Revisit when it fails |
|---|---|---|
| Blockout | Reachable geometry, readable intention and recovery at speed in two views | Distances, timing, choice of move |
| Rig | Isolated bend and twist, clean rest ownership, stable joint axes and protected rigid parts | Bind and topology |
| Motion | Full uncut preview, support traces, key contact transfers, momentum and continuity | Body path, active set, pole changes, friction, reach |
| Surface | Evaluated material contacts, local thickness and strain, silhouette and intersections under moving light | Weights, helper bones, corrective shapes, cloth |
| World | Full route, readable depth, clear limb and camera paths, set and sound reaction at touch | Set dressing, collider parity, displacement, event timing |
| Delivery | Reopened file, matched comparison and a decoded test across a cut or chunk join | Bake, time map, caches, render configuration, encoding |

After a change follow its dependencies. A longer limb invalidates joint pivots, reach, wraps and camera clearance. A wider thigh invalidates overlap tests. A moving landing shelf invalidates takeoff, anchors, load transfer and arrival effects. A regrade affects silhouette and contact readability. A new camera can reveal a previously untested side. A time warp changes velocities and the apparent gravity of a fall. Re-solve physical motion if the new timing should read as real time.

Convert a complaint into a reproducible test. Record version, camera, approximate time, pose, visible symptom, plausible causes and one intervention. Run the same test before and after. Include the worst sample, a percentile or RMS where useful, test coverage and untouched cases. If a score improves and the gesture weakens, review the model or the tradeoff. A numeric result is evidence about a particular measurement.

## What changed in the original project

- One short generated orc study became an authored 40-second performance informed by four separate videos. The edited and uninterrupted views shared 2,400 performance samples. The actual deliverables used 1080p. Depth, transitions and character-specific choices required 3D authorship.
- At about 0.33 s the right boot left the ground close to the hip while the body slowed. Checking late-stance speed and leg extension uncovered a timing problem across the run. At first toe-off the knee bend changed from 84.2° to 43.5° and ankle distance behind the hip from 24.8 to 50.2 cm. Across 40 level steps the median late speed change went from −0.61 to +0.13 m/s. These describe that performance.
- An almost held knee pose persisted through a two-hand vault exit. Continuing one knee forward while the other leg trailed gave the push a direction. Shoulder armor also changed the solution on opposite one-handed vaults. Independent side views made both differences legible.
- On the longer route, stone contact patches, moving trim, layered cliffs, distant painted sky, moving water and position-dependent sound had different jobs. Only distant elements could tolerate negligible parallax. Exertion, gear reaction and falling pieces followed the same event times as the supports.
- A separate complaint about apparent loss of leg volume persisted after motion improved. Broad averages concealed a local collapse. The later [thigh analysis](deformation.md) compared weights, skinning, corrective shapes and dense section measurements. It also found residual narrow folds and strain. Keep the deformation test separate from the motion test and recheck clearance afterward.

## Adapt the method

**Six-legged wall crawler.** Name each clamp and its contact face. Build a state sequence of approach, latch, pull, unload and detach. Attach each active target in rotating wall coordinates. Check feasible body poses when several feet are fixed. Measure pad center and corner on independent geometry. Use a station-mounted macro view and an inertial witness angle. A metal link needs rigidity and hinge clearance. The thigh solver has no role.

**Swimming ribbon creature.** Use a spine with twist control, cross-section landmarks and a propulsive wave whose phase travels from root to tail. Specify flow, buoyancy and drag assumptions. Check curvature continuity, thickness, phase lag and clearance through an opening. Use an outward-facing local patch only during an actual brush or hold. Gravity-only flight residuals are inappropriate in flowing water.

**Conversation while serving tea.** Start with gaze, listening and timing of the offer. Give the cup a single owner through the handoff. Stage the receiver's first touch before the giver releases. Test the rim, fingers, liquid and saucer in a close side view. Prioritize wrist rotation, cup tilt and the contact sound over expensive environment simulation. Fit speech only if speech is part of the brief.

For each adaptation name the borrowed principle, the changed assumption and the new test. Preserve controls for the next artist and explain which layers need rebaking after an edit.
