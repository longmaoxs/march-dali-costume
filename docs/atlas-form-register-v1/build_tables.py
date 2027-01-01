# -*- coding: utf-8 -*-
"""五册形制进度表：按「部件×支系」把五册部件专档摊成矩阵。

v2（2026-12-26 第二轮）：
  ① 九支合册口径不动，另把 15 个「有独立支系名的 L3」按 rule 扩进矩阵 → 24 行；
  ② 鞋履册（jinhua-lane-academic/docs/atlas-part-footwear-v1）已落盘，9 格「缺册」换成实判，
     鞋履轴由 1 轴扩为 3 轴（头形与翘／底结构／帮高与鞋口）；
  ③ 新增 conflicts C-05（鞋履册船形 vs 翘头件名）与 C-06（本册判据与上游支系级状态词 7 处不一致）。

数据即常量。只读上游各册的既有证据行（人工摘录进常量），不自动跨册互证。
用法：
    python3 build_tables.py axis        # 只写 part-axis-register.csv
    python3 build_tables.py matrix      # 只写 branch-part-matrix.csv
    python3 build_tables.py conflicts   # 只写 conflicts.csv
    python3 build_tables.py all         # 三张表全写
    python3 build_tables.py --check     # 只跑断言
"""
import csv
import os
import re
import sys

D = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 九支系口径
# 沿用 docs/atlas-branch-dossiers/README.md §二 九支系合册口径（不动上游）
BRANCHES = [
    ("yunlong", "云龙（含长新/关坪）", "G5 云龙山地", "yunlong-guanping; yunlong-heibupa; yunlong-baishi", "云龙县"),
    ("diannan", "甸南（鹤庆·金墩）", "G2 鹤庆坝区（南）", "heqing-diannan", "鹤庆县"),
    ("zhoucheng", "周城（大理）", "G1 洱海坝区", "dali-zhoucheng", "大理市"),
    ("xizhou", "喜洲（大理）", "G1 洱海坝区", "dali-xizhou", "大理市"),
    ("fengyu", "凤羽（洱源）", "G3 洱源坝区/高寒", "eryuan-fengyu", "洱源县"),
    ("dengchuan", "邓川右所（洱源）", "G3 洱源坝区", "eryuan-dengchuan", "洱源县"),
    ("heqing", "鹤庆（松桂六合，含甸北）", "G2 鹤庆坝区＋六合山区", "heqing-dianbei; heqing-liuhe", "鹤庆县"),
    ("lanping", "兰坪（含拉玛/那马）", "G7 州外延伸（山区）", "lanping", "兰坪县（州外）"),
    ("jinhua", "金华（剑川）", "G4 剑川坝区", "jianchuan-jinhua", "剑川县"),
]
BID = [b[0] for b in BRANCHES]

# 扩支：五册 by-branch 里，除九支 12 行之外的 15 个有独立支系名的 L3 行。
# 通层（dali-yunnan／yunlong-shandi／heqing-county／jianchuan-county）、
# 地点行（dali-jiangwei-shaping／dali-taiyi／heqing-songgui-beiya）、
# 域外参照与附录（taiyi-zheme／guizhou-ref／appendix-guizhou）一律不入矩阵，名单见 coverage-of-branches.md。
EXTRA = [
    ("jianchuan-sanhe", "剑川三河", "G4 剑川坝区", "jianchuan-sanhe", "剑川县"),
    ("jianchuan-shaxi", "剑川沙溪（待考）", "G4 剑川坝区", "jianchuan-shaxi", "剑川县"),
    ("eryuan-laping", "洱源腊坪", "G3 洱源（山地）", "eryuan-laping", "洱源县"),
    ("eryuan-xishan-qiaohou", "洱源西山／乔后", "G3 洱源（山地）", "eryuan-xishan-qiaohou", "洱源县"),
    ("dali-haidong", "大理海东", "G1 洱海坝区", "dali-haidong", "大理市"),
    ("dali-wase", "大理挖色", "G1 洱海坝区", "dali-wase", "大理市"),
    ("dali-yinqiao", "大理银桥／湾桥／凤仪（待考）", "G1 洱海坝区", "dali-yinqiao", "大理市"),
    ("dali-shangguan", "大理上关／双廊", "G1 洱海坝区", "dali-shangguan", "大理市"),
    ("binchuan", "宾川（含萂村）", "G6 宾川坝区", "binchuan", "宾川县"),
    ("xiangyun", "祥云（禾甸／米甸）", "G6 州内其他", "xiangyun", "祥云县"),
    ("midu", "弥渡", "G6 州内其他", "midu", "弥渡县"),
    ("weishan", "巍山", "G6 州内其他", "weishan", "巍山县"),
    ("yangbi", "漾濞", "G6 州内其他", "yangbi", "漾濞县"),
    ("lijiang-jiuhe", "丽江九河", "G7 州外", "lijiang-jiuhe", "玉龙县（州外）"),
    ("baoshan-ashizhai", "保山阿石寨", "G7 州外", "baoshan-ashizhai", "保山市隆阳区（州外）"),
]
XID = [b[0] for b in EXTRA]

PARTS = [
    ("apron", "围腰", "jinhua-lane-academic/docs/atlas-part-apron-v1"),
    ("jacket", "上衣", "jinhua-lane-overseas/docs/atlas-part-jacket-v1"),
    ("headwrap", "头帕", "jinhua-lane-academic/docs/atlas-part-headwrap-v1"),
    ("trousers", "下装", "jinhua-lane-academic/docs/atlas-part-trousers-v1"),
    ("shoes", "鞋履", "jinhua-lane-academic/docs/atlas-part-footwear-v1"),
]

# ------------------------------------------------------- 一 · 部件×轴登记表
# value 取值：text / object / photo / text+photo / object+text / none
# 九列只登记九支合册支；扩支 15 支的轴级有值不并入本表（见 register-rule.md §四·五）。
REGISTER_SCOPE = "9 支合册（扩支 15 支不入本表，其逐格依据见 branch-part-matrix.csv 的 basis）"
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
        v={"diannan": "text", "zhoucheng": "object+text"},
        measure_noted="部分（甸南长/上口/下口分列；周城馆卡『长/宽』部位未注）",
        blockers="量法不明;仅器物;支系未注",
        detail="甸南 72/72/96＋镶边 14 或 16（AE02/AE03，两稿冲突并列）；周城三件实物 57×46、97.8×68.3、80×55＋腰头10 全部未标到周城（SR14–SR16），不得当周城值；周城另有 SP20-06（村志稿 A 级）三级长度档（少女盖膝以上／中年过膝／老年没过小腿），只到相对词、无 cm，故本轴记 object+text 而不记 text：object 是长宽数（部位未注），text 是长度档（无 cm）；甸北只有『二尺四左右』约数与照片估算 38–46，三者互不校。",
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
        detail="甸北『24 纵子／365 圈』为象征数（EW01 系，两套说法并列）；周城青年/老年两档两形（EW25/EW26）。层数序列写得最细的是剑川三河『少幼单层／青少年双层／婚后八至十余层』（EW49–EW53），**三河不在九支系口径内**，本轮已按扩支规则收进矩阵（见 branch-part-matrix.csv），但不进本表九列。",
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
        axis_id="SH-1", part="shoes", axis_zh="鞋头翘法（含头形）",
        definition="鞋头的形（尖／圆／方／船形／凤头／兽面／分头）与上翘程度（高翅／微翘／平）。判据是原句有头形词或影像能辨鞋头。**「翘头」是结构轴取值，「船形」是型名，不互换；「圆口」是鞋口形，不入本轴。**",
        upstream_terms="footwear-v1 variants V01 船形鞋（鞋头高翅）／V05 翘头平绣鞋／V07 凤头鞋／V08 分头鞋／V09 兽头童鞋",
        upstream_files="footwear-v1/variants.csv、footwear-evidence.csv",
        v={"diannan": "text", "fengyu": "photo"},
        measure_noted="不适用（形制轴）",
        blockers="仅描述;仅照片;支系未注",
        detail="甸南『红色缎面绣花尖绑鞋』（FE03）＋『鞋似船形、三层牛皮底』（FE27/FE28）；凤羽『船形绣花鞋一对陈列：鞋头高翘成尖』（FE75，B 级逐帧）。全支系鞋长仍为 0（SR23/SR27）。**不得把「翘头」件直接算作船形鞋**（V05 note），见 conflicts.csv C-05。",
        refs="footwear FE03,FE27,FE28,FE75; variants V01,V05,V07,V08; size-ranges SR23,SR27",
    ),
    dict(
        axis_id="SH-2", part="shoes", axis_zh="鞋底结构",
        definition="底的层数与材质（多层布底／千层底／三层牛皮／革底／平底／编结底）与底形。**层是层数不是厘米**；「鞋高」不是帮高，「鞋宽」不是鞋头宽。",
        upstream_terms="footwear-v1 variants V01 布底／多层布底／甸南三层牛皮、V03 千层底、V05 多层布底（七／八层）、V12 编结底、V17 革底",
        upstream_files="footwear-v1/variants.csv、size-ranges.csv（SR21）",
        v={"diannan": "text", "zhoucheng": "text", "jinhua": "text", "lanping": "photo"},
        measure_noted="部分（甸南三层为层数、金华千层底为形容，均不可折厘米；SR21 已把单位锁死在「层」）",
        blockers="仅描述;仅照片;量法不明;支系未注",
        detail="甸南『鞋底一般用三层牛皮制作』（FE27，A 级）；周城『布底绣花鞋』（FE07）；金华『千层底圆口绣花鞋』（FE20）；兰坪『白布鞋：白色鞋面、平底、无绣、鞋口低』（FE78）——但 FE78 拍摄地在泸水洛本卓（拉玛人、怒江州外），只作对照、不记到兰坪。**千层底与三层牛皮是底结构两极（多—少、布—皮），两侧都不可折厘米**（V03 note）。",
        refs="footwear FE07,FE20,FE27,FE78; variants V03,V05,V17; size-ranges SR21,SR22",
    ),
    dict(
        axis_id="SH-3", part="shoes", axis_zh="帮高与鞋口",
        definition="鞋帮高（鞋口到鞋底）与鞋口形（敞口／低帮／剪刀口）。判据是原文有帮高值，或侧面影像能量鞋口到鞋底的距离。**「鞋高」是整高（含后跟护片），不得当帮高**；「靴」这一轴全库不成立。",
        upstream_terms="footwear-v1 variants V13 靴（0 条）、V11 剪刀口、V01 低帮（敞口）",
        upstream_files="footwear-v1/variants.csv、size-ranges.csv（SR29/SR30）",
        v={},
        measure_noted="无（全库 0 条；SR29）",
        blockers="无证据;量法不明",
        detail="**全库鞋帮高 0 条**：CTCCC 第三值是「鞋高」（整高），不是帮高；照片又都无侧面（SR29）。靴（V13）之所以不能立，根在这里。唯一能替帮高的只有「敞口／低帮」两个定性词（FE78 系），不能读数。鞋跟高同样 0 条（SR30）。",
        refs="footwear size-ranges SR16–SR20（鞋高≠帮高）、SR29、SR30；variants V11,V13",
    ),
]

# ------------------------------------------------- 一·B · 轴型（v4 口径统一）
# 委决 2026-12-26 晚：C-07 不按「部件」推广也不按「部件」保留，改按「轴型」统一。
#   量目型 = 轴的值是一个尺寸或一个数的关系；
#   枚举型 = 轴的值是一个结构档位。
# 规则：量目型轴判「可定」必须有量目出处（写清量目名与量法）；
#       枚举型轴不要求量目，只要求可引原句（或本轴判据允许的原图）的结构描述。
# 这不是新收紧，是把 register-rule §三「量法或形制有出处」里被读松的「或」落到实处的执行。
AXIS_TYPES = {
    "AP-1": ("枚举型", "取值是轮廓档位（整幅矩形／上窄下宽／等腰梯形／弧面），判据是原句或原图能把外缘画出来；本轴不含尺寸"),
    "AP-2": ("量目型", "取值是长／上口宽／下口宽／镶边宽的分项数值关系，要求能算分口比"),
    "JA-1": ("枚举型", "取值是襟向档位（右衽／对襟／斜襟／大襟／旁扣）"),
    "JA-2": ("枚举型", "取值是领型档位（方领／圆领／立领／鸡冠大披领／无领）"),
    "JA-3": ("枚举型", "取值是袖的结构档位（长短／袖套／袖箍／滚边道数）；段数≠层数；袖长 cm 全库仅喜洲单袖 31 一条，不构成本轴取值"),
    "JA-4": ("量目型", "取值是横向轮廓量（身宽／摆宽／通袖），且只认注明部位的数值"),
    "JA-5": ("量目型", "取值是衣长的数值；相对词（及膝／前短后长）只算档，不算量，单靠相对词不能支撑本轴可定"),
    "HW-1": ("枚举型", "取值是缠法结构档位（长条缠绕／方巾折叠／立起成弧／两片缝合／帕＋箍簪）；缠后高与径是量目，全库 unknown，不构成本轴取值"),
    "HW-2": ("枚举型", "取值是层级序数（层／圈／几幅拼成）；层数是序数不是尺寸"),
    "TR-1": ("枚举型", "取值是裤型档位（宽腰大裆／直筒／阔腿宽脚／裙）；裤长与裤脚宽是量目，本册未立轴"),
    "TR-2": ("枚举型", "取值是收法档位（扎脚带／绑腿／护腿）；束口位置（距下口多少）是附带量目，不是本轴主值"),
    "SH-1": ("枚举型", "取值是鞋头形与翘法档位（尖／圆／方／船形／凤头／兽面／高翅／微翘／平）；鞋长与鞋宽是量目，本册未立轴（SSR 全库 0 条）"),
    "SH-2": ("枚举型", "取值是底结构档位（层数／材质／底形）；层是序数不是厘米，「鞋底厚 cm」全库 0 条，不构成本轴取值"),
    "SH-3": ("量目型", "取值是帮高（鞋口到鞋底）；鞋口形（敞口／低帮／剪刀口）是附带定性档，不能替帮高；全库帮高 0 条"),
}

