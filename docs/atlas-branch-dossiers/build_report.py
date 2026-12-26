# -*- coding: utf-8 -*-
"""Build the nine branch form dossiers (docs/atlas-branch-dossiers).

Reads (read-only, six sources only; nothing else is accepted as evidence):
  atlas-index-r2/docs/atlas-index-v3-coverage/records-v3.csv      per-image ledger
  atlas-index-r2/docs/atlas-index-v3-coverage/gaps-priority.csv   village x occasion zero blocks
  atlas-texts-r8/docs/atlas-texts-r16-text-corpus/{passages,components-text,age-marriage-matrix,literature}.csv
  atlas-texts-r8/docs/atlas-texts-r14-plates/{plates,literature}.csv
  atlas-form-pilot/docs/atlas-form-round11/{observations.json,evidence.csv}
  atlas-evidence-index/docs/atlas-ledger-errata/{errata,conflicts}.csv
  atlas-collection-r7/docs/atlas-sameperson-angles/{sameperson-ledger,candidates}.csv

Writes:
  docs/atlas-branch-dossiers/{branch-*.md (9), branch-components.csv, branch-summary.csv,
                              README.md, verification.md}
  build/atlas-branch-dossiers/report.html   (single file, git-ignored, no external resource)

No collection, no drawing, no drawing task, no network.

Gate for "已可定形制" (confirmed), all three required:
  (1) two of front / side / back actually present for the component;
  (2) a measurable proportion reference (an explicit numeric record, not a pixel ratio);
  (3) a same-era verbatim text basis (same era as the image; a Yuan/Ming/Qing passage cannot
      stand in for a 2020s photograph).
Short of three is never written as confirmed.
"""
import csv
import html
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WS = os.path.dirname(ROOT)  # sibling worktrees sit next to atlas-form-pilot

OUT = os.path.join(ROOT, "docs", "atlas-branch-dossiers")
BUILD = os.path.join(ROOT, "build", "atlas-branch-dossiers")

SRC = {
    "records": os.path.join(WS, "atlas-index-r2/docs/atlas-index-v3-coverage/records-v3.csv"),
    "gaps": os.path.join(WS, "atlas-index-r2/docs/atlas-index-v3-coverage/gaps-priority.csv"),
    "passages": os.path.join(WS, "atlas-texts-r8/docs/atlas-texts-r16-text-corpus/passages.csv"),
    "components_text": os.path.join(WS, "atlas-texts-r8/docs/atlas-texts-r16-text-corpus/components-text.csv"),
    "matrix": os.path.join(WS, "atlas-texts-r8/docs/atlas-texts-r16-text-corpus/age-marriage-matrix.csv"),
    "corpus_lit": os.path.join(WS, "atlas-texts-r8/docs/atlas-texts-r16-text-corpus/literature.csv"),
    "plates": os.path.join(WS, "atlas-texts-r8/docs/atlas-texts-r14-plates/plates.csv"),
    "r11_obs": os.path.join(ROOT, "docs/atlas-form-round11/observations.json"),
    "r11_ev": os.path.join(ROOT, "docs/atlas-form-round11/evidence.csv"),
    "errata": os.path.join(WS, "atlas-evidence-index/docs/atlas-ledger-errata/errata.csv"),
    "conflicts": os.path.join(WS, "atlas-evidence-index/docs/atlas-ledger-errata/conflicts.csv"),
    "sp_ledger": os.path.join(WS, "atlas-collection-r7/docs/atlas-sameperson-angles/sameperson-ledger.csv"),
    "sp_cand": os.path.join(WS, "atlas-collection-r7/docs/atlas-sameperson-angles/candidates.csv"),
}


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


BRANCHES = [
    dict(
        key="jinhua", cn="金华（剑川）", short="金华", county="剑川县", town="金华镇",
        group="G4 剑川坝区", file="branch-jinhua.md",
        branch_ids=["jianchuan-jinhua", "jianchuan-jinhua-sangling"],
        village_keys=["剑川县|金华镇|桑岭村"],
        scope_note="县城支。同县的三河、沙溪不并入本册；三河的层数／顶层颜色议题只作邻支冲突登记。",
        pov="县城坝区：老年的黑布包头与三河的层数头巾是否同一支的年龄态，是本支唯一悬而未决的形制问题。",
    ),
    dict(
        key="diannan", cn="甸南（剑川／鹤庆交界）", short="甸南", county="鹤庆县", town="金墩乡",
        group="G2 鹤庆坝区（南）", file="branch-diannan.md",
        branch_ids=["heqing-diannan"], village_keys=["鹤庆县|金墩乡|"],
        scope_note="鹤庆南境坝区（金墩一带）。与甸北（软帕、飘带）为同县南北对照，不与甸北合并。",
        pov="全库文本部件最全的一支（TX16-28 逐部件列名），图侧却只有正面半身。",
    ),
    dict(
        key="zhoucheng", cn="周城（大理）", short="周城", county="大理市", town="喜洲镇",
        group="G1 洱海坝区", file="branch-zhoucheng.md",
        branch_ids=["dali-zhoucheng"], village_keys=["大理市|喜洲镇|周城村"],
        scope_note="周城村。张孝雷 12 组正／背成对图的展示地在周城，但 12 套的村籍原文未注，不并入本支形制。",
        pov="角度结构最强的一支（正 24／侧 7／背 3，A 级 24），却没有任何一条同代文本。",
    ),
    dict(
        key="xizhou", cn="喜洲（大理）", short="喜洲", county="大理市", town="喜洲镇",
        group="G1 洱海坝区", file="branch-xizhou.md",
        branch_ids=["dali-xizhou"], village_keys=["大理市|喜洲镇|仁里邑村"],
        scope_note="喜洲镇（仁里邑等村）。与周城同镇不同村，不作同一支处理。",
        pov="A 级图最密的一支（32 幅中 31 幅 A），部件层却零标注，唯一文本是 1940 年代汉装与缠足。",
    ),
    dict(
        key="fengyu", cn="凤羽（洱源）", short="凤羽", county="洱源县", town="凤羽镇",
        group="G3 洱源坝区／高寒", file="branch-fengyu.md",
        branch_ids=["eryuan-fengyu", "eryuan-fengyu-villages"],
        village_keys=["洱源县|凤羽镇|佛堂村", "洱源县|凤羽镇|凤翔村", "洱源县|凤羽镇|起凤村"],
        scope_note="凤羽镇（佛堂／凤翔／起凤）。TX16-27 同条还写西山·乔后、邓川、牛街，按村分列，不并入本支。",
        pov="文本只给「自染靛蓝头饰」一句，与图像「黑点白头帕」直接相左，是全库最干净的一处图文冲突。",
    ),
    dict(
        key="dengchuan-yousuo", cn="邓川右所（洱源）", short="邓川右所", county="洱源县", town="邓川／右所",
        group="G3 洱源坝区", file="branch-dengchuan-yousuo.md",
        branch_ids=["eryuan-dengchuan"],
        village_keys=["洱源县|右所镇|团结村（城西组）", "洱源县|右所镇|幸福村（西河埂）",
                      "洱源县|邓川镇|中和村", "洱源县|邓川镇|沙坝街（集市）"],
        scope_note="邓川、右所两镇合册（原库 branch_id 已合并）。",
        pov="32 幅里 28 幅角度未注；文本只有「蓝布绣花头巾」六字，等级 D。",
    ),
    dict(
        key="yunlong", cn="云龙（含长新关坪）", short="云龙", county="云龙县", town="关坪／长新／宝丰／诺邓／白石",
        group="G5 云龙山地", file="branch-yunlong.md",
        branch_ids=["yunlong", "yunlong-guanping", "yunlong-changxin", "yunlong-baishi",
                    "yunlong-nuodeng", "yunlong-baofeng"],
        village_keys=["云龙县|关坪乡|", "云龙县|长新乡|大达村", "云龙县|诺邓镇|诺邓村", "云龙县|诺邓镇|天池村"],
        scope_note="关坪／长新／宝丰／诺邓／白石合册。勘误已判关坪小包头与黑布帕不是同一形制，合册不等于同型。",
        pov="唯一同时有「逐部件当代文本」＋「县级部件观察」＋「勘误清理」的一支；差的是量体。",
    ),
    dict(
        key="heqing", cn="鹤庆（松桂六合）", short="鹤庆", county="鹤庆县", town="松桂／六合",
        group="G2 鹤庆坝区＋六合山区", file="branch-heqing.md",
        branch_ids=["heqing", "heqing-dianbei"], village_keys=[],
        scope_note="松桂、六合（山区）。本库无「松桂」「六合」村键：记在 branch_id heqing／heqing-dianbei 下的 84 幅是"
                   "鹤庆县池（含甸北），其中 0 幅可归到松桂／六合，本册把它们计入「在册量」只为交代县池规模，"
                   "不计入任何部件格。",
        pov="全库唯一带数值（2 丈 4 尺）的一支，却是零图的一支；数值归属本身就是勘误争点。",
    ),
    dict(
        key="lanping", cn="兰坪（含拉玛／那马）", short="兰坪", county="兰坪县", town="金顶／营盘／石登／中排／河西",
        group="G7 州外延伸（山区）", file="branch-lanping.md",
        branch_ids=["lanping", "lanping-jinding", "lanping-yingpan", "lanping-shideng",
                    "lanping-zhongpai", "lanping-hexi"],
        village_keys=["兰坪县|金顶街道|文兴社区", "兰坪县|营盘镇|黄梅村",
                      "兰坪县|石登乡|三角河村", "兰坪县|河西乡|共兴村"],
        scope_note="兰坪全县合册，含拉玛、那马。族属与支系边界本身是本支要判的事，不预设同系。",
        pov="86 幅中 53 幅是舞台，部件层只有 1 幅侧身；族属称谓（拉玛／那马）与索引归并相左。",
    ),
]
BRANCH_BY_KEY = {b["key"]: b for b in BRANCHES}

COMPONENTS = [
    ("C01", "头饰（包头／头巾／帽）", "round11 part_key=head"),
    ("C02", "上衣·领襟", "round11 part_key=collar"),
    ("C03", "袖·袖形与袖缘", "round11 part_key=sleeve"),
    ("C04", "围腰／围裙", "round11 part_key=apron"),
    ("C05", "系带／腰带", "round11 part_key=belt"),
    ("C06", "下摆与开衩", "round11 part_key=hem"),
    ("C07", "裤／裙", "本库只有文本部件，无逐图标注"),
    ("C08", "鞋／足（含缠足争点）", "本库只有文本部件，无逐图标注"),
    ("C09", "披挂（羊皮褂／披毡）", "本库只有文本部件，无逐图标注"),
    ("C10", "银饰／首饰", "本库只有文本部件，无逐图标注"),
    ("C11", "背面结构与拼缝", "round11 part_key=back"),
    ("C12", "支系归属（族属／边界）", "结构行，不是可穿戴部件，不进部件统计"),
]
PART_IDS = [c[0] for c in COMPONENTS if c[0] != "C12"]
COMP_NAME = {c[0]: c[1] for c in COMPONENTS}
COMP_BASIS = {c[0]: c[2] for c in COMPONENTS}

