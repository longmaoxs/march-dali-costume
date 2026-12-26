#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验收脚本：表格自检 + 链接复测 + 1280/390 双视口截图与溢出测量。

    python3 verify/check.py tables
    python3 verify/check.py links
    python3 verify/check.py shots
"""

import csv
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
TABLES = ["sentence-passages.csv", "by-village.csv", "no-access.csv"]


def read(n):
    with open(os.path.join(ROOT, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tables():
    res = {}
    src = {r["gz_id"]: r for r in read("gazetteer-sources.csv")}
    res["sources"] = len(src)
    res["source_access"] = {}
    for r in src.values():
        res["source_access"][r["access"]] = res["source_access"].get(r["access"], 0) + 1

    bad = []
    sp = read("sentence-passages.csv")
    ids = {r["row_id"] for r in sp}
    for r in sp:
        if r["gz_id"] not in src:
            bad.append([r["row_id"], "gz_id 不在台账: " + r["gz_id"]])
        if r["dup_of"] and r["dup_of"] not in ids:
            bad.append([r["row_id"], "dup_of 指向不存在行: " + r["dup_of"]])
        if r["quant_flag"] == "yes" and not r["quant_value"]:
            bad.append([r["row_id"], "定量句缺 quant_value"])
        if r["evidence_grade"] if "evidence_grade" in r else False:
            pass
    # 等级取自台账：本批只有 GZ01 出句
    for r in sp:
        g = src.get(r["gz_id"], {}).get("grade")
        if g and g != "A":
            bad.append([r["row_id"], "来源等级 %s 低于出句要求" % g])

    res["sp_rows"] = len(sp)
    res["sp_net_new"] = sum(1 for r in sp if not r["dup_of"])
    res["sp_dup"] = sum(1 for r in sp if r["dup_of"])
    res["sp_category"] = {}
    for r in sp:
        res["sp_category"][r["category"]] = res["sp_category"].get(r["category"], 0) + 1
    res["sp_level"] = {}
    for r in sp:
        res["sp_level"][r["level"]] = res["sp_level"].get(r["level"], 0) + 1
    res["sp_villages"] = sorted({r["village"] for r in sp})

    bv = read("by-village.csv")
    res["villages"] = len(bv)
    res["village_status"] = {}
    for r in bv:
        res["village_status"][r["status"]] = res["village_status"].get(r["status"], 0) + 1

    na = read("no-access.csv")
    res["no_access"] = len(na)
    res["no_access_status"] = {}
    for r in na:
        res["no_access_status"][r["status"]] = res["no_access_status"].get(r["status"], 0) + 1

    res["problems"] = bad
    res["strict"] = 0
    res["publishable"] = 0
    res["net_new_images"] = 0
    with open(os.path.join(HERE, "tables.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if bad:
        sys.exit(1)


def links():
    rows = read("gazetteer-sources.csv")
    out = []
    for r in rows:
        url = r["url"]
        try:
            p = subprocess.run(
                ["curl", "-sS", "-L", "-o", "/dev/null", "-w", "%{http_code}",
                 "--max-time", "30", "-A", UA, url],
                capture_output=True, text=True, timeout=45)
            code = p.stdout.strip() or "000"
            err = (p.stderr or "").strip().replace("\n", " ")[:80]
        except Exception as e:  # noqa: BLE001
            code, err = "000", str(e)[:80]
        out.append([r["gz_id"], url, code, err])
    with open(os.path.join(HERE, "linkcheck.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["gz_id", "url", "http_code", "note"])
        w.writerows(out)
    ok = sum(1 for r in out if r[2].startswith("2"))
    print("linkcheck.csv: %d 条，2xx %d 条" % (len(out), ok))
    for r in out:
        if not r[2].startswith("2"):
            print("  非 2xx:", r[0], r[2], r[3])


def shots():
    from playwright.sync_api import sync_playwright

    exe = os.path.expanduser(
        "~/Library/Caches/ms-playwright/chromium-1243/chrome-mac-arm64/"
        "Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing")
    target = "file://" + os.path.join(HERE, "report.html")
    res = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=exe)
        for w, h, name in [(1280, 900, "shot-1280.png"), (390, 844, "shot-390.png")]:
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            pg.goto(target)
            pg.wait_for_timeout(800)
            m = pg.evaluate("""() => {
                const t = [...document.querySelectorAll('table')];
                return {
                  pageW: document.documentElement.scrollWidth,
                  viewW: window.innerWidth,
                  pageH: document.documentElement.scrollHeight,
                  tables: t.length,
                  overflow: t.filter(x => x.scrollWidth > x.parentElement.clientWidth + 1).length,
                  hOverflow: document.documentElement.scrollWidth > window.innerWidth + 1,
                };
            }""")
            pg.screenshot(path=os.path.join(HERE, name), full_page=True)
            res[name] = m
            pg.close()
        b.close()
    with open(os.path.join(HERE, "viewport.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "tables"
    {"tables": tables, "links": links, "shots": shots}[cmd]()
