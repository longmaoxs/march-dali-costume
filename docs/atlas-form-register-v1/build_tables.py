# -*- coding: utf-8 -*-
"""五册形制进度表：按「部件×支系」把四册已落盘部件专档摊成矩阵。

数据即常量。只读上游四册的既有结论（人工摘录进常量），不自动跨册互证。
用法：
    python3 build_tables.py axis        # 只写 part-axis-register.csv
    python3 build_tables.py matrix      # 只写 branch-part-matrix.csv
    python3 build_tables.py conflicts   # 只写 conflicts.csv
    python3 build_tables.py all         # 三张表全写
    python3 build_tables.py --check     # 只跑断言
"""
import csv
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 九支系口径
# 沿用 docs/atlas-branch-dossiers/README.md §二 九支系合册口径（不动上游）
BRANCHES = [
    ("yunlong", "云龙（含长新/关坪）", "G5 云龙山地", "yunlong-guanping; yunlong-heibupa; yunlong-baishi"),
    ("diannan", "甸南（鹤庆·金墩）", "G2 鹤庆坝区（南）", "heqing-diannan"),
    ("zhoucheng", "周城（大理）", "G1 洱海坝区", "dali-zhoucheng"),
    ("xizhou", "喜洲（大理）", "G1 洱海坝区", "dali-xizhou"),
    ("fengyu", "凤羽（洱源）", "G3 洱源坝区/高寒", "eryuan-fengyu"),
    ("dengchuan", "邓川右所（洱源）", "G3 洱源坝区", "eryuan-dengchuan"),
    ("heqing", "鹤庆（松桂六合，含甸北）", "G2 鹤庆坝区＋六合山区", "heqing-dianbei; heqing-liuhe"),
    ("lanping", "兰坪（含拉玛/那马）", "G7 州外延伸（山区）", "lanping"),
    ("jinhua", "金华（剑川）", "G4 剑川坝区", "jianchuan-jinhua"),
]
BID = [b[0] for b in BRANCHES]

PARTS = [
    ("apron", "围腰", "jinhua-lane-academic/docs/atlas-part-apron-v1"),
    ("jacket", "上衣", "jinhua-lane-overseas/docs/atlas-part-jacket-v1"),
    ("headwrap", "头帕", "jinhua-lane-academic/docs/atlas-part-headwrap-v1"),
    ("trousers", "下装", "jinhua-lane-academic/docs/atlas-part-trousers-v1"),
    ("shoes", "鞋履", "（缺册：atlas-part-shoes-v1 未落盘）"),
]

