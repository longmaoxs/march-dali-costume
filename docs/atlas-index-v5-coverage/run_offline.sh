#!/bin/sh
# 在 atlas-index-r2 工作区根目录执行；依赖 ego-browser。
# 重新生成报告后做 1280 / 390 断网双视口验收，结果写 offline-qa.json 与 qa/*.png。
set -eu
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
python3 docs/atlas-index-v5-coverage/build_v5.py >/dev/null
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("build/atlas-index-v5-coverage/report.html").resolve())) + ";")'
  cat docs/atlas-index-v5-coverage/verify_offline.js
) | ego-browser nodejs
cp build/atlas-index-v5-coverage/offline-qa.json docs/atlas-index-v5-coverage/offline-qa.json
