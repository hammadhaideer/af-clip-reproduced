#!/usr/bin/env bash
set -euo pipefail

COMPAT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ "$#" -ne 1 ]; then
    echo "Usage:"
    echo "  bash third_party/afclip_compat/apply_afclip_compat.sh /path/to/AF-CLIP"
    exit 1
fi

python "$COMPAT_DIR/apply_afclip_compat.py" "$COMPAT_DIR" "$1"
