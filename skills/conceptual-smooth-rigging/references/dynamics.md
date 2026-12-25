# Where does a joint change direction abruptly?

Use `scripts/dynamics.py` on two saved Blender scenes with the same timeline and rig conventions. Inspect joint rotations during playback, including between film frames. Start with the deform bones on either side of a suspect joint. For instance, the lower leg relative to the thigh measures the knee. A wrist control in world space has a different meaning.

## Run a paired review

Run from this skill directory. Supply actual armature and bone names, and new JSON paths. Blender's bundled NumPy is sufficient. No addon is installed and the script never saves the scene.

```sh
blender --factory-startup --disable-autoexec -b before.blend --python-exit-code 1 -P scripts/dynamics.py -- before.json --rig Character --joint knee.L=shin.L --joint knee.R=shin.R --joint spine --substeps 8

blender --factory-startup --disable-autoexec -b revised.blend --python-exit-code 1 -P scripts/dynamics.py -- revised.json --rig Character --joint knee.L=shin.L --joint knee.R=shin.R --joint spine --substeps 8 --baseline before.json
```

- A joint argument gives either a bone name or a label followed by `=` and the bone name. Quote an argument containing spaces. Only terminal `.L` and `.R` are removed for pooling.
- The default evaluates the active scene. Verify that its animation works with automatic script execution disabled. Pre-bake simulations and externally driven controls. Check the result against visible poses.
- For an independent baked armature, add `--isolate` to both runs to skip unrelated geometry. This requires an action, no object parent or object constraints and no active pose constraints. Only use isolation when the pose is independent of the rest of the scene.
- The inputs must have the same frame rate, selected range, sampling mode, joint labels, bone names and immediate parents. Verify that the anatomical assignments, rest axes and acting beats also agree. Comparisons use shared rates.
- `--start 1 --end 145` selects an inclusive range of Blender frames. Include at least two seconds of uninterrupted motion. Keep camera cuts if the pose is continuous. Run separate samples across pose resets or independent actions.
- The script needs at least 24 samples per second. It rejects reflected, sheared or appreciably nonuniform local bone scales, frame remapping and jobs over a million joint samples. Restrict the range or separate the joints for long shots.

## Read the measurements

Each report identifies its source by SHA-256. External dependencies are outside that hash. `rates` lists statistics for each joint and for pooled groups. `paired.rates` in the second report lists group statistics in previous, revised order. Every peak in the individual and pooled tables has elapsed seconds from the sampling start, an actual Blender frame and the joint name.

1. Start at `band_events` for the highest sample rate. It lists the strongest event at each time with at least 0.125 s separation. Nearby pulses can belong to one event. Watch the preceding and following frames and inspect the actual surfaces and contacts.
2. Compare RMS, median, 95th and 99th percentile with peak values. A smaller peak can mean a gentler transfer or a lost accent. Check speed and pose amplitude. Check individual sides even when the pooled value improves.
3. Compare two sampling rates. Four substeps on a 24 fps scene give measurements at 24, 48 and 96 Hz from the same poses. Eight substeps add 192 Hz. Coarser densities below 24 Hz are omitted. Agreement at higher rates is evidence for stability of the measured band only.
4. Check peaks in raw acceleration and jerk at both endpoints. Default animation handles can create short jolts visible only between keys. High raw jerk at the highest rate can also come from precision limits or piecewise interpolation.

### Definitions and limits

The script takes the shortest signed rotation between consecutive orientations in the immediate parent's coordinates. The root uses world coordinates. Rotation vectors divided by elapsed time give angular velocity in degrees per second. Consecutive vector differences give angular acceleration and jerk in degrees per second squared and cubed. Reported speeds are magnitudes. Rotations exceeding a half turn between samples alias. Translation, deformation, force and the visual readability of the action require separate tests.

`band_jerk` takes the Fourier second derivative of the angular velocity vectors. The gain is flat from 6 to 8 Hz and tapers smoothly to zero at 2 and 12 Hz. This fixed comparison band targets short fluctuations. A sinc correction approximates interval-averaged velocity. The signal is mirrored at both ends and at least 0.375 s at each end is omitted from this metric. Extremes can shift with filtering. There is no universal target, and smoothness alone cannot establish realism.

The built-in controls alternate quaternion signs on uniform rotation and test the filter against known 1 Hz and 7 Hz oscillations sampled at three rates. Run only these controls with Blender or with a Python environment that already has NumPy.

```sh
blender --factory-startup -b --python-exit-code 1 -P scripts/dynamics.py -- --self-test
```
