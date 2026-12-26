# -*- coding: utf-8 -*-
"""Build docs/atlas-branch-dossiers-v2 from the v1 dossiers, the terminology table
and the v4 placement rule.

Reads (read-only):
  docs/atlas-branch-dossiers/{branch-components.csv, branch-summary.csv, branch-*.md}   v1 (R17)
  docs/atlas-form-terminology/{parts.csv, aliases.csv, conflicts.csv}                  术语体系 (37 部件)
  atlas-index-r2/docs/atlas-index-v3-coverage/{records-v3.csv, locations.csv}
  atlas-texts-r8/docs/atlas-texts-r16-text-corpus/{passages.csv, age-marriage-matrix.csv}
  atlas-evidence-index/docs/atlas-ledger-errata/{errata.csv, conflicts.csv, sources.csv}
  atlas-evidence-index/01-evidence/{literature,objects,photos,negative}/*.yaml          编号是否真实存在
  atlas-collection-r7/docs/atlas-sameperson-angles/{sameperson-ledger,candidates}.csv
  atlas-form-pilot/docs/atlas-form-round11/{observations.json, evidence.csv}
  docs/design/项目结构设计_v4.md                                                      落位规则出处

Writes:
  docs/atlas-branch-dossiers-v2/{branches,branch-parts,maturity,conflicts,evidence-audit}.csv
  docs/atlas-branch-dossiers-v2/{README.md, handover.md, verification.md}
  build/atlas-branch-dossiers-v2/report.html   (single file, offline, no image, no external link)

Rules enforced here
  门禁（沿用 v1，不放松）：① 正／侧／背至少两面 ② 可量比例参照 ③ 同代原文依据。
  术语：每个部件一律落到 docs/atlas-form-terminology/parts.csv 的 part_id，别名经 aliases.csv 映射；
        37 名里没有的，只记「属性／结构行」，不自造名。
  落位（v4 §七-6：收录粒度上限 L3 乡镇级，L4 仅在有两份独立证据时下沉）：原文未点名的村不写村。
  strict 与 publishable 一律 0；只用 evidence_grade。
"""
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WS = os.path.dirname(ROOT)
OUT = os.path.join(ROOT, "docs", "atlas-branch-dossiers-v2")
V1 = os.path.join(ROOT, "docs", "atlas-branch-dossiers")
TERM = os.path.join(ROOT, "docs", "atlas-form-terminology")

SRC = {
    "records": os.path.join(WS, "atlas-index-r2/docs/atlas-index-v3-coverage/records-v3.csv"),
    "locations": os.path.join(WS, "atlas-index-r2/docs/atlas-index-v3-coverage/locations.csv"),
    "passages": os.path.join(WS, "atlas-texts-r8/docs/atlas-texts-r16-text-corpus/passages.csv"),
    "matrix": os.path.join(WS, "atlas-texts-r8/docs/atlas-texts-r16-text-corpus/age-marriage-matrix.csv"),
    "errata": os.path.join(WS, "atlas-evidence-index/docs/atlas-ledger-errata/errata.csv"),
    "ledger_conflicts": os.path.join(WS, "atlas-evidence-index/docs/atlas-ledger-errata/conflicts.csv"),
    "sources": os.path.join(WS, "atlas-evidence-index/docs/atlas-ledger-errata/sources.csv"),
    "sp_ledger": os.path.join(WS, "atlas-collection-r7/docs/atlas-sameperson-angles/sameperson-ledger.csv"),
    "sp_cand": os.path.join(WS, "atlas-collection-r7/docs/atlas-sameperson-angles/candidates.csv"),
    "r11_obs": os.path.join(ROOT, "docs/atlas-form-round11/observations.json"),
    "term_parts": os.path.join(TERM, "parts.csv"),
    "term_aliases": os.path.join(TERM, "aliases.csv"),
    "term_conflicts": os.path.join(TERM, "conflicts.csv"),
    "v1_comp": os.path.join(V1, "branch-components.csv"),
    "v1_sum": os.path.join(V1, "branch-summary.csv"),
}
EVID = os.path.join(WS, "atlas-evidence-index", "01-evidence")


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(name, rows, cols):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_MINIMAL,
                           lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})
    return path


# --------------------------------------------------------------------------
# 0 九支系口径（沿用 v1，不改合册范围；只补术语与落位两列）
# --------------------------------------------------------------------------
BRANCHES = [
    dict(key="yunlong", cn="云龙（含长新关坪）", group="G5 云龙山地", county="云龙县",
         towns="关坪／长新／宝丰／诺邓／白石",
         ids="yunlong、yunlong-guanping、yunlong-changxin、yunlong-baishi、yunlong-nuodeng、yunlong-baofeng",
         token="云龙"),
    dict(key="diannan", cn="甸南（剑川／鹤庆交界）", group="G2 鹤庆坝区（南）", county="鹤庆县",
         towns="金墩乡", ids="heqing-diannan", token="鹤庆·甸南"),
    dict(key="zhoucheng", cn="周城（大理）", group="G1 洱海坝区", county="大理市",
         towns="喜洲镇", ids="dali-zhoucheng", token="大理·周城"),
    dict(key="xizhou", cn="喜洲（大理）", group="G1 洱海坝区", county="大理市",
         towns="喜洲镇", ids="dali-xizhou", token="喜洲"),
    dict(key="fengyu", cn="凤羽（洱源）", group="G3 洱源坝区／高寒", county="洱源县",
         towns="凤羽镇", ids="eryuan-fengyu、eryuan-fengyu-villages", token="洱源·凤羽"),
    dict(key="dengchuan-yousuo", cn="邓川右所（洱源）", group="G3 洱源坝区", county="洱源县",
         towns="邓川镇／右所镇", ids="eryuan-dengchuan", token="洱源·邓川"),
    dict(key="heqing", cn="鹤庆（松桂六合）", group="G2 鹤庆坝区＋六合山区", county="鹤庆县",
         towns="松桂／六合", ids="heqing、heqing-dianbei", token="鹤庆·甸北"),
    dict(key="lanping", cn="兰坪（含拉玛／那马）", group="G7 州外延伸（山区）", county="兰坪县",
         towns="金顶／营盘／石登／中排／河西", ids="lanping、lanping-jinding、lanping-yingpan、"
         "lanping-shideng、lanping-zhongpai、lanping-hexi", token="兰坪"),
    dict(key="jinhua", cn="金华（剑川）", group="G4 剑川坝区", county="剑川县",
         towns="金华镇", ids="jianchuan-jinhua、jianchuan-jinhua-sangling", token="剑川·金华"),
]
BIDX = {b["key"]: b for b in BRANCHES}

# v1 的 11 个可穿戴部件格 + 1 个结构行，按术语正名重编
# (cid, v1 名) -> [(part_id, 依据别名, 说明)]；slot 见 CELL_SLOT
CELL_PARTS = {
    # C01 头饰
    ("yunlong", "C01"): [("part-01", "a006", "包头→头帕")],
    ("diannan", "C01"): [("part-04", "a030", "帽（甸南新娘装十件之一）→盘盘帽")],
    ("zhoucheng", "C01"): [("part-08", "a041", "花冠→新娘冠")],
    ("xizhou", "C01"): [("part-01", "a006", "包头→头帕")],
    ("fengyu", "C01"): [("part-01", "a006", "包头→头帕（非鱼尾帽）")],
    ("dengchuan-yousuo", "C01"): [("part-01", "a016", "绣花头巾→头帕")],
    ("heqing", "C01"): [("part-01", "a006", "包头→头帕")],
    ("lanping", "C01"): [("part-01", "a006", "包头→头帕")],
    ("jinhua", "C01"): [("part-01", "a006", "包头→头帕")],
    # C02 上衣·领襟
    ("yunlong", "C02"): [("part-12", "a059", "外右衽黑色金绒衣→领褂"), ("part-11", "", "内红色绣花长袖衣→长衣")],
    ("diannan", "C02"): [("part-10", "a051", "衬衣"), ("part-11", "", "长衣"), ("part-12", "a059", "坎肩→领褂")],
    ("zhoucheng", "C02"): [("part-11", "", "新娘红绣衣→长衣")],
    ("xizhou", "C02"): [("part-11", "", "长衣")],
    ("fengyu", "C02"): [("part-12", "a059", "领褂→领褂")],
    ("dengchuan-yousuo", "C02"): [("part-12", "a065", "领褂（邓川配套）")],
    ("heqing", "C02"): [("part-11", "", "长衣")],
    ("lanping", "C02"): [("part-11", "", "长衣")],
    ("jinhua", "C02"): [("part-12", "a059", "领褂（三件三色）")],
    # C04 围腰／围裙
    ("yunlong", "C04"): [("part-19", "a086", "宽长大围腰→长围腰")],
    ("diannan", "C04"): [("part-18", "a075", "围裙→围腰"), ("part-19", "a082", "大围腰（礼服档，术语 C01/C02 未裁）")],
    ("fengyu", "C04"): [("part-18", "a075", "蓝围腰→围腰")],
    ("jinhua", "C04"): [("part-18", "a075", "围腰")],
    # C05 系带／腰带
    ("yunlong", "C05"): [("part-22", "a095", "红色绣花飘带→飘带（v1 记作腰带）")],
    ("jinhua", "C05"): [("part-21", "a092", "绣花腰带→腰带")],
    ("zhoucheng", "C05"): [("part-21", "a093", "围腰带（CTCCC 实测）")],
    # C07 裤／裙
    ("yunlong", "C07"): [("part-25", "a106", "黑色长裤→大裆裤（裤型原文未写）")],
    ("diannan", "C07"): [("part-25", "a102", "宽腰大裆裤→大裆裤")],
    ("jinhua", "C07"): [("part-25", "a106", "裤")],
    ("zhoucheng", "C07"): [("part-25", "a106", "裤")],
    # C08 鞋／足
    ("yunlong", "C08"): [("part-29", "a121", "胶底绣花鞋→绣花鞋")],
    ("diannan", "C08"): [("part-30", "a123", "船形绣花鞋→船头鞋（原文只写绣花鞋）")],
    ("xizhou", "C08"): [("part-29", "", "缠足之争落在足部，术语无独立槽位")],
    # C09 披挂
    ("yunlong", "C09"): [("part-13", "a066", "白羊皮褂→羊皮褂")],
    # C10 银饰／首饰
    ("yunlong", "C10"): [("part-33", "a131", "银双尖簪／挂珠非三须，术语无此件，暂挂银三件槽")],
    ("diannan", "C10"): [("part-33", "a134", "首饰（类名）→银三件")],
    ("zhoucheng", "C10"): [("part-33", "a134", "银饰")],
    ("xizhou", "C10"): [("part-33", "a134", "银饰")],
    ("fengyu", "C10"): [("part-33", "a133", "银链红穗→银链子")],
    ("dengchuan-yousuo", "C10"): [("part-33", "a134", "银饰")],
    ("heqing", "C10"): [("part-33", "a134", "银饰")],
    ("lanping", "C10"): [("part-33", "a134", "银饰")],
    ("jinhua", "C10"): [("part-33", "a133", "胸前银链／针插→银链子")],
}

# 37 名里没有的格：只能记属性或结构行，不自造名
CELL_SLOT = {
    ("yunlong", "C03"): ("attr", "part-11", "袖（长衣属性）"),
    ("diannan", "C03"): ("attr", "part-11", "袖（长衣属性）"),
    ("zhoucheng", "C03"): ("attr", "part-11", "袖（长衣属性）"),
    ("xizhou", "C03"): ("attr", "part-11", "袖（长衣属性）"),
    ("fengyu", "C03"): ("attr", "part-12", "袖（领褂无袖，落长衣属性）"),
    ("dengchuan-yousuo", "C03"): ("attr", "part-11", "袖（长衣属性）"),
    ("yunlong", "C06"): ("attr", "part-11", "下摆与开衩（长衣属性）"),
    ("jinhua", "C06"): ("attr", "part-11", "下摆与开衩（长衣属性）"),
    ("diannan", "C06"): ("attr", "part-11", "下摆与开衩（长衣属性）"),
    ("zhoucheng", "C06"): ("attr", "part-11", "下摆与开衩（长衣属性）"),
}
STRUCT_CELLS = {  # C11 背面结构 / C12 支系归属：v1 自称结构行，不冒充部件
    "C11": ("STRUCTURE", "STRUCT", "背面结构与拼缝（结构行）"),
    "C12": ("BRANCH", "BRANCH", "支系归属（支系行）"),
}