AXIS_COLS = (["axis_id", "part_id", "part_zh", "axis_no", "axis_zh", "axis_type", "axis_definition",
              "axis_type_reason", "axis_defined", "upstream_axis_terms", "upstream_files", "n_branch_with_value",
              "register_scope"]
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
            "axis_type": AXIS_TYPES[a["axis_id"]][0],
            "axis_type_reason": AXIS_TYPES[a["axis_id"]][1],
            "axis_defined": "yes",
            "upstream_axis_terms": a["upstream_terms"], "upstream_files": a["upstream_files"],
            "n_branch_with_value": sum(1 for b in BID if vals[b] != "none"),
            "register_scope": REGISTER_SCOPE,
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

# 九支 × 四册（上一轮 36 格，逐格已写 basis 并验收；**本轮不动一格**，仅新增鞋履列）
CELL = {
    ("apron", "yunlong"): (H, "关坪只有朵数/题材规矩，无一句写外廓（AE67–AE72）；黑布帕、白石各 0 条；云龙通层『等腰梯形』不得下沉（AE59–AE66）"),
    ("apron", "diannan"): (S, "上窄下宽＋长72/上口72/下口96＋镶边14或16，可引原句两稿（AE01–AE03）；图像仅 1 张群体低清。**v5 同源成套（第七源）**：`DN-06`（WS20-DN-06，鹤庆文史资料第3辑·谢嘉槐·1940 年代中期回忆，片区层 A 级）「围腰长且大，常用黑色面料，长72cm，上口宽72cm，下口宽96cm，左右两侧直镶各宽16cm绿色缎料边」——量目＝长／上口宽／下口宽／单侧镶边宽，量法＝**平铺直线量**（原文未注是否含镶边、是否含褶，故只判可定、不据此做换算或折边）；长与上口宽同为 72 系原文并列给值，不作笔误。镶边此处写 **16cm**、E-L013 鹤庆县政府稿写 **14cm**，两源各写多少只登记不裁（C-09）。`DN-07` 把手 35×3.5／腰带 58×3 属附件层，不入宽长关系。**同源成套只算 1 个来源组**（C-08）"),
    ("apron", "zhoucheng"): (S, "SP20-06（村志稿 A 级，落周城）「女性从老到少一律都系围腰，少女盖至膝盖以上，中年过膝，老年一直没过小腿，且黑或兰色；腰子用漂白布缝制，边脚以白丝线绣福寿花／万字花／石榴花／蝴蝶花」——三级长度档＋材质＋绣样，落 AP-2 的长项（只有相对词、无 cm）；器物三件 57×46／97.8×68.3／80×55＋腰头 10 仍支系未标（AE27–AE32；SR14–SR16），不与村志句互推"),
    ("apron", "xizhou"): (Z, "0 条（by-branch dali-xizhou：apron_evidence=无）"),
    ("apron", "fengyu"): (N, "只到颜色与料种（白/绿灯芯绒/红筒绒），照片为群体远景（AE52–AE56）"),
    ("apron", "dengchuan"): (N, "E-L055 摘录文件缺失，无可引原句，只存 locator（AE57）"),
    ("apron", "heqing"): (S, "甸北 12 张实拍把整幅满绣＋宽腰带＋串珠＋流苏钉死（AE09/AE10/AE17–AE25）；六合 0 条；长度只到及膝"),
    ("apron", "lanping"): (Z, "0 条（by-branch lanping：apron_evidence=无）"),
    ("apron", "jinhua"): (H, "『镶浅蓝边＋挑花飘带』＋『蓝白格纹』转述（AE43–AE46/AE75）；两张照片为 staged 摆拍，独立物件照 0"),

    ("jacket", "yunlong"): (H, "关坪只有通层句（斜襟领褂/右衽金绒衣 J-048–J-051）与 PS-09 单面素袖；黑布帕、白石 0 条；通层不得代填"),
    ("jacket", "diannan"): (S, "襟/领/袖/长四要素齐（衬衣＋长衣＋坎肩＋活动袖套，J-001–J-021）；差衣长/通袖/摆宽三量与件数闭合。**v5 同源成套**：`DN-03` 长衣「如男长衫状，前襟下摆齐大腿中部」——JA-5 量目＝前襟下摆位置、量法＝**以大腿中部为参照的相对档**（按 §三·二 相对参照合规，不要求 cm）；「衣袖比衬衣短 15cm」是**两件袖长差值、不是袖长**（袖长仍 0），袖口宽 24cm、袖套长 22 宽 25cm 入 JA-3；`DN-04` 坎肩「2cm 站领」按 C-02 归坎肩件、**不入上衣领式轴**，「肩窝 33cm（原文『足有 33cm』）」口径不明（肩宽／肩窝围／两肩点距三解）→ **只记 band**，不据此抬 JA-4；`DN-02` 衬衣只到袖口五色花边（装饰位，不入轴）。同源成套只算 1 个来源组（C-08）"),
    ("jacket", "zhoucheng"): (S, "两件及膝长衣＋袖口多层滚边＋男装对襟三滴水（J-055–J-060）；领型 0 句"),
    ("jacket", "xizhou"): (H, "有分量最细的著录（前襟50/后襟92/单袖31，R20OS-032）但零图、零结构句，且『喜洲』为待考支系"),
    ("jacket", "fengyu"): (H, "只有装饰分布（衣襟/袖口/前摆/后摆 J-040–J-044），无一件的形制句"),
    ("jacket", "dengchuan"): (N, "上衣 0 句；唯一句子写的是外层领褂（前齐腰/后及腔/右开襟/领低，J-076）"),
    ("jacket", "heqing"): (S, "甸北四要素齐：鸡冠大披领＋前短后长＋领褂最外层（J-022–J-030）；零厘米；六合 0 条"),
    ("jacket", "lanping"): (Z, "0 条；只有『与大理传统截然不同』一句判断"),
    ("jacket", "jinhua"): (H, "『青色右衽衬衫』五字且为摘录转述（J-031–J-033，verbatim=partial）；领/袖/长全无"),

    ("headwrap", "yunlong"): (S, "黑布帕长2.4丈×1尺、折2寸宽、留2尺须四项齐（EW56–EW59）；关坪只有相对描述（EW60/EW84）；缠后高/径 unknown"),
    ("headwrap", "diannan"): (Z, "帕类 0 条，且青年『不戴帽子和头巾』是硬否定；5 条证据全属帽（EW17–EW23）——零证据中的『确认无』型。**v5 同源成套**：`DN-01` 给出整顶帽的结构与量目（平顶圆形、平顶与帽口两层连体、上层扁平、下层 60 道褶、两层间篾环作衬、帽檐直径 30cm／帽口 15cm／帽厚约 3cm），`WS20-06` 另记 40 年代中期「改良风俗」**「把包头帕改为帽子」**——即帕类为零的直接原因。但**帽不是帕**：头帕轴（HW-1 缠法／HW-2 层级）判的是帕类缠折与层数，按 C-01／C-02 体例帽只作邻接件入 basis，**不得用帽把本格抬起来**（否则等于用帽代帕，宾川头帕已因同一逻辑降格）。故维持零证据"),
    ("headwrap", "zhoucheng"): (S, "四喻四构件一一对应＋背面绒球/帕脚特写（EW25–EW30）；另 SP20-01/SP20-02（村志稿 A 级）「男子头上打白布包头（长二丈四尺，宽二尺，两头绣花，吊有玻璃圆珠）」，单位尺（长／宽），量的是**布幅**不是缠后高／径，二者不得互推；帕类缠后尺寸仍 0；新娘冠另有跨册冲突见 C-01"),
    ("headwrap", "xizhou"): (Z, "0 条（by-branch dali-xizhou：headwrap_evidence=无），属『未查』"),
    ("headwrap", "fengyu"): (H, "帕侧只有『扎染帕成月形绕于额前』一句（EW36–EW41）；帽侧完整（两片鱼尾帽帮缝合）；帕类照片 0"),
    ("headwrap", "dengchuan"): (H, "『白洋布绣花头巾或彩色毛巾＋红毛线缠辫盘系』（EW42–EW44）：缠法一句、材质本身不定"),
    ("headwrap", "heqing"): (S, "甸北唯一有『卸下平放』实物照（EW10/EW11），冠/箍/簪/穗四件可数；方巾 1尺2寸见方两源一致；六合 0 条"),
    ("headwrap", "lanping"): (H, "R22-S01（金锄头文库转载《兰坪县拉玛人服饰艺术探析》，C 级，原刊未核）『五十岁以下的男性…头顶包长条黑布帕子』：部位＋材质（黑布）＋颜色（黑）＋穿法（包）＋形（长条）；**男装，分性别记**；缺层数／圈数／结位 → 半可定（HW-1 缠法单轴，枚举型）"),
    ("headwrap", "jinhua"): (N, "展签五字『头戴黑色包头』；两张为展讯摆拍，按纪律不当日常形制（EW48/EW55）"),

    ("trousers", "yunlong"): (H, "关坪只有照片黑裙、文字侧无原句（TE22/TE44）；黑布帕下装槽 src=unresolved；白石 0 条"),
    ("trousers", "diannan"): (S, "7 条文字可复述『黑宽腰大裆＋下口扎脚带＋绞腿』（TE03–TE07/TE54）；裤长 0、无单人裤脚近景。**v5 同源成套**：`DN-05`「裤子为宽腰大裆裤…穿时裤腿下口 10cm 处用扎脚带束紧」——TR-1 宽腰大裆、TR-2 扎脚带束紧（结构档位）两轴有值；但 10cm 是**位置量（自裤脚向上）不是围度**，裤脚围仍为 0，裤长／腰围／裆深亦未提；扎脚带规格全篇未给（同源成套只算 1 个来源组，C-08）"),
    ("trousers", "zhoucheng"): (S, "绿直筒＋膝下两圈绣＋喜鹊＋裤脚边（TE08–TE10/TE37–TE39）；另 SP20-01/SP20-03（村志稿 A 级）「大短裤一条（裤管约八至九寸）」，量目是**裤管宽窄**（8—9 寸，band 不改单值），不是裤长；SP20-01 另有『腿上打绣花绑腿（白布）』属 legwear、不入裤型；裤长仍 0"),
    ("trousers", "xizhou"): (Z, "0 条（周城属喜洲镇但支系另立，不得挪用）"),
    ("trousers", "fengyu"): (N, "只证明『有裤』（组件清单），照片多为群像舞姿（TE13/TE40/TE41）"),
    ("trousers", "dengchuan"): (Z, "同一页写了头饰与围裙、独缺下装，连裤还是裙都未注（TE15）——『未注』型零证据"),
    ("trousers", "heqing"): (S, "甸北『宽腰大裆』（文献）＋『黑布宽腿裤』（照片），两词是否同版未注（TE01/TE33–TE36）；六合 0 条"),
    ("trousers", "lanping"): (Z, "0 条；馆藏百褶裙原注提到兰坪，但无征集卡，不据此记值"),
    ("trousers", "jinhua"): (N, "一条现代便服（浅蓝裤）、一条展示套（实穿待核），不能入传统裤计数（TE16/TE52–TE55）"),

    # 鞋履（本轮新增：鞋履册已落盘）
    ("shoes", "yunlong"): (Z, "三行全空：关坪 FE89 列「鞋」但鞋部不可判；黑布帕 FE33 绞腿槽位 src=unresolved（连穿不穿腿绑都无原文）；白石 0 条。通层「胶底绣花鞋」属 yunlong-shandi，不得下沉"),
    ("shoes", "diannan"): (S, "FE03 红色缎面绣花尖绑鞋（B）；FE27 鞋底三层牛皮、鞋似船形（A）；FE28 船形三层牛皮底（B）；FE02「鞋颜」调节松紧（A）。可定的支撑是 SH-1（尖／船形）与 SH-2（三层牛皮底）两条**枚举型**轴；甸南同时是全库唯一另有量目出处的支（SR21「鞋底厚」单位=层、量法=层数），量目只是加分项、不是过关条件；层≠厘米（SR21）、鞋长 0（SR23）；尖绑／船形／鞋颜三说并列不合并；**v5 同源成套**：`DN-09`「常用桃红色缎料做帮，两侧绣有花边…鞋底常用牛皮三层。鞋如『船』，俗称『船形绣花鞋』」——SH-1 船形、SH-2 牛皮三层底两条枚举型轴再获一处**同支、同源组**支撑；「三层」是**层数不是厚度**（不得折 cm、不得与 SR21 的『3 层』互推为底厚）；鞋长／鞋宽／鞋码／底厚全篇未给（SH-3 帮高仍 0）。同源成套只算 1 个来源组（C-08）"),
    ("shoes", "zhoucheng"): (S, "FE06 新娘绣花鞋（B）；FE07 新郎布底绣花鞋（B，SH-2 底结构有值）；FE08 老年分头鞋「形似小驳船」（B，SH-1 头形有值）；SP20-01（村志稿 A 级）「脚穿扎满红绒珠的芝麻草鞋（花线做的，有各种颜色的花草鞋），又称『凤凰头鞋』」。v4 按轴型重判：SH-1／SH-2 是枚举型轴，只要求结构描述，**不要求量目**，故 v3 的「退回半可定」撤销（C-07 结案）；鞋长 0（SR25 仅零证据行）、底厚 0 仍如实记，但不影响本格"),
    ("shoes", "xizhou"): (Z, "0 条（周城属喜洲镇但支系另立，不得挪用）"),
    ("shoes", "fengyu"): (S, "FE75（B 级逐帧）船形绣花鞋一对陈列：鞋头高翘成尖、鞋尾起立成尾扣、鞋口大敞、口沿缀银泡串——SH-1（枚举型）有结构描述，v4 按轴型回可定（v3 的退回撤销）；FE12 只到绣色（C）；FE87 明写不作鞋证据；本支 size-ranges 仍是 0 行（鞋长／帮高全空），只在量目型轴上无值，不影响枚举型轴；上游 by-branch 记『弱（只到绣色）』，不一致见 C-06"),
    ("shoes", "dengchuan"): (N, "FE36（C）一帧里 1 只儿童绣花鞋＋8–9 只鞋垫：件数不可当双数、童鞋不入成人型谱"),
    ("shoes", "heqing"): (N, "甸北 FE70 蹲姿只见鞋面（黑面有绣），鞋型与鞋底不可判；FE31 绑腿布属 legwear；六合 0 条"),
    ("shoes", "lanping"): (H, "FE78（B）白布鞋多双：白面、平底、无绣、鞋口低——但拍摄地为泸水洛本卓（拉玛人、怒江州外），只能作对照、不记到兰坪"),
    ("shoes", "jinhua"): (S, "FE20（B）千层底圆口绣花鞋：SH-2（枚举型）底结构有专名「千层底」（层数＋布底档位，不折厘米），v4 按轴型回可定（v3 的退回撤销）；FE21 黑布鞋（C）；本支 size-ranges 0 行，鞋长／帮高全空（SH-3 量目型无值）；原为展签摘录、无鞋件近景——此点仍记在 basis，不影响枚举型轴；童鞋 FE71/FE72 单列不入成人型谱"),
}

# 扩支 15 支 × 5 部件（本轮新增 75 格）
CELL_X = {
    # 剑川三河
    ("apron", "jianchuan-sanhe"): (H, "AE47–AE49『黑围腰＋蓝镶边＋淡蓝装饰＋前蓝后黑双飘带』系法最清楚，但无一句写外廓、无一分尺寸（腰带 2 米不属围腰）→ AP-1/AP-2 两轴皆无值"),
    ("jacket", "jianchuan-sanhe"): (H, "J-034–J-036 内衣＋外衣、前短后长（JA-5 只到相对词档），领与袖型未写；PS-08 人台单面 3/4 侧"),
    ("headwrap", "jianchuan-sanhe"): (S, "EW49/EW50/EW52/EW53 少幼单层兔耳／青少年双层环扎翻披／婚后八至十余层：缠法与层级两轴齐；层数是序数不入尺寸；中老年档缺老年原句"),
    ("trousers", "jianchuan-sanhe"): (S, "TE17（B）『宽大的裤口和宽松的裤裆』TR-1 有值；TE43 群舞照只到前短后长下摆；TE18 落库说明误列「裙」而原句只有裤（skirt.md 记，不改上游）。上游 lower_state=半（因无数），不一致见 C-06"),
    ("shoes", "jianchuan-sanhe"): (Z, "0 条（footwear by-branch：文0／照0／物0）"),
    # 剑川沙溪
    ("apron", "jianchuan-shaxi"): (H, "AE51 四人合影只记『下系围腰与绣花腰带』；j1_form=无、j3_image=弱（群体斜侧、肖像权 unknown）"),
    ("jacket", "jianchuan-shaxi"): (H, "J-037–J-039 领褂＋右衽长袖、袖口有绣无道数（JA-1/JA-3 有值）；但支系本身标「待考」，归属缺硬要件"),
    ("headwrap", "jianchuan-shaxi"): (S, "EW54 白语名「等尖等」：两块鱼形布缝合、两头两对钢丝绒球、挂纯银吉祥饰——缠法有结构词；无尺寸，E-P082 合影不可判"),
    ("trousers", "jianchuan-shaxi"): (H, "TE19（矩阵 M03 行）只记『鞋裤／饰物全身』，衣物遮挡、远景不足定型；裤本身无句"),
    ("shoes", "jianchuan-shaxi"): (H, "FE73 两女布鞋带绒球、绣面不可辨；FE83 仅露鞋尖／鞋跟（圆头、红色），C 级——头形可辨但不足以定鞋型"),
    # 洱源腊坪
    ("apron", "eryuan-laping"): (H, "AE58 一句展签『围腰＋护腰＋撑腰三级』，三级是否同物未定；无外廓、无尺寸"),
    ("jacket", "eryuan-laping"): (H, "J-045 白色右衽上衣＋右衽比甲、领口滚黑边（JA-1 有值）；单句展签、零图零尺寸"),
    ("headwrap", "eryuan-laping"): (N, "EW45 一句展签『头戴多层挑花带绒球包头』：层数、绒球数、底色全无 → 只有名"),
    ("trousers", "eryuan-laping"): (N, "TE12『下身穿深色长裤』：只有颜色与「长裤」通名，无裤型结构词"),
    ("shoes", "eryuan-laping"): (Z, "0 条（展签逐件列到「挑花飘带」就收尾，鞋省略；省缺不是否证）"),
    # 洱源西山／乔后
    ("apron", "eryuan-xishan-qiaohou"): (Z, "0 条（outfits 围腰槽位指向头巾来源 S003，实际无内容）"),
    ("jacket", "eryuan-xishan-qiaohou"): (H, "J-046/J-047 右襟＋圆领＋长衣＋袖口花边四要素近齐，但单源二手汇编 C 级、零图"),
    ("headwrap", "eryuan-xishan-qiaohou"): (S, "EW46/EW47『天蓝／浅绿底＋锯齿形彩线挑花边＋中间绣山花野草』三段布局可画，另『束发插银管再以黑布包头』；j1_form=有，尺寸与照片双空"),
    ("trousers", "eryuan-xishan-qiaohou"): (H, "TE14（对照行，同时标 eryuan-xishan-qiaohou 与 baoshan-ashizhai）裤脚镶绣各色宽窄不同花边、有的束护腿：装饰位不是裤型、护腿属 legwear"),
    ("shoes", "eryuan-xishan-qiaohou"): (N, "FE34 猪头／猫头童鞋（B，兽面工艺）＋FE51 制鞋工序：成人鞋 0，童鞋不入成人型谱"),
    # 大理海东
    ("apron", "dali-haidong"): (Z, "0 条（省博展签只存标题「海东老年赶会服」，正文缺）"),
    ("jacket", "dali-haidong"): (Z, "0 条（只有 outfit 槽位 S006，无逐字原句）"),
    ("headwrap", "dali-haidong"): (N, "EW31/EW32 鼓钉帽＋婚后挽髻罩网＋挑花帕＋老年蓝布帕外包黑宽檐帽，但 claims 全标「原句待补」不可引；E-L037 五名一物另有歧义"),
    ("trousers", "dali-haidong"): (Z, "0 条（展签仅存标题，连裤还是裙都未注）"),
    ("shoes", "dali-haidong"): (H, "FE22（A）鞋头高翅、以鞋体象木船得名，但句式为「盛行于大理海东、下关山区、洱源」的分布句；FE23 鸡冠／鱼型衍生无独立描述"),
    # 大理挖色
    ("apron", "dali-wase"): (Z, "0 条"),
    ("jacket", "dali-wase"): (Z, "0 条（仅「挖色服饰」见于对比名单）"),
    ("headwrap", "dali-wase"): (N, "EW35「凤点头」发式＋丝网罩＋绣花巾或黑布包头；条目自注「央视报道＋实拍，未取原文 URL」→ 不可引"),
    ("trousers", "dali-wase"): (Z, "0 条"),
    ("shoes", "dali-wase"): (H, "FE80（C）红色绣花鞋（多人），仅可辨色与平底，鞋头被护栏遮挡"),
    # 大理银桥/湾桥/凤仪
    ("apron", "dali-yinqiao"): (Z, "0 条（未查）"),
    ("jacket", "dali-yinqiao"): (Z, "0 条（zero_evidence=yes；未查）"),
    ("headwrap", "dali-yinqiao"): (Z, "0 条（j1_form=无（未查）；非「确认无」）"),
    ("trousers", "dali-yinqiao"): (Z, "0 条（未查）"),
    ("shoes", "dali-yinqiao"): (Z, "0 条（本册无鞋履证据）"),
    # 大理上关/双廊
    ("apron", "dali-shangguan"): (N, "AE42 展签一句『黑绣花镶边大围腰』：颜色＋镶边＋大小，无外廓句、无尺寸"),
    ("jacket", "dali-shangguan"): (H, "J-061/J-062 蓝色右衽衬衣＋衽边花边；衣长 108／褂 61.5／摆 61 为 1950s 征集、村籍待核"),
    ("headwrap", "dali-shangguan"): (H, "**v4.3（2027-01-01，R23-SG-01）：只有名 → 半可定**——EW85（新浪博客·松石间意《双廊古镇》2019-05-21，S037，C 级单源）「男人的服装已经汉化……双廊女人的衣服以蓝色为主调，系一条围腰，包一块深蓝的扎染头巾，简洁朴实。」**原文自限『双廊女人』**；包（穿法）＋一块（量）＋深蓝（色）＋扎染（工艺／材质）＋头巾（部件），踩 V02『一块…包』判据；**C 级单源、无层数／缠后尺寸，只抵 HW-1 缠法单轴（枚举型）**。旧 EW33 省博展签『头戴鱼尾帽』是帽不是帕，边界照旧；EW34 只证老人头巾有绣"),
    ("trousers", "dali-shangguan"): (S, "TE11（B）『下身穿绿色滚边阔腿裤，脚著绣花鞋』：TR-1 阔腿有值；上游 lower_state=未定（因一句），不一致见 C-06"),
    ("shoes", "dali-shangguan"): (N, "FE09（B）『脚著绣花鞋』五字：品名，无结构"),
    # 宾川
    ("apron", "binchuan"): (H, "AE73/AE74 照片估算 40–46（人台摆拍，parts 未列 apron）；无文字描述、无量法"),
    ("jacket", "binchuan"): (S, "J-052–J-054 绿色右衽长衣＋及肘短袖 7 段（JA-1/JA-3/JA-5），萂村另有『右衽斜襟短衣』；零厘米"),
    ("headwrap", "binchuan"): (N, "**v4 裁决（2026-12-26 晚，按原句定、不按名定）：只有名，无结构描述——名不是形。**逐句 grep `headwrap-evidence.csv` 四行：`EW80`「头戴绣花勒子（另有缀红绿绒球、垂珠的描述，原句待补）」＝型名＋饰件，结构原句待补；`EW81`「头戴标志性的『凤凰帽』」＝型名（上游 note 明写「结构未写」）；`EW82`「头戴精心绣制的八角包头，以白、红、金（黄）三色为主调……前后均饰有动物纹样，多为金鸡、孔雀等瑞禽」＝型名＋色彩＋绣制工艺＋饰件（「八角」是名里的平面形状，不是缠法）；`EW83` 是照片观测（J3，不是 J1）。**全支无一句写『绕／缠／裹／扎／叠／层数』**，HW-1 缠法／HW-2 层级两轴皆无取值 → 降为只有名无可核形。三件不同物（新娘勒子／节庆凤凰帽／男子八角包头）、性别列须分开，此点照旧；照片仍只作 J3 不作形制依据"),
    ("trousers", "binchuan"): (S, "TE23 绿色阔腿裤＋裤脚双五节芳草图案滚边（B）；TE24 萂村宽脚裤靛蓝／月白；TE42 省博人台照（C）"),
    ("shoes", "binchuan"): (H, "FE11（B）『脚下常穿前端翘起的船形绣花鞋』头形与翘有值；FE69 人台照鞋头微翘；FE10 粉色缎面。上游记半（文—照最齐的一支），不一致见 C-06"),
    # 祥云
    ("apron", "xiangyun"): (Z, "0 条"),
    ("jacket", "xiangyun"): (Z, "0 条（只有刺绣活动报道，无上衣）"),
    ("headwrap", "xiangyun"): (Z, "0 条（未查到妇女头饰专文）"),
    ("trousers", "xiangyun"): (Z, "0 条"),
    ("shoes", "xiangyun"): (N, "FE15（C）「荷花绣鞋」与绣枕／帐沿／围腰并列在同一刺绣品目句里：鞋是绣品不是穿戴件"),
    # 弥渡
    ("apron", "midu"): (Z, "0 条"),
    ("jacket", "midu"): (Z, "0 条（zero_evidence=yes）"),
    ("headwrap", "midu"): (Z, "0 条（未查到妇女头饰专文）"),
    ("trousers", "midu"): (Z, "0 条"),
    ("shoes", "midu"): (Z, "0 条（本册无鞋履证据）"),
    # 巍山
    ("apron", "weishan"): (Z, "0 条"),
    ("jacket", "weishan"): (Z, "0 条（zero_evidence=yes）"),
    ("headwrap", "weishan"): (Z, "0 条（未查到妇女头饰专文）"),
    ("trousers", "weishan"): (Z, "0 条"),
    ("shoes", "weishan"): (Z, "0 条（本册无鞋履证据）"),
    # 漾濞
    ("apron", "yangbi"): (Z, "0 条"),
    ("jacket", "yangbi"): (Z, "0 条（只有刺绣工艺与节庆，无上衣）"),
    ("headwrap", "yangbi"): (Z, "0 条（未查到妇女头饰专文）"),
    ("trousers", "yangbi"): (Z, "0 条"),
    ("shoes", "yangbi"): (Z, "0 条（本册无鞋履证据）"),
    # 丽江九河
    ("apron", "lijiang-jiuhe"): (Z, "0 条（outfits 围腰槽位指向头饰来源）"),
    ("jacket", "lijiang-jiuhe"): (Z, "0 条（zero_evidence=yes；库内九河材料全在头饰）"),
    ("headwrap", "lijiang-jiuhe"): (S, "EW65/EW66 12 条彩布叠成头包、白线锁边、外覆深蓝挑花布、太阳穴贴太阳膏；未婚「册首巾／搿角子」、已婚「如㫃母尕椎」、13 岁成年礼（要述）；本支照片 0"),
    ("trousers", "lijiang-jiuhe"): (Z, "0 条"),
    ("shoes", "lijiang-jiuhe"): (Z, "0 条（本册无鞋履证据）"),
    # 保山阿石寨
    ("apron", "baoshan-ashizhai"): (H, "AE76 转述『青布、及地、三道海贝彩珠』：及地是长度档、彩珠是装饰，无外廓、无尺寸；州外"),
    ("jacket", "baoshan-ashizhai"): (S, "J-063/J-064 对襟＋前齐腰后过膝＋臂套袖筒（JA-1/JA-3/JA-5 有值），C 级单句单源、零图零尺寸"),
    ("headwrap", "baoshan-ashizhai"): (H, "EW68『用 7 米多的长白布或黑布作包头』：全库唯一米制体量，但白／黑两可、缠法未写；州外"),
    ("trousers", "baoshan-ashizhai"): (H, "TE14（与洱源西山共用同句）裤脚镶绣花边＋束护腿：装饰位与 legwear，非裤型；单独引用会写成阿石寨本地记录"),
    ("shoes", "baoshan-ashizhai"): (Z, "0 条（E-L046 一句只给「护腿」，legwear 不入鞋）"),
}


# ------------------------------------------------- 二·B · 逐格支撑轴（v4 新增）
# 每格「可定」由哪条轴撑住、该轴属量目型还是枚举型、量目型是否给出量目名与量法。
# 非可定格一律空串。matrix 的 <part>_keep_axis 列直接取此表，使「掉格清单」可逐格核。
KEEP = {
    ("headwrap", "yunlong"): "HW-1 枚举型（原句『折 2 寸宽后裹』EW56–EW59；2.4 丈×1 尺为布幅，不入缠后尺寸）",
    ("apron", "diannan"): "AP-1 枚举型（原句『上窄下宽』AE01/AE02；DN-06『长且大＋两侧直镶』口径弱）；AP-2 量目型（量目：围腰长／上口宽／下口宽／单侧镶边宽；量法：平铺直线量四项分列、分口比可算；出处 AE02/AE03 ＋ **DN-06**（WS20-DN-06，2026-12-26 同源成套；含不含镶边／褶未注））",
    ("jacket", "diannan"): "JA-1 枚举型（右衽 J-001 系；长衣『如男长衫状』DN-03）；JA-2 枚举型（方领 J-001 系；**坎肩 2cm 站领不入本轴**，按 C-02 归坎肩件 DN-04）；JA-3 枚举型（长衣＋外接袖套 J-013/J-014；DN-03 袖口宽 24cm、袖套 22×25cm）；JA-5 量目型（量目：前襟下摆位置；量法：以大腿中部为参照的相对档；出处 DN-03『前襟下摆齐大腿中部』）",
    ("trousers", "diannan"): "TR-1 枚举型（黑宽腰大裆 TE03–TE07；DN-05 同）；TR-2 枚举型（下口扎脚带／绞腿 TE03–TE07；DN-05『裤腿下口用扎脚带束紧』——束口位置 10cm 是**位置量、不当围度**）",
    ("shoes", "diannan"): "SH-1 枚举型（尖绑／船形 FE03/FE27/FE28；DN-09『鞋如船、俗称船形绣花鞋』）；SH-2 枚举型（三层牛皮底 FE27；DN-09『牛皮三层』——**层数是层数不是厚度**）；另有 SR21 量目出处（加分项，非过关条件）",
    ("apron", "zhoucheng"): "AP-2 量目型（量目：围腰长；量法：以膝上／过膝／过小腿为界的三级相对档；出处 SP20-06 书页 103）。**全表唯一靠量目型轴单独站住的格**：无 cm，只支撑『长』一项，不支撑分口比；若委托方把量目型加严到「须有数值」，本格为首个应降格",
    ("jacket", "zhoucheng"): "JA-1 枚举型（男装对襟三滴水 J-057/PS-07）；JA-3 枚举型（袖口多层滚边 J-056）",
    ("headwrap", "zhoucheng"): "HW-1 枚举型（白布包头缠绕 SP20-01；四喻四构件 EW25–EW30）",
    ("trousers", "zhoucheng"): "TR-1 枚举型（绿直筒＋膝下两圈绣 TE08–TE10）；SP20-03 裤管 8—9 寸为附带量目，不作裤长",
    ("apron", "heqing"): "AP-1 枚举型（整幅矩形，12 张实拍可画外缘 AE09/AE10/AE17–AE25——本轴判据本就允许原图）",
    ("jacket", "heqing"): "JA-2 枚举型（鸡冠大披领 J-022 系）；JA-1 枚举型（前短后长＋领褂最外层 J-022–J-030）",
    ("headwrap", "heqing"): "HW-1 枚举型（折扇冠／卸下平放 EW10/EW11）；HW-2 枚举型（冠／箍／簪／穗四件可数）",
    ("trousers", "heqing"): "TR-1 枚举型（宽腰大裆 TE01；黑布宽腿裤 TE33–TE36，两词同版未注仍记）",
    ("headwrap", "jianchuan-sanhe"): "HW-1 枚举型（环扎翻披 EW50）；HW-2 枚举型（单层／双层／八至十余层 EW49–EW53，层数为序数）",
    ("trousers", "jianchuan-sanhe"): "TR-1 枚举型（宽大裤口＋宽松裤裆 TE17）",
    ("headwrap", "jianchuan-shaxi"): "HW-1 枚举型（两块鱼形布缝合 EW54）",
    ("headwrap", "eryuan-xishan-qiaohou"): "HW-1 枚举型（束发插银管再以黑布包头 EW46/EW47）",
    ("trousers", "dali-shangguan"): "TR-1 枚举型（绿色滚边阔腿裤 TE11）",
    ("jacket", "binchuan"): "JA-1 枚举型（右衽 J-052–J-054）；JA-3 枚举型（及肘短袖 J-052）",
    ("trousers", "binchuan"): "TR-1 枚举型（绿色阔腿裤＋裤脚滚边 TE23）",
    ("headwrap", "lijiang-jiuhe"): "HW-1 枚举型（12 条彩布叠成头包 EW65/EW66）",
    ("jacket", "baoshan-ashizhai"): "JA-1 枚举型（对襟 J-063/J-064）；JA-3 枚举型（臂套袖筒）",
    ("shoes", "zhoucheng"): "SH-1 枚举型（老年分头鞋『形似小驳船』FE08；芝麻草鞋／凤凰头鞋 SP20-01）；SH-2 枚举型（新郎布底绣花鞋 FE07）",
    ("shoes", "fengyu"): "SH-1 枚举型（船形绣花鞋，鞋头高翘成尖、鞋尾起立成尾扣 FE75）",
    ("shoes", "jinhua"): "SH-2 枚举型（千层底 FE20，层数＋布底档位，不折厘米）；帮高（SH-3）仍是 0 条，『圆口』只作附带定性档，不能替帮高",
}

MATRIX_COLS = (["branch_id", "branch_zh", "branch_level", "group", "county",
                "register", "core9_branch", "part_rows_in_volumes"]
               + [c for p in PARTS for c in (p[0] + "_state", p[0] + "_basis", p[0] + "_keep_axis")])


def rows_matrix():
    out = []
    for bid, zh, grp, keys, county in BRANCHES:
        r = {"branch_id": bid, "branch_zh": zh, "branch_level": "L3",
             "group": grp, "county": county, "register": "九支合册",
             "core9_branch": bid, "part_rows_in_volumes": keys}
        for pid, _, _ in PARTS:
            st, basis = CELL[(pid, bid)]
            r[pid + "_state"] = st
            r[pid + "_basis"] = basis
            r[pid + "_keep_axis"] = KEEP.get((pid, bid), "") if st == S else ""
        out.append(r)
    for bid, zh, grp, keys, county in EXTRA:
        r = {"branch_id": bid, "branch_zh": zh, "branch_level": "L3",
             "group": grp, "county": county, "register": "扩支（单行支系）",
             "core9_branch": "", "part_rows_in_volumes": keys}
        for pid, _, _ in PARTS:
            st, basis = CELL_X[(pid, bid)]
            r[pid + "_state"] = st
            r[pid + "_basis"] = basis
            r[pid + "_keep_axis"] = KEEP.get((pid, bid), "") if st == S else ""
        out.append(r)
    return out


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
        volume_owner="头帕册（邻接件登记，不入 V01–V05 帕类变体）；上衣册不涉冠；鞋履册不涉",
        matrix_handling="周城头帕格记『可定』，但冠轴只到影像区间；40 cm 不得当周城冠尺寸使用，二者不互证、不平均、不替换",
        upstream_status="已写 docs/atlas-collection-r20-zhoucheng-crown/verdict.md §5 与 handover；本轮不改其 status",
        reproducible="可：grep 40 厘米 周城 → 只回 S-OBJ-ZC-05 一页；影像复算见 crown-dims.csv",
        settle_by="第二人独立复算 p07；或当代周城冠带尺实拍正/侧各一次；或省博该件藏品卡原件确认测量口径",
        note="委托口径另给『弧冠 12—15』，本册在五册＋本仓 grep『弧冠』『12—15』均无命中（唯一命中是 V&A 角度不确定度 ±12–15°）。按可复核纪律，此处只登记可复现的对侧数值，不采用 12—15。"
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
        volume_owner="上衣册（vest-layer 专列）已纠；围腰册、头帕册、鞋履册不涉",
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
        topic="委托口径『弧冠 12—15』无可复现出处（委托方已接受，此后不引用、不折中）",
        parts_involved="头帕（周城冠）",
        side_a_claim="委托方给的『弧冠 12—15』（后经委托方确认：转述上游一句而未核出处）",
        side_a_value="12—15（单位与量目均未注）",
        side_a_source="2026-12-26 委托任务书（非库内文件）；同日委托方书面接受本册的『无可复现』判定",
        side_b_claim="库内可复现的弧面冠数值只有影像区间 21.7／31.4／24.2，文本侧只有 40／15 的塔形帽",
        side_b_value="21.7 / 31.4 / 24.2（区间）；40 / 15（另一件）",
        side_b_source="crown-dims.csv CD-01；verdict.md §3 表",
        same_object="无法判定：12—15 的量目（冠高？冠宽？冠围？）不明",
        volume_owner="头帕册／周城冠专项",
        matrix_handling="不采用 12—15；矩阵只记可复现的影像区间。**委托方 2026-12-26 明确：此后只用 21.7／31.4／24.2 与 40／15，不再引用 12—15，也不允许与 40 折中。**",
        upstream_status="不涉及（上游无此数）",
        reproducible="否：grep -rn '弧冠' '12—15|12–15|12-15' 全仓无相关命中（唯一命中为 V&A 角度 ±12–15°）",
        settle_by="已闭合：委托方接受本册判定，12—15 不再作为口径进入任何表",
        note="登记此条不为追责，只为让后来人不必再搜一遍；也防止有人把 12—15 与 40 折中成 26。"
    ),
    dict(
        conflict_id="C-05", cross_volume="no",
        topic="鞋履：船形（型名）对翘头（结构轴取值）——「翘头」件是否即船形鞋",
        parts_involved="鞋履（同一部件，跨支系与跨馆藏）",
        side_a_claim="「船形鞋」是一个型名：鞋头高翅＋鞋尾尾扣＋鞋帮全部刺绣，三项判据由 E-L026 一句一次给全（V01 立型）",
        side_a_value="型名（V01，三项判据齐，底厚与帮高仍无量）",
        side_a_source="footwear-v1 variants.csv V01；FE22/FE27/FE28/FE75",
        side_b_claim="馆卡只写「翘头」的件（CTCCC 0011011000／0011131000／0011331000）：翘头是结构轴取值，不是型名",
        side_b_value="翘头（圆钝微翘）／多层布底七—八层（V05 半立型）",
        side_b_source="footwear-v1 variants.csv V05；size-ranges SR02–SR06、SR16–SR20",
        same_object="不是同一判据层：一个是「型名」，一个是「结构取值」；同一件可以既有翘头又不叫船形",
        volume_owner="鞋履册（V05 note 已写明「把『翘头』件直接算作船形鞋，是本册最要防的一步」）",
        matrix_handling="鞋履格只用各支行自己的鞋本体句判 SH-1；**不把「翘头」馆藏件并入船形鞋，也不据「翘头」给某支系补形制**。馆藏件数值（SR02–SR06）支系未注，只进 L1 州域，不进任何支系格",
        upstream_status="鞋履册已自警；本册只登记，不重判",
        reproducible="可：variants.csv V01 与 V05 两行；SR02–SR06 支系一律『dali-yunnan（L1）』",
        settle_by="若日后要合并，须先有一件同时有「船形」名与「翘头」量法注明的同件记录",
        note="船形与凤头又是另一对（同轴「翘」不同量：高翅 vs 微翘，V07）——三个名不可互相顶替。"
    ),
    dict(
        conflict_id="C-06", cross_volume="no",
        topic="本册按证据行判定，与上游支系级状态词 7 处不一致（以证据行为准、不改上游、不互校）",
        parts_involved="下装（2 处）／鞋履（5 处）",
        side_a_claim="本册（按 register-rule §三 定义，从证据行判）",
        side_a_value="三河下装=可定（TE17）；上关下装=可定（TE11）；周城鞋=可定（FE07 布底）；凤羽鞋=可定（FE75）；金华鞋=可定（FE20）；宾川鞋=半可定（FE11 是「常穿」句）；海东鞋=半可定（FE22 是分布句）",
        side_a_source="本轮 branch-part-matrix.csv 对应格 basis",
        side_b_claim="上游支系级状态词",
        side_b_value="trousers by-branch：三河 lower_state=半／上关=未定；footwear by-branch：周城=半（三名并存）／凤羽=弱（只到绣色）／金华=半（新娘鞋有专名）／宾川=半（文—照最齐）／海东=半（判据齐但只到「盛行于」）",
        side_b_source="trousers-v1/by-branch.csv、footwear-v1/by-branch.csv",
        same_object="同一批证据行的两种表述层：证据行是原文级，by-branch 是摘要级",
        volume_owner="下装册／鞋履册各自摘要行；本册只登记差异，不回写、不改 status",
        matrix_handling="矩阵格一律以证据行（AE/J/EW/TE/FE）判并写进行号；by-branch 摘要词只作交叉核对，不一致处逐格在 basis 写明「上游记 X」",
        upstream_status="不改；建议上游下一轮重跑 by-branch 摘要（本轮无权重跑）",
        reproducible="可：逐条 grep 行号即可复核——TE17、TE11、FE07、FE75、FE20、FE11、FE22",
        settle_by="上游 by-branch 重跑摘要；或本册下一轮按统一台阶重判旧 36 格（两者都不在本轮权限内）",
        note="这不是争执对错：证据行没变，变的是「摘要一句话」与「矩阵一格」的判据粒度。列出来是为了让下一轮知道两套判据同时存在，别再拿摘要词当唯一依据。"
    ),
    dict(
        conflict_id="C-07", cross_volume="no",
        topic="C-07 结案：鞋履「可定」的部件门槛废止，改按轴型统一（量目型须量目出处／枚举型只须结构描述）",
        parts_involved="全 5 部件 14 轴（原案只涉鞋履列 9 格）",
        side_a_claim="v3 执行版：委托 2026-12-26 要求「鞋履列若判可定，必须给出该支系鞋的可引原句与量法出处」，否则退回半可定；据此周城／凤羽／金华 3 格退回（甸南有 SR21 保留）",
        side_a_value="鞋履列 1／8／5／10（可定仅甸南）",
        side_a_source="协调者 msg_556c29372282（2026-12-26 上午）；本册 v3 提交 67fbc62",
        side_b_claim="2026-12-26 晚委托裁决：不按部件推广、也不按部件保留，改按轴型统一——量目型轴（值是一个尺寸或数的关系）判可定须有量目出处（写清量目名与量法）；枚举型轴（值是一个结构档位）不要求量目，只要求可引原句的结构描述。理由：一条「领型是立领」不会因库内没有领高厘米而失效；一条「围腰长 72 宽 96」若不说量的是通长还是下摆宽，本就不该判可定",
        side_b_value="鞋履三格回可定（SH-1／SH-2 属枚举型）；全表可定 23 → 26，半可定 31 → 28",
        side_b_source="协调者本轮指令（2026-12-26 晚）；本册 register-rule §三·二 与 build_tables.py AXIS_TYPES",
        same_object="同一批证据、同一条可定定义：争议不在证据，而在「量法或形制有出处」的『或』字此前被读成『随便有一个就行』；本轮把它落到轴型上",
        volume_owner="五册均涉；鞋履册 size-ranges 的零证据行只影响量目型轴（SH-3 帮高），不影响枚举型轴（SH-1 鞋头／SH-2 底结构）",
        matrix_handling="全表按轴型重判：26 格可定，逐格把「支撑轴＋轴型＋量目出处」写入 <part>_keep_axis 列；**掉格 0 格**（23 格中 22 格原就靠枚举型轴站住，1 格靠已注明量目与量法的 AP-2）；**回格 3 格**（周城／凤羽／金华鞋，系撤掉部件门槛所致，与 v3「新证据所致升级」那一格无关）；扇形式／整幅式相邻矛盾格与跨册互证禁令照旧",
        upstream_status="五册一字未改；鞋履册 by-branch 原词（含凤羽『弱（只到绣色）』）不变，不一致仍挂 C-06",
        reproducible="可：part-axis-register.csv 的 axis_type 列（4 量目型／10 枚举型）；branch-part-matrix.csv 任一可定格看 <part>_keep_axis，含量目型者必带「量目：」「量法：」；鞋履列 grep SR25／本支 0 行仍为 0 条量目",
        settle_by="已由委托方 2026-12-26 晚裁决（按轴型统一，本条目结案）；后续若需再动，只能动「轴型归类」本身，须逐轴复议并整表重算",
        note="这是本册第一次把「可定」的过关条件写成可机器核的形式（轴型＋量目字段），也是唯一一处口径沿革被完整留档（v3 部件版 → v4 轴型版）。鞋履 4/24 可定率从此可与其他部件直比，但仍不得与 ready 混读。"
    ),    dict(
        conflict_id="C-08", cross_volume="no",
        topic="v5 规则：同源成套只算 1 个来源组——一套 10 件同源不等于 10 条独立证据",
        parts_involved="全 5 部件（本案样本：甸南一整套新娘装，DN-01…DN-10）",
        side_a_claim="「一套 10 件」在表上很像 10 条独立证据，容易被数成 10 条、被当成双源互证",
        side_a_value="若按条数计：甸南在围腰／上衣／裤／鞋四格各有 3–4 条「新证据」",
        side_a_source="直觉读法（也是本轮要防的读法）",
        side_b_claim="同源成套只算 **1 个来源组**：10 件同出一人一篇（政协《鹤庆文史资料》第3辑·谢嘉槐·1940 年代中期回忆，书页 174–176），可作**形制内部一致性**的证据（十件能拼成一套、彼此不矛盾），**不可当双源**",
        side_b_value="甸南四格各只增 1 个来源组；不改变任何格的「可定」级别判定，也不能用来抵消别处的单源风险",
        side_b_source="委托方 2026-12-26 晚裁决；本册 register-rule §三·五 与 dn-suit-register.csv（source_group 列十行同值）",
        same_object="同一批原句的「条数」与「来源组数」两种计量层",
        volume_owner="本册口径规则；上游 wenshi-ziliao 已按片区层登记，本册不改上游",
        matrix_handling="矩阵格 basis 只写「+ DN-xx（同源成套 1 组）」；不因十件成套而把任何格从半可定抬可定，也不把成套当双源闭合单源风险",
        upstream_status="不改；上游 dn-suit.csv 的 10 行按部件逐条登记的做法保留（那是检索层，不是证据独立性）",
        reproducible="可：dn-suit-register.csv 十行 source_group 完全相同；grep 该 source_group 只回 1 个来源组",
        settle_by="已由委托方 2026-12-26 晚裁决（同源成套＝1 个来源组），本册据此执行；后续若要把成套拆成多源，须先证十件分属不同作者或不同次采集",
        note="这条规则的作用是防「数字变大」：10 件同源在表上看着像 10 条证据，实际只证明「这一套内部自洽」。"
    ),
    dict(
        conflict_id="C-09", cross_volume="no",
        topic="甸南围腰两侧直镶边宽：E-L013／县政府稿 14cm 对 文史资料「各宽 16cm」（只登记，不裁谁对）",
        parts_involved="围腰（AP-2 宽长关系·镶边宽一项）",
        side_a_claim="甸南围腰「两侧直镶 14cm」",
        side_a_value="单侧镶边 14 cm",
        side_a_source="E-L013 鹤庆县政府稿（围腰册 AE02/AE03 摘要「镶边 14 或 16」的两稿之一）",
        side_b_claim="「左右两侧直镶各宽16cm绿色缎料边」",
        side_b_value="单侧镶边 16 cm",
        side_b_source="政协《鹤庆文史资料》第3辑·谢嘉槐（WS20-DN-06，书页 175／PDF 180），本册 v5 同源成套",
        same_object="同一支系（甸南）围腰的同一项（单侧直镶边宽）；是否同件未注",
        volume_owner="围腰册（两稿并存已久）；本册只登记第三方读数",
        matrix_handling="两源各写多少留档：**E-L013 写 14cm、文史资料一手句写 16cm**；**索引层 `atlas-index-v7-merge/errata-v7.md` E2 已按一手原句裁为 16cm 单一值（14cm 行标 superseded_by，不再并列）**——矩阵引用主值 16、14 只留转抄记录，不平均、不取中；围腰格 keep_axis 的 AP-2 量目照旧写「单侧镶边宽」；分口比计算用长／上口／下口三项，不牵涉镶边",
        upstream_status="上游两稿并存已由索引层 E2 裁到一手值，本册照一手引用、不改上游文件",
        reproducible="可：AE02/AE03 与 WS20-DN-06 三处原句逐字对读；grep「14」「16」+「镶边」",
        settle_by="须一件带尺平铺实物或两稿作者的测量说明；在此之前两值并列，任何一处引用都要写清用的是哪一稿",
        note="16 与 14 差 2cm，恰是「含不含缝份／含不含折边」常见的差量——但这只是假设，原文两边都没写量法，故不据此解释。"
    ),
]


