# Measure sampled motion

Use this audit when the rig or renderer can provide evaluated positions or orientations. It reports measurements without assigning a score or correcting the motion. The script uses the Python 3 standard library and reads a local JSON trace.

From the skill directory, run

```sh
python3 scripts/measure_motion.py --self-test
python3 scripts/measure_motion.py trace.json -o report.json
```

Omit `-o` to print the report. The output path must be new. The tool leaves the input unchanged.

## Try a moving support

Save this example as `trace.json`. A planted heel rides a lift. It slips 3 mm to one side and then returns. Opposite quaternion signs represent the same orientation.

```json
{
  "source": "Synthetic heel vertex on a translating lift",
  "rotation_space": "Parent-relative",
  "fps": 50,
  "samples": [
    {"frame": 4, "supports": {"lift": {"p": [0,0,1]}},
     "contacts": {"heel.L": {"support": "lift", "p": [0,0,1]}},
     "rotations": {"shin.L": [1,0,0,0]}},
    {"frame": 5, "supports": {"lift": {"p": [0,0,1.02]}},
     "contacts": {"heel.L": {"support": "lift", "p": [0.003,0,1.02]}},
     "rotations": {"shin.L": [-1,0,0,0]}},
    {"frame": 6, "supports": {"lift": {"p": [0,0,1.04]}},
     "contacts": {"heel.L": {"support": "lift", "p": [0,0,1.04]}},
     "rotations": {"shin.L": [1,0,0,0]}}
  ]
}
```

Expect `net_drift_m` of 0, `slip_m` of 0.006, maximum excursion of 0.003 m, zero normal error and zero angular step.

## Trace format

Use consistent right-handed world coordinates, metres and seconds. A trace can contain any combination of contacts, flights and rotations. Only `fps` and `samples` are mandatory at the top level.

| Trace field | Value |
|---|---|
| `fps` | Positive sampling frequency. One unit of frame number represents one sampling period. |
| `samples` | Nonempty array of samples in time order. |
| `supports` | Optional map of fixed support IDs to poses. |
| `gravity` | World acceleration vector in m/s². Required for every trace with a flight. |
| `source`, `com_source`, `rotation_space` | Optional descriptive strings copied to the report. Record scene revision, extraction method, mass assumptions and orientation space. |

| Sample field | Value |
|---|---|
| `frame` | Required integer. Any starting index is valid. |
| `reset` | Optional boolean. Set true on the first sample after a discontinuity, loop or frame-number restart. |
| `supports` | Moving support poses for this sample. Fixed supports belong at the top level. |
| `contacts` | Active points keyed by material-point ID. Each entry contains a `support` ID and an evaluated world position `p` of three numbers. |
| `flight` | Boolean, false by default. Explicitly mark each unsupported sample to include in a ballistic test. |
| `com` | World center of mass, three numbers. Required when `flight` is true. |
| `rotations` | Joint names mapped to quaternions in scalar-first order `[w,x,y,z]`. |

A support pose has a world origin `p` and an optional local-to-world rotation `q` in scalar-first order. The default rotation is identity. Put the local XY plane on the contact surface, with local +Z pointing out of the support. Repeat moving poses at every active sample. A sample cannot override a fixed support. Use another plane ID for a second step or face on the same object.

The tool rejects unknown or duplicate fields, nonfinite numbers, zero quaternions, missing support poses, and simultaneous flight and contact. It normalizes nonzero quaternions. A gap or reset ends every current interval. Missing channels and changes of support end the affected intervals. The report lists gaps and resets in `breaks`. Interval `start_index` counts from zero in the input array and disambiguates repeated frame numbers.

## Extract useful evidence

1. Sample at native motion speed after constraints, skinning and shape keys. Keep frame numbers through gaps. For uniform subframe sampling, use consecutive sample indices and raise `fps` by the subdivision factor. Document the source-frame conversion.
2. Determine load-bearing intervals from contact annotations and visual review. Track the same surface vertex or the same triangle and barycentric coordinates throughout each plant. Export its evaluated world position. A desired IK target cannot reveal whether the actual sole slid.
3. For a rolling foot, give the heel, ball and toe distinct IDs. End each interval as the load leaves that patch. Avoid tracking the lowest vertex each frame under one ID. That would mix distinct material points. If no patch stays planted for two samples, tangential slip is unmeasured.
4. Attach a rigid coordinate frame to each contact plane. Include translation and rotation of moving supports. Scale, shear, deformation and curved surfaces require a different measurement model.
5. Mark only fully unsupported frames as flight. Exclude launch and landing impulses. In an inertial world frame, compute `com` as the mass-weighted average of segment centers including carried equipment. Label proxies and estimates in `com_source`. A pelvis trajectory can diverge from the center of mass during a tuck.
6. Extract each joint's rotation in a consistent space. Parent-relative rotations isolate joint motion. World-space rotations include parent motion. Convert scalar-last data before export.

## Interpret the report

- Each `contacts` interval uses the point in support coordinates. `net_drift_m` is the distance between the first and last XY positions. `slip_m` sums all consecutive XY distances. `excursion_m` measures distance from the first XY position. Signed height ranges from `normal_min_m` to `normal_max_m`. A negative value is below the plane. `normal_abs_m` reports absolute height error. One sample suffices for location and height. Movement metrics need consecutive samples.
- `start_xy_m` gives the initial tangent coordinates and `tangent_radius_m` gives the XY distance from the support origin throughout the interval. If the origin is at the intended bearing point, radius measures tangential placement error even when slip is zero. For other origins it describes location on the plane.
- Each `flights` interval needs at least three samples. `acceleration_residual_m_s2` measures the magnitude of central-difference acceleration minus the supplied gravity. `arc_residual_m` measures distance from the constant-acceleration arc through the interval endpoints. Both use only interior samples. A noisy COM estimate can have large acceleration error even when its path stays close to the arc.
- Each `rotations` interval reports the shortest step angle in degrees and the peak interval-average angular speed in degrees per second. Sign changes alone have no effect. Rotations over 180° between samples can alias to smaller steps.
- Magnitude summaries give the maximum, the first frame attaining it and the root mean square. A step is attributed to the later frame. An empty list means no intervals were measured. A null metric means insufficient continuous samples.

Inspect the peak frames and adjacent samples in the actual motion. Slip depends on sampling rate and noise. These measurements alone cannot establish collision freedom, plausible forces or expressive intent.