# Cells with citable evidence. Branches/components not listed default to `missing`.
# img: branch-attributable image basis. faces: strict faces (front/side/back) carried.
# near: oblique views that are not a strict side/back. text: text basis ids.
# same_era: text era coincides with the image era. meas: explicit numeric records.
CELLS = {
    # ---- 金华 ------------------------------------------------------------
    ("jinhua", "C01"): dict(
        img=["SP-G01/R1 正面半身×3、正面全身×2", "SP-G01/R2 45°侧背", "SP-G02 正面半身", "SP-G03 正面 3/4"],
        faces=["正面"], near=["45°侧背（非 90°）", "3/4 侧"], text=[], same_era=False, meas=[],
        note="黑布包头叠法无花饰；同人跨 2019／2020／2023 三段，同件未证。侧背只有 45°，无 90°侧、无 180°背。"),
    ("jinhua", "C02"): dict(
        img=["SP-G01 宝蓝丝绒领褂", "SP-G04 红底白边绣领褂", "SP-G05 蓝领褂"],
        faces=["正面"], near=["斜侧坐姿"], text=[], same_era=False, meas=[],
        note="三件领褂形制不同（丝绒／绣边／蓝布），不能合成一个「金华领襟」。"),
    ("jinhua", "C03"): dict(
        img=["SP-G01 白绣袖", "SP-G05 浅蓝绣花袖缘", "SP-G04 绣花袖缘"],
        faces=["正面"], near=[], text=[], same_era=False, meas=[],
        note="只见袖口缘饰；袖里、袖山、接袖结构全无。"),
    ("jinhua", "C04"): dict(
        img=["SP-G01 粉色系带围腰"], faces=["正面"], near=["45°侧背"], text=[], same_era=False, meas=[],
        note="围腰只见正面片与打结位置；系法、内里不可判。"),
    ("jinhua", "C05"): dict(
        img=["SP-G04 绣花腰带"], faces=["正面"], near=[], text=[], same_era=False, meas=[],
        note="G01 的「粉色系带」与 G04 的「绣花腰带」非同人同件。"),
    ("jinhua", "C10"): dict(
        img=["SP-G01 胸前银链／针插"], faces=["正面"], near=[], text=[], same_era=False, meas=[],
        note="只作同人比对项登记，未见首饰细部。"),
    ("jinhua", "C11"): dict(
        img=["SP-G01/R2 45°侧背（见包头背面与领褂／围腰背面结构）"], faces=[], near=["45°侧背"],
        text=[], same_era=False, meas=[], note="原文自注「非正对背面」；拼缝走向、里布、缝线全无。"),

    # ---- 甸南 ------------------------------------------------------------
    ("diannan", "C01"): dict(
        img=["SP-G08 正面半身×2（机位略变）"], faces=["正面"], near=[],
        text=["TX16-28 帽（圆形平顶＋葵花饰）"], same_era=True, meas=[],
        note="文只列「帽」并注葵花饰；图记「黑圆帽·花冠饰」。两处都不到可量。"),
    ("diannan", "C02"): dict(
        img=["SP-G08 红黑衣"], faces=["正面"], near=[],
        text=["TX16-28 上衣（衬衣＋长衣＋坎肩）"], same_era=True, meas=[],
        note="三层套法只在文本里；图像只见最外层。"),
    ("diannan", "C03"): dict(
        img=["SP-G08 绣袖"], faces=["正面"], near=[], text=[], same_era=False, meas=[],
        note="文本未逐字写袖，袖形只到目视。"),
    ("diannan", "C04"): dict(
        img=[], faces=[], near=[], text=["TX16-28 黑色大围腰＋绣花方巾"], same_era=True, meas=[],
        note="甸南最具识别性的部件，却只在文本里；94 幅中围腰不可逐图判。"),
    ("diannan", "C07"): dict(
        img=[], faces=[], near=[], text=["TX16-28 宽腰大裆裤＋扎脚带"], same_era=True, meas=[],
        note="扎脚带属裤脚，不记入 C05 腰带。"),
    ("diannan", "C08"): dict(
        img=[], faces=[], near=[], text=["TX16-28 船形绣花鞋"], same_era=True, meas=[],
        note="婚礼 23 幅未见足部特写。"),
    ("diannan", "C10"): dict(
        img=["SP-G08 花冠饰、胸花"], faces=["正面"], near=[],
        text=["TX16-28 首饰"], same_era=True, meas=[],
        note="「首饰」是文本的类名，不是逐件名。"),

    # ---- 周城 ------------------------------------------------------------
    ("zhoucheng", "C01"): dict(
        img=["SP-G10 新娘红绣衣冠：正斜、背向", "SP-G11 戴冠近景、正向全身"],
        faces=["正面", "背面"], near=[], text=[], same_era=False, meas=[],
        note="两面齐（正＋背），但无一条文本写冠的结构；G09 的 12 组展陈不并入。"),
    ("zhoucheng", "C02"): dict(
        img=["SP-G10 新娘红绣衣：正向全身、背向", "SP-G11 红金礼衣：正向全身、入门斜侧"],
        faces=["正面", "背面"], near=["斜侧全身"], text=[], same_era=False, meas=[],
        note="婚服局部，非日常上衣；背向只见大轮廓。"),
    ("zhoucheng", "C11"): dict(
        img=["SP-G10 背向全身", "SP-G11 入门斜侧全身"], faces=["背面"], near=["斜侧"],
        text=[], same_era=False, meas=[], note="只能记「见背片与轮廓」，拼缝与里布不可判。"),

    # ---- 喜洲 ------------------------------------------------------------
    ("xizhou", "C08"): dict(
        img=[], faces=[], near=[], text=["TX16-10／M10 三十岁以上妇女均缠足裹脚"],
        same_era=False, meas=[], conflict=["X-XZ-01"],
        note="32 幅 A 级图无一幅是足部特写；本格只有 1940 年代文本与反向文本。"),

    # ---- 凤羽 ------------------------------------------------------------
    ("fengyu", "C01"): dict(
        img=["SP-G07 黑点白头帕（正面半身）"], faces=["正面"], near=[],
        text=["TX16-27 凤羽女性头巾为自染的靛兰色头饰"], same_era=True, meas=[],
        conflict=["X-FY-01"], note="图记「黑点白头帕」，文记「靛蓝」；颜色名与饰名两处都不合。"),
    ("fengyu", "C02"): dict(
        img=["SP-G07 领褂"], faces=["正面"], near=[], text=[], same_era=False, meas=[],
        note="领褂颜色与缘饰无可量记录。"),
    ("fengyu", "C03"): dict(
        img=["SP-G07 浅紫长袖"], faces=["正面"], near=[], text=[], same_era=False, meas=[],
        note="袖长只到目视，袖口缘饰不清。"),
    ("fengyu", "C04"): dict(
        img=["SP-G07 蓝围腰"], faces=["正面"], near=[], text=[], same_era=False, meas=[],
        note="围腰只见正面片。"),
    ("fengyu", "C10"): dict(
        img=["SP-G07 银链红穗"], faces=["正面"], near=[], text=[], same_era=False, meas=[],
        note="穗与链只见轮廓。"),

    # ---- 邓川右所 --------------------------------------------------------
    ("dengchuan-yousuo", "C01"): dict(
        img=[], faces=[], near=[], text=["TX16-27 邓川女性梳发髻，饰蓝布绣花头巾"],
        same_era=True, meas=[], note="32 幅中 28 幅角度未注，无一幅可认作该头巾的部件观察。"),

    # ---- 云龙 ------------------------------------------------------------
    ("yunlong", "C01"): dict(
        img=["R11-YL head 可见 2 幅（全为正面）"], faces=["正面"], near=[],
        text=["TX16-29 黑色菱形大包头＋右顶插花＋串珠飘带＋缨须"], same_era=True,
        meas=[], conflict=["X-YL-01"],
        note="旧值「2 丈 4 尺／宽一尺」已被勘误撤回（E-01、E-02），不计入②条；「露顶标婚否」同样撤回。"
             "本格只能并列，不得用旧值。"),
    ("yunlong", "C02"): dict(
        img=["R11-YL collar 可见 3 幅"], faces=["正面"], near=[],
        text=["TX16-29 内红色绣花长袖衣／外右衽黑色金绒衣，衽部绣花"], same_era=True, meas=[],
        note="两层套法与衽部位置有文；比例仍空。"),
    ("yunlong", "C03"): dict(
        img=["R11-YL sleeve 可见 3 幅"], faces=["正面"], near=[],
        text=["TX16-29 衣袖口处绣菊花"], same_era=True, meas=[],
        note="袖口绣样有文，袖长与袖山无。"),
    ("yunlong", "C04"): dict(
        img=[], faces=[], near=[], text=["TX16-29 黑色宽长大围腰，下摆绣牡丹山茶，两侧绣双凤"],
        same_era=True, meas=[], note="文本逐处写绣样，图像不可逐图判。"),
    ("yunlong", "C05"): dict(
        img=[], faces=[], near=[], text=["TX16-29 腰间红色绣花飘带"], same_era=True, meas=[],
        note="飘带与围腰的系法关系未写。"),
    ("yunlong", "C06"): dict(
        img=["R11-YL hem 可见 1 幅"], faces=["正面"], near=[], text=[], same_era=False, meas=[],
        note="1 幅见下摆缘，开衩有无不可判。"),
    ("yunlong", "C07"): dict(
        img=[], faces=[], near=[], text=["TX16-29 黑色长裤，裤脚边绣花卉"], same_era=True, meas=[],
        note="裤型只在文本。"),
    ("yunlong", "C08"): dict(
        img=[], faces=[], near=[], text=["TX16-29 胶底绣花鞋一双"], same_era=True, meas=[],
        note="鞋只在文本；「胶底」是当代材料证据，须与年代一并核。"),
    ("yunlong", "C09"): dict(
        img=[], faces=[], near=[], text=["TX16-29 背披白色羊皮褂"], same_era=True, meas=[],
        note="披挂只在文本；背面无图。"),
    ("yunlong", "C10"): dict(
        img=[], faces=[], near=[], text=[], same_era=False, meas=[],
        conflict=["X-YL-02"],
        note="旧卡「银双尖簪横插、钗下挂彩珠」在勘误中整体落空（E-09），无量体记录，不计入②条。"),
    ("yunlong", "C12"): dict(
        img=[], faces=[], near=[], text=["E-01 依据链③ N-002 判关坪小包头与黑布帕非同型"],
        same_era=False, meas=[], conflict=["X-YL-03"],
        note="本册按九支系口径合册，但形制不得跨亚型互推。"),

    # ---- 鹤庆 ------------------------------------------------------------
    ("heqing", "C01"): dict(
        img=[], faces=[], near=[],
        text=["TX16-03 妇帽三尖，帽以布为之（明·鹤庆府）",
              "E-01 依据链④ 松桂、北衙妇女用 2 丈 4 尺黑布包成尖尖头，象征 24 节令"],
        same_era=False, meas=[],
        conflict=["X-HQ-01"],
        note="明代「三尖布帽」与当代「黑布尖尖头」是两代两形，不作同一形制。勘误把「2 丈 4 尺」判归松桂／北衙，"
             "但来源是 B 级媒体专题、未见实物与量体记录，故不计入②条。"),

    # ---- 兰坪 ------------------------------------------------------------
    ("lanping", "C01"): dict(
        img=["R11-LP head 可见 1 幅（侧身）"], faces=["侧面"], near=[], text=[], same_era=False, meas=[],
        note="全支唯一部件观察，且是背柴侧身，前襟被遮。"),
    ("lanping", "C02"): dict(
        img=["R11-LP collar 部分可见"], faces=["侧面"], near=[], text=[], same_era=False, meas=[],
        note="部分可见，不能判领型。"),
    ("lanping", "C03"): dict(
        img=["R11-LP sleeve 部分可见"], faces=["侧面"], near=[], text=[], same_era=False, meas=[],
        note="部分可见。"),
    ("lanping", "C12"): dict(
        img=[], faces=[], near=[],
        text=["records-v3 kind：拉玛民歌大赛／拉玛人腊八节／杯日往傩戏／那玛人拜日旺"],
        same_era=True, meas=[], conflict=["X-LP-01"],
        note="图题自称拉玛／那马，索引归白族兰坪；两支是否同系未判。"),
}

