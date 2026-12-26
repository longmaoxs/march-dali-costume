#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""双视口验收：1280×900 与 390×844，各截全页 + 首屏，并检测横向溢出。"""
import os, sys, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
URL = (HERE / "report" / "index.html").as_uri()
OUT = HERE / "report"
VIEWS = [("1280", 1280, 900), ("390", 390, 844)]


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        bad = []
        for tag, w, h in VIEWS:
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2)
            pg = ctx.new_page()
            pg.goto(URL, wait_until="load")
            pg.wait_for_timeout(300)
            pg.screenshot(path=str(OUT / f"view-{tag}.png"), full_page=True)
            pg.screenshot(path=str(OUT / f"crop-view-{tag}.png"), full_page=False)
            sw, cw = pg.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
            over = sw > cw + 1
            print(f"{tag}: scrollWidth={sw} clientWidth={cw} overflow={over}")
            if over:
                bad.append(tag)
            ctx.close()
        b.close()
        print("OVERFLOW" if bad else "OK: 无横向溢出")
        return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
