#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验收脚本：表格自检 + 链接复测 + 1280/390 双视口截图与溢出测量。

    python3 verify/check.py tables    # CSV 结构、来源引用、清零计数 → verify/tables.json
    python3 verify/check.py links     # sources.csv 逐条 GET → verify/linkcheck.csv
    python3 verify/check.py shots     # 双视口截图 + scrollWidth → verify/viewport.json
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

TABLES = ["sources.csv", "local-cloth.csv", "quota.csv", "sales-series.csv",
          "cloth-prices.csv", "tailors.csv"]


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tables():
    res = {}
    src = {r["source_id"] for r in read("sources.csv")}
    res["sources"] = len(src)
    bad = []
    for name in TABLES[1:]:
        rows = read(name)
        ids = [r.get("source_id") for r in rows if r.get("source_id", "").startswith("LS")]
        miss = sorted({i for i in ids if i not in src})
        if miss:
            bad.append([name, miss])
        res[name] = {
            "rows": len(rows),
            "net_new": sum(1 for r in rows if not r.get("dup_of")),
            "dup": sum(1 for r in rows if r.get("dup_of")),
        }
    res["missing_source_refs"] = bad
    loc = read("local-cloth.csv")
    res["local_yardage_zero"] = sum(1 for r in loc if r["local_original"] == "0")
    res["local_yardage_nonzero"] = [r["case_id"] for r in loc if r["local_original"] != "0"]
    q = read("quota.csv")
    res["quota_local_numeric"] = [r["quota_id"] for r in q
                                  if r["is_local"] == "yes" and r["quota_value"][:1].isdigit()
                                  and "（" not in r["quota_value"]]
    res["quota_nonlocal"] = [r["quota_id"] for r in q if r["is_local"] == "no"]
    res["sales_years"] = len(read("sales-series.csv"))
    res["net_new_total"] = sum(v["net_new"] for k, v in res.items()
                               if isinstance(v, dict) and "net_new" in v)
    with open(os.path.join(HERE, "tables.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2))


def links():
    rows = read("sources.csv")
    out = []
    for r in rows:
        url = r["url"]
        try:
            p = subprocess.run(
                ["curl", "-sS", "-L", "-o", "/dev/null", "-w", "%{http_code}",
                 "--max-time", "45", "-A", UA, url],
                capture_output=True, text=True, timeout=70)
            code = p.stdout.strip() or "000"
            err = (p.stderr or "").strip().replace("\n", " ")[:90]
        except Exception as e:  # noqa: BLE001
            code, err = "000", str(e)[:90]
        out.append([r["source_id"], url, code, err])
    with open(os.path.join(HERE, "linkcheck.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["source_id", "url", "http_code", "note"])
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
    res = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=exe)
        for w, h, name in [(1280, 900, "shot-1280.png"), (390, 844, "shot-390.png")]:
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            pg.goto(target)
            pg.wait_for_timeout(400)
            m = pg.evaluate("""() => ({
                scrollWidth: document.documentElement.scrollWidth,
                clientWidth: document.documentElement.clientWidth,
                scrollHeight: document.documentElement.scrollHeight,
                tables: document.querySelectorAll('table').length,
                tableOverflow: [...document.querySelectorAll('.scroll')].filter(
                    e => e.scrollWidth > e.clientWidth + 1).length
            })""")
            pg.screenshot(path=os.path.join(HERE, name), full_page=True)
            res.append(dict(viewport="%dx%d" % (w, h), file=name, **m,
                            overflow=m["scrollWidth"] > m["clientWidth"]))
            pg.close()
        b.close()
    with open(os.path.join(HERE, "viewport.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    for r in res:
        print(r)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "tables"
    {"tables": tables, "links": links, "shots": shots}[cmd]()
