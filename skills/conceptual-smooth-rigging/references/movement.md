# Choreograph and solve the performance

Start with the decision the audience should see. Establish when the character commits, what carries its weight and how it recovers. Test the hardest transition before extending the performance. It might be a change of support, a turn in a current, or the release of a held expression. Preserve a copy of each approved take for comparison at identical times and viewpoints.

**Contents** · [Intent](#give-the-character-a-movement-strategy) · [Timing and contacts](#mark-events-and-support) · [Mass and forces](#solve-the-path-of-the-mass) · [Reach](#solve-reach-and-roll) · [Acting](#carry-the-action-through-the-body) · [Secondary motion](#animate-the-parts-that-follow) · [Checks](#diagnose-the-result) · [Mannequin diagnosis](#when-it-feels-like-a-mannequin)

## Give the character a movement strategy

Translate anatomy, equipment and temperament into choices under pressure. Identify the preferred source of propulsion, what the character protects, where its gaze goes first and how much effort it will spend to recover. Test the choices in silhouette. Give them consequences at the next obstacle.

| Character and intention | How to stage the decision | Physical consequence to retain |
|---|---|---|
| Heavily armored warrior rushing a closing gate | Lower the exposed shoulder first, look through the gap, take a shorter final step | The plated shoulder clears late. Let the exit step catch the sideways lean before accelerating. |
| Digitigrade courier carrying a fragile vessel | Turn the eyes and ears early, keep the vessel level, push from the toe pads | Solve the hock above the ground. Use the trunk and free arm to counter the vessel's inertia. |
| Six-legged climber testing loose stone | Probe with one forelimb while established grips bear weight | Transfer load only after purchase. On failure, retract the probe and catch the resulting twist with another grip. |
| Exhausted duelist concealing a limp | Keep the face directed at the opponent, shorten support on the injured side | Shift braking and turning to the sound leg. Let one unguarded recovery reveal the effort. |

Treat these as acting hypotheses. Species alone does not determine temperament. Identify the evidence for each gesture and label the invented details. An audio cue can time a flinch while leaving its direction open. A second generated view may change the limb order or timing. For a timed action with contacts, choose one contact chronology and resolve conflicting views against it.

## Mark events and support

Work in seconds and record the conversion from timeline frames once. Derive a local frame from the path tangent, support normal and anatomical landmarks. Transport the previous tangent through a pause or reversal to prevent a sudden flip. Keep gravity independent of a sloped floor or climbing wall. If there is no support, choose a stable reference direction such as the flow or an axis on the subject. Perform force calculations in an inertial frame when scale and timing justify them.

For each support interval store the limb, surface identity, local anchor, surface normal, onset, release, contact type and confidence. Distinguish brushing a rail from loading it. Split a rolling foot into heel, flat support and forefoot when the active patch changes. A planted palm may pivot about its heel while fingers wrap the edge. For deforming surfaces, store a triangle and barycentric coordinates on stable topology.

During a moving grip, the contact point travels with the surface. Let the shoulder follow and the rest of the body swing underneath. At impact, allow a short, intentional braking interval. When estimating support from video, combine small relative speed, surface proximity and visible load. Use different thresholds for entering and leaving contact to avoid alternating states on neighboring frames. Inspect hidden plants from another angle.

Block the approach, last opportunity to change direction, impulse, crossing, catch and exit. Check reach and required launch speed now. If a fixed beat is infeasible, move a preceding step, lengthen the loading interval or revise the route within the brief. Keep explicit sync points intact.

Give the character only the information available at that moment. On visibly wet tiles, shorten the braking steps *before* the turn. On a hidden slick patch, let the loaded boot slide briefly, the trunk continue and the free foot widen the catch. Record the slide as intentional. On a yielding surface, coordinate the deepest compression with the body's deceleration and allow the support to rebound after unloading. Make a repeated crossing different if the character has learned which patch gives way.

## Solve the path of the mass

Attach weighted sample points `xᵢ` to the moving segments, including substantial equipment. Use multiple points across a long or wide part to represent its rotational inertia. Let `M = Σmᵢ` and `c = Σmᵢxᵢ / M`. Document estimated weights. Compare the path of `c` with that of the chosen body reference, such as the pelvis. Lifting a shield or folding the legs can shift one relative to the other.

For a gravity-only flight of duration `T` from `c₀` to `c₁`, the required takeoff velocity is `v₀ = (c₁ − c₀)/T − gT/2`. The target is `c(t) = c₀ + v₀t + gt²/2`. Translate the airborne pose by the difference between target and estimated center. Match the approaching and departing velocities by adjusting the supported intervals on either side. Do not force a parabola through a hand vault, a powered leap with sustained thrust or a submerged stroke.

For a check on a supported interval, estimate the required contact force as `F = M(c̈ − g) − F_external`. Include known pulls or thrust in `F_external`. For a single passive foot with unit normal `n`, require `F·n ≥ 0` and check `|F − n(F·n)| ≤ μ(F·n)` under the chosen friction assumption. With several contacts, distribute forces among them and check each normal, grip and friction limit. The net force alone cannot determine the distribution. A slowly held pose should balance over its supports. During a sprint the center may travel beyond them.

A turn also needs an angular impulse. Estimate angular momentum about the center by summing `mᵢ(xᵢ − c) × (vᵢ − ċ)`. On support, compare its rate of change with contact torques `Σ(pⱼ − c) × Fⱼ` plus external moments. In free flight with negligible external torque, favor a nearly constant world-space momentum vector. Build rotation before release, accelerate through a tuck and open before the catch. Rotate the whole pose around its moving center for small corrections, then check clearance again. Sparse mass samples make this a plausibility check.

## Solve reach and roll

1. Work backward from the actual sole, knuckle, claw or contact pad. With end orientation `R` and local contact offset `r`, place the end joint at `target − Rr`. Recheck the evaluated skin after corrective shapes and equipment are applied.
2. For a two-link limb of lengths `a, b` and target distance `d`, the reachable interval is `|a − b| ≤ d ≤ a + b`. Reserve a little bend near extension. Adjust the root or shoulder when several limbs compete. Flag any constraint that would require a change of bone length.
3. For nonzero `d`, place the middle joint a distance `(a² − b² + d²)/(2d)` along the root-to-target direction. Its perpendicular distance is the square root of the remaining squared first-link length. Choose the bend plane from the previous pose and local anatomy. Near a straight limb, carry the previous plane forward. Check joint limits and armor clearance.
4. Recompute the center after solving limbs. Alternate small torso and root adjustments with contact projection until anchor error, momentum and clearance meet the shot's tolerances. For extra joints, constrain the direction of the hock, wing or wrist and favor a comfortable rest bend in otherwise free joints.

Blend corrections into adjacent free motion. Reproject planted points after smoothing. Keep successive quaternion signs consistent and preserve deliberate multi-turn motion with intermediate orientation samples. Inspect subframes around fast reversals and near full extension.

## Carry the action through the body

During a run, follow one stance from touchdown through compression to release. Let the hip pass over the support and the ankle trail as the knee opens. Use the timing of the opposite leg to guide rib rotation and arm swing. Give the elbows freedom to open on recovery. Vary strokes with slope, speed, carried weight and approaching obstacles. A repeated offset on every second step can look as mechanical as perfect symmetry.

For a heavy landing, budget stopping distance. At incoming normal speed `v`, braking over distance `d` requires mean deceleration of roughly `v²/(2d)`. Share the yield among ankle, knee, hip and torso. If a fist arrests the fall, let the shoulder accept load and the spine follow through. Transfer weight back to the feet before lifting the fist. Continue breathing and balancing through the final hold.

Choose gaze targets in scene space. Let the eyes acquire a hazard, the head follow and the trunk commit. Limit eye rotation and hand the remaining turn to the neck. Stabilize the gaze during a footfall while preserving some head recoil. Time a blink, lip tension, jaw release or growl to the character's decision and breath. Check both eyes, eyelids and teeth close up.

## Animate the parts that follow

Drive hair roots and straps from their attachments. Use damped springs or constrained chains for loose lengths, with a shared wind field and collision proxies. Start before the first visible frame, substep fast motion and cache the result for repeatable playback. Give a rigid plate a pivot, a stop and brief recoil. Preserve strap length across the moving shoulder. Recheck the outermost strand and gear edges at low ceilings. Include large moving appendages in the mass estimate if they alter balance.

## Diagnose the result

| Symptom | Check first | Repair |
|---|---|---|
| Boot skates through push-off | Tangential motion of the same near-surface vertices relative to the support | Change the pivot as the foot rolls. Report intervals without shared vertices separately. |
| Knees stop moving through a vault | Knee angles and ankle paths during hand support | Let each leg fold and extend through the brace while holding the hands. |
| Hair or elbows jump after a cut | Simulation initialization, pole continuity and quaternion sampling | Cache continuous motion through the cut and inspect intermediate poses. |
| A thigh looks fused or thin | Rest connectivity, opposite-leg weights, local stretch and posed crossings | Separate a real mesh bridge only after confirming it. Test local weight or shape corrections on both lead legs. |

Watch at delivery speed, then step through the worst measurements from the side and underneath. Report the affected frames, spatial tolerance and any excluded geometry. Repeat on the exported performance if it uses different skinning or interpolation.

## When it feels like a mannequin

Watch a continuous event at its intended cadence with the face visible and again in silhouette. Keep the camera still for a third pass. Compare a successful reference, an earlier render and the candidate at corresponding decisions. Congruence of the action matters more here than the wall clock. A high score on an isolated pose or an exact contact solve does little to establish a convincing performance.

1. **Separate the causes.** If the frozen figure looks artificial from the side, repair [proportions and the garment](modeling.md). If the pose is convincing but the long take fails, inspect anticipation, timing, inertia, balance and what happens between emphatic poses. If the neutral orbit works and only the film fails, look at the camera height, texture response, eye light, motion blur and amount of time spent showing a weak region.
2. **Name internal events.** In an ostensibly steady four-second move the actor may commit, correct a wobble, acknowledge a target, gather and prepare to exit. Identify the real evidence for each change. Avoid periodic motion inserted only to keep limbs busy. Preserve an intended held line while the hand, shoulder, gaze and support respond.
3. **Time an exchange of load.** Follow a change of support upstream. The planted leg accepts pressure, the pelvis transfers, the spine compensates, one shoulder opens and the free foot recovers. Reuse the other side with different timing if the next push requires it. Keep actual weight-bearing constraints active across transitions and camera changes.
4. **Give each joint a task.** Use a changing clavicle elevation and protraction for reaches. Add elbow bend and humeral roll before placing the wrist. Set knuckle arcs and stagger finger release from the anatomy of the hand. Follow the free arm to ensure that recovering energy does not produce a crossing at the crown, torso or other glove.
5. **Make shape influence rotation.** For a steady spin, approximate the vertical moment of inertia with a few axial samples and a finite radius per segment. Include carried equipment. In a body frame, sum the vertical angular momentum from relative limb motion as `h_rel`. Then `L_z = I_z * omega + h_rel`. Estimate the change in speed required for a chosen momentum envelope. Blend the rate correction into the middle of the spin and integrate it smoothly. Preserve total turn angle when the next support has a prescribed heading. Fit the estimated mass center with the contact held fixed, solve the planted knee again and recheck the free leg against the other shin. A lower variation in an estimate used by the solver is a consistency check. It does not verify forces, masses or grip on the surface.
6. **Complete the recovery.** Let a braking shoulder settle, allow a small asymmetric breath, and use upper lids with cheeks and a lower lid for the gaze. Shape the exhale with changing aperture and a delayed jaw closure. Vary the corners of the smile with its onset. Align vapor with the moving mouth and the sound with the breath. Check the profile for a detached lip, pupil or sudden change in neck thickness.
7. **Keep independent tests.** For example, the skater study sampled runner, leg and shin clearance at eight times the film rate. It caught a tenth of a second of free-skate contact with the opposite shin during spin release. Revised elbow and collar motion also required fresh garment and face checks on the final file. Solving the momentum proxy alone would have missed both. A synthetic mass model and flat ice leave forces, nuanced edge work, muscle recruitment and tissue dynamics unverified.

If a photographic video treatment is used, keep the exact synchronized cameras and native file. Compare predicted footprints, free-limb side, turn count, lead times, camera parallax and occluders before declaring fidelity. Changed motion belongs in a separate labeled take. Never use those generated frames to certify the physical rig.

