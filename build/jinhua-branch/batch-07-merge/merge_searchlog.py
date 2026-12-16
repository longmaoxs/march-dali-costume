# -*- coding: utf-8 -*-
"""第七批：五路 search-log 归一并入正式 search-log.csv（9 列）。"""
import csv
from pathlib import Path

W = Path('/Users/louis/orca/workspaces/march-dali-costume')
MAIN = W / 'jinhua-atlas-pilot/01-evidence/jianchuan-jinhua-branch/search-log.csv'
LANES = [
    ('社交路', W / 'jinhua-atlas-pilot/build/jinhua-branch/batch-07-social/search-log-batch7.csv'),
    ('政务路', W / 'jinhua-lane-gov/build/jinhua-branch/batch-07-gov/search-log-batch07-gov.csv'),
    ('UGC路', W / 'jinhua-lane-ugc/build/jinhua-branch/batch-07-ugc/search-log.csv'),
    ('学术路', W / 'jinhua-lane-academic/build/jinhua-branch/batch-07-academic/logs/search-log.csv'),
    ('海外路', W / 'jinhua-lane-overseas/build/jinhua-branch/batch-07-overseas/manifests/route-search-log.csv'),
]
existing = MAIN.read_text(encoding='utf-8')
out = []
for lane, path in LANES:
    with path.open(encoding='utf-8-sig', newline='') as fh:
        rd = csv.reader(fh)
        header = next(rd)
        for r in rd:
            if not r or not r[0].strip():
                continue
            if len(header) == 9:
                date, branch, route, query, hits, usable, note, rnd, new_sha = r
            else:  # 海外路 12 列：date,branch,route,query,hits,usable,note,round,cost_pages,cost_time,cost_queries,new_sha
                date, branch, route, query, hits, usable, note, rnd = r[:8]
                new_sha = r[11]
                note = f"{note}；成本 {r[8]}页/{r[9]}/{r[10]}查询"
            out.append([date, branch, f'【{lane}】{route}', query, hits, usable, note, rnd, new_sha])

with MAIN.open('a', encoding='utf-8', newline='') as fh:
    csv.writer(fh, lineterminator='\n').writerows(out)
print('search-log +', len(out), 'rows; total lines now:')
print(sum(1 for _ in MAIN.open(encoding='utf-8')))
