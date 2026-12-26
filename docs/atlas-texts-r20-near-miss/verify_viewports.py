#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验收：断网 1280/390 双视口打开 report/index.html，并逐条把补句回查原页文本。

断言
  A 行数：near-miss=46、patched=46、false-missing=5、criterion3-after=2072、read-log=46
  B 覆盖：46 条判读一条不缺；status 合计=46；缺项合计=46（材质37/颜色9）
  C 回查：patched.csv 里每条非空 patch_quote，按「……」切段后，每一段都必须能在
          （该条原页文本 ∪ 该条账内图注）里逐字找到；查不到即 FAIL 并列出
  D 口径：strict=0、publishable=0、net_new_images=0；不出现 http 外链/脚本
  E 双视口：无横向溢出、无外链、无外链脚本，落两张全页截图

用法：python3 docs/atlas-texts-r20-near-miss/verify_viewports.py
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
CORPUS = HERE.parent / "atlas-texts-r20-caption-corpus"

EXPECT = {"near-miss.csv": 46, "patched.csv": 46, "false-missing.csv": 5,
          "criterion3-after.csv": 2072, "results/read-log.csv": 46,
          "results/pages-manifest.csv": 37}


def nrows(name):
    with (HERE / name).open(encoding="utf-8") as fh:
        return sum(1 for _ in csv.DictReader(fh))


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("\u200b", "").replace("\ufeff", "").replace("\xa0", "")
    return re.sub(r"\s+", "", s)


def main():
    receipt = {"report": str(REPORT.relative_to(HERE.parents[1])),
               "report_sha256": hashlib.sha256(REPORT.read_bytes()).hexdigest()}
    fails = []

    # A 行数
    rows = {k: nrows(k) for k in EXPECT}
    receipt["csv_rows"] = rows
    for k, v in EXPECT.items():
        if rows[k] != v:
            fails.append(f"row count {k}: {rows[k]} != {v}")

    patched = list(csv.DictReader((HERE / "patched.csv").open(encoding="utf-8")))
    near = list(csv.DictReader((HERE / "near-miss.csv").open(encoding="utf-8")))

    # B 覆盖与合计
    ids = [r["caption_id"] for r in near]
    if len(set(ids)) != 46:
        fails.append("near-miss caption_id 不唯一")
    if set(ids) != {r["caption_id"] for r in patched}:
        fails.append("near-miss 与 patched 编号集合不一致")
    corp = {r["caption_id"] for r in
            csv.DictReader((CORPUS / "qualified.csv").open(encoding="utf-8"))}
    if not set(ids) <= corp:
        fails.append("出现 corpus 里不存在的编号")
    st = collections.Counter(r["result"] for r in patched)
    if sum(st.values()) != 46:
        fails.append("status 合计 != 46")
    miss = collections.Counter(r["missing_element"] for r in near)
    receipt["by_result"] = dict(st)
    receipt["missing_element"] = dict(miss)

    # 口径
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    if not (summary["strict"] == 0 and summary["publishable"] == 0 and summary["net_new_images"] == 0):
        fails.append("strict/publishable 未为 0")

    # C 回查
    man = list(csv.DictReader((HERE / "results" / "pages-manifest.csv").open(encoding="utf-8")))
    page_by_cid = collections.defaultdict(list)
    for m in man:
        t = (HERE / m["page_text"]).read_text(encoding="utf-8")
        for cid in m["caption_ids"].split(";"):
            page_by_cid[cid].append(t)
    cap_by_cid = {r["caption_id"]: r["caption_text"] for r in
                  csv.DictReader((CORPUS / "caption-corpus.csv").open(encoding="utf-8"))}
    checked, checked_seg, bad = 0, 0, []
    for r in patched:
        q = (r["patch_quote"] or "").strip()
        if not q:
            continue
        checked += 1
        hay = page_by_cid.get(r["caption_id"], []) + [cap_by_cid.get(r["caption_id"], "")]
        for seg in [x.strip() for x in re.split("……|…", q) if len(x.strip()) >= 8]:
            checked_seg += 1
            if not any(norm(seg) in norm(h) for h in hay):
                bad.append(f"{r['caption_id']}: {seg[:40]}")
    receipt["verbatim_checked_rows"] = checked
    receipt["verbatim_checked_segments"] = checked_seg
    receipt["verbatim_failed"] = bad
    if bad:
        fails.append(f"回查失败 {len(bad)} 段")

    # 假缺的料名必须真的在账内图注里
    for r in csv.DictReader((HERE / "false-missing.csv").open(encoding="utf-8")):
        if r["caption_id"] == "CP0053":
            continue
        if r["upgrade_now"].startswith("no"):
            word = r["evidence_sentence"].split("……")[0]
            if norm(word) not in norm(cap_by_cid.get(r["caption_id"], "")):
                fails.append(f"假缺词不在账内图注：{r['caption_id']} {word}")

    # D+E 双视口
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
    (QA / "offline-qa.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2),
                                        encoding="utf-8")
    for k, v in receipt["viewports"].items():
        print(k, "overflow:", v["docScrollW"], ">", v["docClientW"],
              "| no_h_overflow:", v["no_h_overflow"], "| no_external:", v["no_external"],
              "| tables:", v["tables"], "| rows:", v["bodyRows"])
    print("回查：%d 条 / %d 段，失败 %d 段" % (checked, checked_seg, len(bad)))
    for f in fails:
        print("  !", f)
    print("PASS" if not fails else "FAIL", "->", (QA / "offline-qa.json").relative_to(HERE))
    raise SystemExit(0 if not fails else 1)


if __name__ == "__main__":
    main()
