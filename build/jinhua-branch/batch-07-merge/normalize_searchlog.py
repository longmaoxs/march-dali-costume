# -*- coding: utf-8 -*-
"""把既有阶段日志结构化为 v2.9.0 可读的连续轮次；保留原始字段。

不推断新的 SHA 或合格数：仅把纯数字/前导整数规范化，原值留在 usable_raw；
在每个既有阶段后插入零增量“轮次结束”分隔行。路线归并只加 canonical route，
原路线留在 route_detail。可重复执行：识别 source_round 后先还原再按原顺序分组。
"""
import csv
import re
from pathlib import Path

P = Path('/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot/01-evidence/jianchuan-jinhua-branch/search-log.csv')
BASE_FIELDS = ['date', 'branch', 'route', 'query', 'hits', 'usable', 'note', 'round', 'new_sha']
EXTRA = ['route_detail', 'source_round', 'usable_raw']

with P.open(encoding='utf-8-sig', newline='') as fh:
    rows = list(csv.DictReader(fh))

# 去掉本脚本插入的结束行，并还原第一次运行前的原始 route/round/usable。
raw = []
for row in rows:
    if row['route'] == '轮次结束':
        continue
    original = dict(row)
    if row.get('route_detail'):
        original['route'] = row['route_detail']
    if row.get('source_round'):
        original['round'] = row['source_round']
    if row.get('usable_raw') is not None:
        original['usable'] = row['usable_raw']
    raw.append(original)


def integer(value, field):
    text = (value or '').strip()
    if not text:
        return 0
    match = re.match(r'^-?\d+', text)
    if not match:
        raise ValueError((field, value))
    return int(match.group(0))


def canonical_route(row):
    text = ' '.join(str(row.get(k, '')) for k in ('route', 'query', 'note'))
    route = row['route']
    if '360' in text:
        return '360'
    if any(k in text for k in ('云南网', '云南宣传网', '大理日报', '州日报')):
        return '州日报/云南网'
    if any(k in route for k in ('小红书', '抖音', '社交路', '微博')):
        return '短视频/社交'
    if any(k in route for k in ('知乎', '贴吧', 'LOFTER', 'B站', '马蜂窝', '携程', '去哪儿', '穷游', '摄影社区', '搜狗微信', 'UGC路')):
        return '论坛/问答'
    if any(k in route for k in ('省博', '博物馆/展讯', '网上展厅')) and not any(k in route for k in ('V&A', 'Minpaku', 'MAA', 'NMVW')):
        return '博物馆/展讯'
    if any(k in route for k in ('馆藏', '档案', '非遗网', 'Wellcome', 'V&A', 'Cambridge MAA', 'Osaka Minpaku', 'NMVW', 'Commons', 'Internet Archive', 'Flickr', 'Google Arts', 'Pitt Rivers', 'ROM', 'CMH')):
        return '馆藏/档案'
    if '学术路' in route or any(k in route for k in ('OJS', 'J-STAGE', 'OpenAlex', 'Semantic Scholar', 'Crossref', 'CORE', 'BASE', 'NCPSSD', '万方', '维普', 'CNKI', 'PMC', '机构库', '史志', '方志')):
        return '地方文献/方志'
    if any(k in route for k in ('县融媒', 'dlidaily', '政务', '政府', '妇联', '文章页全文收图')):
        return '县融媒'
    return route


# 连续同阶段名作为一轮；第七批社交与 UGC 都叫 7，但在文件中是两组，不合并。
groups = []
for row in raw:
    phase = row.get('round') or ''
    if not groups or groups[-1][0] != phase:
        groups.append((phase, []))
    groups[-1][1].append(row)

out = []
for number, (phase, group) in enumerate(groups, 1):
    last_date = group[-1]['date']
    for row in group:
        original_route = row['route']
        original_usable = row.get('usable', '')
        note = row.get('note', '')
        usable = integer(original_usable, 'usable')
        if original_usable.strip() and str(usable) != original_usable.strip():
            note = f"{note}；结构化备注：usable 原值「{original_usable}」，计数取前导整数，原文保留于 usable_raw"
        new_sha = integer(row.get('new_sha'), 'new_sha')
        out.append({
            **{k: row.get(k, '') for k in BASE_FIELDS},
            'route': canonical_route(row),
            'usable': usable,
            'note': note,
            'round': number,
            'new_sha': new_sha,
            'route_detail': original_route,
            'source_round': phase,
            'usable_raw': original_usable,
        })
    out.append({
        'date': last_date, 'branch': 'jianchuan-jinhua', 'route': '轮次结束',
        'query': f'阶段分隔：原批次 {phase}', 'hits': 0, 'usable': 0,
        'note': '仅作 v2.9.0 轮次边界；结束行 SHA/可用增量为0，不代表该轮检索零产出，也不单独证明饱和',
        'round': number, 'new_sha': 0, 'route_detail': '轮次结束',
        'source_round': phase, 'usable_raw': '0',
    })

with P.open('w', encoding='utf-8', newline='') as fh:
    writer = csv.DictWriter(fh, fieldnames=BASE_FIELDS + EXTRA, lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)

print('phases', len(groups), [(i, phase, len(group)) for i, (phase, group) in enumerate(groups, 1)])
print('rows written', len(out), 'including', len(groups), 'round-end markers')
