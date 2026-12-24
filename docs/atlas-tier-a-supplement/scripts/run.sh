#!/bin/sh
set -eu
BASE_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
python3 "$BASE_DIR/scripts/build_dataset.py"
python3 "$BASE_DIR/scripts/build_report.py"
python3 "$BASE_DIR/scripts/verify.py"
if [ "${1:-}" = "--offline" ]; then
  sh "$BASE_DIR/scripts/run_offline_qa.sh"
  python3 "$BASE_DIR/scripts/verify.py"
fi
