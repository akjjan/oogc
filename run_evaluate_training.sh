#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ALG_DIR="$ROOT_DIR/baseline-latest-oxXm57Lz/ogc2026/baseline"
CONDA_ENV="${CONDA_ENV:-ogc2026}"
TIMELIMIT="${1:-60}"
LIMIT="${2:-0}"
WORKERS="${3:-1}"

conda run -n "$CONDA_ENV" python "$ALG_DIR/evaluate_training.py" \
  --instance-dir "$ROOT_DIR/training_set1/train" \
  --instance-dir "$ROOT_DIR/train-set2-UXyrUSG6/train" \
  --timelimit "$TIMELIMIT" \
  --limit "$LIMIT" \
  --workers "$WORKERS"
