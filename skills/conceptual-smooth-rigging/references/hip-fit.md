# Smooth a knee while keeping both foot targets

Use this when a straightening knee snaps despite a smooth ankle trajectory. First separate three symptoms. A rapid change in joint rotation points to the solved pose. A crease or loss of thickness with regular joint motion points to the deformed surface. An event visible through only one moving camera may be an occlusion or framing problem. Compare adjacent frames through two cameras, a solid material and a skeleton overlay. More than one failure can occur together.

## Protect the constraints

1. Reconstruct foot motion in support coordinates. For a planted sole, store the anchor in local coordinates of the board, step or vehicle. Transform it into world coordinates at each time. For a blade, keep permitted glide, roll and edge changes. For a vault, protect weight-bearing hands too. Split the solve when the support changes discontinuously.
2. Derive ankle targets from the contact locations and the actual foot orientation, pivot and shell. Retain the foot orientations throughout the refinement. Sample the hip socket and ankle in the same coordinate system. Measure thigh and shin rest lengths between joint centers. Account for scene scale.
3. Set the load, release, landing and maximum extension times. Verify the foot paths first. Fix teleports, discontinuous active contacts, flipping knee poles and impossible reaches upstream. A geometrically unreachable ankle cannot be retained by rotating rigid limbs. Check for locked hands, harnesses, heads under ceilings or a carried load that a pelvis adjustment could displace.
4. Start from an intentional transfer of weight. For a level stationary floor, a useful lateral estimate of the pressure point is `c.xy - c.z * acceleration.xy / (g + acceleration.z)`, where `c` is an estimated whole-body mass center above the support. Smooth the acceleration at a declared physical time scale. Compare the lateral component with the active feet. On a curved glide the body can lean inward and its center need not project onto the blade. Fit a small smooth displacement toward a plausible bank while respecting limb reach. Recompute the estimate. Ignore this proxy in flight, close to zero vertical reaction, on uneven or accelerating supports, and during rapid changes of angular momentum. It omits angular momentum, pressure distribution, external loads and friction.
5. Adjust hip height after the lateral fit. Solve the support and free limbs together. Give full-contact ankle targets zero follow. A free limb held in a long extension may follow a fraction of the hip shift. Ease that fraction down to zero well before contact. Protect loaded poses and natural impacts with reduced or zero displacement budgets. Re-solve ankle orientation, knees, trunk and any contact chains affected by the adjustment.

## Local two-link refinement

Run the [Python fitter](../scripts/hip_fit.py) with NumPy and SciPy. Executing the file runs small tests without reading or modifying any scene. As a library, it accepts equally spaced samples, fixed bone lengths and a common, unit world up vector. Supply one, two or more limbs sharing the shift. The initial pose must already be geometrically reachable. Treat its result as a proposed correction to check on the actor.

```python
from hip_fit import fit
import numpy as np

def refine(hips, ankles, lengths, hz, follow, max_shift, up, scales):
    dz, residuals = fit(hips, ankles, lengths, hz, up=up, follow=follow,
                        budget=max_shift, scale=scales)
    offset = dz[:, None, None] * np.asarray(up)
    return hips + offset, ankles + follow[:, :, None]*offset, residuals
```

- Joint positions have shape `[time, limb, xyz]` in metres. `lengths` has shape `[limb, 2]` in metres. `hz` is samples per second. Use `follow[time, limb]` between zero and one. Check that it stays exactly zero in every protected contact. `max_shift[time]` is nonnegative in metres. Ease both ends of an active window and preserve a neighborhood outside the edited movement.
- Choose four positive `scales` in order. They normalize displacement in m, displacement jerk in m/s³, knee flexion acceleration in rad/s² and flexion jerk in rad/s³. A smaller scale makes that penalty stronger. Use the magnitude of changes acceptable for this character and event. Budget and scale serve different purposes. The budget limits movement even if the objective would prefer a larger correction.
- For segment lengths `a` and `b` and joint-to-ankle distance `r`, flexion is `acos((r²-a²-b²)/(2ab))`. The derivative becomes large near full extension. The script limits the derivative used in the local linear fit, then evaluates actual nonlinear angles before accepting a step. Each update couples neighboring times through second and third differences measured in seconds. It also penalizes the size and jerk of the common shift. It takes only feasible steps with a lower combined residual. A flat score or saturated budget is a reason to inspect the motion. The method can stall and has no global optimality guarantee.
- Add the returned shift to the pelvis and move the intended upper-body controls once. Preserve foot target rotations and solve each two-bone chain with a continuous pole. The script does not rotate a rig, impose joint limits, infer walking speed, preserve the head path or guarantee surface clearance. Check pole continuity, admissible flexion and reach again at interpolated times. If the rig stretches or changes bone length, rederive the geometry.

## Inspect the body in context

For deep flexion, inspect the inside of the bend from behind. If thickness is already correct elsewhere, keep the bind. A corrective can flatten the facing surfaces and gently broaden the other axis near the loaded tissue. Apply it as a smooth function of angle and load. Verify the volume of closed local sections against rest and test for intersections. Widening alone does not guarantee volume preservation. Simulate or refit the lining and outer garment against the resulting moving body. Update floor reactions, tracks and foley from the final contacts.

Keep timing, spin winding and deliberate changes of speed. Check exported quaternion signs and unwrapped twist. Use finite, continuous tangents at interior keys and controlled endpoints. Reopen the saved scene and run the [joint comparison](dynamics.md), [runner checks](gliding.md) and [surface tests](deformation.md). Refilm both versions at the same rate from an uninterrupted camera. A reduction in high-frequency motion can erase a useful accent. Review the effort of the push, shape of the arc and recovery before accepting the change.


### Keep the impact while removing a one-frame hesitation

A heavily armored runner lowered himself correctly on landing but his right knee bent 14°, 9°, then 15° over three successive intervals at 60 Hz. Smoothing the entire landing would change the forceful collapse. A narrow second fit retained the same plants and brought the increments to roughly 13°, 12°, 13°.

1. Print the bend angles and increments spanning the first sole contact through the second. Check the hip travel limits in the initial solve. If the fit hits its bound, decide which constraint can give locally. Keep the planting foot's orientation and position fixed, with a support test on real sole vertices. Bound the shared hip travel, both knee poles and any free ankle travel.
2. Fit the transition with a window that returns to the previous trajectory on both sides. If upper-body blocking must stay fixed, compensate a pelvis offset in the first spine joint's parent frame. Verify trunk length, harness fit and loaded hands. For a loaded arm, a small shoulder socket shift can take up a change in reach. Counter-rotate the wrist to retain glove orientation and test the armpit and armor for new crossings.
3. Refit corrective amplitudes inside the window. Reopen and compare evaluated poses outside it, including interpolated handles at both edges. Preserve impact timing and amplitude. A lower peak alone cannot show that a heavy animal still lands heavily.