# v2 补入的显式数值（全部来自仓库现有记录，逐条可回查）
MEASURABLE = {
    ("zhoucheng", "part-21"): ("E-M010", "CTCCC 白族围腰带 94.6×15.5 cm（馆方著录，B 级，branch=dali-zhoucheng）"),
    ("diannan", "part-04"): ("E-L001;E-L013", "帽檐径 30 cm／帽口 15 cm／褶 60 道（A／B 级，同源只算一次）"),
    ("diannan", "part-19"): ("E-L013", "大围腰 72×96 cm（B 级）"),
    ("diannan", "part-22"): ("E-L013", "飘带 58 cm（B 级）"),
    ("diannan", "part-24"): ("E-L013", "方巾 43 cm（B 级）"),
    ("diannan", "part-15"): ("E-L013", "袖套 22×25 cm（B 级）"),
    ("heqing", "part-01"): ("E-L027", "中老年黑帕长六七尺、宽六七寸（B 级，原文归洱源／鹤庆型，未分村）"),
    ("jinhua", "part-12"): ("", "无"),
}

# 同代原文依据：v1 判「是」的格，v2 复核后保留或降级
SAME_ERA_NOTE = {
    ("fengyu", "C01"): ("是", "D", "TX16-27 一句四地并置（牛街三营／凤羽／乔后西山／邓川），D 级"),
    ("dengchuan-yousuo", "C01"): ("是", "D", "同一句 TX16-27 的第四段，D 级；与凤羽共用一条"),
    ("diannan", "C01"): ("是", "C", "TX16-28 只列类名，形制修饰另出 E-L001"),
    ("diannan", "C02"): ("是", "C", "TX16-28 只写「上衣」，三层分解出 E-L002／E-L013"),
    ("diannan", "C04"): ("是", "C", "TX16-28 只写「围腰」，颜色与尺寸出 E-L013"),
    ("diannan", "C07"): ("是", "C", "TX16-28 只写「裤子、扎脚带」"),
    ("diannan", "C08"): ("是", "C", "TX16-28 只写「绣花鞋」"),
    ("diannan", "C10"): ("是", "C", "TX16-28 只写「首饰」"),
    ("yunlong", "C01"): ("是", "C", "TX16-29 支持菱形大包头与右顶插花；「串珠飘带／缨须」不在本条"),
    ("yunlong", "C02"): ("是", "C", "TX16-29 逐衣层写明"),
    ("yunlong", "C03"): ("是", "C", "TX16-29 袖口绣菊花"),
    ("yunlong", "C04"): ("是", "C", "TX16-29 围腰绣样逐处"),
    ("yunlong", "C05"): ("是", "C", "TX16-29 红色绣花飘带"),
    ("yunlong", "C07"): ("是", "C", "TX16-29 黑色长裤、裤脚绣花卉"),
    ("yunlong", "C08"): ("是", "C", "TX16-29 胶底绣花鞋"),
    ("yunlong", "C09"): ("是", "C", "TX16-29 背披白色羊皮褂"),
}


# --------------------------------------------------------------------------
# 1 证据引用审计：v1 每条 evidence_ref 回查仓库
# --------------------------------------------------------------------------
PASSAGES = {r["passage_id"]: r for r in read_csv(SRC["passages"])}
ERRATA = {r["errata_id"]: r for r in read_csv(SRC["errata"])}
LEDGER_CONFLICTS = {r["conflict_id"]: r for r in read_csv(SRC["ledger_conflicts"])}
MATRIX = {r["cell_id"]: r for r in read_csv(SRC["matrix"])}
SP_LEDGER = {r["group_id"]: r for r in read_csv(SRC["sp_ledger"])}
SP_CAND = {r["candidate_id"]: r for r in read_csv(SRC["sp_cand"])}
SOURCES = {r["source_id"]: r for r in read_csv(SRC["sources"])}
V1_COMP = read_csv(SRC["v1_comp"])
V1_SUM = read_csv(SRC["v1_sum"])
TERM_PARTS = read_csv(SRC["term_parts"])
TERM_ALIAS = {r["alias_id"]: r for r in read_csv(SRC["term_aliases"])}
TERM_CONFLICTS = read_csv(SRC["term_conflicts"])


def evidence_files(kind):
    d = {"L": "literature", "P": "photos", "M": "objects"}[kind]
    p = os.path.join(EVID, d)
    return {f[:-5] for f in os.listdir(p) if f.endswith(".yaml")}


EVID_SETS = {k: evidence_files(k) for k in "LPM"}
NEGATIVE = {f[:-5] for f in os.listdir(os.path.join(EVID, "negative")) if f.endswith(".yaml")}

TOKEN_PATTERNS = [
    (re.compile(r"SP-G(\d{2})/R(\d)"), "sameperson_candidate"),
    (re.compile(r"SP-G(\d{2})"), "sameperson_group"),
    (re.compile(r"TX16-(\d{2})"), "passage"),
    (re.compile(r"E-([LPM])(\d{3})"), "evidence"),
    (re.compile(r"E-(\d{2})(?!\d)"), "errata"),
    (re.compile(r"N-(\d{3})"), "negative"),
    (re.compile(r"X-([A-Z]{2})-(\d{2})"), "v1_conflict"),
    (re.compile(r"(?<![A-Za-z-])C-(\d{2})(?!\d)"), "ledger_conflict"),
    (re.compile(r"(?<![A-Za-z-])M(\d{2})(?!\d)"), "matrix_cell"),
    (re.compile(r"(?<![A-Za-z-])G(\d{2})(?![-\d])"), "sameperson_group"),
    (re.compile(r"SRC-(\d{2})"), "source"),
    (re.compile(r"R11-[A-Z]{2}"), "round11_label"),
    (re.compile(r"localities\.csv"), "file"),
    (re.compile(r"records-v3"), "file"),
    (re.compile(r"errata\.csv"), "file"),
    (re.compile(r"conflicts\.csv"), "file"),
    (re.compile(r"gaps-priority"), "file"),
    (re.compile(r"head-yunlong-heibupa"), "card"),
]

FILES = {
    "records-v3": os.path.join(WS, "atlas-index-r2/docs/atlas-index-v3-coverage/records-v3.csv"),
    "errata.csv": SRC["errata"],
    "conflicts.csv": SRC["ledger_conflicts"],
    "gaps-priority": os.path.join(WS, "atlas-index-r2/docs/atlas-index-v3-coverage/gaps-priority.csv"),
    "localities.csv": os.path.join(WS, "atlas-index-r2/docs/atlas-index-v3-coverage/localities.csv"),
    "head-yunlong-heibupa": os.path.join(WS, "atlas-collection/02-form/components/head/head-yunlong-heibupa.yaml"),
}


def tokens_of(text):
    """返回 [(token, family)]，按出现顺序去重，重叠片段只留长匹配。"""
    hits = []
    if not text:
        return hits
    taken = []
    for pat, fam in TOKEN_PATTERNS:
        for m in pat.finditer(text):
            s, e = m.span()
            if any(not (e <= s2 or s >= e2) for s2, e2 in taken):
                continue
            taken.append((s, e))
            hits.append((m.group(0), fam, s))
    hits.sort(key=lambda x: x[2])
    seen, out = set(), []
    for t, fam, _ in hits:
        if t in seen:
            continue
        seen.add(t)
        out.append((t, fam))
    return out


def resolve(token, fam):
    """-> (verdict, resolved_to, detail)"""
    if fam == "passage":
        r = PASSAGES.get(token)
        if not r:
            return "假", "", "passages.csv 无此 passage_id"
        return "真", "passages.csv:%s" % token, "grade %s｜%s" % (r["evidence_grade"], r["modern_branch"])
    if fam == "evidence":
        kind = token[2]
        if token in EVID_SETS[kind]:
            return "真", "01-evidence/%s/%s.yaml" % (
                {"L": "literature", "P": "photos", "M": "objects"}[kind], token), "编号在册"
        return "假", "", "01-evidence 下无此编号"
    if fam == "errata":
        r = ERRATA.get(token)
        if r:
            return "真", "errata.csv:%s" % token, "支系 %s｜%s" % (r["支系"], r["建议处置"])
        return "假", "", "errata.csv 无此编号"
    if fam == "ledger_conflict":
        return ("真", "conflicts.csv:%s" % token, "勘误台账冲突条") if token in LEDGER_CONFLICTS else ("假", "", "勘误台账无此冲突")
    if fam == "matrix_cell":
        return ("真", "age-marriage-matrix.csv:%s" % token, MATRIX[token]["branch"]) if token in MATRIX else ("假", "", "matrix 无此格")
    if fam == "sameperson_group":
        gid = "G" + token[-2:]
        r = SP_LEDGER.get(gid)
        if r:
            return "真", "sameperson-ledger.csv:%s" % gid, "branch=%s｜%s" % (r["branch"], r["status"])
        return "假", "", "sameperson-ledger 无此组"
    if fam == "sameperson_candidate":
        r = SP_CAND.get("G%s-R%s" % (token[4:6], token[-1]))
        if r:
            return "真", "candidates.csv:%s" % token, "branch=%s｜%s" % (r["branch"], r["view"])
        return "假", "", "candidates 无此候选"
    if fam == "negative":
        return ("真", "01-evidence/negative/%s.yaml" % token, "阴性档案在册") if token in NEGATIVE else ("假", "", "negative 目录无此条")
    if fam == "source":
        return ("真", "sources.csv:%s" % token, SOURCES[token]["类型"]) if token in SOURCES else ("假", "", "sources.csv 无此源")
    if fam == "v1_conflict":
        return "真", "v1 branch-components/README 冲突表", "v1 自定义冲突号，仅本档内可解析"
    if fam == "round11_label":
        return "缺链", "", "仓库无 R11-XX 编号体系（round11 用 serial/item_no），该标签无法定位到具体记录"
    if fam == "file":
        return ("真", os.path.relpath(FILES[token], WS), "文件在册") if os.path.exists(FILES[token]) else (
            "缺链", "", "仓库无此文件名")
    if fam == "card":
        return ("真", os.path.relpath(FILES[token], WS), "旧卡在册（旧值，已由 E-01…E-09 勘误）") if os.path.exists(FILES[token]) else (
            "缺链", "", "无此卡")
    return "缺链", "", "未知引用族"


# 逐条实质复核：引用存在但内容不支撑的，判「假」并写明差在哪
SUBSTANCE = {
    ("yunlong", "C01", "image_basis"): (
        "假", "R11 云龙池 5 幅中「头饰可见」的 2 幅是男子宽檐彩帽（AC11-e77cdf3162c31e51）与老人灰毡帽"
               "（AC11-5d12e5b3f8695e6e），与女性「菱形大包头」不是同一形制；且该池原文「未逐图注村籍」"),
    ("yunlong", "C01", "text_basis"): (
        "假", "TX16-29 原文只有「菱形大包头／右顶端插花」；「串珠飘带」见 E-L022（云龙山区少女服），"
               "「缨须」库内无原文，两句被写进了同一条引用"),
    ("diannan", "C01", "text_basis"): (
        "假", "TX16-28 原文只列类名「帽」；「圆形平顶＋葵花饰」出自 E-L001／E-L013，不在本条"),
    ("diannan", "C02", "text_basis"): (
        "假", "TX16-28 原文只写「上衣」；衬衣／长衣／坎肩三层分解出自 E-L002／E-L013，不在本条"),
    ("diannan", "C04", "text_basis"): (
        "假", "TX16-28 原文只写「围腰、方巾」；「黑色」「大」「绣花」与 72×96 均出自 E-L013"),
    ("diannan", "C07", "text_basis"): (
        "假", "TX16-28 原文只写「裤子、扎脚带」；「宽腰大裆」出自 E-L002／E-L013"),
    ("diannan", "C08", "text_basis"): (
        "假", "TX16-28 原文只写「绣花鞋」；「船形」出自 E-L026／E-M002，本条无「船形」二字"),
}

