#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 || $# -gt 2 ]]; then
  echo "Usage: bash scripts/run_reproduction.sh DATASET [CUDA_DEVICE]" >&2
  exit 2
fi

dataset="$1"
cuda_device="${2:-0}"

: "${AFCLIP_ROOT:?Set AFCLIP_ROOT to the compatible upstream AF-CLIP directory}"
: "${DATA_ROOT:?Set DATA_ROOT to the dataset root expected by the loaders}"
: "${WEIGHT_ROOT:?Set WEIGHT_ROOT to the AF-CLIP checkpoint directory}"

case "$dataset" in
  mvtec)
    source_weights="visa"
    ;;
  visa|btad|dtd|dagm|mvtec_loco)
    source_weights="mvtec"
    ;;
  *)
    echo "Unsupported dataset: $dataset" >&2
    echo "Supported: mvtec visa btad dtd dagm mvtec_loco" >&2
    exit 2
    ;;
esac

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
private_dir="$repo_root/results/private"
raw_dir="$repo_root/results/raw"
mkdir -p "$private_dir" "$raw_dir"

runtime_log="$private_dir/${dataset}.runtime.log"
sanitized_log="$raw_dir/${dataset}.log"

for required in \
  "$AFCLIP_ROOT/main.py" \
  "$AFCLIP_ROOT/clip/clip.py" \
  "$WEIGHT_ROOT/${source_weights}_prompt.pt" \
  "$WEIGHT_ROOT/${source_weights}_adaptor.pt"; do
  if [[ ! -e "$required" ]]; then
    echo "Missing required path: $required" >&2
    exit 1
  fi
done

echo "Target dataset: $dataset"
echo "Checkpoint prefix: $source_weights"
echo "CUDA device: $cuda_device"

(
  cd "$AFCLIP_ROOT"
  CUDA_VISIBLE_DEVICES="$cuda_device" python -u main.py \
    --log_dir "$private_dir/upstream_${dataset}" \
    --dataset "$source_weights" \
    --test_dataset "$dataset" \
    --weight "$WEIGHT_ROOT" \
    --data_dir "$DATA_ROOT"
) 2>&1 | tee "$runtime_log"

python "$repo_root/scripts/sanitize_log.py" \
  "$runtime_log" "$sanitized_log" \
  --replace "$AFCLIP_ROOT=<AFCLIP_ROOT>" \
  --replace "$DATA_ROOT=<DATA_ROOT>" \
  --replace "$WEIGHT_ROOT=<WEIGHT_ROOT>"

python "$repo_root/scripts/parse_afclip_results.py"
echo "Completed: $dataset"
