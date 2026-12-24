#!/bin/sh
set -eu
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
python3 docs/atlas-index-v2b/verify_v2b.py
python3 docs/atlas-index-v2b/build_report.py
sh docs/atlas-index-v2b/run_offline.sh
python3 docs/atlas-index-v2b/finalize.py
