#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1280／390 双视口离线验收：report/index.html → report/view-1280.png、view-390.png、qa.json"""

import csv
import hashlib
import json
import os

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPORT = os.path.join(HERE, "report", "index.html")


def crows(name):
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    if not os.path.exists(REPORT):
        print("FAIL 先跑 build_report.py")
        return 1
    idx, gap = crows("cards-index.csv"), crows("gaps-priority.csv")
    with open(REPORT, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()

    expect = [len(idx), len(idx), 4, len(gap), 8, 7, len(idx), 8]
    res = {"report": "report/index.html", "sha256": sha, "viewports": {}, "failures": []}

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            exe = os.path.join(os.path.expanduser("~"),
                               "Library/Caches/ms-playwright/chromium-1243/chrome-mac-arm64/"
                               "Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing")
            browser = p.chromium.launch(executable_path=exe)

        for label, w in (("1280", 1280), ("390", 390)):
            ctx = browser.new_context(viewport={"width": w, "height": 900}, device_scale_factor=2)
            ctx.set_offline(True)
            page = ctx.new_page()
            ext = []
            page.on("request", lambda r: ext.append(r.url) if not r.url.startswith("file:") else None)
            page.goto("file://" + REPORT, wait_until="load")
            page.wait_for_timeout(300)
            m = page.evaluate("""() => {
              const de=document.documentElement;
              const ts=[...document.querySelectorAll('table')];
              return {sw:de.scrollWidth,cw:de.clientWidth,bsw:document.body.scrollWidth,
                tables:ts.length, rows:ts.map(t=>t.tBodies[0]?t.tBodies[0].rows.length:0),
                img:document.querySelectorAll('img').length,
                link:document.querySelectorAll('link').length,
                script:document.querySelectorAll('script').length,
                iframe:document.querySelectorAll('iframe').length,
                a:document.querySelectorAll('a').length,
                h:de.scrollHeight};
            }""")
            shot = os.path.join(HERE, "report", "view-%s.png" % label)
            page.screenshot(path=shot, full_page=True)
            ctx.close()
            m["external_requests"] = ext
            m["h_overflow"] = m["sw"] - m["cw"]
            res["viewports"][label] = m
            need = res["failures"]
            if m["h_overflow"] > 0:
                need.append("%s: 横向溢出 %dpx" % (label, m["h_overflow"]))
            if m["img"] or m["link"] or m["script"] or m["iframe"] or m["a"]:
                need.append("%s: 出现 img/link/script/iframe/a %s" % (label, [m["img"], m["link"], m["script"], m["iframe"], m["a"]]))
            if ext:
                need.append("%s: 外部请求 %s" % (label, ext))
            if m["tables"] != 8:
                need.append("%s: 表格数 %d≠7" % (label, m["tables"]))
            if m["rows"] != expect:
                need.append("%s: 行数 %s≠%s" % (label, m["rows"], expect))
        browser.close()

    res["dom_rows_expected"] = expect
    res["verdict"] = "PASS" if not res["failures"] else "FAIL"
    for path in (os.path.join(HERE, "report", "qa.json"),):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
            f.write("\n")
    print(json.dumps({"verdict": res["verdict"], "failures": res["failures"], "expect": expect},
                     ensure_ascii=False))
    for k, v in res["viewports"].items():
        print("%s: cw=%d sw=%d overflow=%d 表 %d 行 %s 高 %dpx 外链 %d" % (
            k, v["cw"], v["sw"], v["h_overflow"], v["tables"], v["rows"], v["h"], len(v["external_requests"])))
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
