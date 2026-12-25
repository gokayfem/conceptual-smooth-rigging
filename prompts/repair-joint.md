# Repair a joint through the whole action

Attach the rig and animation, along with a frame number or screenshot. Name the controls, contacts and mesh data that must survive. With a video alone, use [visual review](visual-review.md) first.

```text
Use conceptual-smooth-rigging. In [project], [joint or region] appears to [shrink, twist, snap or tear] near [time or pose]. Keep [topology, UVs, contacts, timing or other requirements]. Save a separate editable revision.

Reproduce the defect in the delivered view. Freeze the pose and orbit it in opaque clay. Then freeze the camera and run the motion. Check the silhouette, joint rotation, thickness in several directions and any split mesh borders. Inspect the attachment and crease as well as the middle of the limb. Separate skin deformation from rigid costume parts, shading and occlusion.

Make the smallest change that addresses the observed cause. Preserve deliberate motion and verify support contacts. Reopen the project and compare the same poses, lighting and cameras. Test the whole action on both sides and sample between frames near rapid reversals. Look for new pinching, intersections or slip elsewhere.

Return the revised project, a short matched comparison and a clean playback. Report the worst remaining poses and any regressions. Say which corrections react to new poses and which are fitted to this action.
```

**Example moment.** A bent thigh seems to vanish during an orbit. Track the apparent hip-to-knee length in the picture and the narrowest width across the posed thigh separately. Inspect the hip crease under the armor. A wider camera angle can improve visibility while the fold remains.

[Deformation and seams](../skills/conceptual-smooth-rigging/references/deformation.md) · [Joint dynamics](../skills/conceptual-smooth-rigging/references/dynamics.md) · [Blender tools](../skills/conceptual-smooth-rigging/references/blender-tools.md) · [Worked review](../docs/review/Review.md) · [All prompts](../prompt.md)
