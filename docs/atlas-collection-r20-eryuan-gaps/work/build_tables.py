#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Emit all CSV deliverables for atlas-collection-r20-eryuan-gaps."""
import csv, json, os, collections

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
D = json.load(open(os.path.join(BASE, "work", "built.json")))
ROWS, DEDUP, DELTA, REVIEW = D["rows"], D["dedup"], D["delta"], D["review"]

COLS = ["record_id", "source_url", "source_family", "locator", "quote", "branch", "locality", "town", "era",
        "kind", "sha256", "local_path", "person_or_object", "gender", "age", "marital_status", "role",
        "occasion", "parts", "view", "wear_state", "rights", "status", "limits", "published_at",
        "pixel_size", "prior_url", "prior_hash", "prior_visual", "detail_review", "family_id", "item_no",
        "item_title", "caption", "source_media_url", "attribution", "identity_basis", "sha_dhash", "bytes",
        "source_credit", "decision", "strict_delta", "publishable_delta", "evidence_grade", "grade_basis",
        "route", "village", "age_basis", "age_band", "heibupa_flag", "text_ref"]


def w(name, header, rows):
    p = os.path.join(BASE, name)
    with open(p, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
        wr.writeheader()
        for r in rows:
            wr.writerow(r)
    print(f"{name}\t{len(rows)}")


w("evidence.csv", COLS, ROWS)
w("dedup.csv", ["cand_id", "family_id", "locality", "occasion", "pixel_size", "near_distance",
                "admitted", "exclude_reason", "record_id", "sha_dhash"], DEDUP)

DELTA_ROWS = [{"record_id": r["record_id"], "locality": r["village"], "occasion": r["occasion"],
               "pixel_size": r["pixel_size"], "bytes": r["bytes"], "kb": r["kb"],
               "sha256": r["sha256"], "sha_dhash": r["sha_dhash"], "local_path": r["local_path"],
               "thumb": r["thumb"], "source_media_url": r["source_media_url"],
               "decision": "admitted", "evidence_grade": r["grade"]} for r in DELTA]
w("image-delta.csv", list(DELTA_ROWS[0].keys()), DELTA_ROWS)

REV = [{"record_id": r["record_id"], "village": r["village"], "occasion": r["occasion"], "evidence_grade": r["grade"],
        "head": r["head"], "upper": r["upper"], "view": r["view"], "wear_state": r["wear"],
        "detail": r["detail"], "limits": r["limits"], "verdict": r["verdict"], "note": r["note"]} for r in REVIEW]
w("review.csv", list(REV[0].keys()), REV)

import build_src  # noqa
w("sources.csv", ["family_id", "name", "publisher", "url", "published_at", "rights", "candidates", "admitted", "note"],
  build_src.SOURCES)
w("search-log.csv", ["stage", "target", "hits", "result", "fail_note"],
  [{"stage": a, "target": b, "hits": c, "result": d, "fail_note": e} for a, b, c, d, e in build_src.SEARCHLOG])
w("text-passages.csv", ["id", "url", "locator", "quote", "use"], build_src.TEXT)
w("literature.csv", ["id", "type", "citation", "url", "use", "grade"], build_src.LIT)

# ---------------- gap fill ----------------
GAPS = list(csv.DictReader(open("/tmp/eryuan-gaps.csv", encoding="utf-8")))
ADM = ROWS


def pick(village, prefixes):
    return [r["record_id"] for r in ADM
            if r["village"] == village and (not prefixes or any(r["occasion"].startswith(p) for p in prefixes))]


FILL = {
    ("凤翔村", "日常"): (("凤翔村", ("日常",)), "village",
                      "李琴头戴凤凰帽抱婴儿、院中刺绣：白兔帽与凤凰帽之名均出自原文；村籍见“凤羽镇凤翔村居民李琴”"),
    ("凤翔村", "劳作/工艺"): (("凤翔村", ("劳作",)), "village",
                          "织毛线、缝制白地蓝花布（扎染布）；原文以凤翔村李琴家为叙述主体"),
    ("凤翔村", "其他明注"): (("凤翔村", ("其他明注",)), "village",
                         "凤凰帽正面近景（李琴），五个别名与“不再拘泥年龄”的说法均有原文"),
    ("起凤村", "其他节庆"): (("起凤村", ("栽秧会", "其他节庆")), "village",
                         "起凤村第八届栽秧节起旗：秧官口令、唢呐手彩绣花冠、秧旗花架；该村在 v4 无“栽秧会/开秧门”格，故记入“其他节庆”"),
    ("松鹤村", "其他节庆"): (("松鹤村（会场）", None), "site",
                        "松鹤村梅林会场：梅花文化季巡游与走秀；队伍来自全县九乡镇，村籍未注，落站点级"),
    ("团结村（城西组）", "火把节"): (("未注（西湖六村七岛）", ("火把节",)), "town",
                                "右所镇境内西湖水上火把节彩排；原文只到“西湖六村七岛”“各村群众”，落乡镇＋站点"),
    ("幸福村（西河埂）", "火把节"): (("未注（西湖六村七岛）", ("火把节",)), "town",
                                "同上三条共用（影像只计一次净新）；村籍无原文，仅以同镇同站点作旁证，不外推本村"),
}

NOTE_DEFAULT = {
    "梨园村": "公开渠道只查到梨花观光、农家乐与县境栽秧会通稿；无梨园村场合影像中的传统服饰可辨帧",
    "佛堂村": "“空中稻田剧场”栽秧节有文字（rongmeiwang/dct.yn.gov.cn），配图均为空镜或便装，未入册",
    "茄叶村": "炼铁乡火把节有一手文字（S11：扎火把、竖火把、升斗“连升三级”），该版无配图；村级影像缺",
    "腊坪村": "西山乡山区服饰有二手文字（TP-13、TP-19：天蓝/浅绿底锯齿挑花头巾），无村级影像",
    "中和村": "中和村沙坝街集市影像（S09/S10）人物全为便装，服饰不可辨，按规则不入册",
    "沙坝街（集市）": "集市是“周三赶街”大集，但影像以餐饮与货物为主，人物着装为日常便装，无传统服饰帧",
}

PRIOR_HIT = {
    ("起凤村", "劳作/工艺"): "AC9-2c8618384e7f26cf、AC9-7a3968181011bf9f（round9 已计：插秧劳作、挑运秧苗）",
    ("起凤村", "表演/舞台"): "AC9-f979f0581b2b4edd（round9 已计：栽秧节舞台表演）",
}

gap_rows = []
for i, g in enumerate(GAPS, start=1):
    v, occ = g["village"], g["occasion"]
    hit = FILL.get((v, occ))
    prior = PRIOR_HIT.get((v, occ), "")
    if hit:
        (pv, prefixes), level, note = hit
        ids = pick(pv, prefixes)
        status = "filled" if ids else "no_source"
    else:
        ids, level, status = [], "", "no_source"
        note = NOTE_DEFAULT.get(v, "本轮公开渠道未检索到该村该场合的传统服饰可辨影像")
        if prior:
            note = f"本轮 0 净新：候选与库内 {prior} dhash 全等，不重复入账"
    gap_rows.append({
        "cell_id": f"EY-{i:03d}", "priority_rank": g["priority_rank"], "county": g["county"], "town": g["town"],
        "village": v, "site": g["site"], "occasion": occ, "priority_tier": g["priority_tier"],
        "prior_count": g["village_images_total"], "zero_subcells": g["zero_subcells"],
        "status": status, "level": level, "record_ids": ";".join(ids), "new_images": len(ids),
        "evidence_grade": "", "prior_in_archive": prior, "note": note,
    })
gmap = {r["record_id"]: r["evidence_grade"] for r in ADM}
for row in gap_rows:
    if row["record_ids"]:
        gs = [gmap[x] for x in row["record_ids"].split(";")]
        row["evidence_grade"] = "C" if "C" in gs else "B"
w("gap-fill-report.csv", list(gap_rows[0].keys()), gap_rows)

# ---------------- coverage ----------------
by_v = collections.defaultdict(lambda: {"ids": []})
for r in ADM:
    by_v[r["village"]]["ids"].append(r["record_id"])

TOWNS = collections.OrderedDict()
for g in gap_rows:
    TOWNS.setdefault(g["village"], g["town"])

cov = []
for v, town in TOWNS.items():
    fills = [g for g in gap_rows if g["village"] == v and g["status"] == "filled"]
    tot = sum(1 for g in gap_rows if g["village"] == v)
    key = ("松鹤村（会场）" if v == "松鹤村" else
           "未注（西湖六村七岛）" if v in ("团结村（城西组）", "幸福村（西河埂）") else v)
    ids = by_v.get(key, {"ids": []})["ids"]
    cov.append({"county": "洱源县", "town": town, "village": v, "cells": tot,
                "filled": len(fills), "filled_level": "/".join(sorted({f["level"] for f in fills})) or "",
                "no_source": tot - len(fills), "images": len(ids), "record_ids": ";".join(ids),
                "branch": ("eryuan-fengyu" if town == "凤羽镇" else
                           "eryuan-dengchuan" if town in ("邓川镇", "右所镇") else
                           "eryuan-laping" if v == "腊坪村" else "eryuan"),
                "note": ("村籍与场合均有原文" if v in ("凤翔村", "起凤村") else
                         "站点级：会场在村内，队伍来源未注" if v == "松鹤村" else
                         "同镇站点级（西湖），三帧两格共用" if v in ("团结村（城西组）", "幸福村（西河埂）") else
                         "本轮 0 净新：候选与库内同图" if v == "起凤村" else "本轮无影像")})
for extra, town, br, note in [("未注（县境）", "洱源县（未注乡镇）", "eryuan", "不入村格：原文只到县境"),
                              ("未注（镇域）", "凤羽镇", "eryuan-fengyu", "不入村格：原文只到镇"),
                              ("未注（西湖六村七岛）", "右所镇", "eryuan-dengchuan", "不入村格：站点级，供团结村/幸福村两格共用")]:
    ids = by_v.get(extra, {"ids": []})["ids"]
    cov.append({"county": "洱源县", "town": town, "village": extra, "cells": 0, "filled": 0,
                "filled_level": "county/town", "no_source": 0, "images": len(ids),
                "record_ids": ";".join(ids), "branch": br, "note": note})
w("coverage.csv", list(cov[0].keys()), cov)

# ---------------- stats ----------------
dup_n = sum(1 for d in DEDUP if d["admitted"] == "no")
stats = [
    ("block_county", "洱源县"),
    ("gap_cells_total", len(gap_rows)),
    ("gap_cells_filled", sum(1 for g in gap_rows if g["status"] == "filled")),
    ("gap_cells_filled_village", sum(1 for g in gap_rows if g["status"] == "filled" and g["level"] == "village")),
    ("gap_cells_filled_town_or_site", sum(1 for g in gap_rows if g["status"] == "filled" and g["level"] in ("town", "site"))),
    ("gap_cells_no_source", sum(1 for g in gap_rows if g["status"] == "no_source")),
    ("images_candidates", len(DEDUP)),
    ("images_duplicate_excluded", dup_n),
    ("images_net_new", len(ROWS)),
    ("records", len(ROWS)),
    ("grade_A", sum(1 for r in ROWS if r["evidence_grade"] == "A")),
    ("grade_B", sum(1 for r in ROWS if r["evidence_grade"] == "B")),
    ("grade_C", sum(1 for r in ROWS if r["evidence_grade"] == "C")),
    ("strict_delta", 0), ("publishable_delta", 0),
    ("source_families", len(build_src.SOURCES)),
    ("sources_with_pixels", sum(1 for s in build_src.SOURCES if s["admitted"] != "0")),
    ("text_passages", len(build_src.TEXT)),
]
w("stats/summary.csv", ["metric", "value"], [{"metric": a, "value": b} for a, b in stats])
print("\n".join(f"{a}={b}" for a, b in stats))