# ------------------------------------------------------- 一 · 部件×轴登记表
# value 取值：text / object / photo / text+photo / object+text / none
AXES = [
    dict(
        axis_id="AP-1", part="apron", axis_zh="外廓形",
        definition="能从文字或平铺/穿戴照读出的整体平面轮廓（矩形／上窄下宽／等腰梯形／弧面），判据是「照原句或原图能把外缘画出来」。",
        upstream_terms="variants V01 整幅矩形；V02 上窄下宽梯形／扇形；V03 等腰梯形",
        upstream_files="apron-v1/variants.csv、same-name-diff-thing.md",
        v={"diannan": "text", "heqing": "text+photo"},
        measure_noted="不适用（形制轴，量的是轮廓不是数）",
        blockers="仅描述;支系未注",
        detail="甸南只有文字『上窄下宽扇形』（AE01/AE02），无一张可用单人图；甸北 12 张实拍全是整幅矩形，文献『扇形』出自同一作者同一篇的甸南节（AE40），不得当甸北结论；云龙『等腰梯形』是山地通层（AE59–AE66），不得下沉到关坪/黑布帕/白石。",
        refs="apron AE01,AE02,AE09,AE13,AE17–AE25,AE40,AE59–AE66; by-branch:diannan/heqing/yunlong-guanping",
    ),
    dict(
        axis_id="AP-2", part="apron", axis_zh="宽长关系",
        definition="长／上口宽／下口宽／镶边宽四项是否分项列出、量法是否说清（分口比是否可算）。",
        upstream_terms="size-ranges 围腰长／上口宽／下口宽／单侧直镶宽；size_kind 三类分栏",
        upstream_files="apron-v1/size-ranges.csv、heqing-conflict.md",
        v={"diannan": "text", "zhoucheng": "object"},
        measure_noted="部分（甸南长/上口/下口分列；周城馆卡『长/宽』部位未注）",
        blockers="量法不明;仅器物;支系未注",
        detail="甸南 72/72/96＋镶边 14 或 16（AE02/AE03，两稿冲突并列）；周城三件实物 57×46、97.8×68.3、80×55＋腰头10 全部未标到周城（SR14–SR16），不得当周城值；甸北只有『二尺四左右』约数与照片估算 38–46，二者不可互校。",
        refs="apron SR01–SR04,SR09–SR16,SR20; AE02,AE03,AE12,AE27–AE32",
    ),
    dict(
        axis_id="JA-1", part="jacket", axis_zh="襟式",
        definition="前襟开合方式（右衽／对襟／斜襟／大襟／旁扣），判据是原句出现襟向词或影像能看出门襟走向。",
        upstream_terms="variants 襟式 4 类；by-branch c3_parts 含「襟」",
        upstream_files="jacket-v1/variants.csv、by-branch.csv",
        v={"yunlong": "text", "diannan": "text", "zhoucheng": "text+photo",
           "heqing": "text", "jinhua": "text"},
        measure_noted="不适用（形制轴）",
        blockers="无证据;仅描述;支系未注",
        detail="甸南『方领＋右衽长衣』（J-001 系）；甸北「前短后长＋领褂最外层」（J-022 系）；周城男装『对襟三滴水』（J-057，影像 PS-07）；关坪『右衽黑色金绒衣』（J-049，VL-15）；金华『青色右衽衬衫』为摘录转述（J-031 系，verbatim=partial）。",
        refs="jacket J-001,J-013,J-022,J-049,J-055,J-057,J-059,J-031; vest-layer VL-02,VL-15",
    ),
    dict(
        axis_id="JA-2", part="jacket", axis_zh="领式",
        definition="领型（方领／圆领／立领／鸡冠大披领／无领／小领），判据是原句有领形词，且领子确实缝在上衣本体上。",
        upstream_terms="variants 领式 7 类；by-branch c3_parts 含「领」",
        upstream_files="jacket-v1/variants.csv、vest-layer.csv（VL-02）",
        v={"diannan": "text", "heqing": "text"},
        measure_noted="不适用（形制轴）",
        blockers="无证据;支系未注",
        detail="全库只有甸南方领与甸北『鸡冠大披领』两条落支系的领形句。**甸南 2 cm 站领属坎肩（VL-02），不得挂到上衣**——误挂会造出一个不存在的『立领上衣』，见 conflicts.csv C-02。周城领型 0 句，是周城整支唯一缺口。",
        refs="jacket J-001,J-022,J-055,J-060; vest-layer VL-01,VL-02; readiness.md §三",
    ),
    dict(
        axis_id="JA-3", part="jacket", axis_zh="袖型",
        definition="袖的结构：长短（长袖／短袖／及肘）、是否另有袖套或袖箍、袖口道数与滚边；**段数不等于层数**。",
        upstream_terms="variants 袖型 7 类；r20-sleeve 段；vest-layer 有袖/无袖",
        upstream_files="jacket-v1/variants.csv、conflicts.md §③",
        v={"yunlong": "photo", "diannan": "text", "zhoucheng": "text+photo",
           "fengyu": "text", "xizhou": "object", "heqing": "text"},
        measure_noted="部分（甸南袖套 22×25、袖口宽 24 有数，量法未注；周城 6 段为影像计数）",
        blockers="仅描述;仅照片;仅器物;量法不明",
        detail="甸南『长衣单独加袖套』（J-013/J-014，22×25）；周城『多层滚边』＝影像 6 段、1 层（J-056/PS-07）；关坪只有 PS-09 素袖影像；凤羽只有袖口装饰位（J-040 系）；喜洲单袖 31 是著录值（R20OS-032）。段≠层已在 conflicts.md §③ 隔离。",
        refs="jacket J-013,J-014,J-019–J-021,J-040,J-056,J-048; size-ranges 袖行; conflicts.md §③",
    ),
    dict(
        axis_id="JA-4", part="jacket", axis_zh="廓形",
        definition="衣身宽／摆宽／通袖等横向轮廓量，只认注明了部位的数值。",
        upstream_terms="variants 廓形 4 类；size-ranges 宽/摆",
        upstream_files="jacket-v1/size-ranges.csv、conflicts.md §②",
        v={"zhoucheng": "object", "xizhou": "object"},
        measure_noted="无（107/117/153 三条『宽』均未注部位）",
        blockers="量法不明;仅器物",
        detail="周城 107（CTCCC）对 117（省博）差 10 cm，两卡都没有说『宽』量哪里；喜洲著录只有前襟 50／后襟 92／单袖 31，没有身宽。149 通袖不得减 31（conflicts.md §②）。",
        refs="jacket J-060; size-ranges dali-zhoucheng/dali-xizhou 行; conflicts.md §②",
    ),
    dict(
        axis_id="JA-5", part="jacket", axis_zh="长度",
        definition="衣长档位：有 cm／有相对词（及膝／前短后长／止于大腿中部）。相对词只算「档」，不算量。",
        upstream_terms="variants 长度 5 档",
        upstream_files="jacket-v1/variants.csv、size-ranges.csv",
        v={"diannan": "text", "zhoucheng": "object", "xizhou": "object", "heqing": "text"},
        measure_noted="部分（周城 87.0/88 双源对上，是否含领含摆未注；喜洲 111 单源）",
        blockers="量法不明;仅描述",
        detail="甸南『前襟止于大腿中部』（相对词）；甸北『前短后长』（相对词）；周城衣长 87/88 双源＋新娘 96；喜洲 111 单源 C 级。相对词与 cm 不得互推。",
        refs="jacket J-055,J-060; size-ranges dali-zhoucheng/dali-xizhou/dali-yunnan 行",
    ),
    dict(
        axis_id="HW-1", part="headwrap", axis_zh="缠法",
        definition="布在头上如何成体：长条缠绕／方巾折叠／立起成弧／两片缝合／帕＋箍簪附件；判据是原句有绕、盘、折、叠、缝合、见方等结构词。",
        upstream_terms="variants V01–V05",
        upstream_files="headwrap-v1/variants.csv、bai-naming.md",
        v={"yunlong": "text+photo", "zhoucheng": "text+photo", "fengyu": "text",
           "dengchuan": "text", "heqing": "text+photo"},
        measure_noted="不适用（形制轴）",
        blockers="无证据;仅描述;支系未注",
        detail="黑布帕『2.4 丈×1 尺、折 2 寸宽后裹』（EW56–EW59）；周城青年满月弧＋老年扎染包发两档（EW25/EW26/EW28）；甸北『折扇冠＋卸下平放』（EW10/EW11）；凤羽帕侧只有『月形绕于额前』一句（EW36 系）；邓川『红毛线缠辫盘系』（EW42 系）。**甸南是减法支系：帕类 0 条，青年『不戴帽子和头巾』是硬否定**（EW17–EW23）。",
        refs="headwrap EW10,EW11,EW17–EW23,EW25,EW26,EW28,EW36,EW42,EW56–EW59",
    ),
    dict(
        axis_id="HW-2", part="headwrap", axis_zh="层级",
        definition="层数／圈数／几幅拼成／叠了几层，以及是否构成随年龄或婚况的序列。**层数是序数，不是尺寸。**",
        upstream_terms="V02 方巾叠层；V05 帕＋冠双层；age-marital.csv bound/listed",
        upstream_files="headwrap-v1/age-marital.csv、variants.csv；三河『八至十余层』",
        v={"heqing": "text", "zhoucheng": "text"},
        measure_noted="不适用（层数不入尺寸）",
        blockers="无证据;量法不明",
        detail="甸北『24 纵子／365 圈』为象征数（EW01 系，两套说法并列）；周城青年/老年两档两形（EW25/EW26）。层数序列写得最细的是剑川三河『少幼单层／青少年双层／婚后八至十余层』（EW49–EW53），但**三河不在九支系口径内**，故不计入本矩阵。",
        refs="headwrap EW01,EW25,EW26,EW49–EW53; size-ranges SR21–SR24（缠后高/径全 unknown）",
    ),
    dict(
        axis_id="TR-1", part="trousers", axis_zh="裤型",
        definition="裤的结构大类：宽腰大裆／直筒／阔腿宽脚／裙；判据是原句或影像能判出裤型，不只证明「穿了裤」。",
        upstream_terms="variants 9 类（直筒/束口/大裆/阔腿/裤脚镶边/绣花裤脚/裙…）",
        upstream_files="trousers-v1/variants.csv、readiness.md、skirt.md",
        v={"yunlong": "photo", "diannan": "text", "zhoucheng": "text", "heqing": "text+photo"},
        measure_noted="不适用（形制轴）",
        blockers="无证据;仅照片;仅描述;支系未注",
        detail="甸南『黑宽腰大裆＋扎脚带』（TE03–TE07）；甸北『宽腰大裆』（文献）＋『黑布宽腿裤』（照片）两词是否同版未注（TE01/TE33–TE36）；周城『绿色直筒』（TE08 系）。关坪只有照片黑裙、文字侧无原句（TE22/TE44），且黑布帕下装槽位 src=unresolved。",
        refs="trousers TE01,TE03–TE07,TE08,TE22,TE33–TE36,TE44; skirt.md §三",
    ),
    dict(
        axis_id="TR-2", part="trousers", axis_zh="束口",
        definition="裤脚如何收：扎脚带／绑腿／护腿，以及束口位置（距下口多少）。**束口位置不是裤长。**",
        upstream_terms="size-ranges item_part=束口位置（距下口）；legwear 绑腿/绞腿",
        upstream_files="trousers-v1/size-ranges.csv、gaps.md",
        v={"diannan": "text", "heqing": "text"},
        measure_noted="有（原文自述『距下口 8–10 cm／10 cm』，量法明确）",
        blockers="无证据;仅描述;支系未注",
        detail="甸南下口 8–10 cm／10 cm 两说并列（SR 束口行），另有『绞腿』；甸北有『绑腿布』（E-L002＋E-P018）。二者均只说『在裤脚下口多少厘米处束』，没有一处说裤长，不得相加相减。",
        refs="trousers size-ranges 束口行；gaps.md 缺口 1,3；by-branch:diannan/heqing",
    ),
    dict(
        axis_id="SH-1", part="shoes", axis_zh="鞋头翘法",
        definition="鞋头的上翘程度与形（翘尖／平头／勾头），以及鞋帮、鞋底的结构——本册**无法定义**，因部件册未落盘。",
        upstream_terms="（无上游部件册可改写）",
        upstream_files="（缺册）",
        v={},
        measure_noted="缺册",
        blockers="无证据",
        detail="鞋履部件册（atlas-part-shoes-v1）未落盘。库内只有 atlas-r20-torch/docs/atlas-texts-r20-shoes 一份**文本册**（shoe-forms/shoe-nouns/sizes），不是部件专档，按纪律不代填、不据它定义轴。",
        refs="（缺册；仅记 atlas-r20-torch/docs/atlas-texts-r20-shoes 存在，不引用其数据）",
    ),
]

