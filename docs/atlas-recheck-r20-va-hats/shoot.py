#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1280 / 390 双视口截图（验收用）。"""
import os
import sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "file://" + os.path.join(HERE, "report", "index.html")
OUT = os.path.join(HERE, "report")
os.makedirs(OUT, exist_ok=True)


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        bad = 0
        for name, w, h in (("1280", 1280, 900), ("390", 390, 844)):
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            pg.goto(URL)
            pg.wait_for_timeout(600)
            pg.screenshot(path=os.path.join(OUT, f"viewport-{name}.png"), full_page=True)
            ov = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            print(f"{name}: overflow_x={ov}")
            if ov > 1:
                print("WARN horizontal overflow", name, file=sys.stderr)
                bad += 1
            pg.close()
        b.close()
        if bad:
            sys.exit(1)


if __name__ == "__main__":
    main()
