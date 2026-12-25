# Why the warrior’s thigh seemed to disappear

[Revised film](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Warrior.mp4) · [Revised Blender rig](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Warrior.blend)

Two things happened during the old thigh close-up. The camera swung around toward the knee, so the knee hid much of the thigh. The edit also started with the thigh correction turned off and blended it back in while the camera moved. Those effects were hard to tell apart.

At **0:50–0:56** the character holds pose 1241. Each hip stays **51.1 cm** from its knee throughout the turn. The revised edit keeps the corrected surface on for the entire shot, shows both legs from hip to boot, and turns the camera through a smaller arc. The rings follow the same points on the trousers. Their color changes without resizing the leg.

## Check the camera turns

Each percentage is the **shortest apparent hip-to-knee length** of either leg during that shot, relative to a side view at the same depth and lens scale. It measures foreshortening. Overlapping limbs, surface shape and shadows can also affect what you see. The links open compressed stills at the original trouble spots. The stills may fall at a different instant from the revised minimum.

| Shot | Original minimum | Revised minimum |
|---|---:|---:|
| First vault orbit, 0:17–0:24 | [22%](frames/original-01293.webp) | [88%](frames/revised-01293.webp) |
| Opposite-hand vault, 0:47–0:50 | [45%](frames/original-02899.webp) | [73%](frames/revised-02899.webp) |
| Thigh close-up, 0:50–0:56 | [46%](frames/original-03221.webp) | [92%](frames/revised-03221.webp) |
| Low crouch around 1:50 | [33%](frames/original-06601.webp) | [72%](frames/revised-06601.webp) |

In the original crouch, at least one hip or knee fell outside the panel on every frame. All four joints stay inside the new shot. The foreground arm can still overlap the knees, so the guides show the leg bones through the arm. The revision shows a longer part of the crouch, so the example images share a timestamp but differ slightly in pose. In the [landing at 1:53.9](frames/revised-06835.webp), the left panel looks nearly along the far thigh. The right panel shows **the same pose at the same time** from above, where both thighs retain over 81% of their apparent length throughout the shot.

![Synchronized views of the landing at 1:53.9, with the leg bones visible in the right view.](frames/revised-06835.webp)

## Check the surface separately

At pose 1241, nine cross-sections from 35% to 75% along each thigh give an estimated volume of **99.8% of rest on the right and 101.0% on the left**. With the correction disabled in the earlier edit, the estimates were 96.1% and 97.1%. The smallest right-side cross-section still falls to 83% of its rest area. The leg changes shape even as the enclosed volume stays close to rest. These measurements cover the clothed middle of the thigh. They cannot measure individual muscles or rule out local folds.

## The vault and its guides

- The original [shoulder study at 1:03.43](frames/original-03807.webp) showed a torn elbow edge in both panels. The [later elbow study at 1:32.43](frames/original-05547.webp) showed a repair on the right. The revision shows the current rig in motion and uses dots to demonstrate where edges used to separate.
- The opening, the vault release, the thigh study and the two-fist vault now use the revised mesh and joint guides. The vault release stays on one camera through the landing. The opening and several wider shots still use earlier cinematic footage.
- The [projected skeleton at 0:14.8](frames/original-00889.webp) is an estimate fitted to a reference image. The [orbit at 0:17](frames/revised-01021.webp) shows an authored pose on the Blender rig. Similar silhouettes do not establish identical depth.

For another character, test the posed surface and its camera projection separately. Preserve the corrected mesh during camera moves, check both knees against the picture edges, and add a second synchronized view where a limb points into the lens.

[Projection measurements](Projection.json) · [Thigh and landing measurements](Landing.json) · [Motion and contact audit](Motion.json)

[Original source map](Original.csv) · [Revised source map](Revised.csv) · [Leg audit across all 2,400 poses](Legs.json)

The Sample column links only to the stills included here. Each source map counts film frames and Blender poses from one. Fractional pose numbers describe slow-motion samples between saved poses. Cinematic plates use the integer part of that number. The map lists both sources during transitions and leaves the pose blank for reference footage.

## Full run

[Continuous parkour](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Action.mp4) · [Previous and revised versions side by side](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Comparison.mp4)

The comparison places the previous version on the left. The first 12 seconds compare the edits, including camera and lighting changes. The remaining 16 seconds compare the two rigs with the same pose times, cameras and clay material. Within the full film itself, the panels at 1:52 show two views of the revised landing.

