#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1280／390 双视口离线验收（① 帧号挂接报告）。

1) 断网打开 report/report.html（file:// ＋ set_offline(True)）；
2) 1280×900 与 390×900 各量 scrollWidth / clientWidth / 横向溢出；
3) 数 DOM 表、行、列，与三张 CSV 实际行数对齐；
4) 数 <img> / <link> / <script> / iframe / 非 file: 请求。

输出：report/{offline-qa.json, review-1280.png, review-390.png}
"""
import csv
import hashlib
import json
import os

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "report")
REPORT = os.path.join(OUT, "report.html")


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    if not os.path.exists(REPORT):
        print("FAIL 先跑 build_report.py：%s" % REPORT)
        return 1

    inv, grp, chk = rows("frame-inventory.csv"), rows("same-object-groups.csv"), rows("one-frame-checklist.csv")
    stays = sum(1 for r in inv if r["measure_gate"] != "ok")
    with open(REPORT, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()

    expect_rows = [12, len(chk), len(grp), stays, 5]
    result = {"report": os.path.relpath(REPORT, HERE), "report_sha256": sha,
              "csv_rows": {"frame-inventory.csv": len(inv), "same-object-groups.csv": len(grp),
                           "one-frame-checklist.csv": len(chk), "stays_under_gate": stays},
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

            def on_req(r):
                if not r.url.startswith("file:"):
                    external.append(r.url)

            page.on("request", on_req)
            page.goto("file://" + REPORT, wait_until="load")
            page.wait_for_timeout(300)
            mt = page.evaluate("""() => {
                const de = document.documentElement;
                const tables = [...document.querySelectorAll('table')];
                return {
                  scrollWidth: de.scrollWidth, clientWidth: de.clientWidth,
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
            shot = os.path.join(OUT, "review-%s.png" % label)
            page.screenshot(path=shot, full_page=True)
            ctx.close()
            mt["external_requests"] = external
            mt["h_overflow"] = mt["scrollWidth"] - mt["clientWidth"]
            mt["screenshot"] = "report/review-%s.png" % label
            result["viewports"][label] = mt

            def need(cond, msg, _l=label):
                if not cond:
                    result["failures"].append("%s: %s" % (_l, msg))

            need(mt["h_overflow"] <= 0, "横向溢出 %dpx" % mt["h_overflow"])
            need(mt["img"] == 0, "出现 <img> %d" % mt["img"])
            need(mt["link"] == 0, "出现 <link> %d" % mt["link"])
            need(mt["script"] == 0, "出现 <script> %d" % mt["script"])
            need(mt["iframe"] == 0, "出现 <iframe> %d" % mt["iframe"])
            need(len(external) == 0, "外部请求 %s" % external)
            need(mt["tables"] == 5, "表格数 %d≠5" % mt["tables"])
            need(mt["rows"] == expect_rows, "行数 %s ≠ 期望 %s" % (mt["rows"], expect_rows))
            need(all(n >= 2 for n in mt["heads"]), "空列表头 %s" % mt["heads"])
        browser.close()

    result["dom_rows_expected"] = expect_rows
    ok = not result["failures"]
    result["verdict"] = "PASS" if ok else "FAIL"
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "offline-qa.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({k: result[k] for k in ("verdict", "failures", "csv_rows", "dom_rows_expected")},
                     ensure_ascii=False))
    for label, v in result["viewports"].items():
        print("%s: client=%d scroll=%d 表 %d 行 %s 高 %dpx overflow=%d" % (
            label, v["clientWidth"], v["scrollWidth"], v["tables"], v["rows"], v["height"], v["h_overflow"]))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
