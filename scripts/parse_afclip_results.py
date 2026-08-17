#!/usr/bin/env python3
"""Parse category and average metrics from sanitized AF-CLIP logs."""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path


METRIC_PATTERN = (
    r"Sample_CLS_AUROC:\s*(?P<sample_cls_auroc>[0-9.]+)\s+"
    r"Sample_CLS_AP:\s*(?P<sample_cls_ap>[0-9.]+)\s+"
    r"Sample_CLS_max-F1:\s*(?P<sample_cls_max_f1>[0-9.]+)\s+"
    r"Pixel_AUROC:\s*(?P<pixel_auroc>[0-9.]+)\s+"
    r"Pixel_AP:\s*(?P<pixel_ap>[0-9.]+)\s+"
    r"Pixel_max-F1:\s*(?P<pixel_max_f1>[0-9.]+)\s+"
    r"Pixel_PRO:\s*(?P<pixel_pro>[0-9.]+)"
)
CATEGORY_RE = re.compile(r"Category\s+(?P<category>[^:]+):\s+" + METRIC_PATTERN)
AVERAGE_RE = re.compile(r"Average:\s+" + METRIC_PATTERN)
SECTION_RE = re.compile(r"-{10,}(?P<dataset>[A-Za-z0-9_]+)-{10,}")

METRICS = [
    "sample_cls_auroc",
    "sample_cls_ap",
    "sample_cls_max_f1",
    "pixel_auroc",
    "pixel_ap",
    "pixel_max_f1",
    "pixel_pro",
]


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", type=Path, default=root / "results" / "raw")
    parser.add_argument("--output-dir", type=Path, default=root / "results")
    return parser.parse_args()


def percentages(match: re.Match[str]) -> dict[str, float]:
    return {metric: round(float(match.group(metric)) * 100.0, 6) for metric in METRICS}


def parse_log(path: Path) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    sections = list(SECTION_RE.finditer(text))
    categories: list[dict[str, object]] = []
    summaries: list[dict[str, object]] = []

    for index, section in enumerate(sections):
        dataset = section.group("dataset").lower()
        start = section.end()
        end = sections[index + 1].start() if index + 1 < len(sections) else len(text)
        block = text[start:end]

        for match in CATEGORY_RE.finditer(block):
            categories.append(
                {
                    "dataset": dataset,
                    "category": match.group("category").strip(),
                    **percentages(match),
                    "source_log": path.name,
                }
            )

        averages = list(AVERAGE_RE.finditer(block))
        if averages:
            summaries.append(
                {
                    "dataset": dataset,
                    **percentages(averages[-1]),
                    "source_log": path.name,
                }
            )

    return categories, summaries


def write_csv(path: Path, rows: list[dict[str, object]], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    all_categories: list[dict[str, object]] = []
    all_summaries: list[dict[str, object]] = []
    for path in sorted(args.input_dir.glob("*.log")):
        categories, summaries = parse_log(path)
        all_categories.extend(categories)
        all_summaries.extend(summaries)

    # Keep the last complete log for a dataset if more than one is present.
    summary_by_dataset = {str(row["dataset"]): row for row in all_summaries}
    all_summaries = [summary_by_dataset[key] for key in sorted(summary_by_dataset)]
    all_categories.sort(key=lambda row: (str(row["dataset"]), str(row["category"])))

    category_fields = ["dataset", "category", *METRICS, "source_log"]
    summary_fields = ["dataset", *METRICS, "source_log"]
    write_csv(args.output_dir / "per_category.csv", all_categories, category_fields)
    write_csv(args.output_dir / "summary.csv", all_summaries, summary_fields)
    (args.output_dir / "summary.json").write_text(
        json.dumps(all_summaries, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Parsed {len(all_categories)} categories and {len(all_summaries)} datasets")


if __name__ == "__main__":
    main()
