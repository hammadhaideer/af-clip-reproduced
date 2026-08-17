# Evaluation protocol

## Cross-dataset checkpoint direction

| Target dataset | Checkpoint prefix | Auxiliary training dataset |
|---|---|---|
| MVTec-AD | `visa` | VisA |
| VisA | `mvtec` | MVTec-AD |
| BTAD | `mvtec` | MVTec-AD |
| DTD-Synthetic | `mvtec` | MVTec-AD |
| DAGM | `mvtec` | MVTec-AD |
| MVTec-LOCO | `mvtec` | MVTec-AD |

The launcher encodes this mapping and refuses unknown dataset names.

## Fixed evaluation configuration

- Model: `ViT-L/14@336px`
- Input size: 518
- Batch size: 8
- Feature layers: 6, 12, 18, 24
- Memory layers: 6, 12, 18, 24
- Prompt length: 12
- Seed: 122
- Few-shot count: 0

## Metrics

The upstream evaluator reports category-level and macro-average:

- image/sample AUROC;
- image/sample AP;
- image/sample max-F1;
- pixel AUROC;
- pixel AP;
- pixel max-F1;
- pixel PRO.

The parser converts the upstream 0–1 values to percentages without recomputing or rounding category metrics. Paper comparisons use the paper's one-decimal precision.

## MVTec-LOCO

MVTec-LOCO is an additional cross-dataset evaluation and is not presented as an original AF-CLIP paper result. It uses the MVTec-trained prompt and adaptor checkpoint under the same zero-shot evaluation settings.
