#!/usr/bin/env python3
"""Stage 8: dual-viewport acceptance (1280 and 390).

Renders report.html in headless Chromium at both widths, fails on horizontal
overflow, captures full-page screenshots for the record, and writes qc/viewport.json.
"""
import json
import os
import pathlib

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPORT = ROOT / "report.html"
QC = ROOT / "qc"
SIZES = [(1280, 900, "1280"), (390, 844, "390")]


def main():
    QC.mkdir(exist_ok=True)
    results = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        for w, h, tag in SIZES:
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            pg.goto(REPORT.as_uri())
            pg.wait_for_timeout(900)
            pg.evaluate("() => Promise.all([...document.images].map(i => i.complete ? 1 : new Promise(r => { i.onload = i.onerror = r })))")
            m = pg.evaluate("""() => ({
                scrollW: document.documentElement.scrollWidth,
                clientW: document.documentElement.clientWidth,
                scrollH: document.documentElement.scrollHeight,
                cards: document.querySelectorAll('.card').length,
                broken: [...document.images].filter(i => !i.complete || i.naturalWidth === 0).length,
                imgs: document.images.length
            })""")
            shot = QC / f"report-{tag}.png"
            pg.screenshot(path=str(shot), full_page=True)
            ok = m["scrollW"] <= m["clientW"] + 1
            results.append({"viewport": tag, "width": w, "height": h, **m,
                            "no_h_overflow": ok, "shot": shot.name})
            print(f'{tag}: scrollW={m["scrollW"]} clientW={m["clientW"]} '
                  f'cards={m["cards"]} imgs={m["imgs"]} broken={m["broken"]} ok={ok}')
            pg.close()
        b.close()
    json.dump(results, open(QC / "viewport.json", "w"), ensure_ascii=False, indent=1)
    bad = [r for r in results if not r["no_h_overflow"]]
    print("PASS" if not bad else f"FAIL {bad}")


if __name__ == "__main__":
    main()
