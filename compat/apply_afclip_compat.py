#!/usr/bin/env python3
from __future__ import annotations

import hashlib
from pathlib import Path
import shutil
import sys


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_checksums(path: Path) -> dict[str, str]:
    records: dict[str, str] = {}
    for line_number, raw_line in enumerate(
        path.read_text(encoding="utf-8").splitlines(),
        start=1,
    ):
        line = raw_line.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            raise SystemExit(
                f"ERROR: malformed checksum line {line_number} in {path}"
            )
        digest, relative = parts
        records[relative.strip()] = digest.strip()
    return records


def verify(root: Path, checksums: dict[str, str], label: str) -> bool:
    errors: list[str] = []
    for relative, expected in checksums.items():
        path = root / relative
        if not path.is_file():
            errors.append(f"missing: {relative}")
            continue
        actual = sha256(path)
        if actual != expected:
            errors.append(
                f"hash mismatch: {relative}\n"
                f"  expected: {expected}\n"
                f"  actual:   {actual}"
            )

    if errors:
        print(f"{label}: FAILED")
        for error in errors:
            print(error)
        return False

    print(f"{label}: PASSED")
    for relative in checksums:
        print(f"  OK: {relative}")
    return True


def replace_bytes_once(
    data: bytes,
    old: bytes,
    new: bytes,
    description: str,
) -> bytes:
    count = data.count(old)
    if count != 1:
        raise SystemExit(
            f"ERROR: expected one occurrence for {description}, found {count}"
        )
    return data.replace(old, new, 1)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(
            "Usage: apply_afclip_compat.py COMPAT_DIR AFCLIP_ROOT"
        )

    compat_dir = Path(sys.argv[1]).resolve()
    afclip_root = Path(sys.argv[2]).resolve()

    if not afclip_root.is_dir():
        raise SystemExit(
            f"ERROR: AF-CLIP directory does not exist: {afclip_root}"
        )

    base_checksums = load_checksums(
        compat_dir / "BASE_CHECKSUMS.sha256"
    )
    final_checksums = load_checksums(
        compat_dir / "FINAL_CHECKSUMS.sha256"
    )

    if verify(
        afclip_root,
        final_checksums,
        "Final AF-CLIP checksum validation",
    ):
        print("AF-CLIP compatibility layer is already applied.")
        return

    print()
    if not verify(
        afclip_root,
        base_checksums,
        "Pinned upstream checksum validation",
    ):
        raise SystemExit(
            "ERROR: source tree does not match the required upstream snapshot."
        )

    # 1. pandas 3 compatibility. Preserve all original bytes except this line.
    utils_path = afclip_root / "util/utils.py"
    utils_data = utils_path.read_bytes()
    utils_data = replace_bytes_once(
        utils_data,
        b'        df = df.append({"pro": mean(pros), "fpr": fpr, "threshold": th}, ignore_index=True)',
        b'        df.loc[len(df)] = {"pro": mean(pros), "fpr": fpr, "threshold": th}',
        "pandas compatibility update",
    )
    utils_path.write_bytes(utils_data)

    # 2. DAGM active-sample initialization. Preserve the source newline style.
    dagm_path = afclip_root / "dataset/dagm.py"
    dagm_data = dagm_path.read_bytes()

    if b"\r\n" in dagm_data:
        newline = b"\r\n"
    else:
        newline = b"\n"

    old_dagm = (
        b"        self.preprocess()  "
        + newline
        + b"        self.dataset_name = 'DAGM'"
    )
    new_dagm = (
        b"        self.preprocess()  "
        + newline
        + b"        self.update(self.category)"
        + newline
        + b"        self.dataset_name = 'DAGM'"
    )
    dagm_data = replace_bytes_once(
        dagm_data,
        old_dagm,
        new_dagm,
        "DAGM active-sample initialization",
    )
    dagm_path.write_bytes(dagm_data)

    # 3. Register the six benchmark loaders exactly as used experimentally.
    # The experimental file used CRLF line endings and a final newline.
    init_path = afclip_root / "dataset/__init__.py"
    init_data = b"\r\n".join(
        [
            b"from dataset.btad import BTADDataset",
            b"from dataset.mvtec import MVTecDataset",
            b"from dataset.mvtec_loco import MVTecLOCODataset",
            b"from dataset.visa import VisaDataset",
            b"from dataset.dtd import DTDDataset",
            b"from dataset.dagm import DAGMDataset",
            b"",
        ]
    )
    init_path.write_bytes(init_data)

    # 4. Install the added MVTec-LOCO loader byte-for-byte.
    shutil.copyfile(
        compat_dir / "mvtec_loco.py",
        afclip_root / "dataset/mvtec_loco.py",
    )

    print()
    if not verify(
        afclip_root,
        final_checksums,
        "Final AF-CLIP checksum validation",
    ):
        raise SystemExit(
            "ERROR: compatibility transformation did not produce "
            "the expected final sources."
        )

    print("AF-CLIP compatibility setup: PASSED")


if __name__ == "__main__":
    main()
