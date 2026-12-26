# -*- coding: utf-8 -*-
import os, sys
from playwright.sync_api import sync_playwright
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file://" + os.path.join(BASE, "report/index.html")
OUT = os.path.join(BASE, "report/acceptance")
os.makedirs(OUT, exist_ok=True)
shots = [(1280, "atlas-r20-closure-exec__1280"), (390, "atlas-r20-closure-exec__390")]
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for w, name in shots:
        pg = b.new_page(viewport={"width": w, "height": 900}, device_scale_factor=2 if w == 1280 else 3)
        pg.goto(URL); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(400)
        path = os.path.join(OUT, name + ".png")
        pg.screenshot(path=path, full_page=True)
        h = pg.evaluate("document.documentElement.scrollHeight")
        print(name, w, "height", h, os.path.getsize(path))
        pg.close()
    b.close()
