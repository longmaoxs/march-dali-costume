#!/usr/bin/env python3
"""atlas-index-v4-coverage · 白族服饰图谱六维覆盖矩阵 v4（重落位建账）

本脚本只做一件事：把 v3 已入册的逐图账（records-v3.csv）与 R16 两轮的净新账，
按 v4 落位规则重算落位，并输出可解释的覆盖矩阵、迁移账、不可达账与缺口排序。

规则（7 条，见 README §2）：
  R1 图注/原文明写村名            -> 村    fallback_level=village
  R2 村是工艺/事件中心且页面语境明确 -> 村    fallback_level=village
  R3 绕三灵                       -> 站点  fallback_level=site
  R4 三月街                       -> 场    fallback_level=site
  R5 只有镇名                     -> 镇    fallback_level=town
  R6 只有县名                     -> 县    fallback_level=county
  R7 无任何地名                   -> 未注  fallback_level=unattributed（不进矩阵，单列计数）

只读输入（不改旧账）：v3 目录全部文件、R16 两轮 image-delta.csv / gap-fill-report.csv、
atlas-branch-history/literature-by-branch.tsv。

用法：
  python3 build_report.py            # 写 CSV + summary.json + 离线 report.html
  python3 build_report.py --check    # 只跑断言，打印关键数字
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # atlas-index-r2
WS = ROOT.parent                            # march-dali-costume
OUT = HERE
BUILD = ROOT / "build" / "atlas-index-v4-coverage"

SRC_V3 = ROOT / "docs" / "atlas-index-v3-coverage"
SRC_R16_XZ = WS / "atlas-collection-r7" / "docs" / "atlas-collection-r16-xizhou-gaps"
SRC_R16_LJ = WS / "atlas-evidence-index" / "docs" / "atlas-collection-r16-lake-jianchuan-gaps"
SRC_LIT = WS / "atlas-evidence-index" / "docs" / "atlas-branch-history" / "literature-by-branch.tsv"

OCCASIONS = [
    "日常", "赶街/集市", "栽秧会/开秧门", "三月街", "火把节", "绕三灵",
    "本主节/接本主", "开海节", "其他节庆", "婚礼/回门", "丧葬/孝服",
    "祭仪/供物", "表演/舞台", "展览/陈列", "劳作/工艺", "其他明注", "未注",
]
AGES = ["0–3", "4–6", "7–12", "13–17", "18–40", "41–59", "60+", "未标"]
ANGLES = ["正面", "侧面", "背面", "未注"]
GRADES = ["A", "B", "C", "D"]

SITE_OCCASIONS = {"绕三灵", "三月街"}
# 绕三灵四站点（规则 3）
STATIONS = [
    (re.compile(r"庆洞"), "庆洞（神都）", "大理市", "喜洲镇"),
    (re.compile(r"河矣城|河矣城村"), "河矣城（洱海神祠）", "大理市", "大理镇"),
    (re.compile(r"马久邑"), "马久邑（绕三灵站点）", "大理市", "大理镇"),
    (re.compile(r"喜洲"), "喜洲（绕三灵站点）", "大理市", "喜洲镇"),
]
# 三月街会场（规则 4）
SANYUE_SITE = ("三月街会场（大理古城西侧苍山脚下）", "大理市", "大理镇")

SITES = {
    "庆洞（神都）": ("大理市", "喜洲镇", "绕三灵"),
    "河矣城（洱海神祠）": ("大理市", "大理镇", "绕三灵"),
    "马久邑（绕三灵站点）": ("大理市", "大理镇", "绕三灵"),
    "喜洲（绕三灵站点）": ("大理市", "喜洲镇", "绕三灵"),
    SANYUE_SITE[0]: ("大理市", "大理镇", "三月街"),
}

# 规则 2：工艺/事件中心（页面语境明确时可按村记）
CRAFT_CENTERS = {
    "周城村": "扎染",
    "新华村": "银器",
    "三河村": "木雕",
    "凤翔村": "凤羽布扎",
    "化龙村": "甸南刺绣",
}

# 文本级落位覆盖（先具体后泛化；只覆盖 v3 归错/漏归的少数条目，其余沿用 v3 的 l1/l2/l3）
PLACE_OVERRIDES = [
    (re.compile(r"馬久邑|马久邑"), ("大理市", "大理镇", "马久邑村", "village"), "R1"),
    (re.compile(r"三河村"), ("剑川县", "金华镇", "三河村", "village"), "R1"),
    (re.compile(r"上雞邑|上鸡邑"), ("大理市", "", "上鸡邑村", "village"), "R1"),
    (re.compile(r"下雞邑|下鸡邑"), ("大理市", "", "下鸡邑村", "village"), "R1"),
    (re.compile(r"白塔邑"), ("大理市", "", "白塔邑村", "village"), "R1"),
    (re.compile(r"小衣庄"), ("大理市", "", "中乡小衣庄村", "village"), "R1"),
    (re.compile(r"凤羽镇/原文未注"), ("洱源县", "凤羽镇", "", "town_only"), "R5"),
    (re.compile(r"^大理（原文未标村）|^大理$|^大理附近|^大理（原文僅記"), ("大理州（县级未落）", "", "", "county_only"), "R6"),
    (re.compile(r"^未注（海东乘船赶街）"), ("大理市", "海东镇", "", "town_only"), "R5"),
]
# 同名村归并：同一村名只允许一个镇键（v3 里 三河村 无镇名，按 R16 的剑川县金华镇补镇）
CANON_VILLAGE_TOWN = {"三河村": "金华镇"}

# 不是"县"的汇总键
NON_COUNTY_KEYS = {"未注", "海外馆藏（州外）", "大理州（县级未落）", "州外·省域未记（州外）"}

# 缺口打分的核心村（沿用 v3 口径，见 v3 README §8）
CORE_VILLAGES = {
    "周城村": "verified_branch", "新华村": "verified_branch", "化龙村": "verified_branch",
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

OCCASION_WEIGHT = {
    "开海节": 13, "丧葬/孝服": 13, "祭仪/供物": 12, "栽秧会/开秧门": 10,
    "三月街": 10, "火把节": 10, "绕三灵": 10, "本主节/接本主": 9, "日常": 9,
    "赶街/集市": 9, "婚礼/回门": 8, "劳作/工艺": 8, "其他节庆": 7,
    "表演/舞台": 7, "其他明注": 5, "展览/陈列": 4, "未注": 0,
}
R12_OCCASIONS = {"婚礼/回门", "丧葬/孝服", "祭仪/供物", "本主节/接本主"}

# v3 里 0 幅但仍需在册的镇级点
ZERO_TOWNS = [
    ("云龙县", "白石镇"),
    ("洱源县", "三营镇"),
    ("洱源县", "乔后镇"),
    ("鹤庆县", "辛屯镇"),
]

# v3 里 0 幅但仍需在册的靶点村（同名村归并后沿用 v3 键）
ZERO_TARGETS = [
    ("大理市", "喜洲镇", "桃源村"),
    ("大理市", "大理镇", "才村"),
    ("大理市", "大理镇", "龙龛村"),
    ("大理市", "挖色镇", "康廊村"),
    ("大理市", "双廊镇", "青山村"),
    ("大理市", "上关镇", "河尾村"),
    ("洱源县", "茈碧湖镇", "梨园村"),
]

# unreachable-gaps 的四类归因：先按场合结构性判，再按 R16 原文逐条覆盖（人工判读，每条可复核）
CAT_BY_OCCASION = {
    "三月街": "site_not_in_village",     # 街场在苍山脚下大理古城西侧，不在任何村内
    "绕三灵": "site_not_in_village",     # 只记四站点，村内无该场合场地
    "赶街/集市": "no_such_occasion",      # R16 逐村核过：村内无独立市集/无街场影像
    "日常": "visitor_only",              # 公开日常照被民宿/旅拍占据，无村民着装主体
}
UNREACH_OVERRIDE = {
    "L89": "visitor_only",   # 龙龛 火把节：公开影像以民宿/洱海风光为主
}
UNREACH_RULES: list[tuple] = []   # 保留扩展位；当前全部由 CAT_BY_OCCASION + 覆盖表判定


CATEGORY_LABEL = {
    "caption_no_village": "图注/原文始终不落村名（场合存在，差一张带村籍的单幅）",
    "site_not_in_village": "场合场地不在村内（三月街街场 / 绕三灵站点）",
    "visitor_only": "只有游客/旅拍/风光影像，无村民着装主体",
    "no_such_occasion": "该村并无此场合或无独立场地（村内市集缺位、不过本主节等）",
}
CATEGORY_ORDER = ["caption_no_village", "site_not_in_village", "visitor_only", "no_such_occasion"]


# ------------------------------------------------------------------ 工具
def read_csv(path: Path, delimiter: str = ",") -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=delimiter))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def clean(s) -> str:
    return (s or "").strip()


def git_head(path: Path) -> str:
    try:
        return subprocess.run(["git", "-C", str(path), "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return ""


def occ_applicable(occ: str, county: str, town: str) -> bool:
    """场合的地域适用性（沿用 v3 口径，避免造伪缺口）。"""
    lake_towns = {"双廊镇", "挖色镇", "海东镇", "上关镇"}
    if occ == "开海节":
        return county == "大理市" and town in lake_towns
    if occ == "绕三灵":
        return county == "大理市"
    if occ == "栽秧会/开秧门":
        return county in {"大理市", "洱源县", "剑川县", "鹤庆县"}
    if occ == "三月街":
        return True
    return True


# ------------------------------------------------------------------ 落位
def place_record(rec: dict) -> dict:
    """按 v4 七条规则给一条记录落位。

    返回 county/town/village/site/fallback_level/placement_rule/basis/note。
    """
    raw = clean(rec.get("locality_raw"))
    occ = rec.get("occasion") or "未注"
    l1 = clean(rec.get("l1"))
    l2 = clean(rec.get("l2"))
    l3 = clean(rec.get("l3"))
    status = clean(rec.get("loc_status")) or "unattributed"

    # R4 三月街 -> 场
    if occ == "三月街":
        return dict(county=SANYUE_SITE[1], town=SANYUE_SITE[2], village="",
                    site=SANYUE_SITE[0], fallback_level="site", placement_rule="R4",
                    basis="occasion_venue",
                    note="三月街街场在苍山脚下大理古城西侧，记到场不记村")

    # R3 绕三灵 -> 站点（只认原文点名的站点）
    if occ == "绕三灵":
        for pat, site, c1, c2 in STATIONS:
            if pat.search(raw):
                return dict(county=c1, town=c2, village="", site=site,
                            fallback_level="site", placement_rule="R3",
                            basis="occasion_station",
                            note="绕三灵记到站点，不记村")
        station_miss = "绕三灵但原文未点名庆洞/河矣城/马久邑/喜洲站点"
    else:
        station_miss = ""

    # 文本覆盖
    rule_hint = ""
    for pat, (c1, c2, c3, st), hint in PLACE_OVERRIDES:
        if raw and pat.search(raw):
            l1, l2, l3, status = c1, c2, c3, st
            rule_hint = hint
            break

    if status in ("village", "village_noplace") or l3:
        if l3 in CANON_VILLAGE_TOWN and not l2:
            l2 = CANON_VILLAGE_TOWN[l3]
        level, rule, basis = "village", "R1", ("ledger" if not raw else "caption")
        if l3 in CRAFT_CENTERS and l3 not in raw:
            rule, basis = "R2", ("page_context" if not raw else "craft_center")
        if rule_hint == "R1":
            rule, basis = "R1", ("ledger" if not raw else "caption")
        return dict(county=l1, town=l2, village=l3, site="", fallback_level=level,
                    placement_rule=rule, basis=basis,
                    note=station_miss or ("工艺中心按页面语境记村" if rule == "R2" else ""))

    if l2:
        return dict(county=l1, town=l2, village="", site="", fallback_level="town",
                    placement_rule="R5", basis="caption",
                    note=station_miss or "只有镇名，记到镇")

    if l1 and l1 != "未注":
        return dict(county=l1, town="", village="", site="", fallback_level="county",
                    placement_rule="R6", basis="caption",
                    note=station_miss or "只有县名，记到县")

    return dict(county="未注", town="", village="", site="", fallback_level="unattributed",
                placement_rule="R7", basis="none",
                note="无任何地名，单列未注，不进矩阵但计数")


def loc_key(rec: dict) -> str:
    return "|".join([rec["county"], rec["town"], rec["village"], rec["site"]])


# ------------------------------------------------------------------ 输入装配
def load_v3_records() -> list[dict]:
    out = []
    for r in read_csv(SRC_V3 / "records-v3.csv"):
        rec = {
            "round": clean(r["round"]) or clean(r["period"]),
            "period": clean(r["period"]),
            "record_id": clean(r["record_id"]),
            "branch_id": clean(r["branch_id"]),
            "locality_raw": clean(r["locality_raw"]),
            "l1": clean(r["l1"]), "l2": clean(r["l2"]), "l3": clean(r["l3"]),
            "loc_status": clean(r["loc_status"]),
            "occasion": clean(r["occasion"]) or "未注",
            "age_band": clean(r["age_band"]) or "未标",
            "angle": clean(r["angle"]) or "未注",
            "grade": clean(r["grade"]) or "D",
            "grade_source": clean(r["grade_source"]),
            "counted": 1 if clean(r["counted"]) == "1" else 0,
            "sha256": clean(r["sha256"]).lower(),
            "person": clean(r["person"]), "kind": clean(r["kind"]),
            "source_ledger": "records-v3",
        }
        # v3 的键是 3 段（县|镇|村），补一段空的 site 才能与 v4 的 4 段键对位
        rec["v3_key"] = "|".join([rec["l1"], rec["l2"], rec["l3"], ""])
        out.append(rec)
    return out


# R16 部分 locality 只写村名（无县/镇分隔），按 v3 的规范键补齐（同名村归并）
R16_BARE_VILLAGE = {
    "喜洲村": ("大理市", "喜洲镇", "喜洲村"),
    "城北村": ("大理市", "喜洲镇", "城北村"),
    "古生村": ("大理市", "湾桥镇", "古生村"),
    "仁里邑村": ("大理市", "喜洲镇", "仁里邑村"),
    "桃源村": ("大理市", "喜洲镇", "桃源村"),
    "西城尾村": ("大理市", "银桥镇", "西城尾村"),
}


def load_r16() -> list[dict]:
    out = []
    for tag, src in (("R16-XZ", SRC_R16_XZ), ("R16-LJ", SRC_R16_LJ)):
        for r in read_csv(src / "image-delta.csv"):
            loc = clean(r["locality"])
            parts = [p.strip() for p in loc.split("|")] if "|" in loc else [loc]
            if len(parts) >= 3:
                l1, l2, l3 = parts[0], parts[1], parts[2]
            elif parts[0] in ("未注", "", "None"):
                l1, l2, l3 = "未注", "", ""
            elif parts[0] in R16_BARE_VILLAGE:
                l1, l2, l3 = R16_BARE_VILLAGE[parts[0]]
            else:
                raise SystemExit(f"R16 locality 无法解析：{loc!r}")
            status = "village" if (l3 and l1 != "未注") else ("town_only" if l2 else
                     ("county_only" if l1 != "未注" else "unattributed"))
            net = clean(r["net_new"])
            out.append({
                "round": tag, "period": tag, "record_id": clean(r["record_id"]),
                "branch_id": "", "locality_raw": loc,
                "l1": l1, "l2": l2, "l3": l3, "loc_status": status,
                "occasion": clean(r["occasion"]) or "未注",
                "age_band": "未标", "angle": "未注",          # R16 未逐图记录年龄/视角
                "grade": clean(r["evidence_grade"]) or "D",
                "grade_source": "explicit",
                "counted": 1 if net in ("1", "yes", "Y", "true") else 0,
                "sha256": clean(r["sha256"]).lower(),
                "person": "", "kind": "photo",
                "source_ledger": tag,
                "v3_key": "",
            })
    return out


def load_v3_buckets() -> dict:
    """v3 地点桶（village/town_only/county_only/overseas/out_prov/unattributed），只用于迁移账。"""
    out = {}
    for r in read_csv(SRC_V3 / "locations.csv"):
        out["|".join([clean(r["location_level1"]), clean(r["location_level2"]),
                      clean(r["location_level3"]), ""])] = clean(r["bucket"])
    return out


def load_lit_counts() -> dict:
    """支系史料条数（只用于缺口打分）。"""
    p = SRC_LIT
    if not p.exists():
        return {}
    rows = read_csv(p, delimiter="\t")
    c = collections.Counter(clean(r.get("branch_id")) for r in rows)
    c.pop("", None)
    return dict(c)


# ------------------------------------------------------------------ 主流程
def build() -> dict:
    v3 = load_v3_records()
    r16 = load_r16()

    # 1) 全局去重：先 v3（先到先得）后 R16
    seen: dict[str, str] = {}
    records: list[dict] = []
    dup_hits = 0
    for rec in v3 + r16:
        sha = rec["sha256"]
        dup_of = ""
        if sha and sha in seen:
            dup_hits += 1
            dup_of = seen[sha]
            rec["counted"] = 0
        elif sha:
            seen[sha] = rec["record_id"]
        rec["dup_of"] = dup_of
        # 2) 落位
        p = place_record(rec)
        rec.update(p)
        rec["key"] = loc_key(rec)
        records.append(rec)

    counted = [r for r in records if r["counted"]]
    unattributed = [r for r in counted if r["fallback_level"] == "unattributed"]
    placed = [r for r in counted if r["fallback_level"] != "unattributed"]

    # 3) 地点登记表
    reg: dict[str, dict] = {}
    for r in placed:
        k = r["key"]
        if k not in reg:
            reg[k] = dict(county=r["county"], town=r["town"], village=r["village"],
                          site=r["site"], fallback_level=r["fallback_level"],
                          images=0, groups=collections.Counter(), rules=collections.Counter(),
                          branch=collections.Counter())
        reg[k]["images"] += 1
        reg[k]["groups"][r["grade"]] += 1
        reg[k]["rules"][r["placement_rule"]] += 1
        if r["branch_id"] and r["branch_id"] not in ("unattributed", "overseas-museum", "historical-plate"):
            reg[k]["branch"][r["branch_id"]] += 1

    # 站点点位（规则 3 的四站点 + 规则 4 的会场）无论有没有图都必须在册
    for site, (c1, c2, _occ) in SITES.items():
        k = "|".join([c1, c2, "", site])
        if k not in reg:
            reg[k] = dict(county=c1, town=c2, village="", site=site,
                          fallback_level="site", images=0, groups=collections.Counter(),
                          rules=collections.Counter({"R3": 1} if _occ == "绕三灵" else {"R4": 1}),
                          branch=collections.Counter(), site_registered=True)
    # v3 在册但两轮均 0 幅的镇级点（保留以对齐 v3 的覆盖宇宙）
    for c1, c2 in ZERO_TOWNS:
        k = "|".join([c1, c2, "", ""])
        if k not in reg:
            reg[k] = dict(county=c1, town=c2, village="", site="",
                          fallback_level="town", images=0, groups=collections.Counter(),
                          rules=collections.Counter(), branch=collections.Counter(),
                          zero_registered=True)
    # 0 幅靶点村（沿用 v3 的 7 个村，确保缺口仍可表）
    for c1, c2, c3 in ZERO_TARGETS:
        k = "|".join([c1, c2, c3, ""])
        if k not in reg:
            reg[k] = dict(county=c1, town=c2, village=c3, site="",
                          fallback_level="village", images=0, groups=collections.Counter(),
                          rules=collections.Counter(), branch=collections.Counter(),
                          zero_registered=True)

    # 4) 六维矩阵
    agg = collections.defaultdict(lambda: collections.Counter())
    rounds_by_cell = collections.defaultdict(set)
    for r in placed:
        cell = (r["key"], r["occasion"], r["age_band"], r["angle"])
        agg[cell][r["grade"]] += 1
        agg[cell]["n"] += 1
        rounds_by_cell[cell].add(r["round"])

    cells: list[dict] = []
    evidence_cells = 0
    for k, meta in reg.items():
        for occ in OCCASIONS:
            for age in AGES:
                for ang in ANGLES:
                    c = agg.get((k, occ, age, ang))
                    n = c["n"] if c else 0
                    if n:
                        evidence_cells += 1
                    cells.append({
                        "county": meta["county"], "town": meta["town"],
                        "village": meta["village"], "site": meta["site"],
                        "location_key": k, "fallback_level": meta["fallback_level"],
                        "out_of_prefecture": "yes" if "州外" in meta["county"] else "no",
                        "occasion": occ, "age_band": age, "angle": ang,
                        "net_new_count": n,
                        "grade_A": c["A"] if c else 0, "grade_B": c["B"] if c else 0,
                        "grade_C": c["C"] if c else 0, "grade_D": c["D"] if c else 0,
                        "grade_unrated": 0,
                        "rounds": ",".join(sorted(rounds_by_cell.get((k, occ, age, ang), set()))),
                        "cell_state": "filled" if n else "zero",
                    })
    cells.sort(key=lambda x: (x["county"], x["town"], x["village"], x["site"],
                              OCCASIONS.index(x["occasion"]), AGES.index(x["age_band"]),
                              ANGLES.index(x["angle"])))

    total_cells = len(cells)
    zero_cells = total_cells - evidence_cells

    # 5) fallback 分布（净新幅口径）
    fb = collections.Counter(r["fallback_level"] for r in counted)
    fb_grade = collections.defaultdict(collections.Counter)
    for r in counted:
        fb_grade[r["fallback_level"]][r["grade"]] += 1
    rule_dist = collections.Counter(r["placement_rule"] for r in counted)

    # 6) v3 -> v4 迁移账
    pair = collections.Counter()
    pair_new_round = collections.Counter()
    pair_rules = collections.defaultdict(collections.Counter)
    to_unattr = collections.Counter()
    cell_delta = collections.Counter()
    for r in counted:
        v3k, v4k = r["v3_key"] or "(R16 净新增)", r["key"]
        if r["fallback_level"] == "unattributed":
            # 出矩阵的账单独走 to_unattributed，不与地点对混在一起
            to_unattr[r["v3_key"]] += 1
            cell_delta[(v3k, "(未注，不进矩阵)", r["occasion"], r["age_band"], r["angle"])] += 1
            continue
        pair[(v3k, v4k)] += 1
        pair_rules[(v3k, v4k)][r["placement_rule"]] += 1
        if r["round"].startswith("R16"):
            pair_new_round[(v3k, v4k)] += 1
        if r["fallback_level"] == "unattributed":
            to_unattr[v3k] += 1
        dims = r["occasion"], r["age_band"], r["angle"]
        cell_delta[(v3k, v4k) + dims] += 1

    v3_img = collections.Counter(r["v3_key"] for r in counted if r["v3_key"])
    v3_bucket = load_v3_buckets()
    delta_rows: list[dict] = []
    for (v3k, v4k), n in sorted(pair.items(), key=lambda kv: (-kv[1], kv[0])):
        v4meta = reg.get(v4k, {})
        v3_dims = collections.Counter(
            (r["occasion"], r["age_band"], r["angle"]) for r in counted if r["v3_key"] == v3k)
        v4_dims = collections.Counter(
            (r["occasion"], r["age_band"], r["angle"]) for r in counted if r["key"] == v4k)
        delta_rows.append({
            "row_kind": "new_round_location" if v3k.startswith("(R16") else "location_pair",
            "v3_location_key": v3k, "v4_location_key": v4k,
            "v3_fallback_level": v3_bucket.get(v3k, ""),
            "v4_fallback_level": v4meta.get("fallback_level", "unattributed"),
            "moved_images": n, "v3_location_images": v3_img[v3k],
            "v4_location_images": v4meta.get("images", 0),
            "kept_images": n if v3k == v4k else 0,
            "relocated_images": 0 if v3k == v4k else n,
            "new_round_images": pair_new_round[(v3k, v4k)],
            "dominant_rule": pair_rules[(v3k, v4k)].most_common(1)[0][0],
            "v3_cells_evidenced": sum(1 for c in v3_dims.values() if c),
            "v4_cells_evidenced": sum(1 for c in v4_dims.values() if c),
        })
    for v3k, n in sorted(to_unattr.items(), key=lambda kv: -kv[1]):
        v3k = v3k or "(R16 净新增)"
        delta_rows.append({
            "row_kind": "to_unattributed", "v3_location_key": v3k,
            "v4_location_key": "未注(单列，不进矩阵)",
            "v4_fallback_level": "unattributed",
            "moved_images": n, "v3_location_images": v3_img[v3k], "v4_location_images": 0,
            "kept_images": 0, "relocated_images": 0, "new_round_images": 0,
            "dominant_rule": "R7",
            "v3_cells_evidenced": "", "v4_cells_evidenced": 0,
        })
    # 逐格（六维格）迁移量：只列计数发生变化的格
    for (v3k, v4k, occ, age, ang), n in sorted(cell_delta.items()):
        if v3k != v4k:
            delta_rows.append({
                "row_kind": "cell_move", "v3_location_key": v3k, "v4_location_key": v4k,
                "v4_fallback_level": reg.get(v4k, {}).get("fallback_level", ""),
                "occasion": occ, "age_band": age, "angle": ang,
                "moved_images": n,
            })

    # 7) R16 不可达账
    unreach: list[dict] = []
    for tag, src in (("R16-XZ", SRC_R16_XZ), ("R16-LJ", SRC_R16_LJ)):
        path = src / "gap-fill-report.csv"
        if not path.exists():
            continue
        for r in read_csv(path):
            if "status" in r and clean(r["status"]) == "filled":
                continue
            if r.get("filled_now") == "yes" or clean(r.get("net_new_added")) not in ("", "0"):
                continue
            if tag == "R16-XZ":
                gid = clean(r["gap_id"])
                village, town, occ = clean(r["village"]), clean(r["town"]), clean(r["occasion_cell"])
                reason = clean(r["reason_if_zero"])
                county = "大理市" if town in ("喜洲镇", "大理镇", "湾桥镇", "银桥镇") else "洱源县"
                row_key = gid
            else:
                gid = "L" + clean(r["gap_rank"])
                village, town = clean(r["village"]), clean(r["town"])
                occ, county = clean(r["occasion"]), clean(r["county"])
                town = town or CANON_VILLAGE_TOWN.get(village, "")
                reason = clean(r["reason"])
                row_key = gid
            cat = UNREACH_OVERRIDE.get(row_key)
            if not cat:
                for pat, c in UNREACH_RULES:
                    if pat.search(reason):
                        cat = c
                        break
            cat = cat or CAT_BY_OCCASION.get(occ, "caption_no_village")
            unreach.append({
                "round": tag, "gap_id": gid, "county": county, "town": town,
                "village": village, "site": "", "occasion": occ,
                "category": cat, "category_label": CATEGORY_LABEL[cat],
                "reason_verbatim": reason,
                "prior_images": clean(r.get("prior_count") or r.get("before_net_new")),
                "source_file": str(path.relative_to(WS)),
            })
    unreach_cat = collections.Counter(u["category"] for u in unreach)
    for u in unreach:                       # 每类条数写进每一行，单看 CSV 也能读到
        u["category_total"] = unreach_cat[u["category"]]
    unreach_set = {(u["county"], u["town"], u["village"], u["occasion"]) for u in unreach}
    unreach_by_key = {(u["county"], u["town"], u["village"], u["occasion"]): u["category"]
                      for u in unreach}

    # 8) 缺口排序（村×场合 + 站点×场合块）
    lit = load_lit_counts()
    village_occ = collections.Counter((r["key"], r["occasion"]) for r in placed)
    village_total = collections.Counter(r["key"] for r in placed)
    r12_villages = {r["key"] for r in placed if r["round"] == "round12"}

    gaps: list[dict] = []
    for k, meta in reg.items():
        l1, l2, l3 = meta["county"], meta["town"], meta["village"]
        level = meta["fallback_level"]
        is_village = level == "village"
        is_site = level == "site"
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
                if occ in SITE_OCCASIONS:      # 绕三灵/三月街 只在站点/场，不做村块
                    continue
                if occ == "展览/陈列":          # 博物馆/图录场合不进村（沿用 v3 地域适用性）
                    continue
                if not occ_applicable(occ, l1, l2):
                    continue
            if village_occ.get((k, occ), 0) > 0:
                continue
            r12_hit = occ in R12_OCCASIONS
            r12_village_hit = k in r12_villages and occ in R12_OCCASIONS
            thin_bonus = 10 if v_total == 0 else (5 if v_total <= 3 else 0)
            base = (40 if (core or is_site) else 0) + min(24, lit_n) + thin_bonus \
                + OCCASION_WEIGHT.get(occ, 0) \
                - (12 if r12_hit else 0) - (6 if r12_village_hit else 0)
            ukey = (l1, l2, l3, occ)
            is_unreach = ukey in unreach_set
            gaps.append({
                "block_kind": "site" if is_site else "village",
                "county": l1, "town": l2, "village": l3, "site": meta["site"],
                "location_key": k, "fallback_level": level, "occasion": occ,
                "village_images_total": v_total,
                "core": "yes" if core else "no", "core_reason": core or "",
                "branch_id": bid, "lit_count": lit_n, "thin_bonus": thin_bonus,
                "plausible": "yes",
                "gap_state": "unreachable" if is_unreach else "actionable",
                "unreach_category": unreach_by_key.get(ukey, ""),
                "priority_score": "" if is_unreach else base,
                "priority_tier": "",
                "zero_subcells": 32,
            })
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

    # 9) 县汇总
    county_rows = []
    for c1 in sorted({m["county"] for m in reg.values()}, key=lambda x: (-sum(
            m["images"] for m in reg.values() if m["county"] == x), x)):
        lv = collections.Counter(m["fallback_level"] for m in reg.values() if m["county"] == c1)
        img = sum(m["images"] for m in reg.values() if m["county"] == c1)
        county_rows.append({
            "county": c1, "rankable": "no" if c1 in NON_COUNTY_KEYS else "yes",
            "images_counted": img,
            "village_points": lv["village"], "town_points": lv["town"],
            "county_points": lv["county"], "site_points": lv["site"],
            "locations_total": sum(lv.values()),
        })

    # 10) locations-v4.csv
    loc_rows = []
    for k, meta in reg.items():
        gs = meta["groups"]
        occ_cov = {(r["occasion"]) for r in placed if r["key"] == k and r["occasion"] != "未注"}
        age_cov = {(r["age_band"]) for r in placed if r["key"] == k and r["age_band"] != "未标"}
        ang = collections.Counter(r["angle"] for r in placed if r["key"] == k)
        ev_cells = sum(1 for c in cells if c["location_key"] == k and c["net_new_count"])
        loc_rows.append({
            "county": meta["county"], "town": meta["town"], "village": meta["village"],
            "site": meta["site"], "fallback_level": meta["fallback_level"],
            "location_key": k, "out_of_prefecture": "yes" if "州外" in meta["county"] else "no",
            "images_counted": meta["images"],
            "cells_evidenced": ev_cells,
            "occasions_covered": len(occ_cov), "ages_covered": len(age_cov),
            "angle_front": ang["正面"], "angle_side": ang["侧面"], "angle_back": ang["背面"],
            "grade_A": gs["A"], "grade_B": gs["B"], "grade_C": gs["C"], "grade_D": gs["D"],
            "placement_rules": ",".join(sorted(meta["rules"])),
            "zero_target": "yes" if meta.get("zero_registered") else "no",
        })
    loc_rows.sort(key=lambda x: (x["county"], x["town"], x["village"], x["site"]))

    # 11) records-v4.csv
    rec_rows = []
    for r in records:
        rec_rows.append({
            "round": r["round"], "record_id": r["record_id"],
            "locality_raw": r["locality_raw"],
            "v3_location_key": r["v3_key"],
            "county": r["county"], "town": r["town"], "village": r["village"], "site": r["site"],
            "location_key": r["key"], "fallback_level": r["fallback_level"],
            "placement_rule": r["placement_rule"], "basis": r["basis"], "placement_note": r["note"],
            "occasion": r["occasion"], "age_band": r["age_band"], "angle": r["angle"],
            "grade": r["grade"], "grade_source": r["grade_source"],
            "counted": r["counted"], "sha256": r["sha256"], "dup_of": r["dup_of"],
            "branch_id": r["branch_id"], "kind": r["kind"],
        })

    summary = {
        "built_from": {
            "v3_records": str((SRC_V3 / "records-v3.csv").relative_to(WS)),
            "v3_head": git_head(ROOT),
            "r16_xz": str(SRC_R16_XZ.relative_to(WS)), "r16_xz_head": git_head(WS / "atlas-collection-r7"),
            "r16_lj": str(SRC_R16_LJ.relative_to(WS)), "r16_lj_head": git_head(WS / "atlas-evidence-index"),
            "lit": str(SRC_LIT.relative_to(WS)),
        },
        "records_total": len(records),
        "records_counted": len(counted),
        "records_not_counted": len(records) - len(counted),
        "dup_hits": dup_hits,
        "unique_sha": len({r["sha256"] for r in counted if r["sha256"]}),
        "locations": len(reg),
        "cells_total": total_cells,
        "cells_evidence": evidence_cells,
        "cells_zero": zero_cells,
        "fallback_distribution": dict(fb),
        "fallback_by_grade": {k: dict(v) for k, v in fb_grade.items()},
        "placement_rule_distribution": dict(rule_dist),
        "unattributed_counted": len(unattributed),
        "unreachable_by_category": dict(unreach_cat),
        "unreachable_total": len(unreach),
        "gaps_actionable": len(actionable),
        "gaps_unreachable": len(gaps) - len(actionable),
        "gaps_tier": dict(tier),
        "top20": [{k: g[k] for k in ("priority_rank", "county", "town", "village", "site",
                                     "occasion", "priority_score", "priority_tier",
                                     "core", "lit_count", "village_images_total")}
                  for g in actionable[:20]],
        "county_rank": county_rows,
        "v3_reference": {"cells_total": 55488, "cells_evidence": 324, "records_counted": 1756},
    }

    return dict(cells=cells, delta=delta_rows, unreach=unreach, gaps=gaps,
                loc_rows=loc_rows, rec_rows=rec_rows, summary=summary,
                reg=reg, county_rows=county_rows, actionable=actionable,
                unreach_cat=unreach_cat, evidence_cells=evidence_cells,
                total_cells=total_cells, counted=counted, unattributed=unattributed)


# ------------------------------------------------------------------ 断言
def run_checks(res: dict) -> list[str]:
    msgs, fails = [], []
    s = res["summary"]
    counted = len(res["counted"])
    msgs.append(f"records counted = {counted}（v3 1,756 + R16 55 = 1,811）")
    if counted != 1811:
        fails.append(f"净新总数应为 1811，实得 {counted}")
    if s["dup_hits"] != 0:
        fails.append(f"SHA 去重命中了 {s['dup_hits']} 条（应为 0）")
    if s["unique_sha"] != counted:
        fails.append(f"唯一 SHA {s['unique_sha']} ≠ 净新 {counted}")
    cells = len(res["cells"])
    msgs.append(f"cells total = {cells} = {s['locations']} 地点 × 17 × 8 × 4")
    if cells != s["locations"] * 17 * 8 * 4:
        fails.append("格数 ≠ 地点数×17×8×4")
    if s["cells_evidence"] + s["cells_zero"] != cells:
        fails.append("有证据格 + 全零格 ≠ 总格")
    msgs.append(f"有证据格 = {s['cells_evidence']}；全零格 = {s['cells_zero']}")
    fb_sum = sum(s["fallback_distribution"].values())
    if fb_sum != counted:
        fails.append(f"fallback 分布合 {fb_sum} ≠ 净新 {counted}")
    if s["unattributed_counted"] != s["fallback_distribution"].get("unattributed", 0):
        fails.append("未注计数与 fallback 分布不一致")
    if s["fallback_distribution"].get("unattributed", 0) != len(res["unattributed"]):
        fails.append("未注记录未从矩阵剔除")
    # 未注不进矩阵
    if any("未注" == c["village"] or (c["county"] == "未注") for c in res["cells"]):
        fails.append("矩阵里出现了未注桶")
    msgs.append(f"未注（单列）= {s['unattributed_counted']}；fallback 分布 = {s['fallback_distribution']}")
    # 迁移账守恒
    moved = sum(d["moved_images"] for d in res["delta"] if d["row_kind"] == "location_pair")
    moved_all = sum(d["moved_images"] for d in res["delta"]
                    if d["row_kind"] in ("location_pair", "new_round_location", "to_unattributed"))
    if moved_all != counted:
        fails.append(f"迁移账 pair 合计 {moved_all} ≠ 净新 {counted}")
    reloc = sum(d["moved_images"] for d in res["delta"]
                if d["row_kind"] == "location_pair" and d["relocated_images"])
    msgs.append(f"迁移账合计（地点对 + 新增轮次 + 出矩阵）= {moved_all}；"
                f"其中真正改级 {reloc} 幅；"
                f"pair 行数 = {sum(1 for d in res['delta'] if d['row_kind'] in ('location_pair','new_round_location'))}")
    # 同名村归并：同县内村名必须唯一
    seen_v = {}
    for r in res["loc_rows"]:
        if r["fallback_level"] != "village":
            continue
        k = (r["county"], r["village"])
        key = r["location_key"]
        if k in seen_v and seen_v[k] != key:
            fails.append(f"同县同名村未归并：{k}")
        seen_v[k] = key
    # 站点行必须存在
    for site in SITES:
        if not any(r["site"] == site for r in res["loc_rows"]):
            fails.append(f"缺少站点行：{site}")
    # 缺口块：村块不得含 绕三灵/三月街
    bad = [g for g in res["gaps"] if g["block_kind"] == "village" and g["occasion"] in SITE_OCCASIONS]
    if bad:
        fails.append(f"村块里出现了站点场合 {len(bad)} 条")
    # 不可达账四类齐备且与矩阵零格对齐
    for cat in CATEGORY_ORDER:
        if cat not in res["unreach_cat"]:
            fails.append(f"unreachable 缺类：{cat}")
    msgs.append(f"unreachable 合计 = {s['unreachable_total']}；分类 = {dict(res['unreach_cat'])}")
    # 不可达格必须真为 0：拿矩阵逐格对
    zero_index = {(c["county"], c["town"], c["village"], c["occasion"])
                  for c in res["cells"] if c["net_new_count"] == 0}
    for u in res["unreach"]:
        k = (u["county"], u["town"], u["village"], u["occasion"])
        if k not in zero_index:
            fails.append(f"不可达格在矩阵里并非全零：{u['gap_id']} {k}")
    # 规则 3/4：三月街/绕三灵 不得落村
    for r in res["rec_rows"]:
        if r["counted"] == 1 and r["occasion"] in SITE_OCCASIONS and r["fallback_level"] == "village":
            fails.append(f"{r['occasion']} 落到了村：{r['record_id']}")
    # 规则 7：未注记录不得有 location_key 之外的落位
    stray = [r for r in res["rec_rows"]
             if r["counted"] == 1 and r["fallback_level"] == "unattributed"
             and (r["county"] != "未注" or r["town"] or r["village"] or r["site"])]
    if stray:
        fails.append(f"未注记录带地名 {len(stray)} 条")
    msgs.append(f"缺口可执行块 = {s['gaps_actionable']}；已证不可达块行 = {s['gaps_unreachable']}；"
                f"档位 = {s['gaps_tier']}")
    return msgs + ["FAIL: " + f for f in fails]


# ------------------------------------------------------------------ 报告
def render_html(res: dict) -> str:
    s = res["summary"]
    esc = lambda x: (str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

    def table(headers, rows, cls=""):
        h = "".join(f"<th>{esc(x)}</th>" for x in headers)
        body = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in rows)
        return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table>'

    fb_rows = [(k, s["fallback_distribution"].get(k, 0),
                s["fallback_by_grade"].get(k, {}).get("A", 0),
                s["fallback_by_grade"].get(k, {}).get("B", 0),
                s["fallback_by_grade"].get(k, {}).get("C", 0),
                s["fallback_by_grade"].get(k, {}).get("D", 0),
                RULE_OF_LEVEL[k])
               for k in ("village", "town", "county", "site", "unattributed")]
    county = [(c["county"], c["images_counted"], c["village_points"], c["town_points"],
               c["county_points"], c["site_points"]) for c in s["county_rank"]]
    delta_top = [(d["v3_location_key"], d["v4_location_key"], d["moved_images"],
                  d["dominant_rule"], d["relocated_images"], d["new_round_images"])
                 for d in sorted((x for x in res["delta"]
                                  if x["row_kind"] in ("location_pair", "to_unattributed",
                                                       "new_round_location")),
                                 key=lambda x: (-int(x["relocated_images"] or 0),
                                                -int(x["new_round_images"] or 0),
                                                -int(x["moved_images"] or 0)))][:18]
    un_rows = [(u["round"], u["gap_id"], u["village"], u["occasion"], u["category"],
                u["reason_verbatim"][:90]) for u in res["unreach"]]
    gap_rows = [(g["priority_rank"], g["county"], g["town"], g["village"] or g["site"],
                 g["occasion"], g["priority_score"], g["priority_tier"], g["lit_count"],
                 g["village_images_total"]) for g in res["actionable"][:20]]

    parts = [f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>atlas-index-v4-coverage · 六维覆盖矩阵 v4</title>
<style>
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0;max-width:100%;overflow-x:hidden}}
body{{font:15px/1.6 -apple-system,"PingFang SC","Helvetica Neue",Arial,sans-serif;color:#1b1f24;background:#fff}}
.wrap{{max-width:1180px;margin:0 auto;padding:18px 16px 48px}}
h1{{font-size:26px;margin:6px 0 4px}}
h2{{font-size:19px;margin:28px 0 8px;border-left:4px solid #8c2f39;padding-left:8px}}
.sub{{color:#6b7280;font-size:13px}}
.kpis{{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}}
.kpi{{flex:1 1 150px;min-width:140px;border:1px solid #e5e7eb;border-radius:8px;padding:8px 10px;background:#fafafa}}
.kpi b{{display:block;font-size:20px;color:#8c2f39}}
.kpi span{{font-size:12px;color:#6b7280}}
.tscroll{{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:6px 0 14px}}
table{{border-collapse:collapse;width:100%;font-size:13px;table-layout:fixed}}
th,td{{border:1px solid #e5e7eb;padding:5px 6px;text-align:left;word-break:break-word;vertical-align:top}}
th{{background:#f3f4f6;font-weight:600}}
td.num,th.num{{text-align:right}}
.note{{background:#fff8e6;border:1px solid #f0d9a8;border-radius:8px;padding:10px 12px;font-size:13px;color:#5a4a1f}}
ul{{padding-left:20px}}
</style></head><body><div class="wrap">
<h1>白族服饰图谱 · 六维覆盖矩阵 v4（重落位）</h1>
<p class="sub">建账，不做采集。把 v3 的 {s['v3_reference']['cells_total']:,} 格按 7 条落位规则重算；
不改任何旧账，不判形制，不开画。生成于构建脚本运行时。</p>
<div class="kpis">
<div class="kpi"><b>{s['cells_total']:,}</b><span>v4 总格数（{s['locations']} 地点 × 17 × 8 × 4）</span></div>
<div class="kpi"><b>{s['cells_evidence']:,}</b><span>有证据格</span></div>
<div class="kpi"><b>{s['records_counted']:,}</b><span>净新幅（v3 1,756 + R16 55）</span></div>
<div class="kpi"><b>{s['unattributed_counted']}</b><span>未注（单列计数，不进矩阵）</span></div>
<div class="kpi"><b>{s['unreachable_total']}</b><span>R16 实测不可达格</span></div>
<div class="kpi"><b>{s['gaps_actionable']}</b><span>可执行缺口块（村/场 × 场合）</span></div>
</div>
<h2>1. 落位规则与 fallback_level</h2>
<div class="tscroll">{table(["fallback_level", "规则", "判据", "净新幅"], [
    ["village", "R1", "图注/原文明写村名 → 记到村", s['placement_rule_distribution'].get('R1', 0)],
    ["village", "R2", "村是工艺/事件中心（周城扎染、三河木雕、新华银器、凤羽布扎）且页面语境明确 → 记到村", s['placement_rule_distribution'].get('R2', 0)],
    ["site", "R3", "绕三灵 → 记到站点（庆洞/河矣城/马久邑/喜洲），不记村（本轮 0 幅可落站点，见注）", s['placement_rule_distribution'].get('R3', 0)],
    ["site", "R4", "三月街 → 记到场（大理古城西侧苍山脚下会场）", s['placement_rule_distribution'].get('R4', 0)],
    ["town", "R5", "只有镇名 → 记到镇", s['placement_rule_distribution'].get('R5', 0)],
    ["county", "R6", "只有县名 → 记到县", s['placement_rule_distribution'].get('R6', 0)],
    ["unattributed", "R7", "无任何地名 → 单列未注，不进任何格但计数", s['placement_rule_distribution'].get('R7', 0)],
])}</div>
<p class="note">R3 触发 0 幅：11 幅绕三灵里 3 幅只到挖色镇（按 R5 记镇）、8 幅无地名（按 R7 记未注），
没有一幅原文点名四站点——四个绕三灵站点因此在册但全零，这正是 v4 最硬的一块缺口。</p>
<h2>2. fallback_level 分布（净新幅口径）</h2>
<div class="tscroll">{table(["fallback_level", "净新幅", "A", "B", "C", "D", "对应规则"], fb_rows)}</div>
<h2>3. 按县（净新幅归到该县）</h2>
<div class="tscroll">{table(["县/桶", "净新幅", "村级点", "镇级点", "县级点", "站点"], county)}</div>
<h2>4. v3 → v4 迁移（前 18 条，全表见 coverage-delta.csv）</h2>
<div class="tscroll">{table(["v3 地点", "v4 地点", "迁移幅", "主导规则", "真正改级", "本轮新增"], delta_top)}</div>
<h2>5. R16 实测不可达（按原因归类）</h2>
<div class="tscroll">{table(["类别", "条数", "含义"], [[k, res['unreach_cat'].get(k, 0), CATEGORY_LABEL[k]] for k in CATEGORY_ORDER])}</div>
<div class="tscroll">{table(["轮次", "格号", "村", "场合", "类别", "原文原因（截断）"], un_rows)}</div>
<h2>6. 最高优先 20 格（可执行缺口）</h2>
<div class="tscroll">{table(["#", "县", "镇", "村/场", "场合", "分数", "档", "史料", "村内幅"], gap_rows)}</div>
<h2>7. 口径</h2>
<ul>
<li>只计净新：v3 已入册 1,756 幅 + R16 两轮 55 幅 = 1,811 幅，全局 SHA-256 去重命中 {s['dup_hits']}。</li>
<li>同名村归并：上鸡邑/上雞邑、马久邑、三河村（并入剑川县金华镇）等按规范键合并。</li>
<li>未注（R7）{s['unattributed_counted']} 幅单列计数，<b>不进入任何格、不进缺口排序</b>。</li>
<li>绕三灵/三月街不再做村块；四站点与会场即使 0 幅也在册，作为可核缺口。</li>
<li>本报告零外链、零脚本、零图片，断网可读。</li>
</ul>
</div></body></html>"""]

    # 去掉 <li> 里面多余的空白
    return parts[0]


