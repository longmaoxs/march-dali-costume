#!/bin/sh
set -eu
BASE_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
WS_DIR=$(CDPATH= cd -- "$BASE_DIR/../.." && pwd)
mkdir -p "$WS_DIR/build/atlas-attribution-fix/qa"
{
  python3 - "$BASE_DIR" <<'PY'
import csv, json, sys
from pathlib import Path
base = Path(sys.argv[1])
c = list(csv.DictReader((base/'corrections.tsv').open(encoding='utf-8'), delimiter='\t'))
e = list(csv.DictReader((base/'evidence.csv').open(encoding='utf-8')))
r = list(csv.DictReader((base/'review.csv').open(encoding='utf-8')))
s = list(csv.DictReader((base/'sources.csv').open(encoding='utf-8')))
d = list(csv.DictReader((base/'dedup.csv').open(encoding='utf-8')))
l = list(csv.DictReader((base/'search-log.csv').open(encoding='utf-8')))
report = base.parent.parent / 'build' / 'atlas-attribution-fix' / 'offline-report.html'
print('const reportPath = ' + json.dumps(str(report.resolve())) + ';')
print('const workDir = ' + json.dumps(str((base.parent.parent/'build'/'atlas-attribution-fix'/'qa').resolve())) + ';')
print('const qaPath = ' + json.dumps(str((base/'offline-qa.json').resolve())) + ';')
print('const expectedCorrections = ' + str(len(c)) + ';')
print('const expectedEvidence = ' + str(len(e)) + ';')
print('const expectedReview = ' + str(len(r)) + ';')
print('const expectedSources = ' + str(len(s)) + ';')
print('const expectedDedup = ' + str(len(d)) + ';')
print('const expectedSearchLog = ' + str(len(l)) + ';')
print('const expectedFindings = 14;')
PY
  cat "$BASE_DIR/scripts/offline_qa.js"
} > "$WS_DIR/build/atlas-attribution-fix/qa/run_qa.js"
ego-browser nodejs < "$WS_DIR/build/atlas-attribution-fix/qa/run_qa.js"
