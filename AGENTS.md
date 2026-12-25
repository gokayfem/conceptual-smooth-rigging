# Working with this library

Read [the skill](skills/conceptual-smooth-rigging/SKILL.md) before creating or repairing an animation. Use the [prompt index](prompt.md) to choose a task. Work on a copy of the user's scene and keep source media unchanged.

The workflow in `skills/` is reusable. Bind data and timed corrections under `examples/orc/` apply to the released baseline only. Keep scene-specific measurements out of generic instructions. Use Blender with automatic script execution disabled for unfamiliar scenes. Keep recordings and generated projects local unless the user wants to share them.

For changes to the library, follow [the contributor guide](CONTRIBUTING.md) and run `python tests/check.py`. Report what you actually ran and any remaining visual or technical failures.
