# -*- coding: utf-8 -*-
"""生成 ERRATA.md / impact.csv / changed-cells.csv / report/errata.html。

只增不改：本脚本只往 layers.csv 的 note 列末尾追加「见 ERRATA ERR-xx」标记，
不改任何数值单元格；changed-cells.csv 记录被改的单元格的改前改后。
可重复运行（标记已存在则跳过）。
"""
import csv
import io
import json
import os

D = os.path.dirname(os.path.abspath(__file__))
DATE = "2026-12-26"

# ---------------- 勘误正文 ----------------
ERRATA = [
    dict(
        id="ERR-01",
        record="R20LY-002",
        field="upper_total",
        old="6",
        short="6 是件数相加，不是层数",
        read="应读作「4 件衬衫 ＋ 2 件比甲」的\u201c件数相加\u201d。省博展签原文只给了件数（四件衬衫、两件比甲），"
             "**全文没有\u201c六层\u201d二字**；6 是上一轮由 `c_shirt=4` 与 `c_vest=2` 相加得到的结果，"
             "不是来源给的数。不得读作\u201c身上穿了 6 层\u201d。",
        basis="`docs/atlas-collection-r20-diannan-layering-conflict/verdict.md`——附记第 2 条\u201c口径勘误\u201d第 1 项；"
              "同文件 §一（尺子对照表）第 3 段、§四（三种可能）行②\u201c局部成立\u201d。"
              "展签全文见同目录 `quotes-raw.md` §4.3；口径记录 `conflict-file.csv` CF-06、CF-P01、CF-P02。",
        date=DATE,
    ),
    dict(
        id="ERR-02",
        record="R20LY-003",
        field="upper_total",
        old="3",
        short="3 是可选配色方案，不是层数",
        read="应读作\u201c**可选配色方案（三色长衣）**\u201d：媒体原文在\u201c色彩绚丽\u201d段写\u201c长衣还可以选择粉红、桃红、大红、蓝、绿等颜色的缎料，"
             "穿上身时以三件不同颜色的长衣搭配，错落有致\u201d。句在配色段、前置\u201c还可以选择\u201d，是搭配建议，"
             "不是固定穿三层；13 帧影像里没有任何一帧出现两件以上长衣叠穿。不得记作层数。",
        basis="`verdict.md`——附记第 2 条\u201c口径勘误\u201d第 2 项；同文件 §一第 2 段、§二问题 2（\u201c是另一样东西，但这个 3 不是层数\u201d）。"
              "原文见 `quotes-raw.md` §5.3（色彩绚丽段）；口径记录 `conflict-file.csv` CF-07、CF-P03。",
        date=DATE,
    ),
    dict(
        id="ERR-03",
        record="R20LY-002",
        field="c_vest",
        old="2",
        short="影像侧只见 1 件比甲，红色疑为滚边／内衬",
        read="数值 2 保留（原文确写\u201c两件比甲，一件黑色缎面、一件红色灯芯绒\u201d），但须加注：**影像侧只见 1 件黑缎比甲**，"
             "红色出现在滚边、袖窿与背片中缝处；QL-01 写\u201c坎肩由红和黑金绒做成\u201d（一件两色）、QL-02 写\u201c红或黑\u201d（一件二选一）。"
             "故\u201c2\u201d是原文的件数，影像既不能证伪也不能坐实第二件。",
        basis="`verdict.md`——附记第 2 条\u201c口径勘误\u201d第 3 项；同文件 §三第 1 条影像结论、§四行②\u201c为什么②只能算局部成立\u201d、§五保留第 3 条。"
              "影像逐帧见同目录 `photo-layers.csv`（PL-09 即该展品官方配图）；口径记录 `conflict-file.csv` CF-05、CF-P06。",
        date=DATE,
    ),
]