AUDIT_ROWS = []


def audit(file, row, field, text, branch=None, cid=None):
    for token, fam in tokens_of(text):
        verdict, where, detail = resolve(token, fam)
        if branch and cid:
            key = (branch, cid, field)
            if key in SUBSTANCE:
                verdict, detail = SUBSTANCE[key]
                where = where or "（见 detail）"
        AUDIT_ROWS.append(dict(
            v1_file=file, v1_row=row, field=field, ref_token=token, ref_type=fam,
            resolved_to=where, verdict=verdict, detail=detail, branch=branch or "", cid=cid or ""))


for r in V1_COMP:
    row = "%s/%s" % (r["branch_id"], r["component_id"])
    for f in ("image_basis", "text_basis", "conflict_ids"):
        audit("branch-components.csv", row, f, r[f], r["branch_id"], r["component_id"])

for r in V1_SUM:
    for f in ("still_missing", "maturity_score"):
        audit("branch-summary.csv", "rank=%s" % r["rank"], f, r[f])

MD_FILES = ["branch-%s.md" % b["key"] for b in BRANCHES]
for fn in MD_FILES:
    path = os.path.join(V1, fn)
    if not os.path.exists(path):
        continue
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            if not line.strip():
                continue
            audit(fn, "L%d" % i, "line", line)


# --------------------------------------------------------------------------
# 2 v4 落位：村籍是否为原文依据（L3 乡镇级上限，村只在原文点名时用）
# --------------------------------------------------------------------------
RECORDS = read_csv(SRC["records"])
LOCATIONS = read_csv(SRC["locations"])


def count_records(branch_ids, l3=None, empty_raw=False):
    n = 0
    for r in RECORDS:
        if r["branch_id"] not in branch_ids:
            continue
        if l3 is not None and r["l3"] != l3:
            continue
        if empty_raw and (r["locality_raw"] or "").strip():
            continue
        if empty_raw is False and l3 is not None and not (r["locality_raw"] or "").strip():
            continue
        n += 1
    return n


V_ID = {
    "yunlong": ["yunlong", "yunlong-guanping", "yunlong-changxin", "yunlong-baishi",
                "yunlong-nuodeng", "yunlong-baofeng"],
    "diannan": ["heqing-diannan"],
    "zhoucheng": ["dali-zhoucheng"],
    "xizhou": ["dali-xizhou"],
    "fengyu": ["eryuan-fengyu", "eryuan-fengyu-villages"],
    "dengchuan-yousuo": ["eryuan-dengchuan"],
    "heqing": ["heqing", "heqing-dianbei"],
    "lanping": ["lanping", "lanping-jinding", "lanping-yingpan", "lanping-shideng",
                "lanping-zhongpai", "lanping-hexi"],
    "jinhua": ["jianchuan-jinhua", "jianchuan-jinhua-sangling"],
}

# (branch, 村, 幅数, 原文属性, 处置, 说明)
VILLAGE = [
    ("yunlong", "长新乡·大达村", 3, "原文只述场所", "降长新乡",
     "locality_raw「长新乡大达村古戏台／大达村、箐干坪古戏台」，戏台是演出场所，非穿者村籍"),
    ("yunlong", "诺邓镇·天池村", 3, "原文只述场所", "降诺邓镇",
     "locality_raw「诺邓镇天池村梨花节会场」，会场非村籍"),
    ("yunlong", "诺邓镇·诺邓村", 1, "原文只述场所", "降诺邓镇",
     "locality_raw「诺邓镇诺邓村」，登记对象是「传统文化保护区」本体，不是某件服饰的产地"),
    ("yunlong", "关坪乡（乡级）", 27, "原文点名（SRC-13／14 述关坪村）", "保留乡级",
     "原文只到乡与村名，未到自然村；按 L3 上限记乡级"),
    ("yunlong", "R11 云龙池", 5, "无原文（「未逐图注村籍」）", "降县级",
     "round11 逐图注记原文即「专辑分组：云龙白族；未逐图注村籍」"),
    ("diannan", "金墩乡（乡级）", 94, "原文只到「鹤庆甸南」", "保留乡级",
     "loc_status 全为 town_only；「甸南」是片区名，不是行政村"),
    ("diannan", "金墩乡·化龙村", 8, "编者推断", "不升村",
     "locality_raw 自注「原文『鹤庆甸南』，化龙村为刺绣名村」，村名是编者按名村补入，非原文"),
    ("zhoucheng", "喜洲镇·周城村", 43, "原文点名", "保留村级",
     "locality_raw 明写「周城村／大理市喜洲镇周城村」等"),
    ("zhoucheng", "喜洲镇·周城村（无原文子集）", 34, "无原文（locality_raw 空）", "降喜洲镇",
     "kind 为 documentary／exhibition／object／person 的 34 行只有索引归并，无逐条地点原文"),
    ("zhoucheng", "SP-G10／G11（婚礼、展演）", 9, "无原文（只到 branch key）", "降喜洲镇",
     "candidates.village_basis 只写 dali-zhoucheng，非逐图村籍原文；且为婚礼现场与展演"),
    ("xizhou", "喜洲镇·喜洲村", 24, "原文点名", "保留村级", "locality_raw「喜洲村」等"),
    ("xizhou", "喜洲镇·城北村", 6, "原文点名", "保留村级", "locality_raw「大理市喜洲镇城北村」"),
    ("xizhou", "喜洲镇·仁里邑村", 1, "原文点名", "保留村级", "locality_raw「仁里邑」"),
    ("fengyu", "凤羽镇·佛堂村", 15, "原文点名", "保留村级", "locality_raw「凤羽镇/佛堂村」"),
    ("fengyu", "凤羽镇·凤翔村", 3, "原文点名", "保留村级", "locality_raw「凤羽镇/凤翔村」"),
    ("fengyu", "凤羽镇·起凤村", 8, "原文点名", "保留村级", "locality_raw「凤羽镇/起凤村」"),
    ("dengchuan-yousuo", "右所镇·团结村（城西组）", 3, "原文点名", "保留村级", "locality_raw「右所镇/团结村城西组」"),
    ("dengchuan-yousuo", "右所镇·幸福村（西河埂）", 6, "原文点名", "保留村级", "locality_raw「右所镇/幸福村西河埂」"),
    ("dengchuan-yousuo", "邓川镇·中和村", 1, "原文点名", "保留村级", "locality_raw「邓川镇/中和村」"),
    ("dengchuan-yousuo", "邓川镇·沙坝街（集市）", 1, "原文只述场所", "降邓川镇",
     "locality_raw「邓川镇/沙坝街（集市）」，集市是拍摄场所"),
    ("heqing", "（无村键）", 0, "无原文", "维持县级", "库内无松桂／六合村键，84 幅是鹤庆县池"),
    ("lanping", "营盘镇·黄梅村", 6, "原文只述场所", "降营盘镇", "年猪饭／腊八节活动场地，未述穿者所属村"),
    ("lanping", "石登乡·三角河村", 4, "原文只述场所", "降石登乡", "locality_raw「三角河村故科草坪」，民歌大赛场地"),
    ("lanping", "河西乡·共兴村", 1, "原文只述场所", "降河西乡", "拜日旺活动场地"),
    ("lanping", "金顶街道·文兴社区", 4, "原文只述场所", "降金顶街道", "刺绣进校园活动场地"),
    ("jinhua", "金华镇·桑岭村", 1, "原文点名", "保留村级", "locality_raw「剑川县金华镇桑岭村」"),
]

VILLAGE_STATS = {}
for b, v, n, basis, act, note in VILLAGE:
    s = VILLAGE_STATS.setdefault(b, dict(claims=0, kept=0, downgraded=0, kept_list=[], down_list=[]))
    s["claims"] += 1
    if act.startswith("保留") and "村" in v:
        s["kept"] += 1
        s["kept_list"].append(v)
    elif act.startswith("降"):
        s["downgraded"] += 1
        s["down_list"].append(v)
    elif act.startswith("不升") or act.startswith("维持"):
        s["downgraded"] += 1
        s["down_list"].append(v)


# --------------------------------------------------------------------------
# 3 部件清单重编：v1 的 12 格 → 术语 37 名
# --------------------------------------------------------------------------
PARTS = {r["part_id"]: r for r in TERM_PARTS}
V1_ROWS = {}
for r in V1_COMP:
    V1_ROWS[(r["branch_id"], r["component_id"])] = r


def faces_of(text):
    if not text or text.strip() in ("—", "-", ""):
        return []
    return [t for t in re.split(r"[／/、,，]", text) if t.strip() and t.strip() != "—"]


def part_declared(branch_token, part):
    return branch_token in (part["branches_evidence"] or "")


BRANCH_PARTS = []
for b in BRANCHES:
    bid = b["key"]
    emitted = set()
    for cid in ["C%02d" % i for i in range(1, 13)]:
        v1 = V1_ROWS.get((bid, cid))
        if not v1:
            continue
        if cid in STRUCT_CELLS:
            slot_type, part_id, part_name = STRUCT_CELLS[cid]
            rows = [(part_id, part_name, "", "")]
        elif (bid, cid) in CELL_SLOT:
            slot_type, part_id, part_name = CELL_SLOT[(bid, cid)]
            rows = [(part_id, part_name, "", "")]
        else:
            if (bid, cid) not in CELL_PARTS:
                continue
            slot_type = "部件"
            rows = []
            for pid, alias_id, why in CELL_PARTS[(bid, cid)]:
                rows.append((pid, PARTS[pid]["standard_name"], alias_id, why))
        for part_id, part_name, alias_id, why in rows:
            st = v1["status"]
            status = st
            meas = MEASURABLE.get((bid, part_id))
            measurable = "是" if (meas and meas[0]) else "否"
            if (bid, cid) == ("zhoucheng", "C05"):
                status = "text_only"
            faces_s = faces_of(v1["faces_strict"])
            faces_n = faces_of(v1["faces_near"])
            se = SAME_ERA_NOTE.get((bid, cid))
            same_era = se[0] if se else ("是" if v1["same_era_text"] == "是" else "否")
            grade = se[1] if se else ""
            if not grade:
                for t, fam in tokens_of(v1["text_basis"]):
                    if fam == "passage" and t in PASSAGES:
                        g = PASSAGES[t]["evidence_grade"]
                        if not grade or g < grade:
                            grade = g
            item = dict(
                branch_id=bid, branch_cn=b["cn"],
                part_id=part_id,
                part_name=part_name if slot_type != "部件" else PARTS[part_id]["standard_name"],
                part_class=PARTS[part_id]["part_class"] if slot_type == "部件" else "非部件",
                parent_part=PARTS[part_id]["parent_part"] if slot_type == "部件" else "",
                slot_type=slot_type,
                v1_cell=cid, v1_component=v1["component"],
                v1_status=st, status=status,
                faces_strict="／".join(faces_s), faces_near="／".join(faces_n),
                measurable=measurable,
                measurable_ref=(meas[1] if meas and meas[0] else ""),
                same_era_text=same_era,
                text_refs=v1["text_basis"] if slot_type != "STRUCTURE" else v1["text_basis"],
                image_refs=v1["image_basis"],
                evidence_grade=grade,
                conflict_ids=v1["conflict_ids"],
                alias_id=alias_id,
                note=(why + "｜" if why else "") + (v1["note"] if slot_type == "部件" else v1["note"]),
            )
            idx = len(AUDIT_ROWS)
            BRANCH_PARTS.append(item)
            emitted.add(part_id)
    # 术语表声明该支系有、v1 没有的部件：立缺格
    for p in TERM_PARTS:
        if p["part_id"] in emitted:
            continue
        if not part_declared(b["token"], p):
            continue
        BRANCH_PARTS.append(dict(
            branch_id=bid, branch_cn=b["cn"], part_id=p["part_id"],
            part_name=p["standard_name"], part_class=p["part_class"],
            parent_part=p["parent_part"], slot_type="部件",
            v1_cell="—", v1_component="（v1 无此格）", v1_status="—", status="gap",
            faces_strict="", faces_near="", measurable="否", measurable_ref="",
            same_era_text="否", text_refs="", image_refs="", evidence_grade="",
            conflict_ids="", alias_id="",
            note="术语表 parts.csv 的 branches_evidence 声明本支系有该部件，v1 档案无任何证据格；"
                 "按「术语有、档案无」立缺格，不补证据"))


