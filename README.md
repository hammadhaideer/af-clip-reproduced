# AF-CLIP Reproduced

<p align="center">
  <img src="assets/evidence-status.svg" alt="AF-CLIP public evidence status" width="100%">
</p>

[![Structure check](https://github.com/hammadhaideer/af-clip-reproduced/actions/workflows/structure-check.yml/badge.svg)](https://github.com/hammadhaideer/af-clip-reproduced/actions/workflows/structure-check.yml)

Reproducible zero-shot evaluation of **AF-CLIP: Zero-Shot Anomaly Detection via Anomaly-Focused CLIP Adaptation** (ACM Multimedia 2025) on six industrial anomaly-detection benchmarks.

This repository is an independent reproducibility wrapper. It pins the upstream source revision, applies deterministic compatibility fixes, verifies checkpoint hashes, provides portable launch and parsing scripts, and publishes category-level and aggregate results.

## Reproduction status

The committed aggregate tables report agreement with five paper-reported industrial benchmarks at one-decimal precision, plus an MVTec-LOCO extension. However, the six sanitized raw logs required by the default verifier are absent from the public Git tree. Treat these as reported summary values rather than a fully independently verifiable reproduction archive.

| Dataset | Source weights | Image AUROC | Image AP | Pixel AUROC | Pixel PRO | Status |
|---|---|---:|---:|---:|---:|---|
| MVTec-AD | VisA | 92.92 | 96.75 | 92.34 | 85.65 | Reported match |
| VisA | MVTec-AD | 88.48 | 89.90 | 96.25 | 88.72 | Reported match |
| BTAD | MVTec-AD | 94.33 | 95.26 | 94.41 | 78.38 | Reported match |
| DTD-Synthetic | MVTec-AD | 97.94 | 99.15 | 98.57 | 93.82 | Reported match |
| DAGM | MVTec-AD | 98.66 | 94.61 | 97.13 | 93.10 | Reported match |
| MVTec-LOCO | MVTec-AD | 59.45 | 74.13 | 63.85 | 58.59 | Extension |

All values are percentages and macro-averaged across dataset categories. Complete category-level values are generated from the sanitized raw logs by `scripts/parse_afclip_results.py`.

## Scope

Included:

- Zero-shot image-level anomaly classification.
- Zero-shot pixel-level anomaly localization.
- MVTec-AD, VisA, BTAD, DTD-Synthetic, DAGM, and MVTec-LOCO.
- Image AUROC/AP and pixel AUROC/AP/PRO/max-F1.
- Exact checkpoint and source provenance.

Not included:

- AF-CLIP+ few-shot experiments.
- Medical datasets from the original paper.
- Upstream AF-CLIP source code or pretrained weights.

The launch and compatibility wrapper supports the stated six-dataset zero-shot scope. The public evidence archive is incomplete until the corresponding sanitized raw logs are available and the default verifier passes.

The GitHub Actions badge above reports only the `--structure-only` check. It does not mean the six raw logs are present or that the full evidence verifier passes.

## Upstream source

Official project: <https://github.com/Faustinaqq/AF-CLIP>

Pinned revision:

```text
bb7edec4128a76f29cb573cd3002538bf250b2fe
```

The pinned upstream snapshot did not contain an explicit software license. Therefore, its source and checkpoints are not redistributed here. Obtain them from the authors, then apply the deterministic compatibility layer:

```bash
bash compat/apply_afclip_compat.sh /path/to/AF-CLIP
```

The patch utility verifies both the input and final file hashes. See `SOURCE_PROVENANCE.md` and `compat/README.md`.

## Environment

Create the reference environment:

```bash
conda env create -f environment.yml
conda activate afclip-repro
```

PyTorch/CUDA builds may be adjusted for the local driver. The reported runs used an NVIDIA A40 46 GB GPU, Ubuntu 22.04, and CUDA 12.2.

## Datasets

Set `DATA_ROOT` to a directory containing the dataset folders expected by the compatible upstream loaders:

```text
DATA_ROOT/
├── mvtec
├── visa
├── btad
├── dtd
├── dagm
└── mvtec_loco
```

Datasets are not redistributed. Follow their official licenses and download procedures.

## Checkpoints

Set `WEIGHT_ROOT` to the directory containing:

```text
mvtec_adaptor.pt
mvtec_prompt.pt
visa_adaptor.pt
visa_prompt.pt
```

Verify them against `checksums/AFCLIP_WEIGHTS.sha256`:

```bash
cd "$WEIGHT_ROOT"
sha256sum -c /path/to/af-clip-reproduced/checksums/AFCLIP_WEIGHTS.sha256
```

## Run

Export the three local paths and run one dataset. The second argument is the physical CUDA device index.

```bash
export AFCLIP_ROOT=/path/to/compatible/AF-CLIP
export DATA_ROOT=/path/to/datasets
export WEIGHT_ROOT=/path/to/weights

bash scripts/run_reproduction.sh mvtec 0
bash scripts/run_reproduction.sh visa 0
```

Supported names are `mvtec`, `visa`, `btad`, `dtd`, `dagm`, and `mvtec_loco`. The launcher automatically enforces the correct cross-dataset checkpoint direction.

Parse and validate all completed logs:

```bash
python scripts/parse_afclip_results.py
python scripts/verify_repository.py
```

Before result logs have been collected, the portable repository overlay itself can be checked with:

```bash
python scripts/verify_repository.py --structure-only
```

The default final verification is intentionally stricter: it requires sanitized raw logs for all six datasets plus the generated category-level CSV and JSON summary. In the current public checkout it fails because those logs are missing. `--structure-only` checks the wrapper and summary tables; it does not establish completed inference or raw-log provenance. Do not reconstruct synthetic logs from aggregate values.

## Repository layout

```text
.
├── assets/
│   └── evidence-status.svg
├── checksums/                 checkpoint hashes only
├── compat/                    deterministic upstream compatibility layer
├── docs/                      protocol details
├── results/
│   ├── raw/                   sanitized evaluation logs
│   ├── paper_targets.csv
│   ├── per_category.csv
│   └── summary.csv
├── scripts/                   run, sanitize, parse, and verify utilities
├── SOURCE_PROVENANCE.md
└── environment.yml
```

## Method citation

```bibtex
@inproceedings{fang2025afclip,
  title     = {AF-CLIP: Zero-Shot Anomaly Detection via Anomaly-Focused CLIP Adaptation},
  author    = {Fang, Qingqing and Lv, Wenxi and Su, Qinliang},
  booktitle = {Proceedings of the 33rd ACM International Conference on Multimedia},
  year      = {2025},
  doi       = {10.1145/3746027.3755635}
}
```

## License

The independently written wrapper, utilities, and documentation in this repository are released under the MIT License. This license does **not** apply to AF-CLIP, its checkpoints, CLIP, or the benchmark datasets.
