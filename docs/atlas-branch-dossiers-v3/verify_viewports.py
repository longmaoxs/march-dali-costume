#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1280／390 双视口离线验收（v3 报告）。

用法：
    python3 docs/atlas-branch-dossiers-v3/verify_viewports.py

做四件事，全部实测，不做推断：
 1) 断网打开 build/atlas-branch-dossiers-v3/report.html（file:// ＋ set_offline(True)）；
 2) 1280×900 与 390×900 各量一次 scrollWidth / clientWidth / 横向溢出；
 3) 数 DOM 里的表、行、列，跟 CSV 的实际行数对齐（不是信口报数）；
 4) 数外链与外部资源请求：<img> / <link> / <script> / 非 file: 的 url。

输出：build/atlas-branch-dossiers-v3/{offline-qa.json, review-1280.png, review-390.png}
     与 docs/atlas-branch-dossiers-v3/offline-qa.json（入库）
"""
import csv
import hashlib
import json
import os
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REPORT = os.path.join(ROOT, "build", "atlas-branch-dossiers-v3", "report.html")
QA_DOCS = os.path.join(HERE, "offline-qa.json")


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    if not os.path.exists(REPORT):
        print("FAIL 先跑 build_v3.py 生成报告：%s" % REPORT)
        return 1
    q = rows(os.path.join(HERE, "quadrant-checks.csv"))
    m = rows(os.path.join(HERE, "maturity-v3.csv"))
    with open(REPORT, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()

    expect_rows = [sum(1 for r in q if r["layer"] == L) for L in ("同件", "角度", "量", "③", "结论")] + [len(m)]
    result = {"report": os.path.relpath(REPORT, ROOT), "report_sha256": sha,
              "csv_rows": {"quadrant-checks.csv": len(q), "maturity-v3.csv": len(m)},
              "viewports": {}, "failures": []}

    with sync_playwright() as p:
        # 优先用系统 Chrome（本机已装）；退回 playwright 自带 chromium 的绝对路径。
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            exe = os.path.join(os.path.expanduser("~"),
                               "Library/Caches/ms-playwright/chromium-1243/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing")
            browser = p.chromium.launch(executable_path=exe)
        for label, w, h in (("1280", 1280, 900), ("390", 390, 900)):
            ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
            ctx.set_offline(True)
            page = ctx.new_page()
            external = []
            page.on("request", lambda r: external.append(r.url) if not r.url.startswith("file:") else None)
            page.goto("file://" + REPORT, wait_until="load")
            page.wait_for_timeout(300)
            mt = page.evaluate("""() => {
                const de = document.documentElement;
                const tables = [...document.querySelectorAll('table')];
                return {
                  scrollWidth: de.scrollWidth,
                  clientWidth: de.clientWidth,
                  bodyScrollWidth: document.body.scrollWidth,
                  tables: tables.length,
                  rows: tables.map(t => t.tBodies[0] ? t.tBodies[0].rows.length : 0),
                  heads: tables.map(t => t.tHead ? t.tHead.rows[0].cells.length : 0),
                  img: document.querySelectorAll('img').length,
                  link: document.querySelectorAll('link').length,
                  script: document.querySelectorAll('script').length,
                  iframe: document.querySelectorAll('iframe').length,
                  height: de.scrollHeight,
                  fonts: document.querySelectorAll('link[rel=stylesheet],style').length
                };
            }""")
            shot = os.path.join(ROOT, "build", "atlas-branch-dossiers-v3", "review-%s.png" % label)
            page.screenshot(path=shot, full_page=True)
            ctx.close()
            mt["external_requests"] = external
            mt["h_overflow"] = mt["scrollWidth"] - mt["clientWidth"]
            mt["screenshot"] = os.path.relpath(shot, ROOT)
            result["viewports"][label] = mt

            def need(cond, msg):
                if not cond:
                    result["failures"].append("%s: %s" % (label, msg))

            need(mt["h_overflow"] <= 0, "横向溢出 %dpx" % mt["h_overflow"])
            need(mt["img"] == 0, "出现 <img> %d" % mt["img"])
            need(mt["link"] == 0, "出现 <link> %d" % mt["link"])
            need(mt["script"] == 0, "出现 <script> %d" % mt["script"])
            need(len(external) == 0, "外部请求 %s" % external)
            need(mt["tables"] == 6, "表格数 %d≠6" % mt["tables"])
            need(mt["rows"] == expect_rows, "行数 %s ≠ 期望 %s" % (mt["rows"], expect_rows))
        browser.close()

    result["dom_rows_expected"] = {"quadrant": len(q), "maturity": len(m)}
    ok = not result["failures"]
    result["verdict"] = "PASS" if ok else "FAIL"
    os.makedirs(os.path.dirname(QA_DOCS), exist_ok=True)
    for path in (os.path.join(ROOT, "build", "atlas-branch-dossiers-v3", "offline-qa.json"), QA_DOCS):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
            f.write("\n")
    print(json.dumps({k: result[k] for k in ("verdict", "failures", "csv_rows", "dom_rows_expected")},
                     ensure_ascii=False))
    for label, v in result["viewports"].items():
        print("%s: %dx%d 内 scrollWidth=%d clientWidth=%d 表 %d 行 %s 高 %dpx" % (
            label, v["clientWidth"], 900, v["scrollWidth"], v["clientWidth"],
            v["tables"], v["rows"], v["height"]))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