# --------------------------------------------------------------------------
# 4 重算成熟度：三条判据只给状态，不下形制结论
# --------------------------------------------------------------------------
MATURITY = []
for b in BRANCHES:
    bid = b["key"]
    rows = [r for r in BRANCH_PARTS if r["branch_id"] == bid and r["slot_type"] == "部件"]
    for r in rows:
        r["_c1"] = len(faces_of(r["faces_strict"])) >= 2
        r["_c2"] = r["measurable"] == "是"
        r["_c3"] = r["same_era_text"] == "是"
        r["_n"] = sum([r["_c1"], r["_c2"], r["_c3"]])
    ready_rows = [r for r in rows if r["_n"] == 3]
    best = max([r["_n"] for r in rows], default=0)
    closest = [r for r in rows if r["_n"] == best and best > 0]
    if ready_rows:
        status = "ready"
    elif best > 0:
        status = "partial"
    else:
        status = "not-ready"
    missing = []
    if not any(r["_c1"] for r in rows):
        missing.append("①面≥2（无任何部件握两个严格面）")
    if not any(r["_c2"] for r in rows):
        missing.append("②可量比例参照（本支无可用数值记录）")
    if not any(r["_c3"] for r in rows):
        missing.append("③同代原文依据（本支无当代逐部件文本）")
    MATURITY.append(dict(
        branch_id=bid, branch_cn=b["cn"], status=status,
        c1_faces2="是" if any(r["_c1"] for r in rows) else "否",
        c2_measurable="是" if any(r["_c2"] for r in rows) else "否",
        c3_same_era_text="是" if any(r["_c3"] for r in rows) else "否",
        missing_criteria="；".join(missing) if missing else "无（三条件在某一格齐）",
        cells_total=len(rows),
        cells_faces2=sum(1 for r in rows if r["_c1"]),
        cells_measurable=sum(1 for r in rows if r["_c2"]),
        cells_text=sum(1 for r in rows if r["_c3"]),
        closest_cells="；".join("%s(%d/3)" % (r["part_name"], r["_n"]) for r in closest[:4]),
        why_not_ready=("" if status == "ready" else
                       "无任何部件格同时满足三条：最好的一格只握 %d/3" % best),
        next_action=("补同件另一面 + 一次带尺实量" if not any(r["_c1"] for r in rows) and not any(r["_c2"] for r in rows)
                     else "缺项补齐即可进 ready" if status == "partial" else "需先有部件级证据"),
    ))

# --------------------------------------------------------------------------
# 5 矛盾清单
# --------------------------------------------------------------------------
CONFLICTS = [
    dict(id="C2-01", kind="v1↔术语/证据层", scope="全库",
         topic="「全库无任何可量比例参照」与库内 4 组数值记录相左",
         a="v1 README「② 可量比例参照：0 条」「唯一带数值的记录已撤回」",
         a_src="docs/atlas-branch-dossiers/README.md §一、§4.3",
         b="E-M010 周城围腰带 94.6×15.5 cm；E-L013 甸南帽檐 30／帽口 15／褶 60、围腰 72×96、飘带 58、方巾 43、袖套 22×25 cm；E-L027 中老年黑帕长六七尺宽六七寸；parts.csv part-04 同数",
         b_src="01-evidence/objects/E-M010.yaml；01-evidence/literature/E-L013.yaml；E-L027.yaml；parts.csv part-04 note",
         resolution="②仍未达成，但不是「0 条数值」，而是「4 组数值都无法与同件多面图配对」；v2 在该 4 个格记 measurable=是 并注明只到物件尺寸、不是穿戴比例",
         severity="高", status="已改口径"),
    dict(id="C2-02", kind="v1↔术语", scope="云龙",
         topic="C05「系带／腰带」的文本其实是飘带",
         a="branch-components 云龙 C05：component=系带／腰带，text=TX16-29「腰间红色绣花飘带」",
         a_src="branch-components.csv yunlong/C05",
         b="术语把腰带 part-21 与飘带 part-22 分列，part-22 branches_evidence 含「云龙·山地」",
         b_src="parts.csv part-21／part-22",
         resolution="重编为 part-22 飘带；云龙 part-21 腰带变为缺格（术语有、档案无）",
         severity="中", status="已重编"),
    dict(id="C2-03", kind="v1↔术语", scope="全库",
         topic="C03「袖·袖形与袖缘」在 37 个正名里无对应部件",
         a="v1 把「袖」当作独立可穿戴部件计数（9 支系 × 1 格）",
         a_src="branch-components.csv 各支 C03",
         b="parts.csv 只有 part-15 袖套（套于前臂的另一件物），无「袖」部件；袖形只能是长衣／衬衣的属性",
         b_src="parts.csv part-15；part-11 position 字段",
         resolution="v2 记 slot_type=属性(attr)，挂 part-11／part-12，不单列部件；术语表需补槽位，本轮不自造名",
         severity="中", status="记属性，待术语表补槽"),
    dict(id="C2-04", kind="v1↔术语", scope="全库",
         topic="C06「下摆与开衩」同样无正名",
         a="v1 把下摆与开衩当作独立部件格",
         a_src="branch-components.csv 各支 C06",
         b="parts.csv 无下摆／开衩部件，属长衣属性（part-11 position 提到「前短后长」）",
         b_src="parts.csv part-11",
         resolution="v2 记属性，挂 part-11",
         severity="低", status="记属性"),
    dict(id="C2-05", kind="v1↔术语", scope="全库",
         topic="C11 背面结构／C12 支系归属不是部件，不能与 37 名对齐",
         a="v1 自己在 README 声明结构行不计入 99 格，但 CSV 里仍占 108 行",
         a_src="README §三分表说明、verification.md §三",
         b="parts.csv 37 条全部是穿戴部件／形制分档，无结构行与支系行",
         b_src="parts.csv",
         resolution="v2 保留两类行但标 slot_type=STRUCTURE／BRANCH，部件计数与成熟度只用 slot_type=部件",
         severity="低", status="已分离"),
    dict(id="C2-06", kind="v1↔术语", scope="甸南",
         topic="「头饰」一格把圆帽与盘盘帽并成一物",
         a="甸南 C01 记「黑圆帽·花冠饰」，不区分日常圆帽与新娘盘盘帽",
         a_src="branch-components.csv diannan/C01",
         b="parts.csv 把 part-03 圆帽（中老年日常）与 part-04 盘盘帽（新娘）分列，并注明术语内部 C06 待裁",
         b_src="parts.csv part-03／part-04 notes",
         resolution="按 TX16-28「帽」＋E-L001/E-L013 帽檐 30 归 part-04（新娘档）；part-03 立缺格",
         severity="中", status="已拆分"),
    dict(id="C2-07", kind="术语内部（影响 v1 归类）", scope="甸南",
         topic="「大围腰」该落 part-18 还是 part-19",
         a="aliases.csv a082「大围腰」→ part-18（礼服档称法）",
         a_src="aliases.csv a082",
         b="parts.csv part-19 note 写「甸南（大围腰 72×96）」；part-18 note 又写甸南长短两档并存",
         b_src="parts.csv part-18／part-19 notes",
         resolution="并列不裁：v2 两个 part_id 都登记（part-18 短围腰／part-19 长围腰），标术语内部待裁，不择一",
         severity="中", status="并列"),
    dict(id="C2-08", kind="v1↔术语", scope="周城",
         topic="周城新娘冠被当作该支头饰的唯一代表",
         a="周城 C01 只收 SP-G10／G11 的新娘冠，未标场合",
         a_src="branch-components.csv zhoucheng/C01",
         b="parts.csv part-08 明言「与甸南盘盘帽是两套不同新娘头饰，不可互替」，且周城日常头帕另有其物",
         b_src="parts.csv part-08 note",
         resolution="v2 在格内写明「新娘/展演档」，日常头帕（part-01）另记缺格",
         severity="中", status="已加场合限定"),
    dict(id="C2-09", kind="v1↔术语", scope="喜洲",
         topic="「缠足」被当作鞋部件的一部分",
         a="喜洲 C08 名为「鞋／足（含缠足争点）」",
         a_src="branch-components.csv xizhou/C08",
         b="parts.csv 无「足制」槽位；part-29 绣花鞋 position 只写足部包覆",
         b_src="parts.csv part-29",
         resolution="缠足作争点保留在 part-29 属性与冲突列，不另立部件",
         severity="低", status="记属性"),
    dict(id="C2-10", kind="v1↔术语", scope="甸南",
         topic="「首饰」类名与 part-33 银三件不是一回事；花冠饰其实是帽饰",
         a="甸南 C10 记「SP-G08 花冠饰、胸花」＋TX16-28「首饰」",
         a_src="branch-components.csv diannan/C10",
         b="花冠饰属 part-04 盘盘帽的帽花（parts.csv part-04 motifs），part-33 银三件指领褂右襟挂件",
         b_src="parts.csv part-04／part-33",
         resolution="花冠饰移出 C10，记入 part-04；C10 只保留 part-33 且标「类名非逐件名」",
         severity="中", status="已移格"),
    dict(id="C2-11", kind="v1↔v4 落位", scope="云龙",
         topic="round11 云龙池被当村级图像依据，且「头可见 2 幅」是男帽与毡帽",
         a="云龙 C01 image_basis「R11-YL head 可见 2 幅（全为正面）」",
         a_src="branch-components.csv yunlong/C01",
         b="observations.json 该池 5 幅原文「专辑分组：云龙白族；未逐图注村籍」；头饰可见者为 AC11-e77cdf3162c31e51（男子宽檐彩帽）与 AC11-5d12e5b3f8695e6e（老人灰毡帽）",
         b_src="docs/atlas-form-round11/observations.json serial 251／255",
         resolution="降县级；该图像依据判「假」，云龙 C01 只剩 TX16-29 一条文本依据",
         severity="高", status="已降级"),
    dict(id="C2-12", kind="v1↔v4 落位", scope="周城",
         topic="婚礼／展演图（G10／G11）被当周城形制依据",
         a="周城 C01／C02／C11 用 SP-G10、SP-G11 的正／背图",
         a_src="branch-components.csv zhoucheng/C01,C02,C11",
         b="candidates.csv 的 village_basis 只写 branch key「dali-zhoucheng」，无逐图村籍原文；内容为婚礼现场与展演",
         b_src="sameperson-angles/candidates.csv G10-*、G11-*",
         resolution="降镇级（喜洲镇），并注明场所为婚礼／展演，不作日常头饰依据",
         severity="高", status="已降级"),
    dict(id="C2-13", kind="v1↔v4 落位", scope="兰坪",
         topic="四个村名全是活动场地，不是穿者村籍",
         a="兰坪册「村键：文兴社区、黄梅村、三角河村、共兴村」",
         a_src="branch-lanping.md §0 村键行",
         b="records-v3 对应记录 kind 为年猪饭／腊八节／民歌大赛／拜日旺／刺绣进校园，locality_raw 是场地；主池 86 幅为 county_only",
         b_src="records-v3.csv L04-*／L11-00／L27-*／L17-*",
         resolution="四个村全部降为乡／街道级，只作活动地；并指出 v1 引用的文件名「localities.csv」在仓库不存在（实为 locations.csv）",
         severity="高", status="已降级"),
    dict(id="C2-14", kind="v1↔v4 落位", scope="喜洲",
         topic="口径写「村键=仁里邑村」，实际计入的是喜洲村与城北村",
         a="branch-xizhou.md 村键「大理市｜喜洲镇｜仁里邑村」",
         a_src="branch-xizhou.md §0",
         b="records-v3 该支 32 幅：喜洲村 24、城北村 6、仁里邑村 1、镇级 1",
         b_src="records-v3.csv branch_id=dali-xizhou",
         resolution="口径改写为「喜洲村为主、城北村次之、仁里邑 1 幅」，不把三类合成「仁里邑」",
         severity="中", status="已改写"),
    dict(id="C2-15", kind="v1↔v4 落位", scope="甸南",
         topic="化龙村是编者按「刺绣名村」补的，不是原文",
         a="甸南相关 8 幅被登记到「化龙村」",
         a_src="records-v3.csv l3=化龙村（branch_id 空）",
         b="locality_raw 自注「金墩乡（甸南片区；原文『鹤庆甸南』，化龙村为刺绣名村）」",
         b_src="records-v3.csv locality_raw",
         resolution="不升村，维持金墩乡级；化龙村只作线索",
         severity="中", status="维持乡级"),
    dict(id="C2-16", kind="v1↔证据分级", scope="凤羽／邓川右所",
         topic="一条 D 级句被两地同时当「同代逐部件文本」",
         a="凤羽 C01 与邓川 C01 都用 TX16-27 作 same_era=是",
         a_src="branch-components.csv fengyu/C01、dengchuan-yousuo/C01",
         b="TX16-27 一句四地并置（牛街三营／凤羽／乔后西山／邓川），等级 D（期刊 PDF 转引）",
         b_src="passages.csv TX16-27（evidence_grade=D）",
         resolution="两格保留 same_era=是，但标 D 级与「一句四地」，不得当四支独立证据",
         severity="中", status="已标注"),
    dict(id="C2-17", kind="v1内部", scope="甸南",
         topic="「船形绣花鞋」原文没有「船形」",
         a="甸南 C08 text_basis「TX16-28 船形绣花鞋」",
         a_src="branch-components.csv diannan/C08",
         b="TX16-28 原文只写「绣花鞋」；「船形」见 E-L026、E-M002",
         b_src="passages.csv TX16-28；literature/E-L026.yaml",
         resolution="引用判假：形制分档（part-30 船头鞋）待图，正文按原文记「绣花鞋」",
         severity="中", status="已改引用"),
    dict(id="C2-18", kind="v1内部", scope="甸南",
         topic="「黑色大围腰」的颜色与尺寸挂错了出处",
         a="甸南 C04 text_basis「TX16-28 黑色大围腰＋绣花方巾」",
         a_src="branch-components.csv diannan/C04",
         b="TX16-28 只列类名「围腰、方巾」；黑色、尺寸 72×96 出自 E-L013",
         b_src="passages.csv TX16-28；literature/E-L013.yaml",
         resolution="引用判假：改挂 E-L013，并把 72×96 记入 measurable",
         severity="中", status="已改引用"),
    dict(id="C2-19", kind="术语有·档案无", scope="凤羽／邓川／周城",
         topic="鱼尾帽（part-05）在九支系档案里一条记录也没有",
         a="术语 parts.csv part-05 的 branches_evidence 含洱源·凤羽、洱源·邓川/右所、剑川·沙溪、宾川·萂村（待判）",
         a_src="parts.csv part-05",
         b="v1 九支系无任何鱼尾帽／凤凰帽证据格；凤羽头饰依据是「黑点白头帕」",
         b_src="branch-components.csv fengyu/C01",
         resolution="v2 为凤羽、邓川右所立 part-05 缺格（术语有、档案无），不补证据",
         severity="高", status="立缺格"),
    dict(id="C2-20", kind="v1↔术语", scope="全库",
         topic="麂皮褂（part-14）只有设计稿一行，不能进九支系清单",
         a="parts.csv 为麂皮褂立了槽位，evidence_status=待证，证据是 docs/design/项目结构设计_v3.md",
         a_src="parts.csv part-14",
         b="项目规范「无 pack 不许画」；v1 档案九支系未列此件；设计稿不是证据",
         b_src="00-standards/03-drawing.md；docs/design/项目结构设计_v3.md",
         resolution="维持待证、不入清单；术语表的槽位保留但不计为部件证据",
         severity="低", status="维持待证"),
]


