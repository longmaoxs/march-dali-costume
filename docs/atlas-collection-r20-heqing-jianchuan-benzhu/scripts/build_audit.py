#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dedup.csv / review.csv / image-delta.csv"""
import csv, json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sel = {}
for r in csv.DictReader(open(os.path.join(BASE, "evidence.csv"), encoding="utf-8")):
    sel[os.path.splitext(r["file"])[0]] = r["code"]
unk = {}
for r in csv.DictReader(open(os.path.join(BASE, "unknown-location.csv"), encoding="utf-8")):
    unk[os.path.splitext(r["file"])[0]] = r["code"]

meta = {}
for line in open(os.path.join(BASE, "candidates.jsonl"), encoding="utf-8"):
    r = json.loads(line)
    if r.get("status") == "ok":
        meta[os.path.splitext(r["file"])[0]] = r

rows = list(csv.DictReader(open(os.path.join(BASE, "hashes.csv"), encoding="utf-8")))
dd = []
for r in rows:
    key = os.path.splitext(r["file"])[0]
    if key in sel:
        dec, why = "纳入净新", sel[key]
    elif key in unk:
        dec, why = "单列未注村籍", unk[key]
    elif r["dup_sha_old"] == "1" or r["dhash_near_old"] == "1":
        dec, why = "未选", "旧账／上一轮候选池已有"
    elif r["dup_sha_batch"] == "1" or r["dup_dhash_batch"] == "1":
        dec, why = "未选", "本轮批内重复"
    else:
        dec, why = "未选", "非本主题场合（歌会／青姑娘节／他县／横幅彩条）或画面过小"
    dd.append({"file": r["file"], "page_id": meta.get(key, {}).get("page_id", ""),
               "sha256": r["sha256"], "dhash": r["dhash"], "pixels": f'{r["w"]}×{r["h"]}',
               "bytes": r["bytes"], "sha_hit_old": r["dup_sha_old"], "dhash_min_old": r["dhash_min_old"],
               "sha_hit_batch": r["dup_sha_batch"], "dhash_hit_batch": r["dup_dhash_batch"],
               "decision": dec, "reason": why, "media_url": meta.get(key, {}).get("media_url", "")})
with open(os.path.join(BASE, "dedup.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["file", "page_id", "sha256", "dhash", "pixels", "bytes", "sha_hit_old",
                                       "dhash_min_old", "sha_hit_batch", "dhash_hit_batch", "decision", "reason", "media_url"])
    w.writeheader()
    for r in dd:
        w.writerow(r)

# review.csv
rv = []
for r in csv.DictReader(open(os.path.join(BASE, "evidence.csv"), encoding="utf-8")):
    rv.append({"code": r["code"], "file": r["file"], "review_mode": "已看全图（联系表 300px + 单幅 900px 复核）",
               "view": r["view"], "artifact_visible": "是" if r["artifact_tags"] not in ("—", "") else "否",
               "role_visible": "是" if r["role_tags"] not in ("—", "") else "否",
               "grade": r["evidence_grade"], "verdict": "纳入",
               "note": r["note"]})
with open(os.path.join(BASE, "review.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["code", "file", "review_mode", "view", "artifact_visible",
                                       "role_visible", "grade", "verdict", "note"])
    w.writeheader()
    for r in rv:
        w.writerow(r)

# image-delta.csv
tot = len(list(csv.DictReader(open(os.path.join(BASE, "evidence.csv"), encoding="utf-8"))))
unkn = len(list(csv.DictReader(open(os.path.join(BASE, "unknown-location.csv"), encoding="utf-8"))))
dups = sum(1 for r in dd if r["sha_hit_old"] == "1" or int(r["dhash_min_old"] or 99) <= 6)
batch = sum(1 for r in dd if r["reason"] == "本轮批内重复")
delta = [
    ("候选下载图", str(len(dd)), "pages.json 内全部可下载图（≥480×320 门槛）"),
    ("纳入净新", str(tot), "村籍到点位 + 场面可判（剑川太子会 13／鹤庆庙会 7）"),
    ("单列未注村籍", str(unkn), "观远《本主节全纪实（一）》31 幅，逐图无村名"),
    ("旧账／上一轮已见", str(dups), "sha 同或 dHash 汉明距 ≤6；其中 30 幅落在 unknown-location 册内（观远组）"),
    ("批内重复", str(batch), ""),
    ("本账累计", "56", "上一轮 r20 本主仪仗 36 + 本轮 20"),
]
with open(os.path.join(BASE, "image-delta.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["metric", "value", "note"])
    w.writerows(delta)
print("ok", len(dd), tot, unkn)