Both legs were measured through all 2,400 poses in the 40-second action. The results below are the **lowest values over either side** as percentages of the resting value for each test. The minima can occur at different poses. The heading “width” refers to the narrowest sampled direction in a local plane, except for the ankle, which uses the median of opposed pairs. These are measurements of the outer mesh, including the costume.

| Test | Earlier rig | Revised rig |
|---|---:|---:|
| Upper thigh width | 81.4% | 87.7% |
| Mid-thigh width | 84.3% | 90.9% |
| Lower thigh width | 91.2% | 92.7% |
| Knee width | 90.0% | 90.0% |
| Width across the diagonal hip fold | 58.4% | 61.6% |
| Median ankle width | 71.6% | 98.3% |

The diagonal fold crosses the pelvis and thigh, so it shortens sharply in flexion. It does not describe the width of the whole leg. The [three-quarter close-up](frames/fold.jpg) and [thigh-aligned views](frames/crease1.jpg) show the remaining issue. The metal plates are part of the deforming surface and bend under compression. For close-ups, the plates need separate rigid motion and room to slide above the trousers.

The thigh correction uses four Blender shape keys fitted to this action. The ankle and upper arm corrections include live Geometry Nodes that distribute rotation. A different action needs a fresh fit, contact schedule and review. The Blender file contains the character and the 40-second action. The multi-camera edit, lighting passes and overlays are produced separately.

## Findings beyond the thighs

- **Hands and feet.** The planted fist and foot bone transforms stayed fixed relative to the previous performance. The sole surface below 105 mm in the rest pose also stayed fixed outside the free-foot edits. In the wider 130 mm boot band, the largest displacement during contact was 1.52 mm. Peak unsupported ankle twist in the vaults dropped from about 88 to 25 degrees.
- **Arms and shoulders.** The narrowest sampled left upper arm width improved from 71% to 91% of rest. At [frame 1194](frames/compare1194-0.jpg), the right upper arm lost about 11 mm of width around the ribs, dropping from 73% to 69%. Some underarm and armor surfaces intersect in loaded poses. The right hand turns earlier before landing. Across that approach peak forearm roll fell from about 18 to 9 degrees per frame. The elbows and wrists still move rapidly.
- **Knees.** The fastest flexion changes are about 21 degrees between consecutive frames. Deep bending and fast kick-throughs remain in the performance. Knee width was already near 90% at its lowest and changed little.
- **Neck and torso.** Some neck triangles stretch strongly during turns. Ring samples on the neck and upper chest cross separate layers, which makes their thickness estimates unreliable. The head and neck motion is unchanged. The chest has more local distortion near the adjusted shoulders. The fitted belly and forearm sections show no comparable large-scale flattening.
- **Whole character.** The reopened scene kept all 187,399 indexed body points and 320,000 triangles in the same order on every pose. The largest residual across 23,777 specified seam constraints was 0.016 mm or less. The mean fraction of surface with directional stretch above twice or below half of rest fell slightly, from 2.32% to 2.23%. It rose on 506 of the 2,400 poses. The worst pose is still the two-hand vault, at about 8.84%. Stable point order and sealed seams can coexist with folded or intersecting faces.

[Upper body at flagged poses](frames/upper.jpg) · [Lower body at flagged poses](frames/lower.jpg)

Each row shows the same pose from three angles. From top to bottom the upper rows are poses 1332, 2311, 122, 1953, 2226 and 2194. The lower rows are 411, 414, 1057, 1412, 1228 and 2307. To find a pose in the continuous shot, subtract one and divide by 60. Add 182 seconds to locate it in the closing run of the full film.

## Scope of verification

[All body regions and seam checks](Audit.json) · [Joint rotations](Rotation.json) · [Arm measurements and sampled intersections](Sections.json) · [Neck, trunk and wrist screening](Trunk.json) · [Leg measurements](Legs.json) · [Full film decode](Warrior-QC.json) · [Parkour decode](Action-QC.json) · [Comparison decode](Comparison-QC.json)

Every frame of the finished film was decoded and screened for large changes, holds and black frames. Visual checks focused on the reported turns, transitions, high-strain poses and landings. The two near-black frames occur during the final fade. The body test covers integer poses on the indexed body and costume. Subframe motion and collision checks cover selected intervals. Separate hair, accessories and cinematic source footage do not have the same geometric coverage.

The JSON reports retain the original production filenames for provenance. The four download links above point to the matching files in release v0.1.0. The original full film is represented here by selected frames and a source map.