# --------------------------------------------------------------------------
# 6 支系行
# --------------------------------------------------------------------------
SUM_BY = {r["branch_id"]: r for r in V1_SUM}
BRANCH_ROWS = []
for m in MATURITY:
    bid = m["branch_id"]
    b = BIDX[bid]
    s = SUM_BY[bid]
    rows = [r for r in BRANCH_PARTS if r["branch_id"] == bid and r["slot_type"] == "部件"]
    cnt = {}
    for r in rows:
        cnt[r["status"]] = cnt.get(r["status"], 0) + 1
    vs = VILLAGE_STATS.get(bid, dict(claims=0, kept=0, downgraded=0))
    BRANCH_ROWS.append(dict(
        branch_id=bid, branch_cn=b["cn"], group=b["group"], county=b["county"], towns=b["towns"],
        index_branch_ids=b["ids"],
        images_counted=s["images_counted"],
        angle_front=s["angle_front"], angle_side=s["angle_side"],
        angle_back=s["angle_back"], angle_unmarked=s["angle_unmarked"],
        grade_A=s["grade_A"], grade_B=s["grade_B"], grade_C=s["grade_C"],
        v1_rank=s["rank"],
        v1_counts="%s／%s／%s／%s／%s" % (s["confirmed"], s["suspected"], s["text_only"],
                                         s["conflict"], s["missing"]),
        v1_maturity_score=s["maturity_score"],
        v2_parts_listed=len(rows),
        v2_confirmed=cnt.get("confirmed", 0), v2_suspected=cnt.get("suspected", 0),
        v2_text_only=cnt.get("text_only", 0), v2_conflict=cnt.get("conflict", 0),
        v2_missing=cnt.get("missing", 0), v2_gap=cnt.get("gap", 0),
        village_claims=vs["claims"], village_kept=vs["kept"], village_downgraded=vs["downgraded"],
        placement_note="；".join(vs.get("down_list", [])[:3]) or "无降级项",
        maturity_status=m["status"], missing_criteria=m["missing_criteria"],
        evidence_grade=("A" if s["grade_A"] and int(s["grade_A"]) >= 20 else
                        "B" if (int(s["grade_A"]) + int(s["grade_B"])) >= 5 else "C"),
        note="术语重编后部件条目 %d 条（含缺格 %d）" % (len(rows), cnt.get("gap", 0)),
    ))

AUDIT_COUNTS = {}
for r in AUDIT_ROWS:
    AUDIT_COUNTS[r["verdict"]] = AUDIT_COUNTS.get(r["verdict"], 0) + 1

COL_BRANCH = ["branch_id", "branch_cn", "group", "county", "towns", "index_branch_ids",
              "images_counted", "angle_front", "angle_side", "angle_back", "angle_unmarked",
              "grade_A", "grade_B", "grade_C", "v1_rank", "v1_counts", "v1_maturity_score",
              "v2_parts_listed", "v2_confirmed", "v2_suspected", "v2_text_only", "v2_conflict",
              "v2_missing", "v2_gap", "village_claims", "village_kept", "village_downgraded",
              "placement_note", "maturity_status", "missing_criteria", "evidence_grade", "note"]
COL_PART = ["branch_id", "branch_cn", "part_id", "part_name", "part_class", "parent_part",
            "slot_type", "v1_cell", "v1_component", "v1_status", "status", "faces_strict",
            "faces_near", "measurable", "measurable_ref", "same_era_text", "text_refs",
            "image_refs", "evidence_grade", "conflict_ids", "alias_id", "note"]
COL_MAT = ["branch_id", "branch_cn", "status", "c1_faces2", "c2_measurable", "c3_same_era_text",
           "missing_criteria", "cells_total", "cells_faces2", "cells_measurable", "cells_text",
           "closest_cells", "why_not_ready", "next_action"]
COL_CONF = ["id", "kind", "scope", "topic", "a", "a_src", "b", "b_src", "resolution", "severity", "status"]
COL_AUD = ["audit_id", "v1_file", "v1_row", "field", "ref_token", "ref_type", "resolved_to",
           "verdict", "branch", "cid", "detail"]
for i, r in enumerate(AUDIT_ROWS, 1):
    r["audit_id"] = "A%03d" % i

write_csv("branches.csv", BRANCH_ROWS, COL_BRANCH)
write_csv("branch-parts.csv", BRANCH_PARTS, COL_PART)
write_csv("maturity.csv", MATURITY, COL_MAT)
write_csv("conflicts.csv", CONFLICTS, COL_CONF)
write_csv("evidence-audit.csv", AUDIT_ROWS, COL_AUD)

TALLY = {}
for m in MATURITY:
    TALLY[m["status"]] = TALLY.get(m["status"], 0) + 1

if "--check" in sys.argv:
    assert len(BRANCH_ROWS) == 9, len(BRANCH_ROWS)
    assert len(MATURITY) == 9
    assert len(CONFLICTS) == 20
    for r in BRANCH_ROWS:
        assert r["village_claims"] >= 0
    # 每条 v1 引用都必须出现在审计表里
    v1_refs = 0
    for r in V1_COMP:
        for f in ("image_basis", "text_basis", "conflict_ids"):
            v1_refs += len(tokens_of(r[f]))
    assert v1_refs <= len([a for a in AUDIT_ROWS if a["v1_file"] == "branch-components.csv"]), v1_refs
    # 术语映射：除属性／结构行外，part_id 必须真实存在
    for r in BRANCH_PARTS:
        if r["slot_type"] == "部件":
            assert r["part_id"] in PARTS, r["part_id"]
    print("check ok: branches=%d parts=%d maturity=%d conflicts=%d audit=%d" %
          (len(BRANCH_ROWS), len(BRANCH_PARTS), len(MATURITY), len(CONFLICTS), len(AUDIT_ROWS)))
    print("maturity tally:", TALLY)
    print("audit tally:", AUDIT_COUNTS)


# --------------------------------------------------------------------------
# 7 统计与汇总（README / handover / report 共用）
# --------------------------------------------------------------------------
UNIQ = {}
for r in AUDIT_ROWS:
    key = (r["ref_token"], r["verdict"])
    UNIQ[key] = UNIQ.get(key, 0) + 1
UNIQ_VERDICT = {}
for (tok, verdict), n in UNIQ.items():
    UNIQ_VERDICT.setdefault(verdict, []).append(tok)
for k in UNIQ_VERDICT:
    UNIQ_VERDICT[k].sort()

FAKE = [r for r in AUDIT_ROWS if r["verdict"] == "假"]
MISSING = [r for r in AUDIT_ROWS if r["verdict"] == "缺链"]
FAKE_TOKENS = sorted({r["ref_token"] for r in FAKE})
MISSING_TOKENS = sorted({r["ref_token"] for r in MISSING})

PART_SLOT_ROWS = [r for r in BRANCH_PARTS if r["slot_type"] == "部件"]
ATTR_ROWS = [r for r in BRANCH_PARTS if r["slot_type"] == "attr"]
STRUCT_ROWS_ = [r for r in BRANCH_PARTS if r["slot_type"] in ("STRUCTURE", "BRANCH")]
GAP_ROWS = [r for r in BRANCH_PARTS if r["status"] == "gap"]

CONFLICT_BY_KIND = {}
for c in CONFLICTS:
    CONFLICT_BY_KIND[c["kind"]] = CONFLICT_BY_KIND.get(c["kind"], 0) + 1


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


STATUS_CN = {"ready": "ready（三条件齐）", "partial": "partial（握一至两条）",
             "not-ready": "not-ready（三条皆无）"}

