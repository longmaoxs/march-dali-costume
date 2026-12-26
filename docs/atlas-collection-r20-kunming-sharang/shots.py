# -*- coding: utf-8 -*-
"""1280／390 双视口验收：scrollWidth 校验 + 分屏滚动拼接长图（避开 Chrome 全页截图 16384px 上限伪影）"""
import json
import os
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
URL = 'file://' + os.path.join(HERE, 'report', 'index.html')
OUT = os.path.join(HERE, 'report')
VIEWPORTS = [(1280, 900, 'w1280'), (390, 844, 'w390')]
DSF = 2

res = []
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    for w, h, tag in VIEWPORTS:
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=DSF)
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(400)
        m = pg.evaluate("""() => ({
            iw: window.innerWidth,
            sw: document.documentElement.scrollWidth,
            bw: document.body.scrollWidth,
            sh: document.documentElement.scrollHeight,
            over: [...document.querySelectorAll('*')]
                   .filter(e => e.getBoundingClientRect().right > window.innerWidth + 1 && !e.closest('.tw'))
                   .slice(0, 8)
                   .map(e => e.tagName + '.' + (e.className || '') + ' ' + Math.round(e.getBoundingClientRect().right))
        })""")
        total = m['sh']
        tiles = []
        y = 0
        while y < total:
            pg.evaluate('window.scrollTo(0, %d)' % y)
            pg.wait_for_timeout(120)
            tp = '/tmp/%s_%05d.png' % (tag, y)
            pg.screenshot(path=tp)
            tiles.append((y, tp))
            y += h
        canvas = Image.new('RGB', (w * DSF, total * DSF), 'white')
        for yy, tp in tiles:
            canvas.paste(Image.open(tp), (0, yy * DSF))
        canvas.save(os.path.join(OUT, tag + '.png'), 'PNG', optimize=True)
        res.append(dict(tag=tag, viewport=w, **m, tiles=len(tiles)))
        pg.close()
    b.close()

for r in res:
    ok = r['sw'] == r['iw'] and not r['over']
    print('%-6s viewport=%s scrollWidth=%s bodyScrollWidth=%s height=%s tiles=%s overflow=%s -> %s'
          % (r['tag'], r['viewport'], r['sw'], r['bw'], r['sh'], r['tiles'], r['over'] or 'none',
             'PASS' if ok else 'FAIL'))

json.dump(res, open(os.path.join(OUT, 'shots.json'), 'w'), ensure_ascii=False, indent=1)
sys.exit(0 if all(r['sw'] == r['iw'] and not r['over'] for r in res) else 1)
