#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建 docs/atlas-branch-history 的全部派生产物。

用法（在 docs/atlas-branch-history 目录执行）:
    python3 scripts/build.py
可选:
    python3 scripts/build.py --out build-local

读取：data/entries.py, data/branches.tsv, data/next_batch.py, data/key_findings.py
写出：
    literature-by-branch.tsv       逐条（条目 × 支系）台账
    literature-entries.json        去重条目（机器可读）
    branch-coverage.csv            支系覆盖
    tier-summary.csv               层级汇总
    next-batch-search.csv          下一批检索清单
    gaps-and-next-search.md        缺口与下一批检索说明
    offline-report.html            单文件离线研究页（无外链/无外部资源）
    build-manifest.json            输出文件哈希与统计
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
sys.path.insert(0, str(DATA))

from entries import (  # noqa: E402
    ALL_TIERS,
    CORE_TIERS,
    ENTRIES,
    SUPPLEMENTARY_TIERS,
    TIER_ORDER,
    TSV_COLUMNS,
)
from key_findings import KEY_FINDINGS  # noqa: E402
from next_batch import GAP_SUMMARY, NEXT_BATCH  # noqa: E402

TIER_DESC = {
    "史料": "传世文献、正史/官修图志引文（唐《蛮书》、元《云南志略》、清《皇清职贡图》等）",
    "志书": "地方志（通志、府志、州志、县志、新方志）",
    "学术": "期刊论文、学位论文、学术/调查报告（含摘要或开放全文）",
    "馆藏": "博物馆藏品著录、藏品卡、展览展签与图录报道",
    "民间说法": "民间传说、地方叙事、象征/礼俗解释、媒体转述的地方说法",
    "当代记录": "补充层级：当代田野/报道/展讯/网络文章，仅作形制与色彩现状参照，不计入历史证据",
}

SOURCE_TYPE = {
    "史料": "传世文献/官修图志",
    "志书": "地方志",
    "学术": "期刊论文/学位论文/学术著作",
    "馆藏": "博物馆藏品著录/展签",
    "民间说法": "民间叙事/地方说法",
    "当代记录": "当代报道/田野记录",
}

