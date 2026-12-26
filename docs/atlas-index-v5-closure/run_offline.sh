#!/bin/sh
# 在 atlas-index-r2 工作区根目录执行；依赖 ego-browser。
# 先跑 build_closure.py 重生 report.html，再做 1280 / 390 断网双视口验收，
# 结果写 offline-qa.json 与 qa/report-1280.png、qa/report-390.png。
set -eu
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
python3 docs/atlas-index-v5-closure/build_closure.py >/dev/null
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("docs/atlas-index-v5-closure/report.html").resolve())) + ";")'
  cat docs/atlas-index-v5-closure/verify_offline.js
) | /Users/louis/.local/bin/ego-browser nodejs
