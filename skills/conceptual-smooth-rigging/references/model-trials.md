# Decide whether a new model improves the performance

Choose an observed failure or a specific unknown. Check that a candidate accepts the available evidence and returns the quantities needed for the test. A model’s joint names, scale, coordinates and timestamps can differ even when the file format matches. If the skater travels along the wrong arc, investigate camera motion and root travel. If the arc looks right but the skate digs into the ice, inspect the actual blade. If the lips stay sealed through an exhale, inspect the facial controls before changing the tracker.

[Plan a trial](#plan-a-trial) · [Two candidates for movement](#two-candidates-for-movement) · [A measured portrait study](#a-measured-portrait-study) · [Build a close-up that survives a turn](#build-a-close-up-that-survives-a-turn) · [Retain useful findings](#retain-useful-findings)

## Plan a trial

Research new methods when the current pipeline fails an important test, the task introduces unfamiliar anatomy or interactions, or a dependency’s terms or capabilities have changed. Look first for the authors’ project page, implementation, weights, license and a demonstration close to the requested task. A sports highlight can conceal a poor trajectory behind camera cuts. Find out what was measured, which inputs were available and how much of the result was manually refined.

1. Define the decision in advance. For example, decide whether a world-space estimator can recover the direction and timing of a turn more reliably than manually fitting visible joints. Choose a short difficult excerpt and a different excerpt for verification.
2. Preserve the working baseline, input version, timebase, calibration, rig dimensions and contact schedule. Label observations and uncertainties. Compare the same features under matched conditions. For motion, align times and joint definitions. For a static fit, use corresponding features and matched views. See [reference fitting](evidence.md).
3. Check permission and feasibility before execution. Review code, checkpoints, underlying body models, source footage, service retention and release rights separately. Estimate download size, memory, compute, setup time, cost per attempt and manual cleanup. Keep registrations, paid runs and external transfers within the user’s authorization. Stop if any necessary right or resource is missing.
4. Change one stage at a time. Compare untouched baseline, raw predictions and the constrained result on the target character. If the downstream solver rescues a bad prediction, credit that solver. Retain the simplest route that passes the important checks.
5. Assess the new view, extremes and adjacent samples. Record a median, a tail error and the worst visible frame. Report missed frames and rejected predictions. A better average can conceal one conspicuous jump or reversal.

## Two candidates for movement

These approaches were **reviewed only**. Neither produced the Iria performance or the facial results below.

### GVHMR for travel with a moving camera

[Shen et al., GVHMR](https://zju3dv.github.io/gvhmr/) estimate human motion from monocular video using gravity and viewing direction. Camera rotation, image features and a tracked subject inform global orientation, root velocity and estimates of which joints are stationary. This addresses an ambiguity left open by hip-relative [Apple Vision body poses](https://developer.apple.com/documentation/vision/identifying-3d-human-body-poses-in-images). In the earlier Weir study, direct 2D shoulder span and reprojected human 3D span differed by 21%. A human body model still needs proportion checks on an unconventional character.

**Check eligibility first.** The [project license](https://github.com/zju3dv/GVHMR/blob/main/LICENSE) reviewed in December 2026 requires registration for organizational or commercial project use and excludes commercial animation production for entertainment. The [installation guide](https://github.com/zju3dv/GVHMR/blob/main/docs/INSTALL.md) documents a CUDA setup and separately obtained models, including [SMPL](https://smpl.is.tue.mpg.de/modellicense.html) and [SMPL-X](https://smpl-x.is.tue.mpg.de/modellicense.html). Recheck terms at the specific revision before planning a run.

For an eligible evaluation, fit one uncut tracking shot. Compare heading, turn count and travel against fixed rink landmarks. Align the coordinate frame once for the whole shot. Re-aligning each frame can conceal drift. Retarget to the actual skeleton and rigid boots. Compare predicted stationary intervals with visible glides. A correctly loaded runner can travel several metres. Reject any correction that pins it in place or erases a deliberate brake.

### Figure Skating Simulation from Video for blade behavior

[Yu, Park and Lee, Figure Skating Simulation from Video](https://mrl.snu.ac.kr/research/ProjectSkate/Figure_Skating_Simulation_from_Video___PG2019.pdf) describe a physically simulated skater, directional blade constraints, trajectory optimization and learned controllers. Treat this as a methods paper. A reusable licensed checkpoint was not verified.

A practical first test needs no trained controller. During a clean glide, keep the loaded edge near the ice and limit lateral velocity at the occupied blade point while allowing longitudinal travel. Release the lateral constraint for a scrape, change it for a pivot and remove support on lift. Compare against an ordinary planted-foot constraint over a push, glide and brake. Inspect the path from above, the rocker from the side and the balance of the whole body. Use the [runner measurement procedure](gliding.md) to distinguish blade motion from migration of the contact point. This test evaluates the directional constraint alone.

## A measured portrait study

For Iria, an original adult skater, a seven-second generated close-up supplied 168 frames at 24 fps. A local [ComfyUI-MFM adapter](https://github.com/alisson-anjos/ComfyUI-MFM/blob/342f8514b977938a80e21ffb2bbe223c2c9d0759/gnm_predictors.py#L669) ran [Google GLR](https://huggingface.co/google/glr-v4). A rigid fit to the upper face of a neutral [GNM head](https://huggingface.co/google/gnm-v4) provided camera-relative orientation. The final rig uses interpreted timing and an independent facial mesh.

These are within-window median pixel distances between chosen landmarks in the 1,280 × 720 image. Frame numbers start at zero for this take.

| Visible event | Frames | Right lid gap | Lip gap | Mouth width | Corner lift |
|---|---:|---:|---:|---:|---:|
| Eyes open | 0–8 | 26.1 | 17.2 | 128.2 | 4.6 |
| Eyes closed, exhaling | 44–52 | 14.2 | 16.7 | 120.6 | 7.8 |
| Smile | 128–142 | 22.7 | 17.1 | 157.7 | 18.7 |

The lid signal retained a 14-pixel gap at visible closure. Calibrate both open and closed endpoints from the images. The lip gap barely changed through a clear exhale. Mouth width and corner rise gave a better indication of pursing and smiling. Use the footage to time the opening. When the crop or apparent scale changes, normalize distances by a stable facial span. Turning affects projected width even after normalization. These readings measure cues in one image sequence and contain no ground-truth facial depth.

## Build a close-up that survives a turn

A [Seed3D](https://fal.ai/models/bytedance/seed3d/v3/api) bust supplied an ear that was mirrored for the second side. Its filled eye and lip surfaces were unsuitable for the required expression. The final face used independently authored depth, a neutral frontal portrait for pigmentation, and explicitly cut contours for both eyes and the mouth.

- Mark upper and lower rims on the visible surface. Build openings bounded by those contours. Attach lashes, inner eyelids and inner lips to the same moving boundary samples. Verify that every rim edge belongs to the expected surface.
- Give the ocular surface curvature. Check closure against it at half-blink, full closure and sideways gaze. Inspect from profile for exposed white slivers. Retain catchlights from scene lights and reduce highlights baked into the texture.
- Place teeth behind the lip opening and give the mouth a dark interior. Coordinate jaw, lip corners, cheek and lower lid. Follow the subject’s timing for asymmetry. Emit breath from the animated mouth in world space and let it drift independently.
- Check under neutral light and in the final set. Iria’s portrait retained some directional shading. Her short coiled strands moved rigidly with the head. Those shortcuts need re-evaluation under reversed lighting, wind or a different hairstyle. Test native hair and material support before promising a portable export.

## Retain useful findings

Keep a compact trial record with source links, revision, permission status, hardware, cost, inputs, time mapping, measured failures and the affected control. Distinguish **reviewed**, **ran on samples**, **used in production** and **verified after export**. If a method earns a repeatable place in the workflow, retain its acceptance test and counterexample alongside the recommendation. Update reusable guidance only within the authorized scope. Keep identifiable footage, credentials, restricted model data and one-off pose settings out of the skill.

## Test anatomical sides before reconstructing depth

**Ran on samples.** We evaluated [Apple Vision 2D](https://developer.apple.com/documentation/vision/vndetecthumanbodyposerequest) revision 1 and [Google MediaPipe Pose Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker) 1.5.0 Heavy locally on CPU. The [Heavy bundle linked by Google](https://huggingface.co/litert-community/MediaPipe-PoseLandmarker-Heavy) lists Apache 2.0. The models did not generate the animation. No weights are bundled.

We sampled one skater’s original Blender performance every quarter second for 30 seconds. Both estimators saw independent, uncropped 1920 × 1080 frames. Compare each hip, knee and ankle with the corresponding projected bone pivot. Divide pixel error by the apparent length of a 1.82 m segment parallel to the image plane at pelvis depth. This keeps the scale stable in a crouch. The median covers returned points. The last two columns count missing points as failures.

| First camera, 120 frames | Returned / in frame | Median error | Within 1% | Within 5% |
|---|---:|---:|---:|---:|
| Vision | 712 / 720 | 2.8% | 5.8% | 79.3% |
| MediaPipe | 708 / 720 | 1.9% | 22.9% | 86.2% |

Mark skirt cover separately from possible self-occlusion. The depth from the first mesh hit to the joint center gives a rough indication. Tight clothing, distinct boot shapes and neighboring cues can make a hidden pivot easier to infer. Rig pivots also differ from anatomical annotations.

**Check identity even at high visibility.** In the side-on lunge, both models reversed the legs in one frame despite MediaPipe visibility above 0.98 for both ankles. After inspecting the failures we supplied the action windows and which leg supported the skater. We exchanged leg labels only when ankle ordering contradicted the known low blade in the spiral or leading blade in the lunge by over 10% of frame height. In 24 held-out reverse views of the same poses, reversing the screen direction for the lunge, the share within 5% rose from 77.1% to 85.4% for Vision and from 79.2% to 88.2% for MediaPipe. This is a shot-specific test. Recheck support changes and camera crossings before applying the rule elsewhere.

**Check stereo geometry.** With exact calibration and simultaneous views, linear triangulation of the projected pivots recovered all 144 leg points within 0.12 mm. With estimated points and corrected labels, median 3D error was 137 mm for Vision and 80 mm for MediaPipe among valid returns. Only 31% of the MediaPipe points met a 50 mm tolerance including failures. Its median error was 131 mm below a 20° acute angle between sightlines and 51 mm at larger angles in this sample. Nearly opposite cameras can have almost collinear rays.

For reconstruction, prefer a third view with useful parallax at the loaded limb. Check anatomical sides and infer contact from the actual skate or prop. Fit across time with consistent bone lengths and explicit support. Independently generated views may disagree on pose, event time or geometry. Treat those disagreements as uncertainty even when an individual landmark looks precise.

## Should a video model finish the rendered performance?

The finished rig and two cameras tied to one timeline make a useful control. If a photographic finish is also requested, keep it separate and label it wherever it is shown. Begin with one short representative shot, then test the most demanding facial or hand action. Respect the authorized service, trial count and compute limit.

**The two-input experiment.** For the skater study the first nine seconds of a continuous camera were sent to Muse Video 2 Video to Video with a station/costume reference and a facial identity still. The color input preserved most of the rig framing, but retained its synthetic surface and lost fine detail. One alternate input used a moving grayscale sketch of the same frames. Combine the original low-frequency value with dark contour accents, especially at hands, edges and shoes. Keep the figure distinct from the background even against bright windows. Use the identity still and location image to specify how the result should look. Tell the model which blade supports the weight. The sketch supplied motion and perspective but left color and photographic detail open to interpretation. Both inputs are derived from native, continuously animated 3D.

**What changed.** In 216 matched frames, use the largest contiguous section of the red garment above a red-dominance threshold for background rejection, excluding the bottom band of ice. Take the intersection area divided by union area at each identical frame time. Median overlap between guide and color-input result was 0.924. It fell to 0.816 with the sketch, while the station and lighting looked closer to the concept. The 95th-percentile displacement of the garment centroid rose from 10 to 30 pixels at 1080p equivalent scale. The interpretation of the next spin included a different camera move, with a much larger displacement near its end. These are estimates of projected color overlap. They do not verify which foot is supporting the body, physical contact, identity or depth. Reduced overlap can reflect a material or camera change as well as pose.

**Use the findings.**
- Preserve the full native performance, matched cameras and measurements. If image appearance improves but timing or motion changes, offer it as an interpretation. If preserving scene geometry is essential, restrict the finishing changes to deterministic rendering, light and color.
- Bring successful color relationships back into a reusable display grade for the native film. Check all skin tones, fabric, shadows and metallic highlights. Do not label new synthesized textures or movements as evidence of the rig's fidelity.
- Review every generated join at normal speed. A deliberate cut to a native prop or contact close-up across a discontinuity can keep an authored event at its exact time. Disclose mixed image sources and upscaling.
- Check face, fingers, boot design, which leg moves, environmental continuity and anchors against several reference poses. Assess hidden and newly exposed regions separately. Test temporal changes, including prepared, sustained and recovering motion. Two generated clips can look like alternate takes of a real event while containing different poses.


**Facial timing is event-specific.** For the seven-second close-up, three quick blinks survived the sketch treatment within about one frame at 24 fps. The generated performance reached half of its sustained smile-corner lift about 16 frames before the guide. Check pose, each lid event and the changing mouth shape separately. Strong correlation between head-turn tracks can coexist with an angular bias and different acting. Measure the estimator's bias on the rendered control with known camera and head transforms. The treated video alone cannot tell you how much of the shift comes from the camera.

