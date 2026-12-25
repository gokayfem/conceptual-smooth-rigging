# Release files and verification

[Release v0.1.0](https://github.com/gokayfem/conceptual-smooth-rigging/releases/tag/v0.1.0) contains two editable Blender scenes, three silent videos, the skill ZIP and a SHA-256 manifest. Each Blender scene includes an audio strip from the source project. Mute the sequencer strip for silent playback in Blender.

Use [SHA256SUMS](SHA256SUMS) from this tag to check the downloads. Run this inside the checkout with the six downloaded files in the `downloads` directory.

```sh
cd downloads
shasum -a 256 -c ../docs/SHA256SUMS
```

For one asset, run `shasum -a 256 Warrior.blend` and compare the result with its manifest entry. On Linux you can use `sha256sum`.

## How the released scenes relate to the audit

The JSON reports in [the visual review](review/Review.md) identify the original scenes by hash. Local filesystem paths were removed from the two release copies. The decompressed files differ only in these strings. The packed data, rig and animation were retained.

Blender 5.2.2 with automatic script execution disabled reproduced identical body vertex positions and rig pose matrices in each original and its release copy at frames 1, 117, 133, 163, 1194, 1201, 1241, 1953, 2241 and 2400. The videos are unchanged from the reviewed exports.

### Weir.blend

- Audited scene SHA-256 `03ec1ddd23b18efddaae694cea857b8922fa43a65c763cc4bd20305713721e90`
- Release copy SHA-256 `46fbd3e24e165face5f45a6c2a1b6dadde45f47808da606075af9ad13db3f008`

### Warrior.blend

- Audited scene SHA-256 `e3cc916db827acbc9c6cbade43d0f8e5357f66af3286c45122a04d5efef0a58c`
- Release copy SHA-256 `0c166269ee2648e757b2112b14880ab297486fc5c3aa9e615a213be987d66b5f`
