#!/bin/sh
set -eu
BASE_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
WS_DIR=$(CDPATH= cd -- "$BASE_DIR/../.." && pwd)
mkdir -p "$WS_DIR/build/atlas-geography-check-qa"
{
  python3 - "$BASE_DIR" <<'PY'
import json, sys, csv
from pathlib import Path
base = Path(sys.argv[1])
v = list(csv.DictReader((base/'village-branch.tsv').open(encoding='utf-8'), delimiter='\t'))
s = list(csv.DictReader((base/'sources.csv').open(encoding='utf-8')))
r = list(csv.DictReader((base/'review.csv').open(encoding='utf-8')))
print('const reportPath = ' + json.dumps(str((base/'offline-report.html').resolve())) + ';')
print('const workDir = ' + json.dumps(str((base.parent.parent/'build'/'atlas-geography-check-qa').resolve())) + ';')
print('const qaPath = ' + json.dumps(str((base/'offline-qa.json').resolve())) + ';')
print('const expectedChecks = ' + str(len(v)) + ';')
print('const expectedSources = ' + str(len(s)) + ';')
print('const expectedReviews = ' + str(len(r)) + ';')
PY
  cat "$BASE_DIR/scripts/offline_qa.js"
} > "$WS_DIR/build/atlas-geography-check-qa/run_qa.js"
ego-browser nodejs < "$WS_DIR/build/atlas-geography-check-qa/run_qa.js"
