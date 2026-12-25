# Model the actor from multiple views

Use this before a bind, after major shape edits and again after a motion bake. A correct foot path can coexist with a wrong head, a boxy coat or a hollow thigh. Run the applicable tests on the same saved asset. A rest mesh can support the first two before there is any animation.

| Test | Hold fixed | Change | Reveals |
|---|---|---|---|
| Neutral model | Pose, lighting, lens, full-figure scale | Azimuth, optionally elevation | Anatomy, garment lines, attachments, silhouette |
| Material study | Geometry and pose | Light direction, size, distance | Surface roughness, scale of detail, moving reflections |
| Performance study | One frame of the actual bake | Azimuth, then time | Skin motion, fold continuity, collisions, accidental appeal from just one view |

Orbit the asset in its native tool or use the [Blender studio turntable](turntable.md). Keep an angle and, where articulation is available, a difficult pose out of the fitting pass. Keep the first failed comparison. Removing the environment for diagnosis is useful. Restore it to judge reflections, occlusion, scale and lighting before approval.

## Establish correspondence

1. Start with the supplied geometry, dimensions or views. For an image-based fit, use front, back, side and three-quarter angles where available. Label invented angles as design choices. An orbit rendered from a candidate model reveals its shape but cannot verify unseen source detail. Add elevated views for flattened forms and low views for foot or equipment clearances. Request consistent finish, shoes, lens, pose and lighting. Keep a full-length neutral sheet and separate closer views of important regions. For a face include profile, rear hairline, both three-quarters, open eyes, a closed blink and the most expressive mouth position.
2. List the reliable view for each feature. A portrait can establish the eyes, a standing side view the chin projection, and a rear view the nape and hair. The hem in a moving shot may be airborne. Do not cut the pattern to that outline. Note body parts missing behind clothes, relative sizes that differ between views, and generated asymmetries such as different accessory counts.
3. Determine whether the inputs are synchronized, calibrated photographs, a rotating object in a single taken pose, or independent illustrations. For calibrated data retain camera intrinsics, distortion, pose times and occlusion masks. Triangulate only synchronized, mutually visible points, inspect ray angles and reject swapped sides. For independent images fit approximate cameras and compare ratios. Declare uncertain depths and the scale assumption.
4. Choose a reproducible anchor and axis such as a hinge and its shaft. For a standing subject, locate the ground at a contact landmark. For skates it can be the rocker against the ice. Measure to the same top landmark in every view. Keep separate measurements for skeleton height, sole or blade, hair and headwear. Fit each image's translation and **one uniform scale**. Never stretch a face or independently scale the lateral axis until the outlines agree.
5. Match rest, stance, shoulder and wrist orientation. Align the pelvis or other stable anchors. Fit yaw and lens using several rigid features before editing anatomy. Record the pose used to generate the neutral plate. Resting an armature does not automatically neutralize a simulated skirt, corrective keys, hair dynamics or world transforms. Where a sheet departs from the bind pose, pose a copy, freeze the draped garment at an identified quiet frame, neutralize expression and bake only the review copy.
6. Compare corresponding contours as signed offsets at named anatomical heights. Record the left and right edges separately, then width, center offset and side depth. Mask occlusions. A hand or the second leg can double the apparent width. Check one side and the opposite side where the design has asymmetry. Small views rarely support millimetre claims.

## Quantify the complaint

For example, with image Y downward, a positive value of `(rim_y - chin_y) / (chin_y - eye_mid_y)` places the visible collar below the chin. Mark the same near side of the garment rim in both images. Check the shoulder emerging behind the chin, notch, visible nape, tip of the chin in profile and ear relative to the hairline. Repeat on a raised chin and a smile. If the neck still reads differently, compare collar slope and apparent yaw. Signed differences distinguish overshooting a correction from leaving the original error.

The [paired landmark tool](../scripts/compare_views.py) uses standard Python. Each view can override the common reference scale and measures. Use `axis` of `distance`, `x`, `y`, `along` or `across`. A `direction` names an oriented segment for the last two. Across projects onto its left normal in coordinates, `(-dy, dx) / length`. With image Y down and a left-to-right eye line this points downward. Use the same projection on the normalization distance. Mark invisible points `null`. A missing datum cannot pass a test.

Save a manifest outside the skill. These numbers illustrate the sign convention.

```json
{
  "scale": {"pair": ["eye_mid","chin"], "axis": "y"},
  "measures": {
    "collar": {"pair": ["chin","rim"], "axis": "y", "review_band": 0.05},
    "shoulder": {"pair": ["chin","shoulder"], "axis": "y"}
  },
  "views": [
    {"view":"oblique exhale",
     "reference":{"eye_mid":[210,120],"chin":[200,220],"rim":[125,205],"shoulder":null},
     "trial":{"eye_mid":[396,200],"chin":[418,400],"rim":[265,450],"shoulder":[458,490]}}
  ]
}
```

