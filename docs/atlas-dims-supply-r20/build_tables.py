#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 供给侧盘点构建器 · atlas-dims-supply-r20

只读上游（不重算任何判定），产出：
  institutions.csv   逐馆「在线可读的厘米著录」清点（四态 + 字段级判据）
  supply-matrix.csv  机构 × 判据②可用度
  dims-inventory.csv 全库厘米著录逐条清点（含祖本/转引标记）
  summary.json       上述计数，供报告与 README 引用

上游只读路径：
  jinhua-lane-academic/docs/atlas-texts-r20-dimensions/{dimensions,object-vs-text,units,fabric-yards}.csv
  jinhua-lane-academic/docs/atlas-texts-r20-dimensions-v2/{exact-widths,fabric-new}.csv
  jinhua-lane-academic/docs/atlas-texts-r20-measures-field/{apron-widths,mourning-firsthand}.csv
  jinhua-lane-overseas/docs/atlas-collection-r20-object-sizes/object-sizes.csv
  atlas-overseas-r8/docs/atlas-collection-r20-ctccc/ctccc-objects.csv
  atlas-form-pilot/docs/atlas-texts-r20-multisource/{provenance,numeric-inventory,same-source}.csv
  02-form/proportions/_sources/object-dimensions-2026-12-05.yaml
  docs/atlas-texts-r20-costume-albums/entries.csv

