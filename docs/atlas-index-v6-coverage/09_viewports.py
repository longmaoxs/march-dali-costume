#!/usr/bin/env python3
"""1280 / 390 双视口验收：report.html。

检查项：横向溢出（documentElement 与 body）、关键数字出现、表格不被挤压、页面无图（不复制上游影像）。
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
QC = os.path.join(ROOT, "qa")
URL = "file://" + os.path.join(ROOT, "report.html")
VIEWPORTS = [(1280, 900, "1280"), (390, 844, "390")]
MUST = ["1640", "1947", "480", "426", "1586", "54", "45", "766", "596", "92.8"]


def main():
    os.makedirs(QC, exist_ok=True)
    out, failures = {}, []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        for w, h, tag in VIEWPORTS:
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            pg.goto(URL)
            pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(QC, f"report-{tag}.png"), full_page=True)
            ov = pg.evaluate("() => ({sw: document.documentElement.scrollWidth,"
                             " bw: document.body.scrollWidth, cw: document.documentElement.clientWidth})")
            squeezed = pg.evaluate("""() => Array.from(document.querySelectorAll('table'))
                .filter(t => t.getBoundingClientRect().width < t.parentElement.getBoundingClientRect().width - 40).length""")
            text = pg.evaluate("() => document.body.innerText")
            missing = [m for m in MUST if m not in text]
            tables = pg.evaluate("() => document.querySelectorAll('table').length")
            imgs = pg.evaluate("() => document.images.length")
            h2 = pg.evaluate("() => document.querySelectorAll('h2').length")
            ext = pg.evaluate("""() => Array.from(document.querySelectorAll('[href],[src]'))
                .filter(n => { const v = n.getAttribute('href') || n.getAttribute('src') || '';
                               return v && !v.startsWith('#'); }).length""")
            scripts = pg.evaluate("() => document.querySelectorAll('script').length")
            out[tag] = {"scrollWidth": ov["sw"], "bodyWidth": ov["bw"], "clientWidth": ov["cw"],
                        "tables": tables, "images": imgs, "h2": h2,
                        "external_refs": ext, "scripts": scripts,
                        "missing_numbers": missing, "squeezed_tables": squeezed}
            print(f"{tag}: sw={ov['sw']} bw={ov['bw']} cw={ov['cw']} tables={tables} "
                  f"imgs={imgs} h2={h2} ext={ext} missing={missing} squeezed={squeezed}")
            if ov["sw"] > ov["cw"] + 1 or ov["bw"] > ov["cw"] + 1:
                failures.append(f"{tag}: 横向溢出 sw={ov['sw']} bw={ov['bw']} cw={ov['cw']}")
            if missing:
                failures.append(f"{tag}: 关键数字缺失 {missing}")
            if imgs:
                failures.append(f"{tag}: 不应含图版，实际 {imgs} 张")
            if squeezed:
                failures.append(f"{tag}: 表格被挤压 x{squeezed}")
            if ext:
                failures.append(f"{tag}: 存在外链/外链资源 {ext} 处")
            if scripts:
                failures.append(f"{tag}: 不应有脚本 {scripts} 处")
            if h2 < 5:
                failures.append(f"{tag}: h2 只有 {h2} 个")
            pg.close()
        b.close()
    json.dump(out, open(os.path.join(QC, "viewports.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    if failures:
        print("FAIL")
        for f in failures:
            print(" -", f)
        sys.exit(1)
    print("PASS 1280/390")


if __name__ == "__main__":
    main()