# ------------------------------------------------- 四 · 村志稿逐句登记（v4）
# 第六源 atlas-collection-r20-village-gazetteer 的 15 句，逐句登记：
# 原句／页／能落层级／量目（若有）／evidence_grade；并标明是否够格进轴、不够格的原因。
# 纪律：不新增支系（全部落 dali-zhoucheng）、不改任何旧判（本表只登记，不进矩阵 basis 的判定）。
SP20_COLS = ["sentence_id", "village", "branch_id", "chapter", "book_page", "pdf_page",
             "category", "level", "evidence_grade", "quant_value", "quant_unit",
             "quote_zh", "can_land_level", "part_axis", "qualifies_for_axis",
             "not_qualified_reason", "matrix_link", "note"]

SP20 = [
    dict(sentence_id="SP20-01", chapter="第六章 习俗·二、服饰", book_page="102", pdf_page="109",
         category="服饰", quant_value="", quant_unit="",
         quote_zh="衣对襟汗褂或中山装……内穿白衬衣一件，外披黑白、兰色于襟褂子三至五件（布纽扣三个一对，约四对），外套黑领褂一件，头上打白布包头（长二丈四尺，宽二尺，两头绣花，吊有玻璃圆珠，）大短裤一条（裤管约八至九寸）腿上打的是绣花绑腿（白布），系绣花拖鬃裤带，脚穿扎满红绒珠的芝麻草鞋（花线做的，有各种颜色的花草鞋），又称「凤凰头鞋」。",
         part_axis="头帕 HW-1（缠法）／下装 TR-1（裤型）／鞋履 SH-1（头形）；另含 legwear 绑腿",
         qualifies_for_axis="yes",
         not_qualified_reason="",
         matrix_link="已挂：zhoucheng 头帕／下装／鞋履三格 basis（v3 起）",
         note="男子全套原句。「于襟」疑为「羊襟」、「拖鬃」二字待核，按扫描原样照录未改字；「三至五件」是件数（序数），本册无件数轴，不入轴值。"),
    dict(sentence_id="SP20-02", chapter="第六章 习俗·二、服饰", book_page="102", pdf_page="109",
         category="数量", quant_value="24／2", quant_unit="尺（长／宽）",
         quote_zh="头上打白布包头（长二丈四尺，宽二尺，两头绣花，吊有玻璃圆珠，）",
         part_axis="头帕 HW-1（附带量目：布幅长／宽）",
         qualifies_for_axis="partial",
         not_qualified_reason="量目是**布幅**（平铺长／宽），不是缠后高／径；缠后尺寸全库 unknown（SR21–SR24），故只能作 HW-1 的材质与用布量补证，不能支撑任何缠后量目",
         matrix_link="已挂：zhoucheng 头帕格 basis（并写明『量的是布幅、不得与缠后高／径互推』）",
         note="尺值不折算；「二丈四尺」按原句保留丈尺写法。"),
    dict(sentence_id="SP20-03", chapter="第六章 习俗·二、服饰", book_page="102", pdf_page="109",
         category="数量", quant_value="8—9", quant_unit="寸（裤管）",
         quote_zh="大短裤一条（裤管约八至九寸）",
         part_axis="下装 TR-1（附带量目：裤管宽）",
         qualifies_for_axis="partial",
         not_qualified_reason="本册未立「裤管宽／裤脚宽」轴（全库裤长亦 0 条），故该量目只作 TR-1 的补证；且量目是**裤管**不是裤长，不得相加相减",
         matrix_link="已挂：zhoucheng 下装格 basis（并写明『量的是裤管、不是裤长』）",
         note="区间原句，不改写为单值。"),
    dict(sentence_id="SP20-04", chapter="第六章 习俗·二·服饰", book_page="102", pdf_page="109",
         category="数量", quant_value="3—5", quant_unit="件（褂子）",
         quote_zh="外披黑白、兰色于襟褂子三至五件（布纽扣三个一对，约四对）",
         part_axis="上衣 JA-1（层次／件数）",
         qualifies_for_axis="no",
         not_qualified_reason="件数与纽扣对数是**序数／计数**，不是尺寸也不是结构档位；本册 14 轴无「件数」轴，故不入轴，只作 JA-1 层次描述的历史注记",
         matrix_link="未挂（登记层：不进任何格 basis，以免改动旧判）",
         note="件数与纽扣对数同句。"),
    dict(sentence_id="SP20-05", chapter="第六章 习俗·二·服饰", book_page="102", pdf_page="109",
         category="族属", quant_value="", quant_unit="",
         quote_zh="这里的妇女服饰还一直保持着本民族的传统装束……最突出的就是头上的装束和围腰的变化，根据她们的服饰打扮可以判断出女人的大概年龄。",
         part_axis="头帕 HW-1／围腰 AP-2（年龄分档元陈述）",
         qualifies_for_axis="no",
         not_qualified_reason="是**分档原则**的陈述（头饰与围腰随年龄变），无任何具体档位词、无结构词、无量目；只可作 age-marital 的元证据，不进轴",
         matrix_link="未挂（登记层）",
         note="「本民族」为原句族属表述，未写「白族」二字，按原样记。"),
    dict(sentence_id="SP20-06", chapter="第六章 习俗·二·服饰", book_page="103", pdf_page="110",
         category="服饰", quant_value="", quant_unit="（无 cm，仅相对长度档）",
         quote_zh="女性从老到少一律都系围腰，少女们喜欢把围腰盖至膝盖以上……围腰带子用漂白布缝制，在围带上及边脚上还要用白丝线，绣上花样，如福寿花、万字花、石榴花、蝴蝶花、蜜蜂采图案。中年妇女的围腰则过膝，色彩由暖色转向冷色……老年妇女的围腰更长，一直没过小腿，而且是黑色或兰色。",
         part_axis="围腰 AP-2（量目：长；量法：以膝上／过膝／过小腿为界的三级相对档）",
         qualifies_for_axis="yes",
         not_qualified_reason="",
         matrix_link="已挂：zhoucheng 围腰格 basis（v3 起，本册唯一「新证据所致升级」）",
         note="「蜜蜂采」原句疑脱「花」字，照录。无 cm，只支撑 AP-2 的「长」一项，不支撑分口比——若量目型轴被加严到须有数值，本句为首个失效处。"),
    dict(sentence_id="SP20-07", chapter="第六章 习俗·二·服饰", book_page="103", pdf_page="110",
         category="数量", quant_value="几尺（未给数）", quant_unit="尺（长，unknown）",
         quote_zh="然后用一条很宽的几尺长的束腰带，将腰部紧紧束起，再系上围腰。",
         part_axis="围腰 AP-2（附带量目：束腰带长）",
         qualifies_for_axis="no",
         not_qualified_reason="只给「几尺」不给实数，量目值 = unknown；按纪律不折算、不猜值，故不入轴（可作围腰系法的结构补证）",
         matrix_link="未挂（登记层）",
         note="「很宽」为定性词，无数值。"),
    dict(sentence_id="SP20-08", chapter="第六章 习俗·二·服饰", book_page="103", pdf_page="110",
         category="服饰", quant_value="", quant_unit="",
         quote_zh="结婚后的妇女则是另一种发式。他们把头发分成三瓣，盘在后脑上成为挽髻，梳成皇后头，绾以鬃子或缠以黑色包头帕。",
         part_axis="头帕 HW-1（缠法：缠以黑色包头帕；婚况档）",
         qualifies_for_axis="yes",
         not_qualified_reason="",
         matrix_link="未挂（登记层：周城头帕已可定，本句不足以改变判，仅作婚况档补证）",
         note="婚后发式与黑色包头帕；「鬃子」待核。"),
    dict(sentence_id="SP20-09", chapter="第六章 习俗·二·服饰", book_page="103", pdf_page="110",
         category="服饰", quant_value="", quant_unit="",
         quote_zh="解放前中青年妇女的坎肩上缝花边，裤脚上也缝花边四串，裤子一般是红、绿色，老年妇女的衣服、裤管都较大，颜色不鲜，一般为兰、黑色。现在妇女的裤子与汉族妇女一样。",
         part_axis="下装 TR-1（裤色／老年裤管较大）；坎肩花边属邻接件（不入 JA 系列轴）",
         qualifies_for_axis="partial",
         not_qualified_reason="裤侧只到颜色与「裤管较大」相对词，无裤型结构词（无直筒／大裆／阔腿）；坎肩是邻接件，按 C-02 不得挂到上衣轴；末句「现在与汉族妇女一样」是时段下限，不作形制",
         matrix_link="未挂（登记层）",
         note="「解放前」给出时段下限；末句为当代同化说明，一并照录不改。"),
    dict(sentence_id="SP20-10", chapter="第六章 习俗·二·服饰", book_page="103", pdf_page="110",
         category="服饰", quant_value="", quant_unit="",
         quote_zh="定婚的女孩或已经结了婚的妇女则在右边裤子上拴一串银的鱼骨，或三条、五条不限，左手腕戴一只玉镯，这些都标志着她们已有了人家或结了婚了。",
         part_axis="饰件（银鱼骨／玉镯，婚否标记）",
         qualifies_for_axis="no",
         not_qualified_reason="饰件不是五册任一部件轴的对象；本册无「饰件」轴，且「三条、五条不限」是计数不是尺寸",
         matrix_link="未挂（登记层）",
         note="「银的鱼骨」即前文「腌鱼骨」银饰，原件此处无「制」字。"),
    dict(sentence_id="SP20-11", chapter="第五章 第一节 物质生活·穿着方面", book_page="69", pdf_page="76",
         category="服饰", quant_value="", quant_unit="",
         quote_zh="穿着方面：过去，人们还需要穿相当数量的自制土布服装，现在，已绝大部份购置衣料和成衣……服装的质地也从过去的布质面料转为化纤、毛料等。在服装样式上也有所变化：男子已不单纯穿中山装，而是热衷于西服、猎装、花格衫、牛仔裤等。",
         part_axis="（无对应轴：面料／购置变迁）",
         qualifies_for_axis="no",
         not_qualified_reason="全句是 1980 年代**现状变迁叙述**，无一件的形制结构词；面料在本册无轴（五册亦无材质轴），故不入轴",
         matrix_link="未挂",
         note="「穿着方面」为段首标目；同段后半转写男子样式变化，另起一行照录。"),
    dict(sentence_id="SP20-12", chapter="第五章 第一节 物质生活·穿着方面", book_page="69", pdf_page="76",
         category="数量", quant_value="3—4", quant_unit="倍（造价／同料汉装）",
         quote_zh="据调查，一件白族女装的造价相当于同等面料汉族服装的三倍到四倍。与服装相应的头饰和手饰也更加丰富，价格也更昂贵。",
         part_axis="（无对应轴：造价比值）",
         qualifies_for_axis="no",
         not_qualified_reason="是**比值**（造价比），不是任何部件的尺寸或结构；本册无经济量轴，不入轴",
         matrix_link="未挂",
         note="唯一「女装成本」定量，为比值不是尺数。"),
    dict(sentence_id="SP20-13", chapter="第五章 第一节 物质生活·穿着方面", book_page="70", pdf_page="77",
         category="数量", quant_value="2500—2800", quant_unit="元（一双玉手镯）",
         quote_zh="周城妇女的一双玉手镯价格最贵的可达2500元—2800元……一般青年妇女都有时装，她们经常换着穿。",
         part_axis="（无对应轴：饰件价格）",
         qualifies_for_axis="no",
         not_qualified_reason="价格不是形制；且所记为 1980 年代币值，与形制判断无关",
         matrix_link="未挂",
         note="1980 年代价格；同一段接「居住方面」，服饰段至此结束。"),
    dict(sentence_id="SP20-14", chapter="第六章 习俗·一、婚姻", book_page="78", pdf_page="85",
         category="服饰", quant_value="", quant_unit="",
         quote_zh="饭后，给姑娘送一付名叫腌鱼骨的银首饰和玉镯及其它礼物。",
         part_axis="饰件（订婚馈赠）",
         qualifies_for_axis="no",
         not_qualified_reason="是**礼俗场景**（送什么），不是穿戴形制；无结构词、无量目、无部位",
         matrix_link="未挂",
         note="订婚馈赠首饰原句；「一付」为原书写法。"),
    dict(sentence_id="SP20-15", chapter="第六章 习俗·二·服饰", book_page="101—102", pdf_page="108—109",
         category="族属", quant_value="", quant_unit="",
         quote_zh="周城的白族男子的服饰大体与汉族相同",
         part_axis="（判断句，无部件）",
         qualifies_for_axis="no",
         not_qualified_reason="族属判断句，无任何结构描述；且句意与 SP20-01 的男子全套民族装并存冲突，本册并列记、不裁",
         matrix_link="未挂",
         note="该句跨页断开，后半在书页 102 起句「衣对襟汗褂或中山装」；此处只录完整可见的前半句。"),
]