```sh
python3 scripts/compare_views.py --self-test
python3 scripts/compare_views.py /path/to/points.json > /path/to/residuals.json
```

This example gives −0.15 in the reference, +0.25 in the trial and a discrepancy of +0.40. Read the missing count. Set each review band from repeat annotation error, crop resolution and design tolerance. A small residual can hide a poor profile. A roll-compensated measure still depends on yaw and pitch. Check the actual contours in a strip alongside the numbers.

## Change the shape in 3D

| Symptom | Independent observation | Candidate change |
|---|---|---|
| Long neck | Jaw overhang and ear position in profile, nape in back, shoulder and collar in the portrait | Cervical length and inclination, head origin, trapezius and collar pattern |
| Broad shoulders | Acromion landmarks, shoulder caps and jacket padding seen from above | Separate ribcage width, clavicle span, sleeve cap volume and arm posture |
| Hollow or bulky thigh | Paired width, single-sided profile depth, knee adjacent to independently moving opposite leg | Reshape the rest cross-section, then check influences and bend compression |
| Bell-shaped garment | Waist and hip width, distance to the widest fold, fore-aft depth, high and low hem | Circumference at successive pattern heights, grain, bending stiffness, collision thickness and drag |
| Floating or buried decoration | Raking light in profile and the reverse side of the mesh | Shared surface coordinates and motion for the backing, pin, thread and trim |

Build the shape without decorative parts first. Lay out stations along the body. Use two radii and a fore-aft center at each level. Interpolate smoothly with a monotone profile or a constrained spline. Check the tangent across neighboring stations. Sculpt landmark asymmetries and bony planes. For a humanoid, place the pelvis, clavicles, jaw hinge, elbows, knee and ankle in the fitted rest shape. Check arm span, elbow-to-waist and fingertip-to-thigh relationships **for this design**. A creature can need different body segmentation and movement entirely.

Change a region with a smooth field. To lower and advance a head, displace the entire cranium and all rigid followers together. Grade the displacement through the throat to zero on the sternum. Rebuild the neck endpoint, head origin and bind transforms. Update hair roots, eyes, teeth, ears, lashes, gaze targets, shader positions and breath emitters in the new coordinates. Transform relative expression deltas consistently. Recheck head/collar clearance across the entire movement. A portrait-camera crop cannot repair the back of the neck.

After each change compare a matched pose using the **original camera** when available. Otherwise save and reuse a diagnostic projection. When the source perspective warrants a lens or torso change, show the additional fitted view too and record it. Recompute floor height, mass estimate and rig contacts after proportion changes. Compare an unfamiliar view of the same frozen pose before committing a render budget.


## Cut, attach and animate clothing

For each garment write down the intended material, pattern pieces, rest shape, attached boundaries, free parts, lined edges, closure locations and allowed contacts. Separate each role in the asset.

| Layer | Construction | Must follow | May move independently |
|---|---|---|---|
| Soft anatomical form | Cloth-covered body cage or anatomical surface | Bone and corrective deformation | Local load or muscle response |
| Close-fitting shirt, leggings, fitted jacket | Continuous shell across moving seams, regular bend loops | Body motion and distributed attachment weights | Axilla, elbow, knee, waist and scapular folds |
| Skirt, cape, straps | Tailored panels or a coarse simulation shell with a mapped render surface | Pins, waistband, clasp or strap anchors | Hanging folds, flare, drag and residual motion |
| Boots, armor and jewelry | Rigid islands with a patch or socket per part | One coherent transform per rigid piece | Tongue, laces, flexible uppers, secondary accessories |
| Trims | Curves, raised piping, separate inner facing and stitching | The same field as the material underneath | Only untethered ends |

### Pattern and fabric

- Establish the waist join, center front and back, hem heights, sleeve cap and armhole before adding gathers. Give set-in sleeves and the underarm gusset continuous topology. Preserve clearance over the kneecap at maximum flexion. Place enough loops around collars and shoulder caps to let the curvature change without a corner.
- Compare depth separately from width. Subtracting the same percentage in each direction can ruin the front while barely correcting the back. Recut successive radii, height, opening, asymmetry and rest pleats. For loose cloth, simulate the actual settled pose before judging the pattern. The flat cut and final hanging silhouette differ.
- Build paired ridges and valleys. Place compression on the shortening side, longer tension lines toward attachment points and lower amplitude away from stress. Neck, elbow, inner knee, scapula and waist often need different responses. Use gravity and the seam direction to distinguish vertical drape from compression. Preserve a quiet region between folds.
- Carry a UV or rest-position attribute through deformation. Set physical frequencies for weave, nap and wear. Prefer broad pile and tension at silhouette scale, threads at close range, and filtered roughness when a thread falls below a pixel. Check that the dye, grain, seams and lining stay attached in motion. A too-shiny uniform rim or synchronized rows of folds can make wool look like molded rubber.
- Assign skin, velvet, metal, lining, leather, ice and glass their own response to the same light. Compare a moving softbox, a small edge light and the actual environment. Inspect a decoded frame at delivery scale. Reduce noise and unstable detail that causes shimmer. Avoid a second layer of painted shadows on physically lit geometry.

