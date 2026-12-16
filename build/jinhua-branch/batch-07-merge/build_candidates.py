# -*- coding: utf-8 -*-
"""汇总五路 batch-07 全部候选/排除/对照为正式台账 batch-07-candidates.csv（只读引用各 lane）。"""
import csv
from pathlib import Path

W = Path('/Users/louis/orca/workspaces/march-dali-costume')
OUT = W / 'jinhua-atlas-pilot/01-evidence/jianchuan-jinhua-branch/batch-07-candidates.csv'
GOV = W / 'jinhua-lane-gov/build/jinhua-branch/batch-07-gov/findings-manifest.csv'
UGC = W / 'jinhua-lane-ugc/build/jinhua-branch/batch-07-ugc/findings-manifest.csv'
OS = W / 'jinhua-lane-overseas/build/jinhua-branch/batch-07-overseas/manifests/findings-manifest.csv'
AC = W / 'jinhua-lane-academic/build/jinhua-branch/batch-07-academic/manifests/findings-manifest.csv'
SOC = W / 'jinhua-atlas-pilot/build/jinhua-branch/batch-07-social/candidate-register.csv'

ADMITTED = {
    'G7-09': 'E-PJ037', 'G7-10': 'E-PJ038', 'G7-15': 'E-PJ039', 'G7-19': 'E-PJ040',
    'UGC-W01': 'E-PJ036',
}
SOC_ADMIT = '69c87d4c0000000023016461'

cols = ['路线', 'lane_id', '处置', '入册映射', '主体类型', '视角', '性别', '年龄档',
        '来源URL', '标题/件名', '本地文件/图号', '像素', 'SHA256', '锚定级别', '定性与理由']
rows = []

with GOV.open(encoding='utf-8-sig', newline='') as fh:
    for r in csv.DictReader(fh):
        lid = r['suggested_id']
        rows.append(['政务路', lid, '已入册' if lid in ADMITTED else r['verdict'],
                     ADMITTED.get(lid, ''), r.get('subject_type', ''), r.get('angle', ''),
                     r.get('gender', ''), r.get('age_group', ''), r['source_page_url'], r['title'],
                     r.get('local_file', ''), r.get('pixels', ''), r.get('sha256', ''),
                     '镇/古城事件锚' if lid in ADMITTED else r['verdict'],
                     (r.get('anchor_quote_or_basis', '') or '')[:600]])

with UGC.open(encoding='utf-8-sig', newline='') as fh:
    for r in csv.DictReader(fh):
        lid = r['建议记录ID']
        rows.append(['UGC路', lid, '已入册' if lid in ADMITTED else r['判定'],
                     ADMITTED.get(lid, ''), r.get('主体类型', ''), r.get('视角', ''),
                     r.get('性别', ''), r.get('年龄档', ''), r['来源URL'], r['页面标题'],
                     r.get('本地路径', ''), r.get('像素', ''), r.get('SHA256', ''),
                     r['判定'], (r.get('锚定证据原文（逐字）', '') or '')[:300] + '；' + (r.get('理由', '') or '')[:300]])

with OS.open(encoding='utf-8-sig', newline='') as fh:
    for r in csv.DictReader(fh):
        rows.append(['海外路', r['本地编号'], r['判定'], '', r.get('主体类型', ''),
                     r.get('视角', ''), r.get('性别', ''), r.get('年龄档', ''),
                     r['来源URL'], r['页面标题/件名'], r.get('下载文件', ''),
                     r.get('像素', ''), r.get('SHA256', ''), r['判定'],
                     (r.get('锚定证据原文（逐字引用）', '') or '')[:300] + '；' + (r.get('理由与边界', '') or '')[:300]])

with AC.open(encoding='utf-8-sig', newline='') as fh:
    for r in csv.DictReader(fh):
        rows.append(['学术路', r['建议记录ID'], r['判定'], '', r.get('主体类型', ''),
                     r.get('视角', ''), r.get('性别', ''), r.get('年龄档', ''),
                     r['来源URL'], r['页面标题/题名'], r.get('本地落盘文件', ''),
                     '', r.get('下载后SHA256', ''), r['判定'],
                     (r.get('锚定证据原文（逐字）', '') or '')[:300] + '；' + (r.get('理由与边界', '') or '')[:300]])

with SOC.open(encoding='utf-8-sig', newline='') as fh:
    for r in csv.DictReader(fh):
        nid = r['note_id']
        admitted = nid == SOC_ADMIT
        rows.append(['社交路', 'XHS-' + nid[:10], '已入册' if admitted else r['定性'],
                     'E-PJ035' if admitted else '', '图文/视频帖', '', '', '',
                     r['规范URL'], r['标题'], nid, '', '', r['锚点级别'],
                     f"{r['形态']}；{r['依据'][:400]}"])

with OUT.open('w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(cols)
    w.writerows(rows)

from collections import Counter
print('total rows', len(rows))
print(Counter(r[0] for r in rows))
print(Counter(r[2] for r in rows))
