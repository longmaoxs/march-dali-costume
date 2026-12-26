#!/usr/bin/env python3
"""Stage 8: 1280 / 390 double-viewport acceptance for report.html."""
import os
import sys

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QC = os.path.join(ROOT, "qc")
URL = "file://" + os.path.join(ROOT, "report.html")
VIEWPORTS = [(1280, 900, "1280"), (390, 844, "390")]


def main():
    os.makedirs(QC, exist_ok=True)
    failures = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        for w, h, tag in VIEWPORTS:
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            pg.goto(URL)
            pg.wait_for_timeout(600)
            pg.screenshot(path=os.path.join(QC, f"report-{tag}.png"), full_page=True)
            overflow = pg.evaluate(
                "() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
            if overflow["sw"] > overflow["cw"] + 1:
                failures.append(f"{tag}: horizontal overflow {overflow}")
            imgs = pg.evaluate("""() => Array.from(document.images).map(i => ({src: i.currentSrc || i.src,
                                   ok: i.complete && i.naturalWidth > 0, w: i.naturalWidth}))""")
            bad = [i for i in imgs if not i["ok"]]
            small = [i for i in imgs if i["ok"] and i["w"] < 400]
            print(f"{tag}: images={len(imgs)} broken={len(bad)} <400px={len(small)} "
                  f"scrollWidth={overflow['sw']} clientWidth={overflow['cw']}")
            if bad:
                failures.append(f"{tag}: broken images {[i['src'] for i in bad][:3]}")
            if small:
                failures.append(f"{tag}: images below 400px {[i['src'] for i in small][:3]}")
            tables = pg.evaluate("() => document.querySelectorAll('table').length")
            print(f"{tag}: tables={tables}")
            pg.close()
        b.close()
    if failures:
        print("FAIL")
        for f in failures:
            print(" -", f)
        sys.exit(1)
    print("PASS 1280/390")


if __name__ == "__main__":
    main()
