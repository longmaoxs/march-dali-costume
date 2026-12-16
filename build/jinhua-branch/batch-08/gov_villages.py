# -*- coding: utf-8 -*-
"""第八批补充路径：政务站内以村社地名逐项查，区别于第七批19个服饰通用词。"""
import csv
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent / 'raw'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/126 Safari/537.36'
API = 'https://www.jianchuan.gov.cn/search5/search/s'
VILLAGES = ['金龙', '龙营', '龙凤', '文榜', '桑岭', '乐寿', '新仁', '邑平', '金星',
            '金和', '梅园', '双河', '庆华', '清坪', '向前', '文华', '永丰',
            '西门社区', '北门社区', '南门社区']
rows = []
for village in VILLAGES:
    data = {'siteCode': '5329310057', 'searchWord': village, 'column': '', 'wordPlace': '0',
            'orderBy': '1', 'pageSize': '50', 'pageNum': '0', 'checkHandle': '1',
            'conditionsPattern': '1'}
    req = urllib.request.Request(API, data=urllib.parse.urlencode(data).encode(), headers={
        'User-Agent': UA, 'Referer': 'https://www.jianchuan.gov.cn/search5/html/searchResult.html',
        'Content-Type': 'application/x-www-form-urlencoded'})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            payload = json.loads(resp.read().decode('utf-8', 'replace'))
    except Exception as exc:
        print('ERR', village, str(exc)[:100])
        continue
    (OUT / f'gov-{village}.json').write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
    sra = payload.get('searchResultAll') or {}
    items = sra.get('searchTotal') or sra.get('searchResult') or []
    print(village, 'total', payload.get('totalSearch') or sra.get('total'), 'items', len(items))
    for item in items:
        title = re.sub('<[^>]+>', '', item.get('title') or '')
        rows.append({'village': village, 'date': (item.get('pubDate') or '')[:16],
                     'title': title, 'url': (item.get('url') or '').replace('http://', 'https://'),
                     'column': item.get('second_column') or '', 'image': item.get('image') or ''})

with (OUT / 'gov-village-results.csv').open('w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader(); w.writerows(rows)
print('rows', len(rows))
for r in rows:
    if re.search('服饰|服装|婚礼|新娘|新郎|结婚|婚俗|刺绣|围腰|领褂|包头|民族|白族|非遗|文化|年俗|春节|妇女|儿童|青年', r['title']):
        print(r['village'], r['date'], r['title'][:85], r['url'][:120])
