# From footage to a performance you can film again

Use this reference when designing a study, fitting motion to an image sequence, or deciding whether two views describe the same action. For a native pose track or rig, take the available transforms directly and use projection only where images constrain the result. A screenshot of a defect locates a symptom and supplies no motion on its own. Choose how closely to match the source before spending effort on reconstruction.

[Design the study](#design-the-study) · [Choose tools](#choose-tools) · [Record observations](#record-observations) · [Fit cameras and motion](#fit-cameras-and-motion) · [Review the reconstruction](#review-the-reconstruction)

## Design the study

Decide whether the assignment calls for a reconstruction, an interpretation, or an original performance. A reconstruction should retain the supplied rhythm, framing and visible events. An interpretation can change an infeasible grip or stride while preserving the gesture. For original action, write down what the performer wants, what gets in the way, and which decisions the audience should see. Keep decisions about invisible motion open until the set and character have dimensions.

Give the individual a few observable habits. A cautious climber tests a surface before loading it. A warrior wearing one heavy shoulder plate might present that shoulder to danger and draw the exposed arm into a guard. Test a counterexample such as crossing the same obstacle from the other side. If all that changes is the sign of a rotation, the performance may be missing its asymmetry. Species, mass, equipment, training, injury and intent contribute differently. An invented species has no universal gait.

If making references, establish identity in a neutral view with the joints visible. Record silhouette, limb lengths, dominant side, scars, armor placement, grasp surfaces and structures that should remain rigid. Request a wide, unbroken study of a single action with a visible approach and recovery. Keep the moving parts and any surfaces they touch in frame. Add a close study when the face or grip matters. If multiple generated clips disagree, choose one authoritative timing sequence per action. Preserve alternate gestures as possibilities instead of blending incompatible performances.

Decide early what a second angle must accomplish.

| Available views | What they support |
|---|---|
| Synchronized views of the same movement, with camera geometry | Triangulate jointly visible features. Check time alignment, baseline and reprojection in each view. |
| One moving camera | Recover static scene geometry from parallax where possible. Moving limbs require additional constraints. |
| Independently generated or reenacted views | Compare silhouettes and gestures. Match action phases by contact events. Treat each view as a separate observation. |
| Several cameras on one animated stage | Inspect hidden motion and render synchronized alternatives. These views depend on the same reconstruction. |

## Choose tools

The following distinctions come from the Weir orc study. They describe what was actually used there. Pick the smallest set that resolves the current uncertainty. Check current access, version, license, hardware and cost before adopting any external service or weights. A public adapter repository may use a separately licensed model.

| Tool | Contribution in the study and when to choose it |
|---|---|
| Seedream 5.5 and Seed3D v3 | Supplied the original design image and textured mesh, respectively. Check proportion changes between the two, inspect the mesh from behind and measure the final rest geometry. |
| Muse Video 2 through fal | Supplied the initial eight-second action and three ten-second studies. Their events, expression and movement informed an authored longer performance. They were independent takes. |
| [Apple Vision](https://developer.apple.com/documentation/vision/identifying-3d-human-body-poses-in-images) | Ran separate 2D and 3D requests. Use `VNDetectHumanBodyPoseRequest` to check image locations and `VNDetectHumanBodyPose3DRequest` for a human pose hypothesis. Check whether height was measured or assumed. Hip-relative joints alone cannot determine travel. |
| [SAM 3D Body](https://github.com/facebookresearch/sam-3d-body) | Checked three difficult poses. Use the model’s [landmark definitions](https://github.com/facebookresearch/sam-3d-body/blob/main/sam_3d_body/metadata/mhr70.py) to compare joint angles with a target rig. Check occluded limbs against the obstacle. |
| [ComfyUI-MFM](https://github.com/alisson-anjos/ComfyUI-MFM) and [Google GNM](https://github.com/google/GNM) | Ran the [GLR landmark adapter](https://github.com/alisson-anjos/ComfyUI-MFM/blob/342f8514b977938a80e21ffb2bbe223c2c9d0759/gnm_predictors.py#L669) and fitted a neutral [GNM head](https://huggingface.co/google/gnm-v4/blob/main/v4_0/gnm_head.npz) for orientation. The full-body MFM fitter and GNM Body were reviewed only. |
| Blender | Held the authoritative skeleton, contact geometry, animation, cameras and editable playback. The production used custom facial responses to growls and breath. |
| [ActionMeshV2](https://github.com/facebookresearch/ActionMeshV2#input) | Reviewed only. Consider it for motion of a surface aligned to the first frame. Inspect whether its deformation nodes correspond to anatomical controls before retargeting. |
| [MetaHuman IK retargeting](https://dev.epicgames.com/documentation/metahuman/create-a-custom-ik-retargeter) | Reviewed only. Useful for compatible Unreal skeletons. Refit chain lengths, reach, hand orientation and support after transfer. |
| [NVIDIA Audio2Face-3D](https://github.com/NVIDIA/Audio2Face-3D-SDK) | Reviewed only. Consider it for speech with compatible facial controls. Test lip closure and mapping around altered jaws or teeth. |
| [Retake](https://github.com/ilkerzg/retake/blob/main/docs/pipeline.md) | Informed the idea of filming one reconstruction from another camera. Its pipeline was not run. A generated result guided by a render may still change the action. |
| [Nightglass Kestrel](https://github.com/kevintngo/nightglass-kestrel) | Informed the use of shared timed events for animation, sound and effects. No Kestrel animation or asset was imported. |

## Record observations

Record source file identity, decoded presentation times, resolution, rotation, pixel aspect, crop, lens assumptions and any edits. Keep a mapping from source time to scene time. For constant rates, source frame index `i` starting at zero maps to scene frame `1 + i × scene_fps / source_fps` before any retiming. Preserve fractional times. Use timestamps for variable-rate video. Reconcile a final edit against the scene timeline before labeling a problem by frame number.

For each landmark retain the subject, anatomical side, feature definition, image coordinate and coordinate convention, confidence or expected error, visibility and origin of the reading. Undo letterboxing, mirroring and crop transforms before combining measurements. Track stable asymmetric features through overlaps. A subject’s right hand can appear on either side of the image. Reject identity switches and missing detections explicitly. Filling gaps with zero or whichever person has the highest detection score can produce violent motion.

Annotate the frames that disambiguate the performance. Mark the last airborne sample, first support, deepest compression, release, apex and next contact. Draw the point the viewer can see. The knuckles of a closed gauntlet and the wrist pivot are different points. Relate them by a local rig offset. A thick shoulder plate can move over the shoulder. Tag its landmarks as armor. Give hidden centers larger uncertainty and omit readings too ambiguous to label.

**Check a human estimator’s proportions before transfer.** On Weir’s design image the shoulder spans were 702 pixels in Vision’s direct 2D reading and 552 in the reprojected 3D estimate. Hip spans were 341 and 428. Uniform scaling cannot reconcile both pairs. Across 720 further source frames a 3D pose returned 682 times. That count measures availability. Both a plausible detection and a confident reading can misplace a joint under armor.

## Fit cameras and motion

1. Establish metric scale from a known distance, surveyed prop, calibrated camera baseline or the actual character mesh. If none exists, choose one plausible scale and mark it assumed. Fix one world origin and orientation. Establish a ground plane only where one exists. Monocular scale, lens and distance can compensate for each other.
2. Use static corners, the horizon, parallel edges and persistent ground features to seed the camera. Solve each cut separately. Favor one focal length within a shot unless the image supports zoom. Check background drift independently of the subject. Generated backgrounds can change shape between frames.
3. Fit a sparse camera path to a provisional pose. For each marker project its world position into the image, divide the residual by uncertainty, and use a robust loss. Start with few degrees of freedom. For a small distant subject, a scaled orthographic approximation may suffice. Test perspective for a close hand, wide lens or large change of depth.
4. Hold rigid segment lengths fixed. Specify any allowed stretch, telescoping or bending. Alternate modest camera updates with bounded pose adjustments. Allow trunk, shoulder and elbow changes before altering joint centers. During support, constrain the physical contact surface in the moving prop’s local coordinates or on the fixed ground. Separate foot roll from sliding. Penalize unnecessary camera acceleration within the shot.
5. Compare several depth hypotheses for a hidden limb. Use its last and next visible positions, the swing plane, turning direction and collision constraints. Keep a continuous solution that survives another viewpoint. A disagreement with a guessed hidden joint is acceptable when the alternative passes through solid geometry.
6. Interpolate corrections between anchors, respecting impacts and camera cuts. For orientation, use a continuous quaternion sign convention and check rotation increments. Re-solve contacts after filtering. Compare the filtered result with the images again.

In the initial Weir study, 233 manually labeled landmarks on 24 frames at 1,280 × 720 guided a small perspective camera fit and bounded pose changes. Median reprojection error decreased from 24.94 to 21.79 pixels. The 90th percentile remained 53.48 pixels. The fit preserved authored depth and foot plants. These errors describe agreement at the fitting samples.

A crouch estimate suggested shin-to-foot angles of 61° and 82°. One animated boot approached 3°. Earlier heel roll brought both near 65°. In a different shot the estimated straight legs were hidden behind a wall and would penetrate it. The revised character tucked both knees. Apply such evidence to the observed mechanism and check a neighboring pose before deriving a general limit.

## Review the reconstruction

For a close-up, first account for camera rotation. Fit rigid head orientation on comparatively stable features. Separate expression, neck motion and gaze. In Weir’s final turn, 222 landmarks around the upper face supported a smoothed yaw cue. The human jaw and mouth contours were excluded. Median disagreement with that cue fell from 5.93° to 0.91° over the sampled final second. This says nothing about absolute head orientation where camera motion is uncertain.

Review at normal speed, then inspect contact frames, silhouettes and occlusions in a stationary side view and a reverse view. Reserve some visible landmarks or an independent camera for validation when possible. Report which details were observed, estimated or invented. Keep source identifiers, timing, confidence masks and fit statistics with the editable performance. If a joint path looks sound but the surface collapses, continue with [deformation](deformation.md).
