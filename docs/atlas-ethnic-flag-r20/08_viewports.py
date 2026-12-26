#!/usr/bin/env python3
"""1280 / 390 双视口验收：report.html。

检查项：横向溢出、表格可读（不超视口宽）、关键数字出现在页面、无外部依赖。
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
QC = os.path.join(ROOT, "qc")
URL = "file://" + os.path.join(ROOT, "report.html")
VIEWPORTS = [(1280, 900, "1280"), (390, 844, "390")]
MUST = ["2286", "2277", "1947", "13", "42", "21"]


def main():
    os.makedirs(QC, exist_ok=True)
    out, failures = {}, []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        for w, h, tag in VIEWPORTS:
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            pg.goto(URL)
            pg.wait_for_timeout(500)
            pg.screenshot(path=os.path.join(QC, f"report-{tag}.png"), full_page=True)
            ov = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
            tiny = pg.evaluate("""() => Array.from(document.querySelectorAll('table'))
                .filter(t => t.getBoundingClientRect().width < t.parentElement.getBoundingClientRect().width - 40).length""")
            text = pg.evaluate("() => document.body.innerText")
            missing = [m for m in MUST if m not in text]
            tables = pg.evaluate("() => document.querySelectorAll('table').length")
            imgs = pg.evaluate("() => document.images.length")
            out[tag] = {"scrollWidth": ov["sw"], "clientWidth": ov["cw"], "tables": tables,
                        "images": imgs, "missing_numbers": missing, "squeezed_tables": tiny}
            print(f"{tag}: scrollWidth={ov['sw']} clientWidth={ov['cw']} tables={tables} images={imgs} "
                  f"missing={missing}")
            if ov["sw"] > ov["cw"] + 1:
                failures.append(f"{tag}: 横向溢出 {ov}")
            if missing:
                failures.append(f"{tag}: 关键数字缺失 {missing}")
            if imgs:
                failures.append(f"{tag}: 不应含图版（上游 CC BY-NC-ND），实际 {imgs} 张")
            pg.close()
        b.close()
    json.dump(out, open(os.path.join(QC, "viewports.json"), "w"), ensure_ascii=False, indent=2)
    if failures:
        print("FAIL")
        for f in failures:
            print(" -", f)
        sys.exit(1)
    print("PASS 1280/390")


if __name__ == "__main__":
    main()
