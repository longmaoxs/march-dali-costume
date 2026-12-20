#!/bin/sh
set -eu
BASE_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
WS_DIR=$(CDPATH= cd -- "$BASE_DIR/../.." && pwd)
mkdir -p "$WS_DIR/build/atlas-draw-readiness-qa"
{
  python3 - "$BASE_DIR" <<'PY'
import json, sys, csv
from pathlib import Path
base = Path(sys.argv[1])
rows = list(csv.DictReader((base/'matrix.tsv').open(encoding='utf-8'), delimiter='\t'))
sources = list(csv.DictReader((base/'sources-index.csv').open(encoding='utf-8')))
summary = json.loads((base/'summary.json').read_text(encoding='utf-8'))
from collections import Counter
tc = Counter(r['tier'] for r in rows)
ev = [r for r in rows if r['row_kind']=='evidence_cell']
fm = [r for r in rows if r['row_kind']=='form_study_basis']
print('const reportPath = ' + json.dumps(str((base/'offline-report.html').resolve())) + ';')
print('const workDir = ' + json.dumps(str((base.parent.parent/'build'/'atlas-draw-readiness-qa').resolve())) + ';')
print('const qaPath = ' + json.dumps(str((base/'offline-qa.json').resolve())) + ';')
print('const expectedRows = ' + str(len(rows)) + ';')
print('const expectedA = ' + str(tc.get('A',0)) + ';')
print('const expectedB = ' + str(tc.get('B',0)) + ';')
print('const expectedC = ' + str(tc.get('C',0)) + ';')
print('const expectedAevidence = ' + str(sum(1 for r in ev if r['tier']=='A')) + ';')
print('const expectedBranchRows = ' + str(len(summary['branch_summary'])) + ';')
print('const expectedSources = ' + str(len(sources)) + ';')
print('const expectedFormParts = ' + str(len(fm)) + ';')
print('const expectedFormItems = ' + str(len(summary['form_items'])) + ';')
print('const expectedFindings = 10;')
print('const expectedPilots = 12;')
print('const expectedPriorities = 15;')
print('const expectedBranchZhoucheng = ' + str(sum(1 for r in rows if r['branch_id']=='dali-zhoucheng')) + ';')
print('const expectedPartHead = ' + str(sum(1 for r in rows if r['part']=='head')) + ';')
PY
  cat "$BASE_DIR/scripts/offline_qa.js"
} > "$WS_DIR/build/atlas-draw-readiness-qa/run_qa.js"
ego-browser nodejs < "$WS_DIR/build/atlas-draw-readiness-qa/run_qa.js"
