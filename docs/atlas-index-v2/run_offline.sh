#!/bin/sh
# Run from atlas-index-r2 workspace root. Requires ego-browser.
set -eu
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
REPORT="$ROOT/build/atlas-index-v2/report.html"
EXPECTED="$(python3 - <<'PY'
import json
d=json.load(open('build/atlas-index-v2/verification-data.json'))
print(sum(1 for _ in open('docs/atlas-index-v2/image-ledger.csv', encoding='utf-8'))-1)
PY
)"
(
  python3 -c 'import json,pathlib,sys; print("const reportPath = " + json.dumps(str(pathlib.Path("build/atlas-index-v2/report.html").resolve())) + "; const expectedImages = " + sys.argv[1] + ";")' "$EXPECTED"
  cat docs/atlas-index-v2/verify_offline.js
) | ego-browser nodejs
cp build/atlas-index-v2/offline-qa.json docs/atlas-index-v2/offline-qa.json
