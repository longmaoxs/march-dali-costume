# -*- coding: utf-8 -*-
"""数据自检：只读，不改任何文件。输出 build/atlas-drawing-spec/selfcheck.json 与终端摘要。"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec_lib as S      # noqa: E402
import spec_content as C  # noqa: E402

OUT = HERE.parent
IDX = OUT.parent
WS = IDX.parent
BUILD = WS / 'build/atlas-drawing-spec'
res = {}
fail = []

prof = S.cells_profile()
res['cells_from_core'] = len(prof)

mrows = list(csv.DictReader(open(IDX / 'atlas-index-v2b/matrix-update.csv', encoding='utf-8')))
a_ev = [r for r in mrows if r['tier'] == 'A' and r['row_kind'] == 'evidence_cell']
res['matrix_A_all'] = sum(1 for r in mrows if r['tier'] == 'A')
res['matrix_A_evidence_cells'] = len(a_ev)
keys_core = {(c['branch'], c['age'], c['occasion'], c['part']) for c in prof}
keys_mx = {(r['branch_id'], r['age_group'], r['occasion'], r['part']) for r in a_ev}
res['A_keys_equal'] = keys_core == keys_mx
if not keys_core == keys_mx:
    fail.append('A 证据格键集合与矩阵不一致')

# 三档计数（只读复核）
tc = {}
for r in mrows:
    tc[r['tier']] = tc.get(r['tier'], 0) + 1
res['tier_counts'] = tc

tasks = list(csv.DictReader(open(OUT / 'drawing-tasks.csv', encoding='utf-8')))
blanks = list(csv.DictReader(open(OUT / 'blank-fields.csv', encoding='utf-8')))
props = list(csv.DictReader(open(OUT / 'proportion-refs.csv', encoding='utf-8')))
srcs = list(csv.DictReader(open(OUT / 'sources.csv', encoding='utf-8')))
res['rows'] = dict(tasks=len(tasks), blanks=len(blanks), props=len(props), sources=len(srcs))

# 锚点复核（独立于 builder 再算一遍）
by_id = {c['cell_id']: c for c in prof}
bad_anchor = []
for cid, sp in C.CELLS.items():
    ids = {r['record_id']: r for r in by_id[cid]['records']}
    for it in sp['items']:
        for a in it['anchors']:
            if a not in ids or ids[a]['kind'] not in S.IMAGE_KINDS:
                bad_anchor.append('%s/%s/%s' % (cid, it['item'], a))
res['anchors_total'] = sum(len(it['anchors']) for sp in C.CELLS.values() for it in sp['items'])
res['anchors_bad'] = bad_anchor
if bad_anchor:
    fail.append('锚点复核失败')

# 任务行完整性：每行必填
need = ['cell_id', 'matrix_row_id', 'status', 'evidence_mode', 'part_visible_in_photo',
        'proportion_ref', 'color_pattern_basis', 'style_format', 'gate_unmet', 'forbidden_invention']
empty = [(t['task_id'], k) for t in tasks for k in need if not t[k].strip()]
res['task_empty_fields'] = empty
if empty:
    fail.append('任务行存在空字段')

# 留空行完整性
need_b = ['blank_field', 'blank_kind', 'reason', 'unlock_condition', 'affects']
empty_b = [(b['blank_id'], k) for b in blanks for k in need_b if not b[k].strip()]
res['blank_empty_fields'] = empty_b
if empty_b:
    fail.append('留空行存在空字段')

# 比例参照引用闭合
pr_ids = {p['pr_id'] for p in props}
refd = set()
for t in tasks:
    for m in re.findall(r'PR-\d\d', t['proportion_ref']):
        refd.add(m)
res['pr_defined'] = sorted(pr_ids)
res['pr_referenced'] = sorted(refd)
res['pr_missing'] = sorted(refd - pr_ids)
if refd - pr_ids:
    fail.append('任务书引用了未定义的比例参照')

# 判定口径
res['verdict'] = dict(
    drawable=sum(1 for c in C.CELLS if '可试画' in C.CELLS[c]['verdict']),
    blank=sum(1 for c in C.CELLS if '必须留空' in C.CELLS[c]['verdict']),
    task_draw=sum(1 for t in tasks if t['status'] == '可试画'),
    task_blank=sum(1 for t in tasks if t['status'] == '必须留空'),
)
if res['verdict']['drawable'] + res['verdict']['blank'] != 25:
    fail.append('格判定总数不等于 25')

# 报告无图
html = (OUT / 'report.html').read_text(encoding='utf-8')
res['report'] = dict(
    bytes=len(html.encode('utf-8')),
    img_tags=len(re.findall(r'<img\b', html, re.I)),
    script_tags=len(re.findall(r'<script\b', html, re.I)),
    link_tags=len(re.findall(r'<link\b', html, re.I)),
    http_urls=len(re.findall(r'https?://', html)),
    data_uri_images=len(re.findall(r'data:image/', html, re.I)),
    cards=len(re.findall(r'class="card', html)),
)
if any([res['report']['img_tags'], res['report']['script_tags'], res['report']['link_tags'],
        res['report']['http_urls'], res['report']['data_uri_images']]):
    fail.append('报告含图/脚本/外链')

qa = json.loads((OUT / 'offline-qa.json').read_text(encoding='utf-8'))
res['offline_qa'] = qa
for c in qa['checks']:
    ok = (not c['onLine'] and c['images'] == 0 and c['externalLinks'] == 0 and c['externalResources'] == 0
          and c['scripts'] == 0 and c['links'] == 0 and c['viewport'] == c['width'] == c['viewportRequested'])
    if not ok:
        fail.append('离线视口 %s 未通过' % c['viewportRequested'])

res['fail'] = fail
BUILD.mkdir(parents=True, exist_ok=True)
(BUILD / 'selfcheck.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(res, ensure_ascii=False, indent=1))
raise SystemExit(1 if fail else 0)
