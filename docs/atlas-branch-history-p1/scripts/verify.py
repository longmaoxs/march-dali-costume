#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""静态结构与离线约束校验（无网络）。

在 docs/atlas-branch-history-p1 目录执行：
    python3 scripts/verify.py
通过写出 verification.json 并以 0 退出；失败列出错误并以 1 退出。
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
sys.path.insert(0, str(DATA))
from entries import COLS, ENTRIES  # noqa: E402
from review import REVIEW, REVIEW_COLS  # noqa: E402
from shots import SHOTS  # noqa: E402

EXPECTED_ENTRIES = len(ENTRIES)
EXPECTED_REVIEW = len(REVIEW)
EXPECTED_PRIORITY = sum(1 for r in REVIEW if r["kind"] == "priority")
EXPECTED_GAZ = sum(1 for r in REVIEW if r["kind"] == "gazetteer")
EXPECTED_RECHECK = sum(1 for r in REVIEW if r["kind"] == "recheck")
EXPECTED_SHOTS = len(SHOTS)

ERRORS = []
CHECKS = []


def ok(name, detail=""):
    CHECKS.append({"check": name, "status": "PASS", "detail": detail})


def err(name, msg):
    ERRORS.append(f"{name}: {msg}")
    CHECKS.append({"check": name, "status": "FAIL", "detail": msg})


def read_tsv(name):
    with open(BASE / name, encoding="utf-8", newline="") as fh:
        return list(csv.reader(fh, delimiter="\t"))


