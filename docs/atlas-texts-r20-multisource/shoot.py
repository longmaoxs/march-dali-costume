#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1280 / 390 双视口整页截图（playwright + 系统 Chrome）。

390 档整页高度约 1.7 万像素，超过 Chrome 单次 captureScreenshot 的上限（16384），
故按 4000px 分段截取后用 PIL 竖拼。分段是纯技术处理，不是缩略图或裁切。
"""
import os
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = "file://" + os.path.join(HERE, "report", "index.html")
SEG = 4000


def shoot(width, out):
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": width, "height": 900})
        pg.goto(HTML, wait_until="load")
        pg.wait_for_timeout(400)
        h = pg.evaluate("document.documentElement.scrollHeight")
        ov = pg.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
        pg.set_viewport_size({"width": width, "height": min(h, SEG)})
        pg.wait_for_timeout(200)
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
                path = f"/tmp/seg-{width}-{i}.png"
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
            print("stitched", i, "segments")
        print(f"{out}  height={h}  h_overflow={ov}")
        b.close()


if __name__ == "__main__":
    shoot(1280, os.path.join(HERE, "report", "shot-1280.png"))
    shoot(390, os.path.join(HERE, "report", "shot-390.png"))
