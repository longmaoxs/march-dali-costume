#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""双视口验收：1280×900 与 390×844。

判定式：document.documentElement.scrollWidth === window.innerWidth，
且不存在 .tw 滚动容器之外的超宽元素。

截图采用 full_page + clip 分片后拼接：Chrome 全页截图在页面高于约 16384 设备像素时会
出现内容重复的伪影，分片可规避（兄弟轮 r20-kunming-sharang 已验证此方案）。
"""

import json
import os
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "file://" + os.path.join(HERE, "report", "index.html")
OUT = os.path.join(HERE, "report")

CHECK_JS = """
() => {
  const de = document.documentElement;
  const bad = [];
  document.querySelectorAll('body *').forEach(el => {
    if (el.closest('.tw')) return;
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.right > window.innerWidth + 1) {
      bad.push({tag: el.tagName, cls: el.className || '', right: Math.round(r.right)});
    }
  });
  return {
    innerWidth: window.innerWidth,
    docScrollWidth: de.scrollWidth,
    bodyScrollWidth: document.body.scrollWidth,
    docHeight: de.scrollHeight,
    overflow: bad.slice(0, 10),
    overflowCount: bad.length
  };
}
"""

VIEWPORTS = [(1280, 900, "w1280.png"), (390, 844, "w390.png")]
results = []
rc = 0

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    for w, h, fn in VIEWPORTS:
        ctx = browser.new_context(viewport={"width": w, "height": h},
                                  device_scale_factor=2)
        page = ctx.new_page()
        page.goto(URL, wait_until="load")
        page.wait_for_timeout(400)
        info = page.evaluate(CHECK_JS)
        total = info["docHeight"]
        # 分片：每片 2 个视口高，避免超过 Chrome 全页截图上限
        step = h * 2
        slices = []
        y = 0
        i = 0
        while y < total:
            clip_h = min(step, total - y)
            path = os.path.join(OUT, "_slice_%s_%02d.png" % (w, i))
            page.screenshot(path=path, full_page=True,
                            clip={"x": 0, "y": y, "width": w, "height": clip_h})
            slices.append(path)
            y += clip_h
            i += 1
        # 拼接
        from PIL import Image
        ims = [Image.open(s) for s in slices]
        width = max(im.width for im in ims)
        height = sum(im.height for im in ims)
        canvas = Image.new("RGB", (width, height), "white")
        off = 0
        for im in ims:
            canvas.paste(im, (0, off))
            off += im.height
        canvas.save(os.path.join(OUT, fn))
        for s in slices:
            os.remove(s)
        ok = (info["docScrollWidth"] == info["innerWidth"]
              and info["overflowCount"] == 0)
        rc = rc or (0 if ok else 1)
        results.append(dict(viewport="%dx%d" % (w, h), file=fn,
                            innerWidth=info["innerWidth"],
                            docScrollWidth=info["docScrollWidth"],
                            bodyScrollWidth=info["bodyScrollWidth"],
                            docHeight=total, slices=len(slices),
                            overflowCount=info["overflowCount"],
                            overflow=info["overflow"],
                            screenshot=[canvas.width, canvas.height],
                            verdict="PASS" if ok else "FAIL"))
        ctx.close()
    browser.close()

with open(os.path.join(OUT, "shots.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)

for r in results:
    print("%-10s scrollWidth=%s innerWidth=%s 高=%s 分片=%d 溢出=%d %s"
          % (r["viewport"], r["docScrollWidth"], r["innerWidth"], r["docHeight"],
             r["slices"], r["overflowCount"], r["verdict"]))
sys.exit(rc)