# ---------------- 影响面 ----------------
IMPACT = [
    # ERR-01 —— R20LY-002 upper_total=6
    dict(e="ERR-01", table="layers.csv", path="docs/atlas-collection-r20-layering/layers.csv",
         cell="R20LY-002 / upper_total（第 3 行）", val="6",
         as_layer="是（本表即该值的源头；`total_basis` 记\u201c原文件数\u201d，实为 4+2 相加）",
         stat="`upper_total` 仅此一处定义；`photo-check.csv` 的 `text_layers` 由它取值",
         act="数值不改；note 末尾追加\u201c见 ERRATA ERR-01、ERR-03\u201d"),
    dict(e="ERR-01", table="counts.csv", path="docs/atlas-collection-r20-layering/counts.csv",
         cell="—（无对应行）", val="未使用",
         as_layer="否",
         stat="甸南 14 条可数指标全为道数／条数／块数／颗数及帽、云肩、鞋底、围腰把头层数，无一条由 `upper_total=6` 派生",
         act="不改；本表不承载上衣层数"),
    dict(e="ERR-01", table="layer-matrix.csv", path="docs/atlas-collection-r20-layering/layer-matrix.csv",
         cell="鹤庆·甸南 / n_6layer（第 2 行）", val="1",
         as_layer="是 —— 直接进 6 层桶",
         stat="全库\u201c6 层\u201d这一列只有这一条支撑；甸南行 n_1=0、n_2=1、n_3=2、n_4=0、n_6=1，records=4",
         act="不改（只增不改）；若按勘误读，该桶应为 0，见 §四 重算对照"),
    dict(e="ERR-01", table="stats.json", path="docs/atlas-collection-r20-layering/stats.json",
         cell="upper_total_dist[\"6\"]", val="1",
         as_layer="是",
         stat="层数分布最高档由它独占；全库分布 1:3／2:14／3:6／4:1／6:1",
         act="不改；快照留档，重算对照见 §四"),
    dict(e="ERR-01", table="report/index.html", path="docs/atlas-collection-r20-layering/report/index.html",
         cell="KPI 分布卡（6 层）；层数明细表 `upper_total` 列；注记\u201c6 层只有一条（甸南省博展签 4 衬衫＋2 比甲）\u201d",
         val="6", as_layer="是 —— 作为层数展示了三次（KPI／明细表／注记）",
         stat="复核页把这条件数与件数并列成\u201c层数分布\u201d一档",
         act="不改；本页由 `build_report.py` 从 CSV 重生成，勘误入口改挂 ERRATA.md／report/errata.html"),
    dict(e="ERR-01", table="README.md（本目录）", path="docs/atlas-collection-r20-layering/README.md",
         cell="§一 表格\u201c6 层 / 1 / 甸南新娘省博展签：四件衬衫＋两件比甲\u201d；§二 表格\u201c新娘（最高档）甸南展签 6\u201d；结论\u201c层数差 6 倍\u201d",
         val="6", as_layer="是",
         stat="\u201c新娘不是一律最厚\u201d与\u201c差 6 倍\u201d两条结论的分母来自这一条",
         act="正文不改（只增不改）；文末已加 §九 指向本勘误，并说明该结论应改读为\u201c件数不可数\u201d"),
    dict(e="ERR-01", table="handover.md（本目录）", path="docs/atlas-collection-r20-layering/handover.md",
         cell="一句话结论\u201c新娘档内部差 6 倍\u201d；\u201c关键判断\u201d第 1 条",
         val="6", as_layer="是",
         stat="交接结论直接引用该值作为层数极值",
         act="不改；handover 末已追加 ERRATA 轮交接，点名此句须按 ERR-01 读"),
    dict(e="ERR-01", table="photo-check.csv", path="docs/atlas-collection-r20-layering/photo-check.csv",
         cell="R20PC-001 / text_layers、R20PC-002 / text_layers（各 1 行）", val="6（两行）",
         as_layer="是 —— 作为\u201c文字层数\u201d与影像 2 层对照，判\u201c不一致\u201d",
         stat="\u201c一致 3／不一致 2\u201d里的两条不一致全由它产生",
         act="不改；两行的\u201c不一致\u201d结论仍成立（件数 6 对影像可数 2 件），但性质由\u201c层数差\u201d改为\u201c件数影像不可数\u201d"),
    dict(e="ERR-01", table="atlas-collection-r20-diannan-layering-conflict/（外部目录）",
         path="docs/atlas-collection-r20-diannan-layering-conflict/README.md、verdict.md、conflict-file.csv、report/index.html",
         cell="README §结果表\u201cR20LY-002 6 层\u201d；verdict §一第 3 段；CF-06 值 6；复核页 CF-06 行",
         val="6", as_layer="否 —— 该目录已把它读作\u201c件数相加（推算值）\u201d并标明它不是层数",
         stat="不参与任何层数统计，只作为被审查对象出现",
         act="不改；本轮勘误即其 §附记第 2 条的回填"),
    dict(e="ERR-01", table="02-form/outfits/heqing-diannan/（外部目录）",
         path="02-form/outfits/heqing-diannan/（women-wedding.yaml、proportion-tasks.yaml、drawing-contract.yaml）",
         cell="women-wedding.yaml `note`\u201c件数、层序未由照片闭合\u201d；drawing-contract\u201c不得确认四件衬衫层数\u201d",
         val="未使用", as_layer="否 —— 只引用\u201c四件衬衫\u201d的原文表述，不引用 6",
         stat="绘图侧未被该值污染：形状契约明写禁止把四件衬衫画成四层",
         act="不改；本条勘误与该禁令一致，可作为其依据补强"),

    # ERR-02 —— R20LY-003 upper_total=3
    dict(e="ERR-02", table="layers.csv", path="docs/atlas-collection-r20-layering/layers.csv",
         cell="R20LY-003 / upper_total（第 4 行）", val="3",
         as_layer="是（本表即源头；`c_robe=3` 被当作三件长衣叠穿）",
         stat="`upper_total` 定义处",
         act="数值不改；note 末尾追加\u201c见 ERRATA ERR-02\u201d"),
    dict(e="ERR-02", table="counts.csv", path="docs/atlas-collection-r20-layering/counts.csv",
         cell="—（无对应行）", val="未使用", as_layer="否",
         stat="甸南 counts 无\u201c长衣件数\u201d条目；三件长衣作为配色方案未入 counts",
         act="不改"),
    dict(e="ERR-02", table="layer-matrix.csv", path="docs/atlas-collection-r20-layering/layer-matrix.csv",
         cell="鹤庆·甸南 / n_3layer（第 2 行）", val="2",
         as_layer="是 —— 甸南的 2 条 3 层记录中，1 条来自 R20LY-001（部件数 3）、1 条来自本条（配色 3）",
         stat="全库 3 层共 6 条，其中 1 条由本条贡献；剔除后甸南 n_3layer=1、全库 3 层=5",
         act="不改；重算对照见 §四"),
    dict(e="ERR-02", table="stats.json", path="docs/atlas-collection-r20-layering/stats.json",
         cell="upper_total_dist[\"3\"]", val="6", as_layer="是（含本条 1 条）",
         stat="3 层档为第二多的档位，其中 1/6 由本条撑起",
         act="不改；重算后应为 5"),
    dict(e="ERR-02", table="report/index.html", path="docs/atlas-collection-r20-layering/report/index.html",
         cell="KPI 分布卡（3 层）；明细表 R20LY-003 行", val="3", as_layer="是",
         stat="复核页把三色长衣当作\u201c3 层\u201d一个样本展示", act="不改"),
    dict(e="ERR-02", table="README.md（本目录）", path="docs/atlas-collection-r20-layering/README.md",
         cell="§一 表格\u201c3 层 / 6 / 甸南新娘（三件长衣）\u201d；§二 表格\u201c新娘 甸南媒体 3（三件不同颜色长衣）\u201d",
         val="3", as_layer="是",
         stat="3 层档的典型例之一取自本条；\u201c新娘档分层\u201d表格里把它与\u201c三部分\u201d并列，两个 3 实为两把尺",
         act="正文不改；§九 已加提示，二者不可相加也不可互证"),
    dict(e="ERR-02", table="photo-check.csv", path="docs/atlas-collection-r20-layering/photo-check.csv",
         cell="—（无该记录对照）", val="未使用", as_layer="否",
         stat="8 帧对照无 R20LY-003 参与；影像侧对该条的唯一结论在外部目录（13 帧无一帧三色长衣）",
         act="不改"),
    dict(e="ERR-02", table="atlas-collection-r20-diannan-layering-conflict/（外部目录）",
         path="docs/atlas-collection-r20-diannan-layering-conflict/README.md、verdict.md、conflict-file.csv",
         cell="README §结果表\u201cR20LY-003 3 层\u201d；verdict §一第 2 段、§二问题 2；CF-07、CF-P03",
         val="3", as_layer="否 —— 已读作\u201c可选配色（非固定层数）\u201d，并标\u201c转述走样\u201d",
         stat="不参与统计，仅作被审查对象", act="不改；本条勘误即其回填"),
    dict(e="ERR-02", table="02-form/outfits/heqing-diannan/（外部目录）",
         path="02-form/outfits/heqing-diannan/",
         cell="—", val="未使用", as_layer="否",
         stat="该目录无\u201c三件长衣\u201d"+"记录，绘图契约未引用此数",
         act="不改"),

    # ERR-03 —— R20LY-002 c_vest=2
    dict(e="ERR-03", table="layers.csv", path="docs/atlas-collection-r20-layering/layers.csv",
         cell="R20LY-002 / c_vest（第 3 行）", val="2",
         as_layer="部分 —— c_vest 是槽位件数，本身不入层数统计，但参与 `upper_total` 求和",
         stat="`upper_total=6` 中 2 来自此格",
         act="数值保留 2；note 追加\u201c见 ERRATA ERR-01、ERR-03\u201d（与 ERR-01 同一单元格）"),
    dict(e="ERR-03", table="counts.csv", path="docs/atlas-collection-r20-layering/counts.csv",
         cell="R20CT-016（甸北领褂件数 2）—— 不可混淆", val="2（另一条记录，非本值）",
         as_layer="否",
         stat="R20CT-016 是甸北\u201c领褂一对\u201d，与甸南比甲无关，不由此格派生；全库无比甲件数计数行",
         act="不改；此处只作区分，防止把两条 2 互证"),
    dict(e="ERR-03", table="layer-matrix.csv", path="docs/atlas-collection-r20-layering/layer-matrix.csv",
         cell="鹤庆·甸南 / n_6layer（经 upper_total 间接）", val="1",
         as_layer="间接 —— 只有在\u201c件数当层数\u201d的读法下，2 件比甲才成为 2 层",
         stat="若把 c_vest 读作 1 层，upper_total 应为 5（4+1），6 层桶不成立",
         act="不改；此格值系原文件数，影像疑点已在 note 与 ERRATA 两处标注"),
    dict(e="ERR-03", table="photo-check.csv", path="docs/atlas-collection-r20-layering/photo-check.csv",
         cell="R20PC-001 / photo_note、R20PC-002 / photo_note", val="影像 1 件黑缎比甲",
         as_layer="否（用于对照）",
         stat="两行已写明\u201c2 比甲只见 1 件（另一件红色灯芯绒未上镜）\u201d，与本勘误一致",
         act="不改"),
    dict(e="ERR-03", table="atlas-collection-r20-diannan-layering-conflict/（外部目录）",
         path="docs/atlas-collection-r20-diannan-layering-conflict/verdict.md、conflict-file.csv",
         cell="§三 影像结论 1、§五 保留第 3 条；CF-05、CF-P06（标\u201c互斥，至少一处不准\u201d）",
         val="2 vs 1", as_layer="否",
         stat="已作为\u201c件数层面的一处错\u201d登记，不影响层数判断",
         act="不改；本条即回填"),
]

