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

AXIS_COLS = (["axis_id", "part_id", "part_zh", "axis_no", "axis_zh", "axis_definition",
              "axis_defined", "upstream_axis_terms", "upstream_files", "n_branch_with_value",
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
    ("apron", "diannan"): (S, "上窄下宽＋长72/上口72/下口96＋镶边14或16，可引原句两稿（AE01–AE03）；图像仅 1 张群体低清"),
    ("apron", "zhoucheng"): (S, "SP20-06（村志稿 A 级，落周城）「女性从老到少一律都系围腰，少女盖至膝盖以上，中年过膝，老年一直没过小腿，且黑或兰色；腰子用漂白布缝制，边脚以白丝线绣福寿花／万字花／石榴花／蝴蝶花」——三级长度档＋材质＋绣样，落 AP-2 的长项（只有相对词、无 cm）；器物三件 57×46／97.8×68.3／80×55＋腰头 10 仍支系未标（AE27–AE32；SR14–SR16），不与村志句互推"),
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
    ("headwrap", "zhoucheng"): (S, "四喻四构件一一对应＋背面绒球/帕脚特写（EW25–EW30）；另 SP20-01/SP20-02（村志稿 A 级）「男子头上打白布包头（长二丈四尺，宽二尺，两头绣花，吊有玻璃圆珠）」，单位尺（长／宽），量的是**布幅**不是缠后高／径，二者不得互推；帕类缠后尺寸仍 0；新娘冠另有跨册冲突见 C-01"),
    ("headwrap", "xizhou"): (Z, "0 条（by-branch dali-xizhou：headwrap_evidence=无），属『未查』"),
    ("headwrap", "fengyu"): (H, "帕侧只有『扎染帕成月形绕于额前』一句（EW36–EW41）；帽侧完整（两片鱼尾帽帮缝合）；帕类照片 0"),
    ("headwrap", "dengchuan"): (H, "『白洋布绣花头巾或彩色毛巾＋红毛线缠辫盘系』（EW42–EW44）：缠法一句、材质本身不定"),
    ("headwrap", "heqing"): (S, "甸北唯一有『卸下平放』实物照（EW10/EW11），冠/箍/簪/穗四件可数；方巾 1尺2寸见方两源一致；六合 0 条"),
    ("headwrap", "lanping"): (N, "词条级『中老年打包头或线帽』，无原文无 URL，不可引（EW67）"),
    ("headwrap", "jinhua"): (N, "展签五字『头戴黑色包头』；两张为展讯摆拍，按纪律不当日常形制（EW48/EW55）"),

    ("trousers", "yunlong"): (H, "关坪只有照片黑裙、文字侧无原句（TE22/TE44）；黑布帕下装槽 src=unresolved；白石 0 条"),
    ("trousers", "diannan"): (S, "7 条文字可复述『黑宽腰大裆＋下口扎脚带＋绞腿』（TE03–TE07/TE54）；裤长 0、无单人裤脚近景"),
    ("trousers", "zhoucheng"): (S, "绿直筒＋膝下两圈绣＋喜鹊＋裤脚边（TE08–TE10/TE37–TE39）；另 SP20-01/SP20-03（村志稿 A 级）「大短裤一条（裤管约八至九寸）」，量目是**裤管宽窄**（8—9 寸，band 不改单值），不是裤长；SP20-01 另有『腿上打绣花绑腿（白布）』属 legwear、不入裤型；裤长仍 0"),
    ("trousers", "xizhou"): (Z, "0 条（周城属喜洲镇但支系另立，不得挪用）"),
    ("trousers", "fengyu"): (N, "只证明『有裤』（组件清单），照片多为群像舞姿（TE13/TE40/TE41）"),
    ("trousers", "dengchuan"): (Z, "同一页写了头饰与围裙、独缺下装，连裤还是裙都未注（TE15）——『未注』型零证据"),
    ("trousers", "heqing"): (S, "甸北『宽腰大裆』（文献）＋『黑布宽腿裤』（照片），两词是否同版未注（TE01/TE33–TE36）；六合 0 条"),
    ("trousers", "lanping"): (Z, "0 条；馆藏百褶裙原注提到兰坪，但无征集卡，不据此记值"),
    ("trousers", "jinhua"): (N, "一条现代便服（浅蓝裤）、一条展示套（实穿待核），不能入传统裤计数（TE16/TE52–TE55）"),

    # 鞋履（本轮新增：鞋履册已落盘）
    ("shoes", "yunlong"): (Z, "三行全空：关坪 FE89 列「鞋」但鞋部不可判；黑布帕 FE33 绞腿槽位 src=unresolved（连穿不穿腿绑都无原文）；白石 0 条。通层「胶底绣花鞋」属 yunlong-shandi，不得下沉"),
    ("shoes", "diannan"): (S, "FE03 红色缎面绣花尖绑鞋（B）；FE27 鞋底三层牛皮、鞋似船形（A）；FE28 船形三层牛皮底（B）；FE02「鞋颜」调节松紧（A）。**唯一有量目出处的支**：SR21 单列「鞋底厚」单位=层、量法=层数（原文「三层牛皮」），故按委托门槛仍判可定；但层≠厘米（SR21）、鞋长 0（SR23）；尖绑／船形／鞋颜三说并列不合并"),
    ("shoes", "zhoucheng"): (H, "FE06 新娘绣花鞋（B）；FE07 新郎布底绣花鞋（B，SH-2 底材质有值）；FE08 老年分头鞋「形似小驳船」（B）；SP20-01（村志稿 A 级）「脚穿扎满红绒珠的芝麻草鞋（花线做的，有各种颜色的花草鞋），又称『凤凰头鞋』」——四条原句齐，但**无任何量目出处**（SR25 只有一条零证据行，鞋长 0、底厚 0）；按委托 2026-12-26 门槛退回半可定（C-07）"),
    ("shoes", "xizhou"): (Z, "0 条（周城属喜洲镇但支系另立，不得挪用）"),
    ("shoes", "fengyu"): (H, "FE75（B 级逐帧）船形绣花鞋一对陈列：鞋头高翘成尖、鞋尾起立成尾扣、鞋口大敞、口沿缀银泡串（SH-1 有值）；FE12 只到绣色（C）；FE87 明写不作鞋证据。本支在 size-ranges 里**一行也没有**（0 条量目），按委托 2026-12-26 门槛退回半可定（C-07）；上游 by-branch 记『弱（只到绣色）』，不一致见 C-06"),
    ("shoes", "dengchuan"): (N, "FE36（C）一帧里 1 只儿童绣花鞋＋8–9 只鞋垫：件数不可当双数、童鞋不入成人型谱"),
    ("shoes", "heqing"): (N, "甸北 FE70 蹲姿只见鞋面（黑面有绣），鞋型与鞋底不可判；FE31 绑腿布属 legwear；六合 0 条"),
    ("shoes", "lanping"): (H, "FE78（B）白布鞋多双：白面、平底、无绣、鞋口低——但拍摄地为泸水洛本卓（拉玛人、怒江州外），只能作对照、不记到兰坪"),
    ("shoes", "jinhua"): (H, "FE20（B）千层底圆口绣花鞋（SH-2 底结构有专名）＋FE21 黑布鞋（C）；本支无量目行（本支 size-ranges 0 条），「千层底」是形容不折厘米；原为展签摘录、无鞋件近景；童鞋 FE71/FE72 单列不入成人型谱；按委托 2026-12-26 门槛退回半可定（C-07）"),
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
    ("headwrap", "dali-shangguan"): (N, "EW33/EW34 省博展签一句『头戴鱼尾帽』＋一条只证「老人头巾有绣」的踏访文字：帽名不是帕形"),
    ("trousers", "dali-shangguan"): (S, "TE11（B）『下身穿绿色滚边阔腿裤，脚著绣花鞋』：TR-1 阔腿有值；上游 lower_state=未定（因一句），不一致见 C-06"),
    ("shoes", "dali-shangguan"): (N, "FE09（B）『脚著绣花鞋』五字：品名，无结构"),
    # 宾川
    ("apron", "binchuan"): (H, "AE73/AE74 照片估算 40–46（人台摆拍，parts 未列 apron）；无文字描述、无量法"),
    ("jacket", "binchuan"): (S, "J-052–J-054 绿色右衽长衣＋及肘短袖 7 段（JA-1/JA-3/JA-5），萂村另有『右衽斜襟短衣』；零厘米"),
    ("headwrap", "binchuan"): (S, "EW80–EW83 新娘绣花勒子（缀红绿绒球、垂珠）＋节庆凤凰帽＋男子八角包头（白红金三色、前后饰金鸡孔雀）：三件不同物，性别列须分开"),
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

MATRIX_COLS = (["branch_id", "branch_zh", "branch_level", "group", "county",
                "register", "core9_branch", "part_rows_in_volumes"]
               + [c for p in PARTS for c in (p[0] + "_state", p[0] + "_basis")])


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
        out.append(r)
    for bid, zh, grp, keys, county in EXTRA:
        r = {"branch_id": bid, "branch_zh": zh, "branch_level": "L3",
             "group": grp, "county": county, "register": "扩支（单行支系）",
             "core9_branch": "", "part_rows_in_volumes": keys}
        for pid, _, _ in PARTS:
            st, basis = CELL_X[(pid, bid)]
            r[pid + "_state"] = st
            r[pid + "_basis"] = basis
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
        topic="鞋履「可定」门槛：委托要求可定须有量法／量目出处，3 格退回半可定",
        parts_involved="鞋履（九支 4 格可定 → 1 格）",
        side_a_claim="本册 register-rule §三 的可定定义：≥1 条可引原句的结构描述，且**该轴量法或形制**有出处（形制轴不要求量目）",
        side_a_value="按此定义，甸南／周城／凤羽／金华 4 格可定",
        side_a_source="register-rule.md §三；本轮 v2 初判",
        side_b_claim="委托 2026-12-26 追加门槛：鞋履列若判可定，必须给出该支系鞋的**可引原句与量法出处**，否则退回半可定（理由：鞋的 J2≈全库为零）",
        side_b_value="周城／凤羽／金华 三格退回半可定；甸南保留（唯一有量目出处）",
        side_b_source="协调者 msg_556c29372282（2026-12-26）；footwear-v1 size-ranges（SR21 vs SR25／本支 0 行）",
        same_object="同一批证据、两套门槛：本册原定义属'形制出处'，委托新门槛属'量目出处'",
        volume_owner="鞋履册（size-ranges 的零证据行决定了谁能过门槛）",
        matrix_handling="鞋履列按委托门槛执行：**只甸南 1 格可定**（SR21 单列「鞋底厚」单位=层、量法=层数），周城（SR25 仅零行）／凤羽（0 行）／金华（0 行）退回半可定，basis 写明'无量目出处'；**其余四部件不适用该门槛**（否则鹤庆上衣、宾川上衣等零厘米可定格将同时失效，属另一次口径变更）",
        upstream_status="不改；鞋履册 by-branch 原词不变",
        reproducible="可：size-ranges.csv 逐支 grep 行数——heqing-diannan 3 行（SR21/22/23）、dali-zhoucheng 1 行（SR25 零证据）、eryuan-fengyu 0 行、jianchuan-jinhua 0 行",
        settle_by="鞋履册补出任一支的底厚／鞋长量目后，该支可按本门槛重判；或委托方撤销该门槛，回到 register-rule §三 原定义",
        note="这是**本册唯一一处对不同部件用不同门槛**的地方，出自委托指令而非本册自定；因此鞋履 1/24 可定率不能与其它部件直接比较，比较时必须带上这条。"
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


BADGE = re.compile(r"(AE[0-9]|J-[0-9]|EW[0-9]|TE[0-9]|FE[0-9]|SR[0-9]|VL-[0-9]|PS-[0-9]|SP[0-9]|R20OS-|E-[LEPM][0-9]|S-OBJ-)")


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

    # C-07：鞋履列只有甸南可定（唯一有量目出处 SR21）；周城/凤羽/金华退回半
    assert CELL[("shoes", "diannan")][0] == S
    for b in ("zhoucheng", "fengyu", "jinhua"):
        assert CELL[("shoes", b)][0] == H, b
    # SP20-06：周城围腰因村级 A 级三级长度档升可定（新证据，非口径放宽）
    assert CELL[("apron", "zhoucheng")][0] == S
    assert "SP20-06" in CELL[("apron", "zhoucheng")][1]

    cf = CONFLICTS
    assert len(cf) == 7
    assert sum(1 for c in cf if c["cross_volume"] == "yes") == 3

    print("ASSERT-OK axes=14 parts=5 rows=24 cells=120 states=%s cross_conflicts=3" % counts)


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
