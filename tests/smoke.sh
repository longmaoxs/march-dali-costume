#!/usr/bin/env bash
set -e
PY=${PY:-/Users/louis/project/.venv-atlas/bin/python}
cd "$(dirname "$0")/.."
$PY tools/validate.py
$PY tools/gate.py evidence/packs/heqing-diannan-bride
echo "SMOKE OK"