readme = []
readme.append("# atlas-branch-dossiers-v2 · 九支系形制档案（v2 升级版）\n")
readme.append("2026-12-26 · 这一层不上网、不采集、不绘图。它做四件事：**逐表验收 v1**、"
              "**并入术语正名**、**并入 v4 落位规则**、**重算分支成熟度**，并把三者互相打架的地方逐条列出来。\n")
readme.append("## 〇 一句话结论\n")
readme.append("- 九支系重编后共 **%d 个部件条目**（slot_type=部件），另有属性行 %d、结构／支系行 %d；"
              "其中 **gap（术语表有、档案无）%d 条**。confirmed 仍为 **0**。"
              % (len(PART_SLOT_ROWS), len(ATTR_ROWS), len(STRUCT_ROWS_), len(GAP_ROWS)))
readme.append("- 成熟度三态：**ready %d／partial %d／not-ready %d**。没有一支 ready——三条件里"
              "「可量比例参照」至今没有任何一格能与同件多面图配对。"
              % (TALLY.get("ready", 0), TALLY.get("partial", 0), TALLY.get("not-ready", 0)))
readme.append("- v1 证据引用逐条回查：**%d 条引用落在 %d 个引用实例上**，其中真 %d、假 %d、缺链 %d"
              "（按唯一引用算：真 %d／假 %d／缺链 %d）。错的标错，一条没删。"
              % (len({r["ref_token"] for r in AUDIT_ROWS}), len(AUDIT_ROWS),
                 AUDIT_COUNTS.get("真", 0), AUDIT_COUNTS.get("假", 0), AUDIT_COUNTS.get("缺链", 0),
                 len(UNIQ_VERDICT.get("真", [])), len(UNIQ_VERDICT.get("假", [])),
                 len(UNIQ_VERDICT.get("缺链", []))))
readme.append("- 矛盾 **%d 条**（v1↔术语／v1↔v4 落位／v1 内部／术语有·档案无），全部并列双方与出处，没有一条被择一。\n"
              % len(CONFLICTS))
readme.append("## 一 与 v1 的关系\n")
readme.append("v1 是 `docs/atlas-branch-dossiers/`（R17 产出）。本目录**不覆盖 v1**，只做三件事：验收其引用、"
              "把它的 11 个部件格按术语 37 名重编、按 v4 落位规则收紧村籍。凡与 v1 不同处，"
              "一律在本目录 `conflicts.csv` 里留一条，写清 A／B 两方与出处。\n")
readme.append("## 二 术语并入（37 个部件正名）\n")
readme.append("规则：v1 的部件名一律经 `docs/atlas-form-terminology/aliases.csv` 映射到 `part_id`；"
              "术语表没有的名字**不自造**，改记 `slot_type=属性`（挂在长衣／领褂上）或 `slot_type=结构行`。\n")
readme.append(md_table(
    ["v1 部件格", "落到哪个 part_id", "依据（别名号）"],
    [["C01 头饰", "part-01 头帕 / part-04 盘盘帽 / part-08 新娘冠（按支系分）", "a006 包头、a030 帽、a041 花冠"],
     ["C02 上衣·领襟", "part-10 衬衣 / part-11 长衣 / part-12 领褂", "a059 坎肩、a065 领褂（邓川配套）"],
     ["C03 袖", "**无正名** → 属性挂 part-11／part-12", "只此一条（part-15 袖套是另一件物）"],
     ["C04 围腰／围裙", "part-18 围腰 / part-19 长围腰", "a075 围裙、a082 大围腰、a086 宽长大围腰"],
     ["C05 系带／腰带", "part-21 腰带 / part-22 飘带", "a092 绣花腰带、a093 围腰带、a095 飘带"],
     ["C06 下摆与开衩", "**无正名** → 属性挂 part-11", "—"],
     ["C07 裤／裙", "part-25 大裆裤（裙 part-27 无格）", "a102 宽腰大裆裤、a106 长裤"],
     ["C08 鞋／足", "part-29 绣花鞋 / part-30 船头鞋（分档）", "a121 胶底绣花鞋、a123 船形绣花鞋"],
     ["C09 披挂", "part-13 羊皮褂", "a066 白羊皮褂"],
     ["C10 银饰／首饰", "part-33 银三件（part-34/35/36/37 无格）", "a131 银质三须、a134 银三件"],
     ["C11 背面结构", "**非部件** → slot_type=STRUCTURE", "—"],
     ["C12 支系归属", "**非部件** → slot_type=BRANCH", "—"]]))

readme.append("\n缺口清单（术语表声明该支系有、v1 一格证据也没有，共 %d 条）——这是「术语有·档案无」的直接体现：\n"
              % len(GAP_ROWS))
gap_by_branch = {}
for g in GAP_ROWS:
    gap_by_branch.setdefault(g["branch_cn"], []).append("%s %s" % (g["part_id"], g["part_name"]))
readme.append(md_table(["支系", "立缺格的部件"],
                       [[k, "、".join(v)] for k, v in gap_by_branch.items()]) if gap_by_branch else "（无）")

readme.append("\n## 三 v4 落位复核（村籍必须是原文）\n")
readme.append("出处：`docs/design/项目结构设计_v4.md` §七-6「收录粒度上限 L3 乡镇级；L4 仅在两份独立证据时下沉」。"
              "本目录执行的判据是：**原文没点名某村 → 不写村；原文点名但只是活动／拍摄场所 → 也不作村籍，降镇级并注明。**\n")
readme.append(md_table(
    ["支系", "村（或地块）", "幅", "原文属性", "处置", "说明"],
    [[b, v, n, basis, act, note] for b, v, n, basis, act, note in VILLAGE]))
readme.append("\n汇总（branches.csv 的 village_* 三列同源）：\n")
readme.append(md_table(["支系", "村级声明", "保留村级", "降为镇/县级"],
                       [[BIDX[k]["cn"], s["claims"], s["kept"], s["downgraded"]]
                        for k, s in VILLAGE_STATS.items()]))

readme.append("\n## 四 成熟度重算\n")
readme.append("判据（与 v1 同口径，不放宽）：① 正／侧／背至少两面（严格 90°侧、180°背，45°侧背不算）；"
              "② 可量比例参照（显式数值，不由像素反推）；③ 同代原文依据。**三条在同一个部件格上齐才算 ready**。\n")
readme.append(md_table(
    ["支系", "状态", "①面≥2", "②可量", "③同代文", "缺哪条", "最接近的格", "下一步"],
    [[m["branch_cn"], STATUS_CN[m["status"]], m["c1_faces2"], m["c2_measurable"], m["c3_same_era_text"],
      m["missing_criteria"], m["closest_cells"], m["next_action"]] for m in MATURITY]))
readme.append("\n与 v1 的差别（只有三处，都能回查）：\n")
readme.append("1. **可量不再写成「全库 0 条」**：库内有 4 组显式数值（周城围腰带 94.6×15.5；甸南帽 30／15／60、围腰 72×96、"
              "飘带 58、方巾 43、袖套 22×25；鹤庆中老年黑帕长六七尺宽六七寸）。但它们都只有物件尺寸、没有同件多面图，"
              "所以 ② 作为「可定形制」的条件仍未达成——状态没变，口径变了。")
readme.append("2. **周城腰带由「缺」改为「仅文字＋实测」**：E-M010 是 branch=dali-zhoucheng 的馆藏著录。")
readme.append("3. **云龙头饰的图像依据判假**：round11 云龙池「头可见 2 幅」是男子宽檐彩帽与老人灰毡帽，不是女性菱形大包头，"
              "且该池原文即「未逐图注村籍」。\n")
readme.append("这三处都没有让任何一支进 ready。**形制确定仍不成立，绘图不开。**\n")

readme.append("## 五 证据引用验收（真／假／缺链）\n")
readme.append("三档定义：**真**＝引用在仓库里能定位且内容相符；**假**＝能定位但内容不支撑（含给类名清单擅自加形制修饰语）；"
              "**缺链**＝仓库里没有这个编号体系或文件名，无法定位。\n")
readme.append("按唯一引用计：真 %d／假 %d／缺链 %d；按出现实例计：真 %d／假 %d／缺链 %d（同一引用在九册里反复出现，故实例多于唯一）。\n"
              % (len(UNIQ_VERDICT.get("真", [])), len(UNIQ_VERDICT.get("假", [])), len(UNIQ_VERDICT.get("缺链", [])),
                 AUDIT_COUNTS.get("真", 0), AUDIT_COUNTS.get("假", 0), AUDIT_COUNTS.get("缺链", 0)))
readme.append("**判假的 %d 条（引用本身没错，是它撑不住那句话）：**\n" % len(FAKE_TOKENS))
fake_rows = []
seen = set()
for r in FAKE:
    k = (r["ref_token"], r["detail"][:20])
    if k in seen:
        continue
    seen.add(k)
    fake_rows.append([r["ref_token"], r["v1_row"], r["detail"]])
readme.append(md_table(["引用", "v1 位置", "差在哪"], fake_rows))
readme.append("\n**缺链的 %d 条：**\n" % len(MISSING_TOKENS))
readme.append(md_table(["引用", "类型", "为什么算缺链"],
                       [["R11-YL／R11-LP", "round11 自造标签",
                         "仓库没有 R11-XX 编号体系（round11 用 serial／item_no），无法逐条定位；"
                         "但 substance 可用 serial 回查：云龙池 5 幅、兰坪池 1 幅"],
                        ["localities.csv", "文件名", "仓库里叫 locations.csv；branch-lanping.md §0 的村键出处写错了文件名"]]))
readme.append("\n其余 %d 个引用（TX16 语料、E-L／E-P／E-M 编号、E-01…E-09 勘误、N-002 阴性档、"
              "M10 矩阵格、G01–G11 同人组与 G##-R# 候选、C-01／C-02 勘误冲突、SRC-xx 来源条、旧卡 head-yunlong-heibupa）"
              "全部在仓库里定位成功。\n" % len(UNIQ_VERDICT.get("真", [])))

readme.append("## 六 矛盾清单（%d 条）\n" % len(CONFLICTS))
readme.append(md_table(["ID", "类型", "范围", "议题", "严重度", "本档处理"],
                       [[c["id"], c["kind"], c["scope"], c["topic"], c["severity"], c["status"]]
                        for c in CONFLICTS]))
readme.append("\n类型分布：%s。全部 20 条在 `conflicts.csv` 里带 A／B 两方原文与出处，不择一。\n"
              % "、".join("%s %d 条" % (k, v) for k, v in CONFLICT_BY_KIND.items()))

readme.append("## 七 文件\n")
readme.append(md_table(["文件", "内容"], [
    ["`branches.csv`", "九支系：图量／角度／等级、v1 五类计数、v2 重编后计数、村籍三列、成熟度状态与缺项"],
    ["`branch-parts.csv`", "按 37 个正名重编的逐支系部件清单（含属性行、结构行、gap 缺格）"],
    ["`maturity.csv`", "三判据布尔 + 状态 + 缺哪一条 + 最接近的格 + 下一步"],
    ["`conflicts.csv`", "20 条矛盾，A／B 两方＋出处＋处理＋严重度"],
    ["`evidence-audit.csv`", "%d 条引用实例，逐条给真／假／缺链与解析落点" % len(AUDIT_ROWS)],
    ["`build_v2.py`", "唯一构建脚本；`--check` 只跑断言"],
    ["`verify_offline.js` + `inject_verify.py`", "断网双视口断言"],
    ["`verification.md`", "1280／390 双视口验收记录"],
    ["`build/atlas-branch-dossiers-v2/report.html`", "单文件离线报告（build/ 被 git 忽略）"],
]))

