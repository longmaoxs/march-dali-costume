# -*- coding: utf-8 -*-
"""双视口验收：1280 / 390 各截全页与首屏，并检横向溢出。"""
import os
import pathlib

from playwright.sync_api import sync_playwright

D = os.path.dirname(os.path.abspath(__file__))
url = pathlib.Path(D, "report", "index.html").as_uri()
out = os.path.join(D, "report")

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for w, h, tag in [(1280, 900, "1280"), (390, 844, "390")]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.goto(url)
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(out, f"view-{tag}.png"), full_page=True)
        pg.screenshot(path=os.path.join(out, f"crop-view-{tag}.png"))
        ov = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, bsw: document.body.scrollWidth, h: document.body.scrollHeight})")
        flag = "OVERFLOW" if max(ov["sw"], ov["bsw"]) > ov["cw"] + 1 else "no-overflow"
        print(tag, "scrollWidth", ov["sw"], "bodyScrollWidth", ov["bsw"], "clientWidth", ov["cw"],
              "pageHeight", ov["h"], flag)
        pg.close()
    b.close()
print("done")
