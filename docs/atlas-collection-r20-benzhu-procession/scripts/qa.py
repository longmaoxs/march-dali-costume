#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(BUILD, "..", ".."))
OUT = os.path.join(REPO, "docs", "atlas-collection-r20-benzhu-procession")
HTML = os.path.join(OUT, "report", "atlas-collection-r20-report.html")
QA = os.path.join(OUT, "qa")
os.makedirs(QA, exist_ok=True)

PROBE = """() => {
  const imgs=[...document.images];
  const bad=imgs.filter(i=>!(i.complete&&i.naturalWidth>0)).map(i=>({src:(i.getAttribute('src')||'').slice(0,40),alt:i.alt}));
  const data=imgs.filter(i=>(i.getAttribute('src')||'').startsWith('data:')).length;
  const extAnchor=[...document.querySelectorAll('a[href]')].filter(a=>/^https?:/i.test(a.getAttribute('href'))).length;
  const extSrc=[...document.querySelectorAll('[src]')].filter(e=>/^https?:/i.test(e.getAttribute('src')||'')).length;
  const tables=[...document.querySelectorAll('table')].map(t=>{
    const w=t.closest('.tw');
    return {cls:t.className, w:Math.round(t.getBoundingClientRect().width),
            sw:Math.round((w?w.scrollWidth:t.scrollWidth)),
            ov:(w?w.scrollWidth>w.clientWidth+1:t.scrollWidth>t.clientWidth+1)};
  });
  const cards=[...document.querySelectorAll('.card')];
  const cardsOv=cards.filter(c=>c.scrollWidth>c.clientWidth+1).length;
  return {imgs:imgs.length,data,decoded:imgs.length-bad.length,bad,extAnchor,extSrc,
          cw:Math.round(document.documentElement.clientWidth),
          sw:Math.round(document.documentElement.scrollWidth),tables,cards:cards.length,cardsOv};
}"""

res = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    for w, h in ((1280, 900), (390, 844)):
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
        ctx.route("**/*", lambda route: route.abort() if route.request.url.startswith(("http://", "https://")) else route.continue_())
        pg = ctx.new_page()
        pg.goto("file://" + HTML, wait_until="load")
        pg.wait_for_timeout(800)
        m = pg.evaluate(PROBE)
        m["onLine"] = pg.evaluate("navigator.onLine")
        res[str(w)] = m
        H = pg.evaluate("document.documentElement.scrollHeight")
        for name, frac in (("top", 0), ("cards", 0.42), ("table", 0.22), ("bottom", 0.985)):
            pg.evaluate(f"window.scrollTo(0, Math.round({frac}*({H}-{h})))")
            pg.wait_for_timeout(350)
            pg.screenshot(path=os.path.join(QA, f"report-{w}-{name}.png"))
        # full-page height cap shot for the card grid
        pg.evaluate("window.scrollTo(0,0)")
        pg.wait_for_timeout(200)
        ctx.close()
    b.close()

json.dump(res, open(os.path.join(QA, "offline-qa.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
for k, v in res.items():
    print(k, {kk: v[kk] for kk in ("imgs", "data", "decoded", "extAnchor", "extSrc", "cw", "sw", "cards", "cardsOv")})
    print("  overflow tables:", [t for t in v["tables"] if t["ov"]])
    print("  bad:", v["bad"][:3])
