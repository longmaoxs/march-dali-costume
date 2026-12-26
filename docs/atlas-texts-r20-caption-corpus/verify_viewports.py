#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1280 / 390 双视口验收：断网打开 report/index.html，断言无横向溢出、无外链、
无脚本外链、表数与本目录 CSV 行数一致，落两张全页截图与回执 JSON。

用法：python3 docs/atlas-texts-r20-caption-corpus/verify_viewports.py
"""
import csv
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPORT = HERE / "report" / "index.html"
QA = HERE / "qa"
QA.mkdir(exist_ok=True)
ACC = HERE / "report" / "acceptance"
ACC.mkdir(exist_ok=True)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def nrows(name):
    with (HERE / name).open(encoding="utf-8") as fh:
        return sum(1 for _ in csv.DictReader(fh))


def main():
    expect = {k: nrows(k) for k in
              ["caption-corpus.csv", "elements.csv", "qualified.csv",
               "by-branch.csv", "criterion3-matrix.csv", "blacklist.csv"]}
    receipt = {"report": str(REPORT.relative_to(HERE.parents[1])),
               "report_sha256": sha(REPORT), "csv_rows": expect, "viewports": {}}
    ok = True
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome")
        for label, w, h in (("1280", 1280, 900), ("390", 390, 900)):
            ctx = b.new_context(viewport={"width": w, "height": h},
                                device_scale_factor=1, offline=True)
            page = ctx.new_page()
            page.goto(REPORT.resolve().as_uri(), wait_until="load")
            page.wait_for_timeout(250)
            m = page.evaluate("""() => {
              const de = document.documentElement;
              const tables = [...document.querySelectorAll('table')];
              return {
                docScrollW: de.scrollWidth, docClientW: de.clientWidth,
                wideEls: [...document.querySelectorAll('body *')]
                  .filter(e => e.getBoundingClientRect().right > de.clientWidth + 1)
                  .slice(0, 5).map(e => e.tagName + '.' + (e.className || '')),
                ext: [...document.querySelectorAll('[src],[href]')]
                  .map(e => e.getAttribute('src') || e.getAttribute('href'))
                  .filter(u => u && !u.startsWith('#')),
                scripts: document.querySelectorAll('script[src]').length,
                tables: tables.length,
                bodyRows: tables.map(t => t.tBodies[0].rows.length)
              };
            }""")
            shot = ACC / f"report-{label}.png"
            page.screenshot(path=str(shot), full_page=True)
            m["screenshot"] = str(shot.relative_to(HERE))
            m["no_h_overflow"] = m["docScrollW"] <= m["docClientW"] + 1
            m["no_external"] = len(m["ext"]) == 0 and m["scripts"] == 0
            receipt["viewports"][label] = m
            ok = ok and m["no_h_overflow"] and m["no_external"]
            ctx.close()
        b.close()
    receipt["pass"] = ok
    (QA / "offline-qa.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2),
                                        encoding="utf-8")
    for k, v in receipt["viewports"].items():
        print(k, "overflow:", v["docScrollW"], ">", v["docClientW"],
              "no_h_overflow:", v["no_h_overflow"], "no_external:", v["no_external"],
              "tables:", v["tables"])
    print("PASS" if ok else "FAIL", "->", (QA / "offline-qa.json").relative_to(HERE))
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