def rows_sp20():
    out = []
    for d in SP20:
        r = dict(d)
        r["village"] = "周城"
        r["branch_id"] = "dali-zhoucheng"
        r["level"] = "村"
        r["evidence_grade"] = "A"
        r["can_land_level"] = "L3 支系行 dali-zhoucheng（九支口径内；村志主语即村，是本批唯一地名层级本身就落村的源）"
        out.append(r)
    return out


# ------------------------------------- 五 · 甸南同源成套（v5）：atlas-collection-r20-wenshi-ziliao/dn-suit.csv
# 第七源（政协文史资料）给的是鹤庆甸南一整套新娘装的同源成套描述，10 个部件逐条拆开。
# 纪律：①只入片区层（甸南），不落村；②**同源成套只算 1 个来源组**，不当 10 条独立证据、不当双源；
# ③量目照录，量法按原文自称（多为「未注」），口径不明的只记 band；④不改上游一字。
DN_COLS = ["dn_id", "component", "part_id", "quote_row", "book_page", "pdf_page",
           "form_zh", "measures_zh", "measure_name_zh", "measure_method_declared",
           "band_flag", "axis_ids", "qualifies_for_axis", "not_qualified_reason",
           "source_group", "level", "evidence_grade", "matrix_link", "note"]

DN = [
    dict(dn_id="DN-01", component="帽", part_id="headwrap（邻接件·帽类，不入帕形）", quote_row="WS20-DN-01",
         book_page="174", pdf_page="179",
         form_zh="平顶圆形；平顶与帽口两层连体；上层扁平、下层 60 道褶；两层间篾环作衬；帽口边两道黑辫子镶嵌（里 1cm／外 0.5cm）；下层靠檐处葵花／孔雀装饰；花心金链垂饰；戴时后脑勺束发髻＋长衣针固定",
         measures_zh="帽檐直径 30cm；帽口直径 15cm；帽厚约 3cm；葵花直径约 7cm；金链约 8cm；衬子长 38cm、宽 4.5cm；褶 60 道；黑辫子 1cm／0.5cm",
         measure_name_zh="帽檐直径／帽口直径／帽厚／葵花直径／链长／衬子长宽；褶数（道）",
         measure_method_declared="原文只给「直径／厚／长／宽」＋数值，未注量法（内径外径、含不含镶边与褶均未说）；檐径 30 与口径 15 成对给出，据此外推檐宽 (30−15)/2=7.5cm 属推算，不入量目",
         band_flag="部分 band：帽厚「约 3cm」、葵花「约 7cm」、链「约 8cm」均为约值；檐径／口径为成对硬值但量法未注",
         axis_ids="HW-2（层级：两层连体／下层 60 道褶）——**但对象是帽不是帕，按 C-01／C-02 体例不入帕形轴**",
         qualifies_for_axis="partial",
         not_qualified_reason="结构与量目都写得比库内多数来源清楚，但它是**帽**：本册头帕轴（HW-1 缠法／HW-2 层级）判的是帕类缠折与层数，帽只作邻接件登记，不得用来把甸南头帕格从「零证据」抬起来（否则等于用帽代帕）",
         source_group="WS20-DN（政协文史·鹤庆文史资料第3辑·谢嘉槐·1940 年代中期回忆）",
         level="片区（甸南，原文「沙沟南一带」，不出行政村）",
         evidence_grade="A",
         matrix_link="头帕格 basis 附注（不入轴、不改状态）",
         note="帽口是实戴口径（原文另以「帽口直径仅 15cm」强调）；WS20-06 另记 40 年代中期「改良风俗」把包头帕改为帽子，是甸南帕类为零的直接原因"),
    dict(dn_id="DN-02", component="上衣·衬衣", part_id="jacket", quote_row="WS20-DN-02",
         book_page="174", pdf_page="179",
         form_zh="款式「一般」；唯袖口用五色花边叠接",
         measures_zh="无（仅「五色」）",
         measure_name_zh="无（色数是计数不是长度）",
         measure_method_declared="无尺寸可量",
         band_flag="—",
         axis_ids="JA-3（袖型：袖口五色花边叠接，只到装饰位，未到袖型档）",
         qualifies_for_axis="no",
         not_qualified_reason="只有装饰位与颜色数，没有襟／领／袖型／长的任何档位词",
         source_group="WS20-DN（同上，同篇同段）", level="片区（甸南）", evidence_grade="A",
         matrix_link="并入上衣格 basis（不单独抬格）",
         note="衬衣长、领型、襟式、面料、颜色全篇未提"),
    dict(dn_id="DN-03", component="上衣·长衣", part_id="jacket", quote_row="WS20-DN-03",
         book_page="174", pdf_page="179",
         form_zh="如男长衫状；前襟下摆齐大腿中部；袖比衬衣短；四色缎料（粉红／桃红／大红／黑）；外接袖套，袖套上四段花边；穿时长衣袖口露出 2cm",
         measures_zh="袖比衬衣短 15cm；袖口宽 24cm；袖套长 22cm、宽 25cm；花边 3cm×1／0.4cm×5／1cm×1／0.4cm×4；袖口露出 2cm",
         measure_name_zh="袖长差 15cm（非袖长本身）／袖口宽 24cm／袖套长 22cm、宽 25cm",
         measure_method_declared="「齐大腿中部」是相对位置不是绝对长；15cm 是两件袖长的差值；袖套 22×25 为长×宽，未见「围／筒」量法说明",
         band_flag="JA-5 用相对参照（大腿中部）——按 register-rule §三·二 合规；袖长本身仍为 0（只有差值）",
         axis_ids="JA-3（袖型：长衣＋外接袖套、袖口宽 24cm）；JA-5（长度：前襟下摆齐大腿中部＝相对位置档）",
         qualifies_for_axis="yes",
         not_qualified_reason="",
         source_group="WS20-DN（同上）", level="片区（甸南）", evidence_grade="A",
         matrix_link="已挂 jacket 格 keep_axis（JA-3／JA-5）",
         note="长衣绝对衣长、胸围、下摆宽、领型、开襟方向未提；袖长只有差值不能倒推单件袖长"),
    dict(dn_id="DN-04", component="上衣·坎肩", part_id="jacket（坎肩＝上衣册 vest-layer 件级栏）", quote_row="WS20-DN-04",
         book_page="175", pdf_page="180",
         form_zh="大镶滚；2cm 站领绣金色花纹；肩窝特别大；空心圆形银质钮扣；红或黑金绒面料",
         measures_zh="站领 2cm；肩窝 33cm（原文「足有 33cm」）",
         measure_name_zh="站领高 2cm；肩窝 33cm（口径不明）",
         measure_method_declared="「肩窝 33cm」未注是肩宽、肩窝围还是两肩点距——口径不明，只能照录",
         band_flag="**肩窝 33cm 只能 band**：三种口径都可能，不能当肩宽也不能当围度；站领 2cm 硬值但属坎肩件（C-02 已判站领归坎肩、不入上衣领式轴）",
         axis_ids="JA-2（领式）——**不适用**：站领属坎肩件（C-02）；JA-4（廓形）——肩窝口径不明，不入",
         qualifies_for_axis="partial",
         not_qualified_reason="量目在但口径不明（肩窝三解）；站领按 C-02 归坎肩件，不计入上衣领式轴",
         source_group="WS20-DN（同上）", level="片区（甸南）", evidence_grade="A",
         matrix_link="并入 jacket 格 basis（band 注明）；不因 33cm 抬 JA-4",
         note="坎肩衣长、胸围、镶滚宽度、钮扣颗数未提"),
    dict(dn_id="DN-05", component="裤", part_id="trousers", quote_row="WS20-DN-05",
         book_page="175", pdf_page="180",
         form_zh="宽腰大裆裤；黑色面料；裤腿下口用扎脚带束紧",
         measures_zh="裤腿下口 10cm 处（位置量）",
         measure_name_zh="束口位置：自裤脚向上 10cm",
         measure_method_declared="10cm 是「自裤脚向上的位置」，不是围度；扎脚带长度／宽度／材质全篇未给",
         band_flag="**位置量不得当围度**：10cm 只说明束口位置，裤脚围仍为 0",
         axis_ids="TR-1（裤型：宽腰大裆）；TR-2（束口：扎脚带束紧，结构档位）",
         qualifies_for_axis="yes",
         not_qualified_reason="",
         source_group="WS20-DN（同上）", level="片区（甸南）", evidence_grade="A",
         matrix_link="已挂 trousers 格 keep_axis（TR-1／TR-2，附 10cm 位置量注）",
         note="裤长、腰围、裆深、裤脚围、扎脚带规格未提"),
    dict(dn_id="DN-06", component="围腰", part_id="apron", quote_row="WS20-DN-06",
         book_page="175", pdf_page="180",
         form_zh="长且大；黑色面料；左右两侧直镶绿色缎料边",
         measures_zh="长 72cm；上口宽 72cm；下口宽 96cm；两侧直镶各宽 16cm",
         measure_name_zh="围腰长／上口宽／下口宽／单侧直镶边宽",
         measure_method_declared="「长」「上口宽」「下口宽」皆为平铺直线量，未注是否含镶边、是否含褶；长与上口宽同为 72cm 系原文并列给值，不作笔误处理",
         band_flag="量目与量法都写清（平铺直线量），但**含不含镶边／褶未注** → 可定成立、换算与折边不得据此做；镶边 16cm 与 E-L013 的 14cm 并列见 C-09",
         axis_ids="AP-1（外廓形：长且大＋两侧直镶——弱，未给轮廓档位词）；AP-2（宽长关系：四项分列、分口比可算）",
         qualifies_for_axis="yes",
         not_qualified_reason="",
         source_group="WS20-DN（同上）", level="片区（甸南）", evidence_grade="A",
         matrix_link="已挂 apron 格 keep_axis（AP-2，DN-06 为量目出处之一）",
         note="系带另列 DN-07；绣花纹样、内衬未提"),
    dict(dn_id="DN-07", component="围腰·把手与围腰带", part_id="apron（附件层，不入 AP 轴）", quote_row="WS20-DN-07",
         book_page="175", pdf_page="180",
         form_zh="把手双层、红色面料；围腰带碎花面料；系时围腰自然展平、围腰带不紧束",
         measures_zh="把手长 35cm、宽 3.5cm；围腰带长 58cm、宽 3cm",
         measure_name_zh="把手长×宽；围腰带长×宽",
         measure_method_declared="长×宽直量，未注围系后的长度余量；「不紧束」是系法不是尺寸",
         band_flag="附件量目，不属围腰本体的宽长关系；「不紧束」不作尺寸",
         axis_ids="（无对应轴：把手／腰带属附件层）",
         qualifies_for_axis="no",
         not_qualified_reason="附件尺寸不能并入 AP-2 的宽长关系（那四项是围腰本体），并入会把附件当本体",
         source_group="WS20-DN（同上）", level="片区（甸南）", evidence_grade="A",
         matrix_link="apron 格 basis 附注（不入轴）",
         note="把手缝位、腰带打结方式、端头处理未提"),
    dict(dn_id="DN-08", component="方巾", part_id="（邻接件·装饰，未立部件）", quote_row="WS20-DN-08",
         book_page="175", pdf_page="180",
         form_zh="粉红缎料；四周围翠绿缘须；对角叠成三角形；别在围腰左上部作装饰",
         measures_zh="边长 43cm；缘须长 10cm",
         measure_name_zh="方巾边长；缘须长",
         measure_method_declared="边长为方巾本体边长，缘须 10cm 另计，未注是否含缝份",
         band_flag="量目清楚但**对象不在五部件内**（方巾是围腰上的装饰件，不是头帕、也不是围腰本体）",
         axis_ids="（无对应轴）",
         qualifies_for_axis="no",
         not_qualified_reason="方巾在原文里是「别在围腰左上部的装饰」，既非帕也非围腰本体；本册不新立第六部件，故只登记不入轴",
         source_group="WS20-DN（同上）", level="片区（甸南）", evidence_grade="A",
         matrix_link="不入矩阵（只登记）",
         note="别法（针别还是系别）、是否兼作头巾未提——若日后要当头帕用，须先有「作头巾戴」的原句"),
    dict(dn_id="DN-09", component="鞋", part_id="shoes", quote_row="WS20-DN-09",
         book_page="175", pdf_page="180",
         form_zh="桃红缎帮；两侧绣花边；后跟上缘一片杏叶形鞋叶，绣「如意」；牛皮三层底；鞋形如船（俗称船形绣花鞋）",
         measures_zh="鞋底牛皮三层（层数，非尺寸）",
         measure_name_zh="底层数＝3 层",
         measure_method_declared="全篇未给鞋长、鞋宽、鞋码、底厚",
         band_flag="**「三层」是层数不是厚度**：不得折 cm、不得与 SR21 的「3 层」互推为底厚",
         axis_ids="SH-1（鞋头翘法／鞋形：船形，结构档位）；SH-2（鞋底结构：牛皮三层底）",
         qualifies_for_axis="yes",
         not_qualified_reason="",
         source_group="WS20-DN（同上）", level="片区（甸南）", evidence_grade="A",
         matrix_link="已挂 shoes 格 keep_axis（SH-1／SH-2，DN-09 为第二处同支鞋句）",
         note="鞋长／鞋码／底厚／鞋口围／袜未提；SH-3 帮高仍 0"),
    dict(dn_id="DN-10", component="首饰", part_id="（无轴：首饰不在五部件内）", quote_row="WS20-DN-10",
         book_page="175", pdf_page="180",
         form_zh="耳环、银镯、针筒剪链、戒指；银镯分细丝／粗丝／粗夹细三型（绳状）；针筒剪链中段「石锁」状连接、下端坠十二属相、挂胸前右侧；多为本地工匠制作、部分为亲友所赠",
         measures_zh="银丝直径 0.1／0.2cm；绳状手镯直径 1.5cm；针筒剪链长 40cm；12 条银链",
         measure_name_zh="银丝线径／镯体外径／链总长",
         measure_method_declared="0.1／0.2 是银丝线径，1.5 是成形镯体直径（环径还是绳径原文未明说，按「绳状手镯」字面理解为外径）；链长 40 为总长",
         band_flag="镯 1.5cm 口径半明（环径／绳径两解）；线径与链长清楚",
         axis_ids="（无对应轴：本册 14 轴无首饰类）",
         qualifies_for_axis="no",
         not_qualified_reason="首饰不在五册部件口径内，14 轴里没有一条能接它；登记只为留档与后续立轴时复用",
         source_group="WS20-DN（同上）", level="片区（甸南）", evidence_grade="A",
         matrix_link="不入矩阵（只登记）",
         note="银饰重量、成色、玉镯尺寸（只提「玉镯」未给值）、耳环形制未提"),
]


