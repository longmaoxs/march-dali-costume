#!/bin/sh
set -eu
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
python3 docs/atlas-index-v2/verify_v2.py
python3 docs/atlas-index-v2/build_report.py
sh docs/atlas-index-v2/run_offline.sh
python3 docs/atlas-index-v2/finalize.py