AXIS_COLS = (["axis_id", "part_id", "part_zh", "axis_no", "axis_zh", "axis_definition",
              "axis_defined", "upstream_axis_terms", "upstream_files", "n_branch_with_value"]
             + ["v_" + b for b in BID]
             + ["measure_noted", "blockers", "blocker_detail", "evidence_refs"])


def rows_axis():
    out = []
    counter = {}
    for a in AXES:
        counter[a["part"]] = counter.get(a["part"], 0) + 1
        part_zh = dict((p[0], p[1]) for p in PARTS)[a["part"]]
        vals = {b: a["v"].get(b, "none") for b in BID}
        r = {
            "axis_id": a["axis_id"], "part_id": a["part"], "part_zh": part_zh,
            "axis_no": counter[a["part"]],
            "axis_zh": a["axis_zh"], "axis_definition": a["definition"],
            "axis_defined": "yes" if a["part"] != "shoes" else "no",
            "upstream_axis_terms": a["upstream_terms"], "upstream_files": a["upstream_files"],
            "n_branch_with_value": sum(1 for b in BID if vals[b] != "none"),
            "measure_noted": a["measure_noted"], "blockers": a["blockers"],
            "blocker_detail": a["detail"], "evidence_refs": a["refs"],
        }
        for b in BID:
            r["v_" + b] = vals[b]
        out.append(r)
    return out


