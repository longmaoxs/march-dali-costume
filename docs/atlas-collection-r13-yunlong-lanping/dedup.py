# -*- coding: utf-8 -*-
"""逐图比对基线（SHA-256 精确 + dHash64 汉明距离）并输出 dedup.csv。
运行：/usr/bin/python3 docs/atlas-collection-r13-yunlong-lanping/dedup.py
"""
import csv, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-r13-yunlong-lanping'
THRESH = 6


def ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count('1')


base = json.loads((CACHE / 'baseline.json').read_text(encoding='utf-8'))
base_sha = set(base['sha'])
base_dh = base['dhash']
base_dh_keys = list(base_dh)

meta = {}
with (HERE / 'sources.csv').open(encoding='utf-8', newline='') as f:
    for row in csv.DictReader(f):
        meta[row['source_id']] = row

with (CACHE / 'candidates.csv').open(encoding='utf-8', newline='') as f:
    cands = [r for r in csv.DictReader(f) if r['status'] == 'ok']

# 候选内部去重（同一图在多家转载）：按 SHA
seen = {}
rows = []
for c in cands:
    sid = c['source_id']
    s = c['sha256']
    d = c['dhash']
    exact = s in base_sha
    nearest, nearest_file = 99, ''
    if not exact:
        for k in base_dh_keys:
            dist = ham(d, k)
            if dist < nearest:
                nearest, nearest_file = dist, base_dh[k][0]
    if exact:
        decision, reason = 'old-exact', 'SHA-256 命中旧库基线同字节'
    elif nearest <= THRESH:
        decision, reason = 'old-near', f'dHash64 最近距离 {nearest} ≤ {THRESH}，判为旧库近似同图'
    elif s in seen:
        decision, reason = 'candidate-duplicate', f'本轮候选内部与 {seen[s]} 同字节'
    else:
        decision, reason = 'new-candidate', '旧库 SHA/dHash 均未命中'
        seen[s] = f'{sid}-{c["idx"]}'
    rows.append({
        'cid': f'{sid}-{c["idx"]}',
        'source_id': sid,
        'family_id': meta.get(sid, {}).get('family_id', ''),
        'township': meta.get(sid, {}).get('township', ''),
        'source_title': c['page_title'],
        'source_page': c['page'],
        'media_url': c['media_url'],
        'local_file': c['local_file'],
        'alt': c['alt'],
        'sha256': s,
        'dhash64': d,
        'width': c['width'],
        'height': c['height'],
        'bytes': c['bytes'],
        'baseline_exact_sha': 'yes' if exact else '',
        'nearest_old_dhash_distance': nearest,
        'nearest_old_file': nearest_file,
        'decision': decision,
        'include': '',
        'reason': reason,
        'caption_original': '',
        'author': '',
        'media': '',
        'date': '',
        'village_basis': '',
        'rights': '',
        'review_include': '',
        'review_decision': '',
        'exclusion_reason': '',
    })

out = CACHE / 'dedup-raw.csv'
with out.open('w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

from collections import Counter
cnt = Counter(r['decision'] for r in rows)
print(len(rows), dict(cnt), '->', out)
for r in rows:
    if r['decision'] == 'new-candidate':
        print(r['cid'], r['width'], 'x', r['height'], r['alt'][:60])
