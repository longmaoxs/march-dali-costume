#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1280／390 双视口离线验收（B 案执行报告）。

设 1) 断网打开 build/atlas-form-scenario-b-exec/report.html（file:// ＋ set_offline(True)）；
   2) 1280×900 与 390×900 各量一次 scrollWidth / clientWidth / 横向溢出；
   3) 数 DOM 里的表、行、列，跟三张 CSV 的实际行数对齐；
   4) 数外链与外部请求：<img> / <link> / <script> / 非 file: 的 url。

输出：build/atlas-form-scenario-b-exec/{offline-qa.json, review-1280.png, review-390.png}
     与 docs/atlas-form-scenario-b-exec/offline-qa.json（入库）
"""
import csv
import hashlib
import json
import os

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(ROOT, "build", "atlas-form-scenario-b-exec")
REPORT = os.path.join(BUILD, "report.html")
QA_DOCS = os.path.join(HERE, "offline-qa.json")


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    if not os.path.exists(REPORT):
        print("FAIL 先跑 build_report.py 生成报告：%s" % REPORT)
        return 1

    mx, op, bl = rows("b-cell-matrix.csv"), rows("b-open-list.csv"), rows("b-blocked.csv")
    dn = rows("b-diannan-metrics.csv")
    with open(REPORT, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()

    # 表顺序与行数：关键数(13) / 口径(4) / 51 格矩阵 / 两套读法(2) / 甸南量目(10) /
    #               开画(4) / 卡住(47) / 许可门(4)
    expect_rows = [13, 4, len(mx), 2, len(dn), len(op), len(bl), 4]
    result = {"report": os.path.relpath(REPORT, ROOT), "report_sha256": sha,
              "csv_rows": {"b-cell-matrix.csv": len(mx), "b-open-list.csv": len(op),
                           "b-blocked.csv": len(bl), "b-diannan-metrics.csv": len(dn)},
              "viewports": {}, "failures": []}

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            exe = os.path.join(os.path.expanduser("~"),
                               "Library/Caches/ms-playwright/chromium-1243/chrome-mac-arm64/"
                               "Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing")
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
                  height: de.scrollHeight
                };
            }""")
            shot = os.path.join(BUILD, "review-%s.png" % label)
            page.screenshot(path=shot, full_page=True)
            ctx.close()
            mt["external_requests"] = external
            mt["h_overflow"] = mt["scrollWidth"] - mt["clientWidth"]
            mt["screenshot"] = os.path.relpath(shot, ROOT)
            result["viewports"][label] = mt

            def need(cond, msg, _label=label):
                if not cond:
                    result["failures"].append("%s: %s" % (_label, msg))

            need(mt["h_overflow"] <= 0, "横向溢出 %dpx" % mt["h_overflow"])
            need(mt["img"] == 0, "出现 <img> %d" % mt["img"])
            need(mt["link"] == 0, "出现 <link> %d" % mt["link"])
            need(mt["script"] == 0, "出现 <script> %d" % mt["script"])
            need(mt["iframe"] == 0, "出现 <iframe> %d" % mt["iframe"])
            need(len(external) == 0, "外部请求 %s" % external)
            need(mt["tables"] == 8, "表格数 %d≠8" % mt["tables"])
            need(mt["rows"] == expect_rows, "行数 %s ≠ 期望 %s" % (mt["rows"], expect_rows))
        browser.close()

    result["dom_rows_expected"] = expect_rows
    ok = not result["failures"]
    result["verdict"] = "PASS" if ok else "FAIL"
    os.makedirs(BUILD, exist_ok=True)
    for path in (os.path.join(BUILD, "offline-qa.json"), QA_DOCS):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
            f.write("\n")
    print(json.dumps({k: result[k] for k in ("verdict", "failures", "csv_rows", "dom_rows_expected")},
                     ensure_ascii=False))
    for label, v in result["viewports"].items():
        print("%s: clientWidth=%d scrollWidth=%d 表 %d 行 %s 高 %dpx overflow=%d" % (
            label, v["clientWidth"], v["scrollWidth"], v["tables"], v["rows"], v["height"], v["h_overflow"]))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