# ------------------------------------------------------- 二 · 支系×部件矩阵
S = "可定"
H = "半可定"
N = "只有名无可核形"
Z = "零证据"
Q = "缺册"

# 上面对照表按「元组顺序」不好读，改用显式字典，逐格给 state 与 basis。
CELL = {
    ("apron", "yunlong"): (H, "关坪只有朵数/题材规矩，无一句写外廓（AE67–AE72）；黑布帕、白石各 0 条；云龙通层『等腰梯形』不得下沉（AE59–AE66）"),
    ("apron", "diannan"): (S, "上窄下宽＋长72/上口72/下口96＋镶边14或16，可引原句两稿（AE01–AE03）；图像仅 1 张群体低清"),
    ("apron", "zhoucheng"): (H, "三件实物著录数字最硬（57×46／97.8×68.3／80×55）但支系未标；无一句写周城围腰形状（AE27–AE32；SR14–SR16）"),
    ("apron", "xizhou"): (Z, "0 条（by-branch dali-xizhou：apron_evidence=无）"),
    ("apron", "fengyu"): (N, "只到颜色与料种（白/绿灯芯绒/红筒绒），照片为群体远景（AE52–AE56）"),
    ("apron", "dengchuan"): (N, "E-L055 摘录文件缺失，无可引原句，只存 locator（AE57）"),
    ("apron", "heqing"): (S, "甸北 12 张实拍把整幅满绣＋宽腰带＋串珠＋流苏钉死（AE09/AE10/AE17–AE25）；六合 0 条；长度只到及膝"),
    ("apron", "lanping"): (Z, "0 条（by-branch lanping：apron_evidence=无）"),
    ("apron", "jinhua"): (H, "『镶浅蓝边＋挑花飘带』＋『蓝白格纹』转述（AE43–AE46/AE75）；两张照片为 staged 摆拍，独立物件照 0"),

    ("jacket", "yunlong"): (H, "关坪只有通层句（斜襟领褂/右衽金绒衣 J-048–J-051）与 PS-09 单面素袖；黑布帕、白石 0 条；通层不得代填"),
    ("jacket", "diannan"): (S, "襟/领/袖/长四要素齐（衬衣＋长衣＋坎肩＋活动袖套，J-001–J-021）；差衣长/通袖/摆宽三量与件数闭合"),
    ("jacket", "zhoucheng"): (S, "两件及膝长衣＋袖口多层滚边＋男装对襟三滴水（J-055–J-060）；领型 0 句"),
    ("jacket", "xizhou"): (H, "有分量最细的著录（前襟50/后襟92/单袖31，R20OS-032）但零图、零结构句，且『喜洲』为待考支系"),
    ("jacket", "fengyu"): (H, "只有装饰分布（衣襟/袖口/前摆/后摆 J-040–J-044），无一件的形制句"),
    ("jacket", "dengchuan"): (N, "上衣 0 句；唯一句子写的是外层领褂（前齐腰/后及腔/右开襟/领低，J-076）"),
    ("jacket", "heqing"): (S, "甸北四要素齐：鸡冠大披领＋前短后长＋领褂最外层（J-022–J-030）；零厘米；六合 0 条"),
    ("jacket", "lanping"): (Z, "0 条；只有『与大理传统截然不同』一句判断"),
    ("jacket", "jinhua"): (H, "『青色右衽衬衫』五字且为摘录转述（J-031–J-033，verbatim=partial）；领/袖/长全无"),

    ("headwrap", "yunlong"): (S, "黑布帕长2.4丈×1尺、折2寸宽、留2尺须四项齐（EW56–EW59）；关坪只有相对描述（EW60/EW84）；缠后高/径 unknown"),
    ("headwrap", "diannan"): (Z, "帕类 0 条，且青年『不戴帽子和头巾』是硬否定；5 条证据全属帽（EW17–EW23）——零证据中的『确认无』型"),
    ("headwrap", "zhoucheng"): (S, "四喻四构件一一对应＋背面绒球/帕脚特写（EW25–EW30）；帕类尺寸 0；新娘冠另有跨册冲突见 conflicts C-01"),
    ("headwrap", "xizhou"): (Z, "0 条（by-branch dali-xizhou：headwrap_evidence=无），属『未查』"),
    ("headwrap", "fengyu"): (H, "帕侧只有『扎染帕成月形绕于额前』一句（EW36–EW41）；帽侧完整（两片鱼尾帽帮缝合）；帕类照片 0"),
    ("headwrap", "dengchuan"): (H, "『白洋布绣花头巾或彩色毛巾＋红毛线缠辫盘系』（EW42–EW44）：缠法一句、材质本身不定"),
    ("headwrap", "heqing"): (S, "甸北唯一有『卸下平放』实物照（EW10/EW11），冠/箍/簪/穗四件可数；方巾 1尺2寸见方两源一致；六合 0 条"),
    ("headwrap", "lanping"): (N, "词条级『中老年打包头或线帽』，无原文无 URL，不可引（EW67）"),
    ("headwrap", "jinhua"): (N, "展签五字『头戴黑色包头』；两张为展讯摆拍，按纪律不当日常形制（EW48/EW55）"),

    ("trousers", "yunlong"): (H, "关坪只有照片黑裙、文字侧无原句（TE22/TE44）；黑布帕下装槽 src=unresolved；白石 0 条"),
    ("trousers", "diannan"): (S, "7 条文字可复述『黑宽腰大裆＋下口扎脚带＋绞腿』（TE03–TE07/TE54）；裤长 0、无单人裤脚近景"),
    ("trousers", "zhoucheng"): (S, "绿直筒＋膝下两圈绣＋喜鹊＋裤脚边（TE08–TE10/TE37–TE39）；全库唯一『膝下第几圈』；尺寸 0"),
    ("trousers", "xizhou"): (Z, "0 条（周城属喜洲镇但支系另立，不得挪用）"),
    ("trousers", "fengyu"): (N, "只证明『有裤』（组件清单），照片多为群像舞姿（TE13/TE40/TE41）"),
    ("trousers", "dengchuan"): (Z, "同一页写了头饰与围裙、独缺下装，连裤还是裙都未注（TE15）——『未注』型零证据"),
    ("trousers", "heqing"): (S, "甸北『宽腰大裆』（文献）＋『黑布宽腿裤』（照片），两词是否同版未注（TE01/TE33–TE36）；六合 0 条"),
    ("trousers", "lanping"): (Z, "0 条；馆藏百褶裙原注提到兰坪，但无征集卡，不据此记值"),
    ("trousers", "jinhua"): (N, "一条现代便服（浅蓝裤）、一条展示套（实穿待核），不能入传统裤计数（TE16/TE52–TE55）"),
}

