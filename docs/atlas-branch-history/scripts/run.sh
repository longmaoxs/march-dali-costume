#!/bin/sh
# 一键复跑：构建 -> 结构/离线静态校验 -> 断网双视口验收（可选）。
# 用法：
#   sh scripts/run.sh            # 构建 + verify
#   sh scripts/run.sh --offline  # 构建 + verify + 1280/390 断网验收（需要 ego-browser）
set -eu
HERE="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
cd "$HERE"
python3 scripts/build.py
python3 scripts/verify.py
if [ "${1:-}" = "--offline" ]; then
  sh scripts/run_offline_qa.sh
fi
