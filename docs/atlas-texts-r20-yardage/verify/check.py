#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验收脚本：链接复测 + 双视口截图与溢出测量。

    python3 verify/check.py links     # sources.csv 里所有 http(s) 链接逐条 GET → verify/linkcheck.csv
    python3 verify/check.py shots      # 1280 / 390 两视口截图 + scrollWidth 实测 → verify/viewport.json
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


def links():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "sources.csv"), encoding="utf-8")))
    out = []
    for r in rows:
        url = r["url"]
        if not url.startswith("http"):
            out.append([r["source_id"], url, "local", "库内文件，不做 HTTP 复测"])
            continue
        try:
            p = subprocess.run(
                ["curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}", "-L",
                 "--max-time", "40", "-A", UA, url],
                capture_output=True, text=True, timeout=60)
            code = p.stdout.strip() or "000"
            err = (p.stderr or "").strip().replace("\n", " ")[:90]
        except Exception as e:  # noqa: BLE001
            code, err = "000", str(e)[:90]
        out.append([r["source_id"], url, code, err])
    path = os.path.join(HERE, "linkcheck.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["source_id", "url", "http_code", "note"])
        w.writerows(out)
    ok = sum(1 for r in out if r[2].startswith("2"))
    print("linkcheck.csv: %d 条，2xx %d 条" % (len(out), ok))
    for r in out:
        if not (r[2].startswith("2") or r[2] == "local"):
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
                tables: document.querySelectorAll('table').length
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
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("links", "all"):
        links()
    if what in ("shots", "all"):
        shots()