# Direct conflicts are counted per branch; adjacent ones are listed but kept
# out of the branch tally (they belong to 三河／九河, which are not in the nine).
CONFLICTS = [
    dict(cid="X-YL-01", branch="yunlong", comp="C01", scope="direct",
         topic="云龙黑布帕：尺寸、编纹、留须与「露顶标婚否」",
         a_side="旧卡记「长二丈四尺」「宽一尺」「两端编网状纹」「留二尺长须」；未嫁「不露顶，整块包住头发」，婚后「露顶、发分红绳两半分盘头顶、黑网布套住发饰」。",
         a_src="02-form 旧卡 head-yunlong-heibupa 字段（经 errata.csv E-01…E-08 逐条记录）；原引 E-L010 网易、E-L009 腾讯",
         a_state="旧值 recorded／inferred；原文复核后不支撑",
         b_side="SRC-13、SRC-14 原文只述关坪乡关坪村，全篇无「二丈四尺」；N-002 已判关坪深色小体量包头与黑布帕不是同一形制；建议撤回七项、降级两项。",
         b_src="errata.csv E-01…E-08、E-01 依据链①～⑤",
         b_state="已可核（2026-12-24 原页已读）",
         ruling="并列，不择一；数值、须长、婚否标记一律不进形制。回填门槛＝云龙县志（1992）正文或县文化馆／州博量体记录。"),
    dict(cid="X-YL-02", branch="yunlong", comp="C10", scope="direct",
         topic="云龙银饰：双尖簪与挂珠",
         a_side="旧卡记婚后「银双尖簪横插、钗下挂彩珠」。",
         a_src="02-form 旧卡字段（errata.csv E-09）；原引 E-L010",
         a_state="旧值 recorded",
         b_side="E-09 判引文不支撑、无第二来源，建议撤回；回填需实物或馆藏量体记录。",
         b_src="errata.csv E-09",
         b_state="已可核（原页已读）",
         ruling="并列；不得据旧卡写首饰名与件数。"),
    dict(cid="X-YL-03", branch="yunlong", comp="C12", scope="direct",
         topic="云龙支系边界：关坪小包头与黑布帕是否同一支",
         a_side="索引把 关坪／黑布帕／白石·长新 并为一个 branch_id「yunlong」（本册沿用九支系合册口径）。",
         a_src="records-v3.csv branch_id 归并；locations.csv 关坪乡／长新乡／诺邓镇／宝丰乡 村键",
         a_state="账本事实（只表示归并，不表示同形）",
         b_side="N-002（2026-12-02，settled）判「关坪深色小体量包头」与「黑布帕」不是同一形制。",
         b_src="errata.csv E-01 依据链③",
         b_state="已可核",
         ruling="并列；合册可做（同一行政支），但形制结论不得跨亚型互推。"),
    dict(cid="X-HQ-01", branch="heqing", comp="C01", scope="direct",
         topic="松桂六合头饰：数值归属与两代两形",
         a_side="旧卡把「二丈四尺」「宽一尺」记在云龙黑布帕名下。",
         a_src="errata.csv E-01、E-02 旧值列",
         a_state="已撤回（原文不支撑）",
         b_side="勘误把同型数值判归鹤庆：中国文物网 2011 记「松桂、北衙妇女用 2 丈 4 尺黑布包成尖尖头，象征一年 24 个节令」。",
         b_src="errata.csv E-01 依据链④（SRC-16）",
         b_state="B 级媒体专题，未见实物与量体记录",
         ruling="并列；本支零图，数值不得单独作为形制参数；明代「三尖布帽」（TX16-03）与当代「黑布尖尖头」按两代两形分列，不合为一条。"),
    dict(cid="X-XZ-01", branch="xizhou", comp="C08", scope="direct",
         topic="喜洲缠足：1940 年代本地记录与反向记录",
         a_side="许烺光《祖荫下》记喜洲「三十岁以上的妇女均缠足裹脚」，且男女均穿汉族服装。",
         a_src="TX16-10／M10／M11；components-text CP-05",
         a_state="C 级，二次转引学术论文 PDF 的中译本",
         b_side="1873 年 Min-kia（大理平原东岸）记「不缠足」；清代白人条又同条并存「妇人亦缠足」与「亦有缠头跣足」。",
         b_src="TX16-12／M07／M08；TX16-06／M03",
         b_state="A 级（TX16-12）／B 级（TX16-06）",
         ruling="并列；两地相隔约 70 年、村籍不同，不能互证，也不能取一废一。本档不据任何一侧写「喜洲足制」。"),
    dict(cid="X-FY-01", branch="fengyu", comp="C01", scope="direct",
         topic="凤羽头巾：图像「黑点白头帕」与文本「靛蓝头饰」",
         a_side="同人组 SP-G07 目视记为「黑点白头帕」（正面半身，2010 年代公开摄影）。",
         a_src="sameperson-ledger G07（suit 字段）；candidates.csv G07 行的 branch 与 view",
         a_state="目视描述，非色名／染料定名",
         b_side="期刊转引记「凤羽女性的头巾则是自染的靛兰色头饰」；泛称条又分「少女花头巾＋白缨穗」「少妇蓝布挑花头巾」「老年黑布头巾」。",
         b_src="TX16-27（D 级）；TX16-23（C 级）",
         b_state="D／C 级，且「靛兰」为原文写法",
         ruling="并列；图不判色名、文不落实样，两侧都不写入形制参数。"),
    dict(cid="X-LP-01", branch="lanping", comp="C12", scope="direct",
         topic="兰坪族属与支系边界：拉玛／那马 与 白族兰坪",
         a_side="索引把 86 幅归 branch_id「lanping」（白族兰坪），并按村键分到 金顶／营盘／石登／中排／河西。",
         a_src="records-v3.csv branch_id 与 localities.csv 村键",
         a_state="账本事实",
         b_side="图题与活动名自称「拉玛人」「那玛人」（石登三角河拉玛民歌大赛、营盘拉玛人腊八节、杯日往傩戏、那玛人拜日旺）。",
         b_src="records-v3.csv kind 字段（逐图题名）",
         b_state="原题名照录，未经族属核定",
         ruling="并列；拉玛／那马与白族是否同系、服饰是否同形未判，本档不预设同系，也不把它们写成两支。"),
    # ---- adjacent (not counted into any branch tallies) -------------------
    dict(cid="C-01", branch=None, comp="C01", scope="adjacent",
         topic="多层头巾最上层颜色（剑川三河／丽江九河）",
         a_side="「无论层数多寡，最上边一层定为蓝色，挑制白花。」",
         a_src="SRC-01／SRC-02 大理市人民政府《大理白族服饰》（2017-01-06）",
         a_state="已可核（2026-12-24 全文已读）",
         b_side="「无论层数多寡，最上边一层定为黑色，挑制白花。」",
         b_src="SRC-03 红河州博物馆《小微展厅…（之一）》（2022-07-14，微信）",
         b_state="仍待核（原页被合规限制拦截，仅索引摘要）",
         ruling="暂不择一：两说相反且逐字同构，只差蓝／黑一字；形制参数留空。判别需顶层俯视＋层序剖面实物照各 ≥2 例，并注档位。"),
    dict(cid="C-02", branch=None, comp="C01", scope="adjacent",
         topic="多层头巾老年档挑花线色（同句丛内第二处不一致）",
         a_side="「老年人头巾层数减至三五层，以黑线挑花。」",
         a_src="SRC-01 大理市人民政府《大理白族服饰》（2017-01-06）",
         a_state="已可核（全文已读）",
         b_side="库内卡与文案写老年「边挑白花线」「只挑白花线」，其所引 E-L004 摘记自注「原句待补」。",
         b_src="head-jianchuan-sanhe.yaml（src E-L004）；docs/copy/文案_小红书_第1辑.md 第 23 行",
         b_state="库内文本，原句未补",
         ruling="仍并列留档；库内已判属转写偏差（原文为「黑线挑花」），但本档不据库内判断改写形制。"),
]
CONFLICT_BY_ID = {c["cid"]: c for c in CONFLICTS}

# Non-form conflicts from the same ledger, kept as an appendix only.
QUANTITY_CONFLICTS = ["Q-01", "Q-02", "Q-03", "Q-04", "Q-05", "Q-06", "Q-07", "Q-08"]

# age-marriage-matrix cells attached to these nine branches.
MATRIX_LINKS = {
    "jinhua": [],
    "diannan": ["M28"],
    "zhoucheng": [],
    "xizhou": ["M10", "M11"],
    "fengyu": ["M23"],
    "dengchuan-yousuo": ["M25"],
    "yunlong": ["M29"],
    "heqing": ["M16", "M17", "M18"],
    "lanping": [],
}
# Matrix rows that only touch these branches through a prefecture-level or
# neighbouring sub-branch entry; listed with an explicit caveat, never counted
# as the branch's own age/marriage band.
MATRIX_CAVEAT = {
    "M16": "鹤庆府总条（含剑川州），非松桂六合本支。",
    "M17": "鹤庆甸北，非松桂六合本支。",
    "M18": "鹤庆甸北，非松桂六合本支。",
}

# --------------------------------------------------------------------------
# 5. Load the six read-only sources.
# --------------------------------------------------------------------------
def load():
    missing = [k for k, p in SRC.items() if not os.path.exists(p)]
    if missing:
        raise SystemExit("missing input(s): " + ", ".join(missing))
    d = {}
    d["records"] = read_csv(SRC["records"])
    d["gaps"] = read_csv(SRC["gaps"])
    d["passages"] = {r["passage_id"]: r for r in read_csv(SRC["passages"])}
    d["matrix"] = {r["cell_id"]: r for r in read_csv(SRC["matrix"])}
    d["plates"] = read_csv(SRC["plates"])
    d["errata"] = read_csv(SRC["errata"])
    d["conflicts"] = {r["conflict_id"]: r for r in read_csv(SRC["conflicts"])}
    d["sp"] = {r["group_id"]: r for r in read_csv(SRC["sp_ledger"])}
    d["sp_cand"] = read_csv(SRC["sp_cand"])
    d["r11"] = read_json(SRC["r11_obs"])["items"]
    return d


def pct(a, b):
    return 0.0 if not b else 100.0 * a / b


def branch_stats(b, d):
    ids = b["branch_ids"]
    sub = [r for r in d["records"] if r["branch_id"] in ids]
    counted = [r for r in sub if r["counted"] == "1"]
    def cnt(field):
        out = {}
        for r in counted:
            out[r[field]] = out.get(r[field], 0) + 1
        return out
    angles = cnt("angle")
    grades = cnt("grade")
    ages = cnt("age_band")
    occ = cnt("occasion")
    kinds = cnt("kind")
    gaps = [g for g in d["gaps"] if g["branch_id"] in ids]
    tiers = {}
    for g in gaps:
        tiers[g["priority_tier"]] = tiers.get(g["priority_tier"], 0) + 1
    villages = sorted({(r["l1"], r["l2"], r["l3"]) for r in counted if r["l3"]})
    return dict(
        rows_total=len(sub), images=len(counted),
        angle_front=angles.get("正面", 0), angle_side=angles.get("侧面", 0),
        angle_back=angles.get("背面", 0), angle_unmarked=angles.get("未注", 0),
        grade_A=grades.get("A", 0), grade_B=grades.get("B", 0),
        grade_C=grades.get("C", 0), grade_D=grades.get("D", 0),
        ages=ages, occ=occ, kinds=kinds,
        gaps_total=len(gaps), gaps_tiers=tiers,
        gaps_top=[(g["village"], g["occasion"], g["priority_tier"], g["priority_score"]) for g in gaps[:5]],
    )


def cell_status(cell):
    faces = set(cell.get("faces") or [])
    faces_ok = len(faces & {"正面", "侧面", "背面"}) >= 2
    has_img = bool(cell.get("img"))
    has_text = bool(cell.get("text"))
    has_meas = bool(cell.get("meas"))
    crit = int(faces_ok) + int(has_text) + int(has_meas)
    if cell.get("conflict"):
        st = "conflict"
    elif has_img and crit == 3:
        st = "confirmed"
    elif has_img:
        st = "suspected"
    elif has_text:
        st = "text_only"
    else:
        st = "missing"
    blockers = []
    if not has_img:
        blockers.append("无部件级图像观察")
    elif not faces_ok:
        got = "／".join(sorted(faces)) if faces else "无正／侧／背"
        blockers.append("面数不足（" + got + "）")
    if not has_text:
        blockers.append("无同代文本依据")
    if not has_meas:
        blockers.append("无可量比例参照")
    return st, crit, faces_ok, blockers


def build_grid(d):
    grid = []
    for b in BRANCHES:
        for cid, name, basis in COMPONENTS:
            cell = CELLS.get((b["key"], cid), {})
            st, crit, faces_ok, blockers = cell_status(cell)
            fset = set(cell.get("faces") or []) & {"正面", "侧面", "背面"}
            fn = len(fset)
            has_text = bool(cell.get("text"))
            has_meas = bool(cell.get("meas"))
            sub4 = int(fn >= 1) + int(fn >= 2) + int(has_text) + int(has_meas)
            grid.append(dict(
                branch=b["key"], branch_cn=b["cn"], comp=cid, comp_name=name,
                status=st, criteria=crit, criteria_txt="%d/3" % crit, sub4=sub4,
                sub4_txt="%d/4" % sub4, faces_ok=faces_ok, faces_n=fn,
                faces="／".join(cell.get("faces") or []) or "—",
                near="／".join(cell.get("near") or []) or "—",
                image_note="／".join(cell.get("img") or []) or "—",
                text_note="／".join(cell.get("text") or []) or "—",
                same_era="是" if cell.get("same_era") else ("—" if not cell.get("text") else "否"),
                meas="／".join(cell.get("meas") or []) or "—",
                conflict_ids="／".join(cell.get("conflict") or []) or "—",
                blockers="；".join(blockers) if blockers else "—",
                note=cell.get("note", "本档六源内无任何部件级证据（图、文、量皆缺）。") if cell else
                     "本档六源内无任何部件级证据（图、文、量皆缺）。",
                structural=(cid == "C12"),
            ))
    return grid


