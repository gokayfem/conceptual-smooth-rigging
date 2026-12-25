# Contributing

A useful rigging change comes with a failing pose, a way to reproduce it, and an explanation of its effect on the rest of the motion. Include the Blender version, object name, frame, camera, protected contacts and remaining failures. Use media you have permission to share. Keep private client assets, credentials, generated projects and frame caches out of commits.

## Check a change

Use Python 3.12 in a virtual environment at the repository root.

```sh
python -m pip install 'numpy>=2,<3' 'scipy>=1.13,<2'
python tests/check.py
```

These checks cover library structure, local links, example data and small synthetic cases. For a change to the Blender example, also run the [rebuild and pose comparison](examples/orc/README.md). Review at least one neighboring extreme pose and the opposite limb. For a change to a prompt or adapter, test it in the intended agent and state which setup you used.

Keep generic methods inside the [skill](skills/conceptual-smooth-rigging/SKILL.md). Put example-specific thresholds and data in the worked example. Update the [changelog](CHANGELOG.md) and any affected links. Preserve the license notices included in the bundled tools.