STATE_COUNTS = {S: 0, H: 0, N: 0, Z: 0, Q: 0}


def rows_matrix():
    out = []
    for bid, zh, grp, keys in BRANCHES:
        r = {"branch_id": bid, "branch_zh": zh, "group": grp, "part_rows_in_volumes": keys}
        for pid, pzh, _ in PARTS:
            if pid == "shoes":
                st, basis = Q, "鞋履部件册未落盘（atlas-part-shoes-v1 缺）；不代填。库内 atlas-texts-r20-shoes 为文本册，非部件册"
            else:
                st, basis = CELL[(pid, bid)]
            r[pid + "_state"] = st
            r[pid + "_basis"] = basis
            STATE_COUNTS[st] += 1
        out.append(r)
    return out


MATRIX_COLS = (["branch_id", "branch_zh", "group", "part_rows_in_volumes"]
               + [c for p in PARTS for c in (p[0] + "_state", p[0] + "_basis")])


# ---------------------------------------------------------------- 三 · 冲突
CONFLICTS = [
    dict(
        conflict_id="C-01", cross_volume="yes",
        topic="周城新娘冠：塔形帽（文本 40×15）对弧面冠（影像区间）",
        parts_involved="头帕（邻接件·帽类）／上衣（无关）",
        side_a_claim="塔形帽胎，帽高 40 cm、帽胎径 15 cm，1980 年代周城征集",
        side_a_value="40 / 15",
        side_a_source="S-OBJ-ZC-05 丽人服装网转录馆藏著录（2016-04-12）；C 级，单源",
        side_b_claim="圆堆花冠：冠体高 21.7［17.9—25.5］、冠总高 31.4［26.0—36.9］、冠宽 24.2［20.0—28.5］，u=17.4%",
        side_b_value="21.7 / 31.4 / 24.2（区间）",
        side_b_source="省博 2020 展 p07 单帧影像估算（600×900，R-A 面宽/口宽双锚）",
        same_object="上游判『不是同一件』：塔形高大于宽，影像宽 232 px > 高 208 px（比值 1.12）",
        volume_owner="头帕册（邻接件登记，不入 V01–V05 帕类变体）；上衣册不涉冠",
        matrix_handling="周城头帕格记『可定』，但冠轴只到影像区间；40 cm 不得当周城冠尺寸使用，二者不互证、不平均、不替换",
        upstream_status="已写 docs/atlas-collection-r20-zhoucheng-crown/verdict.md §5 与 handover；本轮不改其 status",
        reproducible="可：grep 40 厘米 周城 → 只回 S-OBJ-ZC-05 一页；影像复算见 crown-dims.csv",
        settle_by="第二人独立复算 p07；或当代周城冠带尺实拍正/侧各一次；或省博该件藏品卡原件确认测量口径",
        note="委托口径另给『弧冠 12—15』，本册在四册＋本仓 grep『弧冠』『12—15』均无命中（唯一命中是 V&A 角度不确定度 ±12–15°）。按可复核纪律，此处只登记可复现的对侧数值，不采用 12—15。"
    ),
    dict(
        conflict_id="C-02", cross_volume="yes",
        topic="甸南坎肩 2 cm 站领归本件（坎肩）还是上衣",
        parts_involved="上衣（领式轴）／坎肩（无袖外层件）",
        side_a_claim="站领是坎肩的领：『大镶滚坎肩（2 cm 站领、肩窝 33 cm、空心银扣）』",
        side_a_value="2 cm 站领（属 VL-02）",
        side_a_source="jacket-v1/vest-layer.csv VL-02（J-013/J-014，A 级）",
        side_b_claim="把站领挂到上衣，会使上衣多出一个『立领』要素",
        side_b_value="（不存在的立领上衣）",
        side_b_source="同册 VL-02 note：『站领属本件，误挂到上衣会造出一个不存在的「立领上衣」』",
        same_object="同一件衣服的领，归属错位（不是两说对立）",
        volume_owner="上衣册（vest-layer 专列）已纠；围腰册、头帕册不涉",
        matrix_handling="上衣·甸南的领式轴只取『方领』（上衣本体，J-001 系）；站领不入上衣领式轴，改记在坎肩件",
        upstream_status="上游已纠，本轮照抄，不重判",
        reproducible="可：vest-layer.csv 第 2–3 行；jacket-evidence.csv 无『立领』命中",
        settle_by="已由上游 VL-02 定；若日后要动，须先有一张坎肩与上衣同框的分解照",
        note="本册不新立『坎肩』为第六部件：它属上衣册的件级分栏（VL 表），不单独立册。"
    ),
    dict(
        conflict_id="C-03", cross_volume="yes",
        topic="围腰：甸南「扇形」对甸北「整幅满绣」——三态未定如何进矩阵",
        parts_involved="围腰（同一部件，两支系）",
        side_a_claim="甸南：上窄下宽扇形黑绸，长72／上口72／下口96，两侧直镶 14 或 16",
        side_a_value="72 / 72 / 96；镶边 14 或 16",
        side_a_source="E-L013 鹤庆县政府（AE02）＋S02 州政府（AE03）；A 级，两稿镶边值冲突",
        side_b_claim="甸北：整幅矩形满绣＋宽腰带＋串珠＋流苏（12 张实拍）；文献另写『上窄下宽的扇形』",
        side_b_value="无任何 cm；长度只到及膝；『二尺四左右』约数",
        side_b_source="AE09/AE10（文献）＋AE17–AE25（照片）；文献扇形与甸南同一作者同一篇（AE40）",
        same_object="三态未定：A 两件不同实物／B 同一物两种描述／C 同支内变体（新娘 vs 日常）。本册不选边",
        volume_owner="围腰册（same-name-diff-thing.md 已判三态未定，errata open）",
        matrix_handling="两格各自照判：甸南『可定』（文字级梯形，有分口尺寸）、鹤庆『可定』（图像级整幅）；两格 basis 互不引用，格内注明『两支系是否同一形制＝三态未定』，不合并、不互校",
        upstream_status="qc/errata.yaml 相关条 status 不动；本册不改",
        reproducible="可：same-name-diff-thing.md §三 三态表；AE40 为两支系共用句",
        settle_by="甸北新娘/盛装正面全身＋侧廓各 1 张；或甸南任一件平铺俯拍；或 E-L002 作者图版说明",
        note="矩阵允许两个相邻格都写『可定』而形制互相矛盾——这正是本册存在的理由：可定的是『该支系该部件有可引结构句』，不是『全库只有一个形』。"
    ),
    dict(
        conflict_id="C-04", cross_volume="no",
        topic="委托口径『弧冠 12—15』无可复现出处",
        parts_involved="头帕（周城冠）",
        side_a_claim="委托方给的『弧冠 12—15』",
        side_a_value="12—15（单位未注）",
        side_a_source="本轮任务书（非库内文件）",
        side_b_claim="库内可复现的弧面冠数值只有影像区间 21.7／31.4／24.2，文本侧只有 40／15 的塔形帽",
        side_b_value="21.7 / 31.4 / 24.2（区间）；40 / 15（另一件）",
        side_b_source="crown-dims.csv CD-01；verdict.md §3 表",
        same_object="无法判定：12—15 的量目（冠高？冠宽？冠围？）不明",
        volume_owner="头帕册／周城冠专项",
        matrix_handling="不采用 12—15；矩阵只记可复现的影像区间，另在 README『口径待核』列出",
        upstream_status="不涉及（上游无此数）",
        reproducible="否：grep -rn '弧冠' '12—15|12–15|12-15' 全仓无相关命中（唯一命中为 V&A 角度 ±12–15°）",
        settle_by="请委托方给出 12—15 的出处文件与量目；否则本册按『无可复现』处理，不落数",
        note="登记此条不为追责，只为让后来人不必再搜一遍；也防止有人把 12—15 与 40 折中成 26。"
    ),
]

