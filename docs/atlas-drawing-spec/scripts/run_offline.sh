#!/bin/sh
# 在 atlas-index-r2 工作区根运行。依赖 ego-browser（本地 /Users/louis/.local/bin/ego-browser）。
set -eu
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
REPORT="docs/atlas-drawing-spec/report.html"
EXPECTED=0   # 本报告为纯文本离线件：不含任何图片
(
  python3 -c 'import json,pathlib,sys; print("const reportPath = " + json.dumps(str(pathlib.Path(sys.argv[1]).resolve())) + "; const expectedImages = " + sys.argv[2] + ";")' "$REPORT" "$EXPECTED"
  cat docs/atlas-drawing-spec/scripts/verify_offline.js
) | ego-browser nodejs
echo "offline-qa.json written: docs/atlas-drawing-spec/offline-qa.json"
