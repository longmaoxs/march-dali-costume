#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""B 案（分层制）逐格试算：生成三张表并跑断言。

输入（只读，不改一个字节）：
  docs/atlas-form-criteria-proposal/{proposal.md,by-branch-verdict.csv,mandatory-gaps.csv,scenario-compare.csv}
  docs/atlas-branch-dossiers-v2/branch-parts.csv        部件专档（每部件 ①面/②量/③文）
  docs/atlas-branch-dossiers-v3/{maturity-v3.csv,recheck-diannan.md}
  docs/atlas-texts-r20-multisource/{independent-count.csv,numeric-inventory.csv}
  docs/atlas-texts-r20-contemporary-parts/contemporary-parts.csv
  docs/atlas-collection-r20-zhoucheng-crown/{crown-dims.csv,photo-estimate.csv,verdict.md}
  docs/atlas-recheck-r20-va-hats/{license.csv,verdict.md}
  01-evidence/photos/*.yaml                             （license_class 逐条统计）
  另一 worktree 的 atlas-r20-film（只读，不改）：
  docs/atlas-collection-r20-wenshi-ziliao/{dn-suit.csv,passages.csv,recall-caveat.md}

输出（① 补挂后重算版，2026-12-26 第二轮）：
  b-cell-matrix.csv  51 格 × 主算（c1_after，严格读法）＋ alt（alt_reading）
  b-open-list.csv     4 格（能开画；主算）
  b-blocked.csv      47 格（过不了；主算）
  b-two-readings.csv 51 格，两套读法并列（主算 / alt）
  b-alt-open-list.csv 4 格，alt 读法下的开画清单

2026-12-26 第三轮（② 成套同源）：
  b-diannan-metrics.csv 10 行，甸南成套组量目台账（逐件：量的是什么、量法注没注、是不是主尺寸）
  甸南五格的 ②③ 依据改写；② 的「一套 10 件＝1 个来源组」由 c2_group 列逐格写明。
  级别与格数不变（见 b-criteria §9），原因不是「没算」，是 ① 与 ② 的主尺寸都还空着。

口径：B 案三级定义抄自 scenario-compare.csv 的 B 行与 proposal.md §3，一字不改。
① 的取值不再由本脚本自判，逐格取 docs/atlas-frames-linkage-v1/one-frame-checklist.csv
  的 c1_after（主算）与 alt_reading（alt 读法）；本脚本只做一致性断言。
手记：本轮所有判定都挂在既有表的具体行上；挂不上的写「空白」，不写「大概」。
"""
import argparse
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PROP = os.path.join(ROOT, "docs", "atlas-form-criteria-proposal")
LINK = os.path.join(ROOT, "docs", "atlas-frames-linkage-v1")
CHECKLIST = os.path.join(LINK, "one-frame-checklist.csv")

# 上游在另一个 worktree：只读，不改一个字节。可用环境变量指到别处（复跑用）。
UPSTREAM = os.environ.get("ATLAS_SIBLING_ROOT") or os.path.dirname(ROOT)
DN_DIR = os.path.join(UPSTREAM, "atlas-r20-film", "docs", "atlas-collection-r20-wenshi-ziliao")
DN_SUIT = os.path.join(DN_DIR, "dn-suit.csv")
DN_PASSAGES = os.path.join(DN_DIR, "passages.csv")

BRANCHES = [
    ("yunlong", "云龙（含长新关坪）"),
    ("diannan", "甸南（剑川／鹤庆交界）"),
    ("zhoucheng", "周城（大理）"),
    ("xizhou", "喜洲（大理）"),
    ("fengyu", "凤羽（洱源）"),
    ("dengchuan-yousuo", "邓川右所（洱源）"),
    ("heqing", "鹤庆（松桂六合，含甸北）"),
    ("lanping", "兰坪（含拉玛／那马）"),
    ("jinhua", "金华（剑川）"),
]

# ---------------------------------------------------------------- 逐格试算
# c1/c2/c3 取值：pass（过）/ band（有明确区间）/ blank（空白或不足，不构成区间）
# met = pass 的项数；band 项不计入 met，只决定「第三项能不能顶」。
# level：器物级 / 部件级 / 整套级 / 不可画
C = []


def cell(*a, **k):
    C.append(dict(a, **k))


# ============ 云龙（15 张：关坪 5／山地 9／黑不帕 1） ============
cell(cell_id="b-yunlong-head", branch="yunlong", slot="head", part="头饰", variant="头帕",
     c1="blank", c1_basis="仅正面帧、55° 前侧低头帧；无 90°侧／180°背。旧值「2 丈 4 尺」已勘误撤回，不能当量",
     c2="blank", c2_basis="IC03 宽 1 尺／长 2.4 丈／折叠 2 寸／须 2 尺，尺制未标、无 cm 折算", c2_src="单源",
     c3="pass", c3_basis="TX16-29 黑色菱形大包头＋右顶插花＋串珠飘带＋缨须（v2 判定，R20 未覆盖、未复核）",
     level="不可画", open="否",
     summary="只有 ③ 一项；② 是「尺制不能折算」而不是「区间」，① 缺同件另一面",
     upstream="branch-parts.csv:yunlong/part-01；IC03；G06/G07")
cell(cell_id="b-yunlong-top", branch="yunlong", slot="top", part="上衣", variant="领褂／长衣",
     c1="blank", c1_basis="仅正面；无侧、无背",
     c2="blank", c2_basis="无任何 cm，原文数值亦无（连尺制值都没有）", c2_src="—",
     c3="pass", c3_basis="TX16-29 内红色绣花长袖衣／外右衽黑色金绒衣，衽部绣花（v2，未复核）",
     level="不可画", open="否", summary="只有 ③；② 是纯空白，不是区间",
     upstream="branch-parts.csv:yunlong/part-12·part-11；G06")
cell(cell_id="b-yunlong-apron", branch="yunlong", slot="apron", part="围腰", variant="长围腰",
     c1="blank", c1_basis="无围腰本体帧", c2="blank", c2_basis="无任何数值", c2_src="—",
     c3="pass", c3_basis="长围腰为 v2 text_only 格（有文无图无尺）",
     level="不可画", open="否", summary="只有 ③；图与量双缺",
     upstream="branch-parts.csv:yunlong/part-19·part-18；G06")
cell(cell_id="b-yunlong-trouser", branch="yunlong", slot="trouser", part="下装", variant="大裆裤",
     c1="blank", c1_basis="无裤帧", c2="blank", c2_basis="无任何数值", c2_src="—",
     c3="pass", c3_basis="大裆裤为 v2 text_only 格",
     level="不可画", open="否", summary="只有 ③", upstream="branch-parts.csv:yunlong/part-25")
cell(cell_id="b-yunlong-shoe", branch="yunlong", slot="shoe", part="鞋", variant="绣花鞋",
     c1="blank", c1_basis="无足部帧", c2="blank", c2_basis="无任何数值", c2_src="—",
     c3="pass", c3_basis="绣花鞋为 v2 text_only 格",
     level="不可画", open="否", summary="只有 ③", upstream="branch-parts.csv:yunlong/part-29")

# ============ 甸南（4 张，全在头） ============
# 第三轮（② 成套同源）：甸南五格的 ②③ 依据统一改挂 WS-H03 那一套数字的原句上。
# ② 的源数：dn-suit.csv 十行是**一篇文章、一个作者、一个时点**的成套描述（WS-H03《鹤庆文史资料》
# 第3辑，谢嘉槐《鹤庆县甸南白族新娘服饰》，1994，书页 174–175，回忆年 1940 年代中期前后），
# 全库同族 FAM-DN 的祖本（帽段与陈萍 2014 DN-ROOT 逐字同）→ **一套 10 件 = 1 个来源组**，
# 不是 10 条独立源，也不能当第二个源。② 的等级因此一格都没升。
cell(cell_id="b-diannan-head-cap", branch="diannan", slot="head", part="头饰", variant="盘盘帽（新娘）",
     c1="band", c1_basis="两帧 F1 正面 25–40°／F2 侧面 80–90°，同件 7 项核判 0 项支持（背景＋衣装 2 项对不上、5 项不可判）→ 非同件；正＋侧两类帧俱在，可作 composite",
     c2="pass", c2_basis="帽檐径 30／帽口径 15／帽厚约 3／葵花径约 7／金链约 8／衬子 38×4.5／辫子里 1·外 0.5／褶 60 道（WS20-DN-01，书页 174）：9 项 cm 级量目，量法全未注（内径还是外径、含不含镶边皆未说）；原句自注可推檐宽 (30−15)/2＝7.5 但「不入量目」",
     c2_src="单源",
     c2_group="一套 10 件＝1 个来源组（WS-H03 谢嘉槐 1994，书页 174–175）；与本族祖本 DN-ROOT（陈萍 2014）帽段逐字同，不是第二源",
     c3="pass", c3_basis="DN-01 部位（平顶圆形／平顶与帽口两层连体／上层扁平／下层 60 道褶／两层间篾环作衬／帽口两道黑辫子镶嵌）＋材质（黑丝绒·金线·灯芯绒、篾环、黑辫子、衬子）＋颜色（黑、金）三项齐；另有穿法（后脑束发髻＋长衣针固定、以「花」位辨方位）。比原判 R20-010/011 多出「两层结构＋篾环衬＋辫子宽窄＋固定法」四组结构句",
     level="部件级", open="是",
     summary="②③ 齐，① 有正＋侧角度带（非同件）→ 部件级成立；器物级不开。③ 本轮由成套组增厚，但不改级别——① 仍受帧约束",
     upstream="WS20-DN-01（dn-suit.csv:DN-01／passages.csv，书页 174）；recheck-diannan.md §1–5；IC06；R20-010/011；G20")
cell(cell_id="b-diannan-head-scarf", branch="diannan", slot="head", part="头饰", variant="头帕",
     c1="blank", c1_basis="v1 无任何证据格（术语有、档案无）", c2="blank", c2_basis="无", c2_src="—",
     c3="blank", c3_basis="无本支头帕逐部件文本",
     level="不可画", open="否", summary="三判据全空；属「术语有、档案无」自始缺格",
     upstream="branch-parts.csv:diannan/part-01")
cell(cell_id="b-diannan-head-roundcap", branch="diannan", slot="head", part="头饰", variant="圆帽",
     c1="blank", c1_basis="无证据格", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="branch-parts.csv:diannan/part-03")
cell(cell_id="b-diannan-head-tiger", branch="diannan", slot="head", part="头饰", variant="虎头帽",
     c1="blank", c1_basis="无证据格", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="branch-parts.csv:diannan/part-07")
cell(cell_id="b-diannan-top", branch="diannan", slot="top", part="上衣", variant="衬衣＋长衣＋领褂",
     c1="blank", c1_basis="4 张实拍全在头饰；除头外无一张帧，① 无从成立",
     c2="blank", c2_basis="DN-02/03/04 只给局部数：站领 2／肩窝 33（口径不明）／袖口宽 24／袖套 22×25／花边 3·0.4×5·1·0.4×4，全篇无衣长、无胸围、无下摆宽——只有局部数＝量了别的量（与鹤庆上衣同一条线），不构成主尺寸",
     c2_src="—",
     c2_group="一套 10 件＝1 个来源组（同 DN-01）",
     c3="pass", c3_basis="DN-02/03/04 部位（衬衣＋长衣＋坎肩三件；长衣如男长衫、前襟下摆齐大腿中部、袖比衬衣短、外接袖套；坎肩大镶滚、2cm 站领绣金花、肩窝特别大、空心圆形银扣）＋材质（粉红·桃红·大红·黑缎料、红或黑金绒、五色花边、银扣）＋颜色（粉红／桃红／大红／黑／金）三项齐；穿法另给（长衣袖口露出 2cm、袖套套于袖外、坎肩在最外）",
     level="不可画", open="否", summary="只有 ③；① 与 ② 双空，且 ② 是「有局部数、无主尺寸」不是「没量」",
     upstream="WS20-DN-02/03/04（书页 174–175）；R20-012/013/014；IC11；G17")
cell(cell_id="b-diannan-apron", branch="diannan", slot="apron", part="围腰", variant="新娘大围腰＋方巾＋飘带",
     c1="blank", c1_basis="无一张围腰帧（94 幅中围腰不可逐图判）",
     c2="pass", c2_basis="长 72／上口 72／下口 96／两侧直镶各 16（州网页转录作 14）／把手 35×3.5／腰带 58×3（WS20-DN-06/07，书页 175）：平铺直线量，未注是否含镶边、是否含褶；长与上口同为 72 为原文并列给值",
     c2_src="单源",
     c2_group="一套 10 件＝1 个来源组（同 DN-01）；IC06 四份文本是同一祖本的转录，不另计",
     c3="pass", c3_basis="DN-06/07/08 部位（长且大、上口／下口、左右两侧直镶、双层红面料把手 35×3.5、碎花围腰带 58×3、粉红方巾 43×43 对角叠三角别于左上）＋材质（黑面料、绿缎镶边、红面料、碎花、翠绿缘须）＋颜色（黑／绿／红／粉红／翠绿）三项齐；穿法另给（围腰自然展平、腰带不紧束——对周城「紧束」的直接反证）",
     level="不可画", open="否",
     summary="两项齐（②③），但第三项 ① 是空白不是区间：一帧都没有，没法写角度带。③ 本轮由成套组增厚（长／上口／下口＋镶边＋把手＋腰带＋方巾），仍不改级别",
     upstream="WS20-DN-06/07/08（书页 175）；IC06；R20-015/016/017；G17；crosscheck-sp20.csv")
cell(cell_id="b-diannan-trouser", branch="diannan", slot="trouser", part="下装", variant="宽腰大裆裤",
     c1="blank", c1_basis="无裤帧",
     c2="blank", c2_basis="DN-05 只有「裤腿下口 10cm 处用扎脚带束紧」——位置量不是围度；裤长／腰围／裆深／裤脚围／扎脚带规格原文列在 not_in_suit，全篇未提",
     c2_src="—",
     c2_group="一套 10 件＝1 个来源组（同 DN-01）",
     c3="pass", c3_basis="DN-05 部位（宽腰大裆裤、裤腿下口以扎脚带束紧）＋材质（黑色面料、扎脚带）＋颜色（黑）三项齐",
     level="不可画", open="否", summary="只有 ③；② 有数但量的是位置不是尺寸",
     upstream="WS20-DN-05（书页 175）；IC13；R20-018")
cell(cell_id="b-diannan-shoe", branch="diannan", slot="shoe", part="鞋", variant="船头鞋",
     c1="blank", c1_basis="婚礼 23 幅未见足部特写",
     c2="blank", c2_basis="DN-09 只给「鞋底常用牛皮三层」——层数是计数不是尺寸；鞋长／鞋宽／鞋码／底厚原文列在 not_in_suit，全篇未给。IC20 的 22cm 是大理沙坪，甸南鞋通长仍 0",
     c2_src="—",
     c2_group="一套 10 件＝1 个来源组（同 DN-01）",
     c3="pass", c3_basis="DN-09 部位（桃红缎帮、两侧绣花边、后跟杏叶形鞋叶绣「如意」、鞋如船俗称船形绣花鞋）＋材质（桃红缎、牛皮底）＋颜色（桃红）三项齐；穿法未提",
     level="不可画", open="否", summary="只有 ③；② 的数是层数，不是尺寸", upstream="WS20-DN-09（书页 175）；IC20；R20-019")

# ============ 周城（10 张） ============
cell(cell_id="b-zhoucheng-head-crown", branch="zhoucheng", slot="head", part="头饰", variant="新娘冠",
     c1="pass", c1_basis="SP-G10 正斜／背向＋SP-G11 戴冠近景，正＋背两面在册（maturity-v3 lane_multiangle=已覆盖）；但上游 multi-face 的 faces_refs 为空，帧号未挂，本库无法复现",
     c2="pass", c2_basis="冠体高 21.7[17.9–25.5]、冠总高 31.4[26.0–36.9]、冠宽 24.2[20.0–28.5]，u=17.4%，C 级影像估算；文本侧 40×15 属馆藏塔形帽另一件，不互证", c2_src="单源",
     c3="pass", c3_basis="R20-003 高顶花帽、R20-004 绒球花冠，部位／材质／颜色齐（穿法记 unknown 亦可）",
     level="器物级", open="是",
     summary="①②③ 齐 → 器物级成立；但 ② 是单源影像估算（u=17.4%）、① 的帧号未挂，两处都须在图注写明",
     upstream="maturity-v3.csv:zhoucheng；zhoucheng-crown/verdict.md §3–5；photo-estimate.csv；R20-003/004；G19")
cell(cell_id="b-zhoucheng-head-scarf", branch="zhoucheng", slot="head", part="头饰", variant="头帕（扎染／风花雪月）",
     c1="blank", c1_basis="E-P045 斜侧群像、E-P046 斜侧列队、E-P047 背面近景；无正面帧、无严格侧面 → 正＋侧两类帧不齐，区间不成立",
     c2="pass", c2_basis="44×15 cm（IC02 省博藏品卡单条，原物未验）", c2_src="单源",
     c3="pass", c3_basis="R20-001 扎染头巾（白布／靛蓝／4/4）、R20-002 风花雪月包头 4/4",
     level="不可画", open="否",
     summary="②③ 齐但 ① 空白（缺正面锚点）→ B 不开；C 案会因「44×15 可作区间」而开这一格——差的就是「① 允不允许空白」",
     upstream="IC02；R20-001/002；E-P045/046/047")
cell(cell_id="b-zhoucheng-top", branch="zhoucheng", slot="top", part="上衣", variant="长衣（新娘红绣衣）",
     c1="blank", c1_basis="SP-G10 正向全身／背向，但档内自注「背向只见大轮廓」，且无严格侧；不算两严格面",
     c2="pass", c2_basis="衣长／摆宽 87/107、71.5/61、111.5/122.8、88/117（IC22，CTCCC 三件＋省博卡，互不引用，tier 2＋）", c2_src="真双源",
     c3="blank", c3_basis="无本支逐部件文本；围腰／腰带／裤／鞋缺面料词",
     level="不可画", open="否",
     summary="全网格唯二「真双源」之一，却被 ① 与 ③ 同时卡住：② 再硬也开不了",
     upstream="IC22；maturity-v3.csv:zhoucheng")
cell(cell_id="b-zhoucheng-apron", branch="zhoucheng", slot="apron", part="围腰", variant="围腰＋腰带",
     c1="blank", c1_basis="无围腰本体帧（v1 立为「术语有、档案无」缺格）",
     c2="pass", c2_basis="57×46／97.8×68.3／80×55（IC08，省博卡＋辅仁 CTCCC＋画册三源，tier 2＋，只能作 46–98 量级区间）", c2_src="真双源",
     c3="blank", c3_basis="缺面料词；腰带仅 CTCCC 94.6×15.5 一条量，无文",
     level="不可画", open="否", summary="第二个「真双源」格，同样卡在 ①③",
     upstream="IC08；branch-parts.csv:zhoucheng/part-18·part-21")
cell(cell_id="b-zhoucheng-trouser", branch="zhoucheng", slot="trouser", part="下装", variant="大裆裤",
     c1="blank", c1_basis="无帧", c2="blank", c2_basis="无 cm、无面料词", c2_src="—", c3="blank", c3_basis="无文",
     level="不可画", open="否", summary="三判据全空", upstream="maturity-v3.csv:zhoucheng；G18")
cell(cell_id="b-zhoucheng-shoe", branch="zhoucheng", slot="shoe", part="鞋", variant="绣花鞋／船头鞋",
     c1="blank", c1_basis="无帧", c2="blank", c2_basis="无 cm", c2_src="—", c3="blank", c3_basis="无文",
     level="不可画", open="否", summary="三判据全空", upstream="maturity-v3.csv:zhoucheng；G18")

# ============ 喜洲（0 张专属实拍） ============
cell(cell_id="b-xizhou-head", branch="xizhou", slot="head", part="头饰", variant="头帕",
     c1="blank", c1_basis="零张支系专属实拍", c2="blank", c2_basis="无", c2_src="—", c3="blank",
     c3_basis="R20-002 唯一点名喜洲的句子与周城共用，按独立性只计 1 份且已归周城",
     level="不可画", open="否", summary="三判据全空；先补图，再谈口径", upstream="maturity-v3.csv:xizhou；G10")
cell(cell_id="b-xizhou-top", branch="xizhou", slot="top", part="上衣", variant="长衣",
     c1="blank", c1_basis="零张专属实拍",
     c2="pass", c2_basis="衣长 111／袖长 31／后襟 92（IC09、IC21，沙坪藏品卡单条，量法未说明）", c2_src="单源",
     c3="blank", c3_basis="0/4，无喜洲独立逐部件文本",
     level="不可画", open="否", summary="只有 ②；①③ 全空",
     upstream="IC09/IC21；maturity-v3.csv:xizhou")
cell(cell_id="b-xizhou-apron", branch="xizhou", slot="apron", part="围腰", variant="围腰",
     c1="blank", c1_basis="零帧", c2="blank", c2_basis="IC07 74/95 属沙坪征集件、非喜洲专属", c2_src="—",
     c3="blank", c3_basis="无", level="不可画", open="否", summary="三判据全空", upstream="IC07；G09")
cell(cell_id="b-xizhou-trouser", branch="xizhou", slot="trouser", part="下装", variant="裤",
     c1="blank", c1_basis="零帧", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G09")
cell(cell_id="b-xizhou-shoe", branch="xizhou", slot="shoe", part="鞋", variant="绣花鞋",
     c1="blank", c1_basis="零帧", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G09")

# ============ 凤羽（10 张，3 张 reference-only） ============
cell(cell_id="b-fengyu-head", branch="fengyu", slot="head", part="头饰", variant="头帕／凤凰帽",
     c1="blank", c1_basis="仅正面；同一位三婶两帧同角，不增面", c2="blank",
     c2_basis="无 cm；「凤凰帽」类只给定性命中，无尺寸", c2_src="—",
     c3="pass", c3_basis="TX16-27 靛蓝头巾（v2 判定 D 级，R20 未覆盖、未复核）",
     level="不可画", open="否", summary="只有 ③；② 是纯空白", upstream="IC；G02/G03；maturity-v3.csv:fengyu")
cell(cell_id="b-fengyu-top", branch="fengyu", slot="top", part="上衣", variant="领褂",
     c1="blank", c1_basis="仅正面", c2="blank", c2_basis="无任何 cm", c2_src="—", c3="blank",
     c3_basis="v2 suspected，无四要素", level="不可画", open="否", summary="三判据均不成立",
     upstream="branch-parts.csv:fengyu/part-12；G02")
cell(cell_id="b-fengyu-apron", branch="fengyu", slot="apron", part="围腰", variant="围腰",
     c1="blank", c1_basis="仅正面", c2="blank", c2_basis="无任何 cm", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据均不成立", upstream="G02")
cell(cell_id="b-fengyu-trouser", branch="fengyu", slot="trouser", part="下装", variant="裤",
     c1="blank", c1_basis="无帧", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G02")
cell(cell_id="b-fengyu-shoe", branch="fengyu", slot="shoe", part="鞋", variant="绣花鞋",
     c1="blank", c1_basis="无帧", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G02")

# ============ 邓川右所（4 张，license_class 缺） ============
cell(cell_id="b-dengchuan-head", branch="dengchuan-yousuo", slot="head", part="头饰", variant="头帕",
     c1="blank", c1_basis="4 张均单场次，无第二面", c2="blank", c2_basis="无任何本支数值", c2_src="—",
     c3="pass", c3_basis="蓝色绣花头巾（v2 判定 D 级，未复核）",
     level="不可画", open="否", summary="只有 ③；② 空白", upstream="branch-parts.csv:dengchuan-yousuo/part-01；G04")
cell(cell_id="b-dengchuan-top", branch="dengchuan-yousuo", slot="top", part="上衣", variant="领褂",
     c1="blank", c1_basis="无", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G04")
cell(cell_id="b-dengchuan-apron", branch="dengchuan-yousuo", slot="apron", part="围腰", variant="围腰",
     c1="blank", c1_basis="无", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G04")
cell(cell_id="b-dengchuan-trouser", branch="dengchuan-yousuo", slot="trouser", part="下装", variant="裤",
     c1="blank", c1_basis="无", c2="blank", c2_basis="无（G08：连候选都没有）", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G08")
cell(cell_id="b-dengchuan-shoe", branch="dengchuan-yousuo", slot="shoe", part="鞋", variant="绣花鞋",
     c1="blank", c1_basis="无", c2="blank", c2_basis="无（G08）", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G08")

# ============ 鹤庆（21 张，甸北 head 14） ============
cell(cell_id="b-heqing-head-scarf", branch="heqing", slot="head", part="头饰", variant="头帕（已婚黑巾／劳作白头巾）",
     c1="band", c1_basis="E-P019 正面近景（C）／E-P010 严格侧面（实物卸下平放）／E-P009·E-P011 背面（两名对象）／E-P067 黑巾群像；正、侧、背三类帧俱在，同件未证 → composite",
     c2="pass", c2_basis="IC01 方巾边长 1 尺 2 寸（≈40 cm）；另「长六七尺、宽六七寸」（B 级，归洱源／鹤庆型未分村）；2 丈 4 尺已勘误判归松桂／北衙且不计②", c2_src="单源",
     c3="pass", c3_basis="R20-007 已婚黑巾、R20-008 劳作白头巾、R20-009 松桂尖尖头黑布包头，均 4/4",
     level="部件级", open="是",
     summary="②③ 齐，① 有正／侧／背三带（非同件）→ 部件级成立；器物级不开（同件未证）",
     upstream="IC01；R20-007/008/009；E-P009/010/011/019/067；G03")
cell(cell_id="b-heqing-head-fan", branch="heqing", slot="head", part="头饰", variant="扇面包头（甸北姑娘方头巾）",
     c1="band", c1_basis="与「头帕」格共用同一组帧（E-P009／E-P010／E-P019）；扇面即方头巾折叠后的背面形态，同件未证",
     c2="pass", c2_basis="IC01 1 尺 2 寸见方（≈40 cm），单源、按象征公式两文只计 1 份", c2_src="单源",
     c3="pass", c3_basis="R20-005 甸北方头巾（姑娘）、R20-006「吉祥的蓝天白云」头巾，均 4/4",
     level="部件级", open="是",
     summary="②③ 齐 + ① 三带 → 部件级成立；但与「头帕」格共用照片与 IC01，两格同源，见 README「重叠」条",
     upstream="IC01；R20-005/006；E-P009/010/019")
cell(cell_id="b-heqing-head-roundcap", branch="heqing", slot="head", part="头饰", variant="圆帽",
     c1="blank", c1_basis="无圆帽专属帧（E-P067 是黑巾群像，文称「出嫁后换黑长头帕」，非圆帽本体）",
     c2="pass", c2_basis="帽檐直径 45／46／48 cm（FAM-S26 单源）", c2_src="单源",
     c3="blank", c3_basis="无圆帽逐部件文本；文只提「今圆帽已取代白头巾」",
     level="不可画", open="否", summary="只有 ②；①③ 空", upstream="numeric-inventory FAM-S26；E-P067")
cell(cell_id="b-heqing-top", branch="heqing", slot="top", part="上衣", variant="上衣三件套",
     c1="blank", c1_basis="全身帧多为正面；无同件侧／背",
     c2="blank", c2_basis="三件套无 cm（只有花边宽度 4／3／0.6／0.4／1.5 cm 等局部数）", c2_src="—",
     c3="blank", c3_basis="缺面料词，四要素只到三项（G11）",
     level="不可画", open="否", summary="③ 只差一项面料词——补一条文本就能从 1 项变 2 项，但 ① 仍空",
     upstream="maturity-v3.csv:heqing；G11")
cell(cell_id="b-heqing-apron", branch="heqing", slot="apron", part="围腰", variant="绣花围腰",
     c1="blank", c1_basis="E-P038–E-P043 全为正面平铺／人台正面，无侧、无背",
     c2="band", c2_basis="「方方二尺四左右」（约数＋尺制未标，未折算）", c2_src="单源",
     c3="blank", c3_basis="无本支围腰逐部件文本（R20 只覆盖头饰）",
     level="不可画", open="否", summary="只有 ② 且是约数；①③ 空", upstream="numeric-inventory FAM-HQ-ESSAY；E-P038–043")
cell(cell_id="b-heqing-trouser", branch="heqing", slot="trouser", part="下装", variant="大裆裤",
     c1="blank", c1_basis="无裤帧", c2="blank", c2_basis="无 cm（G13）", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G13")
cell(cell_id="b-heqing-shoe", branch="heqing", slot="shoe", part="鞋", variant="绣花鞋",
     c1="blank", c1_basis="无足部帧", c2="blank", c2_basis="无 cm", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G13")

# ============ 兰坪（0 张） ============
cell(cell_id="b-lanping-head", branch="lanping", slot="head", part="头饰", variant="头帕",
     c1="blank", c1_basis="仅 1 幅背柴侧身（侧面），无第二面", c2="blank", c2_basis="numeric-inventory 无「兰坪」任何记项", c2_src="—",
     c3="blank", c3_basis="无本支逐部件文本",
     level="不可画", open="否", summary="三判据全空：不是单源，是空白", upstream="G01")
cell(cell_id="b-lanping-top", branch="lanping", slot="top", part="上衣", variant="长衣",
     c1="blank", c1_basis="同上", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G01")
cell(cell_id="b-lanping-apron", branch="lanping", slot="apron", part="围腰", variant="围腰",
     c1="blank", c1_basis="无", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G01")
cell(cell_id="b-lanping-trouser", branch="lanping", slot="trouser", part="下装", variant="裤",
     c1="blank", c1_basis="无", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G01")
cell(cell_id="b-lanping-shoe", branch="lanping", slot="shoe", part="鞋", variant="绣花鞋",
     c1="blank", c1_basis="无", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G01")

# ============ 金华（1 张） ============
cell(cell_id="b-jinhua-head", branch="jinhua", slot="head", part="头饰", variant="老年黑头帕",
     c1="blank", c1_basis="1 张正面＋45° 侧背（非 90°）；45° 不入侧面带，两类帧不齐",
     c2="blank", c2_basis="IC04「4 尺见方」单条，尺制未标且未给 cm → 不可折、不构成区间", c2_src="—",
     c3="blank", c3_basis="无本支逐部件文本（孝布两条属丧服口径，不进常服格）",
     level="不可画", open="否", summary="三判据全空；1 张图撑不起一格", upstream="IC04/IC14/IC15；G16")
cell(cell_id="b-jinhua-top", branch="jinhua", slot="top", part="上衣", variant="领褂",
     c1="blank", c1_basis="仅斜侧坐姿", c2="blank", c2_basis="无 cm（G14）", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G14")
cell(cell_id="b-jinhua-apron", branch="jinhua", slot="apron", part="围腰", variant="围腰",
     c1="blank", c1_basis="仅正面", c2="blank", c2_basis="无 cm", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G14")
cell(cell_id="b-jinhua-trouser", branch="jinhua", slot="trouser", part="下装", variant="大裆裤",
     c1="blank", c1_basis="无", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G14")
cell(cell_id="b-jinhua-shoe", branch="jinhua", slot="shoe", part="鞋", variant="绣花鞋",
     c1="blank", c1_basis="无", c2="blank", c2_basis="无", c2_src="—", c3="blank", c3_basis="无",
     level="不可画", open="否", summary="三判据全空", upstream="G14")


# ------------------------------------------------- ① 补挂后的重算（2026-12-26 第二轮）
# ① 不再由本脚本自判：逐格取 docs/atlas-frames-linkage-v1/one-frame-checklist.csv 的
# c1_after（主算／严格读法）与 alt_reading（alt 读法）。本脚本只做一致性断言。
#
# 上面 cell(...) 里写的 c1 是**上一轮的判定**，在这里整体降级为 c1_prev（原判），
# 不再参与算级别。这样"原判 → 新判"的差别逐格留痕，不许悄悄改数。
C1_BASIS_NEW = {
    "b-zhoucheng-head-crown":
        "正 Z23-30（双人正向全身 641×962）／侧 Z23-27（侧向近景，冠侧珠串可见，手遮冠基）／背 Z23-26（双人背向 641×962，档内自注「仅见外轮廓」）三面在册；"
        "但同件只到「同一新人同一场婚礼（Z23 组同组对读）」，未达缝线／破损／编号／同框尺任一；正背均全身级、冠细部不足 400 px 可测 → band。"
        "原判所据「正面」是 Z23-25（双人正斜，不入 0±10 带），真 0° 正面是 Z23-30；原判引的 SP-G10 在 atlas-r20-faces，属记错仓",
    "b-zhoucheng-top":
        "正 Z23-30＋背 Z23-26（同人同场级，全身级）；全库无新娘红绣衣 90° 侧 → 正＋背两类有、缺侧；"
        "另有三个器物号级正＋背对（CTCCC 006125／001124／001126，底边印器物号，硬同件）但都不是新娘变体，不能顶替",
    "b-zhoucheng-trouser":
        "旧判「无帧」不确：Z23-30（正面全身，红绣裤）＋Z23-26（背向，裤口＋后跟）双面在册；全身级、裤细部 <400 px、无严格侧 → band",
    "b-zhoucheng-shoe":
        "旧判「无帧」不确：Z23-12（脚部斜侧，两只红绣鞋，非 90°）＋Z23-30（正面鞋）＋Z23-26（后跟）三向在册；Z23-12 档内自注「鞋底与固定法未见」→ band",
}


def load_checklist():
    with open(CHECKLIST, encoding="utf-8", newline="") as f:
        return {r["cell_id"]: r for r in csv.DictReader(f)}


def level_of(c1, c2, c3):
    """B 案落地：三项全 pass=器物级；两 pass＋一 band=部件级；其余不可画。
    整套级不在此算——它要求该支全部部件达部件级，本轮无一支满足。"""
    v = (c1, c2, c3)
    met, band = v.count("pass"), v.count("band")
    if met == 3:
        return "器物级"
    if met == 2 and band == 1:
        return "部件级"
    return "不可画"



OPEN = {
    "b-zhoucheng-head-crown": dict(
        evidence="Z23-30 双人正向全身 641×962（**真 0° 正面**，build/atlas-zhoucheng-wedding）／Z23-27 侧向近景 641×962（冠侧珠串可见，手遮冠基）／Z23-26 双人背向 641×962（档内自注「仅见外轮廓」）——三面在册，同件只到「同一新人同一场婚礼」；"
                 "另有 Z23-19 正向近景、Z23-22 斜侧近景标注 OBJ-Z23B-CROWN 同件＝same_object；E-P004／E-P005／E-P060（正面，internal-only）与 p07-bride-groom.jpg（600×900，② 的唯一影像底图）",
        missing="① 的同件硬据（缝线／破损／编号／同框尺任一，现只有「同组对读」）＋冠细部可测帧（正背均全身级、冠细部 <400 px）；② 的第二人复算（G19）",
        source="单源（影像估算 u=17.4%）",
        allow="部件级局部图：三面轮廓关系（正面冠体轮廓＋侧面厚度／珠串层位＋背向外轮廓）、"
              "冠体与头部的位置关系、宽:高≈1.12 的相对比例；图注按 §5.4 写 composite 并逐帧列来源与角度带，另标 single_source 与 u=17.4%",
        forbid="四视图全套（器物级图式已不适用：① 只是 band，B 的器物级不打折同件）；"
               "绝对尺寸数值（21.7／31.4／24.2 不得作为定型值落笔）；冠围（未测，禁乘 π 反推）；"
               "绒球颗数（unknown）；冠细部纹理的等距/对称推演（全身级、<400 px）；40×15 那一件的塔形比例（不是同一顶）；"
               "把 Z23-25 当 0° 正面（它是正斜，不入 0±10 带）",
        figure="局部有锚点图（partial_visible，部件级）——正／侧／背三帧只作轮廓与层位锚点，不出四视图卡面",
        note="**① 补挂后由器物级降为部件级：器物级由 1 格变 0 格。** 原判 ① pass 所据的「正面」是 Z23-25（正斜，不入 0±10），真 0° 正面是 Z23-30；三面齐但同件只到「同一新人同一场婚礼」，够不上缝线／破损／编号／同框尺，且正背均为全身级、冠细部不足 400 px。"
             "器物级零格不改变「能开 4 格」这个数，但改变了这 4 格能出什么图：四视图这一档没了"),
    "b-diannan-head-cap": dict(
        evidence="E-P001（侧面 F2，80–90°）／E-P002（正面 F1，25–40°），同篇春城晚报 2024-04-19，internal-only；E-P003 弃用（3/4 侧、带 HOLLY PHOTOGRAPHY 水印）；E-P059 群体全身低清（occlusion 0.35）；"
                 "文本侧 WS20-DN-01（《鹤庆文史资料》第3辑·谢嘉槐《鹤庆县甸南白族新娘服饰》，1994，书页 174；回忆年 1940 年代中期前后；evidence_grade A）；IC06 30/15/60",
        missing="① 同一顶帽的正＋侧两帧（G20）；② 与照片的绑定（现为「有数无绑定」）＋主尺寸的量法（内径／外径、含不含镶边）；② 的第二源（WS-H03 与陈萍 2014 逐字同，仍是 1 个来源组）",
        source="单源（WS-H03 1994 一套 10 件＝1 个来源组；与 DN-ROOT 陈萍 2014 帽段逐字同，不是第二源）",
        allow="局部有锚点图（partial_visible），只按「结构关系」画，可画 ⑦ 组："
              "① 两层连体——上层扁平、下层带褶，两层的层位与厚薄关系；"
              "② 帽檐径与帽口径的倍数关系（檐外缘明显大于套头口径，以「倍数」表述，不落数值）；"
              "③ 上下两层之间的篾环衬——画为夹层里的一个环，不画竹丝编法；"
              "④ 帽口边两道黑辫子并置，外道明显窄于里道（可写「外道约为里道一半」，不写 cm）；"
              "⑤ 下层靠檐处的葵花／孔雀饰位，与花心金链垂饰的位置关系（链短于帽厚，不出长度）；"
              "⑥ 后脑束发髻＋长衣针的固定方式（示意，不画针长）；"
              "⑦ 以「花」位标方位的读法（前／侧／后）。"
              "图注必须写 composite（F1 正面 25–40°／F2 侧面 80–90°，不是同一件），标 single_source、标注「回忆值」、量法未注、u 未核",
        forbid="把回忆值当定型值：30／15／3／7／8／38×4.5／1／0.5 一律不得作为标注数值或比例尺（上游 recall-caveat §一「只能用于形制描述与命名，不能用于尺寸核定」）；"
               "檐宽 7.5 cm 是原文自己声明「不入量目」的推算，禁画禁标；"
               "60 道褶不得画成可数的 60 条（按密度关系示意，不点条数）；"
               "篾环的编织法、辫子的编法、葵花／孔雀的纹样细节（原文未述，一律留白）；"
               "把两帧当同一顶做对称推演；四视图全套（器物级不成立）",
        figure="局部有锚点图（partial_visible，部件级）",
        note="部件级。角度带是全库写得最实的一处（耳位＋鼻尖双依据）。本轮 ③ 由成套组增厚（两层结构／篾环衬／两道辫子／固定法），**级别不变**——① 仍受帧约束，② 仍是单源且量法未注。B-3 读法下这批数更不能变成比例表。"),
    "b-heqing-head-scarf": dict(
        evidence="E-P019（正面近景 C）、E-P010（严格侧面，实物卸下平放 B）、E-P009／E-P011（背面，两名对象 B）、E-P067（黑巾群像 B）、E-P061（白头巾劳作 B）；IC01 1 尺 2 寸≈40 cm；R20-007/008/009",
        missing="① 同一件的正＋侧（现为多对象合成）；② 的第二源（IC01 两文同一象征公式，只计 1 份）",
        source="单源",
        allow="三档变体的分区图：已婚黑巾（螺形盘绕层数关系）、劳作白头巾、松桂尖尖头（2 丈 4 尺的缠法顺序）；图注写 composite 并列出每帧对象与角度",
        forbid="绝对尺寸（1 尺 2 寸≈40 cm 只能作量级，不得写成型值）；2 丈 4 尺与六尺两说的折算（尺制未标）；把两名对象的背面帧拼成同一件的左右对称",
        figure="局部有锚点图（partial_visible，部件级）",
        note="部件级。三档变体必须分卡，不得混成一顶"),
    "b-heqing-head-fan": dict(
        evidence="E-P009（背面：蓝折扇面＋白锯齿＋红箍＋六银簪＋红穗）、E-P010（侧面平放）、E-P019（正面近景）；IC01 1 尺 2 寸见方；R20-005/006",
        missing="① 同件正＋侧（与头帕格共用同一组帧）；② 第二源",
        source="单源",
        allow="扇面展开形态与折叠顺序（方巾对折成扇的结构关系）、蓝扇面／白锯齿折边／红箍／银簪的层序与位置",
        forbid="方巾展开后的绝对边长（40 cm 只作量级）；六根银簪的间距与长度；把头帕格的帧当本格独立证据重复计数",
        figure="局部有锚点图（partial_visible，部件级）",
        note="部件级。与「头帕」格共用照片与 IC01，属同源两格——见 README「重叠」条"),
}


# ---------------------------------------------------------------- 输出
MATRIX_COLS = ["cell_id", "branch_id", "branch_cn", "part_slot", "part_cn", "variant",
               "c1_prev", "c1", "c1_change", "c1_basis", "c1_basis_src",
               "c2", "c2_basis", "c2_source", "c2_group", "c3", "c3_basis",
               "met", "band", "level", "open",
               "c1_alt", "level_alt", "open_alt",
               "summary", "upstream"]

DN_METRIC_COLS = ["dn_id", "component", "cell_id", "quote_row", "book_page", "source",
                  "measures_orig", "quant_kind", "measure_method_note",
                  "main_dim", "usable_in_drawing", "note"]

TWO_COLS = ["cell_id", "branch_id", "branch_cn", "part_slot", "part_cn", "variant",
            "c1_strict", "level_strict", "open_strict",
            "c1_alt", "level_alt", "open_alt", "change", "alt_driver", "reading_gap"]

OPEN_COLS = ["cell_id", "branch_id", "branch_cn", "part_slot", "part_cn", "variant", "level",
             "source_class", "evidence_rows", "missing_item", "figure_type",
             "draw_allowed", "draw_forbidden", "landscape_risk", "note"]

BLOCKED_COLS = ["cell_id", "branch_id", "branch_cn", "part_slot", "part_cn", "variant",
                "blocked_at", "failed_items", "stuck_on_evidence", "fix_needed",
                "fix_feasibility", "note"]

# 卡住格：卡在第几项 / 卡的具体证据 / 补什么 / 能不能补
FIX = {
    "b-yunlong-head": ("②（兼①）", "IC03 只有尺／丈／寸，未标尺制；基准表 FAM-UNITS-* 明确「禁止以现代市尺倒推旧尺」；旧值 2 丈 4 尺已撤回",
                       "注明该尺制（营造尺／裁衣尺／老尺 37.6 cm 哪一制）并给出折算，或直接带尺实量一条；① 另需同件另一面",
                       "能补·文本（注明尺制）＋出门实量", "「有数但不可折算」是②最容易被误记成「有区间」的形态，本轮按空白记"),
    "b-yunlong-top": ("②（兼①）", "领褂／长衣／长围腰连原文数值都没有；15 张实拍无同件两面",
                      "任一件带尺实量（G06）；同件另一面", "能补·出门实量", "全支没有一条 cm，是空白不是单源"),
    "b-yunlong-apron": ("②（兼①）", "长围腰仅 text_only，无图无尺", "实量＋补一组围腰近景", "能补·出门实量", "同上"),
    "b-yunlong-trouser": ("①②", "text_only，无图无尺", "实量＋补图", "能补·出门实量", "同上"),
    "b-yunlong-shoe": ("①②", "text_only，无图无尺", "实量鞋通长＋足部特写", "能补·出门实量", "同上"),

    "b-diannan-head-scarf": ("①②③", "v1 无任何证据格（术语有、档案无）", "补一组实拍＋一条逐部件文本＋一次实量", "能补·出门实量", "自始缺格"),
    "b-diannan-head-roundcap": ("①②③", "无证据格", "同上", "能补·出门实量", "自始缺格；C06 已裁定「盘盘帽／土锅帽同名异物」，勿混"),
    "b-diannan-head-tiger": ("①②③", "无证据格", "同上", "能补·出门实量", "童帽档，与本册主档不同变体"),
    "b-diannan-top": ("①②", "4 张实拍全在头饰；DN-02/03/04 只有局部数（站领 2／肩窝 33 口径不明／袖口宽 24／袖套 22×25／花边宽），无衣长、无胸围、无下摆宽——「有局部数、无主尺寸」",
                      "补一组全身＋部件近景（G17）；衣长（或胸围／下摆宽）带尺实量", "能补·出门实量", "③ 是全库最厚的九格之一（成套组把三件套的部位／材质／颜色全写到了），救不了 ①②"),
    "b-diannan-apron": ("①", "②③ 已齐且 ③ 本轮由成套组增厚（长／上口／下口＋两侧直镶＋把手＋腰带＋方巾成套结构句）；① 是一帧都没有——围腰只在文本里，94 幅中不可逐图判",
                        "补一张围腰本体帧（正＋侧），即可由「空白」升为「区间」，本格当场成部件级",
                        "能补·出门实拍（一张即可）", "**全库离开画最近的一格**：只差一张图，不缺数也不缺文；② 的平铺量与未注镶边只挡比例表，不挡 B 的 pass"),
    "b-diannan-trouser": ("①②", "DN-05 只给「裤腿下口 10cm 处」——位置量不是围度；裤长／腰围／裆深／裤脚围／扎脚带规格原文列在 not_in_suit，一条都没有", "裤长实量＋裤帧", "能补·出门实量", "② 有数但量的是位置不是尺寸；③ 三项齐（黑面料＋扎脚带＋宽腰大裆）"),
    "b-diannan-shoe": ("①②", "DN-09 只给「鞋底常用牛皮三层」——层数是计数不是尺寸；鞋长／鞋宽／鞋码／底厚全篇未给", "鞋通长实量＋足部特写", "能补·出门实量", "别支的数不能借（IC20 的 22cm 属大理沙坪）；③ 三项齐（桃红缎＋牛皮＋杏叶鞋叶）"),

    "b-zhoucheng-head-scarf": ("①", "②③ 齐；① 缺正面锚点（E-P045/046 斜侧、E-P047 背面，无正面、无严格侧）",
                               "补一张正面头帕近景，① 即由空白变区间，本格转部件级", "能补·一次拍摄",
                               "B 与 C 的分水岭就在这一格：C 认「44×15 可作区间」故开，B 不认"),
    "b-zhoucheng-top": ("③", "② 是全库仅两处「真双源」之一（IC22，tier 2＋）；① 由 blank 升为 band（正 Z23-30＋背 Z23-26，同人同场级，无 90° 侧）；③ 缺面料词，仍为空白",
                        "补一条带面料词的逐部件文本（② 与 ① 已经够到 band，缺的是 ③）＋一张侧身帧",
                        "能补·文本＋拍摄",
                        "① 升 band 后本格仍不开：B 要求「两项齐＋第三项有区间」，这里是 ① band ＋ ② pass ＋ ③ 空白，第三项不是区间。② 再硬也开不了"),
    "b-zhoucheng-apron": ("①③", "② 是另一处「真双源」（IC08，三源 tier 2＋，46–98 量级区间）；① 无围腰本体帧；③ 缺面料词",
                          "补围腰本体正＋侧帧＋一条面料文本", "能补·拍摄＋文本",
                          "同上。两个真双源格都被 ①③ 卡死，是本轮最该写进拍板材料的一句"),
    "b-zhoucheng-trouser": ("②③", "旧判「无帧」不确：① 现为 band（Z23-30 正面全身红绣裤＋Z23-26 背向裤口，无严格侧、裤细部 <400 px）；② 无 cm、③ 无面料词（G18）",
                            "裤长实量＋一张侧身帧＋一条逐部件文本", "能补·出门实量", "① 从空白变区间，但 ②③ 双空——按 B 判据「两项齐」还差两项"),
    "b-zhoucheng-shoe": ("②③", "旧判「无帧」不确：① 现为 band（Z23-12 脚部斜侧两只红绣鞋＋Z23-30 正面＋Z23-26 后跟，鞋底与固定法档内自注未见）；② 无 cm、③ 无文",
                         "鞋通长实量＋鞋底与固定法补拍＋一条逐部件文本", "能补·出门实量", "同上：① 有了区间，②③ 仍双空"),

    "b-xizhou-head": ("①②③", "零张支系专属实拍；R20-002 那句与周城共用，按独立性只计 1 份且已归周城",
                      "补 1 组同场次正＋侧（G10）＋喜洲专属逐部件文本", "能补·出门拍摄", "先补图，再谈口径"),
    "b-xizhou-top": ("①③", "② 有沙坪藏品卡单条（IC09/IC21，量法未说明）；① 零帧；③ 0/4",
                     "补图＋喜洲独立文本；量法须注明（G09）", "能补·拍摄＋文本", "只有 ②，且 ② 的量法未说明"),
    "b-xizhou-apron": ("①②③", "G09：围腰／裤／鞋无任何数值；IC07 的 74/95 属沙坪征集件、非喜洲专属", "补实量＋图＋文", "能补·出门",
                       "沙坪≠喜洲，别支的数不能借"),
    "b-xizhou-trouser": ("①②③", "无任何记录", "补实量＋图", "能补·出门", "空白"),
    "b-xizhou-shoe": ("①②③", "无任何记录", "补实量＋图", "能补·出门", "空白"),

    "b-fengyu-head": ("②", "③ 有（v2 未复核）；① 只有正面；② 只有「凤凰帽」定性命中，无任何 cm",
                      "实量头帕边长与冠高（G03）；同件另一面", "能补·出门实量", "数值最空的支系之一"),
    "b-fengyu-top": ("①②③", "领褂仅正面、无数值、无四要素", "补图＋实量＋文", "能补·出门", "三空"),
    "b-fengyu-apron": ("②", "围腰仅正面；无 cm（G02 建议先量围腰，最易对齐周城区间）", "实量围腰长宽＋图", "能补·出门实量", "② 是空白不是区间"),
    "b-fengyu-trouser": ("①②③", "无", "补", "能补·出门", "空白"),
    "b-fengyu-shoe": ("①②③", "无", "补", "能补·出门", "空白"),

    "b-dengchuan-head": ("②", "① 单场次；③ 有（D 级未复核）；② 无任何本支数值", "实量头帕（G05）＋第二面", "能补·出门实量",
                         "另有 4 张 yaml 缺 license_class（G22），只挡发布、不挡本格判定"),
    "b-dengchuan-top": ("①②③", "无", "补", "能补·出门", "空白"),
    "b-dengchuan-apron": ("①②③", "G04：无任何本支数值", "带尺实量一套常服", "能补·出门", "空白"),
    "b-dengchuan-trouser": ("①②③", "G08：连候选都没有", "补实拍＋数值", "能补·出门", "空白"),
    "b-dengchuan-shoe": ("①②③", "G08", "补实拍＋数值", "能补·出门", "空白"),

    "b-heqing-head-roundcap": ("①③", "② 有（帽檐 45／46／48 cm 单源）；① 无圆帽专属帧；③ 无圆帽文本",
                               "补圆帽正＋侧帧＋一条文本", "能补·拍摄＋文本", "帽檐径是三个值，本身也不是一个格"),
    "b-heqing-top": ("①②", "③ 只差一项面料词（G11）；② 三件套无 cm；① 无同件侧背",
                     "补一条带面料的逐部件文本＋衣长实量＋侧身帧", "能补·文本＋出门实量",
                     "补了面料词也只到 2/3，① 仍空 —— 这一格容易被误判为「马上能开」"),
    "b-heqing-apron": ("①③", "② 只有「方方二尺四左右」约数且尺制未标；① 全是平铺正面；③ 无本支围腰文本",
                       "补侧／背帧＋逐部件文本＋尺制注明", "能补·拍摄＋文本", "平铺正面帧不能当穿搭锚点"),
    "b-heqing-trouser": ("①②③", "G13：无 cm", "带尺实量", "能补·出门", "空白"),
    "b-heqing-shoe": ("①②③", "G13", "带尺实量", "能补·出门", "空白"),

    "b-lanping-head": ("①②③", "零张支系专属实拍、零条数值、零条逐部件文本（G01）", "先拿 1 张专属实拍＋1 条文本",
                       "能补·出门（当前为零）", "换任何口径都开不了"),
    "b-lanping-top": ("①②③", "同上", "同上", "能补·出门（当前为零）", "空白"),
    "b-lanping-apron": ("①②③", "同上", "同上", "能补·出门（当前为零）", "空白"),
    "b-lanping-trouser": ("①②③", "同上", "同上", "能补·出门（当前为零）", "空白"),
    "b-lanping-shoe": ("①②③", "同上", "同上", "能补·出门（当前为零）", "空白"),

    "b-jinhua-head": ("②", "IC04「4 尺见方」单条、尺制未标、无 cm；① 只有 45° 侧背（非 90°）；③ 0/4",
                      "实量并注明尺制（G15）＋补第二面", "能补·出门实量", "4 尺见方若不标尺制，折算区间可差 2 尺以上"),
    "b-jinhua-top": ("①②③", "G14：常服部件无任何 cm", "带尺实量一套常服", "能补·出门", "空白"),
    "b-jinhua-apron": ("①②③", "仅正面、无数值、无文", "补图＋实量", "能补·出门", "空白"),
    "b-jinhua-trouser": ("①②③", "无", "补", "能补·出门", "空白"),
    "b-jinhua-shoe": ("①②③", "无", "补", "能补·出门", "空白"),
}


# ---------------------------------------------------------------- 甸南成套组量目台账
# 上游 dn-suit.csv 的 measures 列**原样搬入**（一字不改），本表只加"量的是什么 / 量法注没注 /
# 是不是主尺寸 / 画的时候能不能用"四列判断。② 需要的正是这四列——B 的 ② 问的是"有没有可用数值"，
# 可用不可用取决于量的是不是主尺寸、量法注没注，而不取决于有几篇文章说了同一个数。
DN_META = {
    "DN-01": dict(cell_id="b-diannan-head-cap", main_dim="是（檐径／口径／厚三项都是主尺寸）",
                  quant_kind="直径／厚度／长宽／计数（60 道褶）",
                  usable="可作结构关系（两层、篾环夹层、两道辫子的宽窄比）；不得作标注值或比例尺",
                  note="量法全未注（内径／外径、含不含镶边与褶）；檐宽 7.5cm 是原文自己声明不入量目的推算"),
    "DN-02": dict(cell_id="b-diannan-top", main_dim="无（本件未给任何尺寸）",
                  quant_kind="无（只有「五色」颜色数）",
                  usable="无（无尺寸可画，只能画「五色花边叠接」这一层做法）",
                  note="衬衣只给袖口做法；长度、领型、襟式、面料、颜色原文均未提"),
    "DN-03": dict(cell_id="b-diannan-top", main_dim="否（无衣长；15 是两件之差，不是袖长）",
                  quant_kind="差值／宽度／配套件尺寸／花边宽度",
                  usable="只可作结构关系（袖比衬衣短、袖套套于袖外、花边四道宽窄次序）；不作标注值",
                  note="「齐大腿中部」是相对位置不是绝对长；袖套 22×25 未注围还是筒"),
    "DN-04": dict(cell_id="b-diannan-top", main_dim="否（站领高与肩窝都不是衣身主尺寸）",
                  quant_kind="领高／肩窝（口径不明）",
                  usable="只可作结构关系（大镶滚＋窄站领＋超大肩窝的宽窄对比）；不作标注值",
                  note="「肩窝 33」未注是肩宽、肩窝围还是两肩点距——口径不明，照录不推"),
    "DN-05": dict(cell_id="b-diannan-trouser", main_dim="否（10cm 是位置量，不是围度）",
                  quant_kind="位置量（自裤脚向上）",
                  usable="只可作结构关系（扎脚带束在下口以上一小段、裤形宽腰大裆）；不作标注值",
                  note="裤长／腰围／裆深／裤脚围／扎脚带规格原文全未提"),
    "DN-06": dict(cell_id="b-diannan-apron", main_dim="是（长、上口、下口三项都是主尺寸）",
                  quant_kind="平铺直线长宽",
                  usable="可作结构关系（上口与长同值／下口明显外张成梯形／两侧镶边占宽比例）；不作标注值",
                  note="未注是否含镶边、是否含褶；「长与上口同为 72」为原文并列给值，不作笔误处理"),
    "DN-07": dict(cell_id="b-diannan-apron", main_dim="否（把手与腰带是配件）",
                  quant_kind="长宽（把手／腰带）",
                  usable="只可作结构关系（双层把手比腰带宽而短、系时不紧束）；不作标注值",
                  note="「不紧束」是系法不是尺寸，且是对周城「紧紧束起」的直接反证"),
    "DN-08": dict(cell_id="b-diannan-apron", main_dim="否（方巾是佩饰，边长不是围腰主尺寸）",
                  quant_kind="边长／缘须长",
                  usable="只可作结构关系（对角叠成三角、别于围腰左上、缘须宽于缝份）；不作标注值",
                  note="别法（针别还是系别）未提"),
    "DN-09": dict(cell_id="b-diannan-shoe", main_dim="否（三层是层数，不是厚度或长宽）",
                  quant_kind="层数（计数）",
                  usable="只可作结构关系（三层底的层叠、船形轮廓、杏叶鞋叶位置）；不作标注值",
                  note="鞋长／鞋宽／鞋码／底厚原文全未给——这是 ② 在本格仍为空白的唯一原因"),
    "DN-10": dict(cell_id="（无格：首饰不在 5 部件轴内）", main_dim="否（丝径与链长都不是服饰主尺寸）",
                  quant_kind="线径／成形直径／链长／条数",
                  usable="不入本轮网格；首饰件不与服饰件合并计格",
                  note="10 件里只有这一件落在 5 部件轴之外，本轮不为它新开格（避免悄悄把 51 格变 52 格）"),
}


def load_dn_suit():
    """读上游 dn-suit.csv（measures 原样）与 passages.csv（书页／原句行号）。只读。"""
    with open(DN_SUIT, encoding="utf-8-sig", newline="") as f:
        suit = list(csv.DictReader(f))
    with open(DN_PASSAGES, encoding="utf-8-sig", newline="") as f:
        pas = {r["row_id"]: r for r in csv.DictReader(f)}
    out = []
    for r in suit:
        q = r["quote_row"]
        assert q in pas, "dn-suit 的 quote_row %s 在 passages.csv 里找不到" % q
        m = DN_META[r["dn_id"]]
        out.append(dict(
            dn_id=r["dn_id"], component=r["component"], cell_id=m["cell_id"],
            quote_row=q, book_page=pas[q]["book_page"],
            source="WS-H03《鹤庆文史资料》第3辑·谢嘉槐 1994（回忆年 1940s）·evidence_grade %s" % pas[q]["evidence_grade"],
            measures_orig=r["measures"], quant_kind=m["quant_kind"],
            measure_method_note=r["measure_method"],
            main_dim=m["main_dim"], usable_in_drawing=m["usable"], note=m["note"]))
    return out


def build():
    chk = load_checklist()
    ids = {c["cell_id"] for c in C}
    assert set(chk) == ids, "上游 checklist 与本表 cell_id 不一致：%s" % (set(chk) ^ ids)

    for c in C:
        r = chk[c["cell_id"]]
        c["c1_prev"] = c["c1"]                      # 上一轮的判定，留痕
        c["c1"] = r["c1_after"]                     # 主算：严格读法
        # alt：上游 alt_reading 里写明「→ pass」的才改读法，其余与主算同
        c["c1_alt"] = "pass" if "→ pass" in r["alt_reading"] else c["c1"]
        c["c1_change"] = r["change"]
        if c["cell_id"] in C1_BASIS_NEW:
            c["c1_basis"] = C1_BASIS_NEW[c["cell_id"]]
        c["c1_basis_src"] = ("one-frame-checklist.csv（c1_after＋basis）"
                             if c["cell_id"] in C1_BASIS_NEW else "one-frame-checklist.csv（c1_after）")
        c["c1_upstream_note"] = r["note"]

    for c in C:
        c.setdefault("c2_src", "—")
        c.setdefault("c2_group", "—")
        bcn = dict(BRANCHES)[c["branch"]]
        c["branch_cn"] = bcn
        c["met"] = sum(1 for k in ("c1", "c2", "c3") if c[k] == "pass")
        c["band"] = sum(1 for k in ("c1", "c2", "c3") if c[k] == "band")
        c["level"] = level_of(c["c1"], c["c2"], c["c3"])
        c["open"] = "是" if c["level"] in ("器物级", "部件级", "整套级") else "否"
        c["level_alt"] = level_of(c["c1_alt"], c["c2"], c["c3"])
        c["open_alt"] = "是" if c["level_alt"] in ("器物级", "部件级", "整套级") else "否"

    for c in C:
        c["branch_id"] = c.pop("branch")
        c["part_slot"] = c.pop("slot")
        c["part_cn"] = c.pop("part")
        c["c2_source"] = c.pop("c2_src")

    rows = sorted(C, key=lambda x: ([b for b, _ in BRANCHES].index(x["branch_id"]),
                                    ["head", "top", "apron", "trouser", "shoe"].index(x["part_slot"]),
                                    x["cell_id"]))

    with open(os.path.join(HERE, "b-cell-matrix.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=MATRIX_COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    def _b3_forbid(f):
        # 2026-12-26 拍板 B-3：四格一律不得作标注数值或比例尺（比例表暂缓）
        if "不得作标注数值" in f or "不得作为标注数值" in f:
            return f
        return f + "；B-3 定案：不得作标注数值或比例尺（比例表暂缓）"

    open_rows = []
    for c in rows:
        if c["open"] != "是":
            continue
        d = OPEN[c["cell_id"]]
        open_rows.append(dict(
            cell_id=c["cell_id"], branch_id=c["branch_id"], branch_cn=c["branch_cn"],
            part_slot=c["part_slot"], part_cn=c["part_cn"], variant=c["variant"], level=c["level"],
            source_class=d["source"], evidence_rows=d["evidence"], missing_item=d["missing"],
            figure_type=d["figure"], draw_allowed=d["allow"],
            draw_forbidden=_b3_forbid(d["forbid"]),
            landscape_risk="许可门：本格全部底图 internal-only 或授权未核，只能画、不能印（见 b-license-gate.md）",
            note=d["note"]))
    with open(os.path.join(HERE, "b-open-list.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=OPEN_COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(open_rows)

    blocked_rows = []
    for c in rows:
        if c["open"] == "是":
            continue
        stuck, fix, feas, note = FIX[c["cell_id"]][1:]
        failed = "+".join(k for k in ("c1", "c2", "c3") if c[k] != "pass")
        blocked_at = "+".join("%s%s" % (lab, "(band)" if c[v] == "band" else "")
                              for lab, v in zip("①②③", ("c1", "c2", "c3")) if c[v] != "pass")
        blocked_rows.append(dict(
            cell_id=c["cell_id"], branch_id=c["branch_id"], branch_cn=c["branch_cn"],
            part_slot=c["part_slot"], part_cn=c["part_cn"], variant=c["variant"],
            blocked_at=blocked_at, failed_items=failed, stuck_on_evidence=stuck,
            fix_needed=fix, fix_feasibility=feas, note=note))
    with open(os.path.join(HERE, "b-blocked.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=BLOCKED_COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(blocked_rows)

    # ---- 两套读法并列（51 格全表，不筛）
    two = []
    for c in rows:
        gap = "—"
        if c["level"] != c["level_alt"]:
            gap = "%s → %s" % (c["level"], c["level_alt"])
        elif c["c1"] != c["c1_alt"]:
            gap = "① %s → %s，级别不变" % (c["c1"], c["c1_alt"])
        two.append(dict(
            cell_id=c["cell_id"], branch_id=c["branch_id"], branch_cn=c["branch_cn"],
            part_slot=c["part_slot"], part_cn=c["part_cn"], variant=c["variant"],
            c1_strict=c["c1"], level_strict=c["level"], open_strict=c["open"],
            c1_alt=c["c1_alt"], level_alt=c["level_alt"], open_alt=c["open_alt"],
            change=c["c1_change"],
            alt_driver=chk[c["cell_id"]]["alt_reading"] or "（上游未给另一种读法）",
            reading_gap=gap))
    with open(os.path.join(HERE, "b-two-readings.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=TWO_COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(two)

    # ---- 甸南成套组量目台账（第三轮）
    dn_rows = load_dn_suit()
    with open(os.path.join(HERE, "b-diannan-metrics.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=DN_METRIC_COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(dn_rows)

    alt_rows = []
    ALT_TEXT = {
        "b-zhoucheng-head-crown": dict(
            figure="四视图（器物级；alt 读法下 ① 按 pass 计，但仍缺斜侧一帧 → G1.8 卡面不齐）",
            allow="四视图框架内可出正／侧／背三视图（Z23-30／Z23-27／Z23-26），斜侧缺帧不出；"
                  "可画冠体轮廓、层位与宽:高相对比例；图注写 single_source 与 u=17.4%",
            forbid="绝对尺寸数值（21.7／31.4／24.2 不作定型值）；冠围反推；绒球颗数（unknown）；"
                   "冠细部纹理的等距/对称推演（全身级、<400 px）；40×15 那件的塔形比例；把 Z23-25 当 0° 正面"),
    }
    for c in rows:
        if c["open_alt"] != "是":
            continue
        d = dict(OPEN[c["cell_id"]])
        d.update(ALT_TEXT.get(c["cell_id"], {}))
        alt_rows.append(dict(
            cell_id=c["cell_id"], branch_id=c["branch_id"], branch_cn=c["branch_cn"],
            part_slot=c["part_slot"], part_cn=c["part_cn"], variant=c["variant"], level=c["level_alt"],
            source_class=d["source"], evidence_rows=d["evidence"], missing_item=d["missing"],
            figure_type=d["figure"],
            draw_allowed=d["allow"], draw_forbidden=d["forbid"],
            landscape_risk="许可门：本格全部底图 internal-only 或授权未核，只能画、不能印（见 b-license-gate.md）",
            note="alt 读法：" + (chk[c["cell_id"]]["alt_reading"] or "（同主算）") + "｜" + d["note"]))
    with open(os.path.join(HERE, "b-alt-open-list.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=OPEN_COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(alt_rows)

    return rows, open_rows, blocked_rows, two, alt_rows, dn_rows


def check(rows, open_rows, blocked_rows, two, alt_rows, dn_rows):
    errs = []

    def need(cond, msg):
        if not cond:
            errs.append(msg)

    # 1 支系集与格数
    need(len(dict(BRANCHES)) == 9, "支系数≠9")
    need(len({r["branch_id"] for r in rows}) == 9, "矩阵支系集≠9")
    need(len(rows) == 51, "矩阵格数 %d≠51" % len(rows))
    need(len(rows) == len(open_rows) + len(blocked_rows), "开画+卡住 ≠ 总格数")
    need(len(open_rows) + len(blocked_rows) == 51, "开画+卡住 %d≠51" % (len(open_rows) + len(blocked_rows)))
    need(len({r["cell_id"] for r in rows}) == 51, "cell_id 有重复")

    # 2 头饰展开：15 格
    head = [r for r in rows if r["part_slot"] == "head"]
    need(len(head) == 15, "头饰列展开后 %d 格≠15" % len(head))
    for b in dict(BRANCHES):
        need(len([r for r in rows if r["branch_id"] == b and r["part_slot"] != "head"]) == 4,
             "%s 非头饰格≠4" % b)

    # 3 开画格：3 支 4 格；**器物级 0**、部件级 4、整套级 0
    need(len(open_rows) == 4, "开画格数 %d≠4" % len(open_rows))
    need(len({r["branch_id"] for r in open_rows}) == 3, "开画支数≠3")
    need(sorted({r["branch_id"] for r in open_rows}) == ["diannan", "heqing", "zhoucheng"], "开画支系不是周城/甸南/鹤庆")
    need(sum(1 for r in open_rows if r["level"] == "器物级") == 0, "器物级≠0（① 补挂后周城冠已降 band）")
    need(sum(1 for r in open_rows if r["level"] == "部件级") == 4, "部件级≠4")
    need(sum(1 for r in rows if r["level"] == "整套级") == 0, "整套级≠0")
    need(sum(1 for r in blocked_rows) == 47, "卡住格数≠47")

    # 3b ① 取值：pass 0 / band 7 / blank 44，且逐格等于上游 c1_after
    need(len([r for r in rows if r["c1"] == "pass"]) == 0, "① pass≠0")
    need(len([r for r in rows if r["c1"] == "band"]) == 7, "① band≠7")
    need(len([r for r in rows if r["c1"] == "blank"]) == 44, "① blank≠44")
    chk = load_checklist()
    for r in rows:
        need(r["c1"] == chk[r["cell_id"]]["c1_after"], "%s 的 ① 与上游 c1_after 不一致" % r["cell_id"])
    changed = sorted(r["cell_id"] for r in rows if r["c1_prev"] != r["c1"])
    need(changed == ["b-zhoucheng-head-crown", "b-zhoucheng-shoe", "b-zhoucheng-top", "b-zhoucheng-trouser"],
         "① 变动格集合异常：%s" % changed)

    # 3c alt 读法：器物级 1（周城冠）、部件级 3，开画仍 4 格
    need(len(alt_rows) == 4, "alt 开画格 %d≠4" % len(alt_rows))
    need(sum(1 for r in alt_rows if r["level"] == "器物级") == 1, "alt 器物级≠1")
    need(sum(1 for r in alt_rows if r["level"] == "部件级") == 3, "alt 部件级≠3")
    need([r["cell_id"] for r in alt_rows if r["level"] == "器物级"] == ["b-zhoucheng-head-crown"],
         "alt 器物级不是周城冠")
    need(len(two) == 51, "两套读法表行数≠51")

    # 4 与上一轮 by-branch-verdict 对齐
    with open(os.path.join(PROP, "by-branch-verdict.csv"), encoding="utf-8", newline="") as f:
        prev = list(csv.DictReader(f))
    need(len(prev) == 9, "上游 by-branch-verdict 行数≠9")
    need(sum(int(r["B_parts"]) for r in prev) == 4, "上游 B_parts 合计≠4")
    need(sorted(r["branch_id"] for r in prev if r["B_open"] == "是") == ["diannan", "heqing", "zhoucheng"],
         "上游 B 可开画支系与本轮不一致")

    # 5 单源 / 真双源
    src = {r["cell_id"]: r["c2_source"] for r in rows}
    open_src = [src[r["cell_id"]] for r in open_rows]
    need(open_src.count("单源") == 4, "开画格单源数 %d≠4" % open_src.count("单源"))
    need(open_src.count("真双源") == 0, "开画格里出现真双源")
    dual = [k for k, v in src.items() if v == "真双源"]
    need(sorted(dual) == ["b-zhoucheng-apron", "b-zhoucheng-top"], "真双源格集合异常：%s" % dual)
    need(all(next(r for r in rows if r["cell_id"] == k)["open"] == "否" for k in dual),
         "真双源格不应开画（本轮实测两格都被 ①③ 卡住）")

    # 6 严格量：不得出现 ready / publishable / strict 被置 1
    for r in open_rows + blocked_rows:
        for k, v in r.items():
            need("ready=1" not in str(v) and "publishable=1" not in str(v), "出现 ready/publishable=1")

    # 7 卡住格每条都有「补什么」与可行性，且可行性取值在册
    feas_ok = {"能补·文本（注明尺制）＋出门实量", "能补·出门实量", "能补·出门实拍（一张即可）", "能补·一次拍摄",
               "能补·文本＋拍摄", "能补·拍摄＋文本", "能补·出门拍摄", "能补·拍摄＋出门实量",
               "能补·出门", "能补·出门（当前为零）", "能补·文本＋出门实量"}
    for r in blocked_rows:
        need(bool(r["fix_needed"].strip()), "%s 缺「补什么」" % r["cell_id"])
        need(r["fix_feasibility"] in feas_ok, "%s 可行性取值不在册：%s" % (r["cell_id"], r["fix_feasibility"]))
        need(bool(r["stuck_on_evidence"].strip()), "%s 缺「卡在哪条证据」" % r["cell_id"])

    # 8 分母关系：②③ 本轮未动；净新 0
    need(len([r for r in rows if r["c3"] == "pass"]) == 16, "③ 通过格 %d≠16" % len([r for r in rows if r["c3"] == "pass"]))
    need(len([r for r in rows if r["c2"] != "blank"]) == 11, "② 有数格 %d≠11" % len([r for r in rows if r["c2"] != "blank"]))

    # 9 第三轮：甸南成套组 = 1 个来源组，不得变成 10 条独立源；格数/级别一格不动
    need(len(dn_rows) == 10, "dn-suit 行数 %d≠10" % len(dn_rows))
    need([r["dn_id"] for r in dn_rows] == ["DN-%02d" % i for i in range(1, 11)], "dn_id 序列异常")
    dn_cells = [r["cell_id"] for r in dn_rows]
    need(dn_cells.count("（无格：首饰不在 5 部件轴内）") == 1, "dn-suit 里应有且仅有 1 件（首饰）不入格")
    in_cell = [c for c in dn_cells if c.startswith("b-")]
    need(sorted(set(in_cell)) == ["b-diannan-apron", "b-diannan-head-cap", "b-diannan-shoe",
                                  "b-diannan-top", "b-diannan-trouser"],
         "dn-suit 落到的格集合异常：%s" % sorted(set(in_cell)))
    for r in dn_rows:
        need(bool(r["measures_orig"].strip()), "%s 的量目是空的" % r["dn_id"])
        # 量目台账里不得出现任何"独立源""第二源"一类措辞（成套组=1 个来源组）
        for bad in ("独立源", "第二源", "真双源"):
            need(bad not in r["usable_in_drawing"] and bad not in r["note"],
                 "%s 的台账里出现「%s」，成套组不得被拆成独立源" % (r["dn_id"], bad))
    dn5 = [r for r in rows if r["branch_id"] == "diannan"
           and r["cell_id"] in in_cell]
    need(len(dn5) == 5, "甸南落格数 %d≠5" % len(dn5))
    for r in dn5:
        need(r["c2_source"] in ("单源", "—"),
             "%s 的 ② 源被记成 %s——成套组不得升为双源" % (r["cell_id"], r["c2_source"]))
        need("一套 10 件" in r["c2_group"], "%s 的 c2_group 未写明「一套 10 件＝1 个来源组」" % r["cell_id"])
        need(r["c3"] == "pass", "%s 的 ③ 应为 pass（三项齐）" % r["cell_id"])
    # 级别一格不动：甸南只有 head-cap 开画，且仍是部件级
    dn_open = [r for r in open_rows if r["branch_id"] == "diannan"]
    need([r["cell_id"] for r in dn_open] == ["b-diannan-head-cap"], "甸南开画格异常")
    need(dn_open[0]["level"] == "部件级", "甸南盘盘帽级别≠部件级")
    # ① 不受文本影响：甸南五格的 ① 与上游 c1_after 一致（已在上文逐格断言），此处只再确认 head-cap 仍是 band
    need(next(r for r in rows if r["cell_id"] == "b-diannan-head-cap")["c1"] == "band",
         "甸南盘盘帽 ① 被文本带跑了（应为 band）")

    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="写完再跑断言")
    a = ap.parse_args()
    rows, op, bl, two, alt, dn = build()
    print("OK b-cell-matrix %d 行 / b-open-list %d 行 / b-blocked %d 行 / b-two-readings %d 行 / "
          "b-alt-open-list %d 行 / b-diannan-metrics %d 行"
          % (len(rows), len(op), len(bl), len(two), len(alt), len(dn)))
    if a.check:
        errs = check(rows, op, bl, two, alt, dn)
        if errs:
            print("FAIL")
            for e in errs:
                print("  -", e)
            return 1
        print("OK 断言全过：51 格 / ① 0-7-44 / 主算开 4 格(器物级 0·部件级 4) / alt 开 4 格(器物级 1) / "
              "卡 47 / 3 支 / 单源 4 真双源 0 / 整套级 0 / 甸南成套组 10 件=1 来源组")
    return 0


if __name__ == "__main__":
    sys.exit(main())
