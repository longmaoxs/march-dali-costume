#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验收：断网 1280/390 双视口打开 report/index.html，并核对表数与口径。

断言
  A 行数：recount=2105、by-branch-delta=57、lexicon-gap=5、color-check=28
  B 自洽：recount 里各档位计数 == summary.json；q4_after == 数出来的合格条数；
          summary 的 q4_live_after == q4_after + 1（CP0053 那条上轮补句）
  C 词在原句：lexicon-gap 里每条的 word_in_text（CP0053 除外）必须逐字出现在同一条图注里
  D 口径：strict=0、publishable=0、net_new_images=0；HTML 无外链、无 script
  E 双视口：无横向溢出，落两张全页截图

用法：python3 docs/atlas-texts-r20-lexicon-gap/verify_viewports.py
"""
import collections
import csv
import hashlib
import json
import re
import unicodedata
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPORT = HERE / "report" / "index.html"
QA = HERE / "qa"
ACC = HERE / "report" / "acceptance"
QA.mkdir(exist_ok=True)
ACC.mkdir(exist_ok=True)

EXPECT = {"recount.csv": 2105, "by-branch-delta.csv": 57,
          "lexicon-gap.csv": 5, "color-check.csv": 28}


def nrows(name):
    with (HERE / name).open(encoding="utf-8") as fh:
        return sum(1 for _ in csv.DictReader(fh))


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    for ch in ("\u200b", "\ufeff", "\xa0", " "):
        s = s.replace(ch, "")
    return s


def main():
    receipt = {"report": str(REPORT.relative_to(HERE.parents[1])),
               "report_sha256": hashlib.sha256(REPORT.read_bytes()).hexdigest()}
    fails = []

    rows = {k: nrows(k) for k in EXPECT}
    receipt["csv_rows"] = rows
    for k, v in EXPECT.items():
        if rows[k] != v:
            fails.append(f"行数 {k}: {rows[k]} != {v}")

    rec = list(csv.DictReader((HERE / "recount.csv").open(encoding="utf-8")))
    summ = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))

    # B 自洽
    got = collections.Counter(r["after_tier"] for r in rec)
    got_b = collections.Counter(r["before_tier"] for r in rec)
    for tier, n in summ["tier_after"].items():
        if got.get(tier, 0) != n:
            fails.append(f"after 档位 {tier}: {got.get(tier,0)} != {n}")
    for tier, n in summ["tier_before"].items():
        if got_b.get(tier, 0) != n:
            fails.append(f"before 档位 {tier}: {got_b.get(tier,0)} != {n}")
    if len(rec) != 2105:
        fails.append("recount 不是 2105 条")
    q = got.get("合格（四要素全）", 0)
    if q != summ["q4_after"]:
        fails.append(f"q4_after {summ['q4_after']} != 数出来 {q}")
    if summ["q4_live_after"] != summ["q4_after"] + 1:
        fails.append("q4_live_after 未按 +1（CP0053）核对")
    if not summ.get("baseline_reproduced"):
        fails.append("基线未复现")
    receipt["tier_after"] = dict(got)
    receipt["q4_after"] = q

    # C 词在原句
    cap = {r["caption_id"]: r["caption_text"] for r in rec}
    bad = []
    checked = 0
    for g in csv.DictReader((HERE / "lexicon-gap.csv").open(encoding="utf-8")):
        w = (g["word_in_text"] or "").strip()
        if not w or w == "-":
            continue
        checked += 1
        if norm(w) not in norm(cap.get(g["caption_id"], "")):
            bad.append(f"{g['caption_id']}: {w}")
    receipt["lexicon_gap_words_checked"] = checked
    receipt["lexicon_gap_words_failed"] = bad
    if bad:
        fails.append(f"料名不在原句 {len(bad)} 条")

    # 新晋合格句的料名必须真的在句里
    for cid in summ["new_qualified_ids"]:
        if "布" not in cap.get(cid, ""):
            fails.append(f"新晋合格 {cid} 句里没有「布」")

    # D 口径
    if not (summ["strict"] == 0 and summ["publishable"] == 0
            and summ["net_new_images"] == 0):
        fails.append("strict/publishable/net_new_images 未为 0")

    # E 双视口
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome")
        for label, w, h in (("1280", 1280, 900), ("390", 390, 900)):
            ctx = b.new_context(viewport={"width": w, "height": h},
                                device_scale_factor=1, offline=True)
            page = ctx.new_page()
            page.goto(REPORT.resolve().as_uri(), wait_until="load")
            page.wait_for_timeout(200)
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
                scripts: document.querySelectorAll('script').length,
                tables: tables.length,
                bodyRows: tables.map(t => t.tBodies[0].rows.length)
              };
            }""")
            shot = ACC / f"report-{label}.png"
            page.screenshot(path=str(shot), full_page=True)
            m["screenshot"] = str(shot.relative_to(HERE))
            m["no_h_overflow"] = m["docScrollW"] <= m["docClientW"] + 1
            m["no_external"] = len(m["ext"]) == 0 and m["scripts"] == 0
            receipt.setdefault("viewports", {})[label] = m
            if not (m["no_h_overflow"] and m["no_external"]):
                fails.append(f"视口 {label} 溢出/外链")
            ctx.close()
        b.close()

    receipt["fails"] = fails
    receipt["pass"] = not fails
    (QA / "offline-qa.json").write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    for k, v in receipt["viewports"].items():
        print(k, "scrollW", v["docScrollW"], "clientW", v["docClientW"],
              "| no_h_overflow", v["no_h_overflow"], "| no_external", v["no_external"],
              "| tables", v["tables"], "| rows", v["bodyRows"])
    print("词在原句：%d 条，失败 %d" % (checked, len(bad)))
    for f in fails:
        print("  !", f)
    print("PASS" if not fails else "FAIL", "->",
          (QA / "offline-qa.json").relative_to(HERE))
    raise SystemExit(0 if not fails else 1)


if __name__ == "__main__":
    main()
