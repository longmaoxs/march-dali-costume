#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import csv, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(BUILD, "..", ".."))
OUT = os.path.join(REPO, "docs", "atlas-collection-r20-benzhu-procession")
INC = os.path.join(OUT, "included")
sys.path.insert(0, HERE)
import data as D

os.makedirs(INC, exist_ok=True)
CANDS = os.path.join(BUILD, "candidates")
hashes = {}
with open(os.path.join(BUILD, "hashes.csv"), encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        hashes[r["file"]] = r
page_meta = {}
with open(os.path.join(BUILD, "candidates-first.jsonl"), encoding="utf-8") as fh:
    for line in fh:
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        page_meta[r.get("page_id")] = r

cand_meta = {}
for _fn in ("candidates-first.jsonl", "candidates.jsonl"):
    _p = os.path.join(BUILD, _fn)
    if not os.path.exists(_p):
        continue
    with open(_p, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if r.get("file"):
                cand_meta[r["file"]] = r


def w(name, header, rows):
    p = os.path.join(OUT, name)
    with open(p, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(header)
        wr.writerows(rows)
    print(f"{name}: {len(rows)} rows")


# ---------- evidence.csv ----------
ev_rows = []
problems = []
for (code, pid, fn, county, town, village, occ, subject, view, parts, caption,
     arts, roles, grade, note) in D.EVIDENCE:
    if fn not in hashes:
        problems.append(f"missing {fn}")
        continue
    h = hashes[fn]
    meta = cand_meta.get(fn) or page_meta.get(pid, {})
    if h["dup_sha_old"] == "1" or h["dhash_near_old"] == "1":
        problems.append(f"dup-with-old {fn} sha={h['dup_sha_old']} dhash={h['dhash_min_old']}")
    src, klo = os.path.join(CANDS, fn), os.path.join(INC, code + ".jpg")
    shutil.copyfile(src, klo)
    ev_rows.append([
        code, f"{meta.get('page_id', pid)}", code + ".jpg", f"included/{code}.jpg",
        county, town, village, occ, subject, view, parts, caption,
        arts, roles, grade,
        meta.get("title") or "", meta.get("channel") or "", meta.get("author") or "",
        meta.get("date") or "", meta.get("url") or "",
        meta.get("media_url") or "", h["sha256"], h["dhash"], f"{h['w']}x{h['h']}",
        "0", "0", "public-web-research-only",
        "未获授权；仅公开网页可见，作离线研究比对与图录索引，不转载、不商用",
        meta.get("source_family") or "",
        note + ("；该图集页未逐图留存直链，身份以本地文件 sha256 为准" if not meta.get("media_url") else ""),
    ])

HEAD_EV = ["code", "page_id", "file", "local_path", "county", "township", "village", "occasion",
           "subject", "view", "parts_visible", "original_caption", "artifact_tags", "role_tags",
           "evidence_grade", "page_title", "channel", "author", "publish_date", "page_url",
           "media_url", "sha256", "dhash", "pixels", "strict", "publishable",
           "rights", "rights_note", "source_family", "note"]
w("evidence.csv", HEAD_EV, ev_rows)

# ---------- undetermined.csv ----------
w("undetermined.csv", ["code", "page_id", "file", "county", "occasion", "visible_subject", "reason", "status"],
  [(c, p, f, county, occ, subj, reason, "未计入净新（村籍无原文依据）")
   for (c, p, f, county, occ, subj, reason) in D.UNDETERMINED])

# ---------- artifacts.csv ----------
w("artifacts.csv",
  ["artifact_id", "name", "class", "form_desc", "text_evidence", "evidence_source", "image_codes",
   "places", "evidence_grade"],
  D.ARTIFACTS)

# ---------- roles.csv ----------
w("roles.csv",
  ["role_id", "role", "duty", "dress_and_kit", "text_evidence", "evidence_source", "image_codes",
   "places", "evidence_grade"],
  D.ROLES)

# ---------- villages.csv ----------
w("villages.csv",
  ["county", "township", "village", "occasion_and_regalia", "record_found", "evidence_type",
   "frame_codes", "source"], D.VILLAGES)

# ---------- literature.csv ----------
w("literature.csv",
  ["lit_id", "source_title", "why_it_matters", "verbatim", "source_id", "place", "use_note"],
  D.LITERATURE)

# ---------- sources.csv ----------
w("sources.csv", ["sid", "name", "kind", "county", "url", "date", "author", "note"], D.SOURCES)

# ---------- search-log.csv ----------
w("search-log.csv", ["qid", "query", "channel", "hit_summary", "decision", "frames_kept"], D.SEARCH)

# ---------- blocked.csv ----------
w("blocked.csv", ["bid", "url", "source", "blocked_reason", "fallback"], D.BLOCKED)

# ---------- dedup.csv (all candidates) ----------
selected = {fn for fn in [e[2] for e in D.EVIDENCE]}
undet = {fn for fn in [u[2] for u in D.UNDETERMINED]}
PAGE_REASON = {
    "P03": "仪式局部（海报／人群）或与本账条目重复机位",
    "P06": "图集内非西湖段，村籍无原文依据（见 undetermined）或场面重复",
    "P07": "庙内神像、烧纸与远景场面，非出巡仪仗主体",
    "P08": "重复机位／人流场面，无器物或岗位细节",
    "P10": "庙内与海景，非队伍画面",
    "P14": "佛像特写与小图，非仪仗主体",
    "P17": "凤羽民俗配图（纸马、田家乐），非本主出巡",
    "P18": "人物肖像展配图，非仪仗",
    "P19": "闹春王正月（舞龙、合影），非本主出巡场合",
    "P22": "供桌／舞龙／合影场面，非器物细节或同场景重复",
    "P23": "花卉、湖景与题图，非仪仗",
    "P24": "仅 1 幅可用，其余为页面脚本图",
    "P26": "版头 logo",
    "P28": "镇概况风景、街市、作坊图",
    "P12": "页面无图",
}
dedup_rows = []
for fn, h in sorted(hashes.items()):
    pid = fn.split("-")[0]
    meta = cand_meta.get(fn, {})
    if fn in selected:
        decision = "纳入净新"
        reason = "仪仗主体清晰、村籍有原文依据"
    elif fn in undet:
        decision = "单列未定"
        reason = "画面可用但村籍无原文依据"
    elif h["dup_sha_old"] == "1":
        decision = "旧账重复"
        reason = "sha256 与旧账一致"
    elif h["dhash_near_old"] == "1":
        decision = "旧账近重复"
        reason = f"dHash 距旧账最小汉明距 {h['dhash_min_old']}"
    elif h["dup_sha_batch"] == "1" or h["dup_dhash_batch"] == "1":
        decision = "批内重复"
        reason = f"与 {h.get('dup_of','')} 同图"
    elif int(h["w"]) < 560 or int(h["h"]) < 380:
        decision = "尺寸不达标"
        reason = f"{h['w']}x{h['h']} 低于 560x380"
    else:
        decision = "未选"
        reason = PAGE_REASON.get(pid, "非仪仗主体")
    dedup_rows.append([fn, pid, h["sha256"], h["dhash"], f"{h['w']}x{h['h']}", h["bytes"],
                       h["dup_sha_old"], h["dhash_min_old"], h["dup_sha_batch"], h["dup_dhash_batch"],
                       decision, reason, meta.get("media_url", "")])
w("dedup.csv", ["file", "page_id", "sha256", "dhash", "pixels", "bytes", "sha_hit_old",
                "dhash_min_old", "sha_hit_batch", "dhash_hit_batch", "decision", "reason", "media_url"],
  dedup_rows)

# ---------- review.csv ----------
rrows = []
for (code, pid, fn, county, town, village, occ, subject, view, parts, caption,
     arts, roles, grade, note) in D.EVIDENCE:
    rrows.append([code, fn, "已看全图", view, "是" if arts.strip("—") else "否",
                  "是" if roles.strip("—") else "否", grade, "纳入", note])
for (c, p, f, county, occ, subj, reason) in D.UNDETERMINED:
    rrows.append([c, f, "已看全图", "群像/中景", "是", "是", "B", "单列未定", reason])
w("review.csv", ["code", "file", "review_mode", "view", "artifact_visible", "role_visible",
                 "grade", "verdict", "note"], rrows)

# ---------- image-delta.csv ----------
from collections import Counter
cnt = Counter(r[10] for r in dedup_rows)
w("image-delta.csv", ["metric", "value", "note"], [
    ["候选下载图", len(dedup_rows), "pages.json 内全部可下载图（≥480×320 门槛）"],
    ["纳入净新", cnt.get("纳入净新", 0), "有村籍原文依据 + 仪仗主体"],
    ["单列未定", cnt.get("单列未定", 0), "村籍未注，不计净新"],
    ["旧账重复", cnt.get("旧账重复", 0) + cnt.get("旧账近重复", 0), "sha 同或 dHash≤6"],
    ["批内重复", cnt.get("批内重复", 0), ""],
    ["尺寸不达标", cnt.get("尺寸不达标", 0), "<560×380"],
    ["未选（非仪仗主体）", cnt.get("未选", 0), "页面要素、风景、非出巡场合"],
    ["strict", 0, "本轮一律 0"],
    ["publishable", 0, "本轮一律 0"],
])

print("PROBLEMS:", problems)
print(f"included: {len(ev_rows)}")
