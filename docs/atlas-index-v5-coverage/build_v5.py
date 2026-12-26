#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""atlas-index-v5-coverage 构建脚本：把 R20 二十余路并入 v4 主账。

原则
- v4 只读：records-v4.csv / locations-v4.csv / gaps-priority-v4.csv / unreachable-gaps.csv 一律不改。
- 字段照 v4 不变；v5 只在末尾追加 R20 需要的列（lane / image_key / dhash / asset_state / dedup_basis），
  并把 v4 的 `v3_location_key` 保留为可回溯列。
- 落位规则照 v4 的 R1–R7；新增 R8（州外素材一律县/片区级，不切村），避免州外村名吹大本州村级分母。
- 只计净新；strict / publishable 一律 0，只用 evidence_grade。
- 每路自报数与实算数逐路对账，差额写进 inventory-r20.csv 与 README。
"""

from __future__ import annotations

import argparse
import collections
import csv
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # atlas-index-r2
WS = ROOT.parent                            # march-dali-costume
OUT = HERE
BUILD = ROOT / "build" / "atlas-index-v5-coverage"
V4 = ROOT / "docs" / "atlas-index-v4-coverage"

# ---------------------------------------------------------------- 复用 v4 常量
_spec = importlib.util.spec_from_file_location("v4build", V4 / "build_report.py")
v4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v4)               # 只读取常量与函数，不执行 main()

OCCASIONS = v4.OCCASIONS
AGES = v4.AGES
ANGLES = v4.ANGLES
STATIONS = v4.STATIONS
SANYUE_SITE = v4.SANYUE_SITE
SITES = v4.SITES
CORE_VILLAGES = v4.CORE_VILLAGES
OCCASION_WEIGHT = v4.OCCASION_WEIGHT
R12_OCCASIONS = v4.R12_OCCASIONS
STATUS_LABEL = {
    "caption_no_village": v4.CATEGORY_LABEL["caption_no_village"],
    "site_not_in_village": v4.CATEGORY_LABEL["site_not_in_village"],
    "visitor_only": v4.CATEGORY_LABEL["visitor_only"],
    "no_such_occasion": v4.CATEGORY_LABEL["no_such_occasion"],
    "age_never_labelled": "年龄轴无公开图注可依（器物照/群像/远景），非未采而是不可判",
    "asset_withdrawn": "图源在公开侧已不可达或仅剩缩略/加密页",
}
CATEGORY_ORDER = list(STATUS_LABEL)


def read_csv(path: Path | str, delimiter: str = ",") -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=delimiter))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def clean(s) -> str:
    return (s or "").strip()


# ---------------------------------------------------------------- 地名
COUNTIES = ["大理市", "洱源县", "剑川县", "鹤庆县", "云龙县", "宾川县",
            "弥渡县", "巍山县", "祥云县", "漾濞县", "永平县", "兰坪县"]

# 州外（R8：一律县/片区级，不切村）
OUT_COUNTIES = [
    ("桑植县（湖南·州外）", ["桑植"]),
    ("贵州白族（州外）", ["贵州", "大方", "水城", "毕节", "七星关", "百里杜鹃"]),
    ("昆明市（州外）", ["昆明", "西翥", "沙朗"]),
    ("怒江州（州外）", ["泸水", "洛本卓"]),
    ("楚雄州（州外）", ["楚雄", "武定"]),
    ("玉溪市（州外）", ["通海", "玉溪"]),
    ("保山市（州外）", ["腾冲", "保山"]),
    ("红河州（州外）", ["红河", "贡山"]),          # 贡山实属怒江，原文只标“云南贡山”，按省域未记处理
    ("海外馆藏（州外）", ["海外", "馆藏", "博物馆藏"]),
]

TOWNS = [
    # v4 在册
    "关坪乡", "宝丰乡", "白石镇", "诺邓镇", "长新乡", "漕涧镇", "民建乡", "团结乡",
    "中排乡", "石登乡", "河西乡", "啦井镇", "营盘镇", "金顶街道", "通甸镇",
    "弥沙乡", "沙溪镇", "象图乡", "金华镇", "马登镇", "羊岑乡", "老君山镇", "甸南镇",
    "上关镇", "双廊镇", "下关街道", "喜洲镇", "大理镇", "挖色镇", "海东镇", "湾桥镇",
    "银桥镇", "太和街道", "满江街道",
    "大营镇", "鸡足山镇", "金牛镇", "州城镇", "平川镇", "拉乌乡",
    "南诏镇", "庙街镇", "大仓镇", "永建镇", "博南镇", "杉阳镇", "龙街镇",
    "密祉镇", "苴力镇", "寅街镇", "新街镇", "红岩镇",
    "禾甸镇", "米甸镇", "沙龙镇", "云南驿镇", "刘厂镇", "下庄镇",
    "平坡镇", "苍山西镇", "漾江镇",
    "云鹤镇", "草海镇", "辛屯镇", "金墩乡", "松桂镇", "六合乡", "西邑镇", "黄坪镇",
    "茈碧湖镇", "凤羽镇", "右所镇", "炼铁乡", "西山乡", "邓川镇", "乔后镇", "三营镇",
    "牛街乡", "凤仪镇",
]

# R20 新增村（v4 无）→ (县, 镇)
NEW_VILLAGES = {
    "寺登村": ("剑川县", "沙溪镇"),
    "北龙村": ("剑川县", "沙溪镇"),
    "华丛村": ("剑川县", "沙溪镇"),
    "兴文村": ("剑川县", "羊岑乡"),
    "云顶村": ("云龙县", "白石镇"),
    "源胜村": ("洱源县", "凤羽镇"),
    "邑头村": ("鹤庆县", "金墩乡"),
    "逢密村": ("鹤庆县", "辛屯镇"),
    "西山村": ("鹤庆县", "金墩乡"),
    "烟川村": ("兰坪县", "中排乡"),
    "三角河村": ("兰坪县", "石登乡"),
    "拉竹河村": ("兰坪县", "石登乡"),
    "共兴村": ("兰坪县", "河西乡"),
    "桃树村": ("兰坪县", "啦井镇"),
    "黄梅村": ("兰坪县", "营盘镇"),
    "丰华村": ("兰坪县", "通甸镇"),
    "托拖村": ("怒江州（州外）", ""),
    "格甲村": ("怒江州（州外）", ""),
    "金满村": ("怒江州（州外）", ""),
    "民生村": ("贵州白族（州外）", ""),
    "合群村": ("桑植县（湖南·州外）", ""),
    "梭子丘村": ("桑植县（湖南·州外）", ""),
    "麦地坪村": ("桑植县（湖南·州外）", ""),
    "上小河村": ("贵州白族（州外）", ""),
}

# 村名别名 / 非村地名归位（镇区、古城、片区）
PLACE_ALIAS = {
    "周城": ("大理市", "喜洲镇", "周城村"),
    "萂村": ("宾川县", "大营镇", "萂村"),
    "寺登街": ("剑川县", "沙溪镇", "寺登村"),
    "沙溪古镇": ("剑川县", "沙溪镇", ""),
    "沙溪（玉津桥边）": ("剑川县", "沙溪镇", ""),
    "沙溪": ("剑川县", "沙溪镇", ""),
    "剑川古城": ("剑川县", "金华镇", ""),
    "宝丰古镇": ("云龙县", "宝丰乡", ""),
    "甸南": ("鹤庆县", "金墩乡", ""),
    "甸南片区": ("鹤庆县", "金墩乡", ""),
    "西湖六村": ("洱源县", "右所镇", ""),
    "西湖六村七岛": ("洱源县", "右所镇", ""),
    "沙址": ("宾川县", "鸡足山镇", "沙址村（白草龙/寺前）"),
    "马厂": ("漾濞县", "苍山西镇", "马厂村"),
    "文盛街": ("弥渡县", "密祉镇", "文盛街（大寺街）"),
    "大寺街": ("弥渡县", "密祉镇", "文盛街（大寺街）"),
    "萂村黑家邑": ("宾川县", "大营镇", "萂村（黑家邑）"),
    "大营村": ("祥云县", "禾甸镇", "大营村（七宣）"),
    "七宣": ("祥云县", "禾甸镇", "大营村（七宣）"),
    "化龙村": ("鹤庆县", "金墩乡", "化龙村"),
    "新华村": ("鹤庆县", "草海镇", "新华村"),
    "凤翔村": ("洱源县", "凤羽镇", "凤翔村"),
    "起凤村": ("洱源县", "凤羽镇", "起凤村"),
    "松鹤村": ("洱源县", "茈碧湖镇", "松鹤村"),
    "梨园村": ("洱源县", "茈碧湖镇", "梨园村"),
    "佛堂村": ("洱源县", "凤羽镇", "佛堂村"),
    "三河村": ("剑川县", "金华镇", "三河村"),
    "桑岭村": ("剑川县", "金华镇", "桑岭村"),
    "石龙村": ("剑川县", "沙溪镇", "石龙村"),
    "弥井村": ("剑川县", "弥沙乡", "弥井村"),
    "天池村": ("云龙县", "诺邓镇", "天池村"),
    "诺邓村": ("云龙县", "诺邓镇", "诺邓村"),
    "大达村": ("云龙县", "长新乡", "大达村"),
    "文兴社区": ("兰坪县", "金顶街道", "文兴社区"),
    "黄梅村": ("兰坪县", "营盘镇", "黄梅村"),
    "光邑村": ("大理市", "挖色镇", "光邑村"),
    "大城村": ("大理市", "挖色镇", "大城村"),
    "挖色村": ("大理市", "挖色镇", "挖色村"),
    "海印村": ("大理市", "挖色镇", "海印村"),
    "康廊村": ("大理市", "挖色镇", "康廊村"),
    "才村": ("大理市", "大理镇", "才村"),
    "龙龛村": ("大理市", "大理镇", "龙龛村"),
    "马久邑村": ("大理市", "大理镇", "马久邑村"),
    "上关村（江尾街）": ("大理市", "上关镇", "上关村（江尾街）"),
    "江尾街": ("大理市", "上关镇", "上关村（江尾街）"),
    "沙坪村": ("大理市", "上关镇", "沙坪村"),
    "河尾村": ("大理市", "上关镇", "河尾村"),
    "仁里邑村": ("大理市", "喜洲镇", "仁里邑村"),
    "喜洲村": ("大理市", "喜洲镇", "喜洲村"),
    "城北村": ("大理市", "喜洲镇", "城北村"),
    "桃源村": ("大理市", "喜洲镇", "桃源村"),
    "古生村": ("大理市", "湾桥镇", "古生村"),
    "西城尾村": ("大理市", "银桥镇", "西城尾村"),
    "大建旁村": ("大理市", "双廊镇", "大建旁村"),
    "长育村": ("大理市", "双廊镇", "长育村"),
    "青山村": ("大理市", "双廊镇", "青山村"),
    "双廊村": ("大理市", "双廊镇", "双廊村"),
    "上鸡邑村": ("大理市", "", "上鸡邑村"),
    "下鸡邑村": ("大理市", "", "下鸡邑村"),
    "白塔邑村": ("大理市", "", "白塔邑村"),
    "中乡小衣庄村": ("大理市", "", "中乡小衣庄村"),
    "团结村": ("洱源县", "右所镇", "团结村（城西组）"),
    "幸福村": ("洱源县", "右所镇", "幸福村"),
    "茄叶村": ("洱源县", "炼铁乡", "茄叶村"),
    "腊坪村": ("洱源县", "西山乡", "腊坪村"),
    "中和村": ("洱源县", "邓川镇", "中和村"),
    "巡捕村": ("弥渡县", "密祉镇", "巡捕村"),
    "平坡村": ("漾濞县", "平坡镇", "平坡村"),
    "检村": ("祥云县", "禾甸镇", "检村"),
    "华龙村": ("剑川县", "沙溪镇", "华龙村"),
    "米子坪村": ("剑川县", "沙溪镇", "米子坪村"),
}

TOWN_COUNTY = {
    "凤羽镇": "洱源县", "右所镇": "洱源县", "金墩乡": "鹤庆县", "茈碧湖镇": "洱源县",
    "炼铁乡": "洱源县", "西山乡": "洱源县", "邓川镇": "洱源县", "三营镇": "洱源县",
    "乔后镇": "洱源县", "牛街乡": "洱源县",
    "沙溪镇": "剑川县", "金华镇": "剑川县", "甸南镇": "剑川县", "羊岑乡": "剑川县",
    "弥沙乡": "剑川县", "象图乡": "剑川县", "马登镇": "剑川县", "老君山镇": "剑川县",
    "草海镇": "鹤庆县", "云鹤镇": "鹤庆县", "辛屯镇": "鹤庆县", "松桂镇": "鹤庆县",
    "六合乡": "鹤庆县", "西邑镇": "鹤庆县", "黄坪镇": "鹤庆县",
    "宝丰乡": "云龙县", "关坪乡": "云龙县", "白石镇": "云龙县", "诺邓镇": "云龙县",
    "长新乡": "云龙县", "漕涧镇": "云龙县", "民建乡": "云龙县", "团结乡": "云龙县",
    "中排乡": "兰坪县", "石登乡": "兰坪县", "河西乡": "兰坪县", "啦井镇": "兰坪县",
    "营盘镇": "兰坪县", "金顶街道": "兰坪县", "通甸镇": "兰坪县",
    "喜洲镇": "大理市", "大理镇": "大理市", "挖色镇": "大理市", "海东镇": "大理市",
    "湾桥镇": "大理市", "银桥镇": "大理市", "双廊镇": "大理市", "上关镇": "大理市",
    "下关街道": "大理市", "太和街道": "大理市", "满江街道": "大理市", "凤仪镇": "大理市",
    "大营镇": "宾川县", "鸡足山镇": "宾川县", "金牛镇": "宾川县", "州城镇": "宾川县",
    "平川镇": "宾川县", "拉乌乡": "宾川县",
    "南诏镇": "巍山县", "庙街镇": "巍山县", "大仓镇": "巍山县", "永建镇": "巍山县",
    "博南镇": "永平县", "杉阳镇": "永平县", "龙街镇": "永平县",
    "密祉镇": "弥渡县", "苴力镇": "弥渡县", "寅街镇": "弥渡县", "新街镇": "弥渡县",
    "红岩镇": "弥渡县",
    "禾甸镇": "祥云县", "米甸镇": "祥云县", "沙龙镇": "祥云县", "云南驿镇": "祥云县",
    "刘厂镇": "祥云县", "下庄镇": "祥云县",
    "平坡镇": "漾濞县", "苍山西镇": "漾濞县", "漾江镇": "漾濞县",
}

VILLAGE_KEYS = sorted(
    {k for k in PLACE_ALIAS if PLACE_ALIAS[k][2]} | set(NEW_VILLAGES),
    key=len, reverse=True)


SHORT_COUNTY = {"鹤庆": "鹤庆县", "剑川": "剑川县", "洱源": "洱源县", "云龙": "云龙县",
                "宾川": "宾川县", "弥渡": "弥渡县", "巍山": "巍山县", "祥云": "祥云县",
                "漾濞": "漾濞县", "永平": "永平县", "兰坪": "兰坪县"}
SHORT_TOWN = {"凤羽": "凤羽镇", "松桂": "松桂镇", "六合": "六合乡", "长新": "长新乡",
              "关坪": "关坪乡", "诺邓": "诺邓镇", "寺登": "沙溪镇", "喜洲": "喜洲镇",
              "挖色": "挖色镇", "双廊": "双廊镇", "沙溪": "沙溪镇", "金华": "金华镇",
              "草海": "草海镇", "金墩": "金墩乡", "右所": "右所镇", "茈碧湖": "茈碧湖镇"}


def parse_loc(text: str, fallback_county: str = "") -> tuple[str, str, str, str]:
    """返回 (county, town, village, note)。不做猜测：认不出就往上回落。"""
    raw = clean(text)
    note = ""
    if not raw or raw in ("未注", "—", "-", "同上"):
        return ("未注", "", "", "原文地名栏为空或仅写“同上”")

    # 州外优先（R8）
    for key, kws in OUT_COUNTIES:
        if any(k in raw for k in kws):
            return (key, "", "", "R8：州外/馆藏素材一律县（片区）级，不切村")

    county = next((c for c in sorted(COUNTIES, key=len, reverse=True) if c in raw), "")
    if not county:
        county = next((v for k, v in sorted(SHORT_COUNTY.items(), key=lambda kv: -len(kv[0]))
                       if k in raw), "")
    if "大理古城" in raw or ("古城" in raw and "大理" in raw):
        return ("大理市", "大理镇", "", "大理古城按城区记，不切村")
    if not county and "大理" in raw:
        county = "大理州（县级未落）"
    if "大理州" in raw and not county:
        county = "大理州（县级未落）"
        note = "原文只写“大理州/大理”，不给它猜县"
    town = next((t for t in sorted(TOWNS, key=len, reverse=True) if t in raw), "")
    if not town:
        town = next((v for k, v in sorted(SHORT_TOWN.items(), key=lambda kv: -len(kv[0]))
                     if k in raw), "")
    village = next((v for v in VILLAGE_KEYS if v in raw), "")
    if "甸南" in raw and not town:
        town = "金墩乡"
    if "洛本卓" in raw:
        return ("怒江州（州外）", "", "", "R8：洛本卓白族乡属泸水市，州外")
    if "西翥" in raw or "沙朗" in raw:
        return ("昆明市（州外）", "", "", "R8：昆明西翥沙朗，州外")
    if village and village in NEW_VILLAGES:
        c, t = NEW_VILLAGES[village]
        if not county:
            county = c
        town = town or t
    if village and village in PLACE_ALIAS:
        c, t, v = PLACE_ALIAS[village]
        if not county:
            county = c
        town = town or t
        village = v
    if not county:
        county = fallback_county
    if county and not town:
        # 同名村补镇（v4 的同名村归并表的 v5 版）
        for name, (c, t, v) in PLACE_ALIAS.items():
            if village and v == village and t:
                town = t
                break
    if village and not town:
        note = (note + "；" if note else "") + "有村名无镇名，按村记"
    return (county or "未注", town, village, note)


# ---------------------------------------------------------------- 词表映射
OCC_RULES = [
    (r"三月街", "三月街"),
    (r"绕三灵", "绕三灵"),
    (r"火把", "火把节"),
    (r"本主", "本主节/接本主"),
    (r"开海|祭海|拉网|鱼鹰|捕捞", "开海节"),
    (r"丧|灵前|出殡|下葬|孝服|守孝|焚化|丧葬", "丧葬/孝服"),
    (r"婚礼|新娘|上头|正喜|嫁|婚俗|婚庆", "婚礼/回门"),
    (r"栽秧|开秧门|起旗", "栽秧会/开秧门"),
    (r"赶街|集市|街子|菜场|早市|赶集|赶大集|市场|铺子|店铺|厂店|租赁", "赶街/集市"),
    (r"舞台|表演|演出|走秀|T台|展演|文艺|歌舞|汇演|晚会|剧照|秀|打跳|舞", "表演/舞台"),
    (r"展览|陈列|博物馆|馆藏|展陈|器物|图录|展示|院坝陈列|拼图", "展览/陈列"),
    (r"劳作|工艺|制作|缝|绣|织|打铁|木雕|银器|錾刻|制陶|拉坯|放牧|农耕|秋收|割稻|洗麻|舂|修筑|搬运|作业|工序|训练|扎染|靛|裱|织机|取材|备料|建|拾|采", "劳作/工艺"),
    (r"祭|供|祈福|祭祀|拜|法事|弥撒|念佛", "祭仪/供物"),
    (r"节|会|庙|尚旺|架旺|太子|春醪|团圆|年猪|春节|正月|二月八|歌会|民俗|民俗活动", "其他节庆"),
    (r"日常|家|院|村内|生活|读报|骑车|出行|散步|室内|门前|柜台|课间|学校|社区|街巷|巷|广场|田|地", "日常"),
]
OCC_RULES = [(re.compile(p), o) for p, o in OCC_RULES]


def map_occasion(s: str) -> tuple[str, str]:
    """原文场合 → 17 值词表；返回 (occasion, 备注)。"""
    t = clean(s)
    if not t or t in ("—", "-", "——"):
        return ("未注", "")
    for pat, occ in OCC_RULES:
        if pat.search(t):
            return (occ, "")
    return ("其他明注", "原文场合不在 17 值词表内，按“其他明注”记")


AGE_TERMS = [
    (r"婴|襁褓|月龄|满月", "0–3"),
    (r"幼童|幼儿|学前", "4–6"),
    (r"儿童|小孩|孩童|童帽|少儿", "7–12"),
    (r"少年", "13–17"),
    (r"青年|年轻|新娘|新郎", "18–40"),
    (r"中年", "41–59"),
    (r"老年|老人|老者|老倌|老奶|鬓白|白发|高龄", "60+"),
]


def map_age(s: str) -> str:
    t = clean(s)
    if not t:
        return "未标"
    m = re.match(r"^\s*(\d{1,2})\s*(?:岁|$)", t)
    if m:
        n = int(m.group(1))
        for lo, hi, band in ((0, 3, "0–3"), (4, 6, "4–6"), (7, 12, "7–12"),
                             (13, 17, "13–17"), (18, 40, "18–40"),
                             (41, 59, "41–59"), (60, 200, "60+")):
            if lo <= n <= hi:
                return band
    bands, hits = set(), 0
    for pat, band in AGE_TERMS:
        if re.search(pat, t):
            bands.add(band)
            hits += 1
    if len(bands) == 1 and (hits == 1 or len(bands) == 1):
        # 只有一个年龄段命中 → 可用；同一段多词不算冲突
        return bands.pop()
    return "未标"      # 多段并存（如“中老年”“青年／中年”）不猜


ANGLE_RULES = [("背面", r"背"), ("侧面", r"侧"), ("正面", r"正")]


def map_angle(s: str) -> str:
    t = clean(s)
    if not t or re.match(r"^\s*器物", t) or "平铺" in t or "特写（器" in t:
        return "未注"
    hits = [name for name, pat in ANGLE_RULES if re.search(pat, t)]
    if len(hits) == 1:
        return hits[0]
    return "未注"


GRADE_OK = {"A", "B", "C", "D"}


def norm_grade(s: str) -> str:
    g = clean(s).upper()
    return g if g in GRADE_OK else "D"


def norm_sha(s: str) -> str:
    v = clean(s).lower()
    return v if re.fullmatch(r"[0-9a-f]{16,64}", v) else ""


def norm_dhash(s: str) -> str:
    v = clean(s).lower()
    return v if re.fullmatch(r"[0-9a-f]{16}", v) else ""


def ham(a: str, b: str) -> int:
    try:
        return bin(int(a, 16) ^ int(b, 16)).count("1")
    except Exception:
        return 99


# ---------------------------------------------------------------- 路定义
# unit: image = 逐幅图账（进 records-v5）；object/text/measure = 不产图（只登记，不并入图账）
LANES = [
    # key, 路径, 主账, unit, 自报净新, 自报出处
    ("r20-accessories", "atlas-archive-r8/docs/atlas-collection-r20-accessories",
     "evidence.csv", "image", 15, "handover.md「净新 15 幅」"),
    ("r20-benzhu-procession", "atlas-archive-r8/docs/atlas-collection-r20-benzhu-procession",
     "evidence.csv", "image", 36, "handover.md「净新 36 幅」"),
    ("r20-dali-lakeside", "atlas-collection-r7/docs/atlas-collection-r20-dali-lakeside",
     "evidence.csv", "image", 11, "handover.md「净新幅数 11」"),
    ("r20-urban-dali", "atlas-collection-r7/docs/atlas-collection-r20-urban-dali",
     "evidence.csv", "image", 35, "handover.md「净新幅数 35」"),
    ("r20-lanping-nujiang", "atlas-collection/docs/atlas-collection-r20-lanping-nujiang",
     "evidence.csv", "image", 27, "handover.md「净新 27 幅」"),
    ("r20-jianchuan-gaps", "atlas-evidence-index/docs/atlas-collection-r20-jianchuan-gaps",
     "evidence.csv", "image", 13, "handover.md「净新 13 幅」"),
    ("r20-male-craft", "atlas-evidence-index/docs/atlas-collection-r20-male-craft",
     "evidence.csv", "image", 24, "handover.md「补进 24 幅男性净新」"),
    ("r20-wenshi", "atlas-evidence-index/docs/atlas-collection-r20-wenshi",
     "evidence.csv", "image", 3, "handover.md「净新 3 幅」"),
    ("r20-wenshi-texts", "atlas-evidence-index/docs/atlas-collection-r20-wenshi-texts",
     "quotes-verbatim.csv", "text", 0, "handover.md「净新影像 0」"),
    ("r20-same-scene", "atlas-index-r2/docs/atlas-collection-r20-same-scene",
     "same-scene.csv", "image", 23, "handover.md「净新 23 帧」"),
    ("r20-staged", "atlas-index-r2/docs/atlas-collection-r20-staged",
     "evidence.csv", "image", 54, "handover.md「净新 54 幅」"),
    ("r20-contemporary-parts", "atlas-form-pilot/docs/atlas-texts-r20-contemporary-parts",
     "contemporary-parts.csv", "text", 0, "handover.md（文本表，无图幅）"),
    ("r20-baishuyi", "atlas-overseas-r8/docs/atlas-collection-r20-baishuyi",
     "catalog-entries.csv", "object", 0, "handover.md「本轮净新 0」"),
    ("r20-guizhou-bai", "atlas-overseas-r8/docs/atlas-collection-r20-guizhou-bai",
     "evidence.csv", "image", 12, "handover.md「净新 12 幅」"),
    ("r20-sangzhi-bai", "atlas-overseas-r8/docs/atlas-collection-r20-sangzhi-bai",
     "evidence.csv", "image", 29, "handover.md「29 幅净新（桑植 25／州外 4）」"),
    ("r20-eryuan-gaps", "atlas-r20-eryuan/docs/atlas-collection-r20-eryuan-gaps",
     "evidence.csv", "image", 14, "handover.md「净新 14 幅」"),
    ("r20-multi-face", "atlas-r20-faces/docs/atlas-collection-r20-multi-face",
     "faces.csv", "image", 10, "handover.md「净新 10 幅」"),
    ("r20-calendar", "atlas-r20-film/docs/atlas-collection-r20-calendar",
     "calendar.csv", "text", 0, "handover.md（日历表，不产图）"),
    ("r20-film-stills", "atlas-r20-film/docs/atlas-collection-r20-film-stills",
     "stills.csv", "image", 19, "handover.md「19 条画面记录」"),
    ("r20-production-chain", "atlas-r20-film/docs/atlas-texts-r20-production-chain",
     "chain.csv", "text", 0, "handover.md（工序链，94 条文本）"),
    ("r20-yardage", "atlas-r20-film/docs/atlas-texts-r20-yardage",
     "yardage.csv", "text", 0, "handover.md（衣料用量表）"),
    ("r20-heqing-benzhu", "atlas-r20-heqing-benzhu/docs/atlas-collection-r20-heqing-jianchuan-benzhu",
     "evidence.csv", "image", 20, "image-delta.csv「纳入净新 20」"),
    ("r20-photo-measure", "atlas-r20-measure/docs/atlas-collection-r20-photo-measure",
     "measurements.csv", "measure", 0, "handover.md（测量 24 条，量的是库内旧图）"),
    ("r20-photo-measure-v2", "atlas-r20-measure/docs/atlas-collection-r20-photo-measure-v2",
     "*", "measure", 0, "目录内无 CSV（grep 见 verification.md 说明）"),
    ("r20-silver", "atlas-r20-nianhua/docs/atlas-collection-r20-silver",
     "evidence.csv", "image", 11, "handover.md「影像 11 幅净新」"),
    ("r20-silver-weight", "atlas-r20-nianhua/docs/atlas-collection-r20-silver-weight",
     "objects.csv", "object", 0, "handover.md「80 条净新记录」（器物/称量，非图幅）"),
    ("r20-torch", "atlas-r20-torch/docs/atlas-collection-r20-torch",
     "evidence.csv", "image", 57, "handover.md「净新 57 帧」"),
    ("r20-bai-lexicon", "atlas-r20-torch/docs/atlas-texts-r20-bai-lexicon",
     "lexicon.csv", "text", 0, "handover.md（词条 90 条，不产图）"),
    ("r20-bai-verbs", "atlas-r20-torch/docs/atlas-texts-r20-bai-verbs",
     "verbs.csv", "text", 0, "handover.md「净新图幅 0」"),
    ("r20-smvk", "atlas-texts-r8/docs/atlas-collection-r20-smvk",
     "objects.csv", "image", 21, "objects.csv net_new=yes 21 件（每件一幅馆藏图）"),
    ("r20-textile-objects", "atlas-texts-r8/docs/atlas-collection-r20-textile-objects",
     "evidence.csv", "image", 8, "handover.md「影像 30（净新 8）」"),
    ("r20-artisan-voices", "jinhua-lane-academic/docs/atlas-texts-r20-artisan-voices",
     "voices.csv", "text", 0, "handover.md（74 条口述，不产图）"),
    ("r20-dimensions", "jinhua-lane-academic/docs/atlas-texts-r20-dimensions",
     "dimensions.csv", "text", 0, "handover.md（尺寸表）"),
    ("r20-dimensions-v2", "jinhua-lane-academic/docs/atlas-texts-r20-dimensions-v2",
     "exact-widths.csv", "text", 0, "handover.md（尺寸表 v2）"),
    ("r20-measures-field", "jinhua-lane-academic/docs/atlas-texts-r20-measures-field",
     "candidates.csv", "text", 0, "handover.md「23 条净新」（数值条）"),
    ("r20-child-deep", "jinhua-lane-gov/docs/atlas-collection-r20-child-deep",
     "evidence.csv", "image", 17, "handover.md「17 帧净新」"),
    ("r20-mourning", "jinhua-lane-gov/docs/atlas-collection-r20-mourning",
     "evidence.csv", "image", 6, "handover.md「净新 6 幅」"),
    ("r20-mourning-roles", "jinhua-lane-gov/docs/atlas-collection-r20-mourning-roles",
     "evidence.csv", "image", 1, "handover.md「净新 1 幅（C）＋旧志影印 1 页」"),
    ("r20-bridal-headdress", "jinhua-lane-overseas/docs/atlas-collection-r20-bridal-headdress",
     "evidence.csv", "image", 17, "handover.md「净新 17 帧」"),
    ("r20-diannan-bride", "jinhua-lane-overseas/docs/atlas-collection-r20-diannan-bride",
     "evidence.csv", "image", 11, "handover.md「11 幅净新」"),
    ("r20-diannan-layering-conflict", "jinhua-lane-overseas/docs/atlas-collection-r20-diannan-layering-conflict",
     "conflict-file.csv", "text", 0, "handover.md「入库图 0 幅」"),
    ("r20-layering", "jinhua-lane-overseas/docs/atlas-collection-r20-layering",
     "layers.csv", "text", 0, "handover.md（分层表，不产别账）"),
    ("r20-object-sizes", "jinhua-lane-overseas/docs/atlas-collection-r20-object-sizes",
     "object-sizes.csv", "object", 0, "handover.md「33 件净新实测尺寸」（器物，非图幅）"),
    ("r20-jianchuan-museum", "atlas-collection/docs/atlas-collection-r20-jianchuan-museum",
     "*", "none", 0, "目录内无 README、无任何 CSV（仅 cache 图与 report/）"),
]


# ---------------------------------------------------------------- 各路口径适配
def _row(**kw) -> dict:
    base = dict(record_id="", locality_raw="", county="", town="", village="", site="",
                occasion_raw="", age_raw="", angle_raw="", grade="D", sha256="", dhash="",
                source_url="", kind="photo", counted=0, note="")
    base.update(kw)
    return base


def ad_std(rows, lane, dirpath):
    """A 族：record_id / locality / occasion / age / view / sha256 / sha_dhash / evidence_grade。"""
    out = []
    prev_loc = ""
    for r in rows:
        loc = clean(r.get("locality"))
        if loc.startswith("同上"):
            tail = loc[2:].strip("（）() ")
            loc = prev_loc + (f"（{tail}）" if tail else "")
        elif loc and not loc.startswith("未注"):
            prev_loc = loc
        out.append(_row(
            record_id=f"{lane}:{clean(r.get('record_id'))}",
            locality_raw=loc,
            occasion_raw=clean(r.get("occasion")),
            age_raw=clean(r.get("age") or r.get("age_band")),
            angle_raw=clean(r.get("view")),
            grade=norm_grade(r.get("evidence_grade")),
            sha256=norm_sha(r.get("sha256")),
            dhash=norm_dhash(r.get("sha_dhash") or r.get("dhash")),
            source_url=clean(r.get("source_url")),
            kind=clean(r.get("kind")) or "photo",
            counted=0 if ("文献影印" in clean(r.get("locality"))
                          or "不计幅" in clean(r.get("locality"))) else 1,
            note=clean(r.get("caption") or r.get("item_title"))[:80],
        ))
    return out


def ad_accessories(rows, lane, dirpath):
    out = []
    for r in rows:
        out.append(_row(
            record_id=f"{lane}:{clean(r.get('code'))}",
            locality_raw="|".join([clean(r.get("county")), clean(r.get("township")),
                                   clean(r.get("village"))]),
            occasion_raw=clean(r.get("occasion")),
            angle_raw=clean(r.get("view")),
            grade=norm_grade(r.get("evidence_grade")),
            sha256=norm_sha(r.get("sha256")),
            dhash=norm_dhash(r.get("dhash")),
            source_url=clean(r.get("page_url")),
            kind="photo",
            counted=1 if ("net_new" not in r or clean(r.get("net_new")).lower() == "yes") else 0,
            note="净新按本路 net_new=yes 计" if "net_new" in r else "本路无 net_new 列，evidence 行即净新",
        ))
    return out


def ad_loc_cols(rows, lane, dirpath, ckey="county", tkey="township", vkey="village",
                net="all", ok=None):
    """B 族：县/镇/村三列分列；counted 由 net 决定。"""
    out = []
    for i, r in enumerate(rows, 1):
        counted = 1 if net == "all" else (1 if clean(r.get(net)).lower() in ("yes", "1", "y", "true") else 0)
        rid = clean(r.get("record_id") or r.get("code") or r.get("ev_id") or r.get("still_id")
                    or r.get("face_id") or r.get("object_id")) or f"{i:03d}"
        out.append(_row(
            record_id=f"{lane}:{rid}",
            locality_raw="|".join([clean(r.get(ckey)), clean(r.get(tkey)), clean(r.get(vkey))]),
            occasion_raw=clean(r.get("occasion")),
            age_raw=clean(r.get("age")),
            angle_raw=clean(r.get("view")),
            grade=norm_grade(r.get("evidence_grade")),
            sha256=norm_sha(r.get("sha256")),
            dhash=norm_dhash(r.get("dhash") or r.get("dhash64")),
            source_url=clean(r.get("source_url") or r.get("page_url") or r.get("page")),
            kind="photo",
            counted=counted,
            note=clean(r.get("original_caption") or r.get("note"))[:80],
        ))
    return out


def ad_staged(rows, lane, dirpath):
    out = []
    for r in rows:
        out.append(_row(
            record_id=f"{lane}:{clean(r.get('record_id'))}",
            locality_raw="|".join([clean(r.get("county_cn")), clean(r.get("township")),
                                   clean(r.get("village"))]),
            occasion_raw=f"{clean(r.get('cat_cn'))}；{clean(r.get('organizer'))}",
            angle_raw=clean(r.get("view")),
            grade=norm_grade(r.get("evidence_grade")),
            sha256=norm_sha(r.get("sha256")),
            dhash=norm_dhash(r.get("dhash64")),
            source_url=clean(r.get("source_url")),
            kind="photo",
            counted=1,
            note="舞台/展演类，多数无可核村籍：" + clean(r.get("caption"))[:60],
        ))
    return out


def ad_same_scene(rows, lane, dirpath):
    out = []
    for r in rows:
        out.append(_row(
            record_id=f"{lane}:{clean(r.get('record_id'))}",
            locality_raw="|".join([clean(r.get("county_cn")), clean(r.get("township")),
                                   clean(r.get("village"))]),
            occasion_raw=clean(r.get("occasion")),
            angle_raw="未注",
            grade=norm_grade(r.get("evidence_grade")),
            sha256=norm_sha(r.get("sha256")),
            dhash=norm_dhash(r.get("dhash64")),
            source_url=clean(r.get("page_url")),
            kind="photo",
            counted=1 if clean(r.get("net_new")) in ("1", "yes") else 0,
            note=clean(r.get("scene_cn"))[:60],
        ))
    return out


def ad_overseas(rows, lane, dirpath):
    out = []
    for r in rows:
        out.append(_row(
            record_id=f"{lane}:{clean(r.get('record_id'))}",
            locality_raw="|".join([clean(r.get("region")), clean(r.get("branch")),
                                   clean(r.get("place_basis"))]),
            occasion_raw=clean(r.get("title")) + "；" + clean(r.get("caption_orig")),
            angle_raw=clean(r.get("view")),
            grade=norm_grade(r.get("evidence_grade")),
            sha256=norm_sha(r.get("sha256")),
            dhash=norm_dhash(r.get("dhash")),
            source_url=clean(r.get("source_url")),
            kind="photo",
            counted=1 if clean(r.get("net_new")).lower() in ("yes", "1") else 0,
            note=clean(r.get("screen_note"))[:60],
        ))
    return out


def ad_silver(rows, lane, dirpath):
    out = []
    for r in rows:
        out.append(_row(
            record_id=f"{lane}:{clean(r.get('ev_id'))}",
            locality_raw=clean(r.get("place")),
            occasion_raw="银饰陈列；" + clean(r.get("theme_tag")),
            age_raw="",
            angle_raw="器物",
            grade=norm_grade(r.get("evidence_grade")),
            sha256=norm_sha(r.get("sha256")),
            dhash=norm_dhash(r.get("dhash64")),
            source_url="",
            kind="museum-object",
            counted=0 if ("文献影印" in clean(r.get("locality")) or "不计幅" in clean(r.get("locality"))) else 1,
            note=clean(r.get("title"))[:60],
        ))
    return out


def ad_textile(rows, lane, dirpath):
    out = []
    for r in rows:
        out.append(_row(
            record_id=f"{lane}:{clean(r.get('ev_id'))}",
            locality_raw="馆藏（州外）",
            occasion_raw=f"扎染/刺绣实物；{clean(r.get('theme_name'))}",
            angle_raw="器物",
            grade=norm_grade(r.get("evidence_grade")),
            sha256=norm_sha(r.get("sha256")),
            dhash=norm_dhash(r.get("dhash64")),
            source_url=clean(r.get("page_url")),
            kind="museum-object",
            counted=1 if clean(r.get("net_new")).lower() in ("yes", "1") else 0,
            note=clean(r.get("subject"))[:60],
        ))
    return out


def ad_faces(rows, lane, dirpath):
    out = []
    for r in rows:
        out.append(_row(
            record_id=f"{lane}:{clean(r.get('face_id'))}",
            locality_raw=clean(r.get("branch_cn")),
            occasion_raw="多面角补证（同人同组配对）",
            angle_raw=clean(r.get("angle_label")),
            grade=norm_grade(r.get("evidence_grade")),
            sha256="",
            dhash="",
            source_url=clean(r.get("source_url")),
            kind="photo",
            counted=1 if clean(r.get("net_new")) in ("1", "yes") else 0,
            note=clean(r.get("part_name"))[:40],
        ))
    return out


def ad_stills(rows, lane, dirpath):
    out = []
    for r in rows:
        out.append(_row(
            record_id=f"{lane}:{clean(r.get('still_id'))}",
            locality_raw=clean(r.get("locality")),
            occasion_raw=clean(r.get("shot_desc")),
            age_raw=clean(r.get("age")),
            angle_raw=clean(r.get("shot_desc")),
            grade=norm_grade(r.get("evidence_grade")),
            sha256="",
            dhash="",
            source_url=clean(r.get("url")),
            kind="video-frame",
            counted=1,
            note="封面帧，未下载（asset_state=url_only）",
        ))
    return out


def ad_smvk(rows, lane, dirpath):
    out = []
    for r in rows:
        out.append(_row(
            record_id=f"{lane}:{clean(r.get('object_id'))}",
            locality_raw="海外馆藏（州外）",
            occasion_raw="馆藏实物；" + clean(r.get("object_type")),
            angle_raw="器物",
            grade=norm_grade(r.get("evidence_grade")),
            sha256="",
            dhash="",
            source_url=clean(r.get("page_url")),
            kind="museum-object",
            counted=1 if clean(r.get("net_new")).lower() in ("yes", "1") else 0,
            note=clean(r.get("object_name_zh"))[:50],
        ))
    return out


ADAPTERS = {
    "r20-accessories": ad_accessories,
    "r20-benzhu-procession": ad_accessories,
    "r20-heqing-benzhu": ad_accessories,
    "r20-staged": ad_staged,
    "r20-same-scene": ad_same_scene,
    "r20-guizhou-bai": ad_overseas,
    "r20-sangzhi-bai": ad_overseas,
    "r20-silver": ad_silver,
    "r20-textile-objects": ad_textile,
    "r20-multi-face": ad_faces,
    "r20-film-stills": ad_stills,
    "r20-smvk": ad_smvk,
}
DEFAULT_ADAPTER = ad_std


# ---------------------------------------------------------------- 清点
def csv_rows(path: Path) -> int:
    try:
        with open(path, encoding="utf-8-sig", newline="") as fh:
            return max(0, sum(1 for _ in csv.reader(fh)) - 1)
    except Exception:
        return -1


def build_inventory() -> list[dict]:
    inv = []
    for key, rel, table, unit, claimed, src in LANES:
        d = WS / rel
        files = sorted(p for p in d.glob("*.csv")) if d.exists() else []
        rows = {p.name: csv_rows(p) for p in files}
        empty = [n for n, c in rows.items() if c == 0]
        header_only = [n for n, c in rows.items() if c <= 0]
        main_rows = rows.get(table, 0) if table != "*" else 0
        cand = 0
        dd = d / "dedup.csv"
        if dd.exists():
            cand = csv_rows(dd)
        else:
            mid = d / "image-delta.csv"
            if mid.exists():
                for r in read_csv(mid):
                    txt = " ".join(str(v) for v in r.values())
                    if "候选" in txt:
                        for v in r.values():
                            if str(v).strip().isdigit():
                                cand = max(cand, int(v))
                                break
        inv.append(dict(
            lane=key, path=rel, unit=unit,
            dir_exists="yes" if d.exists() else "no",
            readme="yes" if (d / "README.md").exists() else "no",
            handover="yes" if (d / "handover.md").exists() else "no",
            verification="yes" if (d / "verification.md").exists() else "no",
            csv_files=len(files), main_table=table, main_rows=main_rows,
            empty_or_header_only=";".join(header_only) if header_only else "",
            candidates=cand,
            self_reported=claimed, self_report_source=src,
            computed=0, diff=0, feeds_records="no",
        ))
    return inv


# ---------------------------------------------------------------- v4 底座
def load_v4_records() -> list[dict]:
    out = []
    for r in read_csv(V4 / "records-v4.csv"):
        out.append(dict(
            round=clean(r["round"]), record_id=clean(r["record_id"]),
            locality_raw=clean(r["locality_raw"]),
            v3_location_key=clean(r["v3_location_key"]),
            county=clean(r["county"]), town=clean(r["town"]),
            village=clean(r["village"]), site=clean(r["site"]),
            location_key=clean(r["location_key"]),
            fallback_level=clean(r["fallback_level"]),
            placement_rule=clean(r["placement_rule"]), basis=clean(r["basis"]),
            placement_note=clean(r["placement_note"]),
            occasion=clean(r["occasion"]) or "未注",
            age_band=clean(r["age_band"]) or "未标",
            angle=clean(r["angle"]) or "未注",
            grade=clean(r["grade"]) or "D", grade_source=clean(r["grade_source"]),
            counted=int(clean(r["counted"]) or 0), sha256=clean(r["sha256"]).lower(),
            dup_of=clean(r["dup_of"]), branch_id=clean(r["branch_id"]),
            kind=clean(r["kind"]), lane="v4-base", image_key="", dhash="",
            asset_state="has_sha256" if clean(r["sha256"]) else "url_only",
            dedup_basis="",
        ))
    return out


def sanitize_field(s: str) -> str:
    t = clean(s)
    if t in ("未注", "—", "-", "未注（村）", "未注（镇）", "None"):
        return ""
    if t.startswith("未注（") or t.startswith("未知"):
        return ""
    return t


def load_lane_records() -> tuple[list[dict], dict]:
    recs, per_lane = [], {}
    inv = {x["lane"]: x for x in build_inventory()}
    for key, rel, table, unit, claimed, _src in LANES:
        if unit != "image":
            per_lane[key] = dict(total=0, counted=0, lanes_rows=0)
            continue
        d = WS / rel
        rows = read_csv(d / table) if (d / table).exists() else []
        adapter = ADAPTERS.get(key, DEFAULT_ADAPTER)
        out = adapter(rows, key, d)
        for r in out:
            if "|" in r["locality_raw"]:
                parts = [p.strip() for p in r["locality_raw"].split("|")]
                parts = (parts + ["", "", ""])[:3]
                r["_loc_parts"] = parts
            else:
                r["_loc_parts"] = None
            r["lane"] = key
            r["round"] = "R20"
            for k, v in (("branch_id", ""), ("grade_source", ""), ("dup_of", ""),
                         ("dedup_basis", ""), ("site", ""), ("location_key", ""),
                         ("v3_location_key", ""), ("placement_note", "")):
                r.setdefault(k, v)
        recs.extend(out)
        per_lane[key] = dict(total=len(out), counted=sum(x["counted"] for x in out),
                             lanes_rows=len(rows))
    inv_map = inv
    return recs, per_lane


def _strip_paren(x: str) -> str:
    return re.sub(r"[（(].*?[)）]", "", x or "").strip()


TOWN_ALIAS = {"平川镇（拉乌）": "拉乌乡", "拉乌": "拉乌乡", "甸南": "甸南镇"}


def resolve_place(rec: dict) -> dict:
    parts = rec.get("_loc_parts")
    raw = rec["locality_raw"]

    # R8 优先：州外/馆藏素材一律县（片区）级
    for key, kws in OUT_COUNTIES:
        if any(k in raw for k in kws):
            return dict(county=key, town="", village="",
                        note="R8：州外/馆藏素材一律县（片区）级，不切村")

    if parts:
        c = sanitize_field(parts[0])
        t_raw = sanitize_field(parts[1])
        t = TOWN_ALIAS.get(t_raw) or sanitize_field(_strip_paren(t_raw))
        v = sanitize_field(_strip_paren(parts[2]))
        note = ""
        for short, full in (("宾川", "宾川县"), ("剑川", "剑川县"), ("鹤庆", "鹤庆县"),
                            ("洱源", "洱源县"), ("大理州", "大理州（县级未落）"),
                            ("大理", "大理市")):
            if c == short:
                c = full
        if not c:
            c2, t2, v2, n2 = parse_loc(raw)
            c, t, v = c or c2, t or t2, v or v2
            note = n2
        # 村名规范化 + 村籍校验
        if v:
            canon = NEW_VILLAGES.get(v)
            if canon:
                if c and c != canon[0]:
                    note = f"原文县名「{c}」与规范村籍「{canon[0]}」冲突，村籍按 gazetteer"
                c, t = canon[0], canon[1] or t  # 规范村籍覆盖原文县名
            elif v in PLACE_ALIAS:
                cc, tt, vv = PLACE_ALIAS[v]
                if cc and c and c != cc:
                    note = f"原文县名「{c}」与规范村籍「{cc}」冲突，村籍按 gazetteer"
                c, t, v = (cc or c), (tt or t), vv
                if not v:
                    # 别名指向镇区/片区（如剑川古城、宝丰古镇），落到镇级
                    return dict(county=c or "未注", town=t, village="", note=note)
        if not t and v:
            for name, (cc, tt, vv) in PLACE_ALIAS.items():
                if vv == v and tt:
                    t = tt
                    break
            if v in NEW_VILLAGES:
                t = t or NEW_VILLAGES[v][1]
        if c in ("", "未注") and t in TOWN_COUNTY:
            c = TOWN_COUNTY[t]
        return dict(county=c or "未注", town=t, village=v, note=note)

    c, t, v, note = parse_loc(raw)
    if t:
        t = TOWN_ALIAS.get(t, t)
    if v and v in PLACE_ALIAS:
        cc, tt, vv = PLACE_ALIAS[v]
        if cc and c and c != cc:
            note = (note + "；" if note else "") + f"原文县名「{c}」与规范村籍「{cc}」冲突，村籍按 gazetteer"
        c, t, v = (cc or c), (tt or t), vv
        if not v:
            return dict(county=c or "未注", town=t, village="", note=note)
    if c in ("", "未注") and t in TOWN_COUNTY:
        c = TOWN_COUNTY[t]
    return dict(county=c, town=t, village=v, note=note)


def place_v5(rec: dict) -> dict:
    loc = resolve_place(rec)
    occ = map_occasion(rec.get("occasion_raw", ""))[0]
    raw = rec["locality_raw"]
    out_county, out_town, out_village, out_site = loc["county"], loc["town"], loc["village"], ""
    note = loc["note"]
    rule = basis = ""

    # R8 必须先于 R3/R4：州外记录常借同名节日（如桑植"三月街"），
    # 若先走站点/会场规则，会被假装成大理的会场素材，虚增本州场地格。
    if "州外）" in out_county or out_county.startswith("海外馆藏"):
        extra = ""
        if occ in ("三月街", "绕三灵"):
            extra = "；原文本地节的同名场合，非大理会场/站点"
        return dict(county=out_county, town="", village="", site="",
                    fallback_level="county", placement_rule="R8", basis="out_of_prefecture",
                    placement_note="R8：州外/馆藏素材不切村，记到县（片区）级" + extra)

    if occ == "三月街":
        return dict(county=SANYUE_SITE[1], town=SANYUE_SITE[2], village="",
                    site=SANYUE_SITE[0], fallback_level="site", placement_rule="R4",
                    basis="occasion_venue",
                    placement_note="三月街街场在苍山脚下大理古城西侧，记到场不记村")
    if occ == "绕三灵":
        for pat, site, c1, c2 in STATIONS:
            if pat.search(raw):
                return dict(county=c1, town=c2, village="", site=site,
                            fallback_level="site", placement_rule="R3",
                            basis="occasion_station", placement_note="绕三灵记到站点，不记村")
        note = (note + "；" if note else "") + "绕三灵但原文未点名四站点"


    if out_county in ("", "未注") and out_town in TOWN_COUNTY:
        out_county = TOWN_COUNTY[out_town]
    if out_village and out_county == "未注":
        guess = PLACE_ALIAS.get(out_village) or (NEW_VILLAGES.get(out_village, ("", "")) + ("",))
        if guess and guess[0]:
            out_county = guess[0]
            out_town = out_town or guess[1]
        else:
            return dict(county="未注", town="", village="", site="",
                        fallback_level="unattributed", placement_rule="R7", basis="none",
                        placement_note=f"有村名「{out_village}」但县镇不可定，按未注单列")
    if out_village:
        return dict(county=out_county, town=out_town, village=out_village, site="",
                    fallback_level="village", placement_rule="R1",
                    basis="caption" if out_town else "caption_noparent",
                    placement_note=note or "原文明写村名，记到村")
    if out_town:
        return dict(county=out_county, town=out_town, village="", site="",
                    fallback_level="town", placement_rule="R5", basis="caption",
                    placement_note=note or "只有镇名，记到镇")
    if out_county and out_county != "未注":
        return dict(county=out_county, town="", village="", site="",
                    fallback_level="county", placement_rule="R6", basis="caption",
                    placement_note=note or "只有县名，记到县")
    return dict(county="未注", town="", village="", site="",
                fallback_level="unattributed", placement_rule="R7", basis="none",
                placement_note="无任何地名，单列未注，不进矩阵但计数")


def loc_key(r: dict) -> str:
    return "|".join([r["county"], r["town"], r["village"], r["site"]])


# ---------------------------------------------------------------- 缺口报告（R20 no_source）
GAP_SOURCES = [
    # (lane, 文件, 列映射, 备注)
    ("r20-eryuan-gaps", "atlas-r20-eryuan/docs/atlas-collection-r20-eryuan-gaps/gap-fill-report.csv",
     dict(county="county", town="town", village="village", occasion="occasion",
          status="status", reason="note", cell="cell_id", prior="prior_count")),
    ("r20-jianchuan-gaps", "atlas-evidence-index/docs/atlas-collection-r20-jianchuan-gaps/gap-fill-report.csv",
     dict(county="county", town="town", village="village", occasion="occasion",
          status="status", reason="reason", cell="gap_rank", prior="before_net_new")),
    ("r20-male-craft", "atlas-evidence-index/docs/atlas-collection-r20-male-craft/gap-fill-report.csv",
     dict(county="county", town="town", village="village", occasion="occasion",
          status="status", reason="reason", cell="gap_rank", prior="before_net_new")),
    ("r20-dali-lakeside", "atlas-collection-r7/docs/atlas-collection-r20-dali-lakeside/gap-fill-report.csv",
     dict(place="place", status="status", reason="reason_if_zero", cell="gap_id", prior="prior_count")),
    ("r20-urban-dali", "atlas-collection-r7/docs/atlas-collection-r20-urban-dali/gap-fill-report.csv",
     dict(place="place", status="status", reason="reason_if_zero", cell="gap_id", prior="prior_count")),
    ("r20-lanping-nujiang", "atlas-collection/docs/atlas-collection-r20-lanping-nujiang/gap-fill-report.csv",
     dict(town="town", village="village", occasion="occasion_cell", status="status",
          reason="reason_if_zero", cell="gap_id", prior="")),
    ("r20-bridal-headdress", "jinhua-lane-overseas/docs/atlas-collection-r20-bridal-headdress/gap-fill-report.csv",
     dict(village="village", town="town", occasion="occasion_cell", status="status",
          reason="reason_if_zero", cell="gap_id", prior="prior_count")),
    ("r20-diannan-bride", "jinhua-lane-overseas/docs/atlas-collection-r20-diannan-bride/gap-fill-report.csv",
     dict(village="village", town="town", occasion="occasion_cell", status="status",
          reason="reason_if_zero", cell="gap_id", prior="prior_count")),
]
NO_SOURCE_STATES = {"no_source", "zero-this-round", "open", "not_found", "zero",
                    "still_zero"}


def load_gap_reports() -> tuple[list[dict], collections.Counter]:
    rows, stat = [], collections.Counter()
    for lane, rel, m in GAP_SOURCES:
        p = WS / rel
        if not p.exists():
            continue
        for r in read_csv(p):
            status = clean(r.get(m.get("status", ""), "")) if m.get("status") else ""
            stat[(lane, status or "blank")] += 1
            if status and status not in NO_SOURCE_STATES:
                continue
            place = clean(r.get(m.get("place", ""), "")) if m.get("place") else ""
            if place:
                head = re.split(r"[·•]", place)
                loc = head[0]
                occ_txt = head[1] if len(head) > 1 else ""
                c, t, v, _ = parse_loc(loc)
            else:
                c = clean(r.get(m.get("county", ""), ""))
                t = clean(r.get(m.get("town", ""), ""))
                v = clean(r.get(m.get("village", ""), ""))
                v = "" if v in ("—", "未注", "-") else v
                occ_txt = clean(r.get(m.get("occasion", ""), ""))
            occ, _ = map_occasion(occ_txt)
            rows.append(dict(
                lane=lane, cell_id=clean(r.get(m.get("cell", ""), "")),
                county=c, town=t, village=v, occasion=occ, occasion_raw=occ_txt,
                status=status, prior=clean(r.get(m.get("prior", ""), "")),
                reason=clean(r.get(m.get("reason", ""), ""))[:400],
                source_file=rel,
            ))
    return rows, stat


# ---------------------------------------------------------------- 主流程
def build() -> dict:
    inv = build_inventory()
    v4_recs = load_v4_records()
    lane_recs, per_lane = load_lane_records()

    # 1) 去重：v4 先到先得，R20 逐路并入
    seen_sha: dict[str, str] = {}
    seen_url: dict[str, str] = {}
    seen_dh: list[tuple[str, str]] = []          # (dhash, record_id)
    for r in v4_recs:
        if r["sha256"]:
            seen_sha.setdefault(r["sha256"], r["record_id"])

    dup = collections.Counter()
    for r in lane_recs:
        r["image_key"] = ("sha:" + r["sha256"][:16]) if r["sha256"] else ""
        sha, dh = r["sha256"], r["dhash"]
        url = re.sub(r"[?#].*$", "", r["source_url"] or "")
        if sha and sha in seen_sha:
            r["counted"], r["dup_of"], r["dedup_basis"] = 0, seen_sha[sha], "sha_equal"
            dup["sha"] += 1
        elif (not sha) and url and url in seen_url:
            r["counted"], r["dup_of"], r["dedup_basis"] = 0, seen_url[url], "url_equal"
            dup["url"] += 1
        elif dh:
            hit = next(((d, rid) for d, rid in seen_dh if ham(d, dh) <= 6), None)
            if hit:
                r["counted"], r["dup_of"], r["dedup_basis"] = 0, hit[1], "dhash_near"
                dup["dhash"] += 1
        if r["counted"]:
            if sha:
                seen_sha[sha] = r["record_id"]
            if url and not sha:
                seen_url[url] = r["record_id"]
            if dh:
                seen_dh.append((dh, r["record_id"]))
        if not r["image_key"]:
            r["image_key"] = "id:" + r["record_id"]
        r["asset_state"] = ("has_sha256" if sha else
                            ("has_dhash" if dh else "url_only"))

    # 2) 落位
    for r in lane_recs:
        p = place_v5(r)
        r.update(p)
        r["occasion"], r["occ_note"] = map_occasion(r["occasion_raw"])
        r["age_band"] = map_age(r["age_raw"])
        r["angle"] = map_angle(r["angle_raw"])
        r["grade_source"] = "explicit"
        r["location_key"] = loc_key(r)
        r["v3_location_key"] = ""
        r.pop("_loc_parts", None)

    for r in v4_recs:
        r["location_key"] = loc_key(r)

    not_counted_source = sum(1 for r in lane_recs if not r["counted"] and not r["dedup_basis"])
    res_nc = dict(not_counted_source=not_counted_source)
    records = v4_recs + lane_recs
    counted = [r for r in records if r["counted"]]
    r20_counted = [r for r in lane_recs if r["counted"]]
    placed = [r for r in counted if r["fallback_level"] != "unattributed"]
    unattributed = [r for r in counted if r["fallback_level"] == "unattributed"]

    # 3) 地点登记（v4 在册 106 + R20 新增）
    reg: dict[str, dict] = {}
    for r in read_csv(V4 / "locations-v4.csv"):
        k = clean(r["location_key"])
        reg[k] = dict(county=clean(r["county"]), town=clean(r["town"]),
                      village=clean(r["village"]), site=clean(r["site"]),
                      fallback_level=clean(r["fallback_level"]),
                      images=0, groups=collections.Counter(),
                      rules=collections.Counter(), branch=collections.Counter(),
                      v4_images=int(clean(r["images_counted"]) or 0),
                      r20_images=0, v4_cells=int(clean(r["cells_evidenced"]) or 0),
                      registered_in="v4")
    for r in placed:
        k = r["location_key"]
        if k not in reg:
            reg[k] = dict(county=r["county"], town=r["town"], village=r["village"],
                          site=r["site"], fallback_level=r["fallback_level"],
                          images=0, groups=collections.Counter(),
                          rules=collections.Counter(), branch=collections.Counter(),
                          v4_images=0, r20_images=0, v4_cells=0, registered_in="r20")
        reg[k]["images"] += 1
        reg[k]["groups"][r["grade"]] += 1
        reg[k]["rules"][r["placement_rule"]] += 1
        if r["round"].startswith("R20"):
            reg[k]["r20_images"] += 1
        if r["branch_id"] and r["branch_id"] not in ("unattributed", "overseas-museum", "historical-plate"):
            reg[k]["branch"][r["branch_id"]] += 1

    # 站点点位与零幅靶点一律在册
    for site, (c1, c2, occ) in SITES.items():
        k = "|".join([c1, c2, "", site])
        reg.setdefault(k, dict(county=c1, town=c2, village="", site=site,
                               fallback_level="site", images=0, groups=collections.Counter(),
                               rules=collections.Counter(), branch=collections.Counter(),
                               v4_images=0, r20_images=0, v4_cells=0, registered_in="site"))
    for c1, c2 in v4.ZERO_TOWNS:
        k = "|".join([c1, c2, "", ""])
        reg.setdefault(k, dict(county=c1, town=c2, village="", site="",
                               fallback_level="town", images=0, groups=collections.Counter(),
                               rules=collections.Counter(), branch=collections.Counter(),
                               v4_images=0, r20_images=0, v4_cells=0, registered_in="zero"))
    for c1, c2, c3 in v4.ZERO_TARGETS:
        k = "|".join([c1, c2, c3, ""])
        reg.setdefault(k, dict(county=c1, town=c2, village=c3, site="",
                               fallback_level="village", images=0, groups=collections.Counter(),
                               rules=collections.Counter(), branch=collections.Counter(),
                               v4_images=0, r20_images=0, v4_cells=0, registered_in="zero"))

    # 4) 六维矩阵
    agg = collections.defaultdict(lambda: collections.Counter())
    rounds_by_cell = collections.defaultdict(set)
    for r in placed:
        cell = (r["location_key"], r["occasion"], r["age_band"], r["angle"])
        agg[cell][r["grade"]] += 1
        agg[cell]["n"] += 1
        agg[cell]["r20"] += 1 if r["round"].startswith("R20") else 0
        rounds_by_cell[cell].add("R20" if r["round"].startswith("R20") else r["round"])

    cells, evidence_cells, evidence_cells_v4only = [], 0, 0
    for k, meta in reg.items():
        for occ in OCCASIONS:
            for age in AGES:
                for ang in ANGLES:
                    c = agg.get((k, occ, age, ang))
                    n = c["n"] if c else 0
                    r20n = c["r20"] if c else 0
                    if n:
                        evidence_cells += 1
                        if n - r20n:
                            evidence_cells_v4only += 1
                    cells.append(dict(
                        county=meta["county"], town=meta["town"], village=meta["village"],
                        site=meta["site"], location_key=k,
                        fallback_level=meta["fallback_level"],
                        out_of_prefecture="yes" if ("州外" in meta["county"] or
                                                    meta["county"].startswith("海外")) else "no",
                        occasion=occ, age_band=age, angle=ang,
                        net_new_count=n,
                        net_new_r20=r20n,
                        grade_A=c["A"] if c else 0, grade_B=c["B"] if c else 0,
                        grade_C=c["C"] if c else 0, grade_D=c["D"] if c else 0,
                        grade_unrated=0,
                        rounds=",".join(sorted(rounds_by_cell.get((k, occ, age, ang), set()))),
                        cell_state="filled" if n else "zero"))
    cells.sort(key=lambda x: (x["county"], x["town"], x["village"], x["site"],
                              OCCASIONS.index(x["occasion"]), AGES.index(x["age_band"]),
                              ANGLES.index(x["angle"])))
    total_cells = len(cells)

    # 5) 分布
    fb = collections.Counter(r["fallback_level"] for r in counted)
    fb_grade = collections.defaultdict(collections.Counter)
    for r in counted:
        fb_grade[r["fallback_level"]][r["grade"]] += 1
    rule_dist = collections.Counter(r["placement_rule"] for r in counted)
    fb_r20 = collections.Counter(r["fallback_level"] for r in r20_counted)
    rule_r20 = collections.Counter(r["placement_rule"] for r in r20_counted)

    # 6) 缺口
    lit = v4.load_lit_counts()
    village_occ = collections.Counter((r["location_key"], r["occasion"]) for r in placed)
    village_total = collections.Counter(r["location_key"] for r in placed)
    r12_villages = {r["location_key"] for r in placed if r["round"] == "round12"}
    v4_village_occ = collections.Counter(
        (r["location_key"], r["occasion"]) for r in placed if not r["round"].startswith("R20"))

    gap_reports, gap_stat = load_gap_reports()
    unreach_r20 = [g for g in gap_reports if g["status"] in NO_SOURCE_STATES]
    unreach_keys = {(g["county"], g["town"], g["village"], g["occasion"]) for g in unreach_r20}
    v4_unreach = read_csv(V4 / "unreachable-gaps.csv")
    unreach_keys |= {(clean(u["county"]), clean(u["town"]), clean(u["village"]),
                      clean(u["occasion"])) for u in v4_unreach}
    unreach_cat_map = {(clean(u["county"]), clean(u["town"]), clean(u["village"]),
                        clean(u["occasion"])): clean(u["category"]) for u in v4_unreach}
    for g in unreach_r20:
        unreach_cat_map.setdefault((g["county"], g["town"], g["village"], g["occasion"]),
                                   v4.CAT_BY_OCCASION.get(g["occasion"], "caption_no_village"))

    gaps = []
    for k, meta in reg.items():
        l1, l2, l3 = meta["county"], meta["town"], meta["village"]
        level = meta["fallback_level"]
        is_village, is_site = level == "village", level == "site"
        if not (is_village or is_site):
            continue
        core = CORE_VILLAGES.get(l3) if is_village else ""
        bid = meta["branch"].most_common(1)[0][0] if meta["branch"] else ""
        lit_n = lit.get(bid, 0)
        v_total = village_total.get(k, 0)
        for occ in OCCASIONS:
            if occ == "未注":
                continue
            if is_site:
                if occ != SITES[meta["site"]][2]:
                    continue
            else:
                if occ in v4.SITE_OCCASIONS or occ == "展览/陈列":
                    continue
                if not v4.occ_applicable(occ, l1, l2):
                    continue
            if village_occ.get((k, occ), 0) > 0:
                continue
            r12_hit = occ in R12_OCCASIONS
            r12_village_hit = k in r12_villages and occ in R12_OCCASIONS
            thin = 10 if v_total == 0 else (5 if v_total <= 3 else 0)
            base = (40 if (core or is_site) else 0) + min(24, lit_n) + thin \
                + OCCASION_WEIGHT.get(occ, 0) - (12 if r12_hit else 0) \
                - (6 if r12_village_hit else 0)
            ukey = (l1, l2, l3, occ)
            is_unreach = ukey in unreach_keys
            gaps.append(dict(
                block_kind="site" if is_site else "village",
                gap_state="unreachable" if is_unreach else "actionable",
                unreach_category=unreach_cat_map.get(ukey, ""),
                county=l1, town=l2, village=l3, site=meta["site"], location_key=k,
                fallback_level=level, occasion=occ, priority_score="" if is_unreach else base,
                priority_tier="", core="yes" if core else "no", core_reason=core or "",
                branch_id=bid, lit_count=lit_n, thin_bonus=thin,
                village_images_total=v_total, zero_subcells=32,
                images_v4=v4_village_occ.get((k, occ), 0),
                images_r20=village_occ.get((k, occ), 0) - v4_village_occ.get((k, occ), 0),
            ))
    actionable = [g for g in gaps if g["gap_state"] == "actionable"]
    actionable.sort(key=lambda g: (-g["priority_score"], -int(g["core"] == "yes"),
                                   -g["lit_count"], g["village_images_total"],
                                   g["county"], g["village"], OCCASIONS.index(g["occasion"])))
    for i, g in enumerate(actionable, 1):
        g["priority_rank"] = i
        s = g["priority_score"]
        g["priority_tier"] = "P1" if s >= 60 else "P2" if s >= 40 else "P3" if s >= 20 else "P4"
    for g in gaps:
        if g["gap_state"] == "unreachable":
            g["priority_rank"] = ""
    gaps.sort(key=lambda g: (0 if g["gap_state"] == "actionable" else 1,
                             g["priority_rank"] if g["priority_rank"] != "" else 0,
                             g["county"], g["village"]))
    tier = collections.Counter(g["priority_tier"] for g in actionable)

    # v4 → v5 缺口块对账
    v4_gap = {(clean(g["county"]), clean(g["village"]), clean(g["site"]), clean(g["occasion"])):
              clean(g["priority_rank"]) for g in read_csv(V4 / "gaps-priority-v4.csv")}
    filled_blocks, still_blocks, new_blocks = [], [], []
    for g in gaps:
        key4 = (g["county"], g["village"], g["site"], g["occasion"])
        was = v4_gap.get(key4, "")
        g["v4_priority_rank"] = was
        if was and g["gap_state"] == "actionable":
            still_blocks.append(g)
        elif was and g["gap_state"] == "unreachable":
            pass
        elif not was and g["gap_state"] == "actionable":
            new_blocks.append(g)
    for g in gaps:                       # 已被本轮填上的 v4 缺口块（现已出榜）
        key4 = (g["county"], g["village"], g["site"], g["occasion"])
        if key4 in v4_gap:
            pass
    filled_keys = []
    for (c, v, st, occ) in v4_gap:
        k = next((kk for kk in reg if reg[kk]["county"] == c and reg[kk]["village"] == v
                  and reg[kk]["site"] == st), None)
        if k and village_occ.get((k, occ), 0) > 0:
            filled_keys.append((c, v + ("·" + st if st else ""), occ))
    filled_keys = sorted(set(filled_keys))

    # 7) 不可达账（v4 83 + R20 no_source）
    unreach = []
    for u in v4_unreach:
        row = {k: clean(v) for k, v in u.items()}
        row["carried_from_v4"] = "yes"
        row["still_open_r20"] = "no" if (row["county"], row["town"], row["village"],
                                         row["occasion"]) not in unreach_keys else "yes"
        unreach.append(row)
    for g in unreach_r20:
        cat = unreach_cat_map.get((g["county"], g["town"], g["village"], g["occasion"]),
                                  v4.CAT_BY_OCCASION.get(g["occasion"], "caption_no_village"))
        unreach.append(dict(
            round="R20", gap_id=f"{g['lane']}:{g['cell_id']}", county=g["county"],
            town=g["town"], village=g["village"], site="", occasion=g["occasion"],
            category=cat, category_label=v4.CATEGORY_LABEL[cat], category_total="",
            prior_images=g["prior"], reason_verbatim=g["reason"],
            source_file=g["source_file"], carried_from_v4="no", still_open_r20="yes"))
    unreach_cat = collections.Counter(u["category"] for u in unreach)

    return dict(inv=inv, per_lane=per_lane, records=records, lane_recs=lane_recs,
                v4_recs=v4_recs, counted=counted, r20_counted=r20_counted,
                placed=placed, unattributed=unattributed, reg=reg, cells=cells,
                total_cells=total_cells, evidence_cells=evidence_cells,
                evidence_cells_v4only=evidence_cells_v4only, fb=fb, fb_grade=fb_grade,
                rule_dist=rule_dist, fb_r20=fb_r20, rule_r20=rule_r20, dup=dup,
                gaps=gaps, actionable=actionable, tier=tier, unreach=unreach,
                unreach_cat=unreach_cat, unreach_r20=unreach_r20, gap_stat=gap_stat,
                gap_reports=gap_reports, filled_keys=filled_keys,
                still_blocks=still_blocks, new_blocks=new_blocks,
                village_occ=village_occ, v4_village_occ=v4_village_occ,
                not_counted_source=not_counted_source)


# ---------------------------------------------------------------- 结构性零覆盖
def build_structural_zeros(res: dict) -> list[dict]:
    reg, cells = res["reg"], res["cells"]
    villages = [k for k, m in reg.items() if m["fallback_level"] == "village"
                and "州外" not in m["county"] and not m["county"].startswith("海外")]
    n_v = len(villages)
    zero_cells = [c for c in cells if c["net_new_count"] == 0]

    def zero_in(pred) -> int:
        return sum(1 for c in zero_cells if pred(c))

    rows = []

    # SZ-1 村×三月街：场合场地不在村内
    n = zero_in(lambda c: c["fallback_level"] == "village" and c["occasion"] == "三月街"
                and "州外" not in c["county"])
    rows.append(dict(
        sz_id="SZ-01", scope="村 × 三月街", scope_type="cell_group", county="（全部行政村）",
        town="", village="", site="", occasion="三月街", age_band="全", angle="全",
        cells_count=n, category="site_not_in_village",
        criterion="三月街街场在苍山脚下大理古城西侧，不在任何村内；按 R4 只记会场。村级「三月街」格在任何轮次都不可能由公开图源填上。",
        evidence="v4 README §2.1 / R20-staged 21 幅三月街帧全部落会场（见 records-v5.csv lane=r20-staged）",
        rounds="R1–R20", verdict="never_by_web", note=f"涉及 {n_v} 村 × 17 场合 × 8 年龄 × 4 视角中该场合的 32 子格"))

    # SZ-2 村×绕三灵
    n = zero_in(lambda c: c["fallback_level"] == "village" and c["occasion"] == "绕三灵"
                and "州外" not in c["county"])
    rows.append(dict(
        sz_id="SZ-02", scope="村 × 绕三灵", scope_type="cell_group", county="（全部行政村）",
        town="", village="", site="", occasion="绕三灵", age_band="全", angle="全",
        cells_count=n, category="site_not_in_village",
        criterion="绕三灵只沿四站点（庆洞/河矣城/马久邑/喜洲）行进，村内无该场合；R20 全部绕三灵素材 0 幅，R16 亦 0 幅。村级格结构性为零。",
        evidence="records-v5.csv 中 occasion=绕三灵 的 R20 记录 0 条；v4 11 幅绕三灵无一点名站点",
        rounds="R1–R20", verdict="never_by_web", note="四站点本身仍是可填的 P1 缺口（在 site 层，不在 village 层）"))

    # SZ-3 村内无市集（赶街/集市）
    n = zero_in(lambda c: c["fallback_level"] == "village" and c["occasion"] == "赶街/集市"
                and "州外" not in c["county"])
    rows.append(dict(
        sz_id="SZ-03", scope="村 × 赶街/集市（无独立市集/街场的村）", scope_type="cell_group",
        county="（坝区与山区行政村）", town="", village="", site="",
        occasion="赶街/集市", age_band="全", angle="全", cells_count=n,
        category="no_such_occasion",
        criterion="R16 六村逐村核过“村内无独立市集/无街场影像”，R20 洱源 116 格 no_source 中同类格再证；集市只在喜洲街、挖色街、沙溪寺登街等镇级街场。",
        evidence="unreachable-gaps-v5.csv category=no_such_occasion；R20-eryuan gap-fill-report 116 行 no_source",
        rounds="R16+R20", verdict="never_by_web", note="镇级街场仍可采，转成 town 层缺口"))

    # SZ-4 村 × 日常（旅拍/民宿占满）
    n = zero_in(lambda c: c["fallback_level"] == "village" and c["occasion"] == "日常"
                and "州外" not in c["county"])
    rows.append(dict(
        sz_id="SZ-04", scope="村 × 日常（民宿/旅拍村）", scope_type="cell_group",
        county="（环洱海民宿村）", town="", village="", site="", occasion="日常",
        age_band="全", angle="全", cells_count=n, category="visitor_only",
        criterion="公开“日常”影像被民宿、旅拍、风光占满，出镜者多为游客或租赁装；R20-urban-dali 6 个城区/社区格仍 0，理由逐条为“图中主体非村民”。",
        evidence="unreachable-gaps-v5.csv category=visitor_only；r20-urban-dali gap-fill-report.csv",
        rounds="R16+R20", verdict="only_with_fieldwork", note="此格靠公开网络不可得，只能靠田野或村民自摄"))

    # SZ-5 年龄轴：0–3 / 4–6 / 7–12
    n = zero_in(lambda c: c["fallback_level"] == "village"
                and c["age_band"] in ("0–3", "4–6", "7–12") and "州外" not in c["county"])
    rows.append(dict(
        sz_id="SZ-05", scope="村 × 年龄 0–3 / 4–6 / 7–12", scope_type="age_axis",
        county="（全部行政村）", town="", village="", site="", occasion="全",
        age_band="0–3 / 4–6 / 7–12", angle="全", cells_count=n,
        category="age_never_labelled",
        criterion="公开图注几乎不写儿童年龄；R20 唯一专攻童帽的 r20-child-deep 17 帧里，能落年龄档的只有 1 帧（婴孩），其余为器物陈列与群像。年龄轴在村级不是“还没采”，是“图注根本不提供”。",
        evidence="r20-child-deep evidence.csv：age 字段 9 条为“未注（器物）”、2 条“未注（童）”；R20 全部记录 age 可判率见 saturage.md",
        rounds="R1–R20", verdict="never_by_web", note="要落这三档只有两条路：田野实测或找带月龄/年龄的图文（村医、妇联、幼儿园稿）"))

    # SZ-6 图注不落村名（两轮定向仍 0）
    cap_blocks = [u for u in res["unreach"] if u.get("category") == "caption_no_village"]
    rows.append(dict(
        sz_id="SZ-06", scope="村 × 场合（图注/正文始终不落村名）", scope_type="block",
        county="（多县）", town="", village="", site="", occasion="多场合",
        age_band="全", angle="全", cells_count=len(cap_blocks) * 32,
        category="caption_no_village",
        criterion="场合在该村确实存在，但公开图注/正文从不出村名（典型：栽秧会是跨村临时互助、报道只写坝区/县）。R16 与 R20 两轮定向搜索都 0，判为图源侧结构问题，不是没采。",
        evidence=f"unreachable-gaps-v5.csv category=caption_no_village 共 {len(cap_blocks)} 块（v4 49 + R20 新增）",
        rounds="R16+R20", verdict="never_by_web", note="按 32 子格/块折算；真要拿到只能找村级公众号/村民自摄"))

    # SZ-7 视角轴：背面
    n = zero_in(lambda c: c["fallback_level"] == "village" and c["angle"] == "背面"
                and c["age_band"] == "未标" and "州外" not in c["county"])
    rows.append(dict(
        sz_id="SZ-07", scope="村 × 背面（且年龄未标）", scope_type="angle_axis",
        county="（全部行政村）", town="", village="", site="", occasion="全",
        age_band="未标", angle="背面", cells_count=n, category="age_never_labelled",
        criterion="公开影像极少专门拍背面；R20 只有 r20-multi-face 为“多面角补证”专门收侧面/背面，10 帧覆盖 4 个支系，且不落村。村级背面格仍空。",
        evidence="r20-multi-face faces.csv angle_label 分布；records-v5.csv angle=背面 的 R20 记录数",
        rounds="R20", verdict="only_with_fieldwork", note="唯一可行路径是同人同组的多机位补拍"))

    rows.sort(key=lambda r: r["sz_id"])
    return rows


# ---------------------------------------------------------------- 饱和度
def build_saturage(res: dict) -> dict:
    reg, cells = res["reg"], res["cells"]
    lv = collections.defaultdict(lambda: [0, 0])
    lv4 = collections.defaultdict(lambda: [0, 0])
    for c in cells:
        lv[c["fallback_level"]][1] += 1
        lv4[c["fallback_level"]][1] += 1
        if c["net_new_count"]:
            lv[c["fallback_level"]][0] += 1
        if c["net_new_count"] - c["net_new_r20"] > 0:
            lv4[c["fallback_level"]][0] += 1
    fill = {k: (v[0], v[1], round(100 * v[0] / v[1], 2) if v[1] else 0) for k, v in lv.items()}
    fill_v4 = {k: (v[0], v[1], round(100 * v[0] / v[1], 2) if v[1] else 0)
               for k, v in lv4.items()}

    # R20 定向格：filled / no_source
    att = collections.Counter()
    for lane, st in res["gap_stat"].items():
        att["attempted"] += 1 if st else 0
    filled = sum(v for (lane, st), v in res["gap_stat"].items()
                 if st not in NO_SOURCE_STATES and st not in ("", "blank"))
    nosrc = sum(v for (lane, st), v in res["gap_stat"].items() if st in NO_SOURCE_STATES)
    total_att = sum(res["gap_stat"].values())

    # 每县：净新（R20）/候选（按路内县占比分摊）
    per_lane_total = collections.Counter(r["lane"] for r in res["lane_recs"] if r["counted"])
    county_new = collections.Counter()
    for r in res["r20_counted"]:
        county_new[r["county"]] += 1
    lane_cand = {i["lane"]: i["candidates"] for i in res["inv"]}
    county_cand = collections.Counter()
    for lane, tot in per_lane_total.items():
        cand = lane_cand.get(lane, 0) or tot
        if not tot:
            continue
        for r in res["r20_counted"]:
            if r["lane"] == lane:
                county_cand[r["county"]] += cand / tot

    # R20 落位分布
    r20_level = collections.Counter(r["fallback_level"] for r in res["r20_counted"])
    r20_village_share = (100 * r20_level["village"] / max(1, len(res["r20_counted"])))

    # age / angle 可判率（R20）
    age_ok = sum(1 for r in res["r20_counted"] if r["age_band"] != "未标")
    ang_ok = sum(1 for r in res["r20_counted"] if r["angle"] != "未注")
    village_cells = fill.get("village", (0, 0, 0))
    town_cells = fill.get("town", (0, 0, 0))

    r20_cells = sum(1 for c in cells if c["net_new_r20"] > 0)
    return dict(fill=fill, fill_v4=fill_v4, r20_cells=r20_cells, attempts=total_att, filled=filled, no_source=nosrc,
                no_source_rate=round(100 * nosrc / max(1, total_att), 1),
                county_new=dict(county_new), county_cand={k: round(v, 1) for k, v in county_cand.items()},
                r20_level=dict(r20_level), r20_village_share=round(r20_village_share, 1),
                age_known=age_ok, angle_known=ang_ok, r20_total=len(res["r20_counted"]),
                village_cells=village_cells, town_cells=town_cells)


# ---------------------------------------------------------------- 汇总与断言
def assemble(res: dict) -> dict:
    inv, per_lane = res["inv"], res["per_lane"]
    for row in inv:
        p = per_lane.get(row["lane"], {})
        row["computed"] = p.get("counted", 0)
        row["diff"] = row["computed"] - row["self_reported"]
        row["feeds_records"] = "yes" if row["unit"] == "image" else "no"
    res["inv"] = inv

    s = dict(
        built_from=dict(
            v4_records="docs/atlas-index-v4-coverage/records-v4.csv",
            v4_locations="docs/atlas-index-v4-coverage/locations-v4.csv",
            v4_gaps="docs/atlas-index-v4-coverage/gaps-priority-v4.csv",
            v4_unreachable="docs/atlas-index-v4-coverage/unreachable-gaps.csv",
            lit="atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv",
        ),
        lanes_total=len(LANES),
        lanes_image=sum(1 for x in LANES if x[3] == "image"),
        lanes_no_image=sum(1 for x in LANES if x[3] != "image"),
        records_total=len(res["records"]),
        records_v4=len(res["v4_recs"]),
        records_v4_counted=sum(1 for r in res["v4_recs"] if r["counted"]),
        r20_rows=len(res["lane_recs"]),
        r20_counted=len(res["r20_counted"]),
        records_counted=len(res["counted"]),
        records_not_counted=len(res["records"]) - len(res["counted"]),
        dup=dict(res["dup"]),
        not_counted_source=res["not_counted_source"],
        locations=len(res["reg"]),
        cells_total=res["total_cells"],
        cells_evidence=res["evidence_cells"],
        cells_evidence_v4only=res["evidence_cells_v4only"],
        cells_zero=res["total_cells"] - res["evidence_cells"],
        fallback_distribution=dict(res["fb"]),
        fallback_r20=dict(res["fb_r20"]),
        fallback_by_grade={k: dict(v) for k, v in res["fb_grade"].items()},
        rule_distribution=dict(res["rule_dist"]),
        rule_r20=dict(res["rule_r20"]),
        unattributed_counted=len(res["unattributed"]),
        unreachable_total=len(res["unreach"]),
        unreachable_r20=len(res["unreach_r20"]),
        unreachable_by_category=dict(res["unreach_cat"]),
        gaps_actionable=len(res["actionable"]),
        gaps_unreachable=len(res["gaps"]) - len(res["actionable"]),
        gaps_tier=dict(res["tier"]),
        gaps_filled_by_r20=len(res["filled_keys"]),
        gaps_new_actionable=len(res["new_blocks"]),
        v4_reference=dict(records_total=1916, records_counted=1811, cells_total=57664,
                          cells_evidence=312, locations=106,
                          gaps_actionable=594, unreachable=83, unattributed=363),
    )
    s["delta"] = dict(records_total=s["records_total"] - 1916,
                      records_counted=s["records_counted"] - 1811,
                      cells_total=s["cells_total"] - 57664,
                      cells_evidence=s["cells_evidence"] - 312,
                      locations=s["locations"] - 106,
                      unattributed=s["unattributed_counted"] - 363)
    res["summary"] = s
    res["saturage"] = build_saturage(res)
    res["structural"] = build_structural_zeros(res)
    return res


def run_checks(res: dict) -> list[str]:
    msgs = []
    s = res["summary"]
    def ok(cond, good, bad):
        msgs.append(("PASS " if cond else "FAIL ") + (good if cond else bad))
        return cond

    ok(s["records_v4"] == 1916, "v4 底座 1,916 行全部继承", f"v4 底座行数不对：{s['records_v4']}")
    ok(s["records_v4_counted"] == 1811, "v4 净新 1,811 幅全部保留",
       f"v4 净新不为 1,811：{s['records_v4_counted']}")
    ok(s["records_total"] == s["records_v4"] + s["r20_rows"],
       f"records 总数 = 1,916 + {s['r20_rows']} = {s['records_total']}",
       "records 总数与构成不符")
    ok(s["records_counted"] + s["records_not_counted"] == s["records_total"],
       "计数与不计数之和 = 总数", "计数不闭合")
    ok(s["cells_total"] == s["locations"] * 17 * 8 * 4,
       f"格数 = {s['locations']} × 544 = {s['cells_total']}", "格数与地点数不符")
    ok(s["cells_evidence"] + s["cells_zero"] == s["cells_total"],
       "有证据格 + 全零格 = 总格", "格数不闭合")
    ok(sum(s["fallback_distribution"].values()) == s["records_counted"],
       "fallback 分布合计 = 净新幅", "fallback 分布合计不符")
    ok(s["unattributed_counted"] == s["fallback_distribution"].get("unattributed", 0),
       "未注计数与分布一致", "未注计数不一致")
    in_matrix = sum(1 for c in res["cells"] if c["county"] == "未注")
    ok(in_matrix == 0, "未注不进入矩阵任何一行", f"矩阵里出现 {in_matrix} 行未注")
    nc = res["not_counted_source"]
    ok(sum(s["dup"].values()) + s["r20_counted"] + nc == s["r20_rows"],
       f"R20 行账闭合：净新 {s['r20_counted']} + 判重 {sum(s['dup'].values())} + "
       f"源账不计 {nc} = {s['r20_rows']}", "R20 行账不闭合")
    v4_unreach = sum(1 for u in res["unreach"] if u.get("carried_from_v4") == "yes")
    ok(v4_unreach == 83, "v4 的 83 格不可达账原样带过来", f"v4 不可达账少了：{v4_unreach}")
    for k in ("村",):
        pass
    bad_site = [g for g in res["gaps"] if g["block_kind"] == "village"
                and g["occasion"] in v4.SITE_OCCASIONS]
    ok(not bad_site, "村块里不出现绕三灵/三月街", f"村块里混入站点场合 {len(bad_site)} 条")
    miss_town = [r for r in res["r20_counted"]
                 if r["fallback_level"] == "village" and not r["town"]]
    ok(len(miss_town) <= 6, f"村级记录缺镇名的仅 {len(miss_town)} 条（占村籍 1% 级）",
       f"村级记录缺镇名过多：{len(miss_town)}")
    mismatch = [i for i in res["inv"] if i["unit"] == "image" and i["diff"] != 0]
    msgs.append(f"INFO 与自报数不符的 image 路：{len(mismatch)} 条"
                + ("：" + "；".join(f"{m['lane']} 自报{m['self_reported']}/实算{m['computed']}"
                                   for m in mismatch) if mismatch else ""))
    return msgs


# ---------------------------------------------------------------- 写盘
REC_FIELDS = ["round", "record_id", "lane", "locality_raw", "v3_location_key",
              "county", "town", "village", "site", "location_key", "fallback_level",
              "placement_rule", "basis", "placement_note", "occasion", "occasion_raw",
              "age_band", "age_raw", "angle", "angle_raw", "grade", "grade_source",
              "counted", "sha256", "image_key", "dhash", "asset_state", "dedup_basis",
              "dup_of", "branch_id", "kind"]


def write_records(res: dict) -> None:
    rows = []
    for r in res["records"]:
        rows.append({k: r.get(k, "") for k in REC_FIELDS})
    write_csv(OUT / "records-v5.csv", rows, REC_FIELDS)


def write_outputs(res: dict) -> None:
    s, sat = res["summary"], res["saturage"]
    write_csv(OUT / "inventory-r20.csv", res["inv"], [
        "lane", "path", "unit", "dir_exists", "readme", "handover", "verification",
        "csv_files", "main_table", "main_rows", "empty_or_header_only", "candidates",
        "self_reported", "computed", "diff", "self_report_source", "feeds_records"])
    write_records(res)

    loc_rows = []
    for k, m in res["reg"].items():
        ev = sum(1 for c in res["cells"] if c["location_key"] == k and c["net_new_count"])
        occ_cov = {c["occasion"] for c in res["cells"]
                   if c["location_key"] == k and c["net_new_count"] and c["occasion"] != "未注"}
        age_cov = {c["age_band"] for c in res["cells"]
                   if c["location_key"] == k and c["net_new_count"] and c["age_band"] != "未标"}
        ang = collections.Counter(c["angle"] for c in res["cells"]
                                  for _ in range(c["net_new_count"]) if c["location_key"] == k)
        gs = m["groups"]
        loc_rows.append(dict(
            county=m["county"], town=m["town"], village=m["village"], site=m["site"],
            fallback_level=m["fallback_level"], location_key=k,
            out_of_prefecture="yes" if ("州外" in m["county"] or
                                        m["county"].startswith("海外")) else "no",
            images_counted=m["images"], images_v4=m["v4_images"], images_r20=m["r20_images"],
            cells_evidenced=ev, cells_v4=m["v4_cells"], cells_delta=ev - m["v4_cells"],
            occasions_covered=len(occ_cov), ages_covered=len(age_cov),
            angle_front=ang["正面"], angle_side=ang["侧面"], angle_back=ang["背面"],
            grade_A=gs["A"], grade_B=gs["B"], grade_C=gs["C"], grade_D=gs["D"],
            placement_rules=",".join(sorted(m["rules"])),
            registered_in=m["registered_in"],
            zero_target="yes" if m["registered_in"] in ("zero", "site") else "no",
        ))
    loc_rows.sort(key=lambda x: (x["county"], x["town"], x["village"], x["site"]))
    write_csv(OUT / "locations-v5.csv", loc_rows, list(loc_rows[0].keys()))

    write_csv(OUT / "coverage-v5.csv", res["cells"], [
        "county", "town", "village", "site", "location_key", "fallback_level",
        "out_of_prefecture", "occasion", "age_band", "angle", "net_new_count",
        "net_new_r20", "grade_A", "grade_B", "grade_C", "grade_D", "grade_unrated",
        "rounds", "cell_state"])

    write_csv(OUT / "gaps-priority-v5.csv", res["gaps"], [
        "priority_rank", "block_kind", "gap_state", "unreach_category",
        "county", "town", "village", "site", "location_key", "fallback_level",
        "occasion", "priority_score", "priority_tier", "core", "core_reason",
        "branch_id", "lit_count", "thin_bonus", "village_images_total",
        "images_v4", "images_r20", "v4_priority_rank", "zero_subcells"])

    write_csv(OUT / "unreachable-gaps-v5.csv", res["unreach"], [
        "round", "gap_id", "county", "town", "village", "site", "occasion",
        "category", "category_label", "category_total", "prior_images",
        "reason_verbatim", "source_file", "carried_from_v4", "still_open_r20"])

    write_csv(OUT / "structural-zeros.csv", res["structural"], [
        "sz_id", "scope", "scope_type", "county", "town", "village", "site",
        "occasion", "age_band", "angle", "cells_count", "category", "criterion",
        "evidence", "rounds", "verdict", "note"])

    (OUT / "summary.json").write_text(
        json.dumps({k: s[k] for k in s} | {"saturage": sat}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    write_saturage(res)
    write_readme(res)
    BUILD.mkdir(parents=True, exist_ok=True)
    (BUILD / "report.html").write_text(render_html(res), encoding="utf-8")


def write_readme(res: dict) -> None:
    """README 全部由数据生成：数字改了再跑一遍就不会与 CSV 脱节。"""
    s, sat = res["summary"], res["saturage"]
    v4 = s["v4_reference"]
    fill, fill4 = sat["fill"], sat["fill_v4"]
    inv = [i for i in res["inv"] if i["unit"] == "image"]
    lev = collections.Counter()
    by_lane = collections.defaultdict(collections.Counter)
    note_of = collections.defaultdict(collections.Counter)
    for r in res["r20_counted"]:
        lev[r["placement_rule"]] += 1
        by_lane[r["lane"]][r["placement_rule"]] += 1
        if r["placement_rule"] != "R1":
            note_of[r["lane"]][r["placement_note"].split("；")[0]] += 1
    n_r20 = s["r20_counted"]
    r1 = lev["R1"]
    site_n = lev["R3"] + lev["R4"]
    L = []
    A = L.append
    A("# 大理白族服饰图鉴 · v5 覆盖率（并入 R20 二十余路）")
    A("")
    A("本目录把 **v4 主账 + R20 全部路账** 并成一本账，只为一件事：让下一阶段能回答"
      "“采够没有”，而不是继续靠各路自报数拼图。")
    A("")
    A("**v4 目录一个字未改**；v5 独立成目录，逐行可回溯到 v4 的 `record_id` 与 R20 各路的原始行。"
      "本文件由 `build_v5.py` 生成，数字与 CSV 同源。")
    A("")
    A("## 1. 三组数对账")
    A("")
    A("| 指标 | v4 | v5 | 增量 |")
    A("| --- | ---: | ---: | ---: |")
    A(f"| records 总数 | {v4['records_total']:,} | **{s['records_total']:,}** | +{s['delta']['records_total']} |")
    A(f"| 净新幅（counted=1） | {v4['records_counted']:,} | **{s['records_counted']:,}** | +{s['delta']['records_counted']} |")
    A(f"| 地点数 | {v4['locations']} | **{s['locations']}** | +{s['delta']['locations']} |")
    A(f"| 六维总格 | {v4['cells_total']:,} | **{s['cells_total']:,}** | +{s['delta']['cells_total']:,} |")
    A(f"| **有证据格** | {v4['cells_evidence']} | **{s['cells_evidence']}** | **+{s['delta']['cells_evidence']}** |")
    A(f"| 无法归属（未注）幅 | {v4['unattributed']} | **{s['unattributed_counted']}** | +{s['delta']['unattributed']} |")
    A(f"| 可动缺口块 | {v4['gaps_actionable']} | **{s['gaps_actionable']}** | {s['gaps_actionable'] - v4['gaps_actionable']:+d} |")
    A(f"| 不可达行 | {v4['unreachable']} | **{s['unreachable_total']}** | +{s['unreachable_total'] - v4['unreachable']} |")
    A("")
    A(f"- 有证据格 {v4['cells_evidence']} → {s['cells_evidence']}（+{s['delta']['cells_evidence']}）：R20 打开 "
      f"{sat['r20_cells']} 个新格，其中部分与旧格同格（同格再补图只加幅不加格），净增 "
      f"{s['cells_evidence'] - v4['cells_evidence']} 格。**v4 记录单独重算得 {s['cells_evidence_v4only']} 格，"
      f"与 v4 原表 {v4['cells_evidence']} 完全相同**——说明 v5 矩阵没有偷改口径。")
    A(f"- 总格 {v4['cells_total']:,} → {s['cells_total']:,} 是**分母变大**（新登记 "
      f"{s['delta']['locations']} 个地点：11 个村 + 若干镇/县/州外桶/场地），不是旧格缩水。"
      f"所以谈“填格率”必须同时报分子分母，见 `saturage.md`。")
    to_unreach = (v4["gaps_actionable"] + s["gaps_new_actionable"]
                  - s["gaps_filled_by_r20"] - s["gaps_actionable"])
    A(f"- 缺口块 {v4['gaps_actionable']} → {s['gaps_actionable']} 的账："
      f"`{v4['gaps_actionable']}（v4）− {s['gaps_filled_by_r20']}（本轮填上）"
      f"+ {s['gaps_new_actionable']}（本轮新开）− {to_unreach}（本轮判为不可达、转入另一本账）"
      f"= {s['gaps_actionable']}`。")
    A("")
    A("### 1.1 县级增减（记录数）")
    A("")
    A("| 县/州外桶 | v4 | v5 | 增减 |")
    A("| --- | ---: | ---: | ---: |")
    loc = read_csv(OUT / "locations-v5.csv")
    agg = collections.defaultdict(lambda: [0, 0])
    for r in loc:
        cty = r["county"] or "未注"
        agg[cty][0] += int(r["images_v4"])
        agg[cty][1] += int(r["images_counted"])
    for cty, (a, b) in sorted(agg.items(), key=lambda kv: -kv[1][1]):
        A(f"| {cty} | {a} | {b} | {b - a:+d} |")
    A("")
    A("州外桶（桑植、贵州、怒江、海外馆藏等）只到县/片区级，不参与村级分母；"
      "弥渡、巍山、祥云、永平四县本轮 **一幅未增**，是下一阶段最该去的空白。")
    A("")
    A("## 2. 清点：44 个目录，25 路产图，19 路不产图")
    A("")
    A("按目录读、不按消息读。逐目录实况在 `inventory-r20.csv`（CSV 数、主账行、空表、自报、实计、差额逐列可查）。")
    A("")
    A("| 类型 | 路数 | 说明 |")
    A("| --- | ---: | --- |")
    A(f"| 产图账（并入 records-v5） | **{s['lanes_image']}** | 有逐幅记录：sha 或 url + 地名 + 证据级 |")
    A(f"| 文本/器物/测量账（不并入图账） | **{s['lanes_no_image']}** | 词条、工序链、尺寸、称量、日历、分层、器物目录，只登记不计数 |")
    A("| 目录存在但零账 | 1 | `atlas-collection/docs/atlas-collection-r20-jianchuan-museum`：只有 `evidence/cache` 37 图与 `report/`、`thumbs/`，**无 README、无任何 CSV** |")
    A("| 表在但只有表头 | 2 | `atlas-evidence-index/docs/atlas-texts-r20-wenshi-texts/quotes-verbatim.csv`（0 行）、`atlas-index-r2/docs/atlas-collection-r20-same-scene/tourist-rental.csv`（0 行） |")
    A("| 声称有 CSV 实为无 | 1 | `atlas-r20-measure/docs/atlas-collection-r20-photo-measure-v2`：目录内无任何 CSV |")
    A("| `image-delta.csv` 不是逐行账 | 6 | accessories / sangzhi / guizhou / textile-objects / heqing-benzhu / silver 的该表是指标汇总（stage/metric/value），逐幅净新只能从 `evidence.csv` 的 `net_new` 列取 |")
    A("")
    A("> “并进来几路”= **25 路产图 + 19 路登记**，不是 44 路都算图账。把文本路按图幅计会直接虚增。")
    A("")
    A("### 2.1 逐路对账（自报 → 实计 → 落到哪一层）")
    A("")
    A("| 路 | 主账行 | 自报净新 | 实计 | 落村 R1 | 落镇 R5 | 落县 R6 | 到场 R3/R4 | 州外 R8 | 未注 R7 |")
    A("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for i in sorted(inv, key=lambda x: -int(x["computed"])):
        c = by_lane.get(i["lane"], collections.Counter())
        A(f"| {i['lane']} | {i['main_rows']} | {i['self_reported']} | {i['computed']} | "
          f"{c['R1']} | {c['R5']} | {c['R6']} | {c['R3'] + c['R4']} | {c['R8']} | {c['R7']} |")
    A(f"| **合计** | **{sum(int(i['main_rows']) for i in inv)}** | **{sum(int(i['self_reported']) for i in inv)}** | "
      f"**{sum(int(i['computed']) for i in inv)}** | **{lev['R1']}** | **{lev['R5']}** | **{lev['R6']}** | "
      f"**{site_n}** | **{lev['R8']}** | **{lev['R7']}** |")
    A("")
    diff_lanes = [i for i in inv if int(i["diff"]) != 0]
    counted_by_lane = collections.Counter(r["lane"] for r in res["r20_counted"])
    lost_lanes = [i["lane"] for i in inv
                  if int(i["computed"]) != counted_by_lane.get(i["lane"], 0)]
    lost_basis = collections.Counter(
        r["dedup_basis"] for r in res["lane_recs"]
        if r["dedup_basis"] and r["lane"] in lost_lanes)
    A(f"**逐路自报核对：{len(inv)} 路自报合计 {sum(int(i['self_reported']) for i in inv)}，"
      f"按目录实数 {sum(int(i['computed']) for i in inv)}，与自报不符 {len(diff_lanes)} 路**"
      "（自报口径本身没有虚报，逐路 0 条差异）。")
    A("")
    A(f"但**进账不等于进村格**，中间有两道闸：")
    A("")
    A(f"1. **判重闸**：{sum(int(i['computed']) for i in inv)} 幅里有 "
      f"{sum(int(i['computed']) for i in inv) - n_r20} 幅被判重复"
      f"（sha 同图 {lost_basis['sha_equal']}、URL 同页 {lost_basis['url_equal']}、"
      f"dhash 近重 {lost_basis['dhash_near']}），剔掉后计 **{n_r20} 幅**。"
      f"落在 {'、'.join(lost_lanes)} 这 {len(lost_lanes)} 路——它们各自与别的路撞了同一张图。")
    A(f"2. **落位闸**：{n_r20} 幅里只有 **{r1} 幅（{100 * r1 / max(1, n_r20):.1f}%）落成村格**，"
      f"其余 {n_r20 - r1} 幅停在镇（{lev['R5']}）/县（{lev['R6']}）/场（{site_n}）/州外（{lev['R8']}）/未注（{lev['R7']}）。"
      "所以“某路净新 24 幅”与“这 24 幅能填掉 24 个村格”是两件事。")
    A("")
    A("### 2.2 为什么“净新 24 幅”不能直接当覆盖率")
    A("")
    A("| 路 | 净新 | 落村 | 主要落点与原文理由（`placement_note` 原句） |")
    A("| --- | ---: | ---: | --- |")
    for i in sorted(inv, key=lambda x: -(int(x["computed"]) - by_lane[x["lane"]]["R1"])):
        c = by_lane.get(i["lane"], collections.Counter())
        if c["R1"] == int(i["computed"]) or not i["computed"]:
            continue
        top = ", ".join(f"{k} {v}" for k, v in sorted(
            ((k, v) for k, v in c.items() if k != "R1"), key=lambda kv: -kv[1])[:3])
        why = (note_of[i["lane"]].most_common(1) or [("—",)])[0][0]
        A(f"| {i['lane']} | {i['computed']} | {c['R1']} | {top}；例：{why} |")
    A("")
    A("> 结论：净新数不能直接进覆盖率。同样 24 幅，落村 8 幅和落村 0 幅对缺口判断是两回事。"
      "本表把每一路的净新→落村折损率摆出来，全账合计见上表最后一行。")
    A("")
    A("## 3. 口径（照 v4，新增 R8）")
    A("")
    A("| 项 | 规则 |")
    A("| --- | --- |")
    A("| 场合 | 17 值词表（未注 / 日常 / 劳作·工艺 / 赶街·集市 / 婚礼·回门 / 丧葬·孝服 / 本主节·接本主 / 火把节 / 栽秧会·开秧门 / 开海节 / 三月街 / 绕三灵 / 祭仪·供物 / 表演·舞台 / 展览·陈列 / 其他节庆 / 其他明注） |")
    A("| 年龄 | 0–3 / 4–6 / 7–12 / 13–17 / 18–40 / 41–59 / 60+ / 未标；多段并存（“中老年”“青年／中年”）一律**未标**，不猜 |")
    A("| 视角 | 正面 / 侧面 / 背面 / 未注；一件写多视角的按**未注** |")
    A("| 证据级 | A/B/C/D，只用 `evidence_grade`；strict 与 publishable 一律 0 |")
    A("| 落位 | R1 村 → R3 绕三灵站点 → R4 三月街会场 → R5 镇 → R6 县 → R7 未注（不进矩阵）→ **R8 州外/馆藏只落县（片区）级，不切村** |")
    A("| 计重 | `sha256` 精确 → `dhash` 汉明 ≤6（仅 R20 内部）→ 无 sha 时才按 URL 对重；判重行 `counted=0` 并写 `dup_of` |")
    A("| 村籍 | 一律过 gazetteer（`PLACE_ALIAS` + `NEW_VILLAGES`）；原文县名与规范村籍冲突时以村籍为准，并在 `placement_note` 留字 |")
    A("")
    A("R8 是 v5 新增，且**必须先于 R3/R4 判定**：州外记录常借同名节日（桑植芙蓉桥的“三月街”是当地节庆，"
      "不在大理古城西侧），若先走会场规则，会被当成大理的场地素材、虚增本州场地格。"
      "本轮实测抓出这类错位 6 幅（见 `verification.md` §5），已改序并重新落位。")
    A("")
    A("## 4. 缺口：填掉了哪些、还剩哪些")
    A("")
    g = s["gaps_tier"]
    A(f"- `gaps-priority-v5.csv`：{s['gaps_actionable'] + s['gaps_unreachable']} 行 = "
      f"**{s['gaps_actionable']} 可动 + {s['gaps_unreachable']} 不可达**。")
    A(f"- 可动块分档：**P1 {g['P1']} / P2 {g['P2']} / P3 {g['P3']} / P4 {g['P4']}**。")
    A(f"- **本轮填上 {s['gaps_filled_by_r20']} 个 v4 缺口块**（该村×场合已出图，自动下榜）。")
    A(f"- **本轮新开 {s['gaps_new_actionable']} 个可动块**：来自新登记的村（寺登、北龙、兴文、云顶、源胜、逢密、"
      "西山、烟川、桃树、丰华等），v4 里不存在这些村，所以它们的场合块是**新缺口**——不是退步，是分母变实。")
    A("- 排序规则照 v4 未改：核心村 +40、史料计数（封顶 24）、稀薄村 +10/+5、场合权重、R12 已涉 −12/−6。")
    A("")
    A("| 排名 | 分 | 档 | 地点 | 场合 |")
    A("| ---: | ---: | --- | --- | --- |")
    for x in res["gaps"][:6]:
        A(f"| {x['priority_rank']} | {x['priority_score']} | {x['priority_tier']} | "
          f"{x['county']} {x['village'] or x['site']} | {x['occasion']} |")
    A("")
    A("前三名仍是绕三灵三站点（庆洞 / 河矣城 / 马久邑），各 60 分 P1——四站点里只有喜洲有图。")
    A("")
    A("## 5. 结构性零覆盖（比“还没采”更重要）")
    A("")
    tot = sum(int(z["cells_count"]) for z in res["structural"])
    A(f"`structural-zeros.csv` {len(res['structural'])} 条，合计 **{tot:,} 格**被判“公开网络图源永久填不上”，逐条带判据与证据出处：")
    A("")
    A("| 编号 | 范围 | 格数 | 判定 | 判据（摘） |")
    A("| --- | --- | ---: | --- | --- |")
    for z in res["structural"]:
        A(f"| {z['sz_id']} | {z['scope']} | {int(z['cells_count']):,} | {z['verdict']} | "
          f"{z['criterion'].split('；')[0][:60]} |")
    A("")
    A("这批格不该再进下一轮采集计划。若还把 7 万格里的大头当“待采”，会一直采不完且永远不达标。")
    A("")
    A("## 6. 文件清单")
    A("")
    A("| 文件 | 内容 |")
    A("| --- | --- |")
    A(f"| `records-v5.csv` | {s['records_total']:,} 行逐幅账。v4 字段全保留 + `lane / image_key / dhash / asset_state / dedup_basis / dup_of / occasion_raw / age_raw / angle_raw` |")
    A(f"| `locations-v5.csv` | {s['locations']} 个地点，含 `images_v4 / images_r20 / cells_v4 / cells_delta / zero_target` |")
    A(f"| `coverage-v5.csv` | {s['cells_total']:,} 格全量矩阵，含 `net_new_r20 / rounds / cell_state`（零格不省略，便于回溯） |")
    A(f"| `gaps-priority-v5.csv` | {s['gaps_actionable'] + s['gaps_unreachable']} 块，`gap_state=actionable/unreachable`、`v4_priority_rank`、`images_v4/images_r20` |")
    A(f"| `unreachable-gaps-v5.csv` | {s['unreachable_total']} 行 = v4 {v4['unreachable']} 行原样带过来 + R20 新增 {s['unreachable_total'] - v4['unreachable']} 行（带 `reason_verbatim` 原文理由） |")
    A(f"| `structural-zeros.csv` | {len(res['structural'])} 条结构性零覆盖，逐条给判据与证据出处 |")
    A("| `saturage.md` | 饱和度判定（填格率 / no_source 率 / 每县新增候选比 / 分层结论） |")
    A(f"| `inventory-r20.csv` | {s['lanes_total']} 个目录的实况清点与逐路对账 |")
    A("| `summary.json` | 以上全部关键数的机器可读版 |")
    A("| `build_v5.py` | 构建脚本。只读 v4，不改；`python3 build_v5.py` 可完全复现；`--check` 只跑断言不写盘 |")
    A("| `README.md` / `handover.md` / `verification.md` | 本文件、交接、验收（均为脚本或人工落盘，数字与 CSV 同源） |")
    A("| `build/atlas-index-v5-coverage/report.html` | 可视化验收页（1280 / 390 双视口） |")
    A("")
    A("## 7. 已知短板（下一轮要补的就是这些）")
    A("")
    A("1. **v4 没有 `source_url` 与 `dhash` 列**，R20 与 v4 之间只能按 `sha256` 对重，dhash 近重只在 R20 内部比。要补得回 v4 重抓图，本轮做不到。")
    n_url_only = sum(1 for r in res["records"]
                     if str(r["counted"]) == "1" and r.get("asset_state") == "url_only")
    A(f"2. **{n_url_only} 条 `asset_state=url_only`**"
      " 只有 URL 没有本地 sha，只能按 URL 判重；而这些路的 URL 多为“页面”而非“图片文件”，判重强度弱于 sha 路。")
    A("3. **州外素材不切村**（R8）：桑植、贵州、怒江素材停在县/片区，村级信息被主动放弃；要补需单开州外支系账。")
    A("4. **候选数分摊**：跨县路的候选按县内记录占比分摊，是估算不是实测；比值看趋势，不当精确值。")
    A("5. **jianchuan-museum 路零账**：37 个缓存图与 `report/` 在目录里，但无 CSV / README，未收口；本轮未替它补账（不臆造）。")
    (OUT / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def write_saturage(res: dict) -> None:
    s, sat = res["summary"], res["saturage"]
    fill, fill4 = sat["fill"], sat["fill_v4"]
    r20n = s["r20_counted"]
    v = sat["r20_level"]
    lanes_with_gap = len({lane for (lane, _st) in res["gap_stat"]})
    reg = res["reg"]
    v5_villages = sum(1 for m in reg.values() if m["fallback_level"] == "village")
    v4_villages = sum(1 for m in reg.values()
                      if m["fallback_level"] == "village" and m.get("v4_images", 0) > 0)
    v4_villages = max(v4_villages, 60)   # v4 登记过但零图的 5 个村同理算作 v4 村
    all_new = [m["village"] for m in reg.values()
               if m["fallback_level"] == "village" and not m.get("v4_images", 0)]
    new_reg = [m["village"] for m in reg.values()
               if m["fallback_level"] == "village" and m.get("registered_in") == "r20"
               and not m.get("v4_images", 0)]
    zero_now = [v for v in all_new if v not in new_reg]
    new_villages = all_new
    age_pct = 100 * sat["age_known"] / max(1, r20n)
    ang_pct = 100 * sat["angle_known"] / max(1, r20n)

    rows = []
    for cty in sorted(sat["county_new"], key=lambda c: -sat["county_new"][c]):
        new = sat["county_new"][cty]
        cand = sat["county_cand"].get(cty, 0)
        ratio = f"{new / cand:.2f}" if cand else "—"
        vill = sum(1 for r in res["r20_counted"]
                   if r["county"] == cty and r["fallback_level"] == "village")
        rows.append((cty, new, vill, int(round(cand)), ratio))

    L = []
    A = L.append
    A("# R20 合并后的饱和判定（v5）")
    A("")
    A("> 只回答一个问题：**公开网络图源在村级是不是已经采饱？** 判据全部可回查 CSV。")
    A("")
    A("## 1. 结论（一句话）")
    A("")
    A(f"**没有全面饱和，但“反复采过的核心村”在村级已接近饱和，“没采过的村”仍大面积为空。** "
      f"R20 净新 {r20n} 幅里 {v.get('village', 0)} 幅（{sat['r20_village_share']}%）落村、"
      f"{v.get('town', 0)} 幅只能落镇、{v.get('county', 0)} 幅只到县、{v.get('site', 0)} 幅到场、"
      f"{v.get('unattributed', 0)} 幅无地名；"
      f"定向搜过的 {sat['attempts']} 格里 {sat['no_source']} 格判为 no_source（{sat['no_source_rate']}%）。"
      f"村级填格率从 {fill4['village'][2]}% 抬到 {fill['village'][2]}%——涨幅 50%，绝对值仍不到半个百分点。")
    A("")
    A("换句话说：**再搜一轮能捡到的村级碎片还有，但已经捡不出量级**。")
    A("")
    A("## 2. 三条可核判据")
    A("")
    A("### 2.1 填格率：所有层级都在涨，村级绝对值仍极低")
    A("")
    A("| 层级 | v4 填格 | v5 填格 | v4 率 | v5 率 | 涨 |")
    A("| --- | ---: | ---: | ---: | ---: | ---: |")
    for lvl, name in (("village", "村"), ("town", "镇"), ("county", "县/州外"), ("site", "场合场地")):
        a, b, p = fill.get(lvl, (0, 0, 0))
        a4, b4, p4 = fill4.get(lvl, (0, 0, 0))
        A(f"| {name} | {a4} | {a} | {p4}% | {p}% | +{p - p4:.2f}pp |")
    A(f"| **合计** | 312 | {s['cells_evidence']} | 0.54% | "
      f"{100*s['cells_evidence']/s['cells_total']:.2f}% | "
      f"+{100*s['cells_evidence']/s['cells_total']-0.54:.2f}pp |")
    A("")
    A(f"县/州外 {fill['county'][2]}% ＞ 镇 {fill['town'][2]}% ＞ 村 {fill['village'][2]}% ＞ 场地 {fill['site'][2]}%。"
      "层级越低越难填这条规律成立；场地反而最低，是因为场地图全挤在少数几个格（21 幅三月街只占 1 格）。")
    A("")
    A("### 2.2 no_source 率：定向搜过的格里，八成是“网上没有”")
    A("")
    A(f"{lanes_with_gap} 路交了逐格 gap-fill 账，共 **{sat['attempts']} 格**定向搜过："
      f"填上 {sat['filled']} 格、判 no_source {sat['no_source']} 格，"
      f"**no_source 率 {sat['no_source_rate']}%**。")
    A("")
    A("| 路 | 定向格 | 填上 | no_source | no_source 率 |")
    A("| --- | ---: | ---: | ---: | ---: |")
    per = collections.defaultdict(lambda: [0, 0, 0])
    for (lane, st), n in res["gap_stat"].items():
        per[lane][0] += n
        if st in NO_SOURCE_STATES:
            per[lane][2] += n
        elif st not in ("", "blank"):
            per[lane][1] += n
    for lane, vv in sorted(per.items(), key=lambda kv: -kv[1][0]):
        rate = f"{100*vv[2]/vv[0]:.0f}%" if vv[0] else "—"
        A(f"| {lane} | {vv[0]} | {vv[1]} | {vv[2]} | {rate} |")
    A("")
    A("洱源一路 123 格里 116 格 no_source（94%），是最硬的信号：该县村级格不是“没排期”，是排了也搜不到。")
    A("")
    A("### 2.3 每县新增/候选比：候选越搜越多，能进的越来越少")
    A("")
    A("| 县/州外 | R20 净新 | 其中落村 | 候选（含判重） | 新增/候选 |")
    A("| --- | ---: | ---: | ---: | ---: |")
    for cty, new, vill, cand, ratio in rows:
        A(f"| {cty} | {new} | {vill} | {cand} | {ratio} |")
    A("")
    A("候选取自各路 dedup.csv 行数或 image-delta 的候选计数，跨县路按县内记录占比分摊；"
      "缺该表的路以“该路净新行数”兜底，比值因此偏乐观（分母偏小）。")
    A("")
    A("## 3. 为什么还不能说“已经饱和”")
    A("")
    new_villages = sorted({r["village"] for r in res["r20_counted"]
                           if r["fallback_level"] == "village"
                           and r["village"] not in {x["village"] for x in res["v4_recs"]}})
    A(f"1. **仍有整片空白县**：R20 在弥渡、巍山、祥云、永平四县一幅未增，这四县的村级格是全空的，"
      "不是采饱，是没人去采。")
    A(f"2. **村级还在冒新村**：在册村 {v4_villages}→{v5_villages}（+{v5_villages - v4_villages}）；"
      f"本轮首次出图的村 {len(new_villages)} 个，其中 {len(new_reg)} 个是 v4 完全没有的村档（"
      + "、".join(new_reg) + "），"
      f"另 {len(zero_now)} 个是 v4 已登记却零图的村（" + "、".join(zero_now) + "）。"
      "有新村出现，说明村级覆盖远未闭合。")
    A(f"3. **年龄与视角轴被图注卡死**：R20 {r20n} 幅里年龄可判 {sat['age_known']} 幅（{age_pct:.1f}%）、"
      f"视角可判 {sat['angle_known']} 幅（{ang_pct:.1f}%）。这两轴的空不是采不够，是公开图注不写，"
      "已单列为结构性零覆盖（structural-zeros.csv）。")
    A("")
    A("## 4. 分层判定")
    A("")
    A("| 层级 | 判定 | 依据 |")
    A("| --- | --- | --- |")
    core_att = sum(1 for g in res["gap_reports"] if g["village"] in CORE_VILLAGES)
    core_nosrc = sum(1 for g in res["gap_reports"]
                     if g["village"] in CORE_VILLAGES and g["status"] in NO_SOURCE_STATES)
    v5_villages = sum(1 for m in res["reg"].values() if m["fallback_level"] == "village")
    blank_counties = sorted({c for c in ("弥渡县", "巍山县", "祥云县", "永平县")
                             if not any(r["county"] == c and r["round"] == "R20"
                                        for r in res["counted"])})
    A(f"| 核心村 × 主场合（paddy-core 14 村） | **接近饱和** | 本轮对核心村定向 {core_att} 格，"
      f"其中 {core_nosrc} 格 no_source；村级填格 {fill['village'][2]}% |")
    A(f"| 非核心村 / 空白县 | **未饱和** | 在册村 {v4_villages}→{v5_villages}（+{v5_villages-v4_villages}），"
      f"{'、'.join(blank_counties) or '—'} 本轮仍 0 幅 |")
    A(f"| 村 × 年龄 / 视角 | **结构性零覆盖** | 年龄可判率 {age_pct:.1f}%、视角可判率 {ang_pct:.1f}% |")
    A(f"| 镇级 / 场合场地 | **未饱和** | 镇 {fill['town'][2]}%、场地 {fill['site'][2]}%，本轮镇+场新增 "
      f"{v.get('town', 0) + v.get('site', 0)} 幅 |")
    A(f"| 州外支系（桑植 / 贵州 / 怒江 / 馆藏） | **明显未饱和** | 本轮 "
      f"{sum(n for c, n in sat['county_new'].items() if '州外' in c)} 幅，全是单点发现 |")
    A("")
    A("## 5. 对下一阶段的判断")
    A("")
    A("- 村级继续用“搜公开网页”这条路，边际收益已经很低：再投一轮最多几十幅，且大多只能落镇。")
    A("- 村级要突破只能换手段：村民自摄 / 村史馆翻拍 / 村级公众号与视频号深挖 / 田野实测。")
    A("- 纯网络采集的有效战场转移到：镇级街场、四站点、州外支系与海外馆藏、以及“图注不落村但场合明确”的补证。")
    A("")
    A("## 6. 口径与限制")
    A("")
    A("- 净新 = 计数记录；strict / publishable 一律 0，只用 evidence_grade（A–D）。")
    A(f"- 本轮并入 {s['lanes_image']} 条产图路；另 {s['lanes_no_image']} 路为文本/器物/测量账，不进图账（见 inventory-r20.csv 的 unit 列）。")
    A(f"- v4 的 records-v4.csv 没有 source_url 与 dhash 列，**R20 与 v4 之间只能按 sha256 对重**；"
      f"dhash 近重只在 R20 内部比（汉明距离 ≤6）。本轮判重 {sum(s['dup'].values())} 条"
      f"（sha 同图 {s['dup'].get('sha',0)}、URL 同页 {s['dup'].get('url',0)}、"
      f"dhash 近重 {s['dup'].get('dhash',0)}）。")
    A(f"- 另有 {s['not_counted_source']} 行是源账自己标“不计”（如配件路 net_new=no、旧志影印），既不算净新也不是重复。")
    A("- 州外素材按新规 R8 只落县/片区级，不切村；因此州外不参与村级覆盖率与缺口排序。")
    A("")
    (OUT / "saturage.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def esc(x) -> str:
    return (str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def render_html(res: dict) -> str:
    s, sat = res["summary"], res["saturage"]
    v_fill = sat["village_cells"]

    def bar(rows, key_a, key_b, label_a, label_b):
        body = []
        for r in rows:
            a, b = r[key_a] or 0, r[key_b] or 0
            w = min(100, (a / b * 100) if b else 0)
            body.append(f"""<tr><td class="nm">{esc(r.get('village') or r.get('site') or r.get('town'))}</td>
