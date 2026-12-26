# -*- coding: utf-8 -*-
"""1280 / 390 双视口截图验收。"""
import os
from playwright.sync_api import sync_playwright

D = os.path.dirname(os.path.abspath(__file__))
HTML = "file://" + os.path.join(D, "report", "index.html")

VIEWS = [(1280, 900, "report-1280.png"), (390, 844, "report-390.png")]

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for w, h, out in VIEWS:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.goto(HTML, wait_until="load")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(D, "report", out), full_page=False)
        # 再存一张整页长图，便于核对全表
        pg.screenshot(path=os.path.join(D, "report", out.replace(".png", "-full.png")), full_page=True)
        print("shot", out, w, h)
        pg.close()
    b.close()
