# -*- coding: utf-8 -*-
"""双视口验收截图：1280 与 390 全页。"""
import os
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
URL = 'file://' + os.path.join(HERE, 'report', 'index.html')
OUT = os.path.join(HERE, 'report')

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    for w, h, name in [(1280, 900, 'acceptance_v1280.png'), (390, 844, 'acceptance_v390.png')]:
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
        pg.goto(URL)
        pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(OUT, name), full_page=True)
        ow = pg.evaluate("document.documentElement.scrollWidth")
        print(name, 'viewport', w, 'scrollWidth', ow, 'overflow' if ow > w else 'ok')
        pg.close()
    b.close()
