#!/bin/sh
set -eu
BASE_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
WS_DIR=$(CDPATH= cd -- "$BASE_DIR/../.." && pwd)
mkdir -p "$WS_DIR/build/atlas-tier-a-supplement/qa"
{
  python3 - "$BASE_DIR" <<'PY'
import csv, json, sys
from pathlib import Path
base = Path(sys.argv[1])
def n(name):
    with (base/name).open(encoding='utf-8') as f:
        return sum(1 for _ in csv.DictReader(f))
report = base.parent.parent / 'build' / 'atlas-tier-a-supplement' / 'report' / 'offline-report.html'
print('const reportPath = ' + json.dumps(str(report.resolve())) + ';')
print('const workDir = ' + json.dumps(str((base.parent.parent/'build'/'atlas-tier-a-supplement'/'qa').resolve())) + ';')
print('const qaPath = ' + json.dumps(str((base/'offline-qa.json').resolve())) + ';')
print('const expectedEvidence = ' + str(n('evidence.csv')) + ';')
print('const expectedCaptions = ' + str(n('captions.csv')) + ';')
print('const expectedDedup = ' + str(n('dedup.csv')) + ';')
print('const expectedReview = ' + str(n('review.csv')) + ';')
print('const expectedSources = ' + str(n('sources.csv')) + ';')
print('const expectedLiterature = ' + str(n('literature.csv')) + ';')
print('const expectedSearchLog = ' + str(n('search-log.csv')) + ';')
print('const expectedFindings = 11;')
print('const expectedImages = 21;')
print('const expectedFilterVisible = 17;')
PY
  cat "$BASE_DIR/scripts/offline_qa.js"
} > "$WS_DIR/build/atlas-tier-a-supplement/qa/run_qa.js"
ego-browser nodejs < "$WS_DIR/build/atlas-tier-a-supplement/qa/run_qa.js"
