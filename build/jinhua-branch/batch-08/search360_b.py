# -*- coding: utf-8 -*-
"""第八批路径B：有出处的非鞋成衣/童帽/围腰与馆藏或旧书刊图版。"""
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
ROUND = sys.argv[1] if len(sys.argv) > 1 else 'B1'
if ROUND == 'B1':
    QUERIES = [
        '剑川 白族 围腰 刺绣 实物', '剑川 白族 领褂 实物', '剑川 白族 童帽 老物件',
        '剑川 白族 上衣 老绣片', '剑川 白族 腰带 飘带 服饰', '剑川 白族 银饰 馆藏',
        '剑川 白族 服饰 博物馆 征集', '中国民族博物馆 白族 剑川 服饰',
        '云南民族博物馆 剑川 白族 服装', '大理州博物馆 剑川 白族 服饰',
        '剑川 金华 白族 嫁衣 收藏', '剑川 白族 童装 虎头帽 猪鞋',
    ]
else:
    QUERIES = [
        '剑川 白族 老照片 婚礼 民国', '剑川 白族 服饰 老书刊 图版',
        '剑川 金华镇 刺绣 围腰 村社', '剑川 新仁村 围腰 领褂 实物',
        '剑川 桑岭 白族 服饰 刺绣 围腰', '剑川 永丰村 白族 服饰',
        '剑川 西门社区 白族 服饰 老物件', '剑川 白族 新娘 凤冠 霞帔 实物',
        '剑川 白族 背被 背带 馆藏', '剑川 白族 裤子 绣花鞋 服饰 图录',
        '剑川 白族 头饰 包头 馆藏', '剑川 白族 服装 尺寸 征集 号',
    ]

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
