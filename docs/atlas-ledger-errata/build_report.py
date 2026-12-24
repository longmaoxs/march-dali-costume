#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""atlas-ledger-errata · 勘误建议表构建脚本（只读产出，不改旧账、不推图）

运行：python3 build_report.py
产出（同目录）：
  errata.csv        对象一：云龙黑布帕旧卡字段级处置建议
  conflicts.csv     对象二：多层头巾「最上层颜色」两说 + 同句丛线色不一致
  quantity.csv *    对象三：巡展数量多口径逐条溯源（并入 conflicts.csv 的 Q- 行）
  sources.csv       出处台账（逐字原文 + 证据层级 + 本轮复核状态）
  offline-report.html  单文件离线报告（无外链、无图片，断网可读）

设计约束：
  1) 全部结论必须带出处原文与证据层级；「已可核 / 仍待核」逐条标注。
  2) 不据外观补写：照片只用于「有无垂布须」这类可见观察，不用于推断长度、颜色词、婚否标记。
  3) 不改旧卡、不改文案、不生成/推送图片；本脚本只写本目录内 5 个文件。
  4) HTML 无外部字体/脚本/图片，1280 与 390 双视口自适应（窄屏切换为卡片式）。
"""

import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD_DATE = "2026-12-24"

# --------------------------------------------------------------------------
# 一、对象一 · 云龙黑布帕旧卡字段（10 条）
# --------------------------------------------------------------------------
ERRATA_FIELDS = [
    ("errata_id", "errata_id"),
    ("object", "对象"),
    ("branch", "支系"),
    ("field_path", "字段路径"),
    ("old_value", "旧值（旧卡／旧文案）"),
    ("old_src", "旧依据"),
    ("old_conf", "旧置信"),
    ("action", "建议处置"),
    ("new_status", "建议状态"),
    ("basis_chain", "依据链（逐条可查）"),
    ("evidence_tier", "证据层级"),
    ("verify_state", "可核状态"),
    ("checked_at", "复核日期"),
    ("downstream", "影响到的下游"),
    ("note", "备注／回填条件"),
]

PACK = "01-evidence/packs/P-2026-1201-yunlong-heibupa"
DOWN_COMPONENT = "02-form/components/head/head-yunlong-heibupa.yaml"
DOWN_AFFECTED = (
    "02-form/branches/yunlong-heibupa.yaml；"
    + DOWN_COMPONENT
    + "；"
    + PACK
    + "/claim-sheet.md＋pack.yaml（verdict.drawable: true）；"
    "01-evidence/negative/N-002.yaml（判别依据反用本字段）；"
    "02-form/subjects/subj-yunlong-heibupa-bride-head.yaml；"
    "02-form/outfits/yunlong-heibupa/bride.yaml；"
    "04-package/registry/fig-yunlong-heibupa-card-v0.yaml ＋ archive/legacy/cards-v0/06-yunlong-heibupa.png（v0 卡已按旧字段出图）；"
    "docs/copy/文案_小红书_第1辑.md 第 35 行（拟发布正文）；"
    "docs/branches-report.md 第 176／250／263 行（「全库用露顶标婚否最清晰一例」的横向论证）；"
    "docs/coverage-matrix.md 第 46／75 行（「露顶必须看背面」的补拍计划）；"
    "build/atlas-index/*.csv（生成物，须在本轮修订后重生成）；"
    "文献条目：01-evidence/literature/E-L010.yaml、E-L009.yaml（摘记自注「原句待补」，须回原文或改记 pending）；"
    "docs/atlas-branch-history-p1/literature.tsv BHP1-016／BHP1-038（negative 复核条目）；"
    "01-evidence/literature/excerpts/E-L021.md、E-L022.md（云龙他支条目，串支风险源）"
)

ERRATA_ROWS = [
    {
        "errata_id": "E-01",
        "object": "对象一·云龙黑布帕旧卡",
        "branch": "yunlong-heibupa",
        "field_path": "head.form.cloth →「头巾长二丈四尺」",
        "old_value": "长二丈四尺",
        "old_src": "E-L010（S010 网易《大理山地白族服饰太惊艳了》）",
        "old_conf": "recorded",
        "action": "撤回",
        "new_status": "从字段删除；如需留线索，只能进 note：「数值或系鹤庆松桂／北衙条串入，非云龙实测」",
        "basis_chain": (
            "① SRC-13（S010 原页）2026-12-24 复核可达：正文只述关坪乡关坪村（杨忠莲、字龙飞）与围腰工艺，"
            "全篇无「二丈四尺」字样；② SRC-14（E-L009／S012 大理融媒）云龙段亦只到「云龙县关坪……玫粉、亮绿、墨黑撞色」，无尺寸；"
            "③ N-002（2026-12-02，settled）已判「关坪深色小体量包头」与黑布帕不是同一形制，故 ①② 均不构成本支尺寸依据；"
            "④ 库内「二丈四尺」另见 SRC-16 中国文物网 2011：「松桂、北衙妇女用2丈4尺黑布包成尖尖头，象征一年24个节令」——同型数值、同型语义（节令数），归属鹤庆；"
            "⑤ SRC-15 州政府 2026 记太邑「一丈二尺长的黑布」——三处数字同族，最易串支。"
        ),
        "evidence_tier": "B（媒体专题）／阴性：原文不支撑",
        "verify_state": "已可核（原页已读，确无此句）",
        "checked_at": BUILD_DATE,
        "downstream": DOWN_AFFECTED,
        "note": "回填门槛：云龙县志（1992）白族风俗节正文、云龙县文化馆／大理州博云龙关坪藏品量体记录，任一到手方可恢复数值；不得据照片估长。",
    },
    {
        "errata_id": "E-02",
        "object": "对象一·云龙黑布帕旧卡",
        "branch": "yunlong-heibupa",
        "field_path": "head.form.cloth →「宽一尺」",
        "old_value": "宽一尺",
        "old_src": "E-L010",
        "old_conf": "recorded",
        "action": "撤回",
        "new_status": "删除；与 E-01 合并为「尺寸条待核」空白",
        "basis_chain": "同 E-01 ①②③；另：全库无黑布帕布幅宽度量体记录，关坪展板（SRC-17）与实拍（SRC-19）均无标尺。",
        "evidence_tier": "B／阴性：原文不支撑",
        "verify_state": "已可核（原页已读，确无此句）",
        "checked_at": BUILD_DATE,
        "downstream": DOWN_AFFECTED,
        "note": "「宽一尺」与「折两寸宽」（E-05）成对出现，一并撤／降，避免留半句造成自洽错觉。",
    },
    {
        "errata_id": "E-03",
        "object": "对象一·云龙黑布帕旧卡",
        "branch": "yunlong-heibupa",
        "field_path": "head.form.cloth →「两端编网状纹」",
        "old_value": "两端编网状纹",
        "old_src": "E-L010",
        "old_conf": "recorded",
        "action": "撤回",
        "new_status": "删除；纹样描述不入卡，除非得实物近景",
        "basis_chain": (
            "同 E-01；④ 补：库内「网状纹」类描述仅见 E-L022 云龙山区少女服「串珠飘带」与桂博展板「白流苏／珠串」（SRC-17），均非布端织纹；"
            "「两端编网状纹」在库内无第二处出处。"
        ),
        "evidence_tier": "B／阴性：原文不支撑",
        "verify_state": "已可核（原页已读，确无此句）",
        "checked_at": BUILD_DATE,
        "downstream": DOWN_AFFECTED,
        "note": "工艺类字段（编／织／挑）最忌二手转写；须见布端原物或高清局部。",
    },
    {
        "errata_id": "E-04",
        "object": "对象一·云龙黑布帕旧卡",
        "branch": "yunlong-heibupa",
        "field_path": "head.form.cloth →「留二尺长须」",
        "old_value": "留二尺长须",
        "old_src": "E-L010",
        "old_conf": "recorded",
        "action": "降级为未证",
        "new_status": "改 provisional：只留「有垂落布须（长度未测）」，删「二尺」数值，标 photo-inferred",
        "basis_chain": (
            "① 文献侧同 E-01，无「二尺」；② 可见观察侧：SRC-19（E-P006，来自 S010 同一篇文章的网图，internal-only）"
            "可见包头后侧有垂落布须至肩下——此点属「有无」层面的可见观察，可用；③ 「二尺」为量化值，无标尺、无侧面／背面照，"
            "按 00-standards/01-evidence「单张照片不得外推整体形制」不得成立。"
        ),
        "evidence_tier": "B（媒体图，C 位可分发性）／仅「有无」可采",
        "verify_state": "已可核（图在库内；量化值仍待核）",
        "checked_at": BUILD_DATE,
        "downstream": DOWN_AFFECTED,
        "note": "若后续拍到侧／背＋标尺，可升级为 measured；现阶段不得在文案写「二尺」。",
    },
    {
        "errata_id": "E-05",
        "object": "对象一·云龙黑布帕旧卡",
        "branch": "yunlong-heibupa",
        "field_path": "head.form.fold →「折成约两寸宽，裹成宽扁包头」",
        "old_value": "折约两寸宽，裹成宽扁包头，须垂肩",
        "old_src": "E-P006（实拍判读，inferred）",
        "old_conf": "inferred",
        "action": "降级为未证",
        "new_status": "保留「宽扁包头＋垂须」为 provisional 观察；删「两寸」；注明「据单张正面网图估读，非量测」",
        "basis_chain": (
            "① 该字段本即 inferred，非文献；② 图源为 SRC-13／SRC-19，同属关坪一文，支系归属未定（N-002）；"
            "③ 全库黑布帕照片仅剩此 1 张（pack.yaml verdict.limits 自述），无侧面／背面、无正面近景标尺。"
        ),
        "evidence_tier": "B（照片，inferred）",
        "verify_state": "已可核（图在库内）／字段值仍待核",
        "checked_at": BUILD_DATE,
        "downstream": DOWN_AFFECTED,
        "note": "「宽扁」这一形态描述本身仍可用作待核线索，但须与「两寸」数值脱钩。",
    },
    {
        "errata_id": "E-06",
        "object": "对象一·云龙黑布帕旧卡",
        "branch": "yunlong-heibupa",
        "field_path": "head.form.young →「未婚不露顶，整块包住头发」",
        "old_value": "未婚不露顶，整块包住头发",
        "old_src": "E-L009（S012 腾讯新闻·大理新娘服饰）",
        "old_conf": "recorded",
        "action": "撤回",
        "new_status": "删除；婚否标记体系整条退出形制参数（见 E-07）",
        "basis_chain": (
            "① SRC-14（S012 原页）2026-12-24 可核：云龙部分只有「云龙县关坪……白族新娘服饰保留着古朴的原生形态」＋"
            "「玫粉、亮绿、墨黑撞色」，无「露顶／不露顶」；② E-L009 摘记自注「原句待补」，即以 excerpts 状态不足以支撑 recorded；"
            "③ 旧卡把「云龙」段直接挂到黑布帕，而原文云龙段指向关坪，N-002 已判不同形制。"
        ),
        "evidence_tier": "B／阴性：原文不支撑",
        "verify_state": "已可核（原页已读，确无此句）",
        "checked_at": BUILD_DATE,
        "downstream": DOWN_AFFECTED,
        "note": "此字段与 E-07 是一对，须同进同退；单独留一半会读成「未婚不露顶、婚后未知」。",
    },
    {
        "errata_id": "E-07",
        "object": "对象一·云龙黑布帕旧卡",
        "branch": "yunlong-heibupa",
        "field_path": "head.form.married →「婚后露顶，发分红绳两半分盘头顶」",
        "old_value": "婚后露顶，发分红绳两半分盘头顶，黑网布套住发饰",
        "old_src": "E-L010",
        "old_conf": "recorded",
        "action": "撤回",
        "new_status": "删除；「露顶标婚否」不得再作为本支论证点",
        "basis_chain": (
            "① 文献侧同 E-01，无「露顶」「红绳」「黑网布」；② 可见侧：E-P006 为关坪来源单张正面，且 00-standards 明令不得据单张照片外推"
            "（本案连「露顶与否」都需背面照，docs/coverage-matrix 已记「黑布帕露顶必须看背面，一张也没有」）；"
            "③ 若据外观断言，即违反本任务「不得据外观补写」。"
        ),
        "evidence_tier": "B／阴性：原文不支撑",
        "verify_state": "已可核（原文与照片均不支撑）",
        "checked_at": BUILD_DATE,
        "downstream": DOWN_AFFECTED,
        "note": "撤回后 docs/branches-report 第 263 行「四条支系各自编码婚否」的横向论证需改写为三条，或另找可核例。",
    },
    {
        "errata_id": "E-08",
        "object": "对象一·云龙黑布帕旧卡",
        "branch": "yunlong-heibupa",
        "field_path": "head.form.married →「黑网布套住发饰」",
        "old_value": "黑网布套住发饰",
        "old_src": "E-L010",
        "old_conf": "recorded",
        "action": "撤回",
        "new_status": "删除",
        "basis_chain": (
            "同 E-07；另：库内「黑网布／黑丝网」只见于海东（docs/copy 第 26 行「婚后挽髻、罩黑丝网」）与甸南黑纱帽，"
            "均属他支，不得横移。"
        ),
        "evidence_tier": "B／阴性：原文不支撑",
        "verify_state": "已可核",
        "checked_at": BUILD_DATE,
        "downstream": DOWN_AFFECTED,
        "note": "同类构件在他支成立，不等于本支成立——这是本库最常见的串支路径，需在评审清单里单列一条。",
    },
    {
        "errata_id": "E-09",
        "object": "对象一·云龙黑布帕旧卡",
        "branch": "yunlong-heibupa",
        "field_path": "head.form.married →「银双尖簪横插、钗下挂彩珠」",
        "old_value": "银双尖簪横插、钗下挂彩珠",
        "old_src": "E-L010",
        "old_conf": "recorded",
        "action": "撤回",
        "new_status": "删除；「银双尖簪」降为「无出处线索」，不入卡",
        "basis_chain": (
            "① 文献侧同 E-01；② 2026-12-24 以「双尖簪 白族 云龙 黑布帕」公开检索，命中结果全为电商／古玩条目（SRC-20，C 级，且非民族志叙述），"
            "无志书、民族志或馆藏著录；③ 库内唯一出处即旧卡自身（循环引证）。"
        ),
        "evidence_tier": "C（检索所得仅电商）／阴性",
        "verify_state": "已可核（本轮检索确认无文本来源）",
        "checked_at": BUILD_DATE,
        "downstream": DOWN_AFFECTED,
        "note": "首饰类字段须以馆藏号或佩戴原照为准；「双尖簪」是西南通名，无法凭形状归支。",
    },
    {
        "errata_id": "E-10",
        "object": "对象一·云龙黑布帕旧卡",
        "branch": "yunlong-heibupa",
        "field_path": "head.form.elder →「老年黑布帽（无专条，依当地老妇通用款）」",
        "old_value": "老年黑布帽（依当地老妇通用款）",
        "old_src": "无（卡内自注无专条）",
        "old_conf": "inferred（卡内已披露）",
        "action": "保留待核",
        "new_status": "保留，但卡面须写死 inferred＋「无专条」；文案保留现有自述句（「文献里没有单条记载」）",
        "basis_chain": (
            "① 该字段已自注无专条，属诚实推断，非伪引；② 与 E-06／E-07 不同，它没有冒用某条文献；"
            "③ 但下游 v0 卡把它画成定稿，故仍须标注。"
        ),
        "evidence_tier": "无（推断）",
        "verify_state": "仍待核（需老年档实物或口述 ≥2 例）",
        "checked_at": BUILD_DATE,
        "downstream": "04-package/registry/fig-yunlong-heibupa-card-v0.yaml（老年一档）；" + DOWN_AFFECTED,
        "note": "处置优先级最低：不撤回，但要在评审清单里保持「红字」。",
    },
]

# --------------------------------------------------------------------------
# 二、对象二 · 多层头巾冲突（2 组）
# --------------------------------------------------------------------------
CONFLICT_FIELDS = [
    ("conflict_id", "conflict_id"),
    ("topic", "议题"),
    ("claim_a", "说法 A"),
    ("src_a", "A 出处"),
    ("quote_a", "A 原文（逐字）"),
    ("link_a", "A 链接"),
    ("state_a", "A 本轮状态"),
    ("claim_b", "说法 B"),
    ("src_b", "B 出处"),
    ("quote_b", "B 原文（逐字）"),
    ("link_b", "B 链接"),
    ("state_b", "B 本轮状态"),
    ("verdict", "当前结论"),
    ("verdict_basis", "结论依据"),
    ("discriminator", "判别所需材料"),
    ("downstream", "影响下游"),
    ("verify_state", "整组可核状态"),
]

MULTI_DOWN = (
    "02-form/components/head/head-jianchuan-sanhe.yaml（elder／married／tails／层数体系）；"
    "02-form/components/head/head-lijiang-jiuhe.yaml（「最外覆深蓝挑花布」）；"
    "04-package/registry/fig-jianchuan-sanhe-card-v0.yaml ＋ archive/legacy/cards-v0/02-jianchuan-sanhe.png；"
    "docs/copy/文案_小红书_第1辑.md 第 23 行（剑川叠帕段）；"
    "docs/branches-report.md 第 164 行（三河条）"
)

CONFLICT_ROWS = [
    {
        "conflict_id": "C-01",
        "topic": "多层头巾·最上一层颜色（剑川三河／丽江九河）",
        "claim_a": "最上边一层定为蓝色，挑制白花",
        "src_a": "SRC-01／SRC-02 大理市人民政府《大理白族服饰》（2017-01-06）",
        "quote_a": (
            "「多层头巾。流行于剑川三河、丽江九河等地……无论层数多寡，最上边一层定为蓝色，挑制白花。"
            "老年人头巾层数减至三五层，以黑线挑花。」（同页「白族头饰」条："
            "「少妇以蓝布挑花头巾为饰，老年妇女则以黑布头巾为饰。」）"
        ),
        "link_a": "https://www.yndali.gov.cn/dlsrmzf/c103383/pc/content/1981555781886119936/content_1981555781886119936.html",
        "state_a": "已可核（2026-12-24 全文已读）",
        "claim_b": "最上边一层定为黑色，挑制白花",
        "src_b": "SRC-03 红河州博物馆《小微展厅……（之一）》（2022-07-14，微信）",
        "quote_b": "「无论层数多寡，最上边一层定为黑色，挑制白花。」（现存形态为微信检索索引摘要，原文页未读）",
        "link_b": "http://mp.weixin.qq.com/s?__biz=MzA3NjgwODY5OQ==&mid=2649700845&idx=4&sn=f041f90529c17a483c0b56f6ec3c075f",
        "state_b": "仍待核（2026-12-24 访问被合规限制拦截；库内仅有索引摘要，无截图）",
        "verdict": "暂不择一：两说相反且各自成句；A 已达可核原文，B 未达原文。形制参数继续留空，对比表并列两说。",
        "verdict_basis": (
            "① A 系政府文化条目（A 级），但条目本身未注调查依据与撰稿人；② B 为馆方公众号展文，"
            "与 A 逐字同构（仅蓝↔黑一字之差），高度疑似同一底稿的两版或转写讹；③ 无实物可判，故不裁。"
        ),
        "discriminator": (
            "① 三河、九河各 ≥2 例「顶层俯视＋层序剖面」实物照，须注明档位（婚否／年龄）与采集地；"
            "② 红河展原展板照片或该篇展文原文，确认「黑色」指哪一村、哪一档；"
            "③ 大理市政府条目的撰稿依据（原稿／所本专著／调查人）；"
            "④ 传承人口述（九河龙应村王四和、中和村王志先；三河一侧待补）；"
            "⑤ 省博 2020 展 7 支与大理州博巡展逐套目录的藏品号＋采集地＋年代，用于把「层/色」落到具体物件。"
        ),
        "downstream": MULTI_DOWN,
        "verify_state": "一半已可核（A）／一半仍待核（B）",
    },
    {
        "conflict_id": "C-02",
        "topic": "多层头巾·老年档挑花线色（同句丛内的第二处不一致）",
        "claim_a": "老年人头巾层数减至三五层，以黑线挑花",
        "src_a": "SRC-01 大理市人民政府《大理白族服饰》（2017-01-06）",
        "quote_a": "「老年人头巾层数减至三五层，以黑线挑花。」",
        "link_a": "https://www.yndali.gov.cn/dlsrmzf/c103383/pc/content/1981555781886119936/content_1981555781886119936.html",
        "state_a": "已可核（全文已读）",
        "claim_b": "老年三至五层，「边挑白花线」／「只挑白花线」",
        "src_b": "02-form/components/head/head-jianchuan-sanhe.yaml（src E-L004，原句待补）；docs/copy/文案_小红书_第1辑.md 第 23 行",
        "quote_b": "卡：「elder: 老年三至五层，边挑白花线」；文案：「老年三到五层、只挑白花线」",
        "link_b": "（库内文件，无外链；摘要见 docs/atlas-branch-history-p1/gaps-update.md G-21 同句丛）",
        "state_b": "库内文本；其所引 E-L004 摘记自注「原句待补」",
        "verdict": "可判：按可核原文改为「以黑线挑花」。B 的「白花线」在 A 原文中无对应字句，属转写／改写偏差。",
        "verdict_basis": "A 级政府条目逐字为「黑线挑花」；B 未给出原文而摘记本身待补；两处并非「两说」，是同一句的错记。",
        "discriminator": "无需新实物即可改；但「黑线挑花」是黑线在黑底、还是黑线勾白花，须实物放大照方能说清（另案）。",
        "downstream": MULTI_DOWN + "；docs/branches-report.md 第 164 行同句",
        "verify_state": "已可核（原文已读，可判）",
    },
]

# --------------------------------------------------------------------------
# 三、对象三 · 巡展数量多口径（8 条，并入 conflicts.csv 的 Q- 行）
# --------------------------------------------------------------------------
QUANTITY_FIELDS = CONFLICT_FIELDS
QUANTITY_ROWS = [
    {
        "conflict_id": "Q-01",
        "topic": "数量口径·65",
        "claim_a": "65 件套",
        "src_a": "SRC-06 大理州博物馆官网·丽江展讯（2019-01-10）",
        "quote_a": "「此次展览展示出大理州博物馆精心挑选的白族服饰65件套……由白族服饰、白族服饰的新发展、白族首饰、白族婴儿头饰、白族绣件等十个部分的内容组成」",
        "link_a": "http://www.dlzbwg.cn/getArticle.go?genre=%E5%B1%95%E8%A7%88&key=%E6%96%B0%E5%B1%95%E9%A2%84%E5%91%8A&id=89",
        "state_a": "已可核（2026-12-24 全文已读）",
        "claim_b": "同展无第二说",
        "src_b": "—",
        "quote_b": "—",
        "link_b": "—",
        "state_b": "—",
        "verdict": "展次＝2019-01-10～02-28 丽江市博物院；统计对象＝白族服饰「件套」，另分十个部分（首饰／婴儿头饰／绣件在十部分内，未另计件数）。",
        "verdict_basis": "馆方展讯原句，单一来源但为馆方一手稿。",
        "discriminator": "需该展逐套清单以确认「65 件套」中套／件比例。",
        "downstream": "docs/atlas-branch-history/README.md（馆藏「大理州博 28 套」条）；docs/atlas-branch-history*/literature-by-branch.tsv MUS-18；p1 G-22／R-P1-5",
        "verify_state": "已可核",
    },
    {
        "conflict_id": "Q-02",
        "topic": "数量口径·70 余",
        "claim_a": "70 余件（套）＋30 余块展牌",
        "src_a": "SRC-07 大理州博物馆官网·鄂州展讯（2019-12-18）",
        "quote_a": "「此次展览展出大理白族自治州博物馆馆藏精品白族服饰70余件（套），辅以30余块展牌」",
        "link_a": "http://www.dlzbwg.cn/getArticle.go?genre=%E5%B1%95%E8%A7%88&key=%E6%96%B0%E5%B1%95%E9%A2%84%E5%91%8A&id=37",
        "state_a": "已可核（2026-12-24 全文已读）",
        "claim_b": "同展无第二说",
        "src_b": "—",
        "quote_b": "—",
        "link_b": "—",
        "state_b": "—",
        "verdict": "展次＝2019-12-18 起（展期两月）鄂州市博物馆；统计对象＝馆藏精品白族服饰「件套」；「30 余块」计的是展牌，不是服饰，两个数字不可相加。",
        "verdict_basis": "馆方展讯原句；单位不同（件套 vs 块）。",
        "discriminator": "展牌数是否为十部分之展板总数，需展陈清单。",
        "downstream": "同上（G-22／R-P1-5）",
        "verify_state": "已可核",
    },
    {
        "conflict_id": "Q-03",
        "topic": "数量口径·30（大理州博口径）",
        "claim_a": "30 件套＋绣件饰品 80 余件",
        "src_a": "SRC-08 大理文旅网转大理州博公众号（2022-07-16，作者代汪媛）",
        "quote_a": "「本次展览以实物、图文和视频相结合的形式展出白族服饰30件套、绣件饰品80余件」",
        "link_a": "http://www.daliwenlv.com/p/4758.html",
        "state_a": "已可核（2026-12-24 全文已读）",
        "claim_b": "30 套＋绣件、首饰等 130 多件套（红河州博口径）",
        "src_b": "SRC-03 红河州博公众号（2022-07-14，索引）",
        "quote_b": "「展出了由大理州博物馆经过精心挑选的各地白族套装服饰30套，绣件、首饰等130多件套」",
        "link_b": "http://mp.weixin.qq.com/s?__biz=MzA3NjgwODY5OQ==&mid=2649700845&idx=4&sn=f041f90529c17a483c0b56f6ec3c075f",
        "state_b": "仍待核（仅索引摘要）",
        "verdict": "展次＝2022-07-14～09-12 红河州博物馆（六部分：美丽大理／白族简介／节庆大理／白族服饰／白族刺绣／大理扎染工艺）。服饰「30 套」两方一致；差异在附件：80 余件（绣件）vs 130 多件套（绣件＋首饰）。",
        "verdict_basis": "两方均为公开文本，一方可核、一方索引；同展同套数、附件口径不同。",
        "discriminator": "红河展展签照片／点交清单；首饰是否单列。",
        "downstream": "同上；另 02-form 相关支系卡的「馆藏 30 套」类表述",
        "verify_state": "一半已可核／一半仍待核",
    },
    {
        "conflict_id": "Q-04",
        "topic": "数量口径·30＋130 余（红河州博）",
        "claim_a": "30 套＋130 多件套",
        "src_a": "SRC-03 红河州博微信公众号（索引）",
        "quote_a": "「各地白族套装服饰30套，绣件、首饰等130多件套」",
        "link_a": "http://mp.weixin.qq.com/s?__biz=MzA3NjgwODY5OQ==&mid=2649700845&idx=4&sn=f041f90529c17a483c0b56f6ec3c075f",
        "state_a": "仍待核（原页被合规限制拦截，仅索引）",
        "claim_b": "Q-03 的大理州博口径（30 件套＋80 余件）",
        "src_b": "SRC-08 大理文旅网（2022-07-16）",
        "quote_b": "「展出白族服饰30件套、绣件饰品80余件」",
        "link_b": "http://www.daliwenlv.com/p/4758.html",
        "state_b": "已可核",
        "verdict": "单列一行备查：在原文到手前不得引用「130 多件套」，也不得把它改写成「130 套」。",
        "verdict_basis": "索引口径与可核口径差 50 余件，疑为首饰计入与否。",
        "discriminator": "同上（点交清单／展签照）。",
        "downstream": "同上",
        "verify_state": "仍待核",
    },
    {
        "conflict_id": "Q-05",
        "topic": "数量口径·28",
        "claim_a": "28 套",
        "src_a": "SRC-09 大理文旅网转大理州博（2023-01-29，作者刘榕杉）",
        "quote_a": "「大理州博物馆精选了28套传统白族服饰参加展演」",
        "link_a": "http://www.daliwenlv.com/p/5980.html",
        "state_a": "已可核（2026-12-24 全文已读）",
        "claim_b": "2023 年 5·18 报道称「精选馆藏 20 余套」",
        "src_b": "库内 MUS-18 备注（docs/atlas-branch-history/literature-by-branch.tsv）",
        "quote_b": "「精选了大理州博物馆馆藏20余套白族传统服饰」",
        "link_b": "https://chinamuseum.org.cn/cma/detail.html?contentId=12934&id=13",
        "state_b": "仍待核（本轮未复核该链接）",
        "verdict": "展次＝2023 年春节大理古城文庙「文化进万家」惠民演出（展演，非展览）；统计对象＝参演服饰套数，含州外楚雄／文山／玉溪／怒江。不可当馆藏总数。",
        "verdict_basis": "馆方稿原句；场景为动态展演，与静态展览的「件套」不可比。",
        "discriminator": "馆方藏品目录；「28」是否含州外借展件。",
        "downstream": "docs/atlas-branch-history/README.md（「大理州博 28 套」被反复当馆藏规模引用）",
        "verify_state": "已可核（主口径）",
    },
    {
        "conflict_id": "Q-06",
        "topic": "数量口径·26＋82",
        "claim_a": "26 件（套）＋82 件（套）",
        "src_a": "SRC-10 云南网转大理州博（2025-08-27）",
        "quote_a": "「共展出白族服饰26件（套），绣件饰品82件（套）」",
        "link_a": "https://m.yunnan.cn/system/2025/08/27/033610316.shtml",
        "state_a": "已可核（2026-12-24 全文已读）",
        "claim_b": "廊坊展同批（库内记为 26＋82，未有独立件数原文）",
        "src_b": "docs/atlas-branch-history-p1/gaps-update.md R-P1-5 备注",
        "quote_b": "「2025 保定／廊坊 26 件（套）＋82 件（套）」",
        "link_b": "（库内文本，无外链）",
        "state_b": "仍待核（廊坊展报道原文未存档）",
        "verdict": "展次＝2025-08-22～11-24 保定市博物馆（临展厅）；统计对象＝服饰 26 件（套）＋绣件饰品 82 件（套），两项分计，不可合并称「108 套」。",
        "verdict_basis": "馆方稿经省级媒体转载，两个单位并列成句。",
        "discriminator": "廊坊展独立报道或展签；26 与 82 是否同一批。",
        "downstream": "同上（G-22）",
        "verify_state": "已可核（保定）／仍待核（廊坊）",
    },
    {
        "conflict_id": "Q-07",
        "topic": "数量口径·109",
        "claim_a": "109 件（套）",
        "src_a": "SRC-11 大理文旅网转大理州博（2026-09-08，作者龚怡丹）",
        "quote_a": "「展现了109件（套）白族精品服饰」",
        "link_a": "http://www.daliwenlv.com/p/8680.html",
        "state_a": "已可核（2026-12-24 全文已读）",
        "claim_b": "同展无第二说",
        "src_b": "—",
        "quote_b": "—",
        "link_b": "—",
        "state_b": "—",
        "verdict": "展次＝2026-09-04 起 安徽凌家滩遗址博物馆，展名已改为「苍山洱海间——白族服饰精品展」；统计对象＝白族精品服饰「件（套）」，含坝区＋山区，未再分绣件。",
        "verdict_basis": "馆方稿原句；展名与件数同步变动，说明巡展非同一批固定展品。",
        "discriminator": "该展展签／图录；109 中是否含绣件。",
        "downstream": "同上（G-22）",
        "verify_state": "已可核",
    },
    {
        "conflict_id": "Q-08",
        "topic": "数量口径·98（阜阳）",
        "claim_a": "98 件（套）",
        "src_a": "SRC-12 阜阳展检索索引（库内记为「2026 阜阳索引」）",
        "quote_a": "（库内无保存原文，仅 G-22／R-P1-5 表述为「2026 阜阳索引 98 件（套）」）",
        "link_a": "（无存档 URL）",
        "state_a": "仍待核（无链接、无截图、无原文）",
        "claim_b": "Q-07 同批巡展的 109 件（套）",
        "src_b": "SRC-11 大理文旅网（2026-09-08）",
        "quote_b": "「展现了109件（套）白族精品服饰」",
        "link_b": "http://www.daliwenlv.com/p/8680.html",
        "state_b": "已可核",
        "verdict": "在原文到手前，98 不得引用，也不得与 109 互相校订为「同一批两说」——目前连是否同一展次都不能确认。",
        "verdict_basis": "该数字仅以「索引」身份在库内出现，未留 URL／标题／日期。",
        "discriminator": "阜阳展馆方报道原文（标题／日期／件数句）或展签照。",
        "downstream": "p1 G-22、R-P1-5、offline-report 第 5 条",
        "verify_state": "仍待核",
    },
]

# --------------------------------------------------------------------------
# 四、出处台账
# --------------------------------------------------------------------------
SOURCE_FIELDS = [
    ("source_id", "source_id"),
    ("title", "标题"),
    ("kind", "类型"),
    ("maker", "编者／机构"),
    ("date", "日期"),
    ("link", "链接"),
    ("quote", "原文摘录（逐字；省略号处即省略）"),
    ("tier", "证据层级"),
    ("state", "本轮复核"),
    ("checked_at", "复核日期"),
    ("state_note", "复核说明"),
    ("used_in", "用于"),
    ("license", "许可类"),
]

SOURCE_ROWS = [
    {
        "source_id": "SRC-01",
        "title": "大理白族服饰·白族头巾（多层头巾）",
        "kind": "政府文化条目",
        "maker": "大理市人民政府（走进大理·文化）",
        "date": "2017-01-06",
        "link": "https://www.yndali.gov.cn/dlsrmzf/c103383/pc/content/1981555781886119936/content_1981555781886119936.html",
        "quote": "多层头巾。流行于剑川三河、丽江九河等地。除有较简单的蓝底挑花外，多用头巾包扎造型与层数区别长幼。少幼女童的头巾为单层，用红线扎成兔耳形；青少年女子用红线将双层头巾在头上环扎一周，翻披在后；婚后妇女则戴多层头巾，少则八层，多则十余层。无论层数多寡，最上边一层定为蓝色，挑制白花。老年人头巾层数减至三五层，以黑线挑花。",
        "tier": "A（政府文化条目；条目未注调查依据）",
        "state": "已可核",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 全文抓取成功，逐字核对；页面未注撰稿人与所本。",
        "used_in": "C-01 说法 A；C-02 说法 A；E-10 语境",
        "license": "redistributable（政府公开信息，引用需注明出处）",
    },
    {
        "source_id": "SRC-02",
        "title": "同页·白族头饰／白族挑花头巾两条",
        "kind": "政府文化条目（同页他条）",
        "maker": "大理市人民政府",
        "date": "2017-01-06",
        "link": "https://www.yndali.gov.cn/dlsrmzf/c103383/pc/content/1981555781886119936/content_1981555781886119936.html",
        "quote": "白族头饰：……少妇以蓝布挑花头巾为饰，老年妇女则以黑布头巾为饰。／挑花头巾：蓝布底白线挑花……蓝底白线挑花这一反彩线挑花的色调，是白族妇女头巾最突出的特色。",
        "tier": "A",
        "state": "已可核",
        "checked_at": BUILD_DATE,
        "state_note": "同页另条，可作 C-01 的年龄—色别旁证（少妇蓝／老年黑）。",
        "used_in": "C-01 判别旁证",
        "license": "redistributable",
    },
    {
        "source_id": "SRC-03",
        "title": "小微展厅：蝴蝶泉边好梳妆——白族服饰精品展（之一）",
        "kind": "博物馆公众号（微信）",
        "maker": "红河州博物馆",
        "date": "2022-07-14",
        "link": "http://mp.weixin.qq.com/s?__biz=MzA3NjgwODY5OQ==&mid=2649700845&idx=4&sn=f041f90529c17a483c0b56f6ec3c075f",
        "quote": "无论层数多寡，最上边一层定为黑色，挑制白花。／展览展出了由大理州博物馆经过精心挑选的各地白族套装服饰30套，绣件、首饰等130多件套。",
        "tier": "检索索引（未达原文）",
        "state": "仍待核",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 请求被合规限制拦截，无法读取正文；库内仅有索引摘要，无截图。",
        "used_in": "C-01 说法 B；Q-04",
        "license": "internal-only（未获原文与授权）",
    },
    {
        "source_id": "SRC-04",
        "title": "新展预告：《蝴蝶泉边好梳妆——白族服饰精品展》",
        "kind": "政府网站展讯",
        "maker": "红河州文化和旅游局（红河州人民政府网）",
        "date": "2022-07-13",
        "link": "http://www.hh.gov.cn/info/11971/739622.htm",
        "quote": "本次展览分为「美丽大理」「白族简介」「节庆大理」「白族服饰」「白族刺绣」「大理扎染工艺」六个部分……在吉林、黑龙江、福建、四川、广西、云南等省区、州市博物馆进行了多场巡回展览。",
        "tier": "A（政府展讯）",
        "state": "已可核（板块与日期）",
        "checked_at": BUILD_DATE,
        "state_note": "本轮检索命中并读摘要；该页未给件数，故只能坐实展次与六部分，不能坐实 30／130 口径。",
        "used_in": "Q-03／Q-04 展次字段",
        "license": "redistributable",
    },
    {
        "source_id": "SRC-05",
        "title": "玉龙县的鱼米之乡，关于九河你不知道的事情",
        "kind": "地方媒体专题（搜狐·走进丽江）",
        "maker": "走进丽江",
        "date": "2018-11-30",
        "link": "https://m.sohu.com/a/278740680_675623/",
        "quote": "九河白族妇女的头包则由12条各色长条形布组成，代表一年有12个月。用白色线锁各层布的边，最外一层是一块深蓝色的桃花布（原文如此，疑「挑花布」之误，照录不改），意为头顶蓝天。",
        "tier": "B（地方媒体专题；E-L011 原句来源）",
        "state": "已可核",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 全文抓取成功；补齐 E-L011 长期「原句待补」的 verbatim。",
        "used_in": "C-01 判别旁证（九河＝深蓝最外层＋白／粉挑纹）",
        "license": "internal-only（媒体图不可分发；文字可引用需回链）",
    },
    {
        "source_id": "SRC-06",
        "title": "「蝴蝶泉边好梳妆——白族服饰精品展」在丽江市博物院开展",
        "kind": "博物馆官网展讯",
        "maker": "大理白族自治州博物馆",
        "date": "2019-01-10（展期至 02-28）",
        "link": "http://www.dlzbwg.cn/getArticle.go?genre=%E5%B1%95%E8%A7%88&key=%E6%96%B0%E5%B1%95%E9%A2%84%E5%91%8A&id=89",
        "quote": "此次展览展示出大理州博物馆精心挑选的白族服饰65件套……展览由白族服饰、白族服饰的新发展、白族首饰、白族婴儿头饰、白族绣件等十个部分的内容组成。",
        "tier": "A（馆方一手）",
        "state": "已可核",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 全文抓取成功。",
        "used_in": "Q-01",
        "license": "redistributable",
    },
    {
        "source_id": "SRC-07",
        "title": "「蝴蝶泉边好梳妆——白族服饰文化展」在鄂州市博物馆开展",
        "kind": "博物馆官网展讯",
        "maker": "大理白族自治州博物馆",
        "date": "2019-12-18",
        "link": "http://www.dlzbwg.cn/getArticle.go?genre=%E5%B1%95%E8%A7%88&key=%E6%96%B0%E5%B1%95%E9%A2%84%E5%91%8A&id=37",
        "quote": "此次展览展出大理白族自治州博物馆馆藏精品白族服饰70余件（套），辅以30余块展牌……",
        "tier": "A",
        "state": "已可核",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 全文抓取成功。",
        "used_in": "Q-02",
        "license": "redistributable",
    },
    {
        "source_id": "SRC-08",
        "title": "「蝴蝶泉边好梳妆——白族服饰精品展」在红河州博物馆开展",
        "kind": "文旅门户转馆方公众号",
        "maker": "大理白族自治州博物馆（代汪媛）／大理文旅网",
        "date": "2022-07-16",
        "link": "http://www.daliwenlv.com/p/4758.html",
        "quote": "本次展览以实物、图文和视频相结合的形式展出白族服饰30件套、绣件饰品80余件……2017年6月，白族服饰被云南省人民政府公布列入第四批省级非物质文化遗产项目名录。",
        "tier": "B（媒体转馆方稿）",
        "state": "已可核",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 全文抓取成功，落款「来源：大理白族自治州博物馆微信公众号」。",
        "used_in": "Q-03 说法 A",
        "license": "internal-only（转引稿，图片不可分发）",
    },
    {
        "source_id": "SRC-09",
        "title": "大理州博物馆 28 套传统白族服饰亮相 2023 年惠民演出",
        "kind": "文旅门户转馆方稿",
        "maker": "大理州博物馆（刘榕杉）／大理文旅网",
        "date": "2023-01-29",
        "link": "http://www.daliwenlv.com/p/5980.html",
        "quote": "大理州博物馆精选了28套传统白族服饰参加展演……还展示了大理州外楚雄、文山、玉溪、怒江等地区的白族服饰。",
        "tier": "B（媒体转馆方稿）",
        "state": "已可核",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 全文抓取成功。",
        "used_in": "Q-05",
        "license": "internal-only",
    },
    {
        "source_id": "SRC-10",
        "title": "「蝴蝶泉边好梳妆——白族服饰精品展」在河北省保定市博物馆精彩开展",
        "kind": "省级媒体转馆方稿（云南网）",
        "maker": "大理州博物馆／云南网",
        "date": "2025-08-27",
        "link": "https://m.yunnan.cn/system/2025/08/27/033610316.shtml",
        "quote": "共展出白族服饰26件（套），绣件饰品82件（套），集中展示了大理白族服饰及各类富有民族特色的绣品的艺术之美。",
        "tier": "B（省级媒体转馆方稿）",
        "state": "已可核",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 全文抓取成功；标题含展期 2025.8.22—2025.11.24。",
        "used_in": "Q-06",
        "license": "internal-only",
    },
    {
        "source_id": "SRC-11",
        "title": "「苍山洱海间——白族服饰精品展」亮相安徽凌家滩遗址博物馆",
        "kind": "文旅门户转馆方稿",
        "maker": "大理州博物馆（龚怡丹）／大理文旅网",
        "date": "2026-09-08",
        "link": "http://www.daliwenlv.com/p/8680.html",
        "quote": "本次展览以「美丽大理」「节庆大理」「风花雪月 衣韵千年」「云裳凝香 蝶泉绣影」等为主题展现了109件（套）白族精品服饰。",
        "tier": "B（媒体转馆方稿）",
        "state": "已可核",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 全文抓取成功；海报展期 2026-09-04～2027-01-03。",
        "used_in": "Q-07",
        "license": "internal-only",
    },
    {
        "source_id": "SRC-12",
        "title": "2026 阜阳展（库内仅记「阜阳索引」）",
        "kind": "检索索引（无存档）",
        "maker": "不明",
        "date": "2026（库内表述）",
        "link": "（无存档 URL）",
        "quote": "（无原文；库内 G-22／R-P1-5 记为「2026 阜阳索引 98 件（套）」）",
        "tier": "检索索引（低于 C）",
        "state": "仍待核",
        "checked_at": BUILD_DATE,
        "state_note": "既无链接也无标题与日期，只能确认「库内曾出现该数字」。",
        "used_in": "Q-08",
        "license": "internal-only",
    },
    {
        "source_id": "SRC-13",
        "title": "大理山地白族服饰太惊艳了",
        "kind": "媒体专题（网易号·大理文旅融媒）",
        "maker": "大理文旅融媒",
        "date": "2026-01-13（库内记）",
        "link": "https://www.163.com/dy/article/KJ5O1BIE0534EACN.html",
        "quote": "以绿色长袖窄身内衫打底，外穿红色斜襟领褂，深色绣花围腰垂于腹前，下配深色直筒裤，搭配深色包头与绣花鞋……尤其是黑底衬艳色的设计，让绣品于秀美中透出粗犷。／关坪乡关坪村村民 杨忠莲、字龙飞。",
        "tier": "B（媒体专题）；对本任务为阴性证据",
        "state": "已可核（原页可达）",
        "checked_at": BUILD_DATE,
        "state_note": (
            "2026-12-24 原页可访问（p1 记为 HTTP 404，状态已变）：正文只述关坪村与围腰工艺，"
            "无「二丈四尺／宽一尺／网状纹／二尺长须／露顶／红绳／黑网布／银双尖簪」任何字样——这正是 E-01～E-09 的撤回依据。"
        ),
        "used_in": "E-01～E-05、E-07～E-09 撤回依据",
        "license": "internal-only（媒体图不可分发）",
    },
    {
        "source_id": "SRC-14",
        "title": "大理新娘服饰，看得我想「恋爱」了",
        "kind": "媒体专题（腾讯新闻·大理融媒）",
        "maker": "大理融媒",
        "date": "2026-01-08",
        "link": "https://view.inews.qq.com/k/20260108A025ZP00",
        "quote": "云龙县关坪地处大理深山，白族新娘服饰保留着古朴的原生形态……服饰以玫粉、亮绿、墨黑撞色，浓烈鲜活。",
        "tier": "B；阴性",
        "state": "已可核",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 全文抓取成功；云龙段仅到关坪，无婚否／尺寸／首饰描述。",
        "used_in": "E-06 撤回依据",
        "license": "internal-only",
    },
    {
        "source_id": "SRC-15",
        "title": "白族服饰（山区／坝区分述）",
        "kind": "政府文化条目",
        "maker": "大理白族自治州人民政府",
        "date": "2026-04-07（页面最终确认）",
        "link": "https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html",
        "quote": "云龙山区白族少女服，头戴黑色菱形大包头，在菱形大包头的右顶端插一束花……太邑白族妇女服饰，整个包头用一块一丈二尺长的黑布在头上缠绕成筒状……如剑川三河白族少女服，头戴用多层布将发辫包住后扎成兔子耳朵形状的包头。",
        "tier": "A（政府条目）",
        "state": "已可核",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 检索命中全文摘要；云龙条与太邑／三河条同页，可作体量与串支风险对照。",
        "used_in": "E-01 依据⑤；C-01 语境",
        "license": "redistributable",
    },
    {
        "source_id": "SRC-16",
        "title": "白族服饰（综述：邓川／九河／阿石寨／鹤庆甸北·松桂·北衙）",
        "kind": "网络综述（中国文物网）",
        "maker": "中国文物网综合编辑",
        "date": "2011-01-14",
        "link": "http://www.wenwuchina.com/a/183/80104.html",
        "quote": "鹤庆坝区甸北白族姑娘则以头顶外罩或蓝或紫或黑的两幅1尺2寸见方的头巾，外沿头缠3丈6尺红头绳，象征一年360天。甸南坝沙河南妇女戴「千褶百皱荷包形黑色大圆帽」，象征头顶日月。松桂、北衙妇女用2丈4尺黑布包成尖尖头，象征一年24个节令。",
        "tier": "B（二手汇编，未注每段出处）",
        "state": "已可核",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 全文抓取成功——「2丈4尺」的鹤庆归属与节令语义由此坐实。",
        "used_in": "E-01 依据④（数值串支最可能的来源）",
        "license": "internal-only",
    },
    {
        "source_id": "SRC-17",
        "title": "蝴蝶泉边好梳妆——白族服饰展·在线展厅（展厅页）",
        "kind": "博物馆在线展厅",
        "maker": "桂林博物馆",
        "date": "2017-07（页面资源日期）",
        "link": "http://file.guilinmuseum.org.cn/GLBWG/Topic/bzfsz/zt.html",
        "quote": "（展厅为图片式页面；「云龙关坪白族少女服饰」图注在原图内，文本层不可抽取）",
        "tier": "A（馆方展览，无藏品号）",
        "state": "已可核（页面可达）",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 页面可访问；图注与展板内容须看图，本轮未逐图复核，故图注层面仍待核。",
        "used_in": "E-02／E-03 对照（无标尺、无藏品号）",
        "license": "internal-only",
    },
    {
        "source_id": "SRC-18",
        "title": "《云龙县志》（1992）目录·第四编民族宗教第一章白族第二节风俗习惯",
        "kind": "志书目录（史志库）",
        "maker": "云南省云龙县志编纂委员会",
        "date": "1992-12",
        "link": "https://shizhiku.com/p/detail/wpb8614c395a/",
        "quote": "第四编 民族宗教：第一章 白族（第一节 经济／第二节 风俗习惯／第三节 文化艺术）……图片目录：1.彝族 2.白族",
        "tier": "A（志书，但仅目录）",
        "state": "仍待核（正文付费未读）",
        "checked_at": BUILD_DATE,
        "state_note": "库内已核目录页；正文付费，本轮未购买、未绕过。它是 E-01～E-09 唯一有望回填的入口。",
        "used_in": "E-01／E-02 回填条件；判别材料",
        "license": "internal-only",
    },
    {
        "source_id": "SRC-19",
        "title": "云龙山地包头实拍（E-P006）",
        "kind": "网络转引照片",
        "maker": "来源同上 SRC-13（网易·大理文旅融媒）",
        "date": "2026-11-29（入库）",
        "link": "https://aka.doubaocdn.com/l/qTaTXp04h3",
        "quote": "（图像：正面半身，包头宽扁，后侧垂布须至肩下）",
        "tier": "B（照片；license_class=internal-only）",
        "state": "已可核（图在库内，来源一文）",
        "checked_at": BUILD_DATE,
        "state_note": "仅「有垂布须」可采；无侧面／背面／标尺，且支系归属同 SRC-13（关坪）。",
        "used_in": "E-04／E-05 降级依据",
        "license": "internal-only",
    },
    {
        "source_id": "SRC-20",
        "title": "「银双尖簪」商品检索结果（淘宝等）",
        "kind": "电商／古玩条目",
        "maker": "多个商家",
        "date": "2026-12-22／23（页面）",
        "link": "https://mobile-phone.taobao.com/chanpin/e44fbcfb07c29fbf7aaa4d96ca9fba05.html",
        "quote": "「汉服旗袍配饰复古风中式发饰民族手工苗银盘发簪子奶奶双尖」「清冷做旧双尖发簪 s925 银民国苗银簪子」等",
        "tier": "C（电商；不作形制断言）",
        "state": "已可核（页面可读）",
        "checked_at": BUILD_DATE,
        "state_note": "2026-12-24 以「双尖簪 白族 云龙 黑布帕」检索，仅得此类商品页，无志书／民族志文本——故 E-09 撤回。",
        "used_in": "E-09 撤回依据",
        "license": "internal-only（不可引用）",
    },
    {
        "source_id": "SRC-21",
        "title": "红河州博物馆官网「网上展厅·小微展厅」栏目",
        "kind": "博物馆官网栏目",
        "maker": "红河州博物馆",
        "date": "2024-02-09（页面）",
        "link": "http://www.asp.hhzbwg.com:7878/",
        "quote": "网上展厅：小微展厅：「育·礼——红河州各民族儿童服饰中的母爱印记」之二……",
        "tier": "A（馆方栏目页）",
        "state": "已可核（栏目存在）",
        "checked_at": BUILD_DATE,
        "state_note": "该栏目存在，但本轮未检索到 2022 年白族服饰《之一》正文页——这正是 C-01 说法 B 仍待核的具体缺口。",
        "used_in": "C-01 判别材料（馆方目录／原文路径）",
        "license": "redistributable",
    },
]

# --------------------------------------------------------------------------
# 统计
# --------------------------------------------------------------------------
def counts_errata():
    a = {"撤回": 0, "降级为未证": 0, "保留待核": 0}
    for r in ERRATA_ROWS:
        a[r["action"]] = a.get(r["action"], 0) + 1
    return a


def counts_state(rows):
    ok = sum(1 for r in rows if r["state"].startswith("已可核"))
    pend = len(rows) - ok
    return ok, pend


# --------------------------------------------------------------------------
# CSV
# --------------------------------------------------------------------------
def write_csv(path, fields, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow([label for _, label in fields])
        for r in rows:
            w.writerow([r.get(k, "") for k, _ in fields])


def write_all_csv():
    write_csv(os.path.join(HERE, "errata.csv"), ERRATA_FIELDS, ERRATA_ROWS)
    write_csv(os.path.join(HERE, "conflicts.csv"), CONFLICT_FIELDS, CONFLICT_ROWS + QUANTITY_ROWS)
    write_csv(os.path.join(HERE, "sources.csv"), SOURCE_FIELDS, SOURCE_ROWS)


# --------------------------------------------------------------------------
# HTML
# --------------------------------------------------------------------------
CSS = """
:root{
  --paper:#f7f4ee; --card:#fffdf9; --ink:#22201d; --ink-2:#4b463f; --ink-3:#7b736a;
  --rule:#ddd5c8; --indigo:#1f4e79; --cinnabar:#a4342a; --amber:#8a6a1f; --green:#3f6b4a;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{
  margin:0; background:var(--paper); color:var(--ink);
  font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Source Han Sans SC",sans-serif;
  font-size:15px; line-height:1.72;
}
.wrap{max-width:1120px; margin:0 auto; padding:28px 22px 64px}
header{border-bottom:2px solid var(--ink); padding-bottom:16px; margin-bottom:8px}
.kicker{font-size:12.5px; letter-spacing:.18em; color:var(--indigo); text-transform:uppercase}
h1{font-size:clamp(22px,4vw,33px); line-height:1.3; margin:10px 0 8px; font-weight:700}
.sub{color:var(--ink-2); font-size:14.5px; margin:0}
.meta{margin-top:12px; display:flex; flex-wrap:wrap; gap:8px}
.pill{
  border:1px solid var(--rule); background:var(--card); border-radius:999px;
  padding:3px 10px; font-size:12.5px; color:var(--ink-2);
}
h2{font-size:19px; margin:38px 0 6px; padding-left:10px; border-left:4px solid var(--indigo); line-height:1.35}
h2 .cnt{font-size:13px; color:var(--ink-3); font-weight:400; margin-left:8px}
.lead{color:var(--ink-2); margin:6px 0 14px; font-size:14px}
.cards{display:grid; grid-template-columns:repeat(4,1fr); gap:10px; margin:18px 0 6px}
.card{background:var(--card); border:1px solid var(--rule); border-radius:10px; padding:12px 13px}
.card .n{font-size:25px; font-weight:700; line-height:1.1; color:var(--indigo)}
.card .t{font-size:12.5px; color:var(--ink-3); margin-top:4px}
.card .d{font-size:12px; color:var(--ink-2); margin-top:6px}
.note{
  background:#fdfbf3; border:1px solid var(--rule); border-left:4px solid var(--amber);
  border-radius:6px; padding:11px 14px; margin:14px 0; font-size:13.5px; color:var(--ink-2);
}
.note b{color:var(--ink)}
.how{display:grid; grid-template-columns:repeat(3,1fr); gap:10px; margin:14px 0}
.how div{background:var(--card); border:1px solid var(--rule); border-radius:8px; padding:10px 12px; font-size:13px}
.how h3{margin:0 0 6px; font-size:13.5px; color:var(--cinnabar)}
.rec{background:var(--card); border:1px solid var(--rule); border-radius:10px; margin:12px 0; overflow:hidden}
.rec-h{
  display:flex; flex-wrap:wrap; align-items:baseline; gap:8px;
  padding:10px 14px; background:#f2ece1; border-bottom:1px solid #e6dfd1;
}
.rec-h .id{font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12.5px; font-weight:600; color:var(--indigo)}
.rec-h .t{font-size:13.8px; font-weight:600; color:var(--ink); line-height:1.45}
.rec-d{margin:0; display:grid; grid-template-columns:136px minmax(0,1fr)}
.rec-d dt{
  font-size:11.8px; color:var(--ink-3); padding:9px 0 9px 14px;
  border-bottom:1px dotted #ece5d8; line-height:1.5;
}
.rec-d dd{
  margin:0; font-size:13.3px; color:var(--ink-2); padding:9px 14px 9px 8px;
  border-bottom:1px dotted #ece5d8; overflow-wrap:anywhere; line-height:1.68;
}
.rec-d dd.q{border-left:2px solid #e3c6bf; padding-left:11px; font-size:12.9px; color:#4a3c37}
.tag{display:inline-block; border-radius:4px; padding:1px 7px; font-size:11.5px; white-space:nowrap}
.t-withdraw{background:#f6e3e0; color:#7d241c; border:1px solid #e6c3bd}
.t-downgrade{background:#f7efdc; color:#6d5317; border:1px solid #e3d3ab}
.t-hold{background:#e6eee7; color:#31543b; border:1px solid #c6d7c9}
.t-ok{background:#e7efe7; color:#2f5a3b; border:1px solid #c6d7c9}
.t-pend{background:#f3eae4; color:#7a4a2a; border:1px solid #e0cbbd}
a{color:var(--indigo); word-break:break-all; text-decoration:none; border-bottom:1px dotted #9db4c9}
.hint{font-size:12px; color:var(--ink-3); margin:8px 0 0}
footer{margin-top:46px; border-top:1px solid var(--rule); padding-top:14px; font-size:12.5px; color:var(--ink-3)}

@media (max-width:720px){
  .wrap{padding:18px 14px 44px}
  .cards{grid-template-columns:repeat(2,1fr)}
  .how{grid-template-columns:1fr}
  .rec-d{grid-template-columns:1fr}
  .rec-d dt{padding:8px 14px 0; border-bottom:none; font-size:11.5px; letter-spacing:.03em}
  .rec-d dd{padding:1px 14px 10px; border-bottom:1px dotted #ece5d8}
  .rec-h{padding:9px 14px}
}
@media print{
  body{background:#fff}
  .rec{page-break-inside:avoid}
  a{color:#000; border:none}
}
"""


def esc(s):
    return html.escape(str(s), quote=False)


def link(s):
    s = str(s)
    if s.startswith("http"):
        return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(s), esc(s))
    return esc(s)


def action_tag(a):
    m = {"撤回": "t-withdraw", "降级为未证": "t-downgrade", "保留待核": "t-hold"}
    return '<span class="tag %s">%s</span>' % (m.get(a, "t-hold"), esc(a))


def state_tag(s):
    cls = "t-ok" if str(s).startswith("已可核") else "t-pend"
    return '<span class="tag %s">%s</span>' % (cls, esc(s))


def records(rows, id_key, title_key, fields, quote_keys=()):
    """每条记录 = 标题行（编号＋主题＋处置标签）＋左侧字段名/右侧取值的两栏明细。"""
    out = []
    skip = {id_key, title_key}
    for r in rows:
        rid = esc(r.get(id_key, ""))
        title = esc(r.get(title_key, ""))
        out.append('<div class="rec" id="%s">' % rid)
        out.append('<div class="rec-h"><span class="id">%s</span><span class="t">%s</span>' % (rid, title))
        if r.get("action"):
            out.append(action_tag(r["action"]))
        if r.get("verify_state"):
            out.append(state_tag(r["verify_state"]))
        out.append('</div><dl class="rec-d">')
        skip_now = set(skip)
        if r.get("action"):
            skip_now.add("action")
        if r.get("verify_state"):
            skip_now.add("verify_state")
        for k, label in fields:
            if k in skip_now:
                continue
            v = r.get(k, "")
            if v in ("", "—"):
                continue
            if k in ("link", "link_a", "link_b"):
                v = link(v)
            elif k == "action":
                v = action_tag(v)
            elif k in ("state", "verify_state"):
                v = state_tag(v)
            else:
                v = esc(v)
            cls = ' class="q"' if k in quote_keys else ""
            out.append("<dt>%s</dt><dd%s>%s</dd>" % (esc(label), cls, v))
        out.append("</dl></div>")
    return "".join(out)


def build_html():
    ec = counts_errata()
    ok_s, pend_s = counts_state(SOURCE_ROWS)
    n_err = len(ERRATA_ROWS)
    n_conf = len(CONFLICT_ROWS)
    n_qty = len(QUANTITY_ROWS)
    n_src = len(SOURCE_ROWS)

    parts = []
    parts.append(
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        "<title>atlas-ledger-errata · 勘误建议表（离线报告）</title>"
        "<style>%s</style></head><body><div class=\"wrap\">" % CSS
    )

    # header
    parts.append('<header>')
    parts.append('<div class="kicker">march-dali-costume · atlas-evidence-index</div>')
    parts.append("<h1>勘误建议表：云龙黑布帕字段 · 多层头巾顶层颜色 · 巡展数量口径</h1>")
    parts.append(
        '<p class="sub">只读产出。只给处置建议与溯源，不改旧卡、不改文案、不生成或推送图片。'
        "每条结论均带出处原文与证据层级，并逐条标注「已可核／仍待核」。</p>"
    )
    parts.append('<div class="meta">')
    for p in [
        "生成 %s" % BUILD_DATE,
        "对象一 %d 条 · 对象二 %d 组 · 对象三 %d 口径" % (n_err, n_conf, n_qty),
        "出处台账 %d 条（已可核 %d／仍待核 %d）" % (n_src, ok_s, pend_s),
        "单文件 · 无外链脚本 · 无图片 · 断网可读",
    ]:
        parts.append('<span class="pill">%s</span>' % esc(p))
    parts.append("</div></header>")

    # cards
    parts.append('<div class="cards">')
    parts.append(
        '<div class="card"><div class="n">%d</div><div class="t">对象一·字段级建议</div>'
        '<div class="d">撤回 %d ／ 降级为未证 %d ／ 保留待核 %d</div></div>'
        % (n_err, ec["撤回"], ec["降级为未证"], ec["保留待核"])
    )
    parts.append(
        '<div class="card"><div class="n">%d</div><div class="t">对象二·冲突组</div>'
        '<div class="d">1 组未决（蓝 vs 黑）／1 组可判（线色错记）</div></div>' % n_conf
    )
    parts.append(
        '<div class="card"><div class="n">%d</div><div class="t">对象三·数量口径</div>'
        '<div class="d">逐条落到展次与统计对象；不累加、不当馆藏总数</div></div>' % n_qty
    )
    parts.append(
        '<div class="card"><div class="n">%d</div><div class="t">出处台账</div>'
        '<div class="d">已可核 %d ／ 仍待核 %d（复核日 %s）</div></div>' % (n_src, ok_s, pend_s, BUILD_DATE)
    )
    parts.append("</div>")

    # how to read
    parts.append('<div class="how">')
    parts.append(
        "<div><h3>怎么读「证据层级」</h3>按 00-standards/01-evidence：A＝政府／县志／学术／有编号馆藏；"
        "B＝地方媒体专题、馆方稿转载、非遗说明；C＝游客照、自媒体、电商。"
        "低于 B 的「检索索引」单列，不冒充任何一级。</div>"
    )
    parts.append(
        "<div><h3>怎么读「可核状态」</h3>「已可核」＝本轮（%s）逐字读到原文或见到原件；"
        "「仍待核」＝只有索引、链接失效、付费未读、或页面被合规限制拦截。二者不得混写。</div>" % BUILD_DATE
    )
    parts.append(
        "<div><h3>边界</h3>不据外观补写。照片只用于「有无垂布须」这类可见观察；"
        "长度、宽度、婚否标记、首饰名，一律不得由图像反推。撤回不等于否定实物存在，只表示「现有公开原文不支撑」。</div>"
    )
    parts.append("</div>")

    parts.append(
        '<div class="note"><b>一句话结论：</b>云龙黑布帕旧卡的三组字段（二丈四尺／露顶／银双尖簪）在公开文本中整体落空——'
        "所引两篇原文（网易、腾讯）都只写云龙<u>关坪</u>，且 N-002 已判关坪与该支不同形制；"
        "「二丈四尺」另在鹤庆松桂／北衙条上有一份同型出处（2 丈 4 尺＝24 节令）。"
        "多层头巾顶层颜色两说相反，一可核一待核，故继续并列；巡展七个数字分属六个展次，"
        "其中「98」连展次都无从确认。</div>"
    )

    # section 1
    parts.append('<h2 id="s1">一 · 云龙黑布帕旧卡：逐字段处置建议<span class="cnt">%d 条</span></h2>' % n_err)
    parts.append(
        '<p class="lead">对象：<code>02-form/components/head/head-yunlong-heibupa.yaml</code>、'
        "<code>02-form/branches/yunlong-heibupa.yaml</code>、证据包 <code>P-2026-1201-yunlong-heibupa</code>。"
        "处置三档：<b>撤回</b>（引文不支撑且无第二来源）、<b>降级为未证</b>（有可见观察但无量化）、"
        "<b>保留待核</b>（卡内已自注为推断、未冒用文献）。</p>"
    )
    parts.append(records(ERRATA_ROWS, "errata_id", "field_path", ERRATA_FIELDS, ("quote",)))
    parts.append('<p class="hint">每条记录的左侧为字段名、右侧为取值；窄屏自动改为上下排列。字段顺序：旧值 → 建议处置 → 依据链 → 影响下游。</p>')

    # section 2
    parts.append('<h2 id="s2">二 · 多层头巾：最上层颜色「蓝 vs 黑」<span class="cnt">%d 组</span></h2>' % n_conf)
    parts.append(
        '<p class="lead">两句几乎逐字同构，只差一字（蓝／黑）。按现有材料不裁对错：'
        "A 说已达可核原文，B 说仍停在微信索引；两说并列写入对比表，形制参数留空。"
        "C-02 是同句丛内的第二处不一致，可直接判（属转写偏差，非两说）。</p>"
    )
    parts.append(records(CONFLICT_ROWS, "conflict_id", "topic", CONFLICT_FIELDS, ("quote_a", "quote_b")))

    # section 3
    parts.append('<h2 id="s3">三 · 大理州博白族服饰：巡展／展演数量口径溯源<span class="cnt">%d 条</span></h2>' % n_qty)
    parts.append(
        '<p class="lead">同一馆、同一套巡展，七个数字分属六个展次（含一次「展演」）。'
        "每行只回答三件事：这个数字记的是哪一场、数的是什么东西、能不能与别的数字相加。</p>"
    )
    parts.append(records(QUANTITY_ROWS, "conflict_id", "topic", QUANTITY_FIELDS, ("quote_a", "quote_b")))
    parts.append(
        '<div class="note"><b>合并规则建议：</b>对外叙述只允许「某展次 + 统计对象 + 数字」三件套，例如'
        "「2022-07 红河州博：白族服饰 30 件套（附绣件 80 余件，大理州博口径）」；"
        "禁止出现「大理州博有 28 套白族服饰」这种把展次剥掉的总数句。</div>"
    )

    # section 4
    parts.append('<h2 id="s4">四 · 出处台账<span class="cnt">%d 条</span></h2>' % n_src)
    parts.append(
        '<p class="lead">同一台账同时服务三个对象。层级照 00-standards/01-evidence；'
        "许可以 license_class 口径标（redistributable／internal-only），不代表已获授权。</p>"
    )
    parts.append(records(SOURCE_ROWS, "source_id", "title", SOURCE_FIELDS, ("quote",)))

    # section 5
    parts.append('<h2 id="s5">五 · 方法与边界（复现说明）</h2>')
    parts.append(
        "<ul>"
        "<li><b>只读产出</b>：本目录 5 个文件由 <code>build_report.py</code> 生成；未改动 <code>02-form/</code>、"
        "<code>01-evidence/</code>、<code>04-package/</code>、<code>docs/copy/</code> 与 <code>build/</code> 任何文件。</li>"
        "<li><b>不推图</b>：未生成、未编辑、未上传任何图片；验收截图只落在 <code>build/atlas-ledger-errata/</code>（被 .gitignore 的 build 规则忽略）。</li>"
        "<li><b>复核时点</b>：全部链接于 %s 逐一访问并记录结果（含 p1 记为 404、本轮已恢复的 SRC-13）。</li>" % BUILD_DATE +
        "<li><b>不据外观补写</b>：照片只用于「有无垂布须」；不推断长度、颜色词、婚否标记、首饰名。</li>"
        "<li><b>阴性不等于否定</b>：撤回的含义是「现有公开原文不支撑该字段」，不是「实物不存在」；"
        "回填入口见 <code>SRC-18</code>（云龙县志 1992 正文）与云龙县文化馆／大理州博的量体记录。</li>"
        "<li><b>复现</b>：<code>python3 build_report.py</code> 重写 3 个 CSV + 本 HTML；脚本无第三方依赖、无网络请求。</li>"
        "</ul>"
    )

    parts.append(
        '<footer>atlas-ledger-errata · 生成于 %s ｜ 单文件离线报告（无外部资源）｜ '
        "配套：errata.csv · conflicts.csv · sources.csv · verification.md ｜ "
        "本文件只作勘误建议，处置权在评审与馆方目录核实。</footer>" % BUILD_DATE
    )
    parts.append("</div></body></html>")
    return "".join(parts)


def main():
    write_all_csv()
    html_text = build_html()
    with open(os.path.join(HERE, "offline-report.html"), "w", encoding="utf-8") as f:
        f.write(html_text)
    ec = counts_errata()
    ok_s, pend_s = counts_state(SOURCE_ROWS)
    print("errata.csv      %d rows  (撤回 %d / 降级 %d / 待核 %d)" % (len(ERRATA_ROWS), ec["撤回"], ec["降级为未证"], ec["保留待核"]))
    print("conflicts.csv   %d rows  (冲突 %d / 口径 %d)" % (len(CONFLICT_ROWS) + len(QUANTITY_ROWS), len(CONFLICT_ROWS), len(QUANTITY_ROWS)))
    print("sources.csv     %d rows  (已可核 %d / 仍待核 %d)" % (len(SOURCE_ROWS), ok_s, pend_s))
    print("offline-report.html %d bytes" % len(html_text.encode("utf-8")))


if __name__ == "__main__":
    main()