REQUIRED = [
    "id", "tier", "title", "author", "publication", "year", "source_url",
    "locator", "quote", "branches", "parts", "era", "provable",
    "unverified", "form_scope", "color_scope", "access", "origin", "notes",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def one_line(text: str) -> str:
    return re.sub(r"\s+", " ", str(text)).strip()


def load_branches():
    rows = list(csv.DictReader((DATA / "branches.tsv").open(encoding="utf-8"), delimiter="\t"))
    labels = {r["branch_id"]: r["label"] for r in rows}
    order = {r["branch_id"]: i for i, r in enumerate(rows)}
    return rows, labels, order


def validate(entries, branch_labels):
    errs = []
    seen = set()
    for e in entries:
        eid = e.get("id", "<no-id>")
        if eid in seen:
            errs.append(f"duplicate id: {eid}")
        seen.add(eid)
        for k in REQUIRED:
            if k not in e or (isinstance(e[k], str) and not e[k].strip()):
                errs.append(f"{eid}: missing field {k}")
        if e.get("tier") not in ALL_TIERS:
            errs.append(f"{eid}: bad tier {e.get('tier')}")
        if not str(e.get("source_url", "")).startswith(("http://", "https://")):
            errs.append(f"{eid}: bad source_url {e.get('source_url')}")
        for b in list(e.get("branches", [])) + list(e.get("context_branches", [])):
            if b not in branch_labels:
                errs.append(f"{eid}: unknown branch {b}")
        if not e.get("branches"):
            errs.append(f"{eid}: no direct branch")
        for k in ("quote", "provable", "unverified", "form_scope", "color_scope"):
            if len(str(e.get(k, "")).strip()) < 4:
                errs.append(f"{eid}: field too short: {k}")
    if errs:
        raise SystemExit("Entry validation failed:\n" + "\n".join(errs))


def relation_rows(entries, branch_labels):
    rows = []
    for e in entries:
        for relation, key in (("direct", "branches"), ("context", "context_branches")):
            for b in e.get(key, []):
                rows.append({
                    "entry_id": e["id"],
                    "relation": relation,
                    "branch_id": b,
                    "branch_label": branch_labels[b],
                    "evidence_tier": e["tier"],
                    "source_type": SOURCE_TYPE[e["tier"]],
                    "title": e["title"],
                    "author": e["author"],
                    "publication": e["publication"],
                    "year": e["year"],
                    "source_url": e["source_url"],
                    "alt_url": e.get("alt_url", ""),
                    "locator": e["locator"],
                    "quote": e["quote"],
                    "parts": "|".join(e["parts"]) if e["parts"] else "—",
                    "era": e["era"],
                    "branch_scope": (
                        "直接落点" if relation == "direct"
                        else "县域/区域语境（非直接形制证据）"
                    ),
                    "provable_facts": e["provable"],
                    "unverified_claims": e["unverified"],
                    "form_scope": e["form_scope"],
                    "color_scope": e["color_scope"],
                    "access_status": e["access"],
                    "origin": e["origin"],
                    "notes": e["notes"],
                })
    return rows


def write_tsv(rows, path):
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(
            fh, fieldnames=TSV_COLUMNS, delimiter="\t", lineterminator="\n",
            quoting=csv.QUOTE_MINIMAL, extrasaction="ignore",
        )
        w.writeheader()
        for r in rows:
            w.writerow({k: one_line(r.get(k, "")) for k in TSV_COLUMNS})


def write_csv(path, fieldnames, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        for r in rows:
            w.writerow({k: one_line(r.get(k, "")) for k in fieldnames})


def build_branch_coverage(entries, branches, labels, order):
    direct = defaultdict(list)
    context = defaultdict(list)
    for e in entries:
        for b in e["branches"]:
            direct[b].append(e)
        for b in e.get("context_branches", []):
            context[b].append(e)
    rows = []
    for br in branches:
        bid = br["branch_id"]
        d = direct.get(bid, [])
        c = context.get(bid, [])
        d_core = [e for e in d if e["tier"] in CORE_TIERS]
        d_cont = [e for e in d if e["tier"] in SUPPLEMENTARY_TIERS]
        tier_counts = Counter(e["tier"] for e in d)
        parts = []
        for e in d:
            for p in e["parts"]:
                tag = re.split(r"[（(/：:]", p)[0].strip()
                if tag and tag not in parts:
                    parts.append(tag)
        if d_core:
            status = "有直接核心条目"
        elif d_cont:
            status = "仅有直接当代记录"
        elif c:
            status = "仅县域/区域语境"
        else:
            status = "无直接条目"
        rows.append({
            "branch_id": bid,
            "label": br["label"],
            "level": br["level"],
            "parent": br["parent"],
            "county": br["county"],
            "township": br["township"],
            "zone": br["zone"],
            "entries_direct_core": len(d_core),
            "entries_direct_contemporary": len(d_cont),
            "entries_direct_total": len(d),
            "entries_context": len(c),
            "entries_total": len(d) + len(c),
            "tiers_direct": "|".join(f"{t}:{tier_counts[t]}" for t in ALL_TIERS if tier_counts[t]),
            "direct_entry_ids": "|".join(e["id"] for e in d),
            "context_entry_ids": "|".join(e["id"] for e in c),
            "covered_parts": "|".join(parts),
            "status": status,
        })
    return rows


def build_tier_summary(entries):
    rows = []
    for t in ALL_TIERS:
        es = [e for e in entries if e["tier"] == t]
        direct_b = set()
        context_b = set()
        d_rows = c_rows = 0
        for e in es:
            direct_b.update(e["branches"])
            context_b.update(e.get("context_branches", []))
            d_rows += len(e["branches"])
            c_rows += len(e.get("context_branches", []))
        rows.append({
            "tier": t,
            "layer": "核心历史证据" if t in CORE_TIERS else "补充当代记录",
            "entries": len(es),
            "direct_rows": d_rows,
            "context_rows": c_rows,
            "branches_direct": len(direct_b),
            "branches_context": len(context_b),
            "description": TIER_DESC[t],
        })
    return rows


def md_escape(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def build_gaps_md(tier_rows, branch_rows, entries):
    total = len(entries)
    lines = []
    lines.append("# 缺口与下一批检索清单")
    lines.append("")
    lines.append("本文件与 `next-batch-search.csv` 同源（`data/next_batch.py` 生成），记录当前台账的结构性缺口、已排除的误引与下一批检索/核证任务。")
    lines.append("")
    lines.append("## 一、缺口总览")
    lines.append("")
    lines.append("| 维度 | 现状与缺口 |")
    lines.append("|---|---|")
    for k, v in GAP_SUMMARY:
        lines.append(f"| {md_escape(k)} | {md_escape(v)} |")
    lines.append("")
    lines.append("## 二、下一批检索/核证清单（按优先级）")
    lines.append("")
    for pr in ("P0", "P1", "P2"):
        items = [x for x in NEXT_BATCH if x["priority"] == pr]
        if not items:
            continue
        lines.append(f"### {pr}（{len(items)} 项）")
        lines.append("")
        lines.append("| # | 支系 | 缺口 | 目标 | 为什么 | 建议入口/查询 | 预期层级 | 完成判据 |")
        lines.append("|---:|---|---|---|---|---|---|---|")
        for i, x in enumerate(items, 1):
            lines.append("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
                i, md_escape(x["branch_ids"]), md_escape(x["gap_type"]),
                md_escape(x["target"]), md_escape(x["why"]), md_escape(x["suggested"]),
                md_escape(x["expected_tier"]), md_escape(x["done"]),
            ))
        lines.append("")
    lines.append("## 三、支系覆盖速查")
    lines.append("")
    lines.append("| 支系 | 层级 | 直接核心 | 直接当代 | 语境 | 状态 | 直接条目 |")
    lines.append("|---|---|---:|---:|---:|---|---|")
    for r in branch_rows:
        lines.append("| {}（{}） | {} | {} | {} | {} | {} | {} |".format(
            md_escape(r["label"]), r["branch_id"], r["level"], r["entries_direct_core"],
            r["entries_direct_contemporary"], r["entries_context"], r["status"],
            r["direct_entry_ids"] or "—",
        ))
    lines.append("")
    lines.append("## 四、使用边界")
    lines.append("")
    lines.append("- 本台账只回答「有哪些可核文献/馆藏/传说、各自能证明什么、不能证明什么」，不替代实物鉴定与田野调查。")
    lines.append("- 下一批检索优先补「无直接条目/仅语境/仅当代记录」的支系，以及馆藏总目与旧志原书。")
    lines.append("- 不绕过付费墙、不登录、不联系机构；付费/受限文献只登记著录与获取路径。")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------- HTML

def esc(x):
    return html.escape(str(x), quote=True)


CSS = r"""
:root{
  --paper:#f7f3ea; --card:#fffdf8; --ink:#1c2430; --muted:#5a6472;
  --line:#ddd5c6; --accent:#0f5c63; --accent-soft:#e3f1f0;
  --gold:#8a5a12; --gold-soft:#fbf0d8; --red:#8c2f2f; --red-soft:#f9e6e3;
  --green:#1d5c3a; --green-soft:#e5f3e9; --violet:#5b3d7a; --violet-soft:#f0e9f7;
  --slate:#3f4b5b; --slate-soft:#e9edf2;
  --radius:14px; --shadow:0 1px 2px rgba(28,36,48,.06),0 8px 26px rgba(28,36,48,.06);
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0; background:var(--paper); color:var(--ink);
  font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC","Source Han Sans SC",system-ui,-apple-system,"Segoe UI",sans-serif;
  font-size:16px; line-height:1.72; -webkit-font-smoothing:antialiased;
}
a{color:var(--accent); text-decoration-thickness:1px; text-underline-offset:3px}
a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #e0a52b; outline-offset:2px}
.skip{position:absolute; left:-9999px; top:0; background:#fff; padding:8px 12px; z-index:99}
.skip:focus{left:8px}
.wrap{width:min(1180px, calc(100% - 40px)); margin:0 auto}
@media (max-width:640px){ .wrap{width:min(1180px, calc(100% - 24px))} }

.hero{padding:44px 0 28px; border-bottom:1px solid var(--line); background:
  radial-gradient(1100px 420px at 85% -10%, #e7f2ef 0%, rgba(231,242,239,0) 60%),
  radial-gradient(900px 360px at 5% 10%, #f7ead2 0%, rgba(247,234,210,0) 55%);
}
.eyebrow{margin:0 0 10px; letter-spacing:.16em; font-size:12px; font-weight:700; color:var(--accent)}
h1{margin:0 0 12px; font-size:clamp(28px,4.4vw,46px); line-height:1.2; letter-spacing:-.01em}
.lede{margin:0; max-width:900px; color:#2f3a47; font-size:clamp(15px,1.8vw,18px)}
.offline-note{margin:14px 0 0; font-size:13px; color:var(--muted)}
.stats{display:grid; grid-template-columns:repeat(6,minmax(0,1fr)); gap:10px; margin:24px 0 0}
.stat{background:var(--card); border:1px solid var(--line); border-radius:12px; padding:12px 12px 10px; box-shadow:var(--shadow); min-width:0}
.stat b{display:block; font-size:clamp(22px,2.6vw,32px); line-height:1.1; color:var(--accent); font-variant-numeric:tabular-nums}
.stat span{display:block; margin-top:4px; font-size:12px; color:var(--muted); line-height:1.35}
@media (max-width:900px){ .stats{grid-template-columns:repeat(3,minmax(0,1fr))} }
@media (max-width:520px){ .stats{grid-template-columns:repeat(2,minmax(0,1fr))} }

.toc{position:sticky; top:0; z-index:20; background:rgba(247,243,234,.94); backdrop-filter:blur(6px); border-bottom:1px solid var(--line)}
.toc .wrap{display:flex; gap:8px; flex-wrap:wrap; padding:9px 0}
.toc a{display:inline-block; padding:4px 10px; border-radius:999px; text-decoration:none; font-size:13px; font-weight:600; color:#24313d; border:1px solid transparent}
.toc a:hover{background:#fff; border-color:var(--line)}

section{padding:34px 0 8px; scroll-margin-top:56px}
h2{margin:0 0 6px; font-size:clamp(22px,2.6vw,30px); line-height:1.25}
h3{margin:20px 0 8px; font-size:19px}
.sub{margin:0 0 16px; color:var(--muted); font-size:14px}
.findings{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:14px}
@media (max-width:820px){ .findings{grid-template-columns:1fr} }
.finding{background:var(--card); border:1px solid var(--line); border-left:4px solid var(--accent); border-radius:10px; padding:14px 16px; box-shadow:var(--shadow)}
.finding h3{margin:0 0 6px; font-size:16px; line-height:1.45}
.finding p{margin:0; font-size:14.5px; color:#2d3743}
.finding:nth-child(2n){border-left-color:var(--gold)}
.finding:nth-child(3n){border-left-color:var(--red)}
.finding:nth-child(4n){border-left-color:var(--green)}

.table-wrap{overflow-x:auto; -webkit-overflow-scrolling:touch; border:1px solid var(--line); border-radius:12px; background:var(--card); box-shadow:var(--shadow)}
table{border-collapse:collapse; width:100%; min-width:680px; font-size:13.5px}
th,td{padding:8px 10px; border-bottom:1px solid #ebe4d6; text-align:left; vertical-align:top}
th{background:#f1ecdf; font-size:12.5px; letter-spacing:.02em; position:sticky; top:0; white-space:nowrap}
tbody tr:last-child td{border-bottom:none}
tbody tr:hover{background:#fbf7ee}
.num{text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap}
.status{display:inline-block; padding:1px 8px; border-radius:999px; font-size:12px; white-space:nowrap; border:1px solid transparent}
.status.ok{background:var(--green-soft); color:var(--green); border-color:#b9d8c4}
.status.part{background:var(--gold-soft); color:var(--gold); border-color:#e6cd98}
.status.thin{background:var(--red-soft); color:var(--red); border-color:#e3b9b2}
.status.none{background:var(--slate-soft); color:var(--slate); border-color:#c9d2dc}

.controls{display:flex; flex-wrap:wrap; gap:10px; align-items:end; padding:12px; margin:12px 0 14px; background:rgba(255,253,248,.96); border:1px solid var(--line); border-radius:12px; box-shadow:var(--shadow)}
.controls label{display:flex; flex-direction:column; gap:3px; font-size:12px; color:var(--muted); font-weight:600; min-width:0}
.controls input,.controls select{font:inherit; font-size:14px; color:var(--ink); background:#fff; border:1px solid #cfc6b5; border-radius:8px; padding:7px 10px; min-height:38px; max-width:100%}
.controls input{min-width:min(300px, 64vw)}
.controls button{font:inherit; font-size:14px; font-weight:600; color:#fff; background:var(--accent); border:0; border-radius:8px; padding:8px 14px; min-height:38px; cursor:pointer}
.controls button:hover{filter:brightness(1.08)}
.count{font-size:13px; color:var(--muted); margin:0 0 10px}
#empty{padding:26px; text-align:center; color:var(--muted); background:var(--card); border:1px dashed var(--line); border-radius:12px}

.entry{background:var(--card); border:1px solid var(--line); border-radius:var(--radius); padding:18px 20px 16px; margin:0 0 16px; box-shadow:var(--shadow); scroll-margin-top:66px; overflow-wrap:anywhere}
.entry:target{border-color:#d9a441; box-shadow:0 0 0 3px #f3d89f, var(--shadow)}
.entry-head{display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-bottom:8px}
.badge{display:inline-flex; align-items:center; gap:4px; padding:2px 9px; border-radius:999px; font-size:12px; font-weight:700; white-space:nowrap; border:1px solid transparent}
.badge.id{background:#f1ecdf; color:#3b4653; border-color:#d8cfbc; font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.badge.tier-史料{background:#fbe9e7; color:#8c2f2f; border-color:#e7bbb4}
.badge.tier-志书{background:#fbf0d8; color:#7a4d0a; border-color:#e6cd98}
.badge.tier-学术{background:#e5f1fb; color:#1c4f7a; border-color:#b9d4ea}
.badge.tier-馆藏{background:#e9f4ec; color:#1d5c3a; border-color:#b9d8c4}
.badge.tier-民间说法{background:#f0e9f7; color:#5b3d7a; border-color:#d5c5e6}
.badge.tier-当代记录{background:#e9edf2; color:#3f4b5b; border-color:#c9d2dc}
.entry h3{margin:0; font-size:18.5px; line-height:1.4; flex:1 1 320px; min-width:0}
.entry h3 a{color:inherit; text-decoration:none; font-weight:700}
.entry h3 a:hover{text-decoration:underline}
.permalink{font-size:12px; color:var(--muted); text-decoration:none; border:1px solid var(--line); border-radius:6px; padding:1px 6px; white-space:nowrap}
.chips{display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 10px}
.chip{display:inline-block; padding:1px 8px; border-radius:6px; background:#f2eee3; border:1px solid #e1d9c8; font-size:12px; color:#3d4754; white-space:nowrap}
.chip.branch{background:var(--accent-soft); border-color:#bfdedb; color:#0e4f55}
.chip.part{background:#fff; border-color:#d8cfbc}

.meta{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:4px 18px; margin:0 0 12px; font-size:13px; color:#394452}
.meta div{min-width:0}
.meta dt{font-weight:700; color:#5a6472; display:inline; margin:0}
.meta dd{display:inline; margin:0 0 0 4px}
@media (max-width:720px){ .meta{grid-template-columns:1fr} }
.url{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; color:#1f4f56; background:#f2f8f7; border:1px solid #cfe4e2; border-radius:5px; padding:1px 5px; white-space:normal; overflow-wrap:anywhere; word-break:break-all}
.quote{margin:0 0 12px; padding:12px 14px; background:#fbf8f0; border-left:4px solid #c8a15a; border-radius:0 8px 8px 0; font-family:"Songti SC","Noto Serif CJK SC","Source Han Serif SC",Georgia,"Times New Roman",serif; font-size:15.5px; line-height:1.85; color:#202832; white-space:pre-wrap}
.quote:before{content:"原文摘录"; display:block; font-family:"PingFang SC","Microsoft YaHei",sans-serif; font-size:11px; letter-spacing:.12em; color:#8a6a2e; margin-bottom:4px; font-weight:700}
.blocks{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px}
@media (max-width:760px){ .blocks{grid-template-columns:1fr} }
.block{border:1px solid #e6dfd0; border-radius:10px; padding:10px 12px; background:#fffefb; min-width:0}
.block h4{margin:0 0 4px; font-size:12.5px; letter-spacing:.02em; color:#4c5765}
.block p{margin:0; font-size:13.8px; line-height:1.68; color:#2a3440; white-space:pre-wrap}
.block.provable{border-left:3px solid var(--green)}
.block.unverified{border-left:3px solid var(--red)}
.block.form{border-left:3px solid var(--accent)}
.block.color{border-left:3px solid var(--gold)}
.block.meta2{border-left:3px solid #9aa6b2}
.block.full{grid-column:1 / -1}

.methods{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:14px}
@media (max-width:820px){ .methods{grid-template-columns:1fr} }
.panel{background:var(--card); border:1px solid var(--line); border-radius:12px; padding:14px 16px; box-shadow:var(--shadow)}
.panel h3{margin:0 0 6px; font-size:16px}
.panel p,.panel li{font-size:14px; color:#2d3743}
.panel ul{margin:6px 0 0; padding-left:20px}
.legend{display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 0}
footer{padding:28px 0 40px; color:var(--muted); font-size:12.5px; border-top:1px solid var(--line); margin-top:28px}
footer p{margin:4px 0}
.noscript{padding:10px 12px; background:var(--gold-soft); border:1px solid #e6cd98; border-radius:8px; margin:10px 0; font-size:13px}
@media (max-width:640px){
  .toc .wrap{gap:4px; padding:7px 0}
  .toc a{padding:3px 8px; font-size:12px}
  .entry{scroll-margin-top:96px; padding:14px 14px 12px}
  .controls{padding:10px}
  .controls label{flex:1 1 100%}
  .controls input,.controls select{width:100%; min-width:0}
  .controls button{width:100%}
  .quote{font-size:15px; padding:10px 12px}
}
@media print{
  body{background:#fff} .toc,.controls,.skip{display:none !important}
  .entry{break-inside:avoid; box-shadow:none; border-color:#bbb}
  .hero{padding-top:0} a{color:inherit; text-decoration:none}
}
@media (prefers-reduced-motion:reduce){ html{scroll-behavior:auto} }
"""

JS = r"""
(function(){
  var entries = Array.prototype.slice.call(document.querySelectorAll('.entry'));
  var q = document.getElementById('q');
  var tier = document.getElementById('tier');
  var branch = document.getElementById('branch');
  var reset = document.getElementById('reset');
  var count = document.getElementById('visible-count');
  var empty = document.getElementById('empty');
  function apply(){
    var term = (q.value || '').trim().toLowerCase();
    var t = tier.value, b = branch.value, shown = 0;
    entries.forEach(function(el){
      var okT = !t || el.getAttribute('data-tier') === t;
      var bl = (el.getAttribute('data-branches') || '').split(' ');
      var okB = !b || bl.indexOf(b) !== -1;
      var okQ = !term || (el.getAttribute('data-search') || '').indexOf(term) !== -1;
      var show = okT && okB && okQ;
      if (show) { el.removeAttribute('hidden'); shown++; }
      else { el.setAttribute('hidden',''); }
    });
    if (count) count.textContent = '显示 ' + shown + ' / ' + entries.length + ' 条';
    if (empty) empty.hidden = shown !== 0;
  }
  [q, tier, branch].forEach(function(el){ if (el) el.addEventListener('input', apply); });
  if (reset) reset.addEventListener('click', function(){ q.value=''; tier.value=''; branch.value=''; apply(); q.focus(); });
  apply();
  function focusHash(){
    if (!location.hash) return;
    var id = location.hash.slice(1);
    var el = document.getElementById(id);
    if (el) el.scrollIntoView({block:'start'});
  }
  window.addEventListener('hashchange', focusHash);
  focusHash();
})();
"""


def render_entry(e, branch_labels):
    eid = e["id"]
    tier = e["tier"]
    br_chips = "".join(
        f'<span class="chip branch">{esc(branch_labels[b])} · {esc(b)}</span>' for b in e["branches"]
    )
    ctx_chips = "".join(
        f'<span class="chip branch">语境：{esc(branch_labels[b])}</span>'
        for b in e.get("context_branches", [])
    )
    part_chips = "".join(f'<span class="chip part">{esc(p)}</span>' for p in e["parts"]) or '<span class="chip part">—</span>'
    search_text = " ".join([
        eid, tier, e["title"], e["author"], e["publication"], e["year"], e["locator"],
        e["quote"], e["provable"], e["unverified"], e["form_scope"], e["color_scope"],
        e["era"], e["notes"], e["source_url"], e.get("alt_url", ""),
        " ".join(e["parts"]),
        " ".join(branch_labels[b] + " " + b for b in e["branches"]),
        " ".join(branch_labels[b] + " " + b for b in e.get("context_branches", [])),
    ]).lower()
    branches_attr = " ".join(list(e["branches"]) + list(e.get("context_branches", [])))
    alt = ""
    if e.get("alt_url"):
        alt = f'<div><dt>另一入口</dt><dd><span class="url">{esc(e["alt_url"])}</span></dd></div>'
    return f"""
<article class="entry" id="entry-{esc(eid)}" data-entry-id="{esc(eid)}" data-tier="{esc(tier)}" data-branches="{esc(branches_attr)}" data-search="{esc(search_text)}">
  <div class="entry-head">
    <span class="badge id">{esc(eid)}</span>
    <span class="badge tier-{esc(tier)}">{esc(tier)}</span>
    <h3><a href="#entry-{esc(eid)}">{esc(e["title"])}</a></h3>
    <a class="permalink" href="#entry-{esc(eid)}" aria-label="本条锚点">#</a>
  </div>
  <div class="chips">{br_chips}{ctx_chips}{part_chips}</div>
  <div class="meta">
    <div><dt>作者/责任者</dt><dd>{esc(e["author"])}</dd></div>
    <div><dt>刊名/出处/年份</dt><dd>{esc(e["publication"])}；{esc(e["year"])}</dd></div>
    <div><dt>原文定位</dt><dd>{esc(e["locator"])}</dd></div>
    <div><dt>所述年代</dt><dd>{esc(e["era"])}</dd></div>
    <div><dt>出处 URL</dt><dd><span class="url">{esc(e["source_url"])}</span></dd></div>
    {alt}
  </div>
  <blockquote class="quote">{esc(e["quote"])}</blockquote>
  <div class="blocks">
    <div class="block provable"><h4>可证事实（该来源能证明什么）</h4><p>{esc(e["provable"])}</p></div>
    <div class="block unverified"><h4>待证说法 / 不可推断（该来源不能证明什么）</h4><p>{esc(e["unverified"])}</p></div>
    <div class="block form"><h4>对形制材料的可用范围</h4><p>{esc(e["form_scope"])}</p></div>
    <div class="block color"><h4>对颜色/材料（含工艺）的可用范围</h4><p>{esc(e["color_scope"])}</p></div>
    <div class="block meta2 full"><h4>获取状态 / 来源 / 备注</h4><p>获取状态：{esc(e["access"])}
来源：{esc(e["origin"])}
备注：{esc(e["notes"])}</p></div>
  </div>
</article>"""


def build_html(entries, branches, branch_rows, tier_rows, ts=None):
    labels = {r["branch_id"]: r["label"] for r in branches}
    n = len(entries)
    direct_rows = sum(len(e["branches"]) for e in entries)
    context_rows = sum(len(e.get("context_branches", [])) for e in entries)
    branches_direct = len({b for e in entries for b in e["branches"]})
    branches_core = len({b for e in entries if e["tier"] in CORE_TIERS for b in e["branches"]})
    branches_any = len({b for e in entries for b in list(e["branches"]) + list(e.get("context_branches", []))})
    core_n = sum(1 for e in entries if e["tier"] in CORE_TIERS)
    cont_n = sum(1 for e in entries if e["tier"] in SUPPLEMENTARY_TIERS)
    date_str = ts or date.today().isoformat()

    # stats cards
    stats = [
        (n, "去重文献条目"),
        (core_n, "核心历史条目（五级）"),
        (cont_n, "补充·当代记录"),
        (direct_rows, "直接支系落点（条目×支系）"),
        (context_rows, "语境关联（条目×支系）"),
        (f"{branches_direct}/{len(branches)}", "有直接条目的支系"),
    ]
    stat_html = "".join(f'<div class="stat"><b>{esc(v)}</b><span>{esc(k)}</span></div>' for v, k in stats)

    # tier summary table
    tier_table_rows = []
    for r in tier_rows:
        tier_table_rows.append(
            "<tr><td><span class='badge tier-{t}'>{t}</span></td><td>{layer}</td><td class='num'>{e}</td>"
            "<td class='num'>{d}</td><td class='num'>{c}</td><td class='num'>{bd}</td><td class='num'>{bc}</td><td>{desc}</td></tr>".format(
                t=esc(r["tier"]), layer=esc(r["layer"]), e=r["entries"], d=r["direct_rows"],
                c=r["context_rows"], bd=r["branches_direct"], bc=r["branches_context"],
                desc=esc(r["description"]),
            )
        )

    # branch table
    branch_table_rows = []
    for r in branch_rows:
        cls = {"有直接核心条目": "ok", "仅有直接当代记录": "part", "仅县域/区域语境": "part", "无直接条目": "thin"}.get(r["status"], "none")
        branch_table_rows.append(
            "<tr id='branch-{bid}'><td><b>{label}</b><br><span class='url'>{bid}</span></td><td>{lvl}</td>"
            "<td class='num'>{dc}</td><td class='num'>{dk}</td><td class='num'>{ctx}</td>"
            "<td><span class='status {cls}'>{st}</span></td><td>{parts}</td><td>{ids}</td></tr>".format(
                bid=esc(r["branch_id"]), label=esc(r["label"]), lvl=esc(r["level"]),
                dc=r["entries_direct_core"], dk=r["entries_direct_contemporary"], ctx=r["entries_context"],
                cls=cls, st=esc(r["status"]), parts=esc(r["covered_parts"] or "—"),
                ids=esc(r["direct_entry_ids"] or "—"),
            )
        )

    findings_html = "".join(
        f'<div class="finding"><h3>{esc(h)}</h3><p>{esc(p)}</p></div>' for h, p in KEY_FINDINGS
    )

    tier_options = "".join(f'<option value="{esc(t)}">{esc(t)}</option>' for t in ALL_TIERS)
    branch_options = "".join(
        f'<option value="{esc(b["branch_id"])}">{esc(b["label"])}（{esc(b["branch_id"])}）</option>' for b in branches
    )

    entries_html = "\n".join(render_entry(e, labels) for e in entries)

    # gaps
    gap_rows = []
    for x in NEXT_BATCH:
        gap_rows.append(
            "<tr><td>{p}</td><td>{b}</td><td>{g}</td><td>{t}</td><td>{w}</td><td>{s}</td><td>{e}</td></tr>".format(
                p=esc(x["priority"]), b=esc(x["branch_ids"]), g=esc(x["gap_type"]),
                t=esc(x["target"]), w=esc(x["why"]), s=esc(x["suggested"]), e=esc(x["expected_tier"]),
            )
        )
    gap_summary_html = "".join(
        f'<div class="block"><h4>{esc(k)}</h4><p>{esc(v)}</p></div>' for k, v in GAP_SUMMARY
    )

    legend = "".join(f'<span class="badge tier-{esc(t)}">{esc(t)}</span>' for t in ALL_TIERS)

    # embedded JSON (for reuse; no network)
    payload = json.dumps({
        "generated": date_str,
        "counts": {"entries": n, "core": core_n, "contemporary": cont_n,
                   "direct_rows": direct_rows, "context_rows": context_rows,
                   "branches_direct": branches_direct, "branches_core_direct": branches_core,
                   "branches_any": branches_any},
        "tiers": tier_rows,
        "branches": branch_rows,
        "entries": entries,
    }, ensure_ascii=False).replace("</", "<\\/")

    doc = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>白族各支系服饰历史来源文献台账 · 离线研究页</title>
<style>{CSS}</style>
</head>
<body>
<a class="skip" href="#main">跳到正文</a>
<header class="hero">
  <div class="wrap">
    <p class="eyebrow">ATLAS BRANCH HISTORY · OFFLINE EVIDENCE READER</p>
    <h1>白族各支系服饰历史来源文献台账</h1>
    <p class="lede">按白族 35 个支系/区域整理服饰的历史来源与来由：史料、地方志、学术论文、馆藏著录与民间说法，并单列当代形制/色彩记录。每条给出可回查 URL、作者/刊名/年份、原文摘录、覆盖支系与部件、可证事实与待证说法，以及形制与颜色材料的可用范围。</p>
    <div class="stats">{stat_html}</div>
    <p class="offline-note">单文件离线页：样式、脚本、摘录与数据均内嵌；无外链、无图片、无网络字体、无外部请求。生成日期 {esc(date_str)}；构建脚本 <code>scripts/build.py</code>；验收见 <code>offline-qa.json</code>（1280 / 390 双视口断网）。</p>
  </div>
</header>
<nav class="toc" aria-label="页面目录">
  <div class="wrap">
    <a href="#findings">核心发现</a>
    <a href="#matrix">支系覆盖</a>
    <a href="#entries">文献条目（{n}）</a>
    <a href="#methods">口径与字段</a>
    <a href="#gaps">缺口与下一批</a>
  </div>
</nav>
<main id="main" class="wrap">
  <section id="findings">
    <h2>核心发现</h2>
    <p class="sub">以下 {len(KEY_FINDINGS)} 条为本次通读 {n} 条台账后的判断；每条均可在下方条目中找到出处与边界。</p>
    <div class="findings">{findings_html}</div>
  </section>

  <section id="matrix">
    <h2>支系覆盖与证据结构</h2>
    <p class="sub">「直接核心」＝史料/志书/学术/馆藏/民间说法五级中该支系为直接落点；「直接当代」＝补充层当代记录；「语境」＝县域/区域语境关联，不作为该支系直接形制证据。35 个支系中 {branches_direct} 个有直接条目、{branches_core} 个有直接核心历史证据、{branches_any} 个至少有一条直接或语境关联。</p>
    <h3>层级汇总</h3>
    <div class="table-wrap"><table>
      <thead><tr><th>层级</th><th>性质</th><th class="num">条目</th><th class="num">直接行</th><th class="num">语境行</th><th class="num">直接支系</th><th class="num">语境支系</th><th>说明</th></tr></thead>
      <tbody>{''.join(tier_table_rows)}</tbody>
    </table></div>
    <h3>逐支系覆盖</h3>
    <div class="table-wrap"><table>
      <thead><tr><th>支系（ID）</th><th>层级</th><th class="num">直接核心</th><th class="num">直接当代</th><th class="num">语境</th><th>状态</th><th>部件</th><th>直接条目 ID</th></tr></thead>
      <tbody>{''.join(branch_table_rows)}</tbody>
    </table></div>
  </section>

  <section id="entries">
    <h2>文献条目</h2>
    <p class="sub">共 {n} 条（核心五级 {core_n} 条 + 补充当代记录 {cont_n} 条）。每条可单独点击 <code>#</code> 定位与截屏；卡片包含摘录、边界与可用范围。键盘可在检索框内即时筛选。</p>
    <div class="controls" role="search" aria-label="条目筛选">
      <label>关键词 / 支系 / 部件 / 作者 / URL
        <input id="q" type="search" placeholder="如：凤凰帽、周城、马蓝、三尖帽、甸南" autocomplete="off">
      </label>
      <label>证据层级
        <select id="tier"><option value="">全部层级</option>{tier_options}</select>
      </label>
      <label>支系（含语境）
        <select id="branch"><option value="">全部支系</option>{branch_options}</select>
      </label>
      <button type="button" id="reset">重置</button>
    </div>
    <p class="count" id="visible-count" aria-live="polite">显示 {n} / {n} 条</p>
    <div id="entry-list">{entries_html}</div>
    <p id="empty" hidden>没有符合当前筛选条件的条目。</p>
    <noscript><div class="noscript">当前浏览器未启用脚本：全部 {n} 条均已静态输出在上方，可直接阅读与截屏；筛选控件不可用。</div></noscript>
  </section>

  <section id="methods">
    <h2>口径与字段</h2>
    <div class="methods">
      <div class="panel">
        <h3>证据层级（五级 + 一个补充层）</h3>
        <div class="legend">{legend}</div>
        <ul>
          <li><b>史料</b>：传世文献、官修图志引文（唐《蛮书》、元《云南志略》、清《皇清职贡图》、周城《杨氏启礼族谱序》转引、宋大理国《张胜温画卷》图像）。</li>
          <li><b>志书</b>：通志、府志、州志、县志与新方志。</li>
          <li><b>学术</b>：期刊论文、学位论文、学术/调查报告；只读摘要者标注「仅摘要/著录」。</li>
          <li><b>馆藏</b>：博物馆藏品卡、藏品页、展签与展览图录报道。</li>
          <li><b>民间说法</b>：民间传说、地方叙事、象征解释与礼俗解释；只证明「地方如何讲述」。</li>
          <li><b>当代记录</b>（补充层，不计入历史证据）：当代田野报道、非遗介绍、展讯与网络文章，仅作形制与色彩现状参照。</li>
        </ul>
      </div>
      <div class="panel">
        <h3>字段与判断规则</h3>
        <ul>
          <li><b>覆盖支系</b>：直接落点写入 <code>branches</code>；县域/区域语境写入 <code>context_branches</code>，在 <code>literature-by-branch.tsv</code> 中以 <code>relation=direct/context</code> 区分，不混算。</li>
          <li><b>可证事实</b>：只写该来源文本/实物/馆卡直接支持的内容；<b>待证说法</b>：写该来源不能证明、证据冲突或需另核之处。</li>
          <li><b>对形制/颜色的可用范围</b>：明确「可用于什么、不可用于什么」，避免把历史语境、象征解释或当代展演当绘图参数与色卡。</li>
          <li><b>型名≠村籍</b>：馆藏「周城型」「沙坪型」「白族型」是收藏分类，不等于具体村籍；「沙坪型」村籍待核。</li>
          <li><b>不误读</b>：邓川「衣服半蓝缕」之「蓝缕」是破旧义、不是蓝色；《徐霞客游记》「白布五六尺盘头」出自《粤西游日记三》（广西），不属白族；《宾川州志》「海东」非今大理市海东镇；民国《大理县志稿》「僰夷」条族属存疑；《云龙州志》「阿猖」条非白族；《鹤庆府志》彝俗「次工帽」非白人条。</li>
        </ul>
      </div>
    </div>
  </section>

  <section id="gaps">
    <h2>缺口与下一批检索</h2>
    <p class="sub">完整说明与支系速查见同目录 <code>gaps-and-next-search.md</code>；结构化清单见 <code>next-batch-search.csv</code>（{len(NEXT_BATCH)} 项）。</p>
    <div class="blocks">{gap_summary_html}</div>
    <h3>下一批检索/核证清单</h3>
    <div class="table-wrap"><table>
      <thead><tr><th>优先级</th><th>支系</th><th>缺口类型</th><th>目标</th><th>为什么</th><th>建议入口/查询</th><th>预期层级</th></tr></thead>
      <tbody>{''.join(gap_rows)}</tbody>
    </table></div>
  </section>
</main>
<footer>
  <div class="wrap">
    <p><b>离线研究页</b> · 数据源：<code>data/entries.py</code>（条目）、<code>data/branches.tsv</code>（35 支系）、<code>data/next_batch.py</code>（缺口）、<code>data/key_findings.py</code>（核心发现）。</p>
    <p>全部内容为公开网页/馆藏页/公开 PDF/旧志转录的短摘录与研究者判读；引文版权归原作者/机构，页面仅作研究核对与离线截屏，不构成再发布授权。不使用图片、外部字体或在线脚本。</p>
    <p>复跑：<code>python3 scripts/build.py</code> → <code>python3 scripts/verify.py</code>；离线验收：<code>scripts/offline_qa.js</code>（ego-browser）。</p>
  </div>
</footer>
<script type="application/json" id="ledger-data">{payload}</script>
<script>{JS}</script>
</body>
</html>
"""
    return doc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="", help="输出目录（默认本目录）")
    args = ap.parse_args()
    out = Path(args.out).resolve() if args.out else BASE
    out.mkdir(parents=True, exist_ok=True)

    entries = sorted(ENTRIES, key=lambda e: (TIER_ORDER[e["tier"]], e["id"]))
    branches, labels, order = load_branches()
    validate(entries, labels)

    # by-branch rows sorted by branch order, tier order, id
    rows = relation_rows(entries, labels)
    rows.sort(key=lambda r: (order[r["branch_id"]], TIER_ORDER[r["evidence_tier"]], r["entry_id"]))
    write_tsv(rows, out / "literature-by-branch.tsv")

    norm_entries = []
    for e in entries:
        ne = dict(e)
        ne.setdefault("alt_url", "")
        ne.setdefault("context_branches", [])
        ne["tier_order"] = TIER_ORDER[e["tier"]]
        ne["n_direct"] = len(e["branches"])
        ne["n_context"] = len(e.get("context_branches", []))
        norm_entries.append(ne)
    entries_json = out / "literature-entries.json"
    entries_json.write_text(
        json.dumps({
            "generated": date.today().isoformat(),
            "tiers": ALL_TIERS,
            "core_tiers": CORE_TIERS,
            "supplementary_tiers": SUPPLEMENTARY_TIERS,
            "entries": norm_entries,
        }, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    branch_rows = build_branch_coverage(entries, branches, labels, order)
    cov_fields = list(branch_rows[0].keys())
    write_csv(out / "branch-coverage.csv", cov_fields, branch_rows)

    tier_rows = build_tier_summary(entries)
    write_csv(out / "tier-summary.csv", list(tier_rows[0].keys()), tier_rows)

    nb_fields = ["priority", "branch_ids", "gap_type", "target", "why", "suggested", "expected_tier", "done_definition"]
    nb_rows = [dict(x, done_definition=x.get("done_definition", x.get("done", ""))) for x in NEXT_BATCH]
    write_csv(out / "next-batch-search.csv", nb_fields, nb_rows)

    gaps_md = build_gaps_md(tier_rows, branch_rows, entries)
    (out / "gaps-and-next-search.md").write_text(gaps_md, encoding="utf-8")

    html_doc = build_html(norm_entries, branches, branch_rows, tier_rows)
    (out / "offline-report.html").write_text(html_doc, encoding="utf-8")

    # manifest
    outputs = [
        "literature-by-branch.tsv", "literature-entries.json", "branch-coverage.csv",
        "tier-summary.csv", "next-batch-search.csv", "gaps-and-next-search.md", "offline-report.html",
    ]
    manifest = {
        "generated": date.today().isoformat(),
        "counts": {
            "entries": len(entries),
            "core_entries": sum(1 for e in entries if e["tier"] in CORE_TIERS),
            "contemporary_entries": sum(1 for e in entries if e["tier"] in SUPPLEMENTARY_TIERS),
            "tier_entries": dict(Counter(e["tier"] for e in entries)),
            "branch_direct_rows": sum(len(e["branches"]) for e in entries),
            "branch_context_rows": sum(len(e.get("context_branches", [])) for e in entries),
            "branch_rows_total": len(rows),
            "branches_total": len(branches),
            "branches_with_direct": sum(1 for r in branch_rows if r["entries_direct_total"] > 0),
            "branches_with_direct_core": sum(1 for r in branch_rows if r["entries_direct_core"] > 0),
            "next_batch_tasks": len(NEXT_BATCH),
        },
        "files": {f: {"sha256": sha256_file(out / f), "bytes": (out / f).stat().st_size} for f in outputs},
    }
    (out / "build-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    c = manifest["counts"]
    print("built:", out)
    print(f"entries={c['entries']} (core={c['core_entries']}, contemporary={c['contemporary_entries']})")
    print("tiers:", c["tier_entries"])
    print(f"branch rows={c['branch_rows_total']} (direct={c['branch_direct_rows']}, context={c['branch_context_rows']})")
    print(f"branches with direct={c['branches_with_direct']}/{c['branches_total']} (direct core={c['branches_with_direct_core']})")


if __name__ == "__main__":
    main()