CONFLICT_COLS = ["conflict_id", "cross_volume", "topic", "parts_involved",
                 "side_a_claim", "side_a_value", "side_a_source",
                 "side_b_claim", "side_b_value", "side_b_source",
                 "same_object", "volume_owner", "matrix_handling",
                 "upstream_status", "reproducible", "settle_by", "note"]


# ------------------------------------------------------------------- 写文件
def write_csv(name, cols, rows, multivalue=()):
    path = os.path.join(D, name)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            rr = dict(r)
            for k in multivalue:
                if k not in rr:
                    continue
                v = rr[k]
                rr[k] = "; ".join(v) if isinstance(v, list) else v
            w.writerow(rr)
    print("written", name, len(rows), "rows")


def check():
    ax = rows_axis()
    assert len(ax) == 12, len(ax)
    assert [a["axis_id"] for a in ax] == ["AP-1", "AP-2", "JA-1", "JA-2", "JA-3", "JA-4",
                                           "JA-5", "HW-1", "HW-2", "TR-1", "TR-2", "SH-1"]
    # 每部件轴数
    per = {}
    for a in ax:
        per[a["part_id"]] = per.get(a["part_id"], 0) + 1
    assert per == {"apron": 2, "jacket": 5, "headwrap": 2, "trousers": 2, "shoes": 1}, per
    # 每个 value 合法
    ok = {"text", "object", "photo", "text+photo", "object+text", "none"}
    for a in ax:
        for b in BID:
            assert a["v_" + b] in ok, (a["axis_id"], b, a["v_" + b])
    # 有值支系数与列一致
    for a in ax:
        n = sum(1 for b in BID if a["v_" + b] != "none")
        assert a["n_branch_with_value"] == n
    # 缺册轴必须全 none
    sh = [a for a in ax if a["part_id"] == "shoes"][0]
    assert all(sh["v_" + b] == "none" for b in BID)
    assert sh["axis_defined"] == "no"

    mx = rows_matrix()
    assert len(mx) == 9, len(mx)
    assert len(mx[0]) == len(MATRIX_COLS)
    # 45 格，且四态+缺册计数固定
    cells = [(p[0], r["branch_id"]) for r in mx for p in PARTS]
    assert len(cells) == 45
    counts = {}
    for (pid, bid) in cells:
        st = (Q if pid == "shoes" else CELL[(pid, bid)][0])
        counts[st] = counts.get(st, 0) + 1
    assert counts == {"可定": 11, "半可定": 10, "只有名无可核形": 7, "零证据": 8, "缺册": 9}, counts
    # 四册 36 格必须无『缺册』
    assert all(r[p[0] + "_state"] != Q for r in mx for p in PARTS if p[0] != "shoes")

    cf = CONFLICTS
    assert len(cf) == 4
    assert sum(1 for c in cf if c["cross_volume"] == "yes") == 3

    print("ASSERT-OK axes=12 parts=5 cells=45 states=%s cross_conflicts=3" % counts)


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    if arg == "--check":
        check()
    elif arg == "axis":
        write_csv("part-axis-register.csv", AXIS_COLS, rows_axis())
    elif arg == "matrix":
        write_csv("branch-part-matrix.csv", MATRIX_COLS, rows_matrix())
    elif arg == "conflicts":
        write_csv("conflicts.csv", CONFLICT_COLS, CONFLICTS)
    elif arg == "all":
        write_csv("part-axis-register.csv", AXIS_COLS, rows_axis())
        write_csv("branch-part-matrix.csv", MATRIX_COLS, rows_matrix())
        write_csv("conflicts.csv", CONFLICT_COLS, CONFLICTS)
        check()
    else:
        print("用法: axis|matrix|conflicts|all|--check")
