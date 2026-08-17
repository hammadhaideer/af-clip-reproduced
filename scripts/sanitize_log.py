#!/usr/bin/env python3
"""Sanitize machine-specific paths in an AF-CLIP runtime log."""

from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--replace",
        action="append",
        default=[],
        metavar="SOURCE=TARGET",
        help="literal replacement; may be repeated",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    text = args.input.read_text(encoding="utf-8", errors="replace")

    replacements: list[tuple[str, str]] = []
    for item in args.replace:
        if "=" not in item:
            raise SystemExit(f"Invalid --replace value: {item!r}")
        source, target = item.split("=", 1)
        replacements.append((source, target))

    home = str(Path.home())
    replacements.append((home, "<HOME>"))
    for source, target in sorted(replacements, key=lambda pair: len(pair[0]), reverse=True):
        if source:
            text = text.replace(source, target)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(text, encoding="utf-8")
    print(f"Wrote sanitized log: {args.output}")


if __name__ == "__main__":
    main()