def branch_tally(grid, key):
    """Five statuses plus a four-sub-condition progress count.

    sub4 counts, out of four, how many of these hold: 面≥1、面≥2、同代文、可量.
    It is a proximity readout only; the gate itself is still the three conditions.
    """
    rows = [g for g in grid if g["branch"] == key and not g["structural"]]
    out = dict(confirmed=0, suspected=0, text_only=0, conflict=0, missing=0,
               sub3=0, sub2=0)
    for r in rows:
        out[r["status"]] += 1
        if r["status"] in ("conflict", "confirmed"):
            continue
        if r["sub4"] >= 3:
            out["sub3"] += 1
        elif r["sub4"] == 2:
            out["sub2"] += 1
    return out


def maturity(st):
    s = 3 * st["sub3"] + 1 * st["sub2"] + 2 * st["text_only"] + 2 * st["conflict"]
    if st["angle_front"] >= 10:
        s += 1
    if st["angle_side"] >= 5:
        s += 2
    if st["angle_back"] >= 3:
        s += 3
    if st["grade_A"] >= 20:
        s += 2
    elif st["grade_A"] >= 5:
        s += 1
    return s


NEAREST_NOTE = {
    "yunlong": "领襟、袖各握「正面部件观察＋同代逐部件文本」两项（2／4），缺两面与量体；头饰／银饰／边界三处冲突已由勘误标出，旧值不可回填。",
    "diannan": "头饰、领襟、首饰各握「正面半身＋同代逐部件名」两项（2／4），缺两面与量体；21 幅侧面在册但未标注；围腰、裤、鞋有文无图。新娘档只有婚后一侧。",
    "zhoucheng": "头饰冠、上衣、背面结构握「正＋背两面」（2／4），缺同代文本与量体；展陈 12 套村籍未注，不能并入。",
    "fengyu": "头巾图文直接相左；领褂、袖、围腰、银饰各只有正面一帧。",
    "xizhou": "31 幅 A 级图零部件标注；唯一文本是 1940 年代汉装与缠足，与当代图不同代。",
    "jinhua": "七件部件有同人跨年正面与 45°侧背，无 90°侧／180°背；零文本、零量体；三河的两条头巾冲突不能移用。",
    "lanping": "唯一部件观察是 1 幅背柴侧身；族属（拉玛／那马）与索引归并相左。",
    "dengchuan-yousuo": "只有一句 D 级文本（蓝布绣花头巾），无部件级图像。",
    "heqing": "唯一带数值的一支（2 丈 4 尺），但松桂／六合零图，数值归属本身待裁。",
}


def summary_rows(d, grid):
    rows = []
    for b in BRANCHES:
        st = branch_stats(b, d)
        tl = branch_tally(grid, b["key"])
        adj = 2 if b["key"] == "jinhua" else 0
        rows.append(dict(
            branch_id=b["key"], branch_cn=b["cn"], group=b["group"], county=b["county"],
            images=st["images"], angle_front=st["angle_front"], angle_side=st["angle_side"],
            angle_back=st["angle_back"], angle_unmarked=st["angle_unmarked"],
            grade_A=st["grade_A"], grade_B=st["grade_B"], grade_C=st["grade_C"],
            confirmed=tl["confirmed"], suspected=tl["suspected"], text_only=tl["text_only"],
            conflict=tl["conflict"], missing=tl["missing"], conflict_adjacent=adj,
            sub3=tl["sub3"], sub2=tl["sub2"], gap_blocks=st["gaps_total"],
            maturity=maturity(dict(st, **tl)),
            nearest_note=NEAREST_NOTE[b["key"]],
        ))
    rows.sort(key=lambda r: (-r["maturity"], -r["images"]))
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows


# --------------------------------------------------------------------------
# 6. Writers
# --------------------------------------------------------------------------
COMP_CSV_FIELDS = ["branch_id", "branch_cn", "component_id", "component", "status",
                   "gate_conditions_met", "progress_4sub", "faces_strict", "faces_near", "measurable_basis",
                   "same_era_text", "image_basis", "text_basis", "conflict_ids",
                   "blockers", "note"]
SUMMARY_FIELDS = ["rank", "branch_id", "branch_cn", "group", "county", "images_counted",
                  "angle_front", "angle_side", "angle_back", "angle_unmarked",
                  "grade_A", "grade_B", "grade_C", "confirmed", "suspected", "text_only",
                  "conflict", "missing", "conflict_adjacent", "progress3_of_4",
                  "progress2_of_4", "gap_blocks", "maturity_score", "still_missing"]


