#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""atlas-index-v3-coverage 建账脚本（只读旧账，不采集、不判形制）。

把历轮台账合并成一张可判定「还缺哪些格」的六维全局矩阵：
location_level1（县/州外）× location_level2（镇）× location_level3（村）
× occasion（场合）× age_band（年龄）× angle（正/侧/背/未注）。

产出（本目录）：
  records-v3.csv      归一化逐图账（净新入册 + 未计数登记）
  locations.csv       地点登记表（别名→规范名，归并规则的可核载体）
  coverage-v3.csv     六维矩阵，每格 net_new 计数 + evidence_grade 分布
  gaps-priority.csv   全零村×场合块按价值排序
  branch-summary.csv  按支系/县统计覆盖度
  summary.json        复算用关键数字
  build/atlas-index-v3-coverage/report.html  单文件离线报告（git 忽略）

用法：
  python3 build_report.py            # 复算并写全部产出
  python3 build_report.py --check    # 只打印关键数字与断言
"""
from __future__ import annotations

import argparse
import collections
import csv
import html
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent                     # atlas-index-r2
REPORT_DIR = ROOT / "build" / "atlas-index-v3-coverage"

SIB_ROOT = ROOT.parent
SRC = {
    "atlas-collection": SIB_ROOT / "atlas-collection",
    "atlas-collection-r7": SIB_ROOT / "atlas-collection-r7",
    "atlas-evidence-index": SIB_ROOT / "atlas-evidence-index",
    "atlas-overseas-r8": SIB_ROOT / "atlas-overseas-r8",
    "atlas-texts-r8": SIB_ROOT / "atlas-texts-r8",
    "atlas-archive-r8": SIB_ROOT / "atlas-archive-r8",
}

P_IMG_LEDGER = ROOT / "docs/atlas-index-v2b/image-ledger.csv"
P_BRANCHES = ROOT / "data/branches.csv"
P_JIAN = SRC["atlas-collection"] / "docs/atlas-collection-r13-jianchuan/evidence.csv"
P_HEQ = SRC["atlas-collection-r7"] / "docs/atlas-collection-r13-heqing/evidence.csv"
P_EYUAN = SRC["atlas-archive-r8"] / "docs/atlas-collection-r13-eyuan/evidence/evidence.csv"
P_YUNLONG_REV = SRC["atlas-texts-r8"] / "docs/atlas-collection-r13-yunlong-lanping/review.csv"
P_YUNLONG_EV = SRC["atlas-texts-r8"] / "docs/atlas-collection-r13-yunlong-lanping/evidence.csv"
P_SOUTH_EV = ROOT / "docs/atlas-collection-r13-south-counties/evidence.csv"
P_SOUTH_DELTA = ROOT / "docs/atlas-collection-r13-south-counties/image-delta.csv"
P_DALIBA_DELTA = SRC["atlas-evidence-index"] / "docs/atlas-collection-r13-dali-ba/image-delta.csv"
P_DALIBA_EV = SRC["atlas-evidence-index"] / "docs/atlas-collection-r13-dali-ba/evidence.csv"
P_R14_DELTA = SRC["atlas-collection-r7"] / "docs/atlas-collection-r14-dali-ba-holes/image-delta.csv"
P_R14_EV = SRC["atlas-collection-r7"] / "docs/atlas-collection-r14-dali-ba-holes/evidence.csv"
P_R15_DELTA = SRC["atlas-collection"] / "docs/atlas-collection-r15-age-ceremony/image-delta.csv"
P_R15_EV = SRC["atlas-collection"] / "docs/atlas-collection-r15-age-ceremony/evidence.csv"
P_R9_EV = SRC["atlas-overseas-r8"] / "docs/atlas-overseas-r9/evidence.csv"
P_R9B_REV = SRC["atlas-overseas-r8"] / "docs/atlas-overseas-r9b/ethnic-review.csv"
P_R9B_SUPP = SRC["atlas-overseas-r8"] / "docs/atlas-overseas-r9b/ethnic-review-supplement.csv"
P_PLATES = SRC["atlas-texts-r8"] / "docs/atlas-texts-r14-plates/plates.csv"
P_PLATES_REV = SRC["atlas-texts-r8"] / "docs/atlas-texts-r14-plates/review.csv"
P_R12_DELTA = SRC["atlas-collection"] / "docs/atlas-collection-round12/image-delta.csv"
P_R12_EV = SRC["atlas-collection"] / "docs/atlas-collection-round12/evidence.csv"
P_LIT_BRANCH = SRC["atlas-evidence-index"] / "docs/atlas-branch-history/literature-by-branch.tsv"

# ---------------------------------------------------------------- 六维词表
OCCASIONS = [
    "日常", "赶街/集市", "栽秧会/开秧门", "三月街", "火把节", "绕三灵",
    "本主节/接本主", "开海节", "其他节庆", "婚礼/回门", "丧葬/孝服",
    "祭仪/供物", "表演/舞台", "展览/陈列", "劳作/工艺", "其他明注", "未注",
]
AGES = ["0–3", "4–6", "7–12", "13–17", "18–40", "41–59", "60+", "未标"]
ANGLES = ["正面", "侧面", "背面", "未注"]
GRADES = ["A", "B", "C", "D"]

OCCASION_WEIGHT = {
    "开海节": 13, "丧葬/孝服": 13, "祭仪/供物": 12, "栽秧会/开秧门": 10,
    "三月街": 10, "火把节": 10, "绕三灵": 10, "本主节/接本主": 9,
    "日常": 9, "赶街/集市": 9, "婚礼/回门": 8, "劳作/工艺": 8,
    "其他节庆": 7, "表演/舞台": 7, "其他明注": 5, "展览/陈列": 4, "未注": 0,
}

R12_OCCASIONS = {"婚礼/回门", "丧葬/孝服", "祭仪/供物", "本主节/接本主"}

ERHAI_TOWNS = {"双廊镇", "挖色镇", "海东镇", "上关镇"}
BASIN_COUNTIES = {"大理市", "洱源县", "剑川县", "鹤庆县"}


def occ_applicable(occ: str, l1: str, l2: str) -> bool:
    """场合是否在该地成立：只收地域强绑定的场合，避免生成伪缺口。"""
    if occ == "展览/陈列":
        return False
    if occ == "开海节":
        return l1 == "大理市" and l2 in ERHAI_TOWNS
    if occ == "绕三灵":
        return l1 == "大理市"
    if occ == "三月街":
        return "州外" not in l1
    if occ == "栽秧会/开秧门":
        return l1 in BASIN_COUNTIES
    return True

# ---------------------------------------------------------------- 地点归并规则
# 按顺序匹配 locality 文本，先具体后泛化。命中即定 (县, 镇, 村, 状态)。
# 状态：village=村级已证 / village_noplace=有村名但镇未注 / town_only=仅到镇
#       county_only=仅到县 / out_prov=州外 / unattributed=未注 / overseas=海外馆藏
LOC_RULES: list[tuple[str, tuple[str, str, str, str]]] = [
    (r"周城村", ("大理市", "喜洲镇", "周城村", "village")),
    (r"喜洲村|喜洲早市|喜洲镇区|喜洲（待考）", ("大理市", "喜洲镇", "喜洲村", "village")),
    (r"仁里邑", ("大理市", "喜洲镇", "仁里邑村", "village")),
    (r"桃源", ("大理市", "喜洲镇", "桃源村", "village")),
    (r"城北村", ("大理市", "喜洲镇", "城北村", "village")),
    (r"沙坪村|沙坪", ("大理市", "上关镇", "沙坪村", "village")),
    (r"江尾街|上关村", ("大理市", "上关镇", "上关村（江尾街）", "village")),
    (r"河尾村", ("大理市", "上关镇", "河尾村", "village")),
    (r"大建旁", ("大理市", "双廊镇", "大建旁村", "village")),
    (r"长育村", ("大理市", "双廊镇", "长育村", "village")),
    (r"青山村", ("大理市", "双廊镇", "青山村", "village")),
    (r"红山", ("大理市", "双廊镇", "", "town_only")),
    (r"双廊", ("大理市", "双廊镇", "", "town_only")),
    (r"光邑村", ("大理市", "挖色镇", "光邑村", "village")),
    (r"海印村", ("大理市", "挖色镇", "海印村", "village")),
    (r"大城村", ("大理市", "挖色镇", "大城村", "village")),
    (r"康廊村", ("大理市", "挖色镇", "康廊村", "village")),
    (r"挖色村", ("大理市", "挖色镇", "挖色村", "village")),
    (r"挖色", ("大理市", "挖色镇", "", "town_only")),
    (r"古生村", ("大理市", "湾桥镇", "古生村", "village")),
    (r"湾桥", ("大理市", "湾桥镇", "", "town_only")),
    (r"西城尾村", ("大理市", "银桥镇", "西城尾村", "village")),
    (r"银桥", ("大理市", "银桥镇", "", "town_only")),
    (r"马久邑", ("大理市", "大理镇", "马久邑村", "village")),
    (r"才村", ("大理市", "大理镇", "才村", "village")),
    (r"龙龛", ("大理市", "大理镇", "龙龛村", "village")),
    (r"上鸡邑|上雞邑", ("大理市", "", "上鸡邑村", "village_noplace")),
    (r"下鸡邑|下雞邑", ("大理市", "", "下鸡邑村", "village_noplace")),
    (r"白塔邑", ("大理市", "", "白塔邑村", "village_noplace")),
    (r"小衣庄|小衣庄村", ("大理市", "", "中乡小衣庄村", "village_noplace")),
    (r"下关", ("大理市", "下关街道", "", "town_only")),
    (r"海东", ("大理市", "海东镇", "", "town_only")),
    (r"凤翔村", ("洱源县", "凤羽镇", "凤翔村", "village")),
    (r"佛堂村", ("洱源县", "凤羽镇", "佛堂村", "village")),
    (r"起凤村", ("洱源县", "凤羽镇", "起凤村", "village")),
    (r"凤翔书院", ("洱源县", "凤羽镇", "", "town_only")),
    (r"凤羽", ("洱源县", "凤羽镇", "", "town_only")),
    (r"松鹤村", ("洱源县", "茈碧湖镇", "松鹤村", "village")),
    (r"梨园村", ("洱源县", "茈碧湖镇", "梨园村", "village")),
    (r"茈碧湖", ("洱源县", "茈碧湖镇", "", "town_only")),
    (r"中和村", ("洱源县", "邓川镇", "中和村", "village")),
    (r"沙坝街", ("洱源县", "邓川镇", "沙坝街（集市）", "village")),
    (r"邓川", ("洱源县", "邓川镇", "", "town_only")),
    (r"团结村|城西组", ("洱源县", "右所镇", "团结村（城西组）", "village")),
    (r"幸福村|西河埂", ("洱源县", "右所镇", "幸福村（西河埂）", "village")),
    (r"右所", ("洱源县", "右所镇", "", "town_only")),
    (r"三营", ("洱源县", "三营镇", "", "town_only")),
    (r"牛街|太平村", ("洱源县", "牛街乡", "太平村", "village")),
    (r"乔后", ("洱源县", "乔后镇", "", "town_only")),
    (r"茄叶", ("洱源县", "炼铁乡", "茄叶村", "village")),
    (r"炼铁|北邑", ("洱源县", "炼铁乡", "", "town_only")),
    (r"腊坪", ("洱源县", "西山乡", "腊坪村", "village")),
    (r"市集舞台", ("洱源县", "", "", "county_only")),
    (r"石龙村", ("剑川县", "沙溪镇", "石龙村", "village")),
    (r"华龙村", ("剑川县", "沙溪镇", "华龙村", "village")),
    (r"米子坪", ("剑川县", "沙溪镇", "米子坪村", "village")),
    (r"石宝山", ("剑川县", "沙溪镇", "", "town_only")),
    (r"弥井", ("剑川县", "弥沙乡", "弥井村", "village")),
    (r"桑岭", ("剑川县", "金华镇", "桑岭村", "village")),
    (r"金华", ("剑川县", "金华镇", "", "town_only")),
    (r"马登", ("剑川县", "马登镇", "", "town_only")),
    (r"象图", ("剑川县", "象图乡", "", "town_only")),
    (r"三河村", ("剑川县", "", "三河村", "village_noplace")),
    (r"沙溪", ("剑川县", "沙溪镇", "", "town_only")),
    (r"剑川", ("剑川县", "", "", "county_only")),
    (r"新华村|银匠村", ("鹤庆县", "草海镇", "新华村", "village")),
    (r"草海", ("鹤庆县", "草海镇", "", "town_only")),
    (r"化龙村|甸南|金墩", ("鹤庆县", "金墩乡", "化龙村", "village")),
    (r"云鹤镇|Heqing city|鹤庆县城", ("鹤庆县", "云鹤镇", "", "town_only")),
    (r"辛屯", ("鹤庆县", "辛屯镇", "", "town_only")),
    (r"松桂|北衙", ("鹤庆县", "松桂镇", "北衙村", "village")),
    (r"鹤庆", ("鹤庆县", "", "", "county_only")),
    (r"诺邓村", ("云龙县", "诺邓镇", "诺邓村", "village")),
    (r"天池村", ("云龙县", "诺邓镇", "天池村", "village")),
    (r"大达村", ("云龙县", "长新乡", "大达村", "village")),
    (r"箐干坪", ("云龙县", "长新乡", "箐干坪村", "village")),
    (r"长新", ("云龙县", "长新乡", "", "town_only")),
    (r"宝丰", ("云龙县", "宝丰乡", "", "town_only")),
    (r"关坪村|元里场", ("云龙县", "关坪乡", "关坪村（元里场组）", "village")),
    (r"关坪", ("云龙县", "关坪乡", "", "town_only")),
    (r"漕涧", ("云龙县", "漕涧镇", "", "town_only")),
    (r"白石", ("云龙县", "白石镇", "", "town_only")),
    (r"云龙", ("云龙县", "", "", "county_only")),
    (r"文兴社区", ("兰坪县", "金顶街道", "文兴社区", "village")),
    (r"金顶", ("兰坪县", "金顶街道", "", "town_only")),
    (r"黄梅村", ("兰坪县", "营盘镇", "黄梅村", "village")),
    (r"营盘", ("兰坪县", "营盘镇", "", "town_only")),
    (r"德胜村|罗古箐", ("兰坪县", "通甸镇", "德胜村（罗古箐）", "village")),
    (r"通甸", ("兰坪县", "通甸镇", "", "town_only")),
    (r"三角河", ("兰坪县", "石登乡", "三角河村", "village")),
    (r"石登", ("兰坪县", "石登乡", "", "town_only")),
    (r"中排", ("兰坪县", "中排乡", "", "town_only")),
    (r"共兴村", ("兰坪县", "河西乡", "共兴村", "village")),
    (r"啦井", ("兰坪县", "啦井镇", "", "town_only")),
    (r"兰坪|拉玛人", ("兰坪县", "", "", "county_only")),
    (r"萂村", ("宾川县", "大营镇", "萂村", "village")),
    (r"黑家邑", ("宾川县", "大营镇", "萂村（黑家邑）", "village")),
    (r"沙址", ("宾川县", "鸡足山镇", "沙址村（白草龙/寺前）", "village")),
    (r"鸡足山", ("宾川县", "鸡足山镇", "", "town_only")),
    (r"宾川", ("宾川县", "", "", "county_only")),
    (r"文盛街|大寺街", ("弥渡县", "密祉镇", "文盛街（大寺街）", "village")),
    (r"巡捕村|莲峰", ("弥渡县", "密祉镇", "巡捕村", "village")),
    (r"密祉|弥祉", ("弥渡县", "密祉镇", "", "town_only")),
    (r"大营村|七宣|大营社区", ("祥云县", "禾甸镇", "大营村（七宣）", "village")),
    (r"禾甸", ("祥云县", "禾甸镇", "", "town_only")),
    (r"米甸", ("祥云县", "米甸镇", "", "town_only")),
    (r"祥云", ("祥云县", "", "", "county_only")),
    (r"巍山古城|南诏镇|南诏古街|南诏文化广场", ("巍山县", "南诏镇", "", "town_only")),
    (r"绣苍洱|上海国际时尚周|时尚周", ("巍山县", "", "", "county_only")),
    (r"巍山", ("巍山县", "", "", "county_only")),
    (r"苍山西镇", ("漾濞县", "苍山西镇", "", "town_only")),
    (r"平坡村|平坡完小", ("漾濞县", "平坡镇", "平坡村", "village")),
    (r"平坡", ("漾濞县", "平坡镇", "", "town_only")),
    (r"漾濞", ("漾濞县", "", "", "county_only")),
    (r"博南", ("永平县", "博南镇", "", "town_only")),
    (r"永平", ("永平县", "", "", "county_only")),
    (r"阿石寨", ("保山市（州外）", "阿石寨", "", "out_prov")),
    (r"九河", ("玉龙县（州外）", "九河白族乡", "", "out_prov")),
    (r"大理府|Tali Fu", ("大理市", "", "", "county_only")),
    (r"南門施粥廠|北門施粥廠|女子學校|釐金|大理·", ("大理市", "", "", "county_only")),
    (r"雲南省|云南省", ("州外·省域未记（州外）", "", "", "out_prov")),
    (r"未注|未证|原文未|展品来源村籍缺|村籍缺", ("未注", "", "", "unattributed")),
    (r"大理", ("大理州（县级未落）", "", "", "county_only")),
]
LOC_RE = [(re.compile(p), v) for p, v in LOC_RULES]
# 县级代码（部分轮次用英文码）
COUNTY_CODE = {
    "binchuan": "宾川县", "midu": "弥渡县", "xiangyun": "祥云县", "weishan": "巍山县",
    "yangbi": "漾濞县", "yongping": "永平县", "jianchuan": "剑川县", "heqing": "鹤庆县",
    "eryuan": "洱源县", "yunlong": "云龙县", "lanping": "兰坪县", "dalishi": "大理市",
    "dali": "大理市", "baoshan": "保山市（州外）", "yulong": "玉龙县（州外）",
}

# 村/镇列里的非村名串 → 规范落位（三元组输入时使用）
VILLAGE_FIX = {
    "沙址村委会（白草龙村/寺前村）": ("沙址村（白草龙/寺前）", "village"),
    "沙址村": ("沙址村（白草龙/寺前）", "village"),
    "鸡足山（香会街/石钟寺/祝圣寺一带）": ("", "town_only"),
    "文盛街/大寺街": ("文盛街（大寺街）", "village"),
    "文盛街": ("文盛街（大寺街）", "village"),
    "莲峰村委会巡捕村": ("巡捕村", "village"),
    "巍山古城（南诏文化广场/南诏古街）": ("", "town_only"),
    "巍山县「绣苍洱」特展（上海国际时尚周）": ("", "county_only"),
    "大营社区（七宣等）": ("大营村（七宣）", "village"),
    "大营村": ("大营村（七宣）", "village"),
    "博南文化园": ("", "town_only"),
    "平坡村（平坡完小）": ("平坡村", "village"),
    "凤翔书院（行政村原文未注）": ("", "town_only"),
    "原文未注（图说洱源·林间童趣）": ("", "unattributed"),
    "右所镇（稻田，行政村原文未注）": ("", "town_only"),
    "右所镇（行政村原文未注）": ("", "town_only"),
    "团结村城西组": ("团结村（城西组）", "village"),
    "幸福村西河埂": ("幸福村（西河埂）", "village"),
    "幸福村": ("幸福村（西河埂）", "village"),
    "市集舞台": ("", "county_only"),
    "茄叶村委会": ("茄叶村", "village"),
    "邓川镇（行政村原文未注）": ("", "town_only"),
    "中和村": ("中和村", "village"),
    "松鹤村": ("松鹤村", "village"),
    "腊坪村": ("腊坪村", "village"),
}


def sanitize_triple(county: str, town: str, village: str) -> tuple[str, str, str, str]:
    """三元组（县/镇/村）输入的口径清洗：英文县码转中文、非村名串降级。"""
    c = COUNTY_CODE.get(clean(county), clean(county))
    t = clean(town)
    v = clean(village)
    if v in VILLAGE_FIX:
        v, st = VILLAGE_FIX[v]
        if st == "town_only":
            return c or "未注", t, "", "town_only"
        if st == "county_only":
            return c or "未注", "", "", "county_only"
        if st == "unattributed":
            return "未注", "", "", "unattributed"
    if t and (t.startswith("（出处") or "未注" in t):
        t = ""
    if v and (v.startswith(c) or "特展" in v or "文化园" in v or "古城" in v or "香会街" in v):
        v = ""
    if v and ("镇" in v or "乡" in v or "街道" in v) and "村" not in v and "社区" not in v:
        if not t:
            t = v
        v = ""
    if v:
        return c or "未注", t, v, ("village" if t else "village_noplace")
    if t:
        return c or "未注", t, "", "town_only"
    return c or "未注", "", "", "county_only"


# ---------------------------------------------------------------- 支系登记表
# 35 支系表（data/branches.csv）逐条落位；镇级多镇并存者不回填单镇，避免误配。
BRANCH_TABLE: dict[str, tuple[str, str, str, str]] = {
    "baoshan-ashizhai": ("保山市（州外）", "阿石寨", "", "out_prov"),
    "binchuan": ("宾川县", "", "", "county_only"),
    "dali-haidong": ("大理市", "海东镇", "", "town_only"),
    "dali-shangguan": ("大理市", "", "", "county_only"),
    "dali-wase": ("大理市", "挖色镇", "", "town_only"),
    "dali-xizhou": ("大理市", "喜洲镇", "", "town_only"),
    "dali-yinqiao": ("大理市", "", "", "county_only"),
    "dali-yunnan": ("大理州（县级未落）", "", "", "county_only"),
    "dali-zhoucheng": ("大理市", "喜洲镇", "周城村", "village"),
    "dalishi": ("大理市", "", "", "county_only"),
    "eryuan": ("洱源县", "", "", "county_only"),
    "eryuan-dengchuan": ("洱源县", "", "", "county_only"),
    "eryuan-fengyu": ("洱源县", "凤羽镇", "", "town_only"),
    "eryuan-laping": ("洱源县", "西山乡", "腊坪村", "village"),
    "eryuan-xishan-qiaohou": ("洱源县", "", "", "county_only"),
    "heqing": ("鹤庆县", "", "", "county_only"),
    "heqing-dianbei": ("鹤庆县", "草海镇", "", "town_only"),
    "heqing-diannan": ("鹤庆县", "金墩乡", "", "town_only"),
    "heqing-liuhe": ("鹤庆县", "", "", "county_only"),
    "jianchuan": ("剑川县", "", "", "county_only"),
    "jianchuan-jinhua": ("剑川县", "金华镇", "", "town_only"),
    "jianchuan-sanhe": ("剑川县", "", "三河村", "village_noplace"),
    "jianchuan-shaxi": ("剑川县", "沙溪镇", "", "town_only"),
    "lanping": ("兰坪县", "", "", "county_only"),
    "lijiang-jiuhe": ("玉龙县（州外）", "九河白族乡", "", "out_prov"),
    "midu": ("弥渡县", "", "", "county_only"),
    "other-counties": ("州内其他县（未录）", "", "", "county_only"),
    "weishan": ("巍山县", "", "", "county_only"),
    "xiangyun": ("祥云县", "", "", "county_only"),
    "yangbi": ("漾濞县", "", "", "county_only"),
    "yunlong": ("云龙县", "", "", "county_only"),
    "yunlong-baishi": ("云龙县", "", "", "county_only"),
    "yunlong-guanping": ("云龙县", "关坪乡", "", "town_only"),
    "yunlong-heibupa": ("云龙县", "", "", "county_only"),
}

BRANCH_EXTRA: dict[str, tuple[str, str, str, str]] = {
    "heqing-caohai": ("鹤庆县", "草海镇", "", "town_only"),
    "heqing-jindun": ("鹤庆县", "金墩乡", "", "town_only"),
    "heqing-countytown": ("鹤庆县", "云鹤镇", "", "town_only"),
    "heqing-unlocated": ("鹤庆县", "", "", "county_only"),
    "dali-xiaguan": ("大理市", "下关街道", "", "town_only"),
    "dali-caocun": ("大理市", "大理镇", "", "town_only"),
    "binchuan-haocun": ("宾川县", "大营镇", "萂村", "village"),
    "binchuan-jizushan": ("宾川县", "鸡足山镇", "", "town_only"),
    "dali-wase-cun": ("大理市", "挖色镇", "", "town_only"),
    "dali-shuanglang": ("大理市", "双廊镇", "", "town_only"),
    "dali-shangguan-jiangwei": ("大理市", "上关镇", "", "town_only"),
    "jianchuan-shaxi-shilong": ("剑川县", "沙溪镇", "石龙村", "village"),
    "jianchuan-shaxi-hualong": ("剑川县", "沙溪镇", "华龙村", "village"),
    "jianchuan-misha-mijing": ("剑川县", "弥沙乡", "弥井村", "village"),
    "jianchuan-dongshan": ("剑川县", "", "", "county_only"),
    "jianchuan-madeng": ("剑川县", "马登镇", "", "town_only"),
    "jianchuan-xiangtu": ("剑川县", "象图乡", "", "town_only"),
    "jianchuan-jinhua-sangling": ("剑川县", "金华镇", "桑岭村", "village"),
    "eryuan-fengyu-villages": ("洱源县", "凤羽镇", "", "town_only"),
    "eryuan-cibihu": ("洱源县", "茈碧湖镇", "", "town_only"),
    "eryuan-yousuo": ("洱源县", "右所镇", "", "town_only"),
    "eryuan-sanying": ("洱源县", "三营镇", "", "town_only"),
    "eryuan-niujie": ("洱源县", "牛街乡", "", "town_only"),
    "eryuan-qiaohou": ("洱源县", "乔后镇", "", "town_only"),
    "eryuan-liantie": ("洱源县", "炼铁乡", "", "town_only"),
    "yunlong-nuodeng": ("云龙县", "诺邓镇", "", "town_only"),
    "yunlong-changxin": ("云龙县", "长新乡", "", "town_only"),
    "yunlong-baofeng": ("云龙县", "宝丰乡", "", "town_only"),
    "yunlong-caojian": ("云龙县", "漕涧镇", "", "town_only"),
    "lanping-jinding": ("兰坪县", "金顶街道", "", "town_only"),
    "lanping-yingpan": ("兰坪县", "营盘镇", "", "town_only"),
    "lanping-tongdian": ("兰坪县", "通甸镇", "", "town_only"),
    "lanping-shideng": ("兰坪县", "石登乡", "", "town_only"),
    "lanping-zhongpai": ("兰坪县", "中排乡", "", "town_only"),
    "lanping-hexi": ("兰坪县", "河西乡", "", "town_only"),
    "lanping-lajing": ("兰坪县", "啦井镇", "", "town_only"),
    "midu-mizhi": ("弥渡县", "密祉镇", "", "town_only"),
    "xiangyun-hedian": ("祥云县", "禾甸镇", "", "town_only"),
    "weishan-nanzhao": ("巍山县", "南诏镇", "", "town_only"),
    "yangbi-cangshanxi": ("漾濞县", "苍山西镇", "", "town_only"),
    "yangbi-pingpo": ("漾濞县", "平坡镇", "", "town_only"),
    "yongping-bonan": ("永平县", "博南镇", "", "town_only"),
    "overseas-museum": ("海外馆藏（州外）", "", "", "overseas"),
    "unattributed": ("未注", "", "", "unattributed"),
    "historical-plate": ("大理市", "", "", "county_only"),
}

BRANCH_NAMES = {
    "base-v2b": "—",
}

BRANCH_TEXT_RULES: list[tuple[str, str]] = [
    (r"周城", "dali-zhoucheng"),
    (r"喜洲|仁里邑", "dali-xizhou"),
    (r"下关", "dali-xiaguan"),
    (r"双廊", "dali-shuanglang"),
    (r"上关|江尾", "dali-shangguan-jiangwei"),
    (r"挖色", "dali-wase-cun"),
    (r"海东", "dali-haidong"),
    (r"湾桥|银桥|马久邑", "dali-yinqiao"),
    (r"才村|龙龛|大理镇", "dali-caocun"),
    (r"萂村|黑家邑", "binchuan-haocun"),
    (r"鸡足山|沙址", "binchuan-jizushan"),
    (r"宾川", "binchuan"),
    (r"石龙", "jianchuan-shaxi-shilong"),
    (r"华龙", "jianchuan-shaxi-hualong"),
    (r"米子坪", "jianchuan-shaxi"),
    (r"沙溪|石宝山", "jianchuan-shaxi"),
    (r"弥井", "jianchuan-misha-mijing"),
    (r"东山", "jianchuan-dongshan"),
    (r"马登", "jianchuan-madeng"),
    (r"象图", "jianchuan-xiangtu"),
    (r"桑岭", "jianchuan-jinhua-sangling"),
    (r"金华", "jianchuan-jinhua"),
    (r"三河", "jianchuan-sanhe"),
    (r"剑川", "jianchuan"),
    (r"甸南|金墩|化龙", "heqing-diannan"),
    (r"甸北|草海|新华", "heqing-dianbei"),
    (r"鹤庆", "heqing"),
    (r"凤羽", "eryuan-fengyu-villages"),
    (r"茈碧湖|松鹤", "eryuan-cibihu"),
    (r"邓川|右所", "eryuan-dengchuan"),
    (r"三营", "eryuan-sanying"),
    (r"牛街", "eryuan-niujie"),
    (r"乔后|西山", "eryuan-xishan-qiaohou"),
    (r"炼铁|茄叶", "eryuan-liantie"),
    (r"洱源", "eryuan"),
    (r"诺邓|天池", "yunlong-nuodeng"),
    (r"长新|大达", "yunlong-changxin"),
    (r"宝丰", "yunlong-baofeng"),
    (r"漕涧", "yunlong-caojian"),
    (r"关坪", "yunlong-guanping"),
    (r"白石", "yunlong-baishi"),
    (r"云龙", "yunlong"),
    (r"金顶", "lanping-jinding"),
    (r"营盘|黄梅", "lanping-yingpan"),
    (r"通甸|罗古箐|德胜", "lanping-tongdian"),
    (r"石登|三角河", "lanping-shideng"),
    (r"中排", "lanping-zhongpai"),
    (r"河西|共兴", "lanping-hexi"),
    (r"啦井", "lanping-lajing"),
    (r"兰坪|拉玛", "lanping"),
    (r"密祉|文盛街", "midu-mizhi"),
    (r"弥渡", "midu"),
    (r"禾甸|七宣|大营", "xiangyun-hedian"),
    (r"祥云", "xiangyun"),
    (r"巍山|南诏", "weishan-nanzhao"),
    (r"苍山西", "yangbi-cangshanxi"),
    (r"平坡", "yangbi-pingpo"),
    (r"漾濞", "yangbi"),
    (r"博南|永平", "yongping-bonan"),
    (r"阿石寨|保山", "baoshan-ashizhai"),
    (r"九河|丽江", "lijiang-jiuhe"),
]
BRANCH_TEXT_RE = [(re.compile(p), bid) for p, bid in BRANCH_TEXT_RULES]

CORE_VILLAGES = {
    "周城村": "verified_branch",
    "新华村": "verified_branch",
    "化龙村": "verified_branch",
    "喜洲村": "binhai_core", "仁里邑村": "binhai_core", "沙坪村": "binhai_core",
    "上关村（江尾街）": "binhai_core", "挖色村": "binhai_core", "大城村": "binhai_core",
    "光邑村": "binhai_core", "海印村": "binhai_core", "古生村": "binhai_core",
    "西城尾村": "binhai_core", "马久邑村": "binhai_core", "城北村": "binhai_core",
    "才村": "binhai_core", "龙龛村": "binhai_core", "桃源村": "binhai_core",
    "康廊村": "binhai_core", "青山村": "binhai_core", "大建旁村": "binhai_core",
    "长育村": "binhai_core", "河尾村": "binhai_core",
    "萂村": "county_core", "萂村（黑家邑）": "county_core", "凤翔村": "county_core",
    "佛堂村": "county_core", "起凤村": "county_core", "松鹤村": "county_core",
    "梨园村": "county_core", "石龙村": "county_core", "弥井村": "county_core",
    "桑岭村": "county_core", "三河村": "county_core", "诺邓村": "county_core",
    "天池村": "county_core", "大达村": "county_core", "关坪村（元里场组）": "county_core",
    "文盛街（大寺街）": "county_core", "沙址村（白草龙/寺前）": "county_core",
    "黄梅村": "county_core", "文兴社区": "county_core", "大营村（七宣）": "county_core",
    "德胜村（罗古箐）": "county_core", "太平村": "county_core", "北衙村": "county_core",
}

ZERO_TARGETS = [
    ("大理市", "喜洲镇", "桃源村", "village", "r13-ba/r14 coverage：蝴蝶会图不计，无日常/赶街"),
    ("大理市", "大理镇", "才村", "village", "r14 coverage：仍 0"),
    ("大理市", "大理镇", "龙龛村", "village", "r14 coverage：仍 0"),
    ("大理市", "挖色镇", "康廊村", "village", "r14 coverage：核定属挖色镇，两轮均无服饰影像"),
    ("大理市", "双廊镇", "青山村", "village", "r14 coverage：上刀山图像村籍未落、服饰不可辨"),
    ("大理市", "上关镇", "河尾村", "village", "r14 coverage：河尾耆老会只有文字"),
    ("洱源县", "三营镇", "", "town_only", "r13-eyuan：庄稼会/集市仅人群远景"),
    ("洱源县", "乔后镇", "", "town_only", "r13-eyuan：仅旧库杂货铺 1 幅"),
    ("洱源县", "茈碧湖镇", "梨园村", "village", "r13-eyuan：梨园村本轮净新 0"),
    ("鹤庆县", "辛屯镇", "", "town_only", "r13-heqing：旧账 5 条，本轮无净新"),
    ("云龙县", "白石镇", "", "town_only", "branches.csv：待考，无影像"),
]


ZERO_NOTE = {(t[0], t[1], t[2]): t[4] for t in ZERO_TARGETS}

# 不是"县"的汇总键：未注桶、海外馆藏桶、全州未落县级桶
NON_COUNTY_KEYS = {"未注", "海外馆藏（州外）", "大理州（县级未落）", "州外·省域未记（州外）", "州内其他县（未录）"}


# ---------------------------------------------------------------- 工具
def rows(path: Path, delimiter: str = ",") -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=delimiter))


def clean(s) -> str:
    return (s or "").strip()


def sha_ok(s) -> str:
    s = clean(s).lower()
    return s if len(s) == 64 else ""


def src_commit(name: str) -> str:
    try:
        return subprocess.run(
            ["git", "-C", str(SRC[name]), "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except Exception:
        return "unknown"


# ---------------------------------------------------------------- 归一化
def norm_occasion(raw: str) -> tuple[str, bool]:
    s = clean(raw)
    if not s:
        return "未注", False
    low = s.lower()
    for token, val in (
        ("funeral", "丧葬/孝服"), ("ritual", "祭仪/供物"), ("wedding", "婚礼/回门"),
        ("post-wedding", "婚礼/回门"), ("festival", "其他节庆"), ("daily", "日常"),
        ("labor", "劳作/工艺"), ("craft", "劳作/工艺"), ("training", "劳作/工艺"),
        ("stage", "表演/舞台"), ("exhibition", "展览/陈列"), ("market_fair", "赶街/集市"),
        ("rice_planting", "栽秧会/开秧门"), ("sanyuejie", "三月街"),
        ("torch_festival", "火把节"), ("raosanling", "绕三灵"),
        ("benzhujie", "本主节/接本主"), ("kaihaijie", "开海节"),
    ):
        if re.fullmatch(token, low):
            return val, True
    if re.search(r"葬|孝服|出殡|送葬|丧", s):
        return "丧葬/孝服", True
    if re.search(r"祭仪|供物|祭祀|祭|上坟|七月半|献", s):
        return "祭仪/供物", True
    if "本主" in s:
        return "本主节/接本主", True
    if "火把" in s:
        return "火把节", True
    if "三月街" in s:
        return "三月街", True
    if re.search(r"绕三灵|绕山林", s):
        return "绕三灵", True
    if re.search(r"栽秧|开秧门|开秧", s):
        return "栽秧会/开秧门", True
    if "开海" in s:
        return "开海节", True
    if re.search(r"婚礼|结婚|上头|回门|订婚|喜宴|打歌|新娘", s):
        return "婚礼/回门", True
    if re.search(r"赶街|集市|早市|街天|赶会|庙会|市集|摆摊|摊", s):
        return "赶街/集市", True
    if re.search(r"展览|陈列|特展|博物馆|展陈|展厅|图录|展品|画册|影会|展示", s):
        return "展览/陈列", True
    if re.search(r"走秀|时装|舞台|演出|表演|音乐会|舞蹈|快闪|巡游|游演|展演|合唱|戏|大家跳", s):
        return "表演/舞台", True
    if re.search(r"刺绣|扎染|布扎|织布|银器|作坊|制作|传习|工艺|培训|教学|抄纸|锻制|劳作|劳动|工坊|绣|体验", s):
        return "劳作/工艺", True
    if re.search(r"节庆|节日|春节|元宵|梨花节|二月会|朝山|香会|小吃节|歌会|四月八|秋千|文化节|艺术周|荷花季|年俗|庄稼会|节", s):
        return "其他节庆", True
    if re.search(r"日常|生活|穿着|便装|家常|田间", s):
        return "日常", True
    return "未注", False


def _age_bucket(n: int) -> str:
    if n <= 3:
        return "0–3"
    if n <= 6:
        return "4–6"
    if n <= 12:
        return "7–12"
    if n <= 17:
        return "13–17"
    if n <= 40:
        return "18–40"
    if n <= 59:
        return "41–59"
    return "60+"


def norm_age(raw: str) -> tuple[str, bool]:
    s = clean(raw)
    if not s or s in {"未注", "未证", "未标", "—", "-", "不适用", "缺"}:
        return "未标", False
    for band in ("0–3", "4–6", "7–12", "13–17", "18–40", "41–59", "60+"):
        if band in s:
            return band, True
    m = re.search(r"([0-9]{1,2})\s*[–\-~至]\s*([0-9]{1,2})\s*岁", s)
    if m:
        return _age_bucket(int(m.group(1))), True
    m = re.search(r"([0-9]{1,2})\s*岁", s)
    if m:
        return _age_bucket(int(m.group(1))), True
    m = re.search(r"(19[0-9]{2}|20[0-9]{2})\s*年", s)
    if m:
        return _age_bucket(2026 - int(m.group(1))), True
    if re.search(r"婴|宝宝|婴儿", s):
        return "0–3", True
    if re.search(r"儿童|孩童|童|小孩|小太子", s):
        return "4–6", True
    if re.search(r"少女|女孩|少年|未通女", s):
        return "13–17", True
    if re.search(r"青年|年轻|younger", s, re.I):
        return "18–40", True
    if re.search(r"中老年|中年", s):
        return "41–59", True
    if re.search(r"老年|老人|七旬|八旬|九旬|奶奶|爷爷|高龄|elder", s):
        return "60+", True
    return "未标", False


def norm_angle(raw: str) -> tuple[str, bool]:
    s = clean(raw)
    if not s or s in {"缺", "—", "-"}:
        return "未注", False
    low = s.lower()
    front = bool(re.search(r"正面|front", low))
    back = bool(re.search(r"背面|back", low))
    side = bool(re.search(r"侧面|侧|side|斜", low))
    if re.search(r"侧背|侧后|侧後|侧面偏背", low):
        back, side = False, True
    present = sum(1 for flag in (front, back, side) if flag)
    if present > 1 and re.search(r"[/／、，或]", s):
        return "未注", False
    if front:
        return "正面", True
    if back:
        return "背面", True
    if side:
        return "侧面", True
    return "未注", False


def resolve_loc(raw: str, *, county: str = "", town: str = "", village: str = "") -> tuple[str, str, str, str]:
    if county or town or village:
        return sanitize_triple(county, town, village)
    s = clean(raw)
    if not s:
        return "未注", "", "", "unattributed"
    for rx, val in LOC_RE:
        if rx.search(s):
            return val
    return "未注", "", "", "unattributed"


def resolve_branch(raw: str) -> str:
    s = clean(raw)
    if not s:
        return ""
    for rx, bid in BRANCH_TEXT_RE:
        if rx.search(s):
            return bid
    return ""


# ---------------------------------------------------------------- 记录
def rec(**kw) -> dict:
    d = dict(
        round="", period="", record_id="", branch_id="", branch_raw="", locality_raw="",
        l1="未注", l2="", l3="", loc_status="unattributed",
        occasion="未注", occasion_raw="", occasion_attested=0,
        age_band="未标", age_raw="", age_attested=0,
        angle="未注", view_raw="", angle_attested=0,
        grade="", grade_source="", counted=0, count_reason="", sha256="", dup_of="",
        person="", kind="",
    )
    d.update(kw)
    return d


# ---------------------------------------------------------------- 适配器
def load_base() -> list[dict]:
    out = []
    for x in rows(P_IMG_LEDGER):
        if clean(x["ledger_class"]) == "analysis_only_not_matrix":
            continue
        branch = clean(x["branch"])
        bid = branch if branch in BRANCH_TABLE or branch in BRANCH_EXTRA else resolve_branch(branch)
        loc = BRANCH_TABLE.get(bid) or BRANCH_EXTRA.get(bid) or ("未注", "", "", "unattributed")
        occ, occ_att = norm_occasion(x["occasion"])
        age, age_att = norm_age(x["age_attested"])
        ang, ang_att = norm_angle(x["view"])
        out.append(rec(
            round=clean(x["round"]) or "base-v2b", period="base-v2b", record_id=clean(x["record_id"]), branch_id=bid,
            branch_raw=branch, locality_raw="", l1=loc[0], l2=loc[1], l3=loc[2],
            loc_status=loc[3], occasion=occ, occasion_raw=clean(x["occasion"]),
            occasion_attested=int(occ_att), age_band=age, age_raw=clean(x["age_attested"]),
            age_attested=int(age_att), angle=ang, view_raw=clean(x["view"]),
            angle_attested=int(ang_att), counted=1,
            count_reason="base-v2b 固定索引已计数",
            sha256=sha_ok(x["sha256_declared"]) or sha_ok(x["sha256_recomputed"]),
            person=clean(x["person_or_object"]), kind=clean(x["kind_original"]),
        ))
    return out


def load_jianchuan() -> list[dict]:
    out = []
    for x in rows(P_JIAN):
        loc = resolve_loc(x["locality"])
        occ, occ_att = norm_occasion(x["occasion"])
        age, age_att = norm_age(x["age"])
        ang, ang_att = norm_angle(x["view"])
        out.append(rec(
            round="r13-jianchuan", record_id=clean(x["record_id"]),
            branch_id=resolve_branch(x["branch"]), branch_raw=clean(x["branch"]),
            locality_raw=clean(x["locality"]), l1=loc[0], l2=loc[1], l3=loc[2], loc_status=loc[3],
            occasion=occ, occasion_raw=clean(x["occasion"]), occasion_attested=int(occ_att),
            age_band=age, age_raw=clean(x["age"]), age_attested=int(age_att),
            angle=ang, view_raw=clean(x["view"]), angle_attested=int(ang_att),
            counted=1, count_reason="r13-jianchuan 净新 54（README）",
            sha256=sha_ok(x["sha256"]), person=clean(x["person_or_object"]),
            kind=clean(x["kind"]),
        ))
    return out


def load_heqing() -> list[dict]:
    out = []
    for x in rows(P_HEQ):
        loc = resolve_loc(x["locality"])
        occ, occ_att = norm_occasion(x["occasion"])
        age, age_att = norm_age(x["age"])
        ang, ang_att = norm_angle(x["view"])
        out.append(rec(
            round="r13-heqing", record_id=clean(x["record_id"]),
            branch_id=resolve_branch(x["branch"]), branch_raw=clean(x["branch"]),
            locality_raw=clean(x["locality"]), l1=loc[0], l2=loc[1], l3=loc[2], loc_status=loc[3],
            occasion=occ, occasion_raw=clean(x["occasion"]), occasion_attested=int(occ_att),
            age_band=age, age_raw=clean(x["age"]), age_attested=int(age_att),
            angle=ang, view_raw=clean(x["view"]), angle_attested=int(ang_att),
            counted=1, count_reason="r13-heqing 净新 24（README）",
            sha256=sha_ok(x["sha256"]), person=clean(x["person_or_object"]),
            kind=clean(x["kind"]),
        ))
    return out


def load_eyuan() -> list[dict]:
    out = []
    for x in rows(P_EYUAN):
        loc = resolve_loc("", county="洱源县", town=x["township"], village=x["village"])
        bid = resolve_branch(clean(x["township"]) + clean(x["village"]))
        occ, occ_att = norm_occasion(x["occasion"])
        counted = 1 if clean(x["duplicate_status"]) == "net-new" else 0
        out.append(rec(
            round="r13-eyuan", record_id=clean(x["record_id"]), branch_id=bid, branch_raw="",
            locality_raw=f"{clean(x['township'])}/{clean(x['village'])}",
            l1=loc[0], l2=loc[1], l3=loc[2], loc_status=loc[3],
            occasion=occ, occasion_raw=clean(x["occasion"]), occasion_attested=int(occ_att),
            counted=counted,
            count_reason="r13-eyuan 净新 68（README）" if counted else "非净新",
            sha256=sha_ok(x["sha256"]), grade=clean(x["evidence_grade"]),
            grade_source="explicit" if clean(x["evidence_grade"]) else "",
            person=clean(x["subject"]), kind=clean(x["kind"]),
        ))
    return out


def load_yunlong() -> list[dict]:
    ev = {clean(x["cid"]): x for x in rows(P_YUNLONG_EV)}
    out = []
    for x in rows(P_YUNLONG_REV):
        tier = clean(x["tier"])
        if clean(x["review_include"]) != "yes":
            continue
        raw = clean(x["village_basis"]) or clean(x["township"])
        loc = resolve_loc(raw)
        if loc[3] == "unattributed":
            loc = resolve_loc("", town=x["township"], village="")
        bid = resolve_branch(clean(x["township"]) + clean(x["village_basis"]))
        occ, occ_att = norm_occasion(raw + " " + clean(x["caption_review"]))
        e = ev.get(clean(x["cid"]), {})
        out.append(rec(
            round="r13-yunlong-lanping", record_id=clean(x["cid"]), branch_id=bid,
            branch_raw=clean(x["township"]), locality_raw=raw,
            l1=loc[0], l2=loc[1], l3=loc[2], loc_status=loc[3],
            occasion=occ, occasion_raw=raw, occasion_attested=int(occ_att),
            counted=1 if tier == "A" else 0,
            count_reason=("r13-yunlong-lanping A 级净新 94（README）" if tier == "A"
                          else "B 级：同场多族/族别未逐图注明，按本轮口径不计净新"),
            sha256=sha_ok(e.get("sha256", "")), person="",
            kind=clean(e.get("family_id", "")) or "公开页图",
        ))
    return out


def load_south() -> list[dict]:
    ev = {clean(x["record_id"]): x for x in rows(P_SOUTH_EV)}
    out = []
    for x in rows(P_SOUTH_DELTA):
        if clean(x["net_new"]) != "1":
            continue
        e = ev.get(clean(x["record_id"]), {})
        loc = resolve_loc("", county=e.get("county", ""), town=e.get("township", ""), village=e.get("village", ""))
        bid = resolve_branch(clean(e.get("branch", "")) + clean(e.get("county", "")))
        occ, occ_att = norm_occasion(e.get("occasion", ""))
        ang, ang_att = norm_angle(e.get("view", ""))
        att = clean(e.get("attest_level", ""))
        out.append(rec(
            round="r13-south-counties", record_id=clean(x["record_id"]), branch_id=bid,
            branch_raw=clean(e.get("branch", "")), locality_raw=clean(e.get("village", "")),
            l1=loc[0], l2=loc[1], l3=loc[2], loc_status=loc[3],
            occasion=occ, occasion_raw=clean(e.get("occasion", "")), occasion_attested=int(occ_att),
            age_band=norm_age(e.get("age_attested", ""))[0], age_raw=clean(e.get("age_attested", "")),
            age_attested=int(norm_age(e.get("age_attested", ""))[1]),
            angle=ang, view_raw=clean(e.get("view", "")), angle_attested=int(ang_att),
            counted=1, count_reason="r13-south-counties 净新 62（README）",
            sha256=sha_ok(e.get("sha256", "")),
            grade={"A": "A", "B": "B"}.get(att, "C"), grade_source="explicit",
            person=clean(e.get("person_or_object", "")), kind=clean(e.get("source_family", "")),
        ))
    return out


def _dali_ba_delta(path: Path, rnd: str, ev_path: Path, reason: str) -> list[dict]:
    ev = {clean(x["record_id"]): x for x in rows(ev_path)}
    out = []
    for x in rows(path):
        if clean(x["net_new"]) != "1":
            continue
        e = ev.get(clean(x["record_id"]), {})
        loc = resolve_loc(x["locality"])
        bid = resolve_branch(clean(e.get("branch", "")) or clean(x["locality"]))
        occ, occ_att = norm_occasion(x["occasion"])
        view = clean(e.get("view", ""))
        ang, ang_att = norm_angle(view)
        age, age_att = norm_age(e.get("age", ""))
        grade = clean(x.get("evidence_grade", ""))
        out.append(rec(
            round=rnd, record_id=clean(x["record_id"]), branch_id=bid,
            branch_raw=clean(e.get("branch", "")), locality_raw=clean(x["locality"]),
            l1=loc[0], l2=loc[1], l3=loc[2], loc_status=loc[3],
            occasion=occ, occasion_raw=clean(x["occasion"]), occasion_attested=int(occ_att),
            age_band=age, age_raw=clean(e.get("age", "")), age_attested=int(age_att),
            angle=ang, view_raw=view, angle_attested=int(ang_att),
            counted=1, count_reason=reason, sha256=sha_ok(x["sha256"]),
            grade=grade, grade_source="explicit" if grade else "",
            person=clean(e.get("person_or_object", "")), kind=clean(e.get("kind", "")),
        ))
    return out


def load_r15() -> list[dict]:
    ev = {clean(x["record_id"]): x for x in rows(P_R15_EV)}
    out = []
    for x in rows(P_R15_DELTA):
        e = ev.get(clean(x["record_id"]), {})
        loc = resolve_loc(x["locality"])
        bid = resolve_branch(clean(x["branch"]))
        occ, occ_att = norm_occasion(e.get("occasion", ""))
        age, age_att = norm_age(e.get("age_band", ""))
        if age == "未标":
            age, age_att = norm_age(e.get("age", ""))
        ang, ang_att = norm_angle(e.get("view", ""))
        out.append(rec(
            round="r15-age-ceremony", record_id=clean(x["record_id"]), branch_id=bid,
            branch_raw=clean(x["branch"]), locality_raw=clean(x["locality"]),
            l1=loc[0], l2=loc[1], l3=loc[2], loc_status=loc[3],
            occasion=occ, occasion_raw=clean(e.get("occasion", "")), occasion_attested=int(occ_att),
            age_band=age, age_raw=clean(e.get("age", "")), age_attested=int(age_att),
            angle=ang, view_raw=clean(e.get("view", "")), angle_attested=int(ang_att),
            counted=1, count_reason="r15-age-ceremony 净新 46（README）",
            sha256=sha_ok(x["sha256"]), grade=clean(x["evidence_grade"]),
            grade_source="explicit" if clean(x["evidence_grade"]) else "",
            person=clean(e.get("person_or_object", "")), kind=clean(x["kind"]),
        ))
    return out


def load_r9() -> list[dict]:
    over = {clean(x["record_id"]): clean(x.get("is_bai_after", "")) for x in rows(P_R9B_REV)}
    if P_R9B_SUPP.exists():
        for x in rows(P_R9B_SUPP):
            k = clean(x["record_id"])
            if clean(x.get("is_bai_after", "")):
                over[k] = clean(x["is_bai_after"])
    out = []
    for x in rows(P_R9_EV):
        ds = clean(x["dedup_status"])
        if ds not in {"new", "suspect-near"}:
            continue
        is_bai = over.get(clean(x["record_id"])) or clean(x["is_bai"])
        counted = 1 if is_bai == "是" else 0
        out.append(rec(
            round="overseas-r9", record_id=clean(x["record_id"]), branch_id="overseas-museum",
            branch_raw=clean(x["institution"]), locality_raw=clean(x["institution"]),
            l1="海外馆藏（州外）", l2="", l3="", loc_status="overseas",
            counted=counted,
            count_reason=("overseas-r9 白族可归（is_bai=是）" if counted
                          else f"overseas-r9 净新但族属={is_bai}，不入白族矩阵"),
            sha256=sha_ok(x["sha256"]), grade="D", grade_source="derived",
            person=clean(x["title_orig"]), kind=clean(x["ethnic_group"]),
        ))
    return out


def load_plates() -> list[dict]:
    rev = {clean(x["plate_id"]): x for x in rows(P_PLATES_REV)}
    out = []
    for x in rows(P_PLATES):
        if clean(x["net_new"]) != "1":
            continue
        loc = resolve_loc(x["locale_norm"])
        age, age_att = norm_age(x["age_attested"])
        out.append(rec(
            round="texts-r14-plates", record_id=clean(x["plate_id"]), branch_id="historical-plate",
            branch_raw=clean(x["branch_scope"]), locality_raw=clean(x["locale_norm"]),
            l1=loc[0], l2=loc[1], l3=loc[2], loc_status=loc[3],
            occasion="展览/陈列", occasion_raw="历史图版（图录/画册）", occasion_attested=1,
            age_band=age, age_raw=clean(x["age_attested"]), age_attested=int(age_att),
            counted=1, count_reason="texts-r14-plates 净新图版 9（README）",
            sha256=sha_ok(x["sha256"]), grade=clean(x["evidence_grade"]),
            grade_source="explicit" if clean(x["evidence_grade"]) else "",
            person=clean(x["subject_depicted"]), kind="historical-plate",
        ))
    return out


def load_r12() -> list[dict]:
    ev = {clean(x["record_id"]): x for x in rows(P_R12_EV)}
    out = []
    for x in rows(P_R12_DELTA):
        e = ev.get(clean(x["record_id"]), {})
        loc = resolve_loc(x["locality"])
        bid = resolve_branch(clean(x["branch"]))
        occ, occ_att = norm_occasion(e.get("occasion", ""))
        ang, ang_att = norm_angle(x["view"])
        age, age_att = norm_age(e.get("age", ""))
        out.append(rec(
            round="round12", record_id=clean(x["record_id"]), branch_id=bid,
            branch_raw=clean(x["branch"]), locality_raw=clean(x["locality"]),
            l1=loc[0], l2=loc[1], l3=loc[2], loc_status=loc[3],
            occasion=occ, occasion_raw=clean(e.get("occasion", "")), occasion_attested=int(occ_att),
            age_band=age, age_raw=clean(e.get("age", "")), age_attested=int(age_att),
            angle=ang, view_raw=clean(x["view"]), angle_attested=int(ang_att),
            counted=1, count_reason="round12 净新 54（README）",
            sha256=sha_ok(x["sha256"]), person=clean(x["person_or_object"]),
            kind=clean(x["kind"]),
        ))
    return out


ROUND_SEQ = [
    "round12", "r13-jianchuan", "r13-heqing", "r13-eyuan",
    "r13-south-counties", "r13-dali-ba", "r13-yunlong-lanping",
    "r14-dali-ba-holes", "r15-age-ceremony", "overseas-r9", "texts-r14-plates",
]
PUBLISHED_NET_NEW = {
    "base-v2b": 1218, "round12": 54, "r13-jianchuan": 54, "r13-heqing": 24,
    "r13-eyuan": 68, "r13-south-counties": 62, "r13-dali-ba": 70,
    "r13-yunlong-lanping": 94, "r14-dali-ba-holes": 38, "r15-age-ceremony": 46,
    "overseas-r9": 19, "texts-r14-plates": 9,
}
ROUND_NOTES = {
    "base-v2b": "docs/atlas-index-v2b/image-ledger.csv（固定索引 1218，analysis_only 38 不计）",
    "round12": "atlas-collection@docs/atlas-collection-round12",
    "r13-jianchuan": "atlas-collection@docs/atlas-collection-r13-jianchuan",
    "r13-heqing": "atlas-collection-r7@docs/atlas-collection-r13-heqing",
    "r13-eyuan": "atlas-archive-r8@docs/atlas-collection-r13-eyuan/evidence",
    "r13-south-counties": "atlas-index-r2@docs/atlas-collection-r13-south-counties",
    "r13-dali-ba": "atlas-evidence-index@docs/atlas-collection-r13-dali-ba",
    "r13-yunlong-lanping": "atlas-texts-r8@docs/atlas-collection-r13-yunlong-lanping（仅 tier=A 的 94；B 级 35 不计）",
    "r14-dali-ba-holes": "atlas-collection-r7@docs/atlas-collection-r14-dali-ba-holes",
    "r15-age-ceremony": "atlas-collection@docs/atlas-collection-r15-age-ceremony",
    "overseas-r9": "atlas-overseas-r8@docs/atlas-overseas-r9 + r9b 族属回写；README 124 中仅 is_bai=是 19 幅入白族矩阵",
    "texts-r14-plates": "atlas-texts-r8@docs/atlas-texts-r14-plates",
}


# ---------------------------------------------------------------- 构建
def load_lit() -> dict[str, int]:
    out: dict[str, int] = collections.Counter()
    if P_LIT_BRANCH.exists():
        for x in rows(P_LIT_BRANCH, delimiter="\t"):
            out[clean(x["branch_id"])] += 1
    return dict(out)


def assign_grades(recs: list[dict]) -> None:
    for r in recs:
        if r["grade"] and r["grade_source"] == "explicit":
            continue
        v = r["loc_status"] in {"village", "village_noplace"}
        vd = v and bool(clean(r["locality_raw"]))
        t = r["loc_status"] == "town_only" and bool(r["l2"])
        b = r["branch_id"] not in {"", "unattributed", "overseas-museum", "historical-plate"}
        o = r["occasion"] != "未注"
        if vd and b and o:
            g = "A"
        elif (vd and (b or o)) or (v and b and o):
            g = "B"
        elif (t or r["loc_status"] == "county_only") and (b or o) or (v and (b or o)):
            g = "C"
        else:
            g = "D"
        r["grade"] = g
        r["grade_source"] = "derived"


def dedupe_sha(recs: list[dict]) -> dict:
    seen: dict[str, str] = {}
    stats = collections.Counter()
    for r in recs:
        if not r["counted"]:
            continue
        s = r["sha256"]
        if not s:
            stats["no_sha"] += 1
            continue
        if s in seen:
            r["counted"] = 0
            r["dup_of"] = seen[s]
            r["count_reason"] = f"全局 SHA 重复：并入 {seen[s]}"
            stats["dup"] += 1
        else:
            seen[s] = r["record_id"]
            stats["unique"] += 1
    return {"unique_sha": len(seen), **stats}


BASE_ROUND_VALUES = {"round3", "round4", "round5", "round6", "round7", "round8", "round9",
                    "round10", "round11", "texts-r8", "texts-r8b", "archive-r8", "overseas-r8",
                    "supplements-diannan-zhoucheng", "supplements-binchuan-wase", "tier-a-supplement"}


def build() -> dict:
    recs: list[dict] = []
    recs += load_base()
    recs += load_r12()
    recs += load_jianchuan()
    recs += load_heqing()
    recs += load_eyuan()
    recs += load_south()
    recs += _dali_ba_delta(P_DALIBA_DELTA, "r13-dali-ba", P_DALIBA_EV, "r13-dali-ba 净新 70（README）")
    recs += load_yunlong()
    recs += _dali_ba_delta(P_R14_DELTA, "r14-dali-ba-holes", P_R14_EV, "r14-dali-ba-holes 净新 38（README）")
    recs += load_r15()
    recs += load_r9()
    recs += load_plates()
    for r in recs:
        if not r["period"]:
            r["period"] = "base-v2b" if r["round"] in BASE_ROUND_VALUES else r["round"]
    assign_grades(recs)
    sha_stats = dedupe_sha(recs)

    # 轮次账：published vs 本账计入
    by_round = collections.Counter()
    for r in recs:
        if r["counted"]:
            by_round[r["period"]] += 1
    round_rows = []
    for rnd in ["base-v2b"] + ROUND_SEQ:
        counted = by_round.get(rnd, 0)
        pub = PUBLISHED_NET_NEW.get(rnd)
        round_rows.append({
            "round": rnd, "counted": counted, "published": pub,
            "delta": "" if pub is None else counted - pub, "note": ROUND_NOTES[rnd],
        })

    # 地点登记：observed + zero targets + 固定桶
    locs = collections.OrderedDict()
    for r in recs:
        key = (r["l1"], r["l2"], r["l3"])
        locs.setdefault(key, {"status": r["loc_status"], "sources": set()})
        locs[key]["sources"].add(r["round"])
        rank = {"village": 0, "village_noplace": 0, "town_only": 1, "county_only": 2,
                "out_prov": 2, "unattributed": 3, "overseas": 3}
        if rank[r["loc_status"]] < rank[locs[key]["status"]]:
            locs[key]["status"] = r["loc_status"]
    for l1, l2, l3, st, _src in ZERO_TARGETS:
        locs.setdefault((l1, l2, l3), {"status": st, "sources": {"zero-target"}})
    locs.setdefault(("未注", "", ""), {"status": "unattributed", "sources": {"rule"}})

    # 未注/未挂靠桶：单列（不进入任何村的分子）
    lit = load_lit()
    village_loc = {}
    for key, meta in locs.items():
        if meta["status"] in ("village", "village_noplace") and key[2]:
            village_loc[key] = meta

    # 六维矩阵
    agg = collections.defaultdict(lambda: collections.Counter())
    rounds_by_cell = collections.defaultdict(set)
    for r in recs:
        if not r["counted"]:
            continue
        key = (r["l1"], r["l2"], r["l3"], r["occasion"], r["age_band"], r["angle"])
        agg[key]["n"] += 1
        agg[key][r["grade"]] += 1
        rounds_by_cell[key].add(r["round"])

    cells = []
    by_bucket = collections.Counter()
    evidence_cells = 0
    zero_cells = 0
    for key, meta in locs.items():
        l1, l2, l3 = key
        bucket = ("village" if meta["status"] in ("village", "village_noplace")
                  else meta["status"])
        for occ in OCCASIONS:
            for age in AGES:
                for ang in ANGLES:
                    c = agg.get((l1, l2, l3, occ, age, ang), {})
                    n = c.get("n", 0)
                    by_bucket[bucket] += 1
                    if n:
                        evidence_cells += 1
                    else:
                        zero_cells += 1
                    cells.append({
                        "location_level1": l1, "location_level2": l2, "location_level3": l3,
                        "location_key": "|".join(key), "bucket": bucket,
                        "out_of_prefecture": "yes" if ("州外" in l1) else "no",
                        "occasion": occ, "age_band": age, "angle": ang,
                        "net_new_count": n,
                        "grade_A": c.get("A", 0), "grade_B": c.get("B", 0),
                        "grade_C": c.get("C", 0), "grade_D": c.get("D", 0),
                        "grade_unrated": n - sum(c.get(g, 0) for g in GRADES),
                        "rounds": ",".join(sorted(rounds_by_cell.get((l1, l2, l3, occ, age, ang), set()))),
                        "cell_state": "filled" if n else "zero",
                    })

    # 村×场合 全零块与价值排序
    village_total = collections.Counter()
    village_occ = collections.Counter()
    for r in recs:
        if not r["counted"]:
            continue
        k = (r["l1"], r["l2"], r["l3"])
        village_total[k] += 1
        village_occ[(k, r["occasion"])] += 1

    r12_villages = set()
    for r in recs:
        if r["round"] == "round12" and r["counted"]:
            r12_villages.add((r["l1"], r["l2"], r["l3"]))

    branch_of_village = {}
    for r in recs:
        if r["loc_status"] in ("village", "village_noplace") and r["branch_id"] \
                and r["branch_id"] not in {"unattributed", "overseas-museum", "historical-plate"}:
            k = (r["l1"], r["l2"], r["l3"])
            branch_of_village.setdefault(k, collections.Counter())[r["branch_id"]] += 1

    gaps = []
    for key, meta in village_loc.items():
        l1, l2, l3 = key
        core = CORE_VILLAGES.get(l3)
        bid = ""
        if key in branch_of_village:
            bid = branch_of_village[key].most_common(1)[0][0]
        lit_n = lit.get(bid, 0)
        v_total = village_total.get(key, 0)
        for occ in OCCASIONS:
            if occ == "未注":
                continue
            if village_occ.get((key, occ), 0) > 0:
                continue
            if not occ_applicable(occ, l1, l2):
                continue
            r12_hit = 1 if occ in R12_OCCASIONS else 0
            r12_village_hit = 1 if (key in r12_villages and occ in R12_OCCASIONS) else 0
            thin_bonus = 10 if v_total == 0 else (5 if v_total <= 3 else 0)
            score = (40 * (1 if core else 0)
                     + min(24, lit_n)
                     + thin_bonus
                     + OCCASION_WEIGHT.get(occ, 0)
                     - (12 if r12_hit else 0)
                     - (6 if r12_village_hit else 0))
            gaps.append({
                "county": l1, "town": l2, "village": l3, "occasion": occ,
                "village_covered_occasions": len({o for o in OCCASIONS
                                                  if o != "未注" and village_occ.get((key, o), 0) > 0}),
                "core": "yes" if core else "no", "core_reason": core or "",
                "branch_id": bid, "lit_count": lit_n,
                "village_images_total": v_total,
                "thin_bonus": thin_bonus,
                "r12_occasion_hit": "yes" if r12_hit else "no",
                "zero_note": ZERO_NOTE.get(key, ""),
                "zero_subcells": 32,
                "priority_score": score,
                "priority_tier": ("P1" if score >= 60 else "P2" if score >= 40 else "P3" if score >= 20 else "P4"),
            })
    gaps.sort(key=lambda g: (-g["priority_score"], -int(g["core"] == "yes"),
                             -g["lit_count"], g["village_images_total"],
                             g["county"], g["village"], OCCASIONS.index(g["occasion"])))
    blocks_per_village = collections.Counter((g["county"], g["town"], g["village"]) for g in gaps)
    for i, g in enumerate(gaps, 1):
        g["priority_rank"] = i
        g["village_zero_blocks"] = blocks_per_village[(g["county"], g["town"], g["village"])]

    # 村×场合块（场合经地域适用性过滤后的分母）
    blocks_total = collections.Counter()
    blocks_covered = collections.Counter()
    for key in village_loc:
        for occ in OCCASIONS:
            if occ == "未注" or not occ_applicable(occ, key[0], key[1]):
                continue
            blocks_total[key] += 1
            if village_occ.get((key, occ), 0) > 0:
                blocks_covered[key] += 1

    # 地点级聚合（县/支系汇总复用）
    loc_img = collections.Counter()
    loc_grade = collections.defaultdict(collections.Counter)
    loc_occ = collections.defaultdict(set)
    loc_age = collections.defaultdict(set)
    loc_ang = collections.defaultdict(collections.Counter)
    loc_cell = collections.Counter()
    branch_of_loc = collections.defaultdict(collections.Counter)
    for r in recs:
        if not r["counted"]:
            continue
        k = (r["l1"], r["l2"], r["l3"])
        loc_img[k] += 1
        loc_grade[k][r["grade"]] += 1
        if r["occasion"] != "未注":
            loc_occ[k].add(r["occasion"])
        if r["age_band"] != "未标":
            loc_age[k].add(r["age_band"])
        if r["angle"] != "未注":
            loc_ang[k][r["angle"]] += 1
        if r["branch_id"]:
            branch_of_loc[k][r["branch_id"]] += 1
    for c in cells:
        if c["net_new_count"]:
            loc_cell[c["location_key"]] += 1

    def agg_keys(keys) -> dict:
        keys = list(keys)
        occs: set[str] = set()
        ages: set[str] = set()
        grades = collections.Counter()
        ang = collections.Counter()
        for k in keys:
            occs |= loc_occ[k]
            ages |= loc_age[k]
            grades.update(loc_grade[k])
            ang.update(loc_ang[k])
        btot = sum(blocks_total.get(k, 0) for k in keys)
        bcov = sum(blocks_covered.get(k, 0) for k in keys)
        cells_t = len(keys) * len(OCCASIONS) * len(AGES) * len(ANGLES)
        filled = sum(loc_cell["|".join(k)] for k in keys)
        return {
            "villages_in_scope": sum(1 for k in keys if k in village_loc),
            "villages_with_images": sum(1 for k in keys if loc_img[k] > 0
                                        and k in village_loc),
            "images_counted": sum(loc_img[k] for k in keys),
            "cells_total": cells_t, "cells_evidence": filled,
            "cell_coverage_pct": round(100 * filled / cells_t, 1) if cells_t else 0,
            "blocks_total": btot, "blocks_covered": bcov,
            "block_coverage_pct": round(100 * bcov / btot, 1) if btot else 0,
            "occasions_covered": len(occs), "ages_covered": len(ages),
            "angle_front": ang["正面"], "angle_side": ang["侧面"], "angle_back": ang["背面"],
            "grade_A": grades["A"], "grade_B": grades["B"],
            "grade_C": grades["C"], "grade_D": grades["D"],
            "zero_occasions": [o for o in OCCASIONS if o != "未注" and o not in occs],
        }

    bmeta = dict(BRANCH_TABLE)
    bmeta.update(BRANCH_EXTRA)
    bnames = {clean(x["branch"]): clean(x["name"]) for x in rows(P_BRANCHES)}

    counties = sorted({k[0] for k in loc_img} | {k[0] for k in village_loc})
    summary_rows = []
    for county in counties:
        keys = [k for k in set(loc_img) | set(village_loc) if k[0] == county]
        row = agg_keys(keys)
        row.update({
            "row_kind": "county", "key": county, "name": county, "county": county,
            "out_of_prefecture": "yes" if "州外" in county else "no",
            "rankable": "no" if county in NON_COUNTY_KEYS else "yes",
            "lit_count": sum(lit.get(b, 0) for k in keys for b in ([
                branch_of_loc[k].most_common(1)[0][0]] if k in branch_of_loc else [])),
            "top_zero_occasions": "|".join(row.pop("zero_occasions")[:4]),
        })
        summary_rows.append(row)

    branch_keys: dict[str, set] = collections.defaultdict(set)
    branch_img: collections.Counter = collections.Counter()
    for r in recs:
        if not r["counted"] or not r["branch_id"]:
            continue
        branch_keys[r["branch_id"]].add((r["l1"], r["l2"], r["l3"]))
        branch_img[r["branch_id"]] += 1
    for bid in sorted(branch_keys, key=lambda b: -branch_img[b]):
        row = agg_keys(sorted(branch_keys[bid]))
        row.update({
            "row_kind": "branch", "key": bid,
            "name": bnames.get(bid, bid), "county": bmeta.get(bid, ("", "", "", ""))[0],
            "out_of_prefecture": "yes" if "州外" in bmeta.get(bid, ("",))[0] else "no",
            "rankable": "n/a",
            "images_counted": branch_img[bid],
            "lit_count": lit.get(bid, 0),
            "top_zero_occasions": "|".join(row.pop("zero_occasions")[:4]),
        })
        summary_rows.append(row)

    summary_rows.sort(key=lambda s: (s["row_kind"] != "county", -s["images_counted"]))

    # 未注/未挂靠单列
    unattributed = collections.Counter()
    for r in recs:
        if r["counted"] and r["loc_status"] in ("unattributed", "overseas"):
            unattributed[(r["round"], r["loc_status"])] += 1

    grade_dist = collections.Counter()
    for r in recs:
        if r["counted"]:
            grade_dist[r["grade"]] += 1

    county_rank = [row for row in summary_rows
                   if row["row_kind"] == "county" and row["rankable"] == "yes"]
    county_buckets = [row for row in summary_rows
                      if row["row_kind"] == "county" and row["rankable"] == "no"]

    counts = {
        "records_total": len(recs),
        "records_counted": sum(1 for r in recs if r["counted"]),
        "records_not_counted": sum(1 for r in recs if not r["counted"]),
        "locations_total": len(locs),
        "villages_in_scope": len(village_loc),
        "cells_total": len(cells),
        "cells_evidence": evidence_cells,
        "cells_zero": zero_cells,
        "cells_by_bucket": dict(by_bucket),
        "grade_dist": dict(grade_dist),
        "unattributed_counted": dict((f"{k[0]}|{k[1]}", v) for k, v in unattributed.items()),
        "zero_block_count": len(gaps),
        "sha": sha_stats,
    }
    return {
        "recs": recs, "cells": cells, "gaps": gaps, "summary_rows": summary_rows,
        "rounds": round_rows, "counts": counts, "county_rank": county_rank,
        "lit": lit, "BRANCH_LOC": locs, "county_buckets": county_buckets,
    }


# ---------------------------------------------------------------- 输出
def write_csv(path: Path, fieldnames: list[str], data: list[dict]) -> None:
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        for d in data:
            w.writerow(d)


def write_outputs(result: dict) -> None:
    rec_fields = ["round", "period", "record_id", "branch_id", "branch_raw", "locality_raw",
                  "l1", "l2", "l3", "loc_status", "occasion", "occasion_raw",
                  "age_band", "age_raw", "angle", "view_raw", "grade", "grade_source",
                  "counted", "count_reason", "sha256", "dup_of", "person", "kind"]
    write_csv(HERE / "records-v3.csv", rec_fields, result["recs"])

    loc_fields = ["location_level1", "location_level2", "location_level3", "bucket",
                  "out_of_prefecture", "images_counted", "key"]
    loc_rows = []
    totals = collections.Counter()
    for r in result["recs"]:
        if r["counted"]:
            totals[(r["l1"], r["l2"], r["l3"])] += 1
    for (l1, l2, l3), meta in result["BRANCH_LOC"].items():
        loc_rows.append({
            "location_level1": l1, "location_level2": l2, "location_level3": l3,
            "bucket": ("village" if meta["status"] in ("village", "village_noplace") else meta["status"]),
            "out_of_prefecture": "yes" if "州外" in l1 else "no",
            "images_counted": totals.get((l1, l2, l3), 0),
            "key": "|".join((l1, l2, l3)),
        })
    loc_rows.sort(key=lambda x: (x["bucket"], x["location_level1"], x["location_level2"], x["location_level3"]))
    write_csv(HERE / "locations.csv", loc_fields, loc_rows)

    cell_fields = ["location_level1", "location_level2", "location_level3", "location_key",
                   "bucket", "out_of_prefecture", "occasion", "age_band", "angle",
                   "net_new_count", "grade_A", "grade_B", "grade_C", "grade_D",
                   "grade_unrated", "rounds", "cell_state"]
    write_csv(HERE / "coverage-v3.csv", cell_fields, result["cells"])

    gap_fields = ["priority_rank", "priority_tier", "priority_score", "county", "town",
                  "village", "occasion", "core", "core_reason", "branch_id", "lit_count",
                  "village_images_total", "village_covered_occasions", "village_zero_blocks",
                  "r12_occasion_hit", "zero_subcells", "zero_note"]
    write_csv(HERE / "gaps-priority.csv", gap_fields, result["gaps"])

    bs_fields = ["row_kind", "key", "name", "county", "out_of_prefecture", "rankable",
                 "villages_in_scope", "villages_with_images", "images_counted",
                 "cells_total", "cells_evidence", "cell_coverage_pct",
                 "blocks_total", "blocks_covered", "block_coverage_pct",
                 "occasions_covered", "ages_covered", "angle_front", "angle_side",
                 "angle_back", "grade_A", "grade_B", "grade_C", "grade_D",
                 "lit_count", "top_zero_occasions"]
    write_csv(HERE / "branch-summary.csv", bs_fields, result["summary_rows"])


def write_summary(result: dict) -> None:
    payload = {
        "generated_by": "docs/atlas-index-v3-coverage/build_report.py",
        "inputs": {
            "base": "docs/atlas-index-v2b/image-ledger.csv",
            "worktrees": {k: src_commit(k) for k in SRC},
            "self": "atlas-index-r2",
        },
        "counts": result["counts"],
        "rounds": result["rounds"],
        "county_rank": [
            {"county": r["county"], "images": r["images_counted"],
             "villages": f"{r['villages_with_images']}/{r['villages_in_scope']}",
             "blocks_covered": r["blocks_covered"], "blocks_total": r["blocks_total"],
             "block_coverage_pct": r["block_coverage_pct"],
             "cells_evidence": r["cells_evidence"], "cells_total": r["cells_total"],
             "occasions": r["occasions_covered"],
             "grades": [r["grade_A"], r["grade_B"], r["grade_C"], r["grade_D"]]}
            for r in result["county_rank"]
        ],
        "county_buckets": [
            {"key": r["county"], "images": r["images_counted"],
             "occasions": r["occasions_covered"], "cells": f"{r['cells_evidence']}/{r['cells_total']}"}
            for r in result["county_buckets"]],
        "top_gaps": result["gaps"][:20],
    }
    with open(HERE / "summary.json", "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


# ---------------------------------------------------------------- 报告
CSS = """
:root{--ink:#1c2430;--muted:#5a6675;--line:#d8dee9;--accent:#2b6cb0;--bg:#f7f8fa}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif;overflow-wrap:anywhere}
.wrap{max-width:1180px;margin:0 auto;padding:24px 18px 48px}
h1{font-size:22px;margin:0 0 4px}
h2{font-size:17px;margin:32px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:15px;margin:18px 0 8px;color:var(--muted);font-weight:600}
p{margin:6px 0}
.small{font-size:12px;color:var(--muted)}
.cards{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}
.card{flex:1 1 165px;background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.card b{display:block;font-size:24px;line-height:1.2;color:var(--accent)}
.card span{font-size:12px;color:var(--muted)}
table.grid{width:100%;border-collapse:collapse;margin:8px 0;font-size:13px}
table.grid th,table.grid td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
table.grid th{background:#eef2f7;font-weight:600}
.num{text-align:right;font-variant-numeric:tabular-nums}
.bar{background:#e6ebf2;border-radius:3px;height:8px;margin-top:4px}
.bar i{display:block;background:var(--accent);height:8px;border-radius:3px}
.tag{display:inline-block;padding:1px 6px;border-radius:999px;background:#e8f0fb;color:var(--accent);font-size:11px;margin-right:4px}
.p1{background:#fde8e8;color:#b02a37}.p2{background:#fdf3e0;color:#8a6100}
.p3{background:#eef2f7;color:#44515f}.p4{background:#eee;color:#666}
ol,ul{margin:6px 0 6px 18px}
code{font-family:ui-monospace,Menlo,monospace;font-size:12px;background:#eef2f7;padding:1px 4px;border-radius:3px}
@media (max-width:640px){
  .wrap{padding:16px 12px 32px}
  h1{font-size:19px}
  table.grid{display:block}
  table.grid thead{display:none}
  table.grid tr{display:block;border:1px solid var(--line);background:#fff;border-radius:8px;margin:0 0 8px;padding:8px 10px}
  table.grid td{display:block;border:0;padding:2px 0;font-size:12px}
  table.grid td:first-child{font-weight:600;font-size:13px}
  .num{text-align:left}
}
"""


def esc(s) -> str:
    return html.escape(str(s), quote=False)


def bar(value: int, total: int, width: int = 100) -> str:
    pct = 0 if not total else max(1, round(width * value / total))
    return f'<div class="bar"><i style="width:{pct}%"></i></div>'


def build_report(result: dict) -> str:
    c = result["counts"]
    top = []
    seen_v = collections.Counter()
    for g in result["gaps"]:
        key = (g["county"], g["town"], g["village"])
        if seen_v[key] >= 2:
            continue
        seen_v[key] += 1
        top.append(g)
        if len(top) == 20:
            break
    county = result["county_rank"]
    max_img = max((r["images_counted"] for r in county), default=1)
    rounds = result["rounds"]

    occ_tot = collections.Counter()
    age_tot = collections.Counter()
    ang_tot = collections.Counter()
    for cell in result["cells"]:
        if cell["net_new_count"]:
            occ_tot[cell["occasion"]] += cell["net_new_count"]
            age_tot[cell["age_band"]] += cell["net_new_count"]
            ang_tot[cell["angle"]] += cell["net_new_count"]

    cards = [
        (f"{c['records_counted']}", "净新入册图（全局去重后）"),
        (f"{c['cells_total']:,}", "六维总格数"),
        (f"{c['cells_evidence']:,}", "有证据格"),
        (f"{c['cells_zero']:,}", "全零格"),
        (f"{c['villages_in_scope']}", "在册自然村/村级点"),
        (f"{c['zero_block_count']}", "全零村×场合块"),
    ]
    parts = [f"<div class='cards'>" + "".join(
        f"<div class='card'><b>{esc(v)}</b><span>{esc(k)}</span></div>" for v, k in cards) + "</div>"]

    # 轮次对账
    parts.append("<h2>一、轮次对账：声明净新 = 本账计入</h2>")
    parts.append("<table class='grid'><thead><tr><th>轮次</th><th>本轮声明</th><th>本账计入</th><th>差</th><th>输入</th></tr></thead><tbody>")
    for r in rounds:
        delta = r["delta"]
        parts.append(
            f"<tr><td>{esc(r['round'])}</td><td class='num'>{esc(r['published'] if r['published'] is not None else '—')}</td>"
            f"<td class='num'>{r['counted']}</td><td class='num'>{esc(delta if delta != '' else '—')}</td>"
            f"<td class='small'>{esc(r['note'])}</td></tr>")
    parts.append("</tbody></table>")

    # 县排行
    parts.append("<h2>二、按县覆盖排行</h2>")
    parts.append("<table class='grid'><thead><tr><th>县/州外</th><th class='num'>净新图</th>"
                 "<th>村（有图/在册）</th><th class='num'>村×场合 覆盖</th>"
                 "<th>图量</th><th class='num'>有证据格/总格</th><th class='num'>A-D</th></tr></thead><tbody>")
    for r in county:
        parts.append(
            f"<tr><td>{esc(r['county'])}</td><td class='num'>{r['images_counted']}</td>"
            f"<td>{r['villages_with_images']}/{r['villages_in_scope']}</td>"
            f"<td class='num'>{r['blocks_covered']}/{r['blocks_total']}（{r['block_coverage_pct']}%）</td>"
            f"<td>{bar(r['images_counted'], max_img)}</td>"
            f"<td class='num'>{r['cells_evidence']}/{r['cells_total']}</td>"
            f"<td class='num'>{r['grade_A']}-{r['grade_B']}-{r['grade_C']}-{r['grade_D']}</td></tr>")
    parts.append("</tbody></table>")
    for r in result.get("county_buckets", []):
        parts.append(
            f"<p class='small'>未计入县排行的桶：<b>{esc(r['county'])}</b> — {r['images_counted']} 幅、"
            f"覆盖 {r['occasions_covered']} 个场合、有证据格 {r['cells_evidence']}/{r['cells_total']}。{esc(r['note'] if 'note' in r else '')}</p>")
    parts.append("<p class='small'>「村×场合」是实际可采集的块：场合先按地域适用性过滤（开海节只在洱滨四镇、绕三灵只在大理市、"
                 "栽秧会只在坝区四县、展览/陈列不进村），块内有任一张净新图即算覆盖。"
                 "「有证据格」是 544 格交叉积里的命中数，因年龄/视角大面积未注而天然稀疏，看趋势请以块覆盖为准。</p>")

    # 支系 top
    branch_rows = [r for r in result["summary_rows"] if r["row_kind"] == "branch"][:12]
    parts.append("<h3>按支系（前 12）</h3>")
    parts.append("<table class='grid'><thead><tr><th>支系</th><th>县</th><th class='num'>图</th>"
                 "<th class='num'>村</th><th class='num'>场合</th><th class='num'>年龄带</th>"
                 "<th class='num'>正/侧/背</th><th class='num'>史料</th><th class='num'>A-D</th></tr></thead><tbody>")
    for r in branch_rows:
        parts.append(
            f"<tr><td>{esc(r['name'])}</td><td>{esc(r['county'])}</td><td class='num'>{r['images_counted']}</td>"
            f"<td class='num'>{r['villages_with_images']}/{r['villages_in_scope']}</td>"
            f"<td class='num'>{r['occasions_covered']}</td><td class='num'>{r['ages_covered']}</td>"
            f"<td class='num'>{r['angle_front']}/{r['angle_side']}/{r['angle_back']}</td>"
            f"<td class='num'>{r['lit_count']}</td>"
            f"<td class='num'>{r['grade_A']}-{r['grade_B']}-{r['grade_C']}-{r['grade_D']}</td></tr>")
    parts.append("</tbody></table>")

    # 场合/年龄/视角
    parts.append("<h2>三、三维分布（场合 / 年龄 / 视角）</h2>")
    parts.append("<table class='grid'><thead><tr><th>场合</th><th class='num'>净新</th><th>占比</th></tr></thead><tbody>")
    tmax = max(occ_tot.values(), default=1)
    for occ in OCCASIONS:
        v = occ_tot.get(occ, 0)
        parts.append(f"<tr><td>{esc(occ)}</td><td class='num'>{v}</td><td>{bar(v, tmax)}</td></tr>")
    parts.append("</tbody></table>")

    parts.append("<h3>年龄带</h3><table class='grid'><thead><tr><th>年龄带</th><th class='num'>净新</th><th>占比</th></tr></thead><tbody>")
    amax = max(age_tot.values(), default=1)
    for age in AGES:
        v = age_tot.get(age, 0)
        parts.append(f"<tr><td>{esc(age)}</td><td class='num'>{v}</td><td>{bar(v, amax)}</td></tr>")
    parts.append("</tbody></table>")

    parts.append("<h3>视角</h3><table class='grid'><thead><tr><th>视角</th><th class='num'>净新</th><th>占比</th></tr></thead><tbody>")
    gmax = max(ang_tot.values(), default=1)
    for ang in ANGLES:
        v = ang_tot.get(ang, 0)
        parts.append(f"<tr><td>{esc(ang)}</td><td class='num'>{v}</td><td>{bar(v, gmax)}</td></tr>")
    parts.append("</tbody></table>")

    # 优先 20
    parts.append("<h2>四、最高优先的 20 个全零格（村×场合块）</h2>")
    parts.append("<p class='small'>展示时同一村最多取 2 条，避免一个村占满榜单；完整排名见 gaps-priority.csv（"
                 f"{len(result['gaps'])} 条）。</p>")
    parts.append("<table class='grid'><thead><tr><th>#</th><th>村（县/镇）</th><th>场合</th>"
                 "<th class='num'>分</th><th>档</th><th class='num'>核心/史料/村内已有</th><th>备注</th></tr></thead><tbody>")
    for g in top:
        parts.append(
            f"<tr><td>{g['priority_rank']}</td>"
            f"<td>{esc(g['village'])}<div class='small'>{esc(g['county'])}·{esc(g['town'])}</div></td>"
            f"<td>{esc(g['occasion'])}</td><td class='num'>{g['priority_score']}</td>"
            f"<td><span class='tag {g['priority_tier'].lower()}'>{g['priority_tier']}</span></td>"
            f"<td class='num'>{esc(g['core'])}/{g['lit_count']}/{g['village_images_total']}</td>"
            f"<td class='small'>{esc(g['core_reason'] or '—')}</td></tr>")
    parts.append("</tbody></table>")

    # 未注
    parts.append("<h2>五、未注单列（不计入任何村）</h2>")
    parts.append("<table class='grid'><thead><tr><th>来源</th><th>类别</th><th class='num'>净新</th></tr></thead><tbody>")
    for k, v in sorted(result["counts"]["unattributed_counted"].items(), key=lambda kv: -kv[1]):
        a, b = k.split("|")
        parts.append(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td class='num'>{v}</td></tr>")
    parts.append("</tbody></table>")
    parts.append("<p class='small'>「未注」地点格（loc_status=unattributed/overseas）在 coverage-v3.csv 中单列 bucket，"
                 "既不进入任何村的分母，也不进入 gap 排序。</p>")

    # 口径
    parts.append("<h2>六、口径与来源</h2>")
    parts.append("<ul>")
    parts.append("<li>净新计数：以 v2b 固定索引（1218 幅）为底座，只追加 v2b 之后交付的轮次；逐图以 SHA-256 全局再判重，重复者并入首次入册记录，不二次计数。</li>")
    parts.append("<li>六维格：县（州外）×镇×村×场合×年龄×视角；未注视角/年龄/场合作为格内取值保留，不用估算填充。</li>")
    parts.append("<li>证据等级 A–D：优先用轮次自带的 evidence_grade/attest_level；无则按「村籍+支系+场合」直证强度派生，明细见 records-v3.csv 的 grade_source。</li>")
    parts.append("<li>归并：喜洲镇周城村→周城村、江尾街上关村→上关村（江尾街）、宾川黑家邑→萂村；规则表在 build_report.py 的 LOC_RULES。</li>")
    parts.append("</ul>")
    parts.append("<p class='small'>本报告为单文件离线产物：无外链、无脚本、无远程资源；数据来自 docs/atlas-index-v3-coverage/*.csv。</p>")
    parts.append(f"<p class='small'>工作区提交：atlas-index-r2；输入 worktree：{esc(', '.join(f'{k}@{v}' for k, v in {n: src_commit(n) for n in SRC}.items()))}</p>")

    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>白族服饰图谱六维覆盖矩阵 v3</title><style>{CSS}</style></head>
<body><div class="wrap">
<h1>白族服饰图谱 · 六维覆盖矩阵（v3）</h1>
<p class="small">建账轮：只合并历轮账、只判「还缺哪些格」；不采集、不判形制。口径与文件见 README.md / verification.md。</p>
{''.join(parts)}
</div></body></html>
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    result = build()
    counts = result["counts"]
    failures = []
    for row in result["rounds"]:
        if row["published"] is not None and row["delta"] != 0:
            failures.append(f"轮次 {row['round']} 声明 {row['published']} != 计入 {row['counted']}")
    expected_cells = counts["locations_total"] * len(OCCASIONS) * len(AGES) * len(ANGLES)
    if counts["cells_total"] != expected_cells:
        failures.append(f"格数 {counts['cells_total']} != {counts['locations_total']}×{len(OCCASIONS)}×{len(AGES)}×{len(ANGLES)}")
    if counts["cells_evidence"] + counts["cells_zero"] != counts["cells_total"]:
        failures.append("有证据格 + 全零格 != 总格")

    print(json.dumps({k: counts[k] for k in
                      ("records_total", "records_counted", "records_not_counted",
                       "locations_total", "villages_in_scope", "cells_total",
                       "cells_evidence", "cells_zero", "zero_block_count")},
                     ensure_ascii=False, indent=2))
    print("rounds:", {r["round"]: (r["published"], r["counted"]) for r in result["rounds"]})
    print("grades:", counts["grade_dist"])
    print("buckets:", counts["cells_by_bucket"])
    print("sha:", counts["sha"])
    print("top gaps:")
    for g in result["gaps"][:8]:
        print(f"  {g['priority_rank']:>2} {g['priority_score']:>3} {g['county']}·{g['village']} × {g['occasion']}")
    if failures:
        print("FAIL:")
        for f in failures:
            print("  -", f)
        return 1
    print("OK: 全部断言通过")

    if not args.check:
        write_outputs(result)
        write_summary(result)
        REPORT_DIR.mkdir(parents=True, exist_ok=True)
        (REPORT_DIR / "report.html").write_text(build_report(result), encoding="utf-8")
        print(f"wrote {REPORT_DIR / 'report.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
