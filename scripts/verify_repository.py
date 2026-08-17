#!/usr/bin/env python3
"""Verify repository structure, result completeness, and paper agreement."""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path


REQUIRED_DATASETS = {"mvtec", "visa", "btad", "dtd", "dagm", "mvtec_loco"}
COMPARE_METRICS = ["sample_cls_auroc", "sample_cls_ap", "pixel_auroc", "pixel_pro"]


def read_rows(path: Path) -> dict[str, dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return {row["dataset"]: row for row in csv.DictReader(handle)}


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument("--tolerance", type=float, default=0.11)
    parser.add_argument(
        "--structure-only",
        action="store_true",
        help="validate the portable overlay before sanitized result logs are added",
    )
    args = parser.parse_args()

    required_files = [
        "README.md",
        "LICENSE",
        "SOURCE_PROVENANCE.md",
        "environment.yml",
        "compat/UPSTREAM_REVISION.txt",
        "compat/BASE_CHECKSUMS.sha256",
        "compat/FINAL_CHECKSUMS.sha256",
        "checksums/AFCLIP_WEIGHTS.sha256",
        "results/summary.csv",
        "results/paper_targets.csv",
    ]
    missing = [item for item in required_files if not (root / item).is_file()]
    if missing:
        raise SystemExit("Missing required files: " + ", ".join(missing))

    if not args.structure_only:
        evidence_files = [
            "results/per_category.csv",
            "results/summary.json",
            *[f"results/raw/{dataset}.log" for dataset in sorted(REQUIRED_DATASETS)],
        ]
        missing_evidence = [item for item in evidence_files if not (root / item).is_file()]
        if missing_evidence:
            raise SystemExit("Missing final evidence files: " + ", ".join(missing_evidence))

    summary = read_rows(root / "results" / "summary.csv")
    missing_datasets = sorted(REQUIRED_DATASETS - set(summary))
    if missing_datasets:
        raise SystemExit("Missing result datasets: " + ", ".join(missing_datasets))

    targets = read_rows(root / "results" / "paper_targets.csv")
    failures: list[str] = []
    for dataset, target in targets.items():
        observed = summary[dataset]
        for metric in COMPARE_METRICS:
            delta = abs(float(observed[metric]) - float(target[metric]))
            if delta > args.tolerance:
                failures.append(f"{dataset}/{metric}: delta={delta:.4f}")
    if failures:
        raise SystemExit("Paper-agreement failures: " + "; ".join(failures))

    if not args.structure_only:
        incomplete_logs: list[str] = []
        for dataset in sorted(REQUIRED_DATASETS):
            log_path = root / "results" / "raw" / f"{dataset}.log"
            log_text = log_path.read_text(encoding="utf-8", errors="replace")
            if "Average:" not in log_text or dataset not in log_text.lower():
                incomplete_logs.append(dataset)
        if incomplete_logs:
            raise SystemExit("Incomplete sanitized logs: " + ", ".join(incomplete_logs))

    forbidden_binaries = list(root.rglob("*.pt")) + list(root.rglob("*.pth"))
    if forbidden_binaries:
        raise SystemExit("Checkpoint binaries must not be committed")

    # Build these expressions in pieces so this verifier does not flag its own
    # source code as a machine-path leak.
    identity_patterns = [
        re.compile("/" + "home/" + r"[^/\s]+"),
        re.compile(r"[A-Za-z]:" + r"\\" + "Users" + r"\\[^\\\s]+"),
    ]
    leaks: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if any(pattern.search(text) for pattern in identity_patterns):
            leaks.append(str(path.relative_to(root)))
    if leaks:
        raise SystemExit("Machine-path leakage: " + ", ".join(leaks))

    mode = "structure-only" if args.structure_only else "final"
    print(f"Repository verification ({mode}): PASSED")
    print("Datasets:", ", ".join(sorted(REQUIRED_DATASETS)))


if __name__ == "__main__":
    main()