readme.append("## 八 口径与边界\n")
readme.append("- **不采集、不上网**：只用仓库已有数据；本目录没有新增一图一源。")
readme.append("- **不绘图、不下最终结论**：maturity 只给 ready／partial／not-ready 三态，`ready` 也不等于「形制已定」。")
readme.append("- **不删错**：v1 判错的地方标错、写清差在哪，原文一字未改。")
readme.append("- **strict 与 publishable 一律 0**；本目录只用 `evidence_grade`。")
readme.append("- 本目录不处理族属识别、人像识读、可发布图、像素—厘米换算。\n")
readme.append("## 九 复现与验收\n")
readme.append("```sh\ncd /Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot\n"
              "python3 docs/atlas-branch-dossiers-v2/build_v2.py --check   # 只跑断言\n"
              "python3 docs/atlas-branch-dossiers-v2/build_v2.py           # 写 CSV／README／手递／报告\n"
              "python3 docs/atlas-branch-dossiers-v2/inject_verify.py \\\n"
              "  | cat - docs/atlas-branch-dossiers-v2/verify_offline.js | ego-browser nodejs\n```\n")
readme.append("注：`build/` 被 git 忽略，报告是构建产物；判据、数据、验收脚本全部入库。\n")

with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(readme) + "\n")


# --------------------------------------------------------------------------
# 8 离线报告（单文件，无图、无外链、无外部资源）
# --------------------------------------------------------------------------
def esc(x):
    return (str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def html_report():
    import json as _json
    status_cn = {"confirmed": "已可定", "suspected": "疑似", "text_only": "仅文字",
                 "conflict": "冲突", "missing": "缺", "gap": "术语有·档案无"}
    st_order = ["confirmed", "suspected", "text_only", "conflict", "missing", "gap"]
    parts = []
    parts.append("""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>九支系形制档案 v2 · 离线报告</title>
<style>
:root{--ink:#1c1b19;--mute:#6b6660;--line:#ddd6cb;--bg:#fbf9f5;--card:#fff;
--ok:#2f6b46;--warn:#9a6a1e;--bad:#8a2f2b;--gap:#5a4b8a}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
header{background:var(--card);border-bottom:1px solid var(--line);padding:22px 20px 14px}
h1{margin:0 0 6px;font-size:22px;letter-spacing:.02em}
.sub{color:var(--mute);font-size:13px}
main{max-width:1180px;margin:0 auto;padding:18px 20px 60px}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:0 0 16px}
h2{font-size:17px;margin:0 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:15px;margin:18px 0 8px}
p{margin:8px 0}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 14px}
.stat{flex:1 1 120px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.stat b{display:block;font-size:20px;line-height:1.2}
.stat span{color:var(--mute);font-size:12px}
nav{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}
nav a{color:var(--ink);text-decoration:none;border:1px solid var(--line);border-radius:999px;
padding:4px 11px;font-size:13px;background:var(--card)}
.tablewrap{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);border-radius:8px}
table{border-collapse:collapse;width:100%;min-width:640px;font-size:13px}
th,td{padding:7px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:#f3efe7;font-weight:600;white-space:nowrap}
tr:last-child td{border-bottom:none}
.badge{display:inline-block;padding:1px 8px;border-radius:999px;font-size:12px;border:1px solid}
.b-confirmed{color:var(--ok);border-color:var(--ok)}
.b-suspected{color:var(--warn);border-color:var(--warn)}
.b-text_only{color:#245e8a;border-color:#245e8a}
.b-conflict{color:var(--bad);border-color:var(--bad)}
.b-missing{color:var(--mute);border-color:var(--mute)}
.b-gap{color:var(--gap);border-color:var(--gap)}
.b-ready{color:var(--ok);border-color:var(--ok)}
.b-partial{color:var(--warn);border-color:var(--warn)}
.b-not-ready{color:var(--bad);border-color:var(--bad)}
.filter{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 10px}
.filter button{font:inherit;font-size:13px;padding:5px 11px;border-radius:999px;
border:1px solid var(--line);background:#f3efe7;color:var(--ink);cursor:pointer}
.filter button[aria-pressed="true"]{background:var(--ink);color:#fff;border-color:var(--ink)}
#filter-count{color:var(--mute);font-size:13px;margin-left:4px}
.conflict-item{border:1px solid var(--line);border-radius:8px;padding:8px 12px;margin:0 0 8px}
.conflict-item summary{cursor:pointer;font-weight:600}
.side{margin:8px 0 0;padding:8px 10px;border-left:3px solid var(--line);background:#faf8f4;font-size:13px}
.side.a{border-left-color:#245e8a}
.side.b{border-left-color:#8a2f2b}
.side em{color:var(--mute);font-style:normal;font-size:12px}
.ruling{margin:8px 0 0;font-size:13px;color:var(--ink)}
.ruling b{color:var(--ok)}
.sub{font-size:12px;color:var(--mute)}
.wide{min-width:900px}
@media (max-width:640px){
  header{padding:16px 14px 10px}h1{font-size:19px}
  main{padding:12px 12px 50px}section{padding:12px}
  .stat{flex:1 1 46%}
}
</style></head><body>""")
    parts.append("<header><h1>九支系形制档案 · v2 升级版</h1>"
                 "<div class=sub>2026-12-26 · 逐表验收 v1 ＋ 术语正名重编 ＋ v4 落位复核 ＋ 成熟度重算 · "
                 "离线单文件，无图、无外链、无外部资源</div></header><main>")
    parts.append("<div class=stats>")
    for num, label in [
        (9, "支系"),
        (len(PART_SLOT_ROWS), "部件条目"),
        (len(GAP_ROWS), "术语有·档案无"),
        (TALLY.get("ready", 0), "ready"),
        (TALLY.get("partial", 0), "partial"),
        (TALLY.get("not-ready", 0), "not-ready"),
        (len(CONFLICTS), "矛盾条"),
        (len(AUDIT_ROWS), "引用实例"),
    ]:
        parts.append("<div class=stat><b>%s</b><span>%s</span></div>" % (num, label))
    parts.append("</div>")

    parts.append("<nav>" + "".join(
        "<a href=\"#b-%s\">%s</a>" % (b["key"], esc(b["cn"]).split("（")[0]) for b in BRANCHES) +
        '<a href="#maturity">成熟度</a><a href="#conflicts">矛盾</a>'
        '<a href="#audit">引用验收</a><a href="#village">村籍落位</a></nav>')

    # 结论
    parts.append('<section id="summary"><h2>〇 结论</h2>')
    parts.append("<p>九支系按 37 个正名重编为 <b>%d</b> 个部件条目（另有属性行 %d、结构／支系行 %d），"
                 "其中 <b>gap %d</b> 条是「术语表声明该支系有此部件、v1 一格证据也没有」。"
                 "confirmed 仍为 <b>0</b>。</p>"
                 % (len(PART_SLOT_ROWS), len(ATTR_ROWS), len(STRUCT_ROWS_), len(GAP_ROWS)))
    parts.append("<p>成熟度：<b>ready %d／partial %d／not-ready %d</b>。没有一支 ready——"
                 "「②可量比例参照」至今没有任何一个部件格能与同件多面图配对。</p>"
                 % (TALLY.get("ready", 0), TALLY.get("partial", 0), TALLY.get("not-ready", 0)))
    parts.append("<p>v1 引用验收：%d 个唯一引用里，真 %d、假 %d、缺链 %d；按实例计 真 %d／假 %d／缺链 %d。</p>"
                 % (len({r["ref_token"] for r in AUDIT_ROWS}),
                    len(UNIQ_VERDICT.get("真", [])), len(UNIQ_VERDICT.get("假", [])), len(UNIQ_VERDICT.get("缺链", [])),
                    AUDIT_COUNTS.get("真", 0), AUDIT_COUNTS.get("假", 0), AUDIT_COUNTS.get("缺链", 0)))
    parts.append("<p>矛盾 <b>%d</b> 条，按类型：%s。</p>" % (
        len(CONFLICTS), "、".join("%s %d" % (k, v) for k, v in CONFLICT_BY_KIND.items())))
    parts.append("</section>")

    # 成熟度
    parts.append('<section id="maturity"><h2>一 成熟度（形制确定的前置结论）</h2>')
    parts.append("<p class=sub>判据：①正／侧／背至少两面（严格 90°侧、180°背）②可量比例参照 "
                 "③同代原文依据；三条在同一部件格上齐才算 ready。只给状态，不下形制结论。</p>")
    parts.append('<div class=tablewrap><table><thead><tr><th>支系</th><th>状态</th><th>①</th><th>②</th>'
                 "<th>③</th><th>缺哪条</th><th>最接近的格</th><th>下一步</th></tr></thead><tbody>")
    for m in MATURITY:
        parts.append("<tr><td>%s</td><td><span class='badge b-%s'>%s</span></td><td>%s</td><td>%s</td>"
                     "<td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                     % (esc(m["branch_cn"]), m["status"], m["status"], m["c1_faces2"],
                        m["c2_measurable"], m["c3_same_era_text"], esc(m["missing_criteria"]),
                        esc(m["closest_cells"]), esc(m["next_action"])))
    parts.append("</tbody></table></div></section>")

    # 筛选 + 部件表
    parts.append('<section id="parts"><h2>二 部件清单（按 37 个正名重编）</h2>')
    parts.append('<div class=filter>')
    for st in ["all"] + st_order:
        parts.append('<button data-filter="%s" aria-pressed="%s">%s</button>'
                     % (st, "true" if st == "all" else "false",
                        "全部" if st == "all" else status_cn[st]))
    parts.append('<span id="filter-count">%d / %d 行</span></div>' % (len(BRANCH_PARTS), len(BRANCH_PARTS)))
    for b in BRANCHES:
        rows = [r for r in BRANCH_PARTS if r["branch_id"] == b["key"]]
        m = [x for x in MATURITY if x["branch_id"] == b["key"]][0]
        parts.append('<h3 id="b-%s">%s <span class="badge b-%s">%s</span></h3>'
                     % (b["key"], esc(b["cn"]), m["status"], m["status"]))
        parts.append('<div class=tablewrap><table><thead><tr><th>part_id</th><th>正名</th>'
                     "<th>v1 格</th><th>状态</th><th>严格面</th><th>②可量</th><th>③同代文</th>"
                     "<th>依据／备注</th></tr></thead><tbody>")
        for r in rows:
            parts.append('<tr class="comp-row" data-status="%s" data-branch="%s" data-slot="%s">'
                         "<td>%s</td><td>%s%s</td><td>%s</td>"
                         "<td><span class='badge b-%s'>%s</span></td><td>%s</td><td>%s</td><td>%s</td>"
                         "<td>%s</td></tr>"
                         % (r["status"], b["key"], r["slot_type"], esc(r["part_id"]), esc(r["part_name"]),
                            "" if r["slot_type"] == "部件" else "<br><span class=sub>%s</span>" % r["slot_type"],
                            esc(r["v1_cell"]), r["status"], status_cn[r["status"]],
                            esc(r["faces_strict"] or "—"),
                            "是" if r["measurable"] == "是" else "—",
                            "是" if r["same_era_text"] == "是" else "—",
                            esc((r["image_refs"] + "｜" if r["image_refs"] else "") + (r["text_refs"] or ""))[:220]
                            + "<br><span class=sub>" + esc(r["note"])[:180] + "</span>"))
        parts.append("</tbody></table></div>")
    parts.append("</section>")

    # 矛盾
    parts.append('<section id="conflicts"><h2>三 矛盾清单（%d 条，并列不择一）</h2>' % len(CONFLICTS))
    for c in CONFLICTS:
        parts.append('<details class=conflict-item><summary>%s · %s · %s</summary>'
                     '<div class=side><b>说法 A</b>：%s<br><em>出处：%s</em></div>'
                     '<div class=side><b>说法 B</b>：%s<br><em>出处：%s</em></div>'
                     '<p class=ruling><b>本档处理</b>：%s　<span class=sub>（%s · 严重度 %s）</span></p></details>'
                     % (c["id"], esc(c["kind"]), esc(c["topic"]), esc(c["a"]), esc(c["a_src"]),
                        esc(c["b"]), esc(c["b_src"]), esc(c["resolution"]), esc(c["status"]), esc(c["severity"])))
    parts.append("</section>")

    # 村籍
    parts.append('<section id="village"><h2>四 v4 落位复核（村籍必须是原文）</h2>')
    parts.append("<p class=sub>规则：原文没点名某村 → 不写村；原文点名但只是活动／拍摄场所 → 也不作村籍，降镇级并注明。</p>")
    parts.append('<div class=tablewrap><table class=wide><thead><tr><th>支系</th><th>村（或地块）</th>'
                 "<th>幅</th><th>原文属性</th><th>处置</th><th>说明</th></tr></thead><tbody>")
    for b, v, n, basis, act, note in VILLAGE:
        parts.append("<tr><td>%s</td><td>%s</td><td>%d</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                     % (esc(BIDX[b]["cn"]), esc(v), n, esc(basis), esc(act), esc(note)))
    parts.append("</tbody></table></div></section>")

    # 审计
    parts.append('<section id="audit"><h2>五 证据引用验收（%d 条实例）</h2>' % len(AUDIT_ROWS))
    parts.append("<p>三档：真＝能定位且内容相符；假＝能定位但内容不支撑；缺链＝编号体系或文件名在仓库不存在。</p>")
    parts.append('<div class=tablewrap><table class=wide><thead><tr><th>#</th><th>v1 文件</th><th>位置</th>'
                 "<th>字段</th><th>引用</th><th>判定</th><th>落点／差在哪</th></tr></thead><tbody>")
    for a in AUDIT_ROWS:
        cls = {"真": "confirmed", "假": "conflict", "缺链": "missing"}[a["verdict"]]
        parts.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>"
                     "<td><span class='badge b-%s'>%s</span></td><td>%s</td></tr>"
                     % (a["audit_id"], esc(a["v1_file"]), esc(a["v1_row"]), esc(a["field"]),
                        esc(a["ref_token"]), cls, a["verdict"],
                        esc((a["resolved_to"] + "｜" if a["resolved_to"] else "") + a["detail"])[:200]))
    parts.append("</tbody></table></div></section>")

    parts.append("<section><h2>六 边界</h2><p>不上网、不采集、不绘图、不推送、不联系机构；"
                 "strict 与 publishable 一律 0，只用 evidence_grade；"
                 "maturity 只给状态，ready 也不等于形制已定。</p></section>")
    parts.append("<script>document.querySelectorAll('.filter button').forEach(function(b){"
                 "b.addEventListener('click',function(){"
                 "var f=b.getAttribute('data-filter');"
                 "document.querySelectorAll('.filter button').forEach(function(x){"
                 "x.setAttribute('aria-pressed', x===b ? 'true':'false');});"
                 "var rows=document.querySelectorAll('.comp-row');var n=0;"
                 "rows.forEach(function(r){"
                 "var show=(f==='all')||(r.getAttribute('data-status')===f);"
                 "r.style.display=show?'':'none';if(show)n++;});"
                 "var c=document.getElementById('filter-count');"
                 "c.textContent=n+' / '+rows.length+' 行';});});</script>")
    parts.append("</main></body></html>")
    return "".join(parts)