def write_components_csv(grid):
    path = os.path.join(OUT, "branch-components.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(COMP_CSV_FIELDS)
        for g in grid:
            w.writerow([g["branch"], g["branch_cn"], g["comp"], g["comp_name"], g["status"],
                        g["criteria_txt"], g["sub4_txt"], g["faces"], g["near"], g["meas"],
                        g["same_era"], g["image_note"], g["text_note"], g["conflict_ids"],
                        g["blockers"], g["note"]])
    return path


def write_summary_csv(rows):
    path = os.path.join(OUT, "branch-summary.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(SUMMARY_FIELDS)
        for r in rows:
            w.writerow([r["rank"], r["branch_id"], r["branch_cn"], r["group"], r["county"],
                        r["images"], r["angle_front"], r["angle_side"], r["angle_back"],
                        r["angle_unmarked"], r["grade_A"], r["grade_B"], r["grade_C"],
                        r["confirmed"], r["suspected"], r["text_only"], r["conflict"],
                        r["missing"], r["conflict_adjacent"], r["sub3"], r["sub2"],
                        r["gap_blocks"], r["maturity"], r["nearest_note"]])
    return path


def esc(s):
    return str(s).replace("|", "｜").replace("\n", " ")


def md_table(head, rows):
    out = ["| " + " | ".join(head) + " |",
           "| " + " | ".join(["---"] * len(head)) + " |"]
    for r in rows:
        out.append("| " + " | ".join(esc(c) for c in r) + " |")
    return "\n".join(out)


def passage_line(pid, d):
    p = d["passages"].get(pid.split("（")[0].split("／")[0])
    if not p:
        return None
    return p


def basis_desc(bid, d):
    """Short human description for the basis index."""
    if bid.startswith("SP-G"):
        g = bid.split("/")[0]
        row = d["sp"].get(g)
        if row:
            return "sameperson %s：%s／%s（%s）" % (g, row["subject"], row["suit"], row["confidence"])
        return bid
    if bid.startswith("R11-"):
        return "round11 县级部件观察：%s" % ("云龙县 pool（5 幅）" if "YL" in bid else "兰坪县 pool（1 幅）")
    if bid.startswith("TX16-"):
        pid = bid.split("（")[0].split("／")[0].strip()
        p = d["passages"].get(pid)
        if p:
            return "%s %s·%s（%s，%s 级）" % (pid, p["work"], p["locus"], p["branch"], p["evidence_grade"])
        return bid
    if bid.startswith("M") and bid[1:].isdigit():
        m = d["matrix"].get(bid)
        if m:
            return "%s %s／%s／%s（%s 级）" % (bid, m["branch"], m["age_band"], m["marriage"], m["evidence_grade"])
        return bid
    if bid.startswith("E-"):
        eid = bid.split(" ")[0]
        e = [x for x in d["errata"] if x["errata_id"] == eid]
        if e:
            return "%s %s（%s）" % (eid, e[0]["字段路径"], e[0]["建议处置"])
        return bid
    if bid in ("C-01", "C-02"):
        return "%s %s" % (bid, CONFLICT_BY_ID[bid]["topic"])
    return bid


def used_basis(b, grid, d):
    ids = []
    for g in grid:
        if g["branch"] != b["key"]:
            continue
        for s in (g["image_note"], g["text_note"], g["meas"]):
            if s and s != "—":
                ids.append(s)
    return ids


def render_md(b, d, grid, st, tl, rank_row):
    L = []
    L.append("# %s · %s 支系档案" % (b["file"].replace(".md", ""), b["cn"]))
    L.append("")
    L.append("> 只做「已有证据 → 形制可不可定」的编档。不采集、不绘图、不给绘图任务。")
    L.append("> 数据源（只读）：`atlas-index-v3-coverage/records-v3.csv`、`gaps-priority.csv`、"
             "`atlas-texts-r16-text-corpus`、`atlas-texts-r14-plates`、`atlas-form-round11`、"
             "`atlas-ledger-errata`、`atlas-sameperson-angles`。")
    L.append("> 门禁：**已可定形制**＝①正／侧／背至少两面 ②可量比例参照 ③同代原文依据，三项同时满足。缺一即不入。")
    L.append("")
    L.append("## 0 口径与在册量")
    L.append("")
    L.append(md_table(["项", "值"], [
        ["支系口径", b["cn"]],
        ["所属组", b["group"]],
        ["县／镇", "%s／%s" % (b["county"], b["town"])],
        ["索引 branch_id", "、".join(b["branch_ids"])],
        ["村键", "、".join(b["village_keys"]) if b["village_keys"] else "无（本库无该支村级键）"],
        ["在册净新图", "%d 幅（登记 %d 行）" % (st["images"], st["rows_total"])],
        ["角度（正／侧／背／未注）", "%d／%d／%d／%d" % (st["angle_front"], st["angle_side"], st["angle_back"], st["angle_unmarked"])],
        ["证据等级 A／B／C", "%d／%d／%d" % (st["grade_A"], st["grade_B"], st["grade_C"])],
        ["零块缺口（gaps-priority）", "%d 块%s" % (st["gaps_total"], ("（" + "、".join("%s %d" % (k, v) for k, v in sorted(st["gaps_tiers"].items())) + "）") if st["gaps_tiers"] else "")],
        ["本册部件判定", "confirmed %d／suspected %d／text_only %d／conflict %d／missing %d"
         % (tl["confirmed"], tl["suspected"], tl["text_only"], tl["conflict"], tl["missing"])],
        ["成熟度分／排位", "%d ／ 第 %d 位" % (rank_row["maturity"], rank_row["rank"])],
        ["口径边界", b["scope_note"]],
    ]))
    L.append("")
    L.append("**本支要回答的问题**：" + b["pov"])
    L.append("")

    # 1 confirmed
    L.append("## 1 已可定形制的部件")
    L.append("")
    conf = [g for g in grid if g["branch"] == b["key"] and g["status"] == "confirmed"]
    if not conf:
        L.append("**0 件。** 三条件同时满足的部件在本档六源内不存在；下表把最接近的格摊开，可以看出卡在哪一条。")
        L.append("")
        near = [g for g in grid if g["branch"] == b["key"] and not g["structural"] and g["sub4"] >= 3]
        if near:
            rows = [[g["comp_name"], g["faces"], g["same_era"], g["meas"], "卡第②条（可量比例参照）" if g["meas"] == "—" else "见备注"]
                    for g in near]
            L.append(md_table(["部件", "①已有面", "③同代文本", "②可量", "判定"], rows))
        else:
            L.append("本支没有任何一格握到三项／四项：所有有据部件都只握 1／4 或 2／4。")
        L.append("")
        L.append("> 说明：本库唯一带显式数值的头饰记录（2 丈 4 尺）出自勘误依据链，归属鹤庆松桂／北衙，"
                 "且已从云龙黑布帕撤回（E-01）。它在本档不构成任何一支的②条证据。")
        L.append("")
    else:
        L.append(md_table(["部件", "依据", "结论"], [[g["comp_name"], g["image_note"] + "；" + g["text_note"], "confirmed"] for g in conf]))
        L.append("")

    # 2 suspected
    L.append("## 2 仅单面或仅图无文 → 只能记「疑似」")
    L.append("")
    sus = [g for g in grid if g["branch"] == b["key"] and g["status"] == "suspected"]
    if sus:
        rows = []
        for g in sus:
            rows.append([g["comp_name"], g["image_note"], g["faces"] + ("（另有斜视：" + g["near"] + "）" if g["near"] != "—" else ""),
                         g["text_note"], g["criteria_txt"] + "（四项进度 " + g["sub4_txt"] + "）", g["blockers"]])
        L.append(md_table(["部件", "图像依据", "严格面数", "文本依据", "达成度", "缺项"], rows))
    else:
        L.append("本支无「有图可记、但不够定形制」的格。图像虽有，但没有任何一幅在部件层被标注过——"
                 "这本身是本支最该补的一项（见第 6 节）。")
    L.append("")

    # 3 text only
    L.append("## 3 只有文字、没有图")
    L.append("")
    txt = [g for g in grid if g["branch"] == b["key"] and g["status"] == "text_only"]
    if txt:
        rows = []
        for g in txt:
            rows.append([g["comp_name"], g["text_note"], g["same_era"], g["meas"], "无可归本支的图像"])
        L.append(md_table(["部件", "文本依据", "同代", "可量", "缺什么"], rows))
    else:
        L.append("无。")
    L.append("")

    # 4 conflicts
    L.append("## 4 明确冲突（并列，不择一）")
    L.append("")
    direct = [c for c in CONFLICTS if c["branch"] == b["key"]]
    if direct:
        for c in direct:
            L.append("### %s · %s" % (c["cid"], c["topic"]))
            L.append("")
            L.append("- **说法 A**：" + c["a_side"])
            L.append("  - 出处：" + c["a_src"])
            L.append("  - 状态：" + c["a_state"])
            L.append("- **说法 B**：" + c["b_side"])
            L.append("  - 出处：" + c["b_src"])
            L.append("  - 状态：" + c["b_state"])
            L.append("- **本档处置**：" + c["ruling"])
            L.append("")
    else:
        L.append("本支无本支级的两说冲突。")
        L.append("")
    if b["key"] == "jinhua":
        L.append("### 邻支冲突（不计入本支计数）")
        L.append("")
        L.append("三河／九河的下列两条与本支「黑布包头 vs 层数头巾」同题，但对象是三河，**不得移用**：")
        L.append("")
        for cid in ("C-01", "C-02"):
            c = CONFLICT_BY_ID[cid]
            L.append("- %s %s：A＝%s（%s）；B＝%s（%s）。%s"
                     % (cid, c["topic"], c["a_side"].strip("「」"), c["a_state"],
                        c["b_side"].strip("「」"), c["b_state"], c["ruling"]))
        L.append("")

    # 5 age marriage
    L.append("## 5 年龄与婚况分档")
    L.append("")
    L.append("引 `atlas-texts-r16-text-corpus/age-marriage-matrix.csv`（27 单元）。本支命中的单元如下；"
             "「单侧缺对照」一列写明该档有没有反向档位。")
    L.append("")
    mids = MATRIX_LINKS[b["key"]]
    if mids:
        rows = []
        for mid in mids:
            m = d["matrix"].get(mid)
            if not m:
                continue
            rows.append([mid, m["branch"], m["age_band"], m["marriage"], m["components"],
                         m["era"] + "／" + m["evidence_grade"], m["note"],
                         MATRIX_CAVEAT.get(mid, "—")])
        L.append(md_table(["单元", "支系", "年龄档", "婚况档", "部件", "年代／等级", "单侧缺对照（原文 note）", "本档提示"], rows))
    else:
        L.append("**本支在矩阵里 0 格。** 也就是说：没有任何一条文本给出本支的年龄档或婚况档。")
    L.append("")
    extra = {
        "jinhua": "图像侧唯一的年龄直证是 G01 赵怀珠：三段同期报道写「73 岁」「70 岁」「76 岁」，同一人三个数，"
                  "只能记「老年档有据、年龄值三说」，不能取一个。婚况无任何记录。",
        "zhoucheng": "图像侧有婚后档（G10 实婚新人、G11 具名新人 杨启相／杨全敏），但无一条文本写年龄；"
                     "未婚／少女档、老年档全空。",
        "diannan": "矩阵只有一个「新娘（婚后）」单元，原文自注「仅有婚后侧，缺少女侧对照」，与本支 G08 的正面半身一致："
                   "图与文都只覆盖婚后一侧。",
        "yunlong": "矩阵只有「少女／未婚」一格，原文自注缺成年／已婚／老年对照；G01 式的同人跨年组在本支没有。",
        "xizhou": "年龄有明确门槛（30 岁以上），但婚况列原文写「妇女」通称、未分未婚／已婚；"
                  "且该条与当代图不同代（1940 年代）。",
        "fengyu": "M23 年龄与婚况都写「未注」——这是矩阵里最空的一档，等于本支没有年龄序列。",
        "dengchuan-yousuo": "M25 年龄与婚况都写「未注」，与 32 幅里 28 幅角度未注是同一件事：没有可挂档的观察。",
        "heqing": "矩阵里的三条（M16 鹤庆府总、M17／M18 甸北）都不是松桂六合本支，只能作邻亚支参照。",
        "lanping": "矩阵 0 格；86 幅的图题多为「二月会」「民歌大赛」等场合名，不含年龄与婚况。",
    }
    L.append(extra[b["key"]])
    L.append("")

    # 6 missing
    L.append("## 6 仍缺什么")
    L.append("")
    miss = [g for g in grid if g["branch"] == b["key"] and g["status"] == "missing"]
    angle_missing = []
    if st["angle_side"] == 0:
        angle_missing.append("侧面 0 幅")
    if st["angle_back"] == 0:
        angle_missing.append("背面 0 幅")
    if st["angle_unmarked"] == st["images"]:
        angle_missing.append("全部 %d 幅角度未注" % st["images"])
    rows = []
    rows.append(["角度", "；".join(angle_missing) if angle_missing else "已有正／侧／背三向中的至少两向",
                 "补 90°侧与 180°背；45°侧背不算"])
    rows.append(["比例参照", "全库 0 条可量记录",
                 "任一带尺实拍或馆藏量体（通长／通宽／折宽）；不得由像素反推"])
    rows.append(["部件标注", "本支可归的部件观察只有 %s" % ("、".join(sorted({g["image_note"].split("（")[0] for g in grid if g["branch"] == b["key"] and g["status"] in ("suspected", "conflict") and g["image_note"] != "—"})) or "无"),
                 "对已在册的 %d 幅逐图标部件（不采新图也能做）" % st["images"]])
    rows.append(["同代文本", "同代文本命中的部件 %d 个" % sum(1 for g in grid if g["branch"] == b["key"] and g["same_era"] == "是"),
                 "同代（2010s–2020s）逐部件描述；元／明／清条不能替当代图"])
    rows.append(["场合", "已覆盖：%s" % ("、".join("%s %d" % (k, v) for k, v in sorted(st["occ"].items(), key=lambda x: -x[1])[:6]) if st["occ"] else "无"),
                 "%s" % (("零块缺口 %d 块；优先补 %s" % (st["gaps_total"], "、".join("%s·%s" % (g[0], g[1]) for g in st["gaps_top"][:3])))
                          if st["gaps_top"] else
                          ("零块缺口 0 块。这不是「本支没缺口」，而是缺口表按村键生成、本支窗口内无村键，缺口排不进来："
                           "需先补村键（拍摄地到村委会级），再让缺口表覆盖本支。"))])
    rows.append(["年龄段", "见第 5 节", "至少补出与现有档位相反的一档（未婚／已婚／老年）"])
    L.append(md_table(["缺口类", "现状", "补什么"], rows))
    L.append("")
    if miss:
        L.append("**仍缺部件的格（%d 个）**：%s。" % (len(miss), "、".join(g["comp_name"] for g in miss)))
        L.append("")
    L.append("本册不做：不采集、不绘图、不出绘图任务、不把任何「疑似」升级成「已定」。")
    L.append("")

    # 7 basis index
    L.append("## 7 依据索引")
    L.append("")
    ids = []
    for g in grid:
        if g["branch"] != b["key"]:
            continue
        for s in (g["image_note"], g["text_note"], g["meas"]):
            if s and s != "—":
                for part in s.replace("（", "｜").replace("）", "｜").split("｜"):
                    pass
                ids.append(s)
    seen = []
    for c in CONFLICTS:
        if c["branch"] == b["key"]:
            seen.append(c["cid"] + " " + c["topic"])
    for mid in MATRIX_LINKS[b["key"]]:
        seen.append(mid)
    for line in sorted(set(seen)):
        L.append("- " + line)
    for g in grid:
        if g["branch"] != b["key"] or g["status"] == "missing":
            continue
        L.append("- %s ← %s%s%s" % (g["comp_name"], g["image_note"],
                                    ("；文本 " + g["text_note"]) if g["text_note"] != "—" else "",
                                    ("；数值 " + g["meas"]) if g["meas"] != "—" else ""))
    L.append("")
    return "\n".join(L)


STATUS_ORDER = ["confirmed", "suspected", "text_only", "conflict", "missing"]
STATUS_CN = {"confirmed": "已可定", "suspected": "疑似", "text_only": "仅文字",
             "conflict": "冲突", "missing": "缺"}

CSS = """
:root{--ink:#1c1c1c;--mut:#666;--line:#d8d4cc;--bg:#fbfaf7;--card:#fff;
--c-confirmed:#0a7f3f;--c-suspected:#b57600;--c-text:#1d5fa8;--c-conflict:#a3231f;--c-missing:#7a7a7a}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
padding:0 0 64px}
.wrap{max-width:1180px;margin:0 auto;padding:0 20px}
header.top{padding:28px 0 12px;border-bottom:1px solid var(--line);margin-bottom:0}
h1{font-size:26px;margin:0 0 6px;letter-spacing:.5px}
h2{font-size:19px;margin:34px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:15px;margin:22px 0 8px}
p{margin:8px 0}
.sub{color:var(--mut);font-size:13px}
.gate{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--ink);
padding:14px 16px;margin:16px 0;font-size:14px}
.gate b{font-weight:600}
nav{position:sticky;top:0;background:rgba(251,250,247,.96);backdrop-filter:blur(6px);
border-bottom:1px solid var(--line);z-index:5;padding:8px 0}
nav .wrap{display:flex;flex-wrap:wrap;gap:6px}
nav a{font-size:12px;color:#333;text-decoration:none;border:1px solid var(--line);
border-radius:999px;padding:3px 10px;background:#fff;white-space:nowrap}
nav a:hover{background:#f0ede6}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:14px 0}
.stat{background:var(--card);border:1px solid var(--line);padding:10px 12px;border-radius:4px}
.stat .k{font-size:12px;color:var(--mut);display:block;margin-bottom:2px}
.stat .v{font-size:22px;font-weight:600;line-height:1.2}
.tablewrap{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:10px 0}
table{border-collapse:collapse;width:100%;background:var(--card);font-size:13px}
th,td{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left;word-break:break-word}
th{background:#f4f1ea;font-weight:600;white-space:nowrap}
td.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.badge{display:inline-block;font-size:11px;line-height:1.4;padding:1px 7px;border-radius:3px;
color:#fff;white-space:nowrap}
.b-confirmed{background:var(--c-confirmed)}.b-suspected{background:var(--c-suspected)}
.b-text_only{background:var(--c-text)}.b-conflict{background:var(--c-conflict)}
.b-missing{background:var(--c-missing)}
.branch{border-top:1px solid var(--line);padding-top:6px;margin-top:34px}
.bhead{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px}
.bhead .cn{font-size:20px;font-weight:600}
.bhead .rank{font-size:12px;color:var(--mut)}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
.chip{font-size:12px;border:1px solid var(--line);background:#fff;border-radius:3px;padding:2px 8px}
.chip b{font-variant-numeric:tabular-nums}
.bar{display:flex;height:14px;border:1px solid var(--line);background:#fff;margin:8px 0 4px;border-radius:2px;overflow:hidden}
.bar span{display:block;height:100%}
.bar .s0{background:var(--c-confirmed)}.bar .s1{background:var(--c-suspected)}
.bar .s2{background:var(--c-text)}.bar .s3{background:var(--c-conflict)}.bar .s4{background:var(--c-missing)}
.filter{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0}
.filter button{font:inherit;font-size:12px;border:1px solid var(--line);background:#fff;color:#333;
border-radius:3px;padding:4px 10px;cursor:pointer}
.filter button[aria-pressed=true]{background:#1c1c1c;color:#fff;border-color:#1c1c1c}
details{background:var(--card);border:1px solid var(--line);border-radius:4px;margin:8px 0;padding:0 12px}
details[open]{padding-bottom:10px}
summary{cursor:pointer;padding:9px 0;font-weight:600;font-size:14px;list-style-position:outside}
summary .cid{font-weight:400;color:var(--mut);font-size:12px;margin-left:8px}
.side{margin:8px 0 4px;padding-left:10px;border-left:3px solid var(--line)}
.side.a{border-left-color:#1d5fa8}.side.b{border-left-color:#a3231f}
.side .lab{font-size:12px;color:var(--mut)}
.side .txt{margin:2px 0}
.side .src{font-size:12px;color:#444}
.side .state{font-size:12px;color:var(--mut)}
.ruling{background:#f4f1ea;padding:8px 10px;font-size:13px;margin-top:8px;border-radius:3px}
ul.tight{margin:6px 0;padding-left:22px}
ul.tight li{margin:3px 0}
footer{margin-top:44px;border-top:1px solid var(--line);padding-top:14px;color:var(--mut);font-size:12px}
@media (max-width:600px){
h1{font-size:22px}h2{font-size:17px}
body{font-size:14px}
.wrap{padding:0 14px}
.stat .v{font-size:19px}
table{font-size:12px}
th,td{padding:5px 6px}
}
"""

JS = """
(function(){
  var rows=[].slice.call(document.querySelectorAll('.comp-row'));
  var btns=[].slice.call(document.querySelectorAll('.filter button'));
  function apply(st){
    var shown=0;
    rows.forEach(function(r){
      var on = (st==='all') || r.getAttribute('data-status')===st;
      r.style.display = on ? '' : 'none';
      if(on) shown++;
    });
    btns.forEach(function(b){ b.setAttribute('aria-pressed', b.getAttribute('data-filter')===st ? 'true':'false'); });
    var out=document.querySelector('#filter-count');
    if(out) out.textContent = shown + ' / ' + rows.length + ' 行';
  }
  btns.forEach(function(b){ b.addEventListener('click', function(){ apply(b.getAttribute('data-filter')); }); });
  apply('all');
})();
"""


def status_badge(s):
    return "<span class='badge b-%s'>%s</span>" % (s, STATUS_CN[s])


def build_html(d, grid, rows):
    totals = {s: sum(1 for g in grid if g["status"] == s) for s in STATUS_ORDER}
    parts = []
    parts.append("<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>")
    parts.append("<meta name='viewport' content='width=device-width,initial-scale=1'>")
    parts.append("<title>九支系形制档案 · atlas-branch-dossiers</title>")
    parts.append("<style>" + CSS + "</style></head><body>")
    parts.append("<header class='top'><div class='wrap'>")
    parts.append("<h1>九支系形制档案</h1>")
    parts.append("<div class='sub'>2026-12-25 · 只编档，不采集、不绘图、不给绘图任务 · 数据源只读六项</div>")
    parts.append("<div class='gate'><b>可定形制的唯一门禁</b>：①正／侧／背至少两面　②可量比例参照　"
                 "③同代原文依据。<b>三项同时满足才写「已可定」</b>；缺一即降为疑似、仅文字或缺。"
                 "冲突一律并列双方，不择一。</div>")
    parts.append("<div class='stats'>")
    stat = lambda k, v: parts.append("<div class='stat'><span class='k'>%s</span><span class='v'>%s</span></div>" % (k, v))
    stat("支系", "9")
    stat("部件 × 支系（含结构行）", "%d" % len(grid))
    stat("已可定形制", "%d" % totals["confirmed"])
    stat("疑似", "%d" % totals["suspected"])
    stat("仅文字", "%d" % totals["text_only"])
    stat("冲突", "%d" % totals["conflict"])
    stat("缺", "%d" % totals["missing"])
    parts.append("</div></div></header>")

    # nav
    parts.append("<nav><div class='wrap'>")
    parts.append("<a href='#summary'>汇总与排行</a>")
    for b in BRANCHES:
        parts.append("<a href='#branch-%s'>%s</a>" % (b["key"], html.escape(b["short"])))
    parts.append("<a href='#sources'>依据索引</a>")
    parts.append("</div></nav>")

    # summary
    parts.append("<div class='wrap'>")
    parts.append("<h2 id='summary'>汇总与克制的前提</h2>")
    parts.append("<p>九支系在册净新图 %d 幅，其中正面 %d、侧面 %d、背面 %d、未注 %d。"
                 "部件层可用的证据只有三类：round11 的县级部件观察（dali-yunnan／剑川／鹤庆／洱源／云龙／兰坪 六个池）、"
                 "sameperson 的同人组（G01–G11）、以及文本逐部件条（TX16-27／28／29 等）。"
                 "三者都不足以单独凑满门禁，所以 confirmed 全库为 0——这不是数据缺，而是三条件本就不允许用两项冒充三项。</p>"
                 % (sum(r["images"] for r in rows), sum(r["angle_front"] for r in rows),
                    sum(r["angle_side"] for r in rows), sum(r["angle_back"] for r in rows),
                    sum(r["angle_unmarked"] for r in rows)))
    parts.append("<div class='tablewrap'><table><thead><tr>"
                 "<th>排位</th><th>支系</th><th>图</th><th>正／侧／背</th><th>A级</th>"
                 "<th>已可定</th><th>疑似</th><th>仅文字</th><th>冲突</th><th>缺</th>"
                 "<th>成熟度分</th><th>最接近的状态</th></tr></thead><tbody>")
    for r in rows:
        parts.append("<tr><td class='num'>%d</td><td><a href='#branch-%s'>%s</a></td><td class='num'>%d</td>"
                     "<td class='num'>%d／%d／%d</td><td class='num'>%d</td>"
                     "<td class='num'>%d</td><td class='num'>%d</td><td class='num'>%d</td>"
                     "<td class='num'>%d</td><td class='num'>%d</td><td class='num'>%d</td>"
                     "<td class='sub'>%s</td></tr>"
                     % (r["rank"], r["branch_id"], html.escape(r["branch_cn"]), r["images"],
                        r["angle_front"], r["angle_side"], r["angle_back"], r["grade_A"],
                        r["confirmed"], r["suspected"], r["text_only"], r["conflict"],
                        r["missing"], r["maturity"], html.escape(r["nearest_note"])))
    parts.append("</tbody></table></div>")
    parts.append("<p class='sub'>成熟度分＝3×握三项／四项的部件＋1×握两项／四项的部件＋2×仅文字＋2×冲突，"
                 "加角度结构分（正≥10 +1、侧≥5 +2、背≥3 +3）与 A 级分（A≥20 +2、A≥5 +1）。"
                 "它是「离可定形制有多近」的排序尺，不是形制可信度。</p>")

    # filter
    parts.append("<h3>按状态筛部件行</h3><div class='filter'>")
    for s in ["all"] + STATUS_ORDER:
        lab = "全部" if s == "all" else STATUS_CN[s]
        parts.append("<button type='button' data-filter='%s' aria-pressed='false'>%s</button>" % (s, lab))
    parts.append("<span class='chip' id='filter-count'>%d / %d 行</span></div>" % (len(grid), len(grid)))

    # branch sections
    for b in BRANCHES:
        st = branch_stats(b, d)
        tl = branch_tally(grid, b["key"])
        rr = [r for r in rows if r["branch_id"] == b["key"]][0]
        parts.append("<section class='branch-section' id='branch-%s'>" % b["key"])
        parts.append("<div class='branch'><div class='bhead'><span class='cn'>%s</span>"
                     "<span class='rank'>第 %d 位 · 成熟度 %d · %s · %s</span></div>"
                     % (html.escape(b["cn"]), rr["rank"], rr["maturity"],
                        html.escape(b["group"]), html.escape(b["county"])))
        parts.append("<p class='sub'>%s</p>" % html.escape(b["scope_note"]))
        parts.append("<p>%s</p>" % html.escape(b["pov"]))
        parts.append("<div class='chips'>")
        for k, v in [("图", st["images"]), ("正", st["angle_front"]), ("侧", st["angle_side"]),
                     ("背", st["angle_back"]), ("未注", st["angle_unmarked"]), ("A", st["grade_A"]),
                     ("缺口块", st["gaps_total"]), ("已可定", tl["confirmed"]),
                     ("疑似", tl["suspected"]), ("仅文字", tl["text_only"]),
                     ("冲突", tl["conflict"]), ("缺", tl["missing"])]:
            parts.append("<span class='chip'>%s <b>%d</b></span>" % (k, v))
        parts.append("</div>")
        # stacked bar over the 11 parts
        parts.append("<div class='bar'>")
        for i, s in enumerate(STATUS_ORDER):
            n = tl[s]
            if n:
                parts.append("<span class='s%d' style='width:%.2f%%' title='%s %d'></span>"
                             % (i, 100.0 * n / 11.0, STATUS_CN[s], n))
        parts.append("</div><div class='sub'>11 个部件按状态占比（结构行另计）</div>")

        # component table (12 rows incl structural)
        parts.append("<h3>部件 × 状态</h3>")
        parts.append("<div class='tablewrap'><table><thead><tr><th>部件</th><th>状态</th><th>达成度</th>"
                     "<th>面（严格）</th><th>图像依据</th><th>文本依据</th><th>数值</th><th>卡在哪</th></tr></thead><tbody>")
        for g in [x for x in grid if x["branch"] == b["key"]]:
            cls = "comp-row"
            parts.append("<tr class='%s' data-branch='%s' data-status='%s'>"
                         "<td>%s%s</td><td>%s</td><td class='num'>%s</td><td>%s</td>"
                         "<td>%s</td><td>%s</td><td>%s</td><td class='sub'>%s</td></tr>"
                         % (cls, b["key"], g["status"],
                            html.escape(g["comp_name"]),
                            "<br><span class='sub'>结构行</span>" if g["structural"] else "",
                            status_badge(g["status"]), g["criteria_txt"] + "<br><span class='sub'>" + g["sub4_txt"] + "</span>", html.escape(g["faces"]),
                            html.escape(g["image_note"]), html.escape(g["text_note"]),
                            html.escape(g["meas"]), html.escape(g["blockers"])))
        parts.append("</tbody></table></div>")

        # conflicts
        direct = [c for c in CONFLICTS if c["branch"] == b["key"]]
        if direct:
            parts.append("<h3>明确冲突（并列）</h3>")
            for c in direct:
                parts.append("<details class='conflict-item'><summary>%s<span class='cid'>%s · %s</span></summary>"
                             % (html.escape(c["topic"]), c["cid"], html.escape(COMP_NAME.get(c["comp"], ""))))
                parts.append("<div class='side a'><div class='lab'>说法 A</div><div class='txt'>%s</div>"
                             "<div class='src'>%s</div><div class='state'>%s</div></div>"
                             % (html.escape(c["a_side"]), html.escape(c["a_src"]), html.escape(c["a_state"])))
                parts.append("<div class='side b'><div class='lab'>说法 B</div><div class='txt'>%s</div>"
                             "<div class='src'>%s</div><div class='state'>%s</div></div>"
                             % (html.escape(c["b_side"]), html.escape(c["b_src"]), html.escape(c["b_state"])))
                parts.append("<div class='ruling'>处置：%s</div></details>" % html.escape(c["ruling"]))
        if b["key"] == "jinhua":
            parts.append("<h3>邻支冲突（不计入本支）</h3>")
            for cid in ("C-01", "C-02"):
                c = CONFLICT_BY_ID[cid]
                parts.append("<details class='conflict-item'><summary>%s<span class='cid'>%s · 三河／九河</span></summary>"
                             % (html.escape(c["topic"]), cid))
                parts.append("<div class='side a'><div class='lab'>说法 A</div><div class='txt'>%s</div>"
                             "<div class='src'>%s</div><div class='state'>%s</div></div>"
                             % (html.escape(c["a_side"]), html.escape(c["a_src"]), html.escape(c["a_state"])))
                parts.append("<div class='side b'><div class='lab'>说法 B</div><div class='txt'>%s</div>"
                             "<div class='src'>%s</div><div class='state'>%s</div></div>"
                             % (html.escape(c["b_side"]), html.escape(c["b_src"]), html.escape(c["b_state"])))
                parts.append("<div class='ruling'>处置：%s</div></details>" % html.escape(c["ruling"]))

        # age marriage
        parts.append("<h3>年龄与婚况</h3>")
        mids = MATRIX_LINKS[b["key"]]
        if mids:
            parts.append("<div class='tablewrap'><table><thead><tr><th>单元</th><th>支系</th><th>年龄</th>"
                         "<th>婚况</th><th>年代／等级</th><th>单侧缺对照</th><th>本档提示</th></tr></thead><tbody>")
            for mid in mids:
                m = d["matrix"].get(mid)
                if not m:
                    continue
                parts.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s／%s</td>"
                             "<td class='sub'>%s</td><td class='sub'>%s</td></tr>"
                             % (mid, html.escape(m["branch"]), html.escape(m["age_band"]),
                                html.escape(m["marriage"]), html.escape(m["era"]),
                                m["evidence_grade"], html.escape(m["note"]),
                                html.escape(MATRIX_CAVEAT.get(mid, "—"))))
            parts.append("</tbody></table></div>")
        else:
            parts.append("<p class='sub'>本支在 age-marriage-matrix 中 0 格。</p>")

        # missing
        miss = [g for g in grid if g["branch"] == b["key"] and g["status"] == "missing" and not g["structural"]]
        parts.append("<h3>仍缺什么</h3><ul class='tight'>")
        parts.append("<li>角度：正 %d／侧 %d／背 %d／未注 %d%s</li>"
                     % (st["angle_front"], st["angle_side"], st["angle_back"], st["angle_unmarked"],
                        "（缺侧与背）" if st["angle_side"] == 0 and st["angle_back"] == 0 else ""))
        parts.append("<li>比例参照：0 条可量记录；不得由像素反推</li>")
        parts.append("<li>同代文本命中部件：%d 个</li>"
                     % sum(1 for g in grid if g["branch"] == b["key"] and g["same_era"] == "是"))
        parts.append("<li>缺口块：%d（%s）</li>"
                     % (st["gaps_total"], "、".join("%s %d" % (k, v) for k, v in sorted(st["gaps_tiers"].items())) or "无村键"))
        if miss:
            parts.append("<li>仍缺部件的格：%s</li>" % html.escape("、".join(g["comp_name"] for g in miss)))
        parts.append("</ul>")
        parts.append("</div></section>")

    # sources
    parts.append("<h2 id='sources'>依据索引（六源）</h2>")
    parts.append("<ul class='tight'>")
    for k, p in SRC.items():
        parts.append("<li><code>%s</code> ← %s</li>" % (html.escape(k), html.escape(os.path.relpath(p, WS))))
    parts.append("</ul>")
    parts.append("<p class='sub'>报告为构建脚本内联样式与数据的单文件，无图片、无外链、无脚本依赖外部资源；"
                 "1280 与 390 断网双视口验收见 docs/atlas-branch-dossiers/verification.md。</p>")
    parts.append("<footer>atlas-branch-dossiers · build_report.py 生成 · 不采集／不绘图／不给绘图任务</footer>")
    parts.append("</div>")
    parts.append("<script>" + JS + "</script></body></html>")
    return "".join(parts)


def write_readme(d, grid, rows):
    totals = {s: sum(1 for g in grid if g["status"] == s) for s in STATUS_ORDER}
    parts_totals = {s: sum(1 for g in grid if g["status"] == s and not g["structural"]) for s in STATUS_ORDER}
    imgs = sum(r["images"] for r in rows)
    L = []
    L.append("# atlas-branch-dossiers · 九支系形制档案")
    L.append("")
    L.append("2026-12-25 · 这一层不是采集、不是绘图，是**把已有证据按支系编成能直接支撑（或不能支撑）形制的档案**。")
    L.append("")
    L.append("## 〇 一句话结论")
    L.append("")
    L.append("- 九支系在册净新图 **%d 幅**，网格 **%d 格**＝11 个可穿戴部件 × 9 支系（99 格）＋ 1 个结构行 × 9 支系（9 格）。"
             "99 个部件格：**已可定形制 0**、疑似 %d、仅文字 %d、冲突 %d、缺 %d；9 个结构行另有冲突 %d、缺 %d。"
             % (imgs, len(grid), parts_totals["suspected"], parts_totals["text_only"], parts_totals["conflict"],
                parts_totals["missing"], totals["conflict"] - parts_totals["conflict"],
                totals["missing"] - parts_totals["missing"]))
    L.append("- **0 不是没做事，是三条件本就不允许用两项冒充三项**：全库没有任何一条可量比例参照（唯一带数值的"
             "「2 丈 4 尺」已从云龙撤回、判归鹤庆松桂，且无图），所以所有「图＋同代文」齐全的格都卡在第②条。")
    L.append("- 最接近可定形制的是 **云龙、甸南、周城**：三支最好的格都恰好握四项中的两项，"
             "云龙与甸南握「面≥1＋同代文」、缺「面≥2＋可量」，周城握「面≥1＋面≥2」、缺「同代文＋可量」。")
    L.append("- 冲突台账 7 条（5 条本支级 ＋ 2 条三河／九河邻支级）全部并列双方与出处，没有一条被择一；"
             "其中本支级的 5 条正好对应 5 个部件格的 conflict 状态，邻支 2 条只在金华册列出、不进计数。")
    L.append("")
    L.append("## 一 门禁（唯一判据）")
    L.append("")
    L.append("| 条件 | 含义 | 本库现状 |")
    L.append("| --- | --- | --- |")
    L.append("| ① 正／侧／背至少两面 | 严格 90°侧、180°背；45°侧背不算 | 九支系正 %d／侧 %d／背 %d；%d 幅角度未注 |"
             % (sum(r["angle_front"] for r in rows), sum(r["angle_side"] for r in rows),
                sum(r["angle_back"] for r in rows), sum(r["angle_unmarked"] for r in rows)))
    L.append("| ② 可量比例参照 | 显式数值（通长／通宽／折宽），不由像素反推 | **0 条**（round11 明示不做像素—厘米换算；唯一数值已撤回） |")
    L.append("| ③ 同代原文依据 | 与图同代的逐部件文字 | 只有 TX16-27／28／29 等少数当代条；元／明／清条不能替当代图 |")
    L.append("")
    L.append("三项缺一即降级：有图即「疑似」；无图有文即「仅文字」；两说对立即「冲突」；皆无即「缺」。")
    L.append("")
    L.append("## 二 九支系口径")
    L.append("")
    L.append("| # | 支系 | 县／镇 | 组 | 索引 branch_id | 在册图 | 本册判定 c／s／t／x／m |")
    L.append("| --- | --- | --- | --- | --- | --- | --- |")
    for r in sorted(rows, key=lambda x: x["rank"]):
        b = BRANCH_BY_KEY[r["branch_id"]]
        L.append("| %d | %s | %s／%s | %s | %s | %d | %d／%d／%d／%d／%d |"
                 % (r["rank"], r["branch_cn"], b["county"], b["town"], b["group"],
                    "、".join(b["branch_ids"]), r["images"], r["confirmed"], r["suspected"],
                    r["text_only"], r["conflict"], r["missing"]))
    L.append("")
    L.append("合册口径写在各册第 0 节。两点必须记住：**①合册只是同一行政支的工作单位，不等于同形**"
             "（云龙已由勘误判关坪小包头与黑布帕非同型）；**②展陈地不等于产地**（周城的 12 组正／背图村籍未注，不进周城形制）。")
    L.append("")
    L.append("## 三 文件")
    L.append("")
    L.append("| 文件 | 说明 |")
    L.append("| --- | --- |")
    L.append("| `branch-jinhua.md` … `branch-lanping.md`（9 册） | 每册固定六栏：①已可定 ②疑似 ③仅文字 ④冲突（并列） ⑤年龄婚况 ⑥仍缺什么；附依据索引 |")
    L.append("| `branch-components.csv` | 108 行＝9 支系 × 12 组件；字段含 status（confirmed／suspected／text_only／conflict／missing）、达成度、严格面、图像／文本／数值依据、冲突 ID、阻塞项 |")
    L.append("| `branch-summary.csv` | 九支系成熟度排行：图量、角度结构、等级、五类计数、四项进度 3／4 与 2／4 的格数、缺口块、成熟度分、还差什么 |")
    L.append("| `build_report.py` | 唯一构建脚本：读六源 → 判状态 → 写 CSV／9 册／README／verification／离线报告；`--check` 只跑断言 |")
    L.append("| `verification.md` | 1280／390 断网双视口验收与数据一致性记录 |")
    L.append("| `verify_offline.js` | 断网双视口断言脚本（9 节／108 行／9 冲突块／五次筛选／无外链无图无横向溢出） |")
    L.append("| `inject_verify.py` | 给 `verify_offline.js` 注入绝对路径的小工具（ego-browser 的 nodejs 进程 cwd 为空） |")
    L.append("| `offline-qa.json` | 验收回执（同份内容另存 `build/atlas-branch-dossiers/offline-qa.json`） |")
    L.append("| `build/atlas-branch-dossiers/report.html` | 单文件离线报告（`build/` 被 git 忽略）；可点开逐支系看 |")
    L.append("")
    L.append("## 四 读数")
    L.append("")
    L.append("### 4.1 部件判定分布（99 个可穿戴部件格）")
    L.append("")
    L.append("| 状态 | 格数 | 含义 |")
    L.append("| --- | --- | --- |")
    for s in STATUS_ORDER:
        L.append("| %s | %d | %s |" % (s, parts_totals[s],
                 {"confirmed": "三条件齐", "suspected": "有图但不齐", "text_only": "有文无图",
                  "conflict": "两说对立", "missing": "图、文、量皆无"}[s]))
    L.append("")
    L.append("### 4.2 成熟度排行")
    L.append("")
    L.append("| 排位 | 支系 | 图 | 正／侧／背 | A | 3／4 格 | 冲突 | 成熟度 | 还差什么 |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        L.append("| %d | %s | %d | %d／%d／%d | %d | %d | %d | %d | %s |"
                 % (r["rank"], r["branch_cn"], r["images"], r["angle_front"], r["angle_side"],
                    r["angle_back"], r["grade_A"], r["sub3"], r["conflict"],
                    r["maturity"], r["nearest_note"]))
    L.append("")
    L.append("成熟度分是「离可定形制有多近」的排序尺，不是形制可信度：3×（握 3／4 项的格）＋1×（握 2／4 项的格）＋2×仅文字＋2×冲突，"
             "加角度结构分（正≥10 ＋1、侧≥5 ＋2、背≥3 ＋3）与 A 级分（A≥20 ＋2、A≥5 ＋1）。")
    L.append("")
    L.append("### 4.3 三支最接近「可定形制」，各握两项、各缺两项")
    L.append("")
    L.append("把四项拆开看（面≥1、面≥2、同代文、可量），没有一格握到三项；三支最好的格都恰好握两项，"
             "差别在于握的是哪两项：")
    L.append("")
    L.append("1. **云龙** —— 握「面≥1＋同代文」（领襟、袖各 2／4）。缺**面≥2**与**可量**。"
             "侧面 3 幅在册但未标注；补一次标注＋一次带尺实量，领／袖即可到 4／4。"
             "同时头饰、银饰、支系边界三处冲突已由勘误标出，旧值（2 丈 4 尺、露顶标婚否、银双尖簪）不得回填。")
    L.append("2. **甸南** —— 握「面≥1＋同代文」（头饰、领襟、首饰各 2／4）。缺**面≥2**与**可量**。"
             "侧面 21 幅在册亦未标注；围腰、裤、鞋有文无图；新娘档只有婚后一侧，缺少女对照。"
             "这一支的核心工作只是「在图库里补标注」，不必采新图。")
    L.append("3. **周城** —— 握「面≥1＋面≥2」（头饰冠、上衣、背面结构各 2／4，正＋背）。缺**同代文**与**可量**。"
             "这是全库唯一稳定两面结构，却零文本；展陈 12 套村籍未注不能并入。"
             "补一条周城本村的逐部件当代描述＋一次量体即可。")
    L.append("")
    L.append("## 五 冲突台账")
    L.append("")
    L.append("| ID | 支系 | 部件 | 议题 | 两方状态 |")
    L.append("| --- | --- | --- | --- | --- |")
    for c in CONFLICTS:
        L.append("| %s | %s | %s | %s | %s ／ %s |"
                 % (c["cid"], c["branch"] or "（邻支三河／九河，不计入）", COMP_NAME.get(c["comp"], ""),
                    c["topic"], c["a_state"], c["b_state"]))
    L.append("")
    L.append("非形制冲突 `%s`（巡展数量口径 8 条）仍留在 `atlas-ledger-errata/conflicts.csv`，**不进本档计数**："
             "它们是数字口径，不是形制参数。" % "、".join(QUANTITY_CONFLICTS))
    L.append("")
    L.append("## 六 复现与验收")
    L.append("")
    L.append("```sh")
    L.append("cd /Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot")
    L.append("/usr/bin/python3 docs/atlas-branch-dossiers/build_report.py --check   # 只跑断言")
    L.append("/usr/bin/python3 docs/atlas-branch-dossiers/build_report.py           # 写 CSV／9 册／HTML")
    L.append("# 断网双视口：用 inject_verify.py 生成常量前缀，再管道进 verify_offline.js")
    L.append("/usr/bin/python3 docs/atlas-branch-dossiers/inject_verify.py \\")
    L.append("  | cat - docs/atlas-branch-dossiers/verify_offline.js | ego-browser nodejs")
    L.append("```")
    L.append("")
    L.append("## 七 边界")
    L.append("")
    L.append("- **不采集**：六源只读，不联网、不新增一图。")
    L.append("- **不绘图、不给绘图任务**：本目录没有图，也没有任何「开画」指令；按项目既定顺序，形制未定前不开画。")
    L.append("- **不升级**：疑似不写成已定，单面不写成两面，斜视不写成侧面，跨代文不写成同代文。")
    L.append("- **不择一**：冲突一律并列双方与出处，含已可核与仍待核的差别。")
    L.append("- 本档不处理族属识别、人像识读、可发布图、绝对尺寸换算；年龄与婚况只照 matrix 原档位，不外推。")
    L.append("")
    L.append("## 八 与相邻产物的关系")
    L.append("")
    L.append("- 上游：`docs/atlas-form-round11`（部件观察）、`docs/atlas-branch-history*`（史料）、"
             "`atlas-sameperson-angles`（同人多角度）、`atlas-ledger-errata`（勘误与冲突）。")
    L.append("- 本档只重排、不改写：上表任何一条与上游冲突时，以上游原文为准并在本档登记。")
    L.append("- `atlas-texts-r14-plates` 的 17 幅图版本档 0 幅可归九支系（最高只到「大理附近」与省级），"
             "故 plates 只在依据索引中出现，不支撑任何一格。")
    L.append("")
    return "\n".join(L)


def write_verification(d, grid, rows, html_path):
    import hashlib
    size = os.path.getsize(html_path)
    with open(html_path, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    qa_path = os.path.join(BUILD, "offline-qa.json")
    qa = None
    if os.path.exists(qa_path):
        qa = read_json(qa_path)
    L = []
    L.append("# 验收记录 · 九支系形制档案")
    L.append("")
    L.append("验收对象：`build/atlas-branch-dossiers/report.html`（单文件离线报告，无图片、无外链）。")
    L.append("验收方式：ego-browser CDP，`Network.emulateNetworkConditions {offline:true}` ＋ `setCacheDisabled`，"
             "页面复制到 `build/atlas-branch-dossiers/offline-*` 空目录副本后加载（验完即删），在 **1280×900** 与 **390×900** 两个视口各跑一遍。")
    L.append("回执：`build/atlas-branch-dossiers/offline-qa.json`。")
    L.append("")
    L.append("## 一 结论")
    L.append("")
    if qa:
        L.append("**%s**（passed = %s；failedReasons = %d 条）"
                 % ("通过" if qa.get("passed") else "未通过", str(qa.get("passed")).lower(),
                    len(qa.get("failedReasons") or [])))
    else:
        L.append("**未运行**：离线回执尚不存在。先跑 `verify_offline.js` 再重跑本脚本，本节会自动填数。")
    L.append("")
    L.append("| 断言 | 期望 |")
    L.append("| --- | --- |")
    L.append("| `navigator.onLine` | false |")
    L.append("| 外部资源请求 | 0 |")
    L.append("| 非 `#` 外链 | 0 |")
    L.append("| 页面图片 | 0（本报告不内嵌任何图） |")
    L.append("| 支系分节 `.branch-section` | 9 |")
    L.append("| 部件行 `.comp-row` | %d |" % len(grid))
    L.append("| 冲突块 `.conflict-item` | %d |" % len(CONFLICTS))
    L.append("| 横向溢出（1280／390） | 无（scrollWidth ≤ viewport） |")
    L.append("| 状态筛选：已可定 | 0 行 |")
    L.append("| 状态筛选：疑似 | %d 行 |" % sum(1 for g in grid if g["status"] == "suspected"))
    L.append("| 状态筛选：全部 | %d 行 |" % len(grid))
    L.append("| 筛选按钮 aria-pressed | 每次恰好 1 个为 true |")
    L.append("| 计数胶囊 #filter-count | 与可见行数一致（`n / %d 行`） |" % len(grid))
    L.append("")
    L.append("报告本体：`%s` 字节，SHA-256 `%s`。" % ("{:,}".format(size), sha))
    L.append("")
    L.append("## 二 双视口版面实测")
    L.append("")
    if qa and qa.get("checks") and "statItems" in (qa["checks"][0] or {}):
        for c in qa["checks"]:
            L.append("- **%d×900**：统计块 %d 项排成 %d 行、导航 %d 行；%d 张表在表内横向滚动（页面 scrollWidth %d ＝ 视口 %d）；"
                     "冲突块默认收起（open %d 个）；占位溢出元素 %d 个。"
                     % (c.get("viewport"), c.get("statItems", 0), c.get("statsRows", 0), c.get("navRows", 0),
                        c.get("scrollingTables", 0), c.get("docWidth", 0), c.get("viewport", 0), c.get("openDetails", 0),
                        len(c.get("overflowNodes") or [])))
        L.append("- 版面数据取自同一次断网会话的实测，不做目测估计；`overflowNodes` 非空即判失败。")
        L.append("- 表格在窄屏靠 `.tablewrap` 的 `overflow-x:auto` 内部滚动，页面本身不横向溢出——"
                 "这是本档的取舍：8 列部件表在 390 宽度下不牺牲列。")
    else:
        L.append("- 未运行离线验收，本节无实测数据。")
    L.append("- 断网：无任何 `http(s)://` 请求；样式与脚本内联；无图片、无字体文件。")
    L.append("")
    L.append("## 三 数据一致性（构建期断言，`--check` 每次复验）")
    L.append("")
    L.append("- 网格行数 ＝ 9 × 12 ＝ %d，其中结构行 C12 共 9 行，可穿戴部件格 %d。"
             % (len(grid), len(grid) - 9))
    L.append("- 五类状态计数之和 ＝ %d（confirmed %d／suspected %d／text_only %d／conflict %d／missing %d）。"
             % (len(grid), sum(1 for g in grid if g["status"] == "confirmed"),
                sum(1 for g in grid if g["status"] == "suspected"),
                sum(1 for g in grid if g["status"] == "text_only"),
                sum(1 for g in grid if g["status"] == "conflict"),
                sum(1 for g in grid if g["status"] == "missing")))
    L.append("- confirmed ＝ 0：门禁②在六源内无一条可用记录（唯一数值 2 丈 4 尺已撤回且无图）。")
    L.append("- 每条 CELLS 里引用的 TX16／M／E 编号都能在对应六源中找到；找不到即构建失败。")
    L.append("- 每条 direct 冲突的部件格都带同一 conflict_id，反之亦然。")
    L.append("")
    L.append("## 四 已知偏差（写下来，不含糊）")
    L.append("")
    L.append("1. **部件层证据只有三个来源**：round11 县级池、sameperson 同人组、文本逐部件条。"
             "其余图（喜洲 32、邓川 32、周城 77 的大部分）虽然角度与等级都好，但没有逐图部件标注，"
             "本档不据角度数推部件，一律记「缺」——这是口径，不是遗漏。")
    L.append("2. **round11 池是县级，不是支系级**。剑川（金华＋三河＋沙溪）、鹤庆（甸南＋甸北＋松桂）、"
             "洱源（凤羽＋邓川＋西山）三县无法拆到支系，本档只在云龙、兰坪两个单支县使用该池。")
    L.append("3. **sameperson 的展陈组不是产地**：G09（张孝雷 12 组正／背）展示地在周城，村籍未注，不并入周城。")
    L.append("4. **历史文本与当代图不同代**：元／明／清条（TX16-01／03／06 等）只登记不互证；"
             "鹤庆的三尖布帽（明）与黑布尖尖头（2011）按两代两形分列。")
    L.append("5. **年龄／婚况档位极度单侧**：九支系只有甸南（新娘·婚后）、云龙（少女·未婚）、喜洲（30+）、"
             "凤羽／邓川（未注）与鹤庆（邻亚支）入矩阵，没有一支有正反两档。")
    L.append("6. **plates 0 幅可归**：17 幅最高只到「大理附近」或省级，故不支撑任何格。")
    L.append("")
    L.append("## 五 复验命令")
    L.append("")
    L.append("```sh")
    L.append("cd /Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot")
    L.append("/usr/bin/python3 docs/atlas-branch-dossiers/build_report.py --check")
    L.append("/usr/bin/python3 docs/atlas-branch-dossiers/build_report.py")
    L.append("# 断网双视口：用 inject_verify.py 生成常量前缀，再管道进 verify_offline.js")
    L.append("/usr/bin/python3 docs/atlas-branch-dossiers/inject_verify.py \\")
    L.append("  | cat - docs/atlas-branch-dossiers/verify_offline.js | ego-browser nodejs")
    L.append("/usr/bin/python3 docs/atlas-branch-dossiers/build_report.py   # 让本节读入 offline-qa.json")
    L.append("```")
    L.append("")
    return "\n".join(L)


def check(d, grid, rows):
    problems = []
    if len(grid) != 108:
        problems.append("grid rows %d != 108" % len(grid))
    # every CELLS key valid
    for (bk, cid) in CELLS:
        if bk not in BRANCH_BY_KEY:
            problems.append("unknown branch in CELLS: %s" % bk)
        if cid not in COMP_NAME:
            problems.append("unknown component in CELLS: %s" % cid)
    # every conflict id exists and its cell carries it
    for c in CONFLICTS:
        if c["cid"] not in CONFLICT_BY_ID:
            problems.append("conflict missing from index: %s" % c["cid"])
        if c["branch"]:
            cell = CELLS.get((c["branch"], c["comp"]), {})
            if c["cid"] not in (cell.get("conflict") or []):
                problems.append("cell %s/%s does not carry %s" % (c["branch"], c["comp"], c["cid"]))
    # no confirmed anywhere (gate 2 unavailable)
    conf = [g for g in grid if g["status"] == "confirmed"]
    if conf:
        problems.append("confirmed rows exist (%d) but no usable measurement basis" % len(conf))
    # every measurable basis is an errata-carried value, not a fresh measurement
    for g in grid:
        if g["meas"] != "—" and not ("E-0" in g["meas"] or "依据链" in g["meas"]):
            problems.append("measurement basis not traceable to errata: %s" % g["meas"])
    # text ids resolvable
    for (bk, cid), cell in CELLS.items():
        for t in cell.get("text") or []:
            head = t.split("（")[0].split("／")[0].strip().split()[0]
            if head.startswith("TX16-") and head not in d["passages"]:
                problems.append("unknown passage: %s" % t)
            if head.startswith("M") and head[1:].isdigit() and head not in d["matrix"]:
                problems.append("unknown matrix cell: %s" % t)
            if head.startswith("E-"):
                if not any(e["errata_id"] == head for e in d["errata"]):
                    problems.append("unknown errata row: %s" % t)
    # matrix links resolvable
    for bk, mids in MATRIX_LINKS.items():
        for mid in mids:
            if mid not in d["matrix"]:
                problems.append("unknown matrix link: %s" % mid)
    # statuses sum
    total = sum(1 for g in grid if g["status"] in STATUS_ORDER)
    if total != len(grid):
        problems.append("status not in vocabulary: %d/%d" % (total, len(grid)))
    # branch ids present in records
    ids = {r["branch_id"] for r in d["records"]}
    for b in BRANCHES:
        for bid in b["branch_ids"]:
            if bid not in ids:
                problems.append("branch_id not in records: %s" % bid)
    return problems


def main():
    d = load()
    grid = build_grid(d)
    rows = summary_rows(d, grid)
    problems = check(d, grid, rows)
    if "--check" in sys.argv:
        print("grid rows: %d" % len(grid))
        for r in rows:
            print("%d %-16s images=%-4d c/s/t/x/m=%d/%d/%d/%d/%d 3of4=%d score=%d"
                  % (r["rank"], r["branch_id"], r["images"], r["confirmed"], r["suspected"],
                     r["text_only"], r["conflict"], r["missing"], r["sub3"], r["maturity"]))
        print("problems: %d" % len(problems))
        for p in problems:
            print("  - " + p)
        raise SystemExit(1 if problems else 0)
    if problems:
        for p in problems:
            print("ASSERT FAIL: " + p, file=sys.stderr)
        raise SystemExit(1)

    os.makedirs(OUT, exist_ok=True)
    os.makedirs(BUILD, exist_ok=True)
    write_components_csv(grid)
    write_summary_csv(rows)
    for b in BRANCHES:
        st = branch_stats(b, d)
        tl = branch_tally(grid, b["key"])
        rank_row = [r for r in rows if r["branch_id"] == b["key"]][0]
        text = render_md(b, d, grid, st, tl, rank_row)
        with open(os.path.join(OUT, b["file"]), "w", encoding="utf-8") as f:
            f.write(text)
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write(write_readme(d, grid, rows))
    html_path = os.path.join(BUILD, "report.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(build_html(d, grid, rows))
    with open(os.path.join(OUT, "verification.md"), "w", encoding="utf-8") as f:
        f.write(write_verification(d, grid, rows, html_path))
    print("wrote %d markdown files, 2 csv, README, verification.md" % len(BRANCHES))
    print("html: %s (%d bytes)" % (html_path, os.path.getsize(html_path)))
    for r in rows:
        print("%d %-16s %d/%d/%d/%d/%d" % (r["rank"], r["branch_id"], r["confirmed"],
                                            r["suspected"], r["text_only"], r["conflict"], r["missing"]))


if __name__ == "__main__":
    main()