# 重算对照（仅供核对，不改表）
RECOUNT = [
    ("upper_total_dist[\"6\"]", "1", "0", "ERR-01：6 为件数相加，不占层数档"),
    ("upper_total_dist[\"3\"]", "6", "5", "ERR-02：剔除 R20LY-003（配色方案）"),
    ("层数记录数（计入层数分布的条数）", "25", "23", "两条不再是层数观测"),
    ("layer-matrix 鹤庆·甸南 n_6layer", "1", "0", "同 ERR-01"),
    ("layer-matrix 鹤庆·甸南 n_3layer", "2", "1", "同 ERR-02；剩 R20LY-001（部件数 3，另需按 ERRATA 总则读）"),
    ("matrix 非空单元占比", "23/85=27.1%", "21/85=24.7%", "两条移出层数档后的空/非空比"),
]

# ---------------- 变更登记 ----------------
CELLS = [
    dict(id="CC-01", table="layers.csv", row="R20LY-002", col="note",
         before="省博展签：四件衬衫＋两件比甲（缎面黑＋红色灯芯绒）",
         after="省博展签：四件衬衫＋两件比甲（缎面黑＋红色灯芯绒） 见 ERRATA ERR-01、ERR-03",
         errata="ERR-01；ERR-03", why="同一单元格承载两条勘误（upper_total 与 c_vest 同属 R20LY-002）"),
    dict(id="CC-02", table="layers.csv", row="R20LY-003", col="note",
         before="媒体：以三件不同颜色长衣搭配",
         after="媒体：以三件不同颜色长衣搭配 见 ERRATA ERR-02",
         errata="ERR-02", why="标注该行 upper_total 不得按层数读"),
]