BUILD = os.path.join(ROOT, "build", "atlas-branch-dossiers-v2")
os.makedirs(BUILD, exist_ok=True)
html_doc = html_report()
with open(os.path.join(BUILD, "report.html"), "w", encoding="utf-8") as f:
    f.write(html_doc)

# --------------------------------------------------------------------------
# 9 handover
# --------------------------------------------------------------------------
ho = []
ho.append("# handover · atlas-branch-dossiers-v2\n")
ho.append("2026-12-26 · 九支系形制档案 v2。上一手：`docs/atlas-branch-dossiers/`（R17，v1）。\n")
ho.append("## 做完了什么\n")
ho.append("1. **逐表验收 v1 的全部 evidence_refs**：%d 条实例，判真 %d／假 %d／缺链 %d；"
          "假与缺链逐条写清差在哪（`evidence-audit.csv`）。v1 原文一字未改、一条未删。"
          % (len(AUDIT_ROWS), AUDIT_COUNTS.get("真", 0), AUDIT_COUNTS.get("假", 0), AUDIT_COUNTS.get("缺链", 0)))
ho.append("2. **并入术语体系**：v1 的 11 个部件格全部经 `aliases.csv` 落到 37 个 `part_id` 上；"
          "袖、下摆开衩两格术语表无正名，改记属性，不造名；背面结构／支系归属标为结构行，不进部件计数。"
          "术语声明有、档案无的部件立 gap %d 条。" % len(GAP_ROWS))
ho.append("3. **并入 v4 落位规则**：%d 条村级声明逐条查原文，保留村级 %d 条、降为镇／县级 %d 条"
          "（含把活动场地当成村籍的 9 条）。"
          % (sum(s["claims"] for s in VILLAGE_STATS.values()),
             sum(s["kept"] for s in VILLAGE_STATS.values()),
             sum(s["downgraded"] for s in VILLAGE_STATS.values())))
ho.append("4. **重算成熟度**：ready %d／partial %d／not-ready %d。"
          % (TALLY.get("ready", 0), TALLY.get("partial", 0), TALLY.get("not-ready", 0)))
ho.append("5. **矛盾清单 %d 条**，含 v1↔术语、v1↔v4 落位、v1 内部、术语有·档案无四类。\n" % len(CONFLICTS))
ho.append("## 下一手要接的\n")
ho.append("- **可量比例参照**：库内已有 4 组物件尺寸（周城腰带 94.6×15.5、甸南帽 30／15／60 与围腰 72×96、"
          "鹤庆中老年黑帕六七尺×六七寸），但都不带同件多面图。要进 ready，必须补「同件同人的另一面 + 同一件上的两个维度」，"
          "不是再补一条文献数值。")
ho.append("- **云龙头饰**：v1 的图像依据（round11 云龙池）已判假，该支头饰现只剩 TX16-29 一条文本；"
          "要么补云龙本地的女性包头正／侧／背，要么把「菱形大包头」降为「文本待图」。")
ho.append("- **周城**：G10／G11 已降为镇级（婚礼／展演），若要保留周城村级形制，需另找有村籍原文的日常头饰与上衣图。")
ho.append("- **术语表待裁两处**（会卡住下一轮归类）：①大围腰落 part-18 还是 part-19；"
          "②袖、下摆开衩需不需要在 37 名之外补槽位。")
ho.append("- **兰坪族属／支系**（拉玛、那马）仍未核定，`X-LP-01` 在 v1 就未解决，v2 未动。\n")
ho.append("## 不能做的事（口径）\n")
ho.append("- 不联网、不新增一图一源；不推送、不联系机构。")
ho.append("- 不绘图：形制未定，按项目顺序不开画。")
ho.append("- strict 与 publishable 一律 0，只用 evidence_grade。\n")
ho.append("## 复现\n")
ho.append("```sh\npython3 docs/atlas-branch-dossiers-v2/build_v2.py --check\n"
          "python3 docs/atlas-branch-dossiers-v2/build_v2.py\n"
          "python3 docs/atlas-branch-dossiers-v2/inject_verify.py \\\n"
          "  | cat - docs/atlas-branch-dossiers-v2/verify_offline.js | ego-browser nodejs\n```\n")

ho.append("WORKER_DONE: yes  9  /Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot/docs/atlas-branch-dossiers-v2")

with open(os.path.join(OUT, "handover.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(ho) + "\n")


# --------------------------------------------------------------------------
# 10 verification.md（读 offline-qa.json；未跑则写「待跑」）
# --------------------------------------------------------------------------
import json as _json

QA_PATH = os.path.join(OUT, "offline-qa.json")
qa = None
if os.path.exists(QA_PATH):
    with open(QA_PATH, encoding="utf-8") as f:
        qa = _json.load(f)

vf = []
vf.append("# 验收记录 · 九支系形制档案 v2\n")
vf.append("验收对象：`build/atlas-branch-dossiers-v2/report.html`（单文件离线报告，无图片、无外链、无外部资源）。")
vf.append("验收方式：ego-browser CDP，`Network.emulateNetworkConditions {offline:true}` ＋ `setCacheDisabled`，"
          "页面复制到 `build/atlas-branch-dossiers-v2/offline-*` **空目录副本**后加载（验完即删），"
          "在 **1280×900** 与 **390×900** 两个视口各跑一遍，并逐个点击七个状态筛选核对可见行数与计数胶囊。")
vf.append("回执：`offline-qa.json`（同时写 build/ 与 docs/ 两份）。\n")
vf.append("## 一 结论\n")
if qa is None:
    vf.append("**尚未跑。** 先跑 `python3 build_v2.py` 生成报告，再按 §三 的命令执行。\n")
else:
    vf.append("**%s**（passed = %s；failedReasons = %d 条）\n"
              % ("通过" if qa["passed"] else "未通过", str(qa["passed"]).lower(), len(qa["failedReasons"])))
    if qa["failedReasons"]:
        for r in qa["failedReasons"]:
            vf.append("- " + r)
    vf.append("\n报告 SHA-256 前 12 位：`%s`（%d 字节）。\n" % (qa["reportSha256"][:12], qa["reportBytes"]))
    vf.append("## 二 两个视口的实测\n")
    rows = []
    for c in qa["checks"]:
        rows.append([c["viewport"], "是" if c["onLine"] else "否（断网）", c["images"], c["externalResources"],
                     c["externalLinks"], "%d / %d" % (c["docWidth"], c["viewport"]),
                     len(c["overflowNodes"])])
    vf.append(md_table(["视口宽", "navigator.onLine", "页面图片", "外部资源请求", "非 # 外链",
                        "文档宽 / 视口", "溢出节点"], rows))
    vf.append("\n结构计数（两个视口一致）：\n")
    c0 = qa["checks"][0]
    vf.append(md_table(["项", "实测", "期望"], [
        ["支系分节 `h3[id^=b-]`", c0["branches"], qa["expected"]["branches"]],
        ["部件行 `.comp-row`", c0["rows"], qa["expected"]["rows"]],
        ["其中正名部件行 `data-slot=部件`", c0["specRows"], qa["expected"]["partRows"]],
        ["结构／支系行", c0["structural"], qa["expected"]["structuralRows"]],
        ["矛盾块 `.conflict-item`", c0["conflicts"], qa["expected"]["conflicts"]],
        ["矛盾块双向（A/B 各一）", c0["detailsWithBothSides"], qa["expected"]["conflicts"]],
        ["矛盾块带处理意见", c0["detailsWithRuling"], qa["expected"]["conflicts"]],
        ["筛选按钮", c0["filters"], qa["expected"]["filters"]],
        ["成熟度表行", c0["maturityRows"], qa["expected"]["maturityRows"]],
        ["村籍表行", c0["villageRows"], qa["expected"]["villageRows"]],
        ["引用验收表行", c0["auditRows"], qa["expected"]["auditRows"]],
    ]))
    vf.append("\n## 三 筛选点击（@%dpx）\n" % c0["viewport"])
    vf.append(md_table(["筛选", "可见行", "计数胶囊", "唯一按下按钮数"],
                       [[k, v["shown"], v["chip"], v["pressed"]] for k, v in c0["filterLog"].items()]))
    vf.append("\n## 四 报错与限制\n")
    vf.append("- 表格在窄屏下靠 `.tablewrap` 自身横向滚动，页面整体不出横向溢出（两个视口都已断言）。")
    vf.append("- 报告不含任何图片，故 `document.images` 恒为 0；这是设计选择，不是漏图。")
    vf.append("- 本验收只证明「离线能开、结构对、筛选对」，不证明内容正确；内容正确性由 `evidence-audit.csv` 与 `conflicts.csv` 承担。\n")
vf.append("## 五 复现\n")
vf.append("```sh\ncd /Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot\n"
          "python3 docs/atlas-branch-dossiers-v2/build_v2.py\n"
          "python3 docs/atlas-branch-dossiers-v2/inject_verify.py \\\n"
          "  | cat - docs/atlas-branch-dossiers-v2/verify_offline.js | ego-browser nodejs\n"
          "python3 docs/atlas-branch-dossiers-v2/build_v2.py   # 再跑一次，让本文件读入回执\n```\n")

with open(os.path.join(OUT, "verification.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(vf) + "\n")
