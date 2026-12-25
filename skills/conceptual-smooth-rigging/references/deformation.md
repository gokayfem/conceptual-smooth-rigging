# Diagnose and repair a deforming character

Use this reference when a joint pinches, limbs appear joined, armor stretches, or a good Blender pose breaks after export. Inspect the deformation on fixed bone motion first. Changing animation and surface together makes the source of the problem hard to identify.

[Inspect the rest mesh](#inspect-the-rest-mesh) · [Build and test the bind](#build-and-test-the-bind) · [Choose a corrective](#choose-a-corrective) · [Use Stride Skin](#use-stride-skin) · [Call the numerical API](#call-the-numerical-api) · [Validate and export](#validate-and-export) · [Twisting joints](#unfold-skin-over-a-twisting-joint) · [Whole-body checks](#check-deformation-across-the-body) · [Repair an action](#repair-a-complete-action)

## Inspect the rest mesh

Make an independent copy. Record the bind pose, object transforms, unit scale, skeleton hierarchy, vertex order, UV seams, material boundaries, shape keys and active modifiers. Capture the failing pose from the intended camera, below and in profile. Turn off secondary deformation on the copy and move just one joint.

| What moves or connects | First intervention |
|---|---|
| A continuous sheet runs between otherwise independent limbs in rest. | Trace the connected faces. Identify intentional cloth, webbing or membrane before cutting. Rebuild both sides of a genuine fused surface and transfer UVs and keys. |
| Moving a limb pulls a disconnected patch on the other side. | Inspect weights on both sides of the fold and any seam duplicates. Check helper and ancestor influences. |
| The stationary limb stays put but the moving joint loses width or twists sharply. | Inspect joint centers, rotations, blending and posed section areas. Try a helper joint or local corrective. |
| Two intact surfaces cross only in motion. | Identify the contacting faces. Adjust the pose, guard placement or local clearance while preserving required supports. |

Use connectivity within an anatomical region. A continuous trouser crotch legitimately connects both legs above their independent movement. Restrict a path search to below that join. A resting foot may cross the body midline. Determine ownership from the chain and connected surface. Coincident points can be UV duplicates, contacting thighs, the inner and outer layers of a garment, or armor touching flesh. Share weights across a verified seam. Global proximity welding can turn an innocent contact into a bridge.

If repair changes topology, retain a donor copy and explicit vertex correspondence. Trim the spurious faces, create the missing inner surfaces, inspect winding and thickness, and rebuild any moved seams. Remap all affected shape targets before reconnecting facial or body animation. A shape key requires a position for every vertex. [Blender shape keys](https://docs.blender.org/manual/en/5.2/animation/shape_keys/introduction.html)

## Build and test the bind

Place pivots inside the actual volumes. Establish opposing rotation directions and consistent local axes on mirrored chains. Check a neutral stance, one isolated bend, opposite strides, an extreme reach, twist, compression and recovery. Inspect from both sides with a checker texture. A drifting joint center often produces stretch on one side and compression on the other.

For linear blend skinning, a vertex follows the weighted sum of rest-to-pose joint transforms. Keep weights nonnegative and normalized. Establish reliable ownership first, then smooth locally along the surface. Preserve groups outside the edited region, restore exclusion masks after smoothing, and normalize after limiting influences. A nearest-face transfer can cross to the wrong limb. Restrict the donor and interpolate from reliable samples over uncertain regions. [Blender weight tools](https://docs.blender.org/manual/en/latest/sculpt_paint/weight_paint/editing.html) · [Robust Skin Weights Transfer via Weight Inpainting](https://dgp.toronto.edu/~rinat/projects/RobustSkinWeightsTransfer/index.html)

Separate a bone’s swing from twist about its long rest axis. For an active rotation quaternion in the joint’s rest frame, project its vector part onto the long axis and retain its scalar part. Normalize this quaternion to obtain twist. Right-multiply the original quaternion by the inverse twist to obtain swing. Skip the normalization when the projected quaternion is nearly zero. Use swing to aim the limb. Distribute axial twist across helpers when one joint produces a sharp spiral. Keep quaternion signs continuous and retain the preceding twist when its axis becomes ambiguous. Test joint flexion and twist together. A hip helper can share rotation between pelvis and thigh. A knee plate may need one rigid transform around the bend. Verify that parenting does not apply the same rotation twice.

For tails, tentacles and necks, distribute turning over the curved chain and measure sections perpendicular to the local centerline. For digitigrade legs, identify the actual knee, hock and toe support before placing constraints. For wings or garments spanning several segments, allow a shared surface and test area, tension and attachments. The biped solver below assumes two separate lower limbs and an upright bind.

## Choose a corrective

Try [Preserve Volume](https://docs.blender.org/manual/en/4.3/modeling/modifiers/deform/armature.html) on a diagnostic copy. Compare the same bend with linear skinning. Quaternion blending can improve twist while leaving a crease or bulge. A masked [Corrective Smooth](https://docs.blender.org/manual/en/4.4/modeling/modifiers/deform/corrective_smooth.html) after the armature can reveal where redistribution helps. Measure the resulting width and volume.

For an editable pose-driven rig, sculpt the residual correction at representative poses. Drive it from local bend, twist and neighboring joint motion. Test the neutral pose and intermediate combinations. For a fixed film, sample the corrections as animated shape weights and rebake after motion changes. When deltas precede skinning, solve for the rest offset whose blended linear transform produces the desired posed displacement. Dampen the inverse near singular configurations and bound the displacement. Adding a world-space delta directly to a bind-space vertex can reverse a correction as the limb turns.

Distinguish preserving tissue volume, adding visible muscle contraction and simulating loose cloth. They require different evidence and controls. Mask hard plates and seams, taper the transition, and verify contact again after each layer. An inflating thigh can push a knee guard into the supporting arm.

## Use Stride Skin

The bundled [Stride Skin 1.0.0 extension](../assets/stride_skin-1.0.0.zip) is GPL-3.0-or-later. It includes source and a license. Its manifest specifies Blender 4.2 or newer. The worked tests used Blender 5.2.2. It runs locally with NumPy. SciPy is optional for faster sparse solves.

1. Install the ZIP through Blender Preferences → Install from Disk. In Object Mode select a local editable skinned mesh. Open the 3D View sidebar → Rigging → Stride Skin. Choose **Detect Bones** and verify pelvis, thighs, shins and feet. Map optional hip and knee helpers in left/right pairs.
2. Choose **Analyze**. Read the assignment count, proposed edits and opposite-leg influence above 1% below the hip blend. **Select Review Vertices** enters Edit Mode and highlights high-risk vertices. Inspect their connectivity, then return to Object Mode.
3. Choose **Measure This Pose** at a deep bend. The four values per leg run toward the knee. Compare neighboring frames. This reads evaluated geometry and can measure Preserve Volume independently.
4. For a weight error, start **Joint smoothing** at zero and try **Paint Copy**. Use **Influence mask** for local edits. Leave **Match identical splits** off unless coincident positions with identical mapped weights and masks are known duplicates. **Hip blend depth** defaults to 0.38 mean thigh lengths below the hip center.
5. For collapse, try **Bake Volume on Copy** with **Also repair weights** off. **Thigh contour** defaults to 0.45. Set it to zero to omit the optional muscle shaping. Test a short span before baking the whole clip. The copy becomes active and the original is hidden. To change settings return to the original. Shape values reach zero one frame beyond each end, so inspect these boundaries.

A bake requires both legs in one mesh, distinct deform joints, vertex groups and one enabled, unmasked linear Armature modifier in Pose Position. Disable other modifiers for viewport and render. Use one-to-one scene time and 1–4,800 consecutive integer frames. Segmented B-Bones, envelopes, changing mesh-to-rig transforms and nonrigid bone transforms are unsupported. Keep existing keys relative, with a full-strength Replace action and no active NLA strips. Existing animated shapes in the affected region can change the outcome.

Stop on a shared lower surface, failed mapping, empty mask, unweighted measurement, ambiguous ring or inadequate thigh length. Locked groups can prevent painting. Review the highlighted surface, weights and rest pose. Increasing the blend depth until a warning disappears can hide a real bridge. Stride Skin never cuts faces or resolves collisions.

## Call the numerical API

Start a clean Python process with the ZIP or its extracted directory first on the module search path. Import the numerical modules directly to avoid loading Blender’s registration code. Supply finite arrays in one armature rest coordinate system.

| Array | Shape and order |
|---|---|
| `V`, `F` | `(N,3)` positions and `(M,3)` integer triangle indices. |
| `B` | `(2,3,3)` joint centers, left then right, each hip socket, knee and ankle. |
| `W` | `(N,11)` weights. Pelvis first, then left thigh, shin, foot, hip helper, knee helper, then the five right equivalents. Use zero for absent helpers. |
| `T` | `(frames,11,4,4)` in the same order. Use evaluated pose matrix times inverse bone rest matrix, both in armature space. Supply identity transforms for absent helpers. |

```python
from core import solve
from elastic import bake
from volume import ThighVolume

audit = solve(V, F, B, W, strength=0.0, depth=0.38)
if audit["blocked"]:
    raise ValueError(audit["summary"])
result = bake(V, F, B, W, T, depth=0.38, factor=mask, fullness=0.0)
probe = ThighVolume(V, F, B, rays=96)
measured = probe.measure(posed_vertices, T[frame_index, [1, 6]])
```

Set `mask` to `None` or an `(N,)` influence array. Supply a zero-based `frame_index` and the corresponding `posed_vertices` in armature coordinates with the same order as `V`. Measure again after applying the bake. Each leg’s record includes `slab_volume_ratio`, `area_vector_norm_ratio` and missed-ray counts. The example keeps the original weights. The numerical `solve` defaults to strength 1, unlike the panel. Its output includes `W`, `risk`, `owner`, `blocked` and `summary`. If applying weights directly, blend the proposal through the mask yourself. Retain unmapped groups and the total mapped influence per vertex.

`bake` returns `names`, `modes` shaped `(K,N,3)`, `keys` shaped `(frames,K)`, and `summary`. Inside Blender the extension’s `write_volume(ob, result, start=1, mesh_to_armature=None)` writes relative keys on an independent mesh in place and copies the shape action. It does not paint the bind. For automatic copying use `bpy.ops.stride_skin.bake_volume(start=a, end=b, repair=False, fullness=0.0)` with a verified active mesh. Check the operator result and `ob.stride_skin.blocked` after analysis. Re-evaluate the scene frame after writing.

## Validate and export

The fit follows material rings sampled in the rest pose with triangle barycentric coordinates. It adjusts radial and axial offsets using nine levels and 48 rays per ring. The panel remeasures with 17 levels and 96 rays. The default four sections span 35–75% of thigh length. Sum section volumes before dividing by the corresponding rest sum. Dense measurements can expose local loss hidden by the average. Layers, holes, folds and internal clothing can bias a radial estimate.

In Weir’s raised right thigh the four-section total originally measured 98.1% of rest while its upper section retained 85.1%. Preserve Volume gave 89.0% there and the custom bake 99.7%. Across 2,400 frames, four-section volume error fell from 9.35% to 0.16% RMS. A thinner subdivision still reached 76.2% of rest. On [KayKit’s CC0 biped](https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0/blob/main/README.md), shapes alone reduced jump volume error from 7.63% to 0.54%, while edge strain rose from 9.15% to 9.53%. Judge silhouette, strain and overlap separately.

[Core glTF](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) applies morphs before linear skinning. Bake helper animation and shape weights. Test the viewer’s limits on simultaneous targets and influences. If signed coefficients clamp, split each affected delta into positive and negated targets with nonnegative weights. Carry every UV duplicate through skin and shape mappings. Inspect split normals under moving light. Run the [Khronos validator](https://github.com/KhronosGroup/glTF-Validator), then re-import and compare evaluated positions at difficult poses and adjacent frames. Verify timing, source-to-export frame origin, actual support patches and clearance independently.

## Calibrate a loaded joint with nested measurements

A thigh that keeps its volume can still lead into a swollen or collapsing knee. For a readable bend, first retain the intended load and solve [the joint trajectory](hip-fit.md). Then separate two shape problems. When the back of the thigh and calf meet, let their facing surfaces yield. When a volume-preserving bone blend bows outward, control the resulting cross-section with a second shape. Test both parts together.

1. Follow material loops through the deformation. Begin with a band spanning the bend itself, a larger band crossing the joint and a broad thigh-to-calf band. Check the mid-thigh separately. Use fixed vertex indices or material points in a fixed triangulation. Close a tube between edge loops with consistently wound centroid fans, or use an already closed local proxy. Sum the signed tetrahedral volumes around a nearby origin in double precision. Test orientation and closure at rest. Reject self-crossings, ring flips, open sides or implausible jumps before interpreting volume.
2. Construct a localized shape that tapers smoothly to zero before both ends of the largest band. Shape the cross-section around the anatomical center line. Consider different gains front-to-back and side-to-side. Leave the moving pivot, rigid armor, weight maps, bone lengths and shoe untouched. Prefer modest gain when the point of contact is visible. Never apply a scale to the entire leg to repair a small crease.
3. At each of several loaded poses and on both sides, hold all other keys, including tissue yield and folds, fixed. Evaluate the final mesh with the contour key at zero, halfway and full, then measure each band again. Compare signed volumes to signed bind volume. Use additional samples for a strongly nonlinear or nonmonotone mesh. If a response would need to exceed the safe range of the shape, revise the shape or the input pose.
4. For a monotone response, interpolate the amplitude that brings the joint band toward its target. Verify it by actually evaluating the original mesh at that amplitude. Fit a smooth bounded function of flexion and yield to the amplitudes. Cross-check other bands and poses excluded from calibration. If the correction makes the outer band worse, adjust the spatial taper or add a second local mode before increasing strength. Keep amplitudes continuous through each transition.
5. Here is a small example for the calibrated interval. `q` and `y` are time-varying, dimensionless artist controls for flex and contact yield. `ratios` contains regional volume over rest at the sampled strengths. Rows can be poses from both sides after checking that the geometry is mirrored. Use only rows where the root is bracketed. A local interpolation is a proposal, and the training residual is in channel amplitude units.

```python
import numpy as np

def calibrate(q, y, levels, ratios):
    q, y, levels, ratios = map(np.asarray, (q, y, levels, ratios))
    assert q.ndim == 1 and q.shape == y.shape
    assert levels.ndim == 1 and len(levels) >= 3 and (np.diff(levels) > 0).all()
    assert ratios.shape == (len(q), len(levels))
    assert all(np.isfinite(a).all() for a in (q, y, levels, ratios))
    basis = np.stack((q, q*q, q**3, y, y*y), axis=1)
    targets = []
    for v in ratios:
        order = np.argsort(v)
        if not (np.all(np.diff(v) > 0) or np.all(np.diff(v) < 0)):
            raise ValueError("Inspect a flat or nonmonotone volume response")
        if not (v.min() <= 1 <= v.max()):
            raise ValueError("Target outside calibrated interval")
        targets.append(np.interp(1., v[order], levels[order]))
    coeff, _, rank, _ = np.linalg.lstsq(basis, targets, rcond=None)
    if rank < basis.shape[1]:
        raise ValueError("Remove redundant terms or sample more types of poses")
    return coeff, basis @ coeff - targets
```

6. Reopen the saved scene. Compare signed ratios, neighboring frames, bent silhouettes, cloth clearance, sole height and joint motion. Inspect skin from behind and from the opposite side. A single global volume total can hide two compensating errors. On a cloth surface the measured quantity includes the space inside the clothing. It cannot establish muscle physiology.
7. For a correction active only in a film passage, use a smooth window that reaches zero outside the passage. Render both cameras plus handles longer than the shutter interval. Confirm every other evaluated channel remains identical when reusing earlier frames. Check scene and movie hashes, matched visible surfaces and exact timestamps at the joins. Keep a separate version with the correction active throughout if artists need to compare or reuse it. A baked weight sampled over one action must be refitted or driven by the new pose if animation changes.


### A control test for a folded leg inside trousers

Choose and record ordered mesh indices around a knee and an upper thigh before animation. Center each deformed loop on its centroid for numerical stability. Take half the magnitude of the sum of cross products between consecutive centered vertices, including the final edge back to the first. Divide by the rest value. This is the projected area along the loop's mean normal. A folded or twisting loop may cancel itself out. Inspect the actual section and per-edge strain when it becomes nonplanar or self-intersects.

Run a control by disabling Preserve Volume on the same Blender armature in a disposable process. Re-evaluate all the same vertices and poses. In one jackal courier's costume, a 30-vertex uniformly weighted ring at the left knee reached 31.8% of its rest area under linear skinning. With Preserve Volume the tested knee rings remained within 0.01% of rest. A nearby upper-thigh ring with varying weights reached 107.6%. Uniform weights can make a single ring rotate rigidly under dual quaternion skinning. Test variable-weight areas too. Report this as local sample evidence. It cannot certify whole-leg volume, anatomical muscle motion or clearance between neighboring folds.

### Report thickness at more than one scale

Track the same ordered material rings after reopening the finished rig. Compare signed volumes to rest at the full span, then in groups of rings, then between adjacent rings. A warrior's four measured sections per thigh stayed within 0.7% of rest across a run. Splitting the same span into sixteen bands exposed up to 24% local compression. The broad sections describe the retained silhouette. Thin-band values also respond to changing ring spacing and cloth folding. Inspect them with cross-sectional areas, edge strain and a matched close view before adding inflation. State what fraction of the limb was measured and whether armor, skin or fabric defines the surface. Retest after editing the bones even if the visible target is a different joint.

### Relieve a trapped fold without moving the supporting hand

After a contact solve, test pairs of regions on the evaluated mesh. Save crossing triangle IDs, frame and adjacent poses. Neighboring triangles at an armpit share a joint and clothing may be layered. Exclude near neighbors by rest distance or topology, record the exclusion and test a smaller exclusion distance. A zero count with a wide exclusion can leave tight folds unresolved.

If the wrist is correctly planted, try a local shape on the facing surfaces. Taper the displacement to zero and allow a small expansion around the pressed area. Keep coincident seam vertices together, preserve rigid trim and give unloaded parts zero influence. Fit the least motion that clears the crossing. Ease the corrective on before compression and off after release. Verify the displacement envelope, edge stretch, signed volume change and original anchors. A time-keyed corrective needs refitting when the pose or contact time changes.

In one vault, the first patch cleared the integer frames but left crossings halfway between keys. Inspect the original failing times, the interpolated poses and the start and end of the corrective. When replacing rendered spans, include the shutter interval at each end, use identical animation times in every view and check for jumps at each join. Keep the old review and repeat the visual and geometric tests on the amended sequence.

### Unfold skin over a twisting joint

Use this branch when the **outside** of a loaded joint forms a sharp shelf, even though the contact is good. A correction that separates the inner arm from the ribs can leave the outer shoulder folded over itself.

1. Reproduce the camera and pose. Compare solid, wire and textured surfaces from the same angle and from the side. On the rest mesh mark a strip running from the joint toward the next joint. Track its vertex order through the pose. A strip that doubles back and intersects itself calls for a geometry change. If the mesh is sound, inspect normals, ambient occlusion and painted shadows separately. Read the actual skinning mode and compare helper and limb transforms in a common parent space.
2. Define a measurement region in material coordinates and a slightly wider repair region. For a rounded limb, use distance along the bone, radial distance, angle around the bone and relevant bone influences. Taper the repair before neighboring garments, straps and planted parts. Keep split UV copies of the same skin point together during the solve. Leave independent layers separate.
3. Test ordinary local smoothing against a fit that restores the curved contour. One workable fit estimates a local rotation by averaging nearby skin transforms with rest-area weights and projecting the result onto proper rotations. Transport the rest offsets about that neighborhood’s center into the posed frame. Blend this target with a surface solve that favors the rotated rest edges and holds the boundary. Use a smooth outward displacement where the silhouette still collapses. Reduce it if it forms a new ridge.
4. If the fold migrates around the limb, track its location through load and release. Gently separate points on either side along the current limb axis. Taper by angle and distance. Reinspect the other side of the joint. A single displacement direction throughout the move can shift the crossing toward the strap or the back of the arm.
5. When baking a fixed performance, convert posed displacements back through the actual skinning transform. For linear skinning inspect the conditioning of the blended matrix. If reducing many samples to shape keys, select the basis size by maximum reconstruction error on the posed surface. Reopen the scene and repeat the intersection test. Include between-key poses and the beginning and end of the fade. Check the native surface and any separately interpolated render cache.
6. Report triangle crossings inside the patch and between it and the surroundings. Distinguish counts of triangle pairs from counts of visible folds. Also report adjacent face angles, area ratios, protected contact points and the extent of the tested interval. Inspect color and markings for texture compression. A smoother contour can coincide with smaller triangle areas. Use closed sections or another explicit volume measurement before claiming preserved bulk.

In a vault test, the outer shoulder went from 303 intersecting triangle pairs to zero at the reference pose. The 95th percentile angle between neighboring faces fell from 105° to 14°, with unchanged hand and bone positions. Median triangle area in the patch fell to 42% of rest. The repair removed the shelf while leaving substantial local compression. These measurements describe one rig and pose.

## Check deformation across the body

Use the same checks on any indexed skin, cloth or shell. Choose the correction for the motion of that region. Preserve material identity, including triangle order, texture coordinates and the intended connections. That alone still permits collapse, inversion, self-contact, extreme stretch and a limb twisting into a narrow cord. Check the following properties separately.

| Property | Measurement | What can escape the check |
|---|---|---|
| Identity and connectivity | Track point IDs, ordered faces, matched seam copies and boundaries | A fixed mesh can fold through itself |
| Surface quality | Two principal stretches of the mapping from each rest triangle to its posed triangle, plus area ratio and adjacent face angles | A severe reading on a tiny face can dominate a percentile by count. Rank by rest area too |
| Thickness | Narrowest width in physical sections cut across the posed limb, along several axes | A moving section does not track the same tissue |
| Local bulk | Track material rings via barycentric coordinates, join and cap bands consistently, measure signed volume | Nonplanar loops and changing spacing can obscure a narrow neck. Report the smallest bands too |
| Orientation and contact | For a volume mesh check signed tetrahedron determinants. On the skin check nonadjacent triangle intersections, connected neighbors and nearby layers | Face normals in world space rotate with the body. A normal reversing in the camera is insufficient evidence of an inverted element |
| Continuity | Test the worst whole frames, fractional times, marker trajectories, and load and release | Discrete samples cannot rule out a fast contact between frames |

### Start with a body scan

Run [scan_skin.py](../scripts/scan_skin.py) in Blender on a trusted scene. Repeat `--mesh` for other parts. No armature or humanoid naming convention is required. If point identity or ordered connectivity fails, resolve correspondence before comparing index-based measurements. Review small-area outliers in context. Candidate seams come from coincident boundary edges. Check that each pair belongs to the same intended skin before deciding to join it.

```sh
blender --factory-startup --disable-autoexec -b scene.blend --python-exit-code 1 \
  -P scripts/scan_skin.py -- --mesh Body --frames 1 24 24.5 70 --json scan.json
blender --factory-startup --disable-autoexec -b scene.blend --python-exit-code 1 \
  -P scripts/audit_roll.py -- --rig Rig --anchor Base --moving Segment \
  --endpoint Next --first 1 --last 80 --step 0.5 --json turns.json
```

Replace the example names and times. [audit_roll.py](../scripts/audit_roll.py) measures swing, shortest signed axial twist, unwrapped change and proximity to a half-turn in the rest frame of rigid bones. Shorten the sampling step for rapid spins. Separate an intentional turn of the whole subject from a spurious revolution relative to the neighboring joint. If the roll is wrong, correct the unconstrained interval upstream. Keep joint centers and contact poses fixed, choose continuous quaternion signs, and check the rotating hand or prop against the set. For an intentional full turn, specify a winding path or another control instead of interpolating the shortest rotation across ±180°.

### Choose the mechanism

| Region or behavior | First correction to try | Protect and inspect |
|---|---|---|
| Twisting long segment, wrist, neck or tail section | Distribute axial rotation over the available length and fit a separate swing profile | Metal cuffs, head and palm orientation, skin markings and the full circumference |
| Hinge such as an elbow, knee or knuckle | Keep the pivot and check the inner fold against the outer arc. Use a rounded pose example near deep flexion | Tendon bulge, finger pads, kneecap, padding, seams and nearby rigid trim |
| Shoulder, hip, wing root or multiple muscle attachments | Combine a joint correction with posed examples driven by several neighboring controls | Load direction, torso clearance, strap edges and closed sections above and below the joint |
| Rib cage, waist, face or soft tissue with several competing influences | Fit offsets from landmarks in a moving reference frame. Include distinct controls for load or expression if pose alone is ambiguous | Small facial features, costume clearance, neutral state and transitions across examples |
| Rigid, sliding or separate layers | Give each layer its own attachment and contact tests | Gaps between layers, intended sliding direction and interference. Do not weld distinct materials for convenience |

### Apply a live correction

[**Mantle Skin 1.0.1**](../assets/mantle_skin-1.0.1.zip) is a GPL Blender extension tested on 5.2.2. Use Preferences → Install from Disk. Select a single-user mesh with a linear Armature modifier and a dedicated region mask. In the 3D View sidebar open Rigging → Mantle Skin. Pick a reference bone, moving bone and longitudinal axis. For unusual rest bones, use the next joint head and adjust the length. Begin with the original shares, then adjust where bending and twisting spread. Toggle Strength to zero for a matched control. The packaged panel fits the two-bone stage only. It requires rigid bone transforms and a fixed bind. Its guard fades near a half turn and can expose the original collapse. Fix unwanted roll first.

For a complex area use the [**pose example toolkit**](../assets/pose_examples.zip). Extract it and read USAGE.md. Its additive correction works on top of supported linear or dual-quaternion deformation. Supply a reference bone, landmarks on one or more bones, ordered vertex IDs and evaluated local-space sculpt offsets at example poses. Include neutral and release examples. Use off-axis landmarks to reveal twist, and adjacent bones to distinguish similar poses. The saved graph depends on the pose, without reading the example frame numbers. Validate an unrelated pose before accepting the fit. Hidden probes, lookup objects and the rest bind must travel with the saved file.

The two-bone method interpolates rotation around a chosen joint pivot. For a different approach, see [Le and Hodgins on optimized centers of rotation](https://studios.disneyresearch.com/wp-content/uploads/2020/04/Real-time-Skeletal-Skinning-with-Optimized-Centers-of-Rotation.pdf). Neither the extension nor the example toolkit enforces nonintersection or conservation of volume. If those guarantees are required, consider a valid volumetric cage and a solver with explicit inversion and collision constraints, such as [Incremental Potential Contact](https://ipc-sim.github.io/). Choose and test a volume model separately. Verify the final high-resolution surface, including skin outside the cage.

### Keep a negative control

In the shoulder example above, the narrow patch passed but the limb pinched during release. A wider section found a width of 149 mm against 318 mm at rest. A live swing and twist profile, local relaxation and examples of several arm contacts raised the width to 277 mm. Signed volume over 10–50% of upper-arm length rose from 41% to 98% of its rest estimate at that pose. At 85 times withheld from fitting, outer-shoulder intersections decreased from 70 poses to 15. Wider checks still found crossings at 51 poses. Report the rest baseline, local scope and held-out failures. A demonstration on an ideal cylinder alone cannot validate a character.

## Repair a complete action

Keep two independent decisions. **Attachment** decides which borders must meet throughout the motion. **Anatomy** decides how a region changes shape in response to a pose. An intact shoulder can still narrow into a cord. A full elbow can still open along a texture seam. Use the [seam repair and playback toolkit](../assets/seam_tools.zip) for attachment. Combine it with the joint, example and volume tools above. Extract the archive and read instructions.md for runnable steps.

### Build once on the rest surface

1. Save the original motion and a matched video. Record mesh and animation versions, scale, rest transforms, point IDs, face order, surface regions and intentional openings. Save original deform weights separately from artist masks. Map load-bearing patches to the actual moving supports in the scene.
2. Use an explicit approval mask and an exclusion mask. Mark seam endpoints that belong to one sheet. Exclude loose plates, inner layers, lips, palms, soles and intentionally sliding borders as appropriate. Mark portions of the scene such as a rail as *contacts*, external to the seam plan. A seam between hand and rail would make the release impossible.
3. Check opposite edge direction, endpoints and neighboring triangles. Test near-matches as well as exact duplicates. Different edge spacing requires an interpolation constraint along a matching edge. Never consider a point group with an exclusion label a valid seam. Reject chains of dependent targets, contradictory matches or constraints that collapse the rest surface. Keep separate sheets separate and verify a neutral render.
4. If the two sides are pulled apart by their bind, first smooth **deforming weights** in a small editable region on a virtual surface with those verified connections. Avoid smoothing across touches or gaps. Maintain nonnegative shares, original totals, protected bones and protected points. Then refit any modifier whose baseline depended on those shares. Use disjoint supports or one joint solve for overlapping corrections.
5. Read the pose in a co-moving frame. Separate swing, axial roll and hinge flexion. Allow the biceps or thigh to move flesh away from the fold. Fade support as armor approaches and test the derivative across each activation threshold. Armored and uncovered limbs require independent masks and profiles even on a symmetric skeleton. Add a support or contact input when the same angle can mean either free swing or impact.
6. After all pose and skin layers, keep matching points together. Compute point-on-edge targets using corrected endpoints. Spread the corrective displacement through a limited number of neighboring surface rings. Shorten its reach or lock individual thin triangles before they invert. Keep the original index and UV buffers. Finish normals per intended surface, retaining hard trim. Toggle one layer at a time. Normals cannot close a tear.

### Verify once per action and on every revision

- Replay the **saved file** at the actual delivery cadence. Compare with the same actor, action, frame, camera, lighting and contact annotations. Record filenames or hashes for the scene, all caches and the cut. Detect stale renders by comparing evaluated points to the geometry fed into the renderer.
- Tag points temporarily with unique IDs and verify the tag and ordered face corners after the complete modifier stack. Check each constrained point pair and interpolated edge target. Attribute a mismatch to an original region and return its frame, point ID, distance, count above tolerance and worst run. Measure in a consistent space. Convert tolerances for object scale and distance from the origin.
- Compute rest-area-weighted fractions of triangles whose principal stretch in either direction falls outside agreed limits. Separate moderate and severe strain. Include the maximum, mean and count of frames that regressed. Use the same initial region assignments for both scenes. A maximum-over-regions trace makes it easy to locate a severe bend with little total surface area.
- On large limb segments measure the smallest cross-section and estimated signed bulk for each sample. An inflated ring can hide a neighboring collapsed ring. Report level and coverage and whether the rays intersect clothing or empty space. Check both outer and inner folds. Separate close face contacts from overlaps of surfaces far apart in the rest pose.
- Add fractional samples around fast bends, seam openings, changes in contact, high strain peaks, rapid ring changes and angle limits. Evaluate the actual rig at those times. For a player that interpolates whole-frame caches, also inspect its interpolated pose. The two paths can differ. A sampled check cannot certify collision-free motion between samples.
- Freeze the required palm and sole regions only for corrections that should leave them alone. Measure residual hand or foot displacement, penetration and tangential slip in the moving support frame. Include clothing, weapons and hair in separate checks where applicable. Unchanged support vertices demonstrate preservation of the prior contact, which may itself need repair.
- Keep the worst moments available in a frame-addressable review. Orbit each difficult bend. Check the shaded result and clay with backfaces highlighted. Hold out a separate action or pose range, then retest it after each fit. Accept attachment, stretch, volume, intersections and art direction separately. Version any remaining failures and route them to another example fit, a sliding armor rig, retopology or a volumetric solve as appropriate.

### Worked example

In a warrior vault, a bracer seam separated by 17.65 mm because two nearby points followed the elbow differently. The gap in rest was only 0.087 mm and an exact coincidence scan missed it. A second defect was a protrusion on the inside of the bend. The repair used weight redistribution, angle-driven relaxation with radial support and a final seam operator. A rest check excluded five neighbors whose very narrow faces would have folded under small displacements.

The next pass protected that right arm while extending the seam plan to the other arm, trunk and legs. It used a different swing and elbow response under the left shoulder plate, and protected 70,243 points including the hands and soles. Over 2,400 frames the largest error across 23,777 approved point-pair and point-to-edge checks fell from 56.90 mm to 0.0153 mm. The protected points were unchanged. The area outside half to double the original stretch improved at 2,302 frames and worsened at 98. Some inward folds, pressure loss and armor intersections persisted. These values describe one animation. Refit on a new bind and calibrate separate tolerances for a different scale, material, action and camera.

## When a joint looks like it vanishes during a camera turn

1. Locate the **delivered** frame, source scene, rig version, native time and interpolation. Record every layer, corrective mute, panel crop, camera, opacity and transition weight active in it. Do this per panel, including any historical comparison clips. A single stale or deliberately muted insert can put a real deformation failure back into the final film. Compare a frozen pose through the orbit with a frozen broadside camera through the movement. Include opaque clay with consistent lighting.
2. Measure the projected endpoints of each link after viewport scaling and crop. Divide their pixel distance by the expected broadside pixels for the 3D link length at midpoint depth. Record per-side minima, crop losses and consecutive exposure time. Length retention describes foreshortening. It says nothing about thickness or whether a foreground surface covers the limb. Inspect silhouette and depth visibility separately. Keep both roots and tips in the proof. When the best anatomical view hides a second limb, add a synchronized supporting view. Preserve the more revealing angle.
3. Freeze tissue samples in rest space. At each usable section compare opposed support spans around the circle against the same directions in the moving frame. Record both extremes and origins. A flattened ellipse can retain area. A fitted plane can follow a buckled ring and conceal a fold. Cross-check with fresh slabs perpendicular to the bone on the posed mesh, extending up to the attachment and down through the hinge. Flag missing rays, large cross-layer jumps, folded material, opposite-limb capture and enclosed air. Keep central shaft and crease results separate. Never call a projected-length ratio, signed bulk estimate or finite probe a lower bound on all tissue thickness.
4. Remove unnecessary roll while respecting contacts. Compare relative rotations using rest-corrected parent space. Inspect shortest angular steps and twist about the actual shaft, with a continuity check where a swing approaches 180 degrees. Separate the root's intended turn from joint roll. Ease free-limb roll across release or approach, preserve the endpoint path, and recheck the opposite limb, ground and obstacle at fractional frames. Measure the actual surface against the constraint as well as the bone.
5. Correct only a demonstrated residual. For a shaft that flattens in one direction while spreading in another, fit a small oval and shear correction in its local plane. Fade it smoothly toward protected roots, adjacent tissue and locked contacts. Consider distributing swing and twist separately along a rounded sleeve. Fade to the original rig where small rotations or nearby collisions make that prior worse. Solve rigid armor as sliding or hinged pieces if it still folds like cloth. Distinguish a live pose response from corrective coefficients fitted to one action. Refit those coefficients on a new take.
6. Reopen the saved master. Verify point IDs and ordered triangles on the evaluated output, seam distances, previous and revised directional extremes, contacts and intersections. Record regressions and the location and duration of remaining folds. Keep comparison geometry in a separate matched-camera study. Generate analytical overlays from alternate states without substituting those states for the corrected body. Decode the finished film and revisit the exact turns, crops and transition frames. Preserve an unannotated action pass for checking natural movement.
