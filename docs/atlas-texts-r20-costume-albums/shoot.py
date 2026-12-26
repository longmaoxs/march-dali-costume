#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1280 / 390 双视口整页截图（playwright + 系统 Chrome）。

390 档整页过高时按 4000px 分段截取后用 PIL 竖拼；分段是技术处理，不缩略、不裁切。
同时输出 qa.json：横向溢出、外链、脚本、章节数四项硬判据。
"""
import json
import os
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = "file://" + os.path.join(HERE, "report", "index.html")
SEG = 4000
qa = {}


def shoot(width, out):
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": width, "height": 900})
        pg.goto(HTML, wait_until="load")
        pg.wait_for_timeout(400)
        h = pg.evaluate("document.documentElement.scrollHeight")
        ov = pg.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
        qa[width] = {
            "height": h,
            "h_overflow": ov,
            "anchors": pg.evaluate("document.querySelectorAll('a[href]').length"),
            "scripts": pg.evaluate("document.querySelectorAll('script').length"),
            "ext_assets": pg.evaluate(
                "[...document.querySelectorAll('img,link[rel=stylesheet],iframe')]"
                ".filter(e => /^https?:/.test(e.src || e.href || '')).length"),
            "h2": pg.evaluate("document.querySelectorAll('h2').length"),
            "tables": pg.evaluate("document.querySelectorAll('table').length"),
        }
        if h <= 16000:
            pg.set_viewport_size({"width": width, "height": h})
            pg.wait_for_timeout(250)
            pg.screenshot(path=out, full_page=True)
        else:
            parts = []
            y = 0
            i = 0
            while y < h:
                seg_h = min(SEG, h - y)
                pg.set_viewport_size({"width": width, "height": seg_h})
                pg.evaluate(f"window.scrollTo(0,{y})")
                pg.wait_for_timeout(220)
                path = f"/tmp/ca-seg-{width}-{i}.png"
                pg.screenshot(path=path)
                parts.append(Image.open(path))
                y += seg_h
                i += 1
            canvas = Image.new("RGB", (width, h), "white")
            oy = 0
            for im in parts:
                canvas.paste(im, (0, oy))
                oy += im.height
            canvas.save(out)
            qa[width]["stitched_segments"] = i
        b.close()
    print(f"{out}  h={h}  overflow={ov}")


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "qa"), exist_ok=True)
    shoot(1280, os.path.join(HERE, "qa", "shot-1280.png"))
    shoot(390, os.path.join(HERE, "qa", "shot-390.png"))
    with open(os.path.join(HERE, "qa", "qa.json"), "w", encoding="utf-8") as f:
        json.dump(qa, f, ensure_ascii=False, indent=2)
    print(json.dumps(qa, ensure_ascii=False, indent=2))
