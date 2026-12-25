# Use the skill with your assistant

Choose **one** route below. The [skill](../skills/conceptual-smooth-rigging/SKILL.md) contains the workflow. The [brief and examples](../prompt.md) tell the assistant what you want it to make or fix.

## Get a private checkout

Use a GitHub account with repository access. In a terminal with GitHub CLI authenticated, run the following outside your animation project.

```sh
gh repo clone gokayfem/conceptual-smooth-rigging
export CSR="$PWD/conceptual-smooth-rigging"
```

If you already have a checkout, set `CSR` to its absolute path. Run the installation commands from your animation project in the same terminal. Keep the checkout and any copied files private. Review the scripts before allowing execution. A local installation can still send context to your assistant provider under your account settings.

## Agents with skill support

Copy the entire `skills/conceptual-smooth-rigging/` directory into the agent's skill directory. Preserve the nested `references/`, `assets/` and `scripts/`. To use the checkout without installing anything, give your agent its absolute path and ask it to read `skills/conceptual-smooth-rigging/SKILL.md`.

## Claude Code

For [one session](https://code.claude.com/docs/en/plugins), run

```sh
claude --plugin-dir "$CSR"
```

For a persistent installation, register the checkout as a [local marketplace](https://code.claude.com/docs/en/plugin-marketplaces) and install its plugin.

```sh
claude plugin marketplace add "$CSR"
claude plugin install conceptual-smooth-rigging@conceptual-smooth-rigging
```

Start a new session and ask Claude to use the conceptual-smooth-rigging skill.

## Gemini CLI

Install the [extension](https://geminicli.com/docs/extensions/reference/) from the checkout.

```sh
gemini extensions install "$CSR"
```

Start a new session and run [`/skills list`](https://geminicli.com/docs/cli/skills/) to check for `conceptual-smooth-rigging`.

## Cursor and GitHub Copilot

Copy the appropriate rule to the indicated path relative to the root of your animation project. Create the destination directory if needed.

| Editor | Copy this file | Destination |
|---|---|---|
| [Cursor rules](https://cursor.com/docs/context/rules) | [conceptual-smooth-rigging.mdc](cursor/conceptual-smooth-rigging.mdc) | `.cursor/rules/conceptual-smooth-rigging.mdc` |
| [Copilot path-specific instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions) | [rigging.instructions.md](copilot/rigging.instructions.md) | `.github/instructions/rigging.instructions.md` |

The rules point to the skill. Give the agent access to the checkout or install the skill separately. Adjust the file patterns to your project. If a rule does not activate, point the agent directly to `SKILL.md`. A rule matching a `.blend` filename does not give an editor the ability to read the scene.

## Chat assistants

Follow the instructions for a [custom GPT](chatgpt-custom-gpt.md), [Claude Project](claude-project.md) or [Gemini Gem](gemini-gem.md). For any other assistant, use the [shared instructions](universal-system-prompt.md). Upload only material you are authorized to share with that service. Keep credentials out of prompts and knowledge files.

## Check that it works

Ask the assistant to locate the reference for an upper leg that seems to shrink during a camera turn. It should open [deformation.md](../skills/conceptual-smooth-rigging/references/deformation.md) and explain how to compare the projected hip-to-knee length with the narrowest measured width of the posed thigh.

The adapters supply instructions. Scene edits and native playback require access to Blender and the project. Some checks require Python dependencies or FFmpeg. The [orc example](../examples/orc/README.md) requires a separate scene download. A screenshot can reveal a suspicious silhouette, but it cannot establish that tissue lost volume.
