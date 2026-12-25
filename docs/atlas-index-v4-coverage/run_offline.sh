#!/bin/sh
# 在 atlas-index-r2 工作区根目录执行；依赖 ego-browser。
set -eu
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
python3 docs/atlas-index-v4-coverage/build_report.py >/dev/null
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("build/atlas-index-v4-coverage/report.html").resolve())) + "; const expectedImages = 0;")'
  cat docs/atlas-index-v4-coverage/verify_offline.js
) | ego-browser nodejs
cp build/atlas-index-v4-coverage/offline-qa.json docs/atlas-index-v4-coverage/offline-qa.json
