# -*- coding: utf-8 -*-
"""第八批路径A：村社地名×真实婚礼/婚后/青少年，360 图检只做页面发现。"""
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent / 'raw'
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126.0 Safari/537.36')
VILLAGES = ['金龙', '龙营', '龙凤', '文榜', '桑岭', '乐寿', '新仁', '邑平', '金星',
            '金和', '梅园', '双河', '庆华', '清坪', '向前', '文华', '永丰',
            '西门社区', '北门社区', '南门社区']
ROUND = sys.argv[1] if len(sys.argv) > 1 else 'A1'
if ROUND == 'A1':
    QUERIES = [f'剑川 {v} 白族 婚礼' for v in VILLAGES]
    QUERIES += ['剑川 金华镇 白族 婚礼 新娘 新郎', '剑川古城 白族 婚礼 纪实']
else:
    QUERIES = [f'剑川 {v} 白族 服饰 少女' for v in VILLAGES]
    QUERIES += ['剑川 金华 白族 已婚 妇女 服饰', '剑川 白族 青年 男女 盛装 背面']

rows = []
for qi, q in enumerate(QUERIES):
    url = 'https://image.so.com/j?q=' + urllib.parse.quote(q) + '&src=srp&sn=0&pn=30'
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Referer': 'https://image.so.com/'})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode('utf-8', 'ignore'))
        items = data.get('list', [])
    except Exception as exc:
        rows.append({'query': q, 'error': str(exc)[:160]})
        print('ERR', q, str(exc)[:100])
        continue
    print(qi + 1, len(items), q)
    for item in items:
        rows.append({
            'query': q, 'title': item.get('title', ''), 'link': item.get('link', ''),
            'img': item.get('img', ''), 'thumb': item.get('thumb', ''),
            'width': item.get('width', ''), 'height': item.get('height', ''),
            'source': item.get('source', ''), 'site': item.get('site', ''),
        })
    time.sleep(0.25)

path = OUT / f'search360-{ROUND}.csv'
with path.open('w', encoding='utf-8', newline='') as fh:
    fields = ['query', 'title', 'link', 'img', 'thumb', 'width', 'height', 'source', 'site', 'error']
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('saved', path, 'rows', len(rows))
