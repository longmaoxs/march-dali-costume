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
TABLES = ["passages.csv", "by-village.csv", "no-access.csv", "wenshi-sources.csv"]


def read(n):
    with open(os.path.join(ROOT, n), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tables():
    res, bad = {}, []
    src = {r["ws_id"]: r for r in read("wenshi-sources.csv")}
    res["sources"] = len(src)
    acc = {}
    for r in src.values():
        acc[r["access"]] = acc.get(r["access"], 0) + 1
        if r["grade"] not in ("A", "B", "C"):
            bad.append([r["ws_id"], "来源级 grade 越界（列序错？）: " + r["grade"]])
        if not r["note"].strip():
            bad.append([r["ws_id"], "缺备注"])
    res["source_access"] = acc

    sp = read("passages.csv")
    ids = {r["row_id"] for r in sp}
    for r in sp:
        if r["ws_id"] not in src:
            bad.append([r["row_id"], "ws_id 不在台账: " + r["ws_id"]])
        if r["quant_flag"] == "yes" and not r["quant_value"]:
            bad.append([r["row_id"], "定量句缺 quant_value"])
        if r["quant_flag"] == "no" and (r["quant_value"] or r["quant_unit"]):
            bad.append([r["row_id"], "非定量句却填了定量值"])
        if r["category"] not in ("服饰", "数量", "族属"):
            bad.append([r["row_id"], "category 越界: " + r["category"]])
        if not r["quote"].strip():
            bad.append([r["row_id"], "空原句"])
        if r["quote"].count("…") > 1:
            bad.append([r["row_id"], "删节号过多，疑非逐字"])
        if len(r["quote"]) < 8:
            bad.append([r["row_id"], "原句过短，疑非整句"])
    res["sp_rows"] = len(sp)
    res["sp_category"] = {}
    for r in sp:
        res["sp_category"][r["category"]] = res["sp_category"].get(r["category"], 0) + 1
    res["sp_level"] = {}
    for r in sp:
        lv = r["level"].split("（")[0]
        res["sp_level"][lv] = res["sp_level"].get(lv, 0) + 1
    res["sp_village"] = sum(1 for r in sp if r["village"] not in ("未注", ""))
    res["sp_quant"] = sum(1 for r in sp if r["quant_flag"] == "yes")

    bv = read("by-village.csv")
    res["byvillage"] = len(bv)
    for r in bv:
        if r["first_row"] not in ids:
            bad.append([r["village"], "first_row 指向不存在行: " + r["first_row"]])
    # 村表里的村必须真出现在某条原句里
    for r in bv:
        hit = [x for x in sp if r["village"] in x["village"] or r["village"] in x["quote"]]
        if not hit:
            bad.append([r["village"], "原句里找不到该村名"])

    na = read("no-access.csv")
    res["noaccess"] = len(na)
    for r in na:
        if not r["http"]:
            bad.append([r["na_id"], "缺 HTTP 结果"])
        if not r["reason"]:
            bad.append([r["na_id"], "缺读不到原因"])

    suit = read("dn-suit.csv")
    res["suit"] = len(suit)
    for r in suit:
        if r["quote_row"] not in ids:
            bad.append([r["dn_id"], "quote_row 不存在: " + r["quote_row"]])
        if not r["measure_method"].strip():
            bad.append([r["dn_id"], "缺量法／口径说明"])
    # 成套组一律片区层，不进村格
    for r in sp:
        if r["row_id"].startswith("WS20-DN"):
            if not r["level"].startswith("镇（甸南片区）"):
                bad.append([r["row_id"], "成套组层级越界: " + r["level"]])
            if r["village"] != "未注":
                bad.append([r["row_id"], "成套组不得填村名"])

    cc = read("crosscheck-sp20.csv")
    res["crosscheck"] = len(cc)
    vs = {}
    for r in cc:
        vs[r["verdict"]] = vs.get(r["verdict"], 0) + 1
        if r["verdict"] not in ("一致", "不一致", "一方未提", "互补"):
            bad.append([r["cc_id"], "verdict 越界: " + r["verdict"]])
        if not r["basis"].strip():
            bad.append([r["cc_id"], "缺依据"])
    res["crosscheck_verdict"] = vs

    res["bad"] = bad
    print(json.dumps(res, ensure_ascii=False, indent=1))
    with open(os.path.join(HERE, "tables.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return 0 if not bad else 1


def links():
    rows, bad = [], []
    urls = []
    for r in read("no-access.csv"):
        for u in r["seen_at"].replace("、", "\n").split("\n"):
            u = u.strip().rstrip("，。")
            if u.startswith("http"):
                urls.append((r["na_id"], u))
    urls.append(("reader", "https://www.modernhistory.org.cn/"))
    urls.append(("iiif", "https://iiif.modernhistory.org.cn/iiif/2/"
                "0001_ts_30012138%2F0001_ts_30012138_00179.jpg/info.json"))
    seen = set()
    for tag, u in urls:
        if u in seen:
            continue
        seen.add(u)
        p = subprocess.run(["curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}",
                            "-L", "--max-time", "20", "-A", UA, u],
                           capture_output=True, text=True)
        code = p.stdout.strip() or "err"
        rows.append([tag, u, code])
        if code not in ("200", "403", "000") and tag != "reader":
            bad.append([tag, u, code])
    with open(os.path.join(HERE, "linkcheck.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tag", "url", "http"])
        w.writerows(rows)
    print("\n".join("%s %s %s" % tuple(r) for r in rows))
    return 0 if not bad else 1


def shots():
    from playwright.sync_api import sync_playwright
    html_path = "file://" + os.path.join(HERE, "report.html")
    out = {}
    with sync_playwright() as pw:
        try:
            b = pw.chromium.launch()
        except Exception:
            b = pw.chromium.launch(channel="chrome")
        for w, h, name in ((1280, 900, "shot-1280.png"), (390, 844, "shot-390.png")):
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            pg.goto(html_path)
            pg.wait_for_timeout(300)
            info = pg.evaluate("""() => ({
                scrollW: document.documentElement.scrollWidth,
                clientW: document.documentElement.clientWidth,
                height: document.documentElement.scrollHeight,
                tables: [...document.querySelectorAll('table')].map(t => t.getBoundingClientRect().width),
                over: [...document.querySelectorAll('table,td,th,h1,.kpi')]
                    .filter(e => e.scrollWidth > e.clientWidth + 1).length
            })""")
            pg.screenshot(path=os.path.join(HERE, name), full_page=True)
            out[name] = {"viewport": [w, h], **info,
                         "overflow_x": info["scrollW"] > info["clientW"]}
            pg.close()
        b.close()
    with open(os.path.join(HERE, "viewport.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0 if not any(v["overflow_x"] for v in out.values()) else 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "tables"
    sys.exit({"tables": tables, "links": links, "shots": shots}[cmd]())
