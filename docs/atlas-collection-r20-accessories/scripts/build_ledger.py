#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 r20-accessories 全部台账：included/ + csv。判重对比 build/.../.baseline-*。"""
import csv, hashlib, json, os, shutil, sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANDS = os.path.join(BASE, "candidates")
INC = os.path.join(BASE, "included")
BASEB = "/Users/louis/orca/workspaces/march-dali-costume/atlas-archive-r8/build/atlas-collection-r20-accessories/.baseline"

os.makedirs(INC, exist_ok=True)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def dhash64(path, size=8):
    with Image.open(path) as im:
        im = im.convert("L").resize((size + 1, size), Image.LANCZOS)
        px = list(im.getdata())
    bits = 0
    for r in range(size):
        for c in range(size):
            left = px[r * (size + 1) + c]
            right = px[r * (size + 1) + c + 1]
            bits = (bits << 1) | (1 if left > right else 0)
    return "%016x" % bits


def load(path):
    return set(x.strip() for x in open(path, encoding="utf-8") if x.strip()) if os.path.exists(path) else set()


bsha, bdh, burl = load(BASEB + "-sha.txt"), load(BASEB + "-dhash.txt"), load(BASEB + "-urls.txt")
cand = {c["file"]: c for c in json.load(open(os.path.join(BASE, "candidates.json"))) if c.get("file")}

rows, dedup = [], []
for (code, pid, fn, county, township, village, occ, cat, subj, view, parts, cap, art, grade, note) in data.EVIDENCE:
    src = os.path.join(CANDS, fn)
    assert os.path.exists(src), src
    s, d = sha256(src), dhash64(src)
    with Image.open(src) as im:
        w, h = im.size
    c = cand.get(fn, {})
    flags = []
    if s in bsha:
        flags.append("sha")
    if d in bdh:
        flags.append("dhash")
    if c.get("media_url") in burl:
        flags.append("url")
    net = not flags
    ext = os.path.splitext(fn)[1].lower()
    out = code + ext
    shutil.copyfile(src, os.path.join(INC, out))
    rows.append({
        "code": code, "category": cat, "subject": subj, "view": view, "parts": parts,
        "county": county, "township": township, "village": village, "occasion": occ,
        "caption": cap, "artifact_tags": art, "evidence_grade": grade,
        "page_id": pid, "media_url": c.get("media_url", ""), "page_url": c.get("page_url", ""),
        "local_path": "included/" + out, "w": w, "h": h, "sha256": s, "dhash": d,
        "net_new": "yes" if net else "no", "dup_flags": "/".join(flags), "note": note,
    })
    dedup.append({"code": code, "file": fn, "sha256": s, "dhash": d, "url": c.get("media_url", ""),
                  "hit": "/".join(flags) or "-", "net_new": "yes" if net else "no"})

net_rows = [r for r in rows if r["net_new"] == "yes"]
fields = list(rows[0].keys())
with open(os.path.join(BASE, "evidence.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)


def dump(name, header, records):
    with open(os.path.join(BASE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(records)


dump("dedup.csv", ["code", "file", "sha256", "dhash", "media_url", "baseline_hit", "net_new"],
     [[d["code"], d["file"], d["sha256"], d["dhash"], d["url"], d["hit"], d["net_new"]] for d in dedup])
dump("sources.csv", ["sid", "name", "kind", "county", "url", "date", "author", "note"], data.SOURCES)
dump("pages.csv", ["page_id", "sid", "url", "title", "note"], data.PAGES)
dump("artifacts.csv", ["aid", "name", "alt_name", "category", "form", "material", "use_mode", "places", "text_evidence", "sources", "image_codes", "evidence_grade"], data.ARTIFACTS)
dump("literature.csv", ["lid", "sid", "quote", "locator"], data.LITERATURE)

print("evidence rows=%d net_new=%d" % (len(rows), len(net_rows)))
from collections import Counter
print("by category(all):", dict(Counter(r["category"] for r in rows)))
print("by category(net):", dict(Counter(r["category"] for r in net_rows)))
print("by grade(net):", dict(Counter(r["evidence_grade"] for r in net_rows)))
print("dup flags:", [ (r["code"], r["dup_flags"]) for r in rows if r["net_new"]=="no" ])
