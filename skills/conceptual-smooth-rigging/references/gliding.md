# Following a runner across a surface

A moving contact mark can look like a slipping foot. Three things can move independently. The support may travel, the runner may slide on it, and the lowest point may move from heel to toe as the runner pitches. Decide what the action calls for before trying to remove any motion.

Use [gliding.py](../scripts/gliding.py) for a rigid skate blade, ski edge or similar runner on a locally planar surface. Use the [point audit](motion-data.md) for a particular tip or rail fastener that must stay pinned. For a curved track, separately measure clearance to the actual profile and alignment with its tangent. An infinite plane cannot detect a runner falling off the side of a rail.

## Collect the trace

1. Specify the geometry and timebase. Work in metres with a right-handed runner frame. Local X points along the runner, Y across its thickness, Z up. Supply the runner's actual contact vertices, including both edges, curved sections and picks. In Blender, get rest positions in this frame from the rigid part of the evaluated mesh. Keep one coordinate per distinct point. Verify clearance of the rest of the boot against the complete posed mesh separately.
2. Sample the runner's local-to-world transform **after** animation, constraints and skinning. For a rigid object, use its evaluated world matrix. For a fully weighted rigid part, compose the posed bone with its rest-to-runner offset. If only the surface is available, fit the rigid frame from corresponding landmarks and check the residual over the whole runner. Convert positions to metres. Bake constant scale into the vertices first. Check that the transform is a rotation and translation, with positive determinant and unit basis vectors perpendicular to each other. A flexing ski needs separate local measurements.
3. Identify the intended state of **each** runner through time. Use the performance plan or label the event from the views. Inspect contact heights in every state. Avoid declaring a runner free just because it happens to float. For a moving support, sample a pose attached to a fixed material location on that surface. Its local XY plane describes the surface, with +Z outward. A marker following the runner along a stationary rail would subtract the very motion being measured.
4. Capture consecutive frames at a fixed sample rate. For quick spins, rollovers and edge changes, sample the evaluated interpolation at a finer rate and compare. Keep the source, sample rate, frame numbering and conversion to film time with the measurements.

## Try a short glide

Save the following as `glide.json` in a working directory. This small example has two cutting edges and a raised toe. At 50 samples per second the skate advances 40 mm per step.

```json
{
  "fps": 50,
  "source": "Synthetic straight glide",
  "vertices": {"L": [[0,-0.002,-0.14],[0,0.002,-0.14],[0.18,0,-0.13]]},
  "samples": [
    {"frame": 1, "runners": {"L": {"state": "glide", "p": [0,0,0.14], "q": [1,0,0,0]}}},
    {"frame": 2, "runners": {"L": {"state": "glide", "p": [0.04,0,0.14], "q": [1,0,0,0]}}},
    {"frame": 3, "runners": {"L": {"state": "glide", "p": [0.08,0,0.14], "q": [1,0,0,0]}}}
  ]
}
```

From the skill directory, substitute the actual file paths. The tool needs Python 3.8 or newer, the standard library and sibling `measure_motion.py`. It reads the trace without changing it. Omit `-o` to print the report. Named outputs must be new files.

```sh
python3 -B scripts/gliding.py --self-test
python3 -B scripts/gliding.py /path/to/glide.json --detail -o /path/to/report.json
```

Expect 0.08 m along the blade, zero lateral travel and zero height error. For a **negative control**, change the middle position to `[0.04,0.01,0.14]`. The signed lateral sum stays zero. The accumulated lateral travel becomes 0.02 m and peak lateral speed becomes 0.5 m/s. Compare both. The self-test also checks a rocking contact, a turning deck, a wandering pivot and a deliberate brake.

## Fields

