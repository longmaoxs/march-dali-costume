# -*- coding: utf-8 -*-
"""双视口验收：1280 / 390 各截全页，并检横向溢出。"""
import os, pathlib
from playwright.sync_api import sync_playwright

D = os.path.dirname(os.path.abspath(__file__))
url = pathlib.Path(D, "report", "index.html").as_uri()
out = os.path.join(D, "report")
bad = 0

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for w, h, tag in [(1280, 900, "1280"), (390, 844, "390")]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.goto(url)
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(out, f"view-{tag}.png"), full_page=True)
        ov = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, h: document.body.scrollHeight})")
        over = ov["sw"] > ov["cw"] + 1
        bad += 1 if over else 0
        print(tag, "scrollWidth", ov["sw"], "clientWidth", ov["cw"], "pageHeight", ov["h"],
              "OVERFLOW" if over else "no-overflow")
        pg.close()
    b.close()

print("overflow_count", bad)
