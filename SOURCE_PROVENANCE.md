# Source provenance

## AF-CLIP

- Official repository: <https://github.com/Faustinaqq/AF-CLIP>
- Pinned revision: `bb7edec4128a76f29cb573cd3002538bf250b2fe`
- Original GitHub-generated source ZIP SHA-256: `2cb42b5a2b94b0b39aed6d54d755ffb96ea4c08bee4989c63c34e333db124261`

The revision identifier was recovered from the comment field of the original GitHub-generated source archive used for the experiments. The compatibility utility verifies exact upstream file hashes before applying any changes and verifies the final file hashes afterward.

## Compatibility changes

The deterministic compatibility layer under `compat/` applies only the following changes:

1. pandas 3 compatibility in `util/utils.py`;
2. DAGM active-sample initialization;
3. registration of the six evaluated dataset loaders;
4. addition of the MVTec-LOCO evaluation loader.

See `compat/BASE_CHECKSUMS.sha256`, `compat/FINAL_CHECKSUMS.sha256`, and `compat/README.md`.

## Redistribution boundary

The pinned AF-CLIP snapshot contained no explicit software license file. This repository therefore does not redistribute:

- AF-CLIP source code;
- AF-CLIP pretrained checkpoints;
- OpenAI CLIP weights;
- benchmark datasets.

Only independently written reproduction utilities, deterministic compatibility material, hashes, documentation, and result logs are included. The MIT License in this repository applies only to those independently released components.

## Experimental platform

- Operating system: Ubuntu 22.04
- GPU: NVIDIA A40 46 GB
- CUDA driver capability: 12.2
- Input size: 518
- Backbone: CLIP ViT-L/14@336px
- Feature layers: 6, 12, 18, 24
- Evaluation seed: 122

All committed logs must be sanitized to remove local usernames and absolute machine paths.
