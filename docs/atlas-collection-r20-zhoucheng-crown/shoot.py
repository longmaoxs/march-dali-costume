#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1280 / 390 双视口截图（验收用）。"""
import os
import sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "file://" + os.path.join(HERE, "report", "index.html")
OUT = os.path.join(HERE, "report", "shots")
os.makedirs(OUT, exist_ok=True)


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        for name, w, h in (("1280", 1280, 900), ("390", 390, 844)):
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            pg.goto(URL)
            pg.wait_for_timeout(700)
            pg.screenshot(path=os.path.join(OUT, f"viewport-{name}.png"), full_page=True)
            # 横向溢出检测
            ov = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            pg.close()
            print(f"{name}: overflow_x={ov}")
            if ov > 1:
                print("WARN horizontal overflow", name, file=sys.stderr)
        b.close()


if __name__ == "__main__":
    main()