口径：只计净新；strict=0；publishable=0；只用 evidence_grade(A/B/C/D)。
本脚本不联网、不改上游、不重算祖本判定（祖本角色一律照抄 multisource 的 role/family）。
"""
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]            # atlas-index-r2
WS = ROOT.parent                  # march-dali-costume

DIM_DIR = WS / "jinhua-lane-academic/docs/atlas-texts-r20-dimensions"
DIM2_DIR = WS / "jinhua-lane-academic/docs/atlas-texts-r20-dimensions-v2"
MEA_DIR = WS / "jinhua-lane-academic/docs/atlas-texts-r20-measures-field"
OS_CSV = WS / "jinhua-lane-overseas/docs/atlas-collection-r20-object-sizes/object-sizes.csv"
CTCCC_CSV = WS / "atlas-overseas-r8/docs/atlas-collection-r20-ctccc/ctccc-objects.csv"
MS_DIR = WS / "atlas-form-pilot/docs/atlas-texts-r20-multisource"
YAML = ROOT / "02-form/proportions/_sources/object-dimensions-2026-12-05.yaml"
ALB_CSV = ROOT / "docs/atlas-texts-r20-costume-albums/entries.csv"


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- 上游读取
prov = {r["src_id"]: r for r in rows(MS_DIR / "provenance.csv")}
numeric = rows(MS_DIR / "numeric-inventory.csv")
same_src = rows(MS_DIR / "same-source.csv")

dims = rows(DIM_DIR / "dimensions.csv")
ovt = rows(DIM_DIR / "object-vs-text.csv")
exact = rows(DIM2_DIR / "exact-widths.csv")
fab2 = rows(DIM2_DIR / "fabric-new.csv")
apron = rows(MEA_DIR / "apron-widths.csv")
mourn = rows(MEA_DIR / "mourning-firsthand.csv")
objsz = rows(OS_CSV)
ctccc = rows(CTCCC_CSV)
albums = rows(ALB_CSV)

# ---------------------------------------------------------------- 机构名规范化
# 文本源的 issuing_org 并不都是"馆"。这里只做归一，不新增判定。
ORG_ALIAS = {
    "大理白族自治州人民政府": "大理白族自治州人民政府（州政府网）",
    "鹤庆县人民政府": "鹤庆县人民政府",
    "大理州博物馆": "大理州博物馆",
    "大理州博物馆·《大理学院学报》增刊": "大理州博物馆",
    "云南省博物馆": "云南省博物馆",
    "云南民族博物馆": "云南民族博物馆",
    "中国美术馆": "中国美术馆",
    "中央民族大学民族博物馆（经豆丁转载）": "中央民族大学民族博物馆（二手转载）",
    "丽人服装网（转载博物馆藏品卡）": "丽人服装网（转载藏品卡·馆名未注）",
    "丽人服装网": "丽人服装网",
    "搜狐转载（书介）": "搜狐转载（《滇之锦绣》书介）",
    "辅仁大学 CTCCC": "辅仁大学中华服饰文化中心 CTCCC",
    "文旅头条／网易": "文旅头条",
    "文旅头条": "文旅头条",
    "中国民族文化资源库": "中国民族文化资源库",
    "大理旅游集团": "大理旅游集团（大理旅游网）",
    "学生调研汇编": "学生调研汇编（二手）",
    "文庫网（学生调研汇编）": "学生调研汇编（二手）",
    "人人库": "学生调研汇编（二手）",
    "—": "",
    "": "",
    "贵州省民族博物馆": "贵州省民族博物馆",
    "未注明（馆藏著录体例，疑大理州博物馆）": "馆名未注（著录体例近大理州博）",
}

def org_of(src_id):
    p = prov.get(src_id)
    if not p:
        return ""
    return ORG_ALIAS.get(p["issuing_org"].strip(), p["issuing_org"].strip())

# ---------------------------------------------------------------- 祖本判定（照抄，不重算）
# multisource 的 numeric-inventory 已给每条数一个 family + role；
# 本表只把这些标记搬过来，供"同一祖本转引"计数。
FAMILY_OF = {}
for r in numeric:
    FAMILY_OF.setdefault(r["src_id"], r["family"])
ROLE_OF = {}
for r in numeric:
    ROLE_OF.setdefault(r["src_id"], r["role"])

ROOT_FAMILIES = {  # 只有一个成员即祖本的族（由 provenance 显式标"祖本"）
    f for f in {p["text_family"] for p in prov.values()}
    if any(p["role"].startswith("祖本") and p["text_family"] == f for p in prov.values())
}

NUM_RE = re.compile(r"[0-9]+(?:\.[0-9]+)?")
CM_UNITS = {"cm", "厘米", "公分"}
INCH_UNITS = {"in", "inch", "英寸", "吋"}


def values(text):
    return NUM_RE.findall(text or "")


inv = []          # dims-inventory rows
dup_seen = {}     # (part_key, value_cm) -> first dim_id


def push(*, rec_id, route, table, holder, place, branch, part, value_text, unit,
         unit_kind, approx, method_stated, reg_no, src_id, family, role,
         evidence_grade, url, note=""):
    vals = values(value_text)
    cm = ""
    if unit_kind == "cm-verbatim" and vals:
        cm = vals[0]
    key = (part.strip(), cm)
    dup_of = ""
    if cm and key in dup_seen and route != "r20-dimensions":
        dup_of = dup_seen[key]
    elif cm and key not in dup_seen:
        dup_seen[key] = rec_id
    fam = family or FAMILY_OF.get(src_id, "") or prov.get(src_id, {}).get("text_family", "")
    r = role or ROLE_OF.get(src_id, "") or prov.get(src_id, {}).get("role", "")
    inv.append(dict(
        rec_id=rec_id, route=route, table=table, holder=holder, place=place,
        branch=branch, part=part, value_text=value_text, unit=unit,
        unit_kind=unit_kind, value_cm=cm, n_cm=(len(vals) if unit_kind == "cm-verbatim" else 0),
        approx=approx,
        method_stated=method_stated, reg_no=reg_no, src_id=src_id,
        family=fam, role=r,
        ancestor_family=("yes" if fam in ROOT_FAMILIES else "no"),
        dup_of=dup_of, evidence_grade=evidence_grade, strict=0, publishable=0,
        url=url, note=note))


# ---- 1) dimensions.csv（81 条，全库尺寸原文主表）
KIND = {
    "cm": "cm-verbatim", "cm/个": "cm-verbatim", "—": "none",
    "尺": "chi", "寸": "cun", "丈": "zhang", "丈/尺": "zhang", "尺/寸": "chi",
    "尺/丈": "chi", "寸/尺": "cun", "幅": "count", "m": "m",
    "斤/两（旧制）": "mass", "g": "mass",
}
APPROX = {"约数": "yes", "明确数值": "no", "相对描述": "n/a"}
for r in dims:
    uk = KIND.get(r["unit"], "other")
    holder = org_of(r["source_id"])
    push(rec_id=r["dim_id"], route="r20-dimensions", table="dimensions.csv",
         holder=holder, place=r["place"], branch=r["branch_scope"],
         part=r["part"], value_text=r["size_num"], unit=r["unit"],
         unit_kind=uk, approx=APPROX.get(r["tier"], "n/a"),
         method_stated=("unknown" if uk in ("cm-verbatim", "chi", "cun", "zhang") else "n/a"),
         reg_no="", src_id=r["source_id"],
         family="", role="", evidence_grade=r["evidence_grade"],
         url=r["url"], note=r["note"])

# ---- 2) object-vs-text.csv（10 条，馆方著录与原文对照；与 D070-D072 同物）
for r in ovt:
    push(rec_id=r["cmp_id"], route="r20-dimensions/object-vs-text",
         table="object-vs-text.csv", holder=r["holder"], place="—",
         branch="", part=r["object"], value_text=r["published_size"], unit="cm",
         unit_kind="cm-verbatim", approx="no", method_stated="unknown",
         reg_no="", src_id=r["source_id"], family="", role="",
         evidence_grade=r["evidence_grade"], url=r["url"],
         note=f"对照 {r['dim_id_ref']}；{r['note']}")

# ---- 3) exact-widths / apron-widths / mourning-firsthand（cm 原值补充）
for r in exact:
    push(rec_id=r["ex_id"], route="r20-dimensions-v2", table="exact-widths.csv",
         holder=org_of(r["source_id"]), place=r["place"], branch=r["branch_scope"],
         part=r["part"], value_text=r["size_text"], unit=r["unit"],
         unit_kind=KIND.get(r["unit"], "other"), approx=APPROX.get(r["tier"], "n/a"),
         method_stated="unknown", reg_no="", src_id=r["source_id"],
         family="", role="", evidence_grade=r["evidence_grade"], url=r["url"],
         note=r["note"])
for r in apron:
    push(rec_id=r["aw_id"], route="r20-measures-field", table="apron-widths.csv",
         holder=org_of(r["source_id"]), place=r["place"], branch="鹤庆型",
         part=r["part"], value_text=r["size_text"], unit="厘米",
         unit_kind="cm-verbatim", approx="no", method_stated=r["chi_unit_evidence"],
         reg_no="", src_id=r["source_id"], family="", role="",
         evidence_grade=r["evidence_grade"], url=r["url"], note=r["note"])
MF_KIND = {"厘米": "cm-verbatim", "幅": "count", "份（幅宽等分）": "count", "无": "none"}
for r in mourn:
    push(rec_id=r["mf_id"], route="r20-measures-field", table="mourning-firsthand.csv",
         holder=org_of(r["source_id"]), place=r["place"], branch="大理型",
         part=r["item"], value_text=r["size_text"], unit=r["unit"],
         unit_kind=MF_KIND.get(r["unit"], "other"),
         approx=("yes" if r["size_tier"] == "约数" else "no"),
         method_stated=r["chi_unit_evidence"],
         reg_no="", src_id=r["source_id"], family="", role="",
         evidence_grade=r["evidence_grade"], url=r["url"], note=r["note"])

# ---- 4) object-sizes.csv（83 行 / 35 件；馆方藏品页字段直抄）
for r in objsz:
    uk = {"cm": "cm-verbatim", "not-stated": "unstated", "inch": "inch"}.get(
        r["unit_stated"], "other")
    push(rec_id=r["id"], route="r20-object-sizes", table="object-sizes.csv",
         holder=ORG_ALIAS.get(r["holder"], r["holder"]),
         place=r["locality"], branch="", part=r["part_cn"],
         value_text=r["dims_raw"], unit=r["unit_stated"], unit_kind=uk,
         approx="no", method_stated="unknown", reg_no=r["reg_no"],
         src_id="", family="", role="", evidence_grade=r["evidence_grade"],
         url=r["source_url"], note=f"{r['object_name']} · {r['label_raw']}")
    inv[-1]["n_cm"] = len([v for v in (r["value_cm"], r["value2_cm"]) if str(v).strip()])

# ---- 5) 02-form 物件尺寸 yaml（物件级 values_cm）
yaml_txt = YAML.read_text(encoding="utf-8")
yobj = re.findall(r"id:\s*(O[A-Z]{2}-[A-Z]+-\d+)\n(.*?)(?=\n      - id:|\nbranches:|\Z)",
                  yaml_txt, re.S)
for oid, body in yobj:
    obj = re.search(r"object:\s*(.+)", body)
    vals = re.search(r"values_cm:\s*\{(.+?)\}", body)
    src = re.search(r"source:\s*(.+)", body)
    grade = re.search(r"grade:\s*(\w)", body)
    push(rec_id=oid, route="02-form/object-dimensions", table="object-dimensions-2026-12-05.yaml",
         holder=org_of((src.group(1).strip() if src else "")),
         place="鹤庆·甸南", branch="鹤庆型",
         part=(obj.group(1).strip() if obj else ""),
         value_text=(re.sub(r"\s*:\s*", " ", re.sub(r",\s*", " / ", vals.group(1)))) if vals else "",
         unit="cm",
         unit_kind="cm-verbatim", approx="no", method_stated="unknown",
         reg_no="", src_id=(src.group(1).strip() if src else ""),
         family="", role="", evidence_grade=(grade.group(1) if grade else "B"),
         url="", note="物件级 values_cm")

# ---- 6) 图录 21 条（11 条带尺寸）
for r in albums:
    has = r["has_size"] == "是"
    push(rec_id="ALB-" + r["eid"], route="r20-costume-albums", table="entries.csv",
         holder=r["holder"], place=f"{r['county']}{('·' + r['village']) if r['village'] else ''}",
         branch=r["branch_scope"], part=r["part"], value_text=r["size_verbatim"],
         unit=r["unit"],
         unit_kind=("cm-verbatim" if has and r["unit"] == "cm" else
                    ("none" if not has else "other")),
         approx=("yes" if r["fuzzy"] == "是" else ("no" if has else "n/a")),
         method_stated=("unknown" if has else "n/a"),
         reg_no="", src_id="", family="", role="",
         evidence_grade=r["evidence_grade"], url="",
         note=("转引" if r["is_transcription"].startswith("是") else r["is_transcription"]))

# ---- 7) CTCCC 209 件（长／宽／高三分项，件件有登记号；祖本判定沿用 FAM-CTCCC）
for r in ctccc:
    vals = [v for v in (r["len_cm"], r["width_cm"], r["height_cm"]) if v and float(v or 0) > 0]
    inv.append(dict(
        rec_id=r["obj_no"], route="r20-ctccc", table="ctccc-objects.csv",
        holder="辅仁大学中华服饰文化中心 CTCCC", place=r["geo_raw"], branch="",
        part=r["type_leaf"], value_text="长%s 宽%s 高%s" % (r["len_cm"], r["width_cm"], r["height_cm"]),
        unit="cm", unit_kind="cm-verbatim", value_cm=(vals[0] if vals else ""),
        n_cm=len(vals), approx="no", method_stated="unknown",
        reg_no=r["obj_no"], src_id="", family="FAM-CTCCC", role="独立（馆藏卡）",
        ancestor_family="yes", dup_of="", evidence_grade=r["grade"], strict=0,
        publishable=0, url=r["page_url"],
        note="%s；geo_level=%s" % (r["name"], r["geo_level"]) ))
    inv[-1]["n_cm"] = len(vals)

# ---------------------------------------------------------------- dims-inventory.csv
INV_FIELDS = list(inv[0].keys())
with open(HERE / "dims-inventory.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=INV_FIELDS)
    w.writeheader()
    for r in inv:
        w.writerow(r)

# ---------------------------------------------------------------- institutions.csv
# 逐馆清点。reach: 能读 / 只给目录 / 需机构授权 / 打不开
# size_field: 有-厘米 / 有-未标单位 / 有-英寸 / 无 / 未取到
# recheck: 2026-12-26 本轮是否现场复核（site 级或样本级）
I = [
    dict(inst_id="INST-01", name_cn="云南省博物馆", name_en="Yunnan Provincial Museum",
         tier="省级", country="CN", catalog_url="http://www.ynmuseum.org/html/ethnic/index.html",
         reach="能读", size_field="有-未标单位", unit_stated="no",
         approx_flag="no", method_stated="no", multiview="no", license="未声明（站内无版权声明，按需机构授权）",
         bai_items="4 件（套装／背被／香包／扎染）", with_size="3",
         recheck="yes-2026-12-26", evidence_grade="A",
         note="藏品页有『规格：头饰：44*15 上衣：通高88 宽117 摆55 …』；整页检索『厘米』0 次，数字前后不标单位；无馆藏号；分量只到通高/宽/摆，起止点未说明。"),
    dict(inst_id="INST-02", name_cn="云南民族博物馆", name_en="Yunnan Nationalities Museum",
         tier="省级", country="CN", catalog_url="https://www.ynnmuseum.cn/collection-1/list-60.html",
         reach="能读", size_field="无（服饰类）", unit_stated="no",
         approx_flag="no", method_stated="no", multiview="no", license="未声明",
         bai_items="2 件（大理中老年五件套／兰坪勒墨人）", with_size="0",
         recheck="no-承 r20-object-sizes 审计", evidence_grade="B",
         note="服饰配饰栏 12 件逐页核过，无一有尺寸位；银饰／古籍／工具有（直径／全长／重量）。民间工艺栏『背扇底样』例外给 53×36。"),
    dict(inst_id="INST-03", name_cn="大理州博物馆", name_en="Dali Prefecture Museum",
         tier="州市级", country="CN", catalog_url="https://www.dlzbwg.com",
         reach="打不开", size_field="未取到", unit_stated="",
         approx_flag="", method_stated="", multiview="", license="未取到",
         bai_items="馆藏 1.6 万件，白族服饰为核心（页面不可达）", with_size="0（仅见第三方转载）",
         recheck="yes-2026-12-26", evidence_grade="C",
         note="https 与 /index.php 均 Cloudflare 403（未绕校验）；同域 dlbwg.com 已易主为无关站点。其著录数值仅见 ef43 等第三方转载（R20OS-032~035）。"),
    dict(inst_id="INST-04", name_cn="大理市博物馆", name_en="Dali City Museum",
         tier="县级市", country="CN", catalog_url="—",
         reach="打不开（无公开藏品库）", size_field="未取到", unit_stated="",
         approx_flag="", method_stated="", multiview="", license="未取到",
         bai_items="未知", with_size="0",
         recheck="no-承 r20-object-sizes 审计", evidence_grade="C",
         note="未检索到可访问的官方藏品页。"),
    dict(inst_id="INST-05", name_cn="丽江市博物院", name_en="Lijiang Museum",
         tier="州市级", country="CN", catalog_url="—",
         reach="打不开（年报登记『互联网址：无』）", size_field="未取到", unit_stated="",
         approx_flag="", method_stated="", multiview="", license="未取到",
         bai_items="未定位", with_size="0",
         recheck="yes-2026-12-26", evidence_grade="C",
         note="全国博物馆年度报告信息系统该馆页『互联网址：无』；常见域名皆不解析。"),
    dict(inst_id="INST-06", name_cn="昆明市博物馆", name_en="Kunming City Museum",
         tier="市级", country="CN", catalog_url="https://www.kmmuseum.com/shouc.asp?action=13",
         reach="只给目录", size_field="无", unit_stated="",
         approx_flag="no", method_stated="no", multiview="no", license="未声明",
         bai_items="1 件（白族背被）", with_size="0",
         recheck="yes-2026-12-26", evidence_grade="A",
         note="『专题鉴赏—民族服饰』7 类 8 件，仅『白族背被』属白族；单件页（s_info.asp?96.html）无尺寸字段、无馆藏号。另有跨馆『昆明市文博馆藏数据库查询系统』(116.52.6.67:8848)，检索结果前端渲染，未取得单件字段样张。"),
    dict(inst_id="INST-07", name_cn="楚雄州博物馆", name_en="Chuxiong Prefecture Museum",
         tier="州市级", country="CN", catalog_url="https://cxbw.org.cn/",
         reach="只给目录（前端渲染）", size_field="未取到", unit_stated="",
         approx_flag="", method_stated="", multiview="", license="未声明",
         bai_items="未定位", with_size="0",
         recheck="yes-2026-12-26", evidence_grade="C",
         note="官网为 Vue 单页应用，首页 HTTP 200 但无服务端渲染正文；『藏品赏析』『数字博物馆』栏目无法以静态请求取到单件页。"),
    dict(inst_id="INST-08", name_cn="贵州省民族博物馆", name_en="Guizhou Nationalities Museum",
         tier="省级", country="CN", catalog_url="https://www.gzsmzmuseum.cn/collection_search.html",
         reach="能读", size_field="有-厘米", unit_stated="yes",
         approx_flag="no", method_stated="no", multiview="no", license="未声明",
         bai_items="129 条（服饰类 28；含云南大理 5）", with_size="28 件 / 83 行部位值",
         recheck="yes-2026-12-26", evidence_grade="A",
         note="单件页『尺寸(厘米cm)重量(克g)：长69宽128』独立字段，带藏品登记号 GM.1.3897；单位明确、无约数词；『长/宽』对应衣长/通袖未说明，量法仍 unknown；单图。"),
    dict(inst_id="INST-09", name_cn="贵州省博物馆", name_en="Guizhou Provincial Museum",
         tier="省级", country="CN", catalog_url="https://www.gzmuseum.com",
         reach="打不开（维护）", size_field="未取到", unit_stated="",
         approx_flag="", method_stated="", multiview="", license="未取到",
         bai_items="1 件（白素衣）", with_size="0",
         recheck="no-承 r20-object-sizes 审计", evidence_grade="C",
         note="全站返回维护页。"),
    dict(inst_id="INST-10", name_cn="广西民族博物馆", name_en="Guangxi Museum of Nationalities",
         tier="省级", country="CN", catalog_url="—",
         reach="打不开（域名已易主）", size_field="未取到", unit_stated="",
         approx_flag="", method_stated="", multiview="", license="未取到",
         bai_items="未定位", with_size="0",
         recheck="no-承 r20-object-sizes 审计", evidence_grade="C",
         note="原域名现指向无关站点，未找到替代官方检索入口。"),
    dict(inst_id="INST-11", name_cn="中国民族博物馆", name_en="National Museum of Nationalities",
         tier="国家级", country="CN", catalog_url="https://www.cnmuseum.com",
         reach="能读", size_field="无", unit_stated="",
         approx_flag="", method_stated="", multiview="yes（专题组图）", license="未声明",
         bai_items="未逐件著录", with_size="0",
         recheck="no-承 r20-object-sizes 审计", evidence_grade="C",
         note="『藏品集萃』按专题成组展示，无单件尺寸位。"),
    dict(inst_id="INST-12", name_cn="中国国家博物馆", name_en="National Museum of China",
         tier="国家级", country="CN", catalog_url="https://www.chnmuseum.cn",
         reach="能读", size_field="部分（展览页偶有）", unit_stated="",
         approx_flag="", method_stated="", multiview="", license="未声明",
         bai_items="0（未见白族服饰页）", with_size="0",
         recheck="no-承 r20-object-sizes 审计", evidence_grade="C",
         note="馆藏云南民族文物以银器研究项目为主。"),
    dict(inst_id="INST-13", name_cn="辅仁大学中华服饰文化中心", name_en="CTCCC, Fu Jen Catholic University",
         tier="高校专题馆", country="TW", catalog_url="https://ctccc.tc.fju.edu.tw",
         reach="能读；原图/档案需机构授权", size_field="有-厘米（长／宽／高三分项）",
         unit_stated="yes", approx_flag="no", method_stated="no",
         multiview="yes（多图，可放大）", license="需机构授权（版权标『中华服饰文化中心』）",
         bai_items="209 件", with_size="长 208／宽 161／高 57",
         recheck="no-承 r20-ctccc 逐件核录", evidence_grade="A",
         note="209 件全部 method_stated=unknown；0.0 表示未量/不适用而非零尺寸；旧域名 ctccctemp 全站 403。"),
    dict(inst_id="INST-14", name_cn="北京服装学院民族服饰博物馆", name_en="BIFT National Costume Museum",
         tier="高校专题馆", country="CN", catalog_url="http://www.biftmuseum.com/",
         reach="只给目录（素材库入口失效）", size_field="有-厘米（单件页『尺寸』行）",
         unit_stated="yes", approx_flag="no", method_stated="no",
         multiview="yes（数十张/件）", license="未声明",
         bai_items="未定位（站点已改版）", with_size="0（本轮未取到单件页）",
         recheck="yes-2026-12-26", evidence_grade="C",
         note="首页现仅『参观预约办法』，素材库检索入口不再可达；该馆体例（『尺寸：袖长130cm*全长111cm』+馆藏号 MFB004997）由第三方转述页可见，未在馆方原页复核。"),
    dict(inst_id="INST-15", name_cn="中央民族大学民族博物馆", name_en="Minzu University Museum",
         tier="高校专题馆", country="CN", catalog_url="—",
         reach="需机构授权", size_field="有（二手转载见『幅宽46／通高66』）", unit_stated="yes",
         approx_flag="no", method_stated="no", multiview="", license="需机构授权",
         bai_items="1 件背被（二手）", with_size="1",
         recheck="no-承 r20-dimensions S06", evidence_grade="C",
         note="无公开藏品库入口；数值仅见豆丁转载。"),
    dict(inst_id="INST-16", name_cn="V&A（维多利亚与阿尔伯特博物馆）", name_en="Victoria and Albert Museum",
         tier="海外", country="UK", catalog_url="https://collections.vam.ac.uk",
         reach="能读（API 结构化）", size_field="有-厘米", unit_stated="yes",
         approx_flag="有字段（qualifier，本例为空）", method_stated="no（part 字段为空）",
         multiview="有限（1–2 图 + IIIF）", license="非商业可用（V&A 条款）",
         bai_items="未见白族服饰（yunnan 命中 82 条多为壁纸/佛像/耳饰）", with_size="0（无对象）",
         recheck="yes-2026-12-26", evidence_grade="A",
         note="api.vam.ac.uk/v2/museumobject/O87705：dimensions=[{Length 13.5 cm, qualifier:''}]；字段结构与中文馆『规格』行不同，可机器读。"),
    dict(inst_id="INST-17", name_cn="SMVK（瑞典世界文化博物馆群）", name_en="Världskulturmuseerna",
         tier="海外", country="SE", catalog_url="https://samlingar.varldskulturmuseet.se",
         reach="只给目录（检索需未公开 POST）", size_field="部分（单条 API 有字段，被测条目无 Mått）",
         unit_stated="yes", approx_flag="", method_stated="", multiview="",
         license="开放（站点声明自由可用）",
         bai_items="未按民族检索成功", with_size="0",
         recheck="no-承 r20-object-sizes 审计", evidence_grade="C",
         note="站点改 Next.js 客户端渲染；本轮 /api/search 直接 404。"),
    dict(inst_id="INST-18", name_cn="荷兰世界博物馆（Wereldmuseum）", name_en="Wereldmuseum Leiden",
         tier="海外", country="NL", catalog_url="https://collectie.wereldmuseum.nl",
         reach="能读（检索前端渲染）", size_field="有-厘米（Dimensions 检索项）", unit_stated="yes",
         approx_flag="", method_stated="", multiview="", license="开放（CC 声明）",
         bai_items="云南 64 条以照片为主，未见白族服饰", with_size="0（无对象）",
         recheck="no-承 r20-object-sizes 审计", evidence_grade="C",
         note="有字段无对象：字段可用性与对象覆盖是两件事。"),
    dict(inst_id="INST-19", name_cn="大英博物馆", name_en="The British Museum",
         tier="海外", country="UK", catalog_url="https://www.britishmuseum.org/collection",
         reach="打不开（403 人机校验）", size_field="未取到", unit_stated="",
         approx_flag="", method_stated="", multiview="", license="未取到",
         bai_items="未定位", with_size="0",
         recheck="no-承 r20-object-sizes 审计", evidence_grade="C",
         note="Cloudflare 校验，未绕。"),
    dict(inst_id="INST-20", name_cn="MET（大都会艺术博物馆）", name_en="The Metropolitan Museum of Art",
         tier="海外", country="US", catalog_url="https://collectionapi.metmuseum.org",
         reach="能读（API；v1 search 已于 2026-10-01 退役）", size_field="有-英寸在前＋厘米括注",
         unit_stated="both", approx_flag="no", method_stated="no", multiview="有限",
         license="开放（CC0，isPublicDomain 标志）",
         bai_items="0（yunnan 命中无服饰）", with_size="0（无对象）",
         recheck="yes-2026-12-26", evidence_grade="A",
         note="对象 26633：『H. 5 1/8 in. (13 cm)』——英制给分数、厘米为四舍五入换算值；照抄必须以英寸为原值。"),
    dict(inst_id="INST-21", name_cn="布鲁克林博物馆", name_en="Brooklyn Museum",
         tier="海外", country="US", catalog_url="https://www.brooklynmuseum.org/opencollection",
         reach="打不开（429 限流校验）", size_field="未取到", unit_stated="",
         approx_flag="", method_stated="", multiview="", license="未取到",
         bai_items="未定位", with_size="0",
         recheck="no-承 r20-object-sizes 审计", evidence_grade="C",
         note="Vercel 校验 429，未绕。"),
    dict(inst_id="INST-22", name_cn="Rietberg 博物馆", name_en="Museum Rietberg",
         tier="海外", country="CH", catalog_url="https://rietberg.ch/sammlungen",
         reach="能读", size_field="无（线上藏品不逐件给尺寸）", unit_stated="",
         approx_flag="", method_stated="", multiview="", license="未声明",
         bai_items="0（中国藏品以陶瓷/漆器为主）", with_size="0",
         recheck="no-承 r20-object-sizes 审计", evidence_grade="C", note=""),
    dict(inst_id="INST-23", name_cn="凯布朗利博物馆", name_en="Musée du quai Branly – Jacques Chirac",
         tier="海外", country="FR", catalog_url="https://collections.quaibranly.fr",
         reach="打不开（超时）", size_field="未取到", unit_stated="",
         approx_flag="", method_stated="", multiview="", license="未取到",
         bai_items="未定位", with_size="0",
         recheck="no-承 r20-object-sizes 审计", evidence_grade="C", note="多次连接超时。"),
    dict(inst_id="INST-24", name_cn="Pitt Rivers 博物馆", name_en="Pitt Rivers Museum",
         tier="海外", country="UK", catalog_url="https://prm.web.ox.ac.uk",
         reach="能读", size_field="有（在线藏品库）", unit_stated="", approx_flag="",
         method_stated="", multiview="", license="未声明",
         bai_items="0（未见白族条目）", with_size="0",
         recheck="no-承 r20-object-sizes 审计", evidence_grade="C", note=""),
]
REACH4 = {
    "INST-01": "能读", "INST-02": "只给目录", "INST-03": "打不开", "INST-04": "打不开",
    "INST-05": "打不开", "INST-06": "只给目录", "INST-07": "只给目录", "INST-08": "能读",
    "INST-09": "打不开", "INST-10": "打不开", "INST-11": "只给目录", "INST-12": "只给目录",
    "INST-13": "能读", "INST-14": "只给目录", "INST-15": "需机构授权", "INST-16": "能读",
    "INST-17": "只给目录", "INST-18": "只给目录", "INST-19": "打不开", "INST-20": "能读",
    "INST-21": "打不开", "INST-22": "只给目录", "INST-23": "打不开", "INST-24": "只给目录",
}
for r in I:
    r["reach4"] = REACH4[r["inst_id"]]
    r["has_bai_cm"] = ("yes" if (r["size_field"].startswith("有-厘米") and
                                "0" not in r["with_size"][:1] and
                                r["bai_items"] not in ("0（未见白族服饰页）",)) else "no")

with open(HERE / "institutions.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(I[0].keys()))
    w.writeheader()
    w.writerows(I)

# ---------------------------------------------------------------- supply-matrix.csv
# 判据②可用度四级：可直接抄厘米 / 仅有英寸或换算 / 有数值但无量法或单位 / 全无
for r in I:
    pass
USABILITY = {
    "INST-01": ("C-有数但单位未标", "数字连写、全页 0 处『厘米』；须按体例推定厘米，不能当著录原值抄"),
    "INST-02": ("D-全无（服饰类）", "服饰配饰 12 件皆无尺寸位；背扇底样 53×36 除外"),
    "INST-03": ("D-全无（不可达）", "403，未绕；上游转引值只能记 C 级"),
    "INST-04": ("D-全无（不可达）", "无公开藏品库"),
    "INST-05": ("D-全无（不可达）", "年报登记无互联网址"),
    "INST-06": ("D-全无", "白族背被单件页无尺寸字段"),
    "INST-07": ("D-全无（不可达）", "前端渲染，未取单件页"),
    "INST-08": ("A-可直接抄厘米", "厘米独立字段 + 藏品登记号；量法 unknown 但不影响抄数"),
    "INST-09": ("D-全无（不可达）", "维护中"),
    "INST-10": ("D-全无（不可达）", "域名易主"),
    "INST-11": ("D-全无", "专题组图，无单件尺寸位"),
    "INST-12": ("D-全无（无对象）", "未见白族服饰"),
    "INST-13": ("A-可直接抄厘米", "长/宽/高三分项、件件有登记号；209/209 无量法"),
    "INST-14": ("A-可直接抄厘米（入口失效）", "体例可抄，但素材库检索入口本轮不可达"),
    "INST-15": ("C-需机构授权", "仅二手转载可见"),
    "INST-16": ("A-可直接抄厘米（无对象）", "字段结构化、单位 cm、qualifier 字段可标 approx；无白族服饰"),
    "INST-17": ("C-只给目录", "检索接口未公开，单条 API 可用但无 Mått"),
    "INST-18": ("A-可直接抄厘米（无对象）", "Dimensions 字段存在；云南 64 条无白族服饰"),
    "INST-19": ("D-全无（不可达）", "403 校验"),
    "INST-20": ("B-仅有英寸（厘米为换算）", "英制在前、厘米括注且四舍五入；抄数须保原值原单位"),
    "INST-21": ("D-全无（不可达）", "429 校验"),
    "INST-22": ("D-全无", "不逐件给尺寸"),
    "INST-23": ("D-全无（不可达）", "超时"),
    "INST-24": ("D-全无（无对象）", "未见白族条目"),
}
supply = []
for r in I:
    u, why = USABILITY[r["inst_id"]]
    supply.append(dict(inst_id=r["inst_id"], institution=r["name_cn"], tier=r["tier"],
                       reach=r["reach"], size_field=r["size_field"],
                       unit=r["unit_stated"], approx=r["approx_flag"],
                       method=r["method_stated"], multiview=r["multiview"],
                       usability=u, why=why, bai_objects=r["bai_items"],
                       objects_with_size=r["with_size"],
                       evidence_grade=r["evidence_grade"], recheck=r["recheck"]))
with open(HERE / "supply-matrix.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(supply[0].keys()))
    w.writeheader()
    w.writerows(supply)

# ---------------------------------------------------------------- 统计
def n(x):
    return sum(1 for r in inv if r["unit_kind"] == x)

uniq = [r for r in inv if not r["dup_of"]]
holders_raw = sorted({r["holder"] for r in inv if r["holder"]})
holders = [h for h in holders_raw if h not in ("—",) and not h.startswith("（")]
museum_holders = sorted({r["holder"] for r in inv if r["route"] in ("r20-object-sizes", "r20-ctccc")})
fam_dn = [r for r in inv if r["family"] == "FAM-DN" and r["unit_kind"] == "cm-verbatim"]
dn_values = {(r["part"], r["value_cm"]) for r in fam_dn}

# 支系（data/branches.csv 为准）
branch_rows = rows(ROOT / "data/branches.csv")
branches = [b["name"] for b in branch_rows]

# 有厘米原值记录的支系（按 dims-inventory 的 branch 原样归并）
cm_rows = [r for r in inv if r["unit_kind"] == "cm-verbatim" and not r["dup_of"]]
by_branch = {}
for r in cm_rows:
    b = r["branch"] or r["place"] or "未注"
    by_branch.setdefault(b, set()).add(r["part"])

summary = dict(
    date="2026-12-26",
    institutions_checked=len(I),
    reach_ok=sum(1 for r in I if r["reach4"] == "能读"),
    reach_catalog_only=sum(1 for r in I if r["reach4"] == "只给目录"),
    reach_authorized_only=sum(1 for r in I if r["reach4"] == "需机构授权"),
    reach_blocked=sum(1 for r in I if r["reach4"] == "打不开"),
    inst_with_cm_field=sum(1 for r in I if r["size_field"].startswith("有-厘米")),
    inst_with_bai_cm=sum(1 for r in I if r["has_bai_cm"] == "yes"),
    inst_with_bai_cm_list=[r["name_cn"] for r in I if r["has_bai_cm"] == "yes"],
    cm_values_total=sum(r["n_cm"] for r in inv),
    cm_values_museum=sum(r["n_cm"] for r in inv if r["route"] in ("r20-object-sizes", "r20-ctccc")),
    cm_values_text=sum(r["n_cm"] for r in inv if r["route"] not in ("r20-object-sizes", "r20-ctccc")),
    usability_A=sum(1 for s in supply if s["usability"].startswith("A")),
    usability_B=sum(1 for s in supply if s["usability"].startswith("B")),
    usability_C=sum(1 for s in supply if s["usability"].startswith("C")),
    usability_D=sum(1 for s in supply if s["usability"].startswith("D")),
    inventory_rows=len(inv),
    inventory_unique=len(uniq),
    inv_cm_verbatim=n("cm-verbatim"),
    inv_unstated=n("unstated"),
    inv_chi=n("chi") + n("cun") + n("zhang"),
    inv_m=n("m") + n("count") + n("mass") + n("other") + n("none"),
    holders_in_dims=len(holders),
    holders_in_dims_raw=len(holders_raw),
    holders_list=holders,
    museum_holders=museum_holders,
    museum_holder_count=len(museum_holders),
    fam_dn_rows=len(fam_dn),
    fam_dn_distinct_values=len(dn_values),
    fam_dn_transcribed=len(fam_dn) - len(dn_values),
    rows_role_transcribed=sum(1 for r in inv if any(k in r["role"] for k in ("转录", "改写", "别名", "待核", "转载"))),
    fam_dn_rows_all=sum(1 for r in inv if r["family"] == "FAM-DN"),
    fam_dn_transcribed_all=sum(1 for r in inv if r["family"] == "FAM-DN" and any(k in r["role"] for k in ("转录", "改写", "别名", "待核", "转载"))),
    fam_dn_holders=sorted({r["holder"] for r in inv if r["family"] == "FAM-DN"}),
    branches_total=len(branches),
    branches_with_cm_scope=len([b for b in by_branch if b not in ("未注", "—", "")]),
    c3_strict=0,
    c3_publishable=0,
    net_new_images=0,
)
(HERE / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2),
                                   encoding="utf-8")

print(json.dumps(summary, ensure_ascii=False, indent=2))
print("\nby_branch:", {k: sorted(v) for k, v in by_branch.items()})