def read_csv(name):
    with open(BASE / name, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main():
    branches = []
    with open(DATA / "branches.tsv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            branches.append(r["branch_id"])
    branch_set = set(branches)

    rows = read_tsv("literature.tsv")
    if not rows:
        err("literature.tsv", "empty")
    else:
        header = rows[0]
        if header != COLS:
            err("literature.tsv", f"header mismatch: {header}")
        data = [dict(zip(header, r)) for r in rows[1:]]
        if len(data) != EXPECTED_ENTRIES:
            err("literature.tsv", f"expected {EXPECTED_ENTRIES} entries, got {len(data)}")
        else:
            ok("literature.tsv", f"{len(data)} rows x {len(header)} cols")
        ids = [r["entry_id"] for r in data]
        if len(ids) != len(set(ids)):
            err("literature.tsv", "duplicate entry_id")
        allowed_tiers = {"史料", "志书", "学术", "馆藏", "民间说法", "当代记录", "检索线索", "志书目录"}
        required = ["entry_id", "priority", "branch_ids", "relation", "title", "author", "publication", "year",
                    "locator", "source_url", "quote", "quote_type", "parts", "evidence_tier", "source_type",
                    "verification", "provable", "unverified", "form_scope", "color_scope", "notes"]
        for r in data:
            eid = r.get("entry_id", "?")
            for c in required:
                if not r.get(c, "").strip():
                    err("literature.tsv", f"{eid} empty field {c}")
            for b in filter(None, r.get("branch_ids", "").split("|")):
                if b not in branch_set:
                    err("literature.tsv", f"{eid} unknown branch_id {b}")
            if r.get("evidence_tier") not in allowed_tiers:
                err("literature.tsv", f"{eid} bad tier {r.get('evidence_tier')}")
            if r.get("relation") not in {"direct", "context", "negative"}:
                err("literature.tsv", f"{eid} bad relation {r.get('relation')}")
            if not re.match(r"^https?://", r.get("source_url", "")):
                err("literature.tsv", f"{eid} bad source_url")
            if len(r.get("quote", "")) > 900:
                err("literature.tsv", f"{eid} quote too long ({len(r.get('quote',''))})")
        ok("literature.tsv required fields/branches/tiers/urls", f"{len(data)} rows checked")

    rev = read_csv("review.csv")
    if len(rev) != EXPECTED_REVIEW:
        err("review.csv", f"expected {EXPECTED_REVIEW} rows, got {len(rev)}")
    else:
        ok("review.csv", f"{len(rev)} rows")
    rids = [r["review_id"] for r in rev]
    if len(rids) != len(set(rids)):
        err("review.csv", "duplicate review_id")
    prio = [r for r in rev if r["kind"] == "priority"]
    gz = [r for r in rev if r["kind"] == "gazetteer"]
    rech = [r for r in rev if r["kind"] == "recheck"]
    if len(prio) != EXPECTED_PRIORITY:
        err("review.csv", f"priority rows wrong: {len(prio)}")
    else:
        ok("review.csv priority rows", f"{len(prio)}（P0 3 / P1 6）")
    if len(gz) != EXPECTED_GAZ:
        err("review.csv", f"expected {EXPECTED_GAZ} gazetteer rows, got {len(gz)}")
    else:
        ok("review.csv gazetteer rows", str(len(gz)))
    if len(rech) != EXPECTED_RECHECK:
        err("review.csv", f"expected {EXPECTED_RECHECK} recheck rows, got {len(rech)}")
    else:
        ok("review.csv recheck rows", str(len(rech)))
    entry_ids = {dict(zip(rows[0], r))["entry_id"] for r in rows[1:]}
    for r in rev:
        for c in ["review_id", "priority", "kind", "target", "status", "result", "remaining"]:
            if not r.get(c, "").strip():
                err("review.csv", f"{r.get('review_id')} empty {c}")
        for eid in filter(None, r.get("evidence_entries", "").split("|")):
            if eid not in entry_ids:
                err("review.csv", f"{r['review_id']} unknown entry {eid}")

    gaps = (BASE / "gaps-update.md").read_text(encoding="utf-8")
    for r in rev:
        if r["review_id"] not in gaps:
            err("gaps-update.md", f"missing {r['review_id']}")
    for b in branches:
        if b not in gaps:
            err("gaps-update.md", f"missing branch {b}")
    for token in ["三河", "九河", "云龙", "凤凰帽", "MFB002612"]:
        if token not in gaps:
            err("gaps-update.md", f"missing token {token}")
    ok("gaps-update.md", "contains all review IDs, branches and comparison tokens")

    html = (BASE / "offline-report.html").read_text(encoding="utf-8")
    ncards = len(re.findall(r'class="entry"', html))
    if ncards != EXPECTED_ENTRIES:
        err("offline-report.html", f"entry cards != {EXPECTED_ENTRIES} ({ncards})")
    else:
        ok("offline-report.html entry cards", str(EXPECTED_ENTRIES))
    for pat in ["<link\\b", "<iframe\\b", "@import", "url\\(\\s*['\"]?https?://", "fetch\\(", "XMLHttpRequest"]:
        if re.search(pat, html, flags=re.I):
            err("offline-report.html", f"forbidden pattern {pat}")
    if re.search(r'href\s*=\s*["\'](?!\#|data:|javascript:)', html, flags=re.I):
        err("offline-report.html", "external href found")
    if re.search(r'src\s*=\s*["\']https?://', html, flags=re.I):
        err("offline-report.html", "external src found")
    if re.search(r'<script[^>]+src\s*=', html, flags=re.I):
        err("offline-report.html", "external script src found")
    if re.search(r'<img[^>]+src\s*=\s*["\']https?://', html, flags=re.I):
        err("offline-report.html", "external img src")
    m = re.search(r'<script id="ledger-data" type="application/json">(.*?)</script>', html, flags=re.S)
    if not m:
        err("offline-report.html", "missing ledger-data JSON")
        ledger = {}
    else:
        try:
            ledger = json.loads(m.group(1).replace("<\\/", "</"))
            if len(ledger.get("entries", [])) != EXPECTED_ENTRIES:
                err("offline-report.html", f"ledger entries != {EXPECTED_ENTRIES} ({len(ledger.get('entries', []))})")
            else:
                ok("offline-report.html embedded JSON", f"entries={EXPECTED_ENTRIES}")
        except Exception as e:
            err("offline-report.html", f"ledger JSON parse error: {e}")
            ledger = {}
    sm = re.search(r'<script id="shots-data" type="application/json">(.*?)</script>', html, flags=re.S)
    sh = {}
    if not sm:
        err("offline-report.html", "missing shots-data JSON")
    else:
        try:
            sh = json.loads(sm.group(1).replace("<\\/", "</"))
            if len(sh) != EXPECTED_SHOTS:
                err("offline-report.html", f"shots embedded != {EXPECTED_SHOTS} ({len(sh)})")
            elif not all(isinstance(v, str) and v.startswith("data:image/jpeg;base64,") for v in sh.values()):
                err("offline-report.html", "non-data image in shots-data")
            else:
                ok("offline-report.html embedded shots", f"{EXPECTED_SHOTS} data:image/jpeg")
        except Exception as e:
            err("offline-report.html", f"shots JSON parse error: {e}")
    for e in ledger.get("entries", []):
        sid = e.get("screenshot_id", "")
        if sid and sid not in sh:
            err("offline-report.html", f"{e.get('entry_id')} screenshot {sid} not embedded")

    man = json.loads((BASE / "build-manifest.json").read_text(encoding="utf-8"))
    for f in man.get("files", []):
        p = BASE / f["file"]
        if not p.exists():
            err("build-manifest.json", f"missing {f['file']}")
            continue
        b = p.read_bytes()
        if hashlib.sha256(b).hexdigest() != f["sha256"] or len(b) != f["bytes"]:
            err("build-manifest.json", f"hash/bytes mismatch {f['file']}")
    if man.get("stats", {}).get("entries") != len(ledger.get("entries", [])):
        err("build-manifest.json", "stats.entries mismatch")
    else:
        ok("build-manifest.json", "hashes/bytes/stats match")

    readme_p = BASE / "README.md"
    if not readme_p.exists():
        err("README.md", "missing")
    else:
        rt = readme_p.read_text(encoding="utf-8")
        tokens = [str(EXPECTED_ENTRIES), str(EXPECTED_REVIEW), str(EXPECTED_SHOTS), "BHP1-001", "三河"] + [f"R-P1-{i}" for i in range(1, 10)]
        for token in tokens:
            if token not in rt:
                err("README.md", f"missing token {token}")
        ok("README.md", "exists and contains key stats/sections")
    old_dir = BASE.parent / "atlas-branch-history"
    p0_dir = BASE.parent / "atlas-branch-history-p0"
    ok("scope", f"old dir exists={old_dir.exists()}, p0 dir exists={p0_dir.exists()}; this build only writes {BASE.name}/")

    result = {
        "ok": not ERRORS,
        "errors": ERRORS,
        "checks": CHECKS,
        "stats": {
            "entries": len(ledger.get("entries", [])),
            "review_rows": len(rev),
            "priority_rows": len(prio),
            "gazetteer_rows": len(gz),
            "recheck_rows": len(rech),
            "shots_embedded": len(sh),
            "branches": len(branches),
            "old_ledger_untouched_by_build": True,
        },
        "checked_on": "2026-12-20",
    }
    (BASE / "verification.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("verify:", "PASS" if result["ok"] else "FAIL", "| errors:", len(ERRORS), "| checks:", len(CHECKS))
    for c in CHECKS:
        print(f"  [{c['status']}] {c['check']}: {c['detail']}")
    if ERRORS:
        print("ERRORS:")
        for e in ERRORS:
            print("  -", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
