#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1280／390 双视口验收：真实视口（非 --window-size），页内探针回读三值 + 各表容器宽。"""
import json, os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "file://" + os.path.join(HERE, "report.html")

PROBE = """() => {
  const de = document.documentElement;
  const tws = [...document.querySelectorAll('.tw')].map(e => ({
    sw: e.scrollWidth, cw: e.clientWidth
  }));
  return {
    scrollWidth: de.scrollWidth, clientWidth: de.clientWidth,
    innerWidth: window.innerWidth, bodyHeight: document.body.scrollHeight,
    tws
  };
}"""

out = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    for name, w, h in [("1280", 1280, 1000), ("390", 390, 844)]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.goto(URL, wait_until="load")
        pg.wait_for_timeout(400)
        out[name] = pg.evaluate(PROBE)
        pg.screenshot(path=os.path.join(HERE, f"shot-{name}.png"))
        if name == "390":
            pg.screenshot(path=os.path.join(HERE, "m-card-390-top.png"),
                          clip={"x": 0, "y": 0, "width": 390, "height": 900})
            # 卡片模式下第二张表（字段实况）完整截取
            el = pg.query_selector_all(".tw")
            el[1].screenshot(path=os.path.join(HERE, "m-card-390.png"))
        pg.close()
    b.close()

print(json.dumps(out, ensure_ascii=False, indent=1))
ok = all(v["scrollWidth"] == v["clientWidth"] for v in out.values()) and all(
    all(t["sw"] == t["cw"] for t in v["tws"]) for v in out.values())
print("OVERFLOW_OK:", ok)
sys.exit(0 if ok else 2)
