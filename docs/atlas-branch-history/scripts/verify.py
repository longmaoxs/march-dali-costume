#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 docs/atlas-branch-history 的派生产物（离线、无网络）。

用法（在 docs/atlas-branch-history 目录执行）:
    python3 scripts/verify.py

校验内容：
  1. literature-by-branch.tsv 表头/行数/必填字段/支系/层级/URL；
  2. literature-entries.json 与 build-manifest.json 统计一致；
  3. branch-coverage.csv / tier-summary.csv 汇总与条目一致；
  4. next-batch-search.csv 结构、优先级与支系 ID；
  5. offline-report.html：无外部链接、无外部资源、无图片/iframe/网络调用，
     全部条目静态输出、内嵌 JSON 可解析。
通过时写出 verification.json 并以 0 退出；失败列出错误并以 1 退出。
"""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
sys.path.insert(0, str(DATA))
from entries import ALL_TIERS, CORE_TIERS, SUPPLEMENTARY_TIERS, TSV_COLUMNS  # noqa: E402

ERRORS = []


def err(msg):
    ERRORS.append(msg)


def read_json(name):
    return json.loads((BASE / name).read_text(encoding="utf-8"))


def main():
    branches = list(csv.DictReader((DATA / "branches.tsv").open(encoding="utf-8"), delimiter="\t"))
    branch_ids = {r["branch_id"] for r in branches}
    manifest = read_json("build-manifest.json")
    entries_doc = read_json("literature-entries.json")
    entries = entries_doc["entries"]
    by_id = {e["id"]: e for e in entries}
    if len(by_id) != len(entries):
        err("literature-entries.json: duplicate entry ids")

    # ---- TSV
    tsv_path = BASE / "literature-by-branch.tsv"
    with tsv_path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        if reader.fieldnames != TSV_COLUMNS:
            err(f"TSV header mismatch: {reader.fieldnames}")
        tsv_rows = list(reader)
    if len(tsv_rows) != manifest["counts"]["branch_rows_total"]:
        err(f"TSV row count {len(tsv_rows)} != manifest {manifest['counts']['branch_rows_total']}")
    seen_pairs = set()
    for i, r in enumerate(tsv_rows, 2):
        for k in ("entry_id", "relation", "branch_id", "branch_label", "evidence_tier",
                  "title", "author", "publication", "year", "source_url", "locator",
                  "quote", "provable_facts", "unverified_claims", "form_scope",
                  "color_scope", "access_status", "origin", "notes"):
            if not str(r.get(k, "")).strip():
                err(f"TSV line {i}: empty {k}")
        if r["entry_id"] not in by_id:
            err(f"TSV line {i}: unknown entry {r['entry_id']}")
        if r["relation"] not in ("direct", "context"):
            err(f"TSV line {i}: bad relation {r['relation']}")
        if r["branch_id"] not in branch_ids:
            err(f"TSV line {i}: unknown branch {r['branch_id']}")
        if r["evidence_tier"] not in ALL_TIERS:
            err(f"TSV line {i}: bad tier {r['evidence_tier']}")
        if not r["source_url"].startswith(("http://", "https://")):
            err(f"TSV line {i}: bad source_url")
        pair = (r["entry_id"], r["branch_id"])
        if pair in seen_pairs:
            err(f"TSV line {i}: duplicate entry-branch pair {pair}")
        seen_pairs.add(pair)
        if "\t" in r["quote"] or "\n" in r["quote"]:
            err(f"TSV line {i}: quote contains tab/newline")
    # every direct/context branch of every entry present
    expected = {(e["id"], b) for e in entries for b in e["branches"]}
    expected |= {(e["id"], b) for e in entries for b in e.get("context_branches", [])}
    if expected != seen_pairs:
        err(f"TSV entry-branch pairs mismatch: missing {len(expected - seen_pairs)}, extra {len(seen_pairs - expected)}")

    # ---- counts
    cnt = manifest["counts"]
    if cnt["entries"] != len(entries):
        err("manifest entries != json entries")
    tier_c = Counter(e["tier"] for e in entries)
    if dict(tier_c) != cnt["tier_entries"]:
        err(f"tier counts mismatch: {tier_c} vs {cnt['tier_entries']}")
    direct_n = sum(len(e["branches"]) for e in entries)
    ctx_n = sum(len(e.get("context_branches", [])) for e in entries)
    if (direct_n, ctx_n) != (cnt["branch_direct_rows"], cnt["branch_context_rows"]):
        err("manifest direct/context row counts mismatch")

    # ---- branch coverage
    cov = list(csv.DictReader((BASE / "branch-coverage.csv").open(encoding="utf-8-sig")))
    if len(cov) != len(branches):
        err(f"branch-coverage rows {len(cov)} != branches {len(branches)}")
    if sum(int(r["entries_direct_total"]) for r in cov) != direct_n:
        err("branch-coverage direct total mismatch")
    if sum(int(r["entries_context"]) for r in cov) != ctx_n:
        err("branch-coverage context total mismatch")
    for r in cov:
        if r["branch_id"] not in branch_ids:
            err(f"branch-coverage unknown branch {r['branch_id']}")

    # ---- tier summary
    tiers = list(csv.DictReader((BASE / "tier-summary.csv").open(encoding="utf-8-sig")))
    if [r["tier"] for r in tiers] != ALL_TIERS:
        err("tier-summary tiers mismatch")
    if sum(int(r["entries"]) for r in tiers) != len(entries):
        err("tier-summary entries sum mismatch")
    if sum(int(r["direct_rows"]) for r in tiers) != direct_n:
        err("tier-summary direct rows sum mismatch")
    if sum(int(r["context_rows"]) for r in tiers) != ctx_n:
        err("tier-summary context rows sum mismatch")

    # ---- next batch
    nb = list(csv.DictReader((BASE / "next-batch-search.csv").open(encoding="utf-8-sig")))
    if len(nb) < 20:
        err(f"next-batch-search too few rows: {len(nb)}")
    for i, r in enumerate(nb, 2):
        if r["priority"] not in ("P0", "P1", "P2"):
            err(f"next-batch line {i}: bad priority")
        for b in r["branch_ids"].split(","):
            if b.strip() and b.strip() not in branch_ids:
                err(f"next-batch line {i}: unknown branch {b}")
        for k in ("gap_type", "target", "why", "suggested", "expected_tier", "done_definition"):
            if not r[k].strip():
                err(f"next-batch line {i}: empty {k}")
    md = (BASE / "gaps-and-next-search.md").read_text(encoding="utf-8")
    for r in nb:
        if r["target"][:18] not in md:
            err(f"gaps markdown missing target: {r['target'][:30]}")

    # ---- offline HTML
    html_path = BASE / "offline-report.html"
    html = html_path.read_text(encoding="utf-8")
    hrefs = re.findall(r"""<a\b[^>]*\bhref\s*=\s*["']([^"']*)["']""", html, flags=re.I)
    external_hrefs = [h for h in hrefs if not h.startswith("#")]
    if external_hrefs:
        err(f"HTML external links: {external_hrefs[:5]}")
    forbidden = {
        "link_tag": r"<link\b",
        "img_tag": r"<img\b",
        "iframe_tag": r"<iframe\b",
        "script_src": r"<script\b[^>]*\bsrc\s*=",
        "css_import": r"@import\b",
        "css_url_http": r"url\(\s*['\"]?https?:",
        "src_http": r"""\bsrc\s*=\s*["']https?:""",
        "srcset": r"\bsrcset\s*=",
        "form_action": r"<form\b[^>]*\baction\s*=",
        "fetch": r"\bfetch\s*\(",
        "xhr": r"\bXMLHttpRequest\b",
        "websocket": r"\bWebSocket\b",
        "sendbeacon": r"\bsendBeacon\b",
        "window_open": r"\bwindow\.open\s*\(",
        "meta_refresh": r"http-equiv\s*=\s*['\"]?refresh",
    }
    for name, pat in forbidden.items():
        if re.search(pat, html, flags=re.I):
            err(f"HTML contains forbidden pattern: {name}")
    # all entries statically present
    missing = [e["id"] for e in entries if f'id="entry-{e["id"]}"' not in html]
    if missing:
        err(f"HTML missing entry cards: {missing[:8]}")
    entry_card_count = html.count('class="entry"')
    if entry_card_count != len(entries):
        err(f"HTML entry count {entry_card_count} != {len(entries)}")
    # embedded JSON
    m = re.search(r'<script type="application/json" id="ledger-data">(.*?)</script>', html, flags=re.S)
    if not m:
        err("HTML missing embedded ledger-data JSON")
    else:
        try:
            data = json.loads(m.group(1).replace("<\\/", "</"))
            if len(data.get("entries", [])) != len(entries):
                err("HTML embedded entries count mismatch")
        except Exception as ex:  # noqa: BLE001
            err(f"HTML embedded JSON parse failed: {ex}")
    # basic responsive/offline hints
    if 'name="viewport"' not in html:
        err("HTML missing viewport meta")

    # ---- write verification.json
    report = {
        "ok": not ERRORS,
        "errors": ERRORS,
        "summary": {
            "entries": len(entries),
            "core_entries": sum(1 for e in entries if e["tier"] in CORE_TIERS),
            "contemporary_entries": sum(1 for e in entries if e["tier"] in SUPPLEMENTARY_TIERS),
            "tier_entries": dict(tier_c),
            "tsv_rows": len(tsv_rows),
            "tsv_direct_rows": direct_n,
            "tsv_context_rows": ctx_n,
            "branches": len(branches),
            "branches_with_direct": sum(1 for r in cov if int(r["entries_direct_total"]) > 0),
            "branches_with_direct_core": sum(1 for r in cov if int(r["entries_direct_core"]) > 0),
            "next_batch_tasks": len(nb),
            "html_bytes": html_path.stat().st_size,
            "html_external_hrefs": len(external_hrefs),
            "html_internal_anchors": len(hrefs) - len(external_hrefs),
            "html_entry_cards": html.count('class="entry"'),
        },
    }
    (BASE / "verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if ERRORS:
        print("VERIFY FAILED:")
        for e in ERRORS:
            print(" -", e)
        sys.exit(1)
    print("VERIFY OK:", json.dumps(report["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
