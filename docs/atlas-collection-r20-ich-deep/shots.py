#!/usr/bin/env python3
# 1280 / 390 双视口验收截图：每个视口出「首屏」与「全页」两张
import pathlib
from playwright.sync_api import sync_playwright

D = pathlib.Path(__file__).parent
url = (D / 'report.html').as_uri()
out = D / 'report'
out.mkdir(exist_ok=True)

VIEWPORTS = [(1280, 900, '1280'), (390, 844, '390')]

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel='chrome')
    except Exception as e:
        print('channel=chrome failed:', e)
        b = p.chromium.launch()
    for w, h, tag in VIEWPORTS:
        pg = b.new_page(viewport={'width': w, 'height': h})
        pg.goto(url, wait_until='load')
        pg.wait_for_timeout(300)
        m = pg.evaluate("""() => ({
          hscroll: document.documentElement.scrollWidth > window.innerWidth,
          overflow: [...document.querySelectorAll('td,th,table,.stat')].filter(e => e.scrollWidth > e.clientWidth + 2).length,
          page_h: document.documentElement.scrollHeight
        })""")
        pg.screenshot(path=str(out / f'shot-{tag}-top.png'))      # 首屏
        pg.screenshot(path=str(out / f'shot-{tag}.png'), full_page=True)  # 全页
        print(f'{tag}: hscroll={m["hscroll"]} overflow_nodes={m["overflow"]} page_h={m["page_h"]}')
        pg.close()
    b.close()
