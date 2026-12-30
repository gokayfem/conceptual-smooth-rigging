# Release files and verification

> [!WARNING]
> The MIT license does not cover the 3D models, textures, animation or audio in `Warrior.blend` and `Weir.blend`, or the gallery and release media. Before reusing, redistributing or selling these assets, check their individual licenses. If no terms are listed, ask the rights holder for permission.

[Release v0.1.0](https://github.com/gokayfem/conceptual-smooth-rigging/releases/tag/v0.1.0) contains two editable Blender scenes, three silent videos, an additional scored edition, the skill ZIP and checksums. Each Blender scene includes an audio strip from the source project. Mute the sequencer strip for silent playback in Blender.

Use [SHA256SUMS](SHA256SUMS) from this tag to check the downloads. Run this inside the checkout with the six original downloads in the `downloads` directory.

```sh
cd downloads
shasum -a 256 -c ../docs/SHA256SUMS
```

For one asset, run `shasum -a 256 Warrior.blend` and compare the result with its manifest entry. On Linux you can use `sha256sum`.

## Full film with music

[Warrior-Scored.mp4](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Warrior-Scored.mp4) was added after the tagged release. Its video stream is identical to the silent full film. The stereo instrumental was generated with OpenAI Sound, then edited to match the takeoff, vault and landing. The original release files and their manifest are unchanged.

To check the scored version, download [Warrior-Scored.sha256](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Warrior-Scored.sha256) beside the MP4. From that directory run `shasum -a 256 -c Warrior-Scored.sha256`.

## How the released scenes relate to the audit

The JSON reports in [the visual review](review/Review.md) identify the original scenes by hash. Local filesystem paths were removed from the two release copies. The decompressed files differ only in these strings. The packed data, rig and animation were retained.

Blender 5.2.2 with automatic script execution disabled reproduced identical body vertex positions and rig pose matrices in each original and its release copy at frames 1, 117, 133, 163, 1194, 1201, 1241, 1953, 2241 and 2400. The videos are unchanged from the reviewed exports.

### Weir.blend

- Audited scene SHA-256 `03ec1ddd23b18efddaae694cea857b8922fa43a65c763cc4bd20305713721e90`
- Release copy SHA-256 `46fbd3e24e165face5f45a6c2a1b6dadde45f47808da606075af9ad13db3f008`

### Warrior.blend

- Audited scene SHA-256 `e3cc916db827acbc9c6cbade43d0f8e5357f66af3286c45122a04d5efef0a58c`
- Release copy SHA-256 `0c166269ee2648e757b2112b14880ab297486fc5c3aa9e615a213be987d66b5f`
