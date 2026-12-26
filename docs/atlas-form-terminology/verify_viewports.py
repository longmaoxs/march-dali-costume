#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1280 / 390 双视口验收：离线打开 build/atlas-form-terminology/review.html，
断言无横向溢出、无外链、行数与三张表实际行数一致，并落两张截图与回执 JSON。
用法：python3 docs/atlas-form-terminology/verify_viewports.py
"""
import csv
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPORT = ROOT / "build" / "atlas-form-terminology" / "review.html"
OUT = ROOT / "build" / "atlas-form-terminology"
RECEIPT = OUT / "offline-qa.json"

EXPECT = {
    "parts": len(list(csv.DictReader((HERE / "parts.csv").open(encoding="utf-8")))),
    "aliases": len(list(csv.DictReader((HERE / "aliases.csv").open(encoding="utf-8")))),
    "conflicts": len(list(csv.DictReader((HERE / "conflicts.csv").open(encoding="utf-8")))),
}


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    url = REPORT.resolve().as_uri()
    qa = {"report": str(REPORT), "report_sha256": sha256(REPORT), "expect": EXPECT, "viewports": {}}

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for label, w, h in (("1280", 1280, 900), ("390", 390, 900)):
            ctx = browser.new_context(viewport={"width": w, "height": h},
                                      device_scale_factor=1, offline=True)
            page = ctx.new_page()
            page.goto(url, wait_until="load")
            page.wait_for_timeout(200)
            metrics = page.evaluate("""() => {
                const de = document.documentElement;
                const tables = [...document.querySelectorAll('table')];
                return {
                  scrollW: de.scrollWidth,
                  clientW: de.clientWidth,
                  bodyScrollW: document.body.scrollWidth,
                  rows: tables.map(t => t.tBodies[0].rows.length),
                  heads: tables.map(t => t.tHead.rows[0].cells.length),
                  ext: [...document.querySelectorAll('[src],[href]')]
                        .map(e => e.getAttribute('src') || e.getAttribute('href'))
                        .filter(u => u && !u.startsWith('#')),
                  tables: tables.length
                };
            }""")
            shot = OUT / f"review-{label}.png"
            page.screenshot(path=str(shot), full_page=True)
            qa["viewports"][label] = {
                "viewport": [w, h],
                "doc_scroll_width": metrics["scrollW"],
                "doc_client_width": metrics["clientW"],
                "no_horizontal_overflow": metrics["scrollW"] <= metrics["clientW"] + 1,
                "tables": metrics["tables"],
                "rows": metrics["rows"],
                "rows_ok": metrics["rows"] == [EXPECT["parts"], EXPECT["aliases"], EXPECT["conflicts"]],
                "cols": metrics["heads"],
                "external_resources": metrics["ext"],
                "screenshot": shot.name,
                "screenshot_sha256": sha256(shot),
            }
            ctx.close()
        browser.close()

    failures = []
    for label, v in qa["viewports"].items():
        if not v["no_horizontal_overflow"]:
            failures.append(f"{label}: 横向溢出 {v['doc_scroll_width']} > {v['doc_client_width']}")
        if not v["rows_ok"]:
            failures.append(f"{label}: 行数不符 {v['rows']} != {list(EXPECT.values())}")
        if v["external_resources"]:
            failures.append(f"{label}: 存在外部资源 {v['external_resources']}")
        if v["tables"] != 3:
            failures.append(f"{label}: 表数 {v['tables']} != 3")
    qa["failures"] = failures
    qa["result"] = "pass" if not failures else "fail"
    RECEIPT.write_text(json.dumps(qa, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({"expect": EXPECT, "result": qa["result"], "failures": failures,
                      "viewports": {k: {kk: v[kk] for kk in
                                        ("viewport", "doc_scroll_width", "doc_client_width",
                                         "no_horizontal_overflow", "rows", "rows_ok", "cols")}
                                    for k, v in qa["viewports"].items()}},
                     ensure_ascii=False, indent=2))
    raise SystemExit(0 if not failures else 1)


if __name__ == "__main__":
    main()