### Coupled skin and cloth at a contact

Compute closeness in the relevant body frame. Blend a shared field over the interface. Inspect both surfaces after deforming them together.

**Standing collar.** Match the throat's blend between the head and lower neck at the rim. Fade vertically toward the sternum and laterally before the sleeve cap. Interpolate through the garment thickness. Transform seam, facing and binding points with the same function. For a stiff collar transfer only the minimum bend that prevents penetration, and permit sliding or change the opening if it begins to twist like skin. Check chin-down, sideways and head-back poses including the hidden rear edge. Compare thickness before and after using the actual mesh. A closed neckline in neutral cannot establish moving clearance.

**Underarm.** Express the upper-arm centerline in the chest frame. Compute continuity-preserving activation from its proximity to the side and its elevation. Identify sweep-back separately from a hanging arm. Pull the side panel just inside the contact. Flatten the sleeve cross-section in the direction of pressure, expand perpendicular to it and shift its center outward slightly so the outer contour barely changes. An affine cross-section scaling by `s` and `1/s` preserves area for a simple ellipse. An angularly varying or blended field needs a fresh volume test. Taper the effect along the sleeve. Preserve breath expansion and elbow gather. For a rigid plate, move the mounted part or change the fit.
  
**Knee and thigh.** Isolate cross-leg weighting and physical intersections first. Inspect articulated shape in front and in profile. Use the [deformation guide](deformation.md) for capped cross-sections, twist and volume compensation. A volume-preserving squeeze can still enlarge the opposite axis enough to enter a neighboring boot or skirt.

### Simulated pieces

1. Use real world scale and a stable subframe time step. Specify stretch, shear and fold resistance separately. Pre-roll until the opening garment hangs under gravity. Animate colliders in precisely the same timebase as the body. Deliberate soft pins may allow a waistband to ride slightly inside an overlapping top as the knee rises.
2. Keep proxies inside the visible body envelope with an explicit clearance allowance. Check the fit in the worst pose. An oversized hip proxy can create a bell shape. An undersized thigh proxy lets the skin pierce the skirt. Include attachments and hands. Collision projection after every constraint iteration may be necessary.
3. Calibrate damping with the spin entry, opening and stop. Preserve asymmetry from wind, the weighted leg and cut. Check flare, folds trapped above a knee, sudden side changes and residual motion after braking.
4. For a compact editable bake, express the drape in the pelvis or garment frame, subtract the rest shape and fit a low-rank basis to representative displacements. Animate the coefficients on one timeline. Inspect peak as well as RMS reconstruction error and compare it with the smallest clearance. Repeat collision tests on the reopened asset **after** compression, subdivision, thickness and key interpolation. A tiny average error can hide a single visible puncture.
5. Report sample rate, included surfaces, omitted parts and intended touches. Test shell against body, crossed limbs, shell against itself and gloves against shell. Exclude adjacent faces in a self-test, then inspect seams and rolled edges separately. Triangle intersections can miss a fully contained object or contact between samples. Use signed distance or continuous collision checks where the clearance is smaller than a substep's motion.

## Choose a reconstruction method

Use the representation needed at the end. Verify the current model card, access, use restrictions and export type before each new project.

- [SAM 3D Body](https://github.com/facebookresearch/sam-3d-body) provides a human body prior from one image. Test body proportions and left/right on a held-out angle. Build cloth and equipment separately.
- [Hunyuan3D-2mv](https://huggingface.co/tencent/Hunyuan3D-2mv) supports multiview shape generation. Compare silhouette and parts with an explicit fit before transferring details. [TRELLIS](https://github.com/microsoft/TRELLIS) also offers a multi-image example and identifies limitations of its conditioning method. Reject fused thighs, hidden hand duplicates or seams that melt into the torso.
- [GarmentCode](https://github.com/maria-korosteleva/GarmentCode) specifies parametric sewing patterns. Consider it when a reusable cut, consistent dimensions and a fabric simulation matter. Check pin locations, open edges and seam lengths before draping the result.
- Use [model trials](model-trials.md) to decide when a learned facial shell, motion estimator or manually constructed form is more useful. Use a single recovered part where it succeeds. Record which inputs were actually used. A model named in research is a candidate until its output passes the local comparison.

## What to keep

Keep the views that reveal the fit. For an animated costumed figure these can include a neutral three-view plate, an unseen oblique view, a cloth or joint close-up, a fixed-pose orbit and playback in the set. Include the pre-correction crop, final crop and reference with the same scale and labels. State deliberate differences and remaining issues. Verify the native file hash against the views and any checks. Repeat the measurements if the camera, drape, geometry, weight field or animation changes.

