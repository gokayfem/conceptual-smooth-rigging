# Conceptual Smooth Rigging — Blender animation for AI agents

[![Checks](https://github.com/gokayfem/conceptual-smooth-rigging/actions/workflows/checks.yml/badge.svg)](https://github.com/gokayfem/conceptual-smooth-rigging/actions/workflows/checks.yml)

Use this skill to **create a scene from a brief, turn a reference into editable motion, or repair a rig that loses its shape**. It guides your agent through character modeling, movement, contact with scenery and checks across the whole action.

The original code, prompts and documentation are available under the [MIT License](LICENSE). Bundled tools retain their own license notices.

> [!WARNING]
> The MIT license does not cover the 3D models, textures, animation or audio in `Warrior.blend` and `Weir.blend`, or the gallery and release media. Before reusing, redistributing or selling these assets, check their individual licenses. If no terms are listed, ask the rights holder for permission.
>
> **External AI models and weights** have separate terms. For example, [GVHMR](https://github.com/zju3dv/GVHMR/blob/main/LICENSE) excludes commercial animation production for entertainment. Check the terms for the exact version and any required body models or checkpoints before use. See the [model trial guide](skills/conceptual-smooth-rigging/references/model-trials.md).

Run this in your animation project with Node.js 22.20+ and Git installed. No GitHub sign-in is required.

```bash
npx skills add gokayfem/conceptual-smooth-rigging
```

Choose `conceptual-smooth-rigging` and your agent. Open a new chat in that project, attach a scene or give its path, and try this.

> Use $conceptual-smooth-rigging on runner.blend. The thigh seems to disappear when the camera turns during the landing. Check both legs through the whole run. Keep the feet planted, save a revised scene, and show me the same landing from two angles.

**Starting without a scene?** Try the [new scene prompt](prompts/new-scene.md). **Just want to see the result?** [Watch the demo or open the rig](#try-the-orc-example). Neither requires a skill installation.

[Install options](#install) · [Gallery](#rigging-gallery) · [Prompt library](#prompt-library) · [Blender walkthrough](#try-the-orc-example) · [Skill guide](skills/conceptual-smooth-rigging/SKILL.md) · [Downloads](https://github.com/gokayfem/conceptual-smooth-rigging/releases/tag/v0.1.0)

## Rigging gallery

**[Watch the full film with music · 3:42](https://v3b.fal.media/files/b/0ab7e420/wo_JIgFxmA7wCIUhKou6A_Warrior-Scored.mp4)** · [Download the scored MP4](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Warrior-Scored.mp4)

Click a study to open its guide, correction code or scene. These excerpts come from one performance.

| | | |
|---|---|---|
| [![Orc vault](gallery/vault.webp)](skills/conceptual-smooth-rigging/references/interaction.md) | [![Thigh measurement rings](gallery/thigh.webp)](docs/review/Review.md) | [![Twist along the arm](gallery/arm.webp)](examples/orc/spindle.py) |
| Hand contact | Thigh width through a turn | Arm rotation |
| [![Pairs of points closing at the elbow](gallery/elbow.webp)](skills/conceptual-smooth-rigging/references/deformation.md) | [![Two views of the same landing](gallery/lands.webp)](prompts/visual-review.md) | [![Orc crossing the course](gallery/run.webp)](examples/orc/README.md) |
| Seam repair | Landing from two angles | Finished run |

**Compare the turns yourself.** Open [gallery/studies.html](gallery/studies.html) in a browser from a local checkout. It pairs earlier and revised frames with prompts you can reuse. On GitHub, [browse the illustrated review](docs/review/Review.md).

## Install

The installer copies the skill, its guides and tools. To create or modify a Blender scene, your agent also needs access to the files and a local Blender executable. A chat-only assistant can review supplied images and draft instructions or scripts.

- **Codex, Cursor and other supported agents** can use the command above. Installation defaults to the current project. Add `-g` for all your projects. In Codex, type `$conceptual-smooth-rigging` to select it.
- **Claude Code, Copilot and Gemini CLI** have [setup instructions and rules](adapters/README.md). The same guide includes templates for chat tools.
- **Manual installation** uses the [skill ZIP](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/conceptual-smooth-rigging.zip). For Codex, extract it into your project's `.agents/skills/` so the file is at `.agents/skills/conceptual-smooth-rigging/SKILL.md`. Keep its sibling folders.

To browse the examples and install from a local copy, clone the library into a sibling folder from your animation project.

```bash
git clone https://github.com/gokayfem/conceptual-smooth-rigging.git ../rigging-library
npx skills add ../rigging-library
```

If you already have a checkout, pass its path to `npx skills add`. To check discovery, start a fresh chat and ask your agent to open the skill and name the first test it would run on your scene.

## Prompt library

Pick a task, paste the prompt and replace the bracketed details. The [general brief](prompt.md) also works when you have several kinds of reference.

| You have | Start here | First result to inspect |
|---|---|---|
| An idea and no assets | [Create a scene](prompts/new-scene.md) | The hardest 4–8 seconds, rendered from two angles |
| Video, images or motion data | [Build editable motion](prompts/reference-to-motion.md) | A short matched performance with uncertain depth identified |
| A joint that pinches or twists | [Repair a joint](prompts/repair-joint.md) | The failing pose reproduced, then checked across the action |
| Feet sliding or hands missing a prop | [Fit movement to the environment](prompts/character-environment.md) | Contact and clearance on the animated set |
| A rendered film or a finished scene | [Review the performance](prompts/visual-review.md) | Timecoded findings, evidence and remaining uncertainty |

## Try the orc example

1. [Download Warrior.blend](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Warrior.blend) and open it in Blender 5.2.2. The editable rig plays without installing the skill or running a script.
2. Jump to frame **1241**, then **2241**. Orbit the character while paused. Watch what the knee hides as you look along the thigh. Play the surrounding frames to see the hip crease under load.
3. [Run a three-pose check](docs/first-check.md) or [rebuild from the earlier rig](examples/orc/README.md). The rebuild uses corrections fitted to this character and performance.

[Silent full study · 3:42](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Warrior.mp4) · [Uninterrupted parkour · 0:40](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Action.mp4) · [Before and after · 0:28](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Comparison.mp4)

All films are text-free 1080p60. The [scored version](#rigging-gallery) adds instrumental music to the full study. The three downloads above are silent. The scene includes the 40-second action and its original audio strip. The film edit and overlays were made separately. Some hip armor still bends into the crease, and some underarm surfaces intersect. See the [measurements and remaining defects](docs/review/Review.md).

## Inside the library

| Folder | Use it for |
|---|---|
| [skills/conceptual-smooth-rigging](skills/conceptual-smooth-rigging/SKILL.md) | Installable workflow, 18 reference guides, 14 scripts and bundled toolkits |
| [prompts](prompt.md) and [adapters](adapters/README.md) | Ready-to-use requests and agent setup |
| [examples/orc](examples/orc/README.md) | Blender builder, fitted data and comparison script |
| [docs/review](docs/review/Review.md) | Frame maps, stills and measurements from the full run |
| [tests](tests/check.py) | Offline library checks with Python, NumPy and SciPy |

[Verify release files](docs/release.md) · [Contribute](CONTRIBUTING.md) · [Changes](CHANGELOG.md)

## Citation

If you use this repository in your work, please cite it using the BibTeX below or the [citation metadata](CITATION.cff). Please also cite any third-party work you use.

Repository maintained by [Gökay Aydoğan](https://www.researchgate.net/profile/Goekay-Aydogan-2) at [fal.ai](https://fal.ai) ([ORCID](https://orcid.org/0000-0002-2343-9433) · [gokay@fal.ai](mailto:gokay@fal.ai)).

<details>
<summary>📚 <i>BibTeX</i></summary>

```bibtex
@misc{aydogan2026conceptualsmoothrigging,
  author       = {Gökay Aydoğan},
  title        = {{Conceptual Smooth Rigging — Blender animation for AI agents}},
  year         = {2026},
  howpublished = {\url{https://github.com/gokayfem/conceptual-smooth-rigging}},
  note         = {GitHub repository, fal.ai},
  url          = {https://github.com/gokayfem/conceptual-smooth-rigging}
}
```

</details>