MARK = {  # layer_id -> 追加的标记文本
    "R20LY-002": " 见 ERRATA ERR-01、ERR-03",
    "R20LY-003": " 见 ERRATA ERR-02",
}


def apply_note_marks():
    """只改 note 列，数值单元格一行不动。可重复运行。"""
    p = os.path.join(D, "layers.csv")
    # 保留原文件编码与行尾：无 BOM、LF（与 git blob 一致），避免整表 diff 噪声
    with open(p, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
        fields = list(rows[0].keys())
    changed = 0
    for r in rows:
        m = MARK.get(r["layer_id"])
        if not m:
            continue
        if m.strip() in r["note"]:
            continue
        r["note"] = r["note"] + m
        changed += 1
    if changed:
        with open(p, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, quoting=csv.QUOTE_ALL, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    return changed


def write_csv(name, fields, rows):
    with open(os.path.join(D, name), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)


def build_md():
    L = []
    A = L.append
    A("# ERRATA：R20\u300c层数／件数／道数\u300d专项的口径勘误")
    A("")
    A("目录 `docs/atlas-collection-r20-layering/`｜复核日期 %s｜依据：`docs/atlas-collection-r20-diannan-layering-conflict/verdict.md`（附记·第 2 条\u201c口径勘误\u201d）" % DATE)
    A("")
    A("**只增不改**：`layers.csv` 的数值单元格一行未动，历史记录保持原样；本文件只登记\u201c这个数该怎么读\u201d，另以 `changed-cells.csv` 记录唯一一类改动——`note` 列末尾追加的指向标记。")
    A("")
    A("> **READER NOTE（先读这一行）**：引用 `layers.csv`、`layer-matrix.csv`、`stats.json` 或 `report/` 里的层数分布之前，先读本文件。"
      "凡见甸南的 `upper_total=6`（R20LY-002）与 `upper_total=3`（R20LY-003），先按 **ERR-01**／**ERR-02** 读，再决定是否当层数用；"
      "`c_vest=2`（R20LY-002）按 **ERR-03** 读。")
    A("")
    A("---")
    A("")
    A("## 零、总则（本库层数口径，一条）")
    A("")
    A("**层数＝穿在身上、由内到外可以数出来的衣层。**")
    A("")
    A("**部件数、件数、道数、袖段数，一律不折算为层数。** 四条尺子各自成立、各自入表：层数只出现在 `layers.csv` 的 `upper_total` 与 `layer-matrix.csv` 的层数桶；件数、道数、条数、块数只出现在 `counts.csv`。"
      "跨表引用时先确认原值落在哪把尺上，再决定能不能相加、能不能进层数分布。")
    A("")
    A("| 尺 | 量什么 | 单位 | 多穿一件会不会变 | 落在哪张表 |")
    A("| --- | --- | --- | --- | --- |")
    A("| 层数 | 由内到外可数出的衣层 | 层 | 会 | `layers.csv` / `layer-matrix.csv` |")
    A("| 部件数 | 一套上衣由几块构成 | 部分 | 不会 | `layers.csv` 的 note（暂无处安放列） |")
    A("| 件数 | 摆出／准备了／身穿几件 | 件 | 不会（备换也计件） | `counts.csv` |")
    A("| 道数 | 某处缝了几道花边／袖箍 | 道 | 不会 | `counts.csv` |")
    A("| 袖段数 | 袖口叠了几段窄带 | 段 | 不会（同层可多段） | 外部目录 `atlas-collection-r20-sleeve/` |")
    A("")
    A("---")
    A("")
    A("## 一、勘误清单（3 条）")
    A("")
    for e in ERRATA:
        A("### %s · %s · `%s`" % (e["id"], e["record"], e["field"]))
        A("")
        A("| 项 | 内容 |")
        A("| --- | --- |")
        A("| 原记录 id | `%s`（`layers.csv`，支系 `heqing-diannan`，新娘） |" % e["record"])
        A("| 字段 | `%s` |" % e["field"])
        A("| 原值 | `%s`（表中未改） |" % e["old"])
        A("| 更正读法 | %s |" % e["read"].replace("\n", " "))
        A("| 依据文件与章节 | %s |" % e["basis"])
        A("| 复核日期 | %s |" % e["date"])
        A("")
        A("**一句话**：%s。" % e["short"])
        A("")
        A("**影响面**（以该值为输入的下游表，逐一点名；\u201c是否被当作层数\u201d一栏为判断要点）：")
        A("")
        A("| 下游表／文件 | 位置（单元格／章节） | 见到的值 | 是否被当作层数参与统计 | 连带影响 |")
        A("| --- | --- | --- | --- | --- |")
        for r in [x for x in IMPACT if x["e"] == e["id"]]:
            A("| `%s` | %s | %s | %s | %s |" % (r["table"], r["cell"], r["val"], r["as_layer"], r["stat"]))
        A("")
        A("**处置**：数值一律不改；仅在 `layers.csv` 该行 `note` 列末尾追加指向标记（见 §二），其余表只在本文件点名，不回写。")
        A("")
    A("---")
    A("")
    A("## 二、改动登记（`changed-cells.csv`）")
    A("")
    A("全库只改了两处，且都是**同一张表的 `note` 列末尾追加**，未触及任何数值单元格：")
    A("")
    A("| 编号 | 表 | 行 | 列 | 改前 | 改后 | 对应勘误 |")
    A("| --- | --- | --- | --- | --- | --- | --- |")
    for c in CELLS:
        A("| %s | `%s` | %s | `%s` | %s | %s | %s |" % (c["id"], c["table"], c["row"], c["col"], c["before"], c["after"], c["errata"]))
    A("")
    A("### 没改的（同样重要）")
    A("")
    A("| 未改项 | 说明 |")
    A("| --- | --- |")
    A("| `layers.csv` 全部数值单元格 | `c_inner`／`c_shirt`／`c_robe`／`c_vest`／`c_outer`／`upper_total`／`apron_cnt` 等一行未动；history 保持原样，git 可逐行比对 |")
    A("| `total_basis` 列 | 仍为\u201c原文件数\u201d。R20LY-002 的 6 实为相加所得，本轮**只在 ERRATA 说明**，不回填该列——回填需重跑 `build_tables.py`，会覆盖 note 标记，留待下一轮统一处理 |")
    A("| `stats.json`／`layer-matrix.csv` | 未重算，保留上一轮快照；重算口径见 §四，供引用者自行判断 |")
    A("| `counts.csv` | 未改动（三处勘误均不涉及该表的任何行） |")
    A("| 外部目录 | `atlas-collection-r20-diannan-layering-conflict/`、`02-form/`、`01-evidence/` 一律未动 |")
    A("")
    A("> ⚠ **重跑提醒**：`build_tables.py` 会整表重写 `layers.csv`，note 里的标记会被冲掉。若需重跑，跑完请再执行一次 `python3 build_errata.py` 重打标记；本文件的勘误正文不依赖该标记，始终有效。")
    A("")
    A("---")
    A("")
    A("## 三、若按勘误重算（仅供核对，不改表）")
    A("")
    A("| 指标 | 表内现值 | 按勘误读法 | 原因 |")
    A("| --- | --- | --- | --- |")
    for row in RECOUNT:
        A("| %s | %s | %s | %s |" % row)
    A("")
    A("结论：**\u201c6 层\u201d这一档在本库里其实不存在**（唯一一条是 4 件衬衫＋2 件比甲的件数相加）；\u201c3 层\u201d档 6 条中 1 条为可选配色。"
      "按总则读，全库真正可称为\u201c层数观测\u201d的记录是 23 条，最高档为 4 层（周城男装\u201c三滴水\u201d）。")
    A("")
    A("---")
    A("")
    A("## 四、复核记录")
    A("")
    A("| 项 | 值 |")
    A("| --- | --- |")
    A("| 复核日期 | %s |" % DATE)
    A("| 勘误条数 | 3（ERR-01／ERR-02／ERR-03） |")
    A("| 影响面点名表数 | 10 张／组（本目录 8 张＋外部 2 组；共 24 行逐项记录） |")
    A("| 改动单元格 | 2（均为 `layers.csv` 的 `note` 列末尾追加） |")
    A("| 数值改动 | 0 |")
    A("| 引用依据 | `verdict.md` 附记·第 2 条（三条逐条对应）；`quotes-raw.md` §4.3／§5.3；`conflict-file.csv` CF-05/06/07、CF-P01/02/03/06 |")
    A("| strict / publishable | 0 / 0 |")
    A("| 净新幅数（图片） | 0（本轮不采集、不新增任何图片） |")
    A("")
    A("复核页：`report/errata.html`（1280／390 双视口，见 `verification-errata-1280.png`、`verification-errata-390.png`）。")
    A("")
    return "\n".join(L) + "\n"


CSS = """
*{box-sizing:border-box}
body{margin:0;background:#faf8f4;color:#2a2622;font:15px/1.72 "PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:1180px;margin:0 auto;padding:34px 26px 60px}
h1{font-size:26px;line-height:1.35;margin:0 0 6px;letter-spacing:.5px}
.sub{color:#7b7168;font-size:13px;margin-bottom:22px}
h2{font-size:19px;margin:34px 0 10px;padding-left:10px;border-left:4px solid #9c5b3f}
h3{font-size:16px;margin:22px 0 8px;color:#6d3a26}
.rule{background:#fff;border:1px solid #e6ddd2;border-left:5px solid #9c5b3f;padding:14px 16px;margin:14px 0;border-radius:4px}
.rule b{color:#8c3b1e}
.reader{background:#fff6e9;border:1px dashed #d99a63;padding:12px 15px;border-radius:4px;margin:16px 0}
.kpis{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0 6px}
.kpi{flex:1 1 150px;background:#fff;border:1px solid #e6ddd2;border-radius:6px;padding:10px 12px}
.kpi b{display:block;font-size:22px;color:#8c3b1e;line-height:1.25}
.kpi span{font-size:12px;color:#7b7168;overflow-wrap:anywhere}
.scroll{overflow-x:auto;margin:10px 0 4px;border:1px solid #e6ddd2;border-radius:4px;background:#fff}
table{border-collapse:collapse;width:100%;table-layout:fixed;font-size:12.5px;min-width:780px}
th,td{border-bottom:1px solid #eee4d8;padding:7px 9px;text-align:left;vertical-align:top;overflow-wrap:anywhere}
th{background:#f6efe6;color:#6d3a26;font-weight:600;white-space:nowrap}
tr:last-child td{border-bottom:0}
.yes{color:#a3341a;font-weight:600}
.no{color:#4b7a4b}
code{background:#f2ece3;padding:1px 5px;border-radius:3px;font-size:12px}
.note{color:#7b7168;font-size:12.5px;margin:8px 0 0}
.foot{margin-top:34px;padding-top:14px;border-top:1px solid #e6ddd2;color:#9a8f85;font-size:12px}
@media(max-width:640px){
 .wrap{padding:20px 14px 44px}
 h1{font-size:21px}
 .kpi{flex:1 1 46%}
 .scroll{overflow:visible;border:0;background:transparent}
 table.stack{min-width:0;display:block;table-layout:auto}
 .stack colgroup{display:none}
 .stack thead{display:none}
 .stack tbody{display:block}
 .stack tr{display:block;background:#fff;border:1px solid #e6ddd2;border-radius:6px;padding:9px 11px;margin:0 0 9px}
 .stack td{display:block;border:0;padding:2px 0;font-size:12.5px}
 .stack td:before{content:attr(data-l);display:block;font-size:11px;line-height:1.5;color:#9a8f85;font-weight:600}
}
"""


def cls(v):
    if v.startswith(("是", "间接", "部分")):
        return "class='yes'"
    if v.startswith("否"):
        return "class='no'"
    return ""


def tbl(headers, widths, rows, clsmap=None):
    """rows: list[list[str]]；clsmap: {列序号: 函数或类名}"""
    head = "".join("<th>%s</th>" % h for h in headers)
    body = []
    for row in rows:
        tds = []
        for i, v in enumerate(row):
            c = (clsmap or {}).get(i)
            cattr = ""
            if c:
                cattr = " class='%s'" % (c(v) if callable(c) else c)
            tds.append("<td data-l='%s'%s>%s</td>" % (headers[i], cattr, v))
        body.append("<tr>%s</tr>" % "".join(tds))
    cols = "".join("<col style='width:%s'>" % w for w in widths)
    return ("<div class='scroll'><table class='stack'><colgroup>%s</colgroup>"
            "<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>"
            % (cols, head, "".join(body)))


def build_html():
    P = []
    A = P.append
    A("<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>")
    A("<meta name='viewport' content='width=device-width,initial-scale=1'>")
    A("<title>ERRATA · R20 层数专项口径勘误</title><style>%s</style></head><body><div class='wrap'>" % CSS)
    A("<h1>ERRATA：R20「层数／件数／道数」专项的口径勘误</h1>")
    A("<div class='sub'>docs/atlas-collection-r20-layering/ ｜ 复核日期 %s ｜ 依据 verdict.md 附记第 2 条 ｜ 历史 CSV 数值一行未改</div>" % DATE)
    A("<div class='kpis'>")
    for n, t in [("3", "勘误条数"), ("10", "影响面点名表数"), ("2", "改动单元格（仅 note 追加）"),
                 ("0", "数值改动"), ("0", "净新幅数"), ("0 / 0", "strict / publishable")]:
        A("<div class='kpi'><b>%s</b><span>%s</span></div>" % (n, t))
    A("</div>")
    A("<div class='reader'><b>READER NOTE</b>：引用 <code>layers.csv</code>、<code>layer-matrix.csv</code>、"
      "<code>stats.json</code> 或 <code>report/</code> 的层数分布之前，先读本页。"
      "甸南 <code>upper_total=6</code>（R20LY-002）读 ERR-01，<code>upper_total=3</code>（R20LY-003）读 ERR-02，"
      "<code>c_vest=2</code>（R20LY-002）读 ERR-03。</div>")

    A("<h2>零、总则（一条）</h2>")
    A("<div class='rule'><b>层数＝穿在身上、由内到外可以数出来的衣层。</b><br>"
      "部件数、件数、道数、袖段数，<b>一律不折算为层数</b>。层数只进 <code>layers.csv</code> 的 "
      "<code>upper_total</code> 与 <code>layer-matrix.csv</code> 的层数桶；件数／道数／条数／块数只进 "
      "<code>counts.csv</code>。</div>")
    A(tbl(["尺", "量什么", "单位", "多穿一件会变吗", "落在哪张表"],
          ["10%", "32%", "9%", "20%", "29%"],
          [["层数", "由内到外可数出的衣层", "层", "会", "layers.csv / layer-matrix.csv"],
           ["部件数", "一套上衣由几块构成", "部分", "不会", "layers.csv 的 note"],
           ["件数", "摆出／准备／身穿几件", "件", "不会（备换也计件）", "counts.csv"],
           ["道数", "某处缝了几道花边／袖箍", "道", "不会", "counts.csv"],
           ["袖段数", "袖口叠了几段窄带", "段", "不会（同层可多段）", "atlas-collection-r20-sleeve/"]]))

    A("<h2>一、勘误清单（3 条）</h2>")
    for e in ERRATA:
        A("<h3>%s · %s · <code>%s</code> —— %s</h3>" % (e["id"], e["record"], e["field"], e["short"]))
        A(tbl(["项", "内容"], ["16%", "84%"],
              [["原记录 id", "<code>%s</code>（layers.csv，heqing-diannan，新娘）" % e["record"]],
               ["字段", "<code>%s</code>" % e["field"]],
               ["原值", "<code>%s</code>（表中未改）" % e["old"]],
               ["更正读法", e["read"]],
               ["依据文件与章节", e["basis"]],
               ["复核日期", e["date"]]]))
        A("<div class='note'>影响面：以该值为输入的下游表逐一点名，末列为连带影响。</div>")
        rows = [[r["table"], r["cell"], r["val"], r["as_layer"], r["stat"]]
                for r in IMPACT if r["e"] == e["id"]]
        A(tbl(["下游表／文件", "位置（单元格／章节）", "见到的值", "是否当层数统计", "连带影响"],
              ["26%", "26%", "11%", "17%", "20%"], rows, {3: cls}))

    A("<h2>二、改动登记（changed-cells.csv）</h2>")
    A("<div class='note'>全库只改两处，均为 layers.csv 的 note 列<b>末尾追加</b>，未触及任何数值单元格。</div>")
    A(tbl(["编号", "表", "行", "列", "改前", "改后", "勘误"], ["8%", "13%", "12%", "7%", "25%", "27%", "8%"],
          [[c["id"], c["table"], c["row"], c["col"], c["before"], c["after"], c["errata"]] for c in CELLS]))
    A("<div class='rule'><b>没改的</b>：layers.csv 全部数值单元格、total_basis 列、stats.json、layer-matrix.csv、counts.csv，"
      "以及外部目录 atlas-collection-r20-diannan-layering-conflict/、02-form/、01-evidence/ 一律未动。<br>"
      "<b>重跑提醒</b>：build_tables.py 会整表重写 layers.csv，note 标记会被冲掉；重跑后再执行一次 build_errata.py 重打标记即可。</div>")

    A("<h2>三、若按勘误重算（仅供核对，不改表）</h2>")
    A(tbl(["指标", "表内现值", "按勘误读法", "原因"], ["36%", "14%", "14%", "36%"], [list(r) for r in RECOUNT]))
    A("<div class='note'>结论：「6 层」这一档在本库其实不存在；「3 层」6 条中 1 条为可选配色。"
      "按总则读，真正可称层数观测的为 23 条，最高档 4 层（周城男装「三滴水」）。</div>")
    A("<div class='foot'>内部复核页｜strict 0 / publishable 0｜净新幅数 0｜本页不含任何影像，只登记口径。</div>")
    A("</div></body></html>")
    os.makedirs(os.path.join(D, "report"), exist_ok=True)
    with open(os.path.join(D, "report", "errata.html"), "w", encoding="utf-8") as f:
        f.write("".join(P))


if __name__ == "__main__":
    n = apply_note_marks()
    write_csv("impact.csv",
              ["impact_id", "errata_id", "table", "path", "cell", "value_seen",
               "used_as_layer", "statistic_effect", "action"],
              [dict(impact_id="R20IM-%02d" % (i + 1), errata_id=r["e"], table=r["table"], path=r["path"],
                    cell=r["cell"], value_seen=r["val"], used_as_layer=r["as_layer"],
                    statistic_effect=r["stat"], action=r["act"]) for i, r in enumerate(IMPACT)])
    write_csv("changed-cells.csv",
              ["change_id", "table", "row_id", "column", "value_type", "before", "after", "errata_id", "note"],
              [dict(change_id=c["id"], table=c["table"], row_id=c["row"], column=c["col"],
                    value_type="文本（note 末尾追加，非数值）", before=c["before"], after=c["after"],
                    errata_id=c["errata"], note=c["why"]) for c in CELLS])
    with open(os.path.join(D, "ERRATA.md"), "w", encoding="utf-8") as f:
        f.write(build_md())
    build_html()
    json.dump({"errata": 3, "impact_rows": len(IMPACT), "changed_cells": len(CELLS),
               "numeric_cells_changed": 0, "net_new_images": 0,
               "strict_delta": 0, "publishable_delta": 0,
               "note_marks_appended_now": n, "date": DATE},
              open(os.path.join(D, "errata-stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("ok  marks_appended=%d  impact=%d  cells=%d" % (n, len(IMPACT), len(CELLS)))
