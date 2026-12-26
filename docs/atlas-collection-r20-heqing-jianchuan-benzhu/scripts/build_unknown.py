#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""unknown-location.csv：观远《大理白族本主节全纪实（一）》31 幅队伍全景，逐图无村名，单列不入主账。"""
import csv, hashlib, json, os, shutil

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAND = os.path.join(BASE, "candidates")
UNK = os.path.join(BASE, "unknown-location")
os.makedirs(UNK, exist_ok=True)

meta = {}
for line in open(os.path.join(BASE, "candidates.jsonl"), encoding="utf-8"):
    r = json.loads(line)
    if r.get("status") == "ok":
        meta[os.path.splitext(r["file"])[0]] = r
H = {os.path.splitext(r["file"])[0]: r for r in csv.DictReader(open(os.path.join(BASE, "hashes.csv"), encoding="utf-8"))}

# idx: (subject, visible_text, inferred_place)
D = {
    1: ("广场人海，盛装妇女成片，彩旗杆林立", "无可辨文字", "—"),
    2: ("庙门前两支长杆唢呐吹奏，两名妇女各捧供盘，香炉起烟", "无可辨文字", "—"),
    3: ("田埂上队伍抬彩亭行进，后随执旗者", "无可辨文字", "坝区田埂"),
    4: ("田埂上长列队伍，前后望不到头", "无可辨文字", "坝区田埂"),
    5: ("村街中三顶彩轿同列，轿前盛装妇女持香与供盘，最前一柄黄红条长旗", "无可辨文字", "—"),
    6: ("街边供桌与两支唢呐，队伍正经过", "无可辨文字", "—"),
    7: ("队伍在树下街巷扬尘行进，抬轿者众", "无可辨文字", "—"),
    8: ("湖面一艘木船满载盛装队伍，船头有人持旗", "无可辨文字", "湖泊水域"),
    9: ("湖面两艘木船并行", "无可辨文字", "湖泊水域"),
    10: ("湖面三艘木船成列", "无可辨文字", "湖泊水域"),
    11: ("柳岸边队伍举旗与彩轿前行", "无可辨文字", "湖泊水域"),
    12: ("石桥上队伍列队举旗通过", "无可辨文字", "—"),
    13: ("湖岸沙洲上大队人马与彩亭、供桌", "无可辨文字", "湖泊水域"),
    14: ("湖心亭／岛前人群聚集，队首持旗", "无可辨文字", "湖心岛"),
    15: ("岸边队伍举彩色华盖（伞）前行，一伞高举过顶", "无可辨文字", "湖泊水域"),
    16: ("湖面木船满载队伍，船尾插红旗", "无可辨文字", "湖泊水域"),
    17: ("窄巷中队伍举旗行进，队首撑旗", "无可辨文字", "村巷"),
    18: ("巷中队伍近景，旗面包裹旗杆，人群拥塞", "无可辨文字", "村巷"),
    19: ("供桌前老妇整理供品，桌铺绿布绣花围，列花瓶与供碟", "无可辨文字", "—"),
    20: ("院内男子抬锅与供碗，香烟起", "无可辨文字", "院落"),
    21: ("院内分供：猪头、整鸡、蛋、彩色面塑列于盘中", "无可辨文字", "院落"),
    22: ("湖岸石碑“小普陀”、木雕神龛供桌，四人抬神像迎面", "石碑「小普陀」", "洱海小普陀一带（据碑文）"),
    23: ("妇女蹲地整理供盘，地上一字排开数只盘", "无可辨文字", "—"),
    24: ("湖汊木船上妇女持供品，水草丰茂", "无可辨文字", "湖泊水域"),
    25: ("田埂焚香烧纸，火堆与供品就地", "无可辨文字", "坝区田埂"),
    26: ("木船上撑黑伞，船中置供品与香", "无可辨文字", "湖泊水域"),
    27: ("行宫彩棚内两支唢呐悬红绸，童男盛装，棚顶挂彩绘神像帐", "无可辨文字", "—"),
    28: ("巷内四名男子抬红绸裹覆的神像前行，两侧盛装妇女列队捧供盘，背景横幅“欢度……节”", "横幅「欢度……节」（后三字被遮挡）", "—"),
    29: ("庙内众人抬神像出门，门内昏暗", "无可辨文字", "—"),
    30: ("行宫内神像列坐，莲池会妇女持木鱼小钹齐立，地上置两顶小轿", "无可辨文字", "—"),
    31: ("庙门前队伍与抬轿者汇聚", "无可辨文字", "—"),
}

fields = ["code", "file", "local_path", "author", "channel", "publish_date", "page_url", "media_url",
          "pixels", "sha256", "dhash", "visible_subject", "visible_text", "place_clue",
          "dup_status", "counted", "reason"]
rows = []
for i in range(1, 32):
    key = f"P17-{i:02d}"
    m = meta[key]
    src = os.path.join(CAND, key + ".jpg")
    code = f"UNK-{i:02d}"
    shutil.copyfile(src, os.path.join(UNK, code + ".jpg"))
    subj, vtext, clue = D[i]
    h = H[key]
    dup = h["dup_sha_old"] == "1" or h["dhash_near_old"] == "1"
    rows.append({
        "code": code, "file": key + ".jpg", "local_path": f"unknown-location/{code}.jpg",
        "author": "观远", "channel": "新浪博客", "publish_date": "2014-10-10",
        "page_url": m["url"], "media_url": m["media_url"], "pixels": f'{m["width"]}×{m["height"]}',
        "sha256": hashlib.sha256(open(src, "rb").read()).hexdigest(), "dhash": H[key]["dhash"],
        "visible_subject": subj, "visible_text": vtext, "place_clue": clue,
        "dup_status": "上一轮候选池已见（未入主账）" if dup else "本轮新见",
        "counted": 0,
        "reason": "逐图无村名，村籍无原文依据，按口径单列，不进主账",
    })
with open(os.path.join(BASE, "unknown-location.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields)
    w.writeheader()
    for r in rows:
        w.writerow(r)
print("unknown", len(rows), "dup", sum(1 for r in rows if r["dup_status"] != "新见"))