RULE_OF_LEVEL = {"village": "R1 + R2", "town": "R5", "county": "R6",
                 "site": "R4（R3 本轮 0 幅）", "unattributed": "R7（不进矩阵）"}


def write_outputs(res: dict) -> None:
    write_csv(OUT / "coverage-v4.csv", res["cells"], [
        "county", "town", "village", "site", "location_key", "fallback_level",
        "out_of_prefecture", "occasion", "age_band", "angle", "net_new_count",
        "grade_A", "grade_B", "grade_C", "grade_D", "grade_unrated", "rounds", "cell_state"])
    write_csv(OUT / "coverage-delta.csv", res["delta"], [
        "row_kind", "v3_location_key", "v4_location_key", "v3_fallback_level",
        "v4_fallback_level", "occasion", "age_band", "angle", "moved_images",
        "v3_location_images", "v4_location_images", "kept_images", "relocated_images",
        "new_round_images", "dominant_rule", "v3_cells_evidenced", "v4_cells_evidenced"])
    write_csv(OUT / "unreachable-gaps.csv", res["unreach"], [
        "round", "gap_id", "county", "town", "village", "site", "occasion",
        "category", "category_label", "category_total", "prior_images",
        "reason_verbatim", "source_file"])
    write_csv(OUT / "gaps-priority-v4.csv", res["gaps"], [
        "priority_rank", "block_kind", "gap_state", "unreach_category",
        "county", "town", "village", "site",
        "location_key", "fallback_level", "occasion", "priority_score", "priority_tier",
        "core", "core_reason", "branch_id", "lit_count", "thin_bonus",
        "village_images_total", "zero_subcells"])
    write_csv(OUT / "locations-v4.csv", res["loc_rows"], [
        "county", "town", "village", "site", "fallback_level", "location_key",
        "out_of_prefecture", "images_counted", "cells_evidenced", "occasions_covered",
        "ages_covered", "angle_front", "angle_side", "angle_back",
        "grade_A", "grade_B", "grade_C", "grade_D", "placement_rules", "zero_target"])
    write_csv(OUT / "records-v4.csv", res["rec_rows"], [
        "round", "record_id", "locality_raw", "v3_location_key", "county", "town", "village",
        "site", "location_key", "fallback_level", "placement_rule", "basis",
        "placement_note", "occasion", "age_band", "angle", "grade", "grade_source",
        "counted", "sha256", "dup_of", "branch_id", "kind"])
    (OUT / "summary.json").write_text(
        json.dumps(res["summary"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    BUILD.mkdir(parents=True, exist_ok=True)
    (BUILD / "report.html").write_text(render_html(res), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只跑断言，不写盘")
    args = ap.parse_args()
    res = build()
    msgs = run_checks(res)
    for m in msgs:
        print(m)
    if args.check:
        return 1 if any(m.startswith("FAIL") for m in msgs) else 0
    if any(m.startswith("FAIL") for m in msgs):
        print("断言未通过，拒绝写盘。", file=sys.stderr)
        return 1
    write_outputs(res)
    print("已写入：coverage-v4.csv / coverage-delta.csv / unreachable-gaps.csv / "
          "gaps-priority-v4.csv / locations-v4.csv / records-v4.csv / summary.json / "
          "build/atlas-index-v4-coverage/report.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
