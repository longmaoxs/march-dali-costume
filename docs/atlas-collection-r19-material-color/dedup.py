# -*- coding: utf-8 -*-
"""逐图比对基线（SHA-256 精确 + dHash64 汉明距离），输出 dedup-raw.csv。

运行：/usr/bin/python3 docs/atlas-collection-r19-material-color/dedup.py
"""
import csv, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-r19-material-color'
THRESH = 6


def ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count('1')


def main():
    base = json.loads((CACHE / 'baseline.json').read_text(encoding='utf-8'))
    base_sha = set(base['sha'])
    base_dh = base['dhash']
    base_keys = [(k, int(k, 16)) for k in base_dh]

    rows = []
    with (CACHE / 'commons-candidates.csv').open(encoding='utf-8') as f:
        for idx, c in enumerate(csv.DictReader(f)):
            s, d = c['sha256'], c['dhash64']
            cid = f'C{idx:03d}'
            exact = s in base_sha
            nearest, nearest_file = 99, ''
            if not exact:
                dv = int(d, 16)
                for k, ki in base_keys:
                    dist = bin(dv ^ ki).count("1")
                    if dist < nearest:
                        nearest, nearest_file = dist, base_dh[k][0]
                        if dist == 0:
                            break
            if exact:
                decision, reason = 'old-exact', 'SHA-256 命中旧库同字节'
            elif nearest <= THRESH:
                decision, reason = 'old-near', f'dHash64 最近距离 {nearest} ≤ {THRESH}，判为旧库近似同图'
            else:
                decision, reason = 'new-candidate', '旧库 SHA/dHash 均未命中'
            rows.append({
                'cid': cid, 'title': c['title'], 'local_file': c['local_file'],
                'sha256': s, 'dhash64': d, 'width': c['width'], 'height': c['height'],
                'bytes': c['bytes'], 'baseline_exact_sha': 'yes' if exact else '',
                'nearest_old_dhash_distance': nearest, 'nearest_old_file': nearest_file,
                'decision': decision, 'reason': reason,
            })

    with (CACHE / 'dedup-raw.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

    from collections import Counter
    print(len(rows), dict(Counter(r['decision'] for r in rows)))


if __name__ == '__main__':
    main()