| Field | Meaning |
|---|---|
| `fps`, `samples` | Positive samples per second and a nonempty array in time order. |
| `vertices` | Map of runner names to arrays of XYZ contact coordinates. Use a separate name for each foot. |
| `source`, `tie_m` | Optional provenance and numerical tolerance for treating multiple points as equally low. Default tolerance is 1e-9 m. This is independent of acceptable floor clearance. |
| `supports` | Optional map of names to poses. Define fixed supports at the top level. Define moving ones on each sample where used. A pose has world origin `p` and optional rotation `q`, default identity. |
| `samples[].frame`, `reset` | Integer sample number. Use optional `reset: true` at a cut or restart. |
| `samples[].runners` | Map of runner names to records with `state`, `p`, `q` and optional `support` name. No support name means the fixed world plane at Z = 0. |

Each `p` is XYZ in metres. Each `q` is a local-to-world quaternion in **WXYZ** order. Nonzero quaternions are normalized. Reversing all four signs has no effect. The Python entry point is `gliding.audit(trace, detail=False)`.

Missing runners, resets, frame gaps, support changes and state changes split the report into independent `segments`. The interval at a state change on the same support appears separately in `transitions` and is excluded from both segment totals. Across support changes the step is undefined. A singleton or free segment has no motion aggregate. Use `--detail` for each sampled position and within-segment step. Frame numbers on step measurements refer to the **end** of the interval.

## Read the action

First check signed `height_min_m` and `height_max_m`. Negative height means penetration, positive height means clearance. These measurements use the true minimum among the supplied vertices. Large clearance makes an inferred contact speed hypothetical. Then inspect `motion` and its `direction` measurements.

| State | What to inspect |
|---|---|
| `glide` | `along_signed_m` shows forward or backward travel. Check `cross_abs_m` and sustained `cross_speed_m_s` against the intended line. Inspect peak frames for unintended sideways skating. |
| `plant` | Inspect `fixed_anchor` for accumulated travel, excursion and height, and check yaw and material path. An ankle can move while a blade rolls. |
| `pivot` | Expect turning in `yaw_signed_deg`. Inspect `locus_excursion_m` for movement of the pivot centre and `fixed_anchor` for motion of the initial contact in support coordinates. These can differ during rolling. |
| `brake` | Lateral scraping is intentional. Inspect direction change, first and last material speed, the speed profile and settling into the next state. Compare body deceleration separately. |
| `scrape` | Check which part touches, where it travels and whether its track matches the intended effect. A trailing pick need not follow the length of the blade. |
| `free` | Inspect minimum height for unintended contact. Check the rest of the posed mesh too. |

## Why a changing contact can fool a speed check

Each sample gives a rigid transform into support coordinates and a lowest runner-local point. When several distinct vertices tie, the tool uses their mean. With adjacent transforms `A`, `B` and local points `u`, `v`, the measured mark moves by `B(v) − A(u)`. Evaluate both transforms at the **same** local coordinate `w = (u + v) / 2`. The estimated material displacement is `B(w) − A(w)`. The remainder comes from the switch of local contact point. This vector decomposition is exact for the two sampled poses. Velocity between samples is an estimate.

The report sums the lengths of these planar steps independently as `locus_path_m`, `material_path_m` and `migration_path_m`. Their scalar lengths need not add up. Compare `lowest_local_x_range_m` and detailed `local_m` with the heel, rocker and pick locations. A changing lateral coordinate can indicate an edge switch.

Heading follows the intersection of the runner's local XZ plane with the support plane. This accounts for a pitched and banked blade. Positive cross travel is to the left of this heading. Each step uses the bisector of its two headings. Signed sums use these changing axes. When the plane intersection or bisector is undefined, the segment lists `unresolved_heading_frames` and omits its directional aggregate. Rapid turns can alias to a shorter rotation. Resample before interpreting yaw.

A mean location can lie between real edges. It is a geometric estimate of the contact centre. Uneven tessellation, a wide flat sole or a rapid switch between separated picks can skew it. `candidate_speed_m_s` and `candidate_cross_speed_m_s` measure the largest same-vertex speed among candidates at **either** end of each interval. A large difference from the centre estimate calls for inspecting individual points and denser time samples. A spinning blade can have a stationary centre while its two edges rub the ice. The audit does not estimate contact forces, pressure, friction or the load carried by each foot.