def rows_dn():
    out = []
    for d in DN:
        r = dict(d)
        out.append(r)
    return out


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


BADGE = re.compile(r"(AE[0-9]|J-[0-9]|EW[0-9]|TE[0-9]|FE[0-9]|SR[0-9]|VL-[0-9]|PS-[0-9]|SP[0-9]|R20OS-|R22-S[0-9]|E-[LEPM][0-9]|S-OBJ-)")


def check():
    ax = rows_axis()
    assert len(ax) == 14, len(ax)
    assert [a["axis_id"] for a in ax] == ["AP-1", "AP-2", "JA-1", "JA-2", "JA-3", "JA-4",
                                           "JA-5", "HW-1", "HW-2", "TR-1", "TR-2",
                                           "SH-1", "SH-2", "SH-3"]
    per = {}
    for a in ax:
        per[a["part_id"]] = per.get(a["part_id"], 0) + 1
    assert per == {"apron": 2, "jacket": 5, "headwrap": 2, "trousers": 2, "shoes": 3}, per
    ok = {"text", "object", "photo", "text+photo", "object+text", "none"}
    for a in ax:
        for b in BID:
            assert a["v_" + b] in ok, (a["axis_id"], b, a["v_" + b])
        n = sum(1 for b in BID if a["v_" + b] != "none")
        assert a["n_branch_with_value"] == n
        assert a["axis_defined"] == "yes"
    n = {a["axis_id"]: a["n_branch_with_value"] for a in ax}
    assert n["SH-3"] == 0, n
    assert n["SH-1"] >= 2 and n["SH-2"] >= 3, n

    mx = rows_matrix()
    assert len(mx) == 24, len(mx)
    assert len(mx[0]) == len(MATRIX_COLS)
    assert [r["branch_id"] for r in mx[:9]] == BID
    assert [r["branch_id"] for r in mx[9:]] == XID
    cells = 0
    counts = {}
    for r in mx:
        for p in PARTS:
            st = r[p[0] + "_state"]
            assert st in (S, H, N, Z), (r["branch_id"], p[0], st)
            assert r[p[0] + "_basis"].strip(), (r["branch_id"], p[0])
            counts[st] = counts.get(st, 0) + 1
            cells += 1
    assert cells == 120, cells
    assert Q not in counts, counts
    for r in mx:
        for p in PARTS:
            st, b = r[p[0] + "_state"], r[p[0] + "_basis"]
            if st in (S, H):
                assert BADGE.search(b), (r["branch_id"], p[0], st, b[:40])
    # 相邻矛盾格照旧保留（C-03）
    assert CELL[("apron", "diannan")][0] == S and CELL[("apron", "heqing")][0] == S

    # v4 轴型统一后：鞋履列 4 格可定（SH-1／SH-2 为枚举型轴，不要求量目；C-07 部件门槛已废止）
    for b in ("diannan", "zhoucheng", "fengyu", "jinhua"):
        assert CELL[("shoes", b)][0] == S, b
    # SP20-06：周城围腰因村级 A 级三级长度档升可定（新证据，非口径放宽）
    assert CELL[("apron", "zhoucheng")][0] == S
    assert "SP20-06" in CELL[("apron", "zhoucheng")][1]

    # 轴型（v4）：4 量目型／10 枚举型，且必在允许取值内
    tt = {a["axis_id"]: a["axis_type"] for a in ax}
    assert set(tt.values()) == {"量目型", "枚举型"}, tt
    assert sum(1 for v in tt.values() if v == "量目型") == 4, tt
    assert sum(1 for v in tt.values() if v == "枚举型") == 10, tt
    assert [k for k, v in tt.items() if v == "量目型"] == ["AP-2", "JA-4", "JA-5", "SH-3"], tt
    for a in ax:
        assert a["axis_type_reason"].strip(), a["axis_id"]

    # 逐格支撑轴：可定格必填、非可定格必空；轴必须属本部件；含量目型必带量目与量法
    part_axes = {}
    for a in AXES:
        part_axes.setdefault(a["part"], set()).add(a["axis_id"])
    for r in mx:
        for p in PARTS:
            st = r[p[0] + "_state"]
            keep = r[p[0] + "_keep_axis"]
            if st == S:
                assert keep.strip(), (r["branch_id"], p[0])
                ids = re.findall(r"(AP-[12]|JA-[1-5]|HW-[12]|TR-[12]|SH-[123])", keep)
                assert ids, (r["branch_id"], p[0], keep[:30])
                for i in ids:
                    assert i in part_axes[p[0]], (r["branch_id"], p[0], i)
                if "量目型" in keep:
                    assert "量目：" in keep and "量法：" in keep, (r["branch_id"], p[0])
            else:
                assert keep == "", (r["branch_id"], p[0], keep[:20])

    # 掉格 0、回格 3（v4）：全表可定 26
    # v4.1 裁决：宾川头帕按原句降「只有名无可核形」（无缠法／层数结构词，照片是 J3 不是 J1）
    assert CELL_X[("headwrap", "binchuan")][0] == N, CELL_X[("headwrap", "binchuan")]
    assert "名不是形" in CELL_X[("headwrap", "binchuan")][1]
    assert ("headwrap", "binchuan") not in KEEP
    # v4.3（2027-01-01）：上关／双廊头帕 只有名 → 半可定（R23-SG-01；EW85，C 级单源，V02「一块…包」，HW-1 单轴）
    assert CELL_X[("headwrap", "dali-shangguan")][0] == H, CELL_X[("headwrap", "dali-shangguan")]
    assert "EW85" in CELL_X[("headwrap", "dali-shangguan")][1] and "双廊女人" in CELL_X[("headwrap", "dali-shangguan")][1]
    assert "HW-1" in CELL_X[("headwrap", "dali-shangguan")][1]
    # v4.2（2026-12-27）：兰坪头帕 只有名 → 半可定（R22-S01）
    assert counts == {S: 25, H: 30, N: 17, Z: 48}, counts
    # 周城围腰：靠 AP-2（量目型）单独站住，必须写明量目与量法（相对参照亦合规，不要求 cm）
    kz = KEEP[("apron", "zhoucheng")]
    assert "AP-2 量目型" in kz and "量法：" in kz
    assert CELL[("apron", "zhoucheng")][0] == S

    # 村志稿逐句登记（v4）：15 句、编号连续、全部落周城、全 A 级
    sp = rows_sp20()
    assert len(sp) == 15, len(sp)
    assert [x["sentence_id"] for x in sp] == ["SP20-%02d" % i for i in range(1, 16)]
    for x in sp:
        assert x["village"] == "周城" and x["branch_id"] == "dali-zhoucheng"
        assert x["evidence_grade"] == "A"
        assert x["qualifies_for_axis"] in {"yes", "partial", "no"}, x
        if x["qualifies_for_axis"] != "yes":
            assert x["not_qualified_reason"].strip(), x["sentence_id"]
    q = sum(1 for x in sp if x["qualifies_for_axis"] == "yes")
    assert q == 3, q          # 01／06／08 够格
    used = [x["sentence_id"] for x in sp if x["matrix_link"].startswith("已挂")]
    assert sorted(used) == ["SP20-01", "SP20-02", "SP20-03", "SP20-06"], used

    cf = CONFLICTS
    assert len(cf) == 9
    assert sum(1 for c in cf if c["cross_volume"] == "yes") == 3

    # 甸南同源成套（v5）：10 件逐条登记、全片区层、全 A 级、source_group 同一组
    dn = rows_dn()
    assert len(dn) == 10, len(dn)
    assert [x["dn_id"] for x in dn] == ["DN-%02d" % i for i in range(1, 11)]
    for x in dn:
        assert x["level"].startswith("片区（甸南"), x["dn_id"]
        assert x["evidence_grade"] == "A", x["dn_id"]
        assert x["source_group"].startswith("WS20-DN"), x["dn_id"]
        assert x["qualifies_for_axis"] in {"yes", "partial", "no"}, x["dn_id"]
        if x["qualifies_for_axis"] != "yes":
            assert x["not_qualified_reason"].strip(), x["dn_id"]
    assert sorted(x["dn_id"] for x in dn if x["qualifies_for_axis"] == "yes") == ["DN-03", "DN-05", "DN-06", "DN-09"]
    # 三条 band 纪律：肩窝口径不明只能 band／10cm 是位置量／三层不是厚度
    assert "肩窝 33cm" in DN[3]["band_flag"] and "口径不明" in DN[3]["measure_method_declared"]
    assert "位置量不得当围度" in DN[4]["band_flag"]
    assert "层数不是厚度" in DN[8]["band_flag"]
    # 同源成套＝1 个来源组，且不当双源（规则条必须存在）
    assert any(c["conflict_id"] == "C-08" and "1 个来源组" in c["side_b_claim"] for c in CONFLICTS)
    assert any(c["conflict_id"] == "C-09" and "14" in c["side_a_value"] and "16" in c["side_b_value"] for c in CONFLICTS)
    # 甸南：帽写得再清楚也不抬头帕格（不得用帽代帕）
    assert CELL[("headwrap", "diannan")][0] == Z
    assert "帽不是帕" in CELL[("headwrap", "diannan")][1]
    # 甸南四格：v5 只增来源组、不改级别（AP-2／JA-3／JA-5／TR-1／TR-2／SH-1／SH-2）
    for pid in ("apron", "jacket", "trousers", "shoes"):
        assert CELL[(pid, "diannan")][0] == S, pid
    assert "DN-06" in KEEP[("apron", "diannan")] and "量法：平铺直线量" in KEEP[("apron", "diannan")]
    assert "DN-03" in KEEP[("jacket", "diannan")] and "大腿中部" in KEEP[("jacket", "diannan")]
    assert "DN-05" in KEEP[("trousers", "diannan")]
    assert "DN-09" in KEEP[("shoes", "diannan")]

    print("ASSERT-OK dn_suit=10(single source_group) conflicts=9; axes=14 (量目型4/枚举型10) parts=5 rows=24 cells=120 states=%s cross_conflicts=3 drops=0 regains=3 regrade=2(binchuan-headwrap N / dali-shangguan-headwrap H)" % counts)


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
    elif arg == "sp20":
        write_csv("sp20-sentence-register.csv", SP20_COLS, rows_sp20())
        write_csv("dn-suit-register.csv", DN_COLS, rows_dn())
    elif arg == "all":
        write_csv("part-axis-register.csv", AXIS_COLS, rows_axis())
        write_csv("branch-part-matrix.csv", MATRIX_COLS, rows_matrix())
        write_csv("conflicts.csv", CONFLICT_COLS, CONFLICTS)
        write_csv("sp20-sentence-register.csv", SP20_COLS, rows_sp20())
        write_csv("dn-suit-register.csv", DN_COLS, rows_dn())
        check()
    else:
        print("用法: axis|matrix|conflicts|all|--check")
