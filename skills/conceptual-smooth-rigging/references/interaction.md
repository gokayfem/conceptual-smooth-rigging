# Connect the rig to the environment

Start with a single observable promise. For example, during the turn, the character's hand will stay on this rung as the torso swings past it. Film a profile proof with a small mark on the rung. Watch the arm arrive, take load, leave and recover. A perfect path for the wrist controller can coexist with sliding skin.

[Event record](#one-record-per-interaction) · [Frames](#put-the-target-on-the-surface) · [Blender](#wire-the-solve-in-blender) · [Load](#transfer-weight-without-losing-the-anchor) · [Props](#let-one-system-own-each-prop) · [Deformable sets](#when-the-set-gives-way) · [Worked handoff](#worked-handoff) · [Tests](#verify-the-interaction)

## One record per interaction

Identify all parties including intermediates. A hand pulls a rope, the rope goes over a pulley, the pulley bears on a beam. Name the geometry the viewer sees, the geometry the solver touches, and the transform or simulation that owns each. Maintain a small ledger in native scene time. This is a planning example. The [sampler](blender-tools.md) reads a narrower measurement config.

| Field | Example | Reason |
|---|---|---|
| Stable actor, endpoint, patch | Courier, palm.L, underside of glove near index base | A bracelet or wrist can miss slip entirely. |
| Set, support, local feature | Car.B, Rung.04, inner grip at a paint chip | Use the rung's own transform if it slides in its mounts. |
| Geometry revision | Glove rest mesh v5, rung collider v2, measured render offset 1 mm | Material indices expire when topology changes. |
| Mode and freedom | No-slip grip, rotation about rung allowed | A pin, a welded grip and a sliding rail constrain different axes. |
| Time and load | Reach 40–46, touch 47, accepting load 48–52, hold through 62, detach 63 | A touching patch can carry almost no load. |
| Transform owner | Car.B motion, then rung mechanism, then grip target, then wrist IK | Prevent dependency cycles. |
| Limits | Reach, elbow cone, allowable pad compression, grip force, friction, release condition | Make infeasibility visible. |
| Downstream cues | Glove crease, body sway, rung sound, reflected highlight | Keep times attached to the event through revisions. |

Use native frame intervals [start, stop) for fixed-patch tests. In this example sample [47,63) only if the **same patch** actually sticks throughout. Split the interval when the grasp rolls to a different pad. Keep deliberate slides and their expected displacement curves in the ledger. Do not pass them to a no-slip audit as perfect plants. Keep a separate load curve through touch, compression, propulsion and release.

## Put the target on the surface

Use right-handed frames, column vectors and consistent distance units. Let S be the support frame in world coordinates. Its origin lies on the visible surface, +Z points out of the surface toward the actor and XY spans its local tangent plane. Choose X along the direction of travel or another persistent edge. Keep the basis continuous through reversals. An object origin at the center of a slab is rarely a good support plane.

Let C map a contact frame into support coordinates. Let D map that contact frame into effector coordinates. D includes the distance from a joint or controller to the sole or palm and the orientation of the contacting patch. Align the opposed surface normals once in these frame definitions. The world matrix E of the effector obeys

```text
E(t) D(t) = S(t) C(t)
E_target(t) = S(t) C(t) inverse(D(t))
C_at_touch = inverse(S_at_touch) E_at_touch D_at_touch
```

Capture C only after placing the contact exactly. Capturing a hover preserves the hover. Freeze C for a stuck patch, except the deliberately free axes. D can vary with roll, grip aperture and compression. If E is an IK end joint and the control has a different transform, include that extra offset. In an already placed rig with armature world matrix A, the desired pose-space matrix is `inverse(A) E_target`. Converting to bone animation channels also requires the parent pose, rest matrices, scale inheritance and constraints. Use pose-space controls or Blender's space conversion with the evaluated parent. Writing the world rotation directly to a local bone can apply the parent twice.

For a position-only contact choose a feasible effector rotation R, then set its origin to `world_patch_position − R @ local_patch_offset`, where @ means matrix multiplication. Orient a foot using the support normal and a projected heading. If that heading is nearly normal to the surface, transport the previous tangent. Use a rigid support proxy if transforms include nonuniform scale, shear or reflections. Check mirrored bones and triangle winding. Never infer the tangent yaw anew from an almost flat noisy patch on every frame.

## Wire the solve in Blender

1. Give each independently moving piece a rigid transform. Parent visible trim and its local collision proxy to it. Confirm their silhouettes meet at the patch through motion. Keep debug geometry out of the render.
2. Create an Empty at the approved contact pose. Parent it under the support and preserve its world pose at touch. For an ordinary unparented Empty, set the parent, clear the parent inverse to identity and assign the desired local matrix C. If the parent is an object with its origin elsewhere, include the object-to-surface offset. Avoid also retaining a second inverse from the UI.
3. Place an IK target under that Empty, offset to the control, and a separate pole target in a stable torso or limb frame. For a two-link leg, solve the thigh and shin to the ankle. Drive the foot orientation separately. Test elbow/knee branch, pole angle and stretch settings on both sides. Give the whole body room to move before allowing elastic bone length.
4. Keep a free target for approach and release. Drive a control from the free target before capture and from the support target during the hold. Align the two to the same world pose at capture. For a `Child Of` constraint establish its inverse at the switching pose, with other influences isolated, and check that the evaluated matrix stays unchanged. A keyed control under a new parent needs its local keys recomputed.
5. Blend only the unconstrained approach and exit. Keep full enforcement throughout a marked plant. Blending two valid IK solutions by joint rotations can move the patch off the surface. Blend the desired unconstrained motion first, then project the occupied patches back to their supports and re-solve.
6. At release, match both world pose and outgoing velocity unless there is an intentional impulse. For an IK/FK switch, transfer evaluated joint matrices to the incoming controls including pole and twist. Inspect a sample on either side of the switch. Make influence switching explicit at subframes. An interpolated switch spread across a shutter can create a ghost limb.
7. For interchange, bake evaluated motion on a copy at an adequate rate. Keep the native rig and named set anchors. Remove duplicate motion sources from the export copy and test the exported skin in the target viewer. Check any engine root motion removal against the set's trajectory.

## Transfer weight without losing the anchor

A wide foot can roll around the heel, lie flat, then pivot around the ball. Give each phase a different active patch. Where two patches overlap, use the current material position of the incoming patch to seed its anchor and reconcile foot orientation and thickness. Release the rocking edge before forcing the next pivot. Check the unpinned sole corners too. A grounded center with a buried toe reads as a soft or shrinking shoe.

For simultaneous contacts solve the shared body first. For each chain of lengths a and b, place its root at distance d from the endpoint with `|a − b| < d < a + b` plus a margin for joint limits, the shape of the limb and preferred bend. Intersect the feasible regions while accounting for pelvis or shoulder orientation. If they do not intersect, move the body, shorten the overlap, reposition a support or re-stage the action. A moving pair of platforms can become mutually unreachable during a long hold.

Check force plausibility independently. In inertial coordinates, total required contact force is `m(a_COM − g) − other_external_forces`. Its distribution must also produce the change of angular momentum about the center of mass. A simple unilateral contact can push along the normal. It cannot pull. Its friction bound is approximately `|F_tangent| ≤ μ F_normal`. A hooked grip, adhesive pad or powered clamp has different bounds. A slow balanced pose on level ground can use the projected mass center and support polygon as a first check. A sprint, wall contact or inverted hold needs acceleration, moment arms, friction and available grip strength. A pose-only solve does not establish force feasibility.

During transfer, keep the outgoing patch occupied as long as it carries force. Let load approach zero while a new support takes over, or leave an actual flight interval. Show the change through the joints nearest the contacts, trunk and carried equipment. Use authored load curves as artistic estimates when force is unknown. A measure of skin compression alone does not identify the actual force.

For a moving support with world position s, rotation R, angular velocity ω in world coordinates and local feature position r, the departing material point has velocity

```text
v_point = ds/dt + cross(ω, R r) + R dr/dt
```

Add an intentional push or local release motion where justified. This is a **point** velocity. Differentiate the effector target including its lever arm for wrist velocity. Use the actor's whole-body momentum at takeoff for flight. During an unsupported arc, solve in inertial coordinates. A station's apparent gravity from rotation does not act as a constant gravity vector on a detached body in inertial space.

## Let one system own each prop

| Situation | Solve direction | Switch test |
|---|---|---|
| Door with a hinge and latch | Animate one hinge angle and the latch travel. Compute the grip from the door. Solve hand, shoulder and body to it. | Hand stays clear of the frame as the hinge changes its normal. Unlatch before the door moves. |
| Two-handed tool | One object carries two sockets. Drive it with an independent master or one leading hand. Solve the follower to its socket. | Measure both hands, check tool torque and wrist twist, and end the follower plant if it slides to regrip. |
| Pick up and set down | Table owns the initial placement. Match the grasp before transferring ownership to the carry control. Match the base to the destination before releasing. | No double parenting, no velocity discontinuity at the lift, no residual hand drag after release. |
| Object passed between actors | During shared contact use one prop trajectory and two independent IK goals. Transfer the trajectory to the recipient after the giver releases. | The prop stays continuous when the leading character changes. |
| Hanging or climbing | Grip positions drive shoulder reach and feasible torso swing. Feet supply push or friction only while occupied. | Check grip clearance, armpit compression and the catch before the next pull. |

If a prop is constrained to a hand that simultaneously follows the same prop, break the cycle. For a tightly coupled mechanism solve outside the live dependency graph, iterate to a residual tolerance, then cache the shared transform for both rigs.

## When the set gives way

**Authored compliance.** Set a displacement curve along a defined direction in response to estimated load. Clamp travel to mechanical limits. Evaluate the displaced surface before placing the contacting pad. Time the rebound after unloading and let loose trim or liquid continue moving. A collision plane fixed above a sagging cushion creates a visible gap.

**Simulated compliance.** Choose whether the actor is kinematic or shares feedback with the support. For a light suspension, a first model is `m_eff x'' + c x' + k x = F(t)` measured from equilibrium. Use known travel and recovery time to estimate stiffness and damping. Substep or use a stable integrator and check convergence at half the time step. For strong feedback, alternate load estimation, support update and body placement until contact and momentum errors settle, or use a coupled solver. Never drive two live dependencies from each other's current transform. Store the cache, initial state, preroll and simulation revision.

**Flexible surfaces.** On a stable triangle bind a point with three barycentric weights that sum to one. At each sample recompute its position and normal from evaluated vertices. Keep the tangent continuous and detect inverted, degenerate or reindexed faces. Place the origin directly at the intended anchor. A tangent-plane audit is local. On a stretched net or curved shell, also measure separation from the same barycentric point and test intersections against the full surface. A sliding contact needs a path across faces, persistent surface correspondence and prescribed relative speed.

**Cracks, breakage and separation.** Split the ledger when ownership changes from intact world to loose piece. Retain the last intact world pose and velocity. Continue the attachment on the fragment only while believable. Mark the actual detach in the performance, then time secondary debris and sound. Clear obsolete simulation caches before rechecking.

## Worked handoff

A courier moves from a translating carriage onto a turning maintenance platform. At hand release the platform origin moves at (2,0,0) m/s, its angular velocity is (0,0,0.5) rad/s and the grip is currently (0,2,0) m from the axis in world coordinates. A fixed grip on the platform travels at (1,0,0) m/s at this instant. Freezing the hand in world space loses about 42 mm of alignment in one frame at 24 fps. Inheriting only the platform origin velocity produces an error of similar magnitude in the other direction.

1. Block the last foot on the carriage. Place the incoming handhold on the turning platform at the **future catch time**. Check the direction of arrival against the surface normal.
2. Find the overlap when the foot and hand can both reach. Enter with relative wrist velocity near zero for a gentle grip. For a hard catch, absorb the velocity change in the shoulder and trunk over visible travel.
3. Keep the foot in carriage space and the hand in platform space. Accelerate the torso across them. If the supports separate too quickly, release the foot earlier and let the hand carry the swing.
4. Place a receiving foot on the platform before the hand leaves if the action calls for a supported finish. Carry the grip's velocity into the free wrist motion. Show the transfer in a locked side view and a platform-mounted view with a stationary background landmark.
5. Offset the platform timing by a few frames on a test copy. The hand should keep following the platform while the reach or catch timing may now fail. A useful diagnostic exposes both outcomes.

## Verify the interaction

Run the [Blender contact lab](../scripts/contact_lab.py) from the skill directory to compare a deliberately world-locked endpoint with a moving-support solve. It creates a small disposable rig in a fresh background process.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/contact_lab.py
```

For production, sample the evaluated surface and compare the trace to the ledger. Use the [Blender sampler](blender-tools.md) or convert native observations to the [motion data format](motion-data.md). If only joint positions are available, report joint drift and leave surface contact unverified. Inspect the worst excursion, total slip path, signed normal error, point coverage and intended contact location. The motion audit measures drift from the first observation. A planted foot can stay consistently **beside** the intended spot. Position the support origin at the approved feature and read `tangent_radius_m` for absolute tangential offset. Check containment inside the finite support separately.

Repeat after changing skin weights, muscle shapes, clothing, displacement, support bevels, rig scale, timing, scene assembly or export. Protect actual bearing patches in corrective masks, then test their margins for folds. A volume correction can restore thigh width and simultaneously create an intersection with a railing. Sample the whole swept limb and armor with [clearance checks](world.md), including shutter times. Compare contact shadows and sound onset against the measured touch. Keep a clean diagnostic shot even when the final edit cuts elsewhere.

### Choose a camera and an error budget together

Mount a diagnostic camera to the support so a visible surface mark stays fixed. Film normal to the surface to reveal travel across it. Film almost parallel to the surface to reveal separation. Hold a third camera in inertial space when judging whole-body momentum. Keep motion blur off for measurement and on for the final visual comparison. Frame a real patch of the rendered surface and an edge of the contacting limb.

Set a geometric tolerance using actual interlocking clearances, compression and material thickness. Separately estimate what is visible. For a flat feature parallel to the image plane, world width per pixel is approximately field width at the contact divided by image width in pixels. At 200 mm across 1,600 pixels, 1 mm perpendicular to the optical axis spans 8 pixels. An error along the optical axis can remain hidden. For perspective or varying depth, project the measured and intended world points through each evaluated camera and compare screen coordinates. Do not waive a physical intersection because one projection obscures it.

A transfer test used six rigid pads on a panel at a 2 m radius, with centers and four corners sampled 49 times. One misplaced world lock on a 2° turn gave 69.66 mm of tangential drift and 10.57 mm of separation. The opposite turn produced 8.13 mm of penetration. With panel-relative attachments both errors stayed below 0.001 mm in both directions. Projection into a panel-mounted face-on view exposed about 557 pixels of drift. The profile revealed about 80 pixels of separation. This checked coordinates and camera visibility on synthetic geometry. An articulated robot also needs reach, grip, load and joint-limit tests.

### Look between keys

Interpolation of baked joint rotations can curve the endpoint path even when every keyed pose satisfies contact. During Weir's first right-fist vault, a fixed point on the evaluated gauntlet moved at most 0.098 mm in the platform plane from its initial position at whole frames 119–153. At quarter-frame sampling the maximum excursion was 1.38 mm at scene frame 152.5. Net drift was below 0.001 mm in both runs. The accumulated tangential path grew from 0.23 to 23.33 mm as small reversals became visible. These are different quantities. The feature was chosen near the intended grip at frame 132. It describes one moving surface point.

If the excursion matters at delivery scale, keep a live constraint through exposure time or solve additional keys in intervals with the largest mid-key error. Track the same point before and after export. Test **between the new keys** as well. Increasing the frame count by resampling the old interpolation alone preserves its error.

## Fast action across a portal, a moving creature and a projectile release

In a video-first project, first check whether a viewer can follow the action at full speed with the sound off. Include both ends of the jump, the creature's bank, the separation of the projectile and the point of impact. A close view of a loaded weapon establishes intent. It cannot establish that a shot happened in the air. Keep a wide silhouette showing the weapon, both feet clear of support and the departing bolt together. Scrub across the release to check for doubled or reversing projectiles. Reserve a few frames of visual and musical quiet for the aim. Accelerate elsewhere. Distribute effects on actual contacts, with separate sounds for stone and moving armor. Preserve a lossless effects stem and a separate score.

For each edited segment keep its source, source and film frame anchors, frame origin, rounding convention and any horizontal flip. Matching screen direction by mirroring can switch handedness. Unmirror before inferring joint labels, aiming axis or side-specific costume details. Independent generated takes are separate performances, even if the same character reference was used. An internal change of viewpoint may also be a cut. Track only continuous segments. Flag occlusion, drawn smears, disappearing grips and uncertain contact frames. Establish a single canonical prop and grip for reconstruction.

The following are design and test instructions for a later 3D solve. Image continuity alone does not validate them.

1. Define a rigid mapping between entry and exit portal frames, including the facing convention. Transform the body, prop, scarf and their velocities through the same mapping at the crossing. For moving portals, subtract the entry surface velocity at the crossing point before rotating velocity and adding the exit surface velocity. Split root motion and any shutter spanning the change of space. Never interpolate a world-space path across the intervening buildings. During a visible partial crossing, clip each side in its own space. Restart or transform simulation history and motion vectors so the scarf and trails do not stretch across the map.
2. On a banking creature, pick the actual plate or deforming triangle bearing each sole. Track a point fixed to the plate, or fixed barycentric coordinates on persistent topology. Fit toe roll and ankle bend against the local normal. Test for sliding and penetration throughout exposure. At push-off, inherit the velocity of that point, including rotation or deformation, and add the character's relative takeoff velocity. Check that the flight still reaches the target ledge after changing the bank.
3. Keep one rigid bow frame and solve the support hand against its grip. Account for muzzle motion when aiming at a moving target. Parent the projectile to the rail until release, sample its world pose and velocity there, then transfer control once. Check clearance from the support fingers, scarf and head. Place the hit on the moving target at arrival. Apply recoil through wrists, elbows and shoulders. Check a side view for the flight arc and a front view for silhouette and joint volume.
4. Mark where time expands for emphasis. Solve flight and impulses in continuous scene time before applying editorial timing. Test the original-speed action without cuts. Keep sound, fragments and shadows aligned to the retimed events. For the landing, distinguish first toe touch, any short rebound, the load-bearing crouch and the intentional skid before testing for unwanted drift.

### A planted foot at the edge of a finite support

In a 30-second chase, 55 running stance groups passed the toe drift test. The reopened file revealed that on the last uphill step the front pad overhung the end of the ramp. The heel, which did have stone under it, rose about 14.5 mm as the character started to push off. The stationary toes were pressing against empty space. Extending the deck by 246 mm horizontally at the same grade fixed the contact. Recasting onto the final route and moving wing found support in all 235 checked half-frame samples. Maximum toe excursion was 0.064 mm on the moving wing. Other paw probes penetrated to 1.15 mm. Treat these figures as observations from that shot.

- Extract heel and ball vertices on the evaluated sole. Follow the same rigid material points in the support frame to measure drift. Cast short rays in both normal directions to the **finite, rendered** support. Record nearest signed separation for each probe, support identity, missed rays, deepest penetration and distance of the closest pad. A single hit under the heel cannot validate a push from the toe. Include adjacent frames on either side of takeoff.
- At a transition from an incline to a banking wing, compare the whole actor with the moving plate meshes before boarding. A correct pose on the first supported frame can hide a wing passing through the torso two frames earlier. Consider changing the bank and approach of the mount. Then repeat the camera obstruction check on the reverse view.
- During a fast weapon turn, test the changing arc of the limbs, both projecting bow tips, the muzzle, belt and raised thigh. Tuck a long ear, arc a hand outward or change a shoulder's rotation before adding arbitrary translation to the wrist. Retest reach, finger grip, pose and clearances after each change.
- Isolate procedural elements with separate random streams or cached geometry. Extending a ramp by a few centimetres can change the number of flagstones and the random sequence used to build an entire skyline. Compare geometry groups and animation arrays before and after. Rerender all views and reopen the exact exported file after editing the final deck.

### A trailing accessory and a timed obstacle

Measure when the last part clears, including after the head or controlling bone has passed. In one gate run, the body and hair cleared the moving teeth but longer silk bands caught them. Raising the intermediate catch on the two-stage shutter preserved the final slam time and left 56 mm of sampled clearance. Choose a change compatible with the mechanism and the scene. A shortened tail, altered flutter or earlier approach may be more appropriate.

- Test the animated accessory triangles against the finite obstacle in relative coordinates. Refine the intervals around closest approach to several subframes per frame. Include padding for thickness, interpolation and motion blur. Report the smallest measured gap, its time and the sampling interval. A distance from vertices alone can miss a face crossing.
- After a set edit, check both phases of the obstacle, its secondary debris and the collision sound. Test the accessory again over the full route, across abrupt changes of speed or orientation. Keep separate checks for the body, the scenery and self-intersection.
- For a banner driven by paired sine and cosine displacements with coefficients a and b, the excursion along one axis is bounded by √(a² + b²). Sum the bounds for distinct frequencies and check the closest possible approach to the camera path. Then inspect projected silhouettes for distracting overlaps even where physical clearance is ample.
