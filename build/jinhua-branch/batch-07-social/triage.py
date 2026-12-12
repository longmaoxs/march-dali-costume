# -*- coding: utf-8 -*-
"""聚合 15 组小红书搜索结果，按标题锚点分级，输出 triage.tsv。只读本地 JSON。"""
import json
import glob
import os

BASE = '/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot/build/jinhua-branch/batch-07'
TOWN = ['金华', '新仁', '梅园', '永丰', '三河', '桑岭', '向湖', '北门', '西门', '文榜',
        '邑平', '金龙', '龙营', '龙凤', '金星', '金和', '双河', '庆华', '清坪', '文华',
        '向前', '乐寿', '剑川古城', '古城']
COSTUME = ['白族', '领褂', '围腰', '包头', '新娘', '绣花', '布扎', '服饰', '太子', '盛装',
           '刺绣', '鞋', '帽', '嫁衣', '婚礼', '民俗', '非遗']
NEG = ['沙溪', '石宝山', '周城', '甸南', '喜洲', '大理古城', '洱源', '鹤庆', '云龙', '宾川']

notes = {}
for fp in sorted(glob.glob(os.path.join(BASE, 'search-*.json'))):
    doc = json.load(open(fp, encoding='utf-8'))
    kw = doc['keyword']
    for c in doc['cards']:
        nid = c['id']
        if nid not in notes:
            notes[nid] = {**c, 'kws': set(), 'neg': False, 'town_hit': set(), 'cost_hit': set()}
        notes[nid]['kws'].add(kw)
        t = c['title'] or ''
        for n in NEG:
            if n in t:
                notes[nid]['neg'] = True
        for n in TOWN:
            if n in t:
                notes[nid]['town_hit'].add(n)
        for n in COSTUME:
            if n in t:
                notes[nid]['cost_hit'].add(n)

rows = []
for nid, n in notes.items():
    t = n['title'] or '(无标题)'
    if n['town_hit'] and n['cost_hit']:
        tier = 'A'
    elif n['town_hit']:
        tier = 'B'
    elif n['cost_hit'] and not n['neg']:
        tier = 'C'
    elif n['neg']:
        tier = 'X'
    else:
        tier = 'D'
    rows.append((tier, nid, t, n['author'], n.get('like', ''),
                 ','.join(sorted(n['town_hit'])), ','.join(sorted(n['cost_hit'])),
                 'NEG' if n['neg'] else '', ','.join(sorted(n['kws'])),
                 n['tokenHref'] or n['href']))

rows.sort(key=lambda r: (r[0], r[2]))
out = os.path.join(BASE, 'triage.tsv')
with open(out, 'w', encoding='utf-8') as fh:
    fh.write('tier\tnote_id\ttitle\tauthor\tlike\ttown\tcostume\tneg\tkeywords\thref\n')
    for r in rows:
        fh.write('\t'.join(r) + '\n')

from collections import Counter
print('unique notes:', len(notes))
print(Counter(r[0] for r in rows))
for r in rows:
    if r[0] in ('A', 'B'):
        print(r[0], r[1], r[2][:38], '|', r[3], '| town:', r[5], '| cost:', r[6], r[7])