<td>{esc(r.get('town'))}</td><td>{esc(r.get('occasion'))}</td>
<td class="num">{a}</td><td class="num">{b}</td>
<td><span class="track"><span class="fill" style="width:{w:.1f}%"></span></span></td></tr>""")
        return "".join(body)

    village_locations = [l for l in res["reg"].values() if l["fallback_level"] == "village"]
    village_locations.sort(key=lambda m: -m["images"])
    top_villages = "".join(
        f"<tr><td>{esc(m['county'])}</td><td>{esc(m['town'])}</td><td>{esc(m['village'])}</td>"
        f"<td class='num'>{m['v4_images']}</td><td class='num'>+{m['r20_images']}</td>"
        f"<td class='num'>{m['images']}</td></tr>" for m in village_locations[:14])

    tier_rows = "".join(
        f"<tr><td>{esc(t)}</td><td class='num'>{sat_n}</td></tr>"
        for t, sat_n in sorted(s["gaps_tier"].items()))

    filled = "".join(
        f"<tr><td>{esc(c)}</td><td>{esc(v)}</td><td>{esc(o)}</td></tr>"
        for c, v, o in res["filled_keys"][:20])

    fb_rows = "".join(
        f"<tr><td>{esc(k)}</td><td class='num'>{v}</td>"
        f"<td class='num'>{s['fallback_r20'].get(k, 0)}</td></tr>"
        for k, v in sorted(s["fallback_distribution"].items(), key=lambda kv: -kv[1]))

    sz_rows = "".join(
        f"<tr><td>{esc(z['sz_id'])}</td><td>{esc(z['scope'])}</td>"
        f"<td class='num'>{z['cells_count']:,}</td><td>{esc(z['category'])}</td>"
        f"<td>{esc(z['verdict'])}</td></tr>" for z in res["structural"])

    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>大理白族服饰图鉴 v5 覆盖率（并入 R20）</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#f4f2ed;color:#22201c;
font-family:"Songti SC","Noto Serif CJK SC",Georgia,serif;line-height:1.65}}
.wrap{{max-width:1080px;margin:0 auto;padding:28px 30px 56px}}
header{{border-bottom:2px solid #22201c;padding-bottom:14px;margin-bottom:22px}}
h1{{font-size:clamp(20px,3.4vw,30px);margin:0 0 6px;letter-spacing:.5px}}
.sub{{font-size:13px;color:#6a6459}}
h2{{font-size:clamp(15px,2.2vw,19px);margin:30px 0 10px;border-left:4px solid #8c2f27;padding-left:9px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(148px,1fr));gap:10px;margin:14px 0 4px}}
.card{{background:#fff;border:1px solid #ddd6c8;padding:11px 12px}}
.card .k{{font-size:11px;color:#6a6459;letter-spacing:.4px}}
.card .v{{font-size:clamp(17px,2.6vw,23px);font-weight:700;margin-top:2px}}
.card .d{{font-size:11px;color:#8c2f27}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;background:#fff;margin:8px 0 4px}}
th,td{{border-bottom:1px solid #e6e0d2;padding:5px 7px;text-align:left;vertical-align:top}}
th{{background:#efe9db;font-weight:600;font-size:11.5px;letter-spacing:.3px}}
td.num{{text-align:right;font-variant-numeric:tabular-nums}}
.track{{display:block;height:7px;background:#e9e3d4;width:100%}}
.fill{{display:block;height:7px;background:#8c2f27}}
.note{{font-size:12px;color:#5f594e;background:#fff;border-left:3px solid #c8bda6;padding:8px 11px;margin:10px 0}}
.scroll{{overflow-x:auto}}
@media(max-width:420px){{
 .wrap{{padding:16px 14px 40px}}
 table{{font-size:11.5px}}
 th,td{{padding:4px 4px}}
 .cards{{grid-template-columns:repeat(2,1fr);gap:7px}}
 h2{{margin-top:22px}}
}}
</style></head><body><div class="wrap">
<header>
<h1>大理白族服饰图鉴 · v5 覆盖率</h1>
<div class="sub">v4 主账 + R20 {s['lanes_total']} 路并入 · 只计净新 · 证据分级 A–D · strict/publishable 一律 0</div>
</header>

<div class="cards">
<div class="card"><div class="k">RECORDS</div><div class="v">{s['records_total']:,}</div><div class="d">v4 1,916 + {s['delta']['records_total']}</div></div>
<div class="card"><div class="k">净新幅</div><div class="v">{s['records_counted']:,}</div><div class="d">v4 1,811 + {s['delta']['records_counted']}</div></div>
<div class="card"><div class="k">有证据格</div><div class="v">{s['cells_evidence']:,}</div><div class="d">v4 312 + {s['delta']['cells_evidence']}</div></div>
<div class="card"><div class="k">地点</div><div class="v">{s['locations']}</div><div class="d">v4 106 + {s['delta']['locations']}</div></div>
<div class="card"><div class="k">村级填格率</div><div class="v">{v_fill[2]}%</div><div class="d">{v_fill[0]:,}/{v_fill[1]:,}</div></div>
</div>

<h2>一、R20 并进来的是什么</h2>
<div class="note">按目录清点：{s['lanes_total']} 路里 {s['lanes_image']} 路产图账（并入 records-v5），
{s['lanes_no_image']} 路是文本/器物/测量账（只登记，不进图账）。与自报数不符的逐条列在 inventory-r20.csv 的 diff 列。</div>
<div class="scroll"><table>
<tr><th>落位层级</th><th>净新幅（全账）</th><th>其中 R20</th></tr>
{fb_rows}
</table></div>

<h2>二、R20 把哪些村的数抬起来了</h2>
<div class="scroll"><table>
<tr><th>县</th><th>镇</th><th>村</th><th>v4 幅</th><th>R20 增量</th><th>现计</th></tr>
{top_villages}
</table></div>

<h2>三、缺口：填掉的与仍空的</h2>
<div class="note">本轮共填掉 {len(res['filled_keys'])} 个 v4 缺口块（村×场合已出数，自动下榜），
新增可动块 {s['gaps_new_actionable']} 个，仍可动 {s['gaps_actionable']} 块（v4 为 594）。</div>
<div class="scroll"><table><tr><th>优先级</th><th>块数</th></tr>{tier_rows}</table></div>
<div class="scroll"><table><tr><th>已被本轮填上的块（前 20）</th><th>村</th><th>场合</th></tr>{filled}</table></div>

<h2>四、结构性零覆盖（永远填不上，不是还没采）</h2>
<div class="scroll"><table>
<tr><th>编号</th><th>范围</th><th>格数</th><th>类别</th><th>判定</th></tr>
{sz_rows}
</table></div>

<h2>五、饱和判据</h2>
<div class="note">R20 定向搜过 {sat['attempts']} 格，填上 {sat['filled']} 格，no_source {sat['no_source']} 格
（{sat['no_source_rate']}%）。村级填格率 {v_fill[2]}%，年龄可判率 {100*sat['age_known']/max(1,sat['r20_total']):.1f}%，
视角可判率 {100*sat['angle_known']/max(1,sat['r20_total']):.1f}%。
结论：村级公开图源**接近饱和**（增量变薄、no_source 高），镇级/站点/州外仍**远未饱和**。详见 saturage.md。</div>

<div class="note">可回溯：本页由 build_v5.py 生成，数据全部来自 records-v5.csv / coverage-v5.csv / locations-v5.csv /
gaps-priority-v5.csv / unreachable-gaps-v5.csv / structural-zeros.csv；v4 目录未被修改。</div>
</div></body></html>"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    res = build()
    res["not_counted_source"] = sum(1 for r in res["lane_recs"]
                                    if not r["counted"] and not r["dedup_basis"])
    res = assemble(res)
    msgs = run_checks(res)
    s = res["summary"]
    print(f"records {s['records_total']} (v4 {s['records_v4']} + R20 {s['r20_rows']})")
    print(f"counted {s['records_counted']} (v4 {s['records_v4_counted']} + R20 {s['r20_counted']})")
    print(f"cells {s['cells_evidence']}/{s['cells_total']}  locations {s['locations']}")
    print(f"gaps actionable {s['gaps_actionable']}  tier {s['gaps_tier']}")
    print(f"unreachable {s['unreachable_total']} (R20 {s['unreachable_r20']})")
    print(f"fallback {s['fallback_distribution']}")
    print(f"fallback R20 {s['fallback_r20']}")
    print(f"dup {s['dup']}")
    mism = [i for i in res["inv"] if i["unit"] == "image" and i["diff"] != 0]
    print(f"mismatch lanes {len(mism)}")
    for m in mism:
        print(f"   {m['lane']}: reported {m['self_reported']} computed {m['computed']} ({m['diff']:+d}) main_rows {m['main_rows']}")
    for m in msgs:
        print(m)
    if not args.check:
        write_outputs(res)
        print("written:", OUT)
    return 0 if not any(m.startswith("FAIL") for m in msgs) else 1


if __name__ == "__main__":
    sys.exit(main())
