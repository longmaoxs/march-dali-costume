#!/usr/bin/env bash
set -euo pipefail
PY=${PY:-/Users/louis/project/.venv-atlas/bin/python}
cd "$(dirname "$0")/.."
$PY tools/validate.py

# G1.5 实拍闸：当前所有证据包都还没有「≥3 张、≥2 角度、含近景」的实拍，
# 因此闸门必须拦住。拦不住说明闸失效，冒烟即失败。
if $PY tools/gate.py evidence/packs/heqing-diannan-bride; then
  echo "SMOKE FAIL：该包尚无多角度实拍，闸门却放行 —— G1.5 失效"
  exit 1
else
  echo "GATE BLOCKED as expected（G1.5 实拍闸生效）"
fi

echo "SMOKE OK"
