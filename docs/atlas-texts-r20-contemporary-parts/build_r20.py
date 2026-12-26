#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""atlas-texts-r20-contemporary-parts 构建脚本（唯一构建入口）。

目标：只回答一件事——周城／喜洲／鹤庆三支缺的判据③「同代原文依据」，
能不能靠"当代逐部件文本"补上。判据③的口径按要求收紧为四要素：

    部位（part）＋ 材质／面料（material）＋ 颜色（color）＋ 穿法（wear）

四条全中才算「逐部件＝是」，缺一条即不入册、进 rejects.csv 并写清缺哪条。

产出（全部写入本目录）：
    contemporary-parts.csv   合格逐部件文本，一行一个部件
    by-branch.csv            按支系汇总，给判据③能否打勾
    rejects.csv              被拒条目，逐条说明为什么不算
    sources.csv              来源登记
    README.md / handover.md / verification.md
    build/atlas-texts-r20/report.html   单文件离线报告（build/ 被 git 忽略）

用法：
    python3 docs/atlas-texts-r20-contemporary-parts/build_r20.py --check
    python3 docs/atlas-texts-r20-contemporary-parts/build_r20.py
"""
import csv
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", ".."))
BUILD = os.path.join(WS, "build", "atlas-texts-r20")

# ---------------------------------------------------------------- 来源登记
# grade 口径见 00-standards/01-evidence.md：A 政府/县志/学术论文/博物馆藏品；
# B 地方媒体专题、非遗名录说明、传承人口述；C 转载/自媒体。
SOURCES = [
    dict(sid="R20-S01", title="白族服饰", org="大理白族自治州人民政府（来源：大理州文化和旅游局）",
         url="https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html",
         stype="州级政府科普页", year="2026", grade="A", accessed="2026-12-26",
         note="页面发布 2026-04-07「最终确认时间 2026-04-07」；正文未署撰写年，措辞为州级服饰汇编，按 2026 发布计当代。"),
    dict(sid="R20-S02", title="白族服饰（省级非遗名录说明，第四批 2017）", org="云南省非物质文化遗产保护中心",
         url="http://www.ynich.cn/item/2719.html",
         stype="非遗名录说明", year="2017", grade="B", accessed="2026-12-26",
         note="申报单位记「大理白族自治州」；名录说明正文未署发布日，按公布年 2017 计。"),
    dict(sid="R20-S03", title="白族服饰（转载自《大理白族自治州非物质文化遗产萃编(上册)》）", org="古建中国（转载）",
         url="https://www.gujianchina.cn/news/show-11075.html",
         stype="转载", year="2019", grade="C", accessed="2026-12-26",
         note="原文出自州级非遗萃编，本页为商业站转载；与 R20-S02 同源，不独立计数。"),
    dict(sid="R20-S04", title="大理白族服饰", org="大理市人民政府",
         url="http://www.yndali.gov.cn/dlsrmzf/c103383/pc/content/1981555781886119936/content_1981555781886119936.html",
         stype="县级市政府科普页", year="2017", grade="A", accessed="2026-12-26",
         note="2017-01-06 发布，词条体，逐部件分条（白族飘带／白族头巾／白族绣鞋等）。"),
    dict(sid="R20-S05", title="全中国最大的白族聚居村落——大理周城村", org="云南网",
         url="https://m.yunnan.cn/system/2019/12/19/030548211.shtml",
         stype="省级党媒村寨专题", year="2019", grade="B", accessed="2026-12-26",
         note="村寨级专题，含头饰、新娘装、扎染三节。"),
    dict(sid="R20-S06", title="蝴蝶泉边好梳妆——白族服饰精品展（展签文字）", org="云南省博物馆／大理州博物馆（经昆明市文联·昆明信息港发布）",
         url="http://wl.km.gov.cn/c/2020-06-09/3572659.shtml",
         stype="博物馆展签（媒体转录）", year="2020", grade="B", accessed="2026-12-26",
         note="展期 2020-06-13 至 08-16，主办云南省博物馆、协办大理州博物馆；逐件展签经昆明信息港记者转录，非馆方原始文档。"),
    dict(sid="R20-S07", title="甸南白族新娘装及其特点", org="鹤庆县人民政府",
         url="https://www.heqing.gov.cn/hqxrmzf/c102552/pc/content/1982704327012225024/content_1982704327012225024.html",
         stype="县级政府科普页", year="2020", grade="A", accessed="2026-12-26",
         note="2020-08-28 发布，逐部件带尺寸，是本轮甸南一系的主依据。"),
    dict(sid="R20-S08", title="雍容大气的鹤庆甸南白族服饰", org="文旅头条（记者罗曼玉；省级传承人杨文焕口述）",
         url="http://www.wenlvnews.com/p/680156.html",
         stype="媒体专题＋传承人口述", year="2022", grade="B", accessed="2026-12-26",
         note="2022-05-28；杨文焕（鹤庆县金墩乡化龙村，甸南新娘装省级传承人）口述转写。"),
    dict(sid="R20-S09", title="鹤庆甸南与甸北白族服饰的差异", org="期刊网（作者未署名）",
         url="https://www.chinaqikan.com/thesis/view/3804203",
         stype="学术论文（非核心，未标刊名卷期）", year="2015", grade="B", accessed="2026-12-26",
         note="2015-11-21 上传；无刊名、卷期、作者，按 B 用，不作形制主依据。"),
    dict(sid="R20-S10", title="白族服饰", org="中国文物网（综合编辑）",
         url="http://www.wenwuchina.com/a/183/80104.html",
         stype="行业媒体汇编", year="2011", grade="B", accessed="2026-12-26",
         note="2011-01-14；甸北头巾、甸南大圆帽、松桂尖尖头三条带尺寸与象征数，与 errata E-01／E-02 同一依据链。"),
    dict(sid="R20-S11", title="白族传统已婚服饰再度惊艳重现", org="大理融媒（来源：鹤庆融媒）",
         url="https://news.qq.com/rain/a/20260417A06WTK00",
         stype="县级融媒专题", year="2026", grade="B", accessed="2026-12-26",
         note="2026-04-17；记甸北黑巾／白头巾／圆帽三代更替，末段有编排痕迹。"),
    dict(sid="R20-S12", title="吾乡大藏·大理｜瓦猫从屋脊跃入人间", org="上观新闻",
         url="https://www.jfdaily.com/wx/detail.do?id=1006880",
         stype="省级党媒特稿", year="2025", grade="B", accessed="2026-12-26",
         note="2025-10-27；周城赶集段落为记者现场观察。"),
    dict(sid="R20-S13", title="白族女装有哪些？白族女装分类", org="丽人服装网（网络转载）",
         url="http://m.ef43.com.cn/data/2016-04-12/220254.html",
         stype="转载（含博物馆藏品著录条目）", year="2016", grade="C", accessed="2026-12-26",
         note="2016-04-12；四条藏品著录（含尺寸、征集地、征集年代）来源标注仅“网络”，未能核到原馆著录，按 C 用，只作 rejects 留档。"),
]
SRC = {s["sid"]: s for s in SOURCES}

# ---------------------------------------------------------------- 合格条目
# 四要素全中。quote 内用「……」表示删节，其余逐字照录。
P = []
def add(**kw):
    P.append(kw)

# —— 周城（大理市喜洲镇周城村）
add(rid="R20-001", branch="zhoucheng", place="大理市喜洲镇周城村",
    part="part-01", pname="头帕", sub="扎染头巾",
    quote="白族头巾……白族头饰工艺品。方形。女用。……扎染头巾。主要流行于大理周城地区。用白布以靛蓝扎染。朴素、明快。",
    src="R20-S04", mat="白布", col="靛蓝", wear="方形女用头巾（头饰工艺品）",
    grade="A", indep="独立",
    note="村名原文点名「大理周城地区」，是本轮唯一一条把扎染头巾钉到周城村的当代文本。四条要素各有原文词：部位＝头巾，材质＝白布，颜色＝靛蓝，穿法＝方形女用头饰。")
add(rid="R20-002", branch="zhoucheng", place="洱滨区（原文点名周城、喜洲、挖色）",
    part="part-01", pname="头帕", sub="风花雪月包头（姑娘）",
    quote="头戴色彩鲜艳的绣花头巾，绣花头帕上端精心梳理出茂密雪白的绒毛，形象的表现了苍山顶上的皑皑白雪，将发辫盘绣花头帕外，缠以大红绒线，形如满月，一侧垂下雪白的缨穗飘飘洒洒，象征着终年吹拂的下关风。",
    src="R20-S01", mat="绒毛、大红绒线", col="色彩鲜艳／雪白／大红", wear="戴头巾，发辫盘于头帕外，缠大红绒线，一侧垂缨穗",
    grade="A", indep="独立",
    note="片区级文本，原文点名「如周城、喜洲、挖色」。同一句同时支撑周城与喜洲两处，按 01-evidence「独立性」只计 1 份，归周城；喜洲引用同一句时不另计新条（见 by-branch.csv）。")
add(rid="R20-003", branch="zhoucheng", place="周城（展签题「周城白族新娘、新郎服」）",
    part="part-08", pname="新娘冠", sub="高顶花帽",
    quote="新娘头戴各色绒线球做成的高顶花帽，戴墨镜，身着两件长至膝盖外红内绿长衣",
    src="R20-S06", mat="绒线球", col="各色", wear="头顶戴，帽体高耸（高顶）",
    grade="B", indep="独立",
    note="省博展签原文题名即「周城白族新娘、新郎服」。同段对长衣只给颜色与层次、不给面料，长衣另入 rejects（J08）。")
add(rid="R20-004", branch="zhoucheng", place="大理市喜洲镇周城村",
    part="part-08", pname="新娘冠", sub="绒球花冠",
    quote="新娘头上戴的花冠以红色为主，配以黄绿色的许多小绒球，像一座高高的小花山。",
    src="R20-S05", mat="小绒球", col="红色为主，配黄绿色", wear="头上戴，高耸成冠",
    grade="B", indep="独立",
    note="与 R20-003 同指周城新娘冠，但两文各自独立（党媒村寨专题 vs 省博展签），并置不合并；绒球颜色两文一致（红＋黄绿／各色）。")

# —— 鹤庆（松桂六合；含甸北）
add(rid="R20-005", branch="heqing", place="鹤庆坝区甸北",
    part="part-02", pname="扇面包头", sub="甸北方头巾（姑娘）",
    quote="鹤庆坝区甸北白族姑娘则以头顶外罩或蓝或紫或黑的两幅1尺2寸见方的头巾，外沿头缠3丈6尺红头绳，象征一年360天。",
    src="R20-S10", mat="头巾（布）、红头绳", col="蓝／紫／黑，红头绳", wear="头顶外罩两幅方巾，外沿缠红头绳",
    grade="B", indep="独立",
    note="本轮唯一给出甸北方巾幅面尺寸（1尺2寸见方）与缠绳长度（3丈6尺）的文本；原文未写头巾布料具体品种。")
add(rid="R20-006", branch="heqing", place="鹤庆甸北",
    part="part-02", pname="扇面包头", sub="甸北「吉祥的蓝天白云」头巾",
    quote="其中蓝色的头巾代表了蓝天，头巾狗牙状的白色镶边代表了白云……代表“吉祥”的是红头绳，头巾上面用红色的毛线顺时针缠绕365圈，蕴含着一年365天都能顺顺利利（在丧葬时，要改红头绳为绿头绳），在头巾的后面打24个纵子和绣四只白色的蝴蝶",
    src="R20-S09", mat="红色毛线、白色镶边", col="蓝底、白镶边、红毛线", wear="顺时针缠绕365圈，头巾后打24个纵子",
    grade="B", indep="独立",
    note="缠法与计数（365圈／24纵子／4只白蝶）是甸北独有的可核细节；与 R20-005 的「1尺2寸见方＋3丈6尺」互不冲突，两文并存不合并。")
add(rid="R20-007", branch="heqing", place="鹤庆甸北",
    part="part-01", pname="头帕", sub="已婚黑巾",
    quote="少女时期戴的是蓝头巾、红头绳，而成家之后，则换上黑色长头帕，一层层盘绕于头顶，没有花哨的装饰，却自带一种稳重的气质",
    src="R20-S11", mat="长头帕（布帕）", col="黑色（少女期为蓝头巾）", wear="一层层盘绕于头顶",
    grade="B", indep="独立",
    note="同一文另有一条白头巾（R20-008）。原文把「黑巾＝已婚」「蓝头巾＝少女」写成婚否分档，可补 age-marriage 空档，但本条只记部件。")
add(rid="R20-008", branch="heqing", place="鹤庆甸北",
    part="part-01", pname="头帕", sub="劳作白头巾",
    quote="白头巾材质更轻薄，佩戴更轻便，不会束缚动作，完美贴合了当地农耕生活的节奏",
    src="R20-S11", mat="轻薄材质（原文未写具体纤维）", col="白色", wear="佩戴于头，替换厚重黑巾以便田间劳作",
    grade="B", indep="独立",
    note="材质只到「更轻薄」这一相对表述，未写棉／麻；按四要素口径「材质有原文词但非具体纤维」仍计入，见 README 判据说明。")
add(rid="R20-009", branch="heqing", place="鹤庆松桂、北衙",
    part="part-01", pname="头帕", sub="松桂尖尖头黑布包头",
    quote="松桂、北衙妇女用2丈4尺黑布包成尖尖头，象征一年24个节令。",
    src="R20-S10", mat="黑布（2丈4尺）", col="黑色", wear="缠包成尖尖头",
    grade="B", indep="独立",
    note="与本库 errata E-01／E-02 同一条依据链（旧卡曾把「2丈4尺」挂到云龙黑布帕，已撤回）。数值在此只记原文，不作量体依据；与明代「三尖布帽」按两代两形并列，见 X-HQ-01。")

# —— 甸南（鹤庆县金墩乡；属 diannan 支系）
add(rid="R20-010", branch="diannan", place="鹤庆县金墩乡甸南",
    part="part-04", pname="盘盘帽", sub="新娘盘盘帽",
    quote="帽子，形如平底锅状，一般用黑色丝绒、金绒或灯芯绒做面料，分为平顶帽身和帽口两层连体，上层扁平，下层有60道褶；上下两层中间用蔑环作衬，帽口边用两道黑辫子镶嵌，下层靠边檐处有一朵直径约7厘米大的葵花和孔雀等装饰……新娘在戴帽时必须在后脑勺紧束一发髻，将帽戴在其上，再用长衣针固定。",
    src="R20-S07", mat="黑色丝绒／金绒／灯芯绒面料，蔑环衬", col="黑色", wear="后脑勺紧束发髻后戴帽，长衣针固定",
    grade="A", indep="独立",
    note="县级政府页，逐部件带尺寸（褶数 60、帽花 7cm）。")
add(rid="R20-011", branch="diannan", place="鹤庆县金墩乡甸南（化龙村口述）",
    part="part-04", pname="盘盘帽", sub="盘盘帽（月帽）",
    quote="“盘盘帽”，又被称为月帽，因平顶浑圆、形如满月得名，以黑色丝绒、锦绒或灯芯绒面料制作，平顶圆形，分为平顶和帽口两层连体，上层扁平，下层有60道褶，上下两层中间用篾环作衬，帽口边用两道黑辫子镶嵌，帽下层靠边沿处镶嵌一朵由珠玑或银丝扭拼而成的帽花……穿戴时帽花在左。",
    src="R20-S08", mat="黑色丝绒／锦绒／灯芯绒，篾环衬，珠玑／银丝帽花", col="黑色，帽花金／彩",
    wear="平顶套于盘起的发髻上，帽花在左",
    grade="B", indep="独立",
    note="省级传承人杨文焕口述（2022），与 R20-010 同一形制、不同作者：两文褶数（60）与帽花位置（左）一致，可互证；尺寸以 S07 为准。")
add(rid="R20-012", branch="diannan", place="鹤庆县金墩乡甸南",
    part="part-11", pname="长衣", sub="新娘长衣",
    quote="外穿的长衣面料一般用粉红、桃红、大红或黑色丝绸制作……长衣前襟下摆齐大腿中部，如同男子穿的长衫一样",
    src="R20-S07", mat="丝绸", col="粉红／桃红／大红／黑色", wear="外穿，前襟下摆齐大腿中部",
    grade="A", indep="独立",
    note="同文另记「长衣袖比衫衣袖短15厘米，袖口宽24厘米」，与袖套 22×25 配合形成层次；长衣三围数值本文未给，不补。")
add(rid="R20-013", branch="diannan", place="鹤庆县金墩乡甸南",
    part="part-12", pname="领褂", sub="新娘坎肩",
    quote="外穿佑衽立领坎肩，坎肩肩窝特别大，足有35厘米。……(坎肩的面料一般用红或黑色金绒制作)，上面有的绣金色花纹图案，纽扣是空心圆形用银制做而成。",
    src="R20-S07", mat="红或黑色金绒，银质空心圆扣", col="红色／黑色", wear="外穿，右衽立领，肩窝 35cm",
    grade="A", indep="独立", note="原文「佑衽」为「右衽」之误植，照录不改。")
add(rid="R20-014", branch="diannan", place="鹤庆县金墩乡甸南（化龙村口述）",
    part="part-12", pname="领褂", sub="坎肩（大镶滚）",
    quote="坎肩为大镶滚，由缎料、金绒、灯芯绒或毛呢缝作，有一条2厘米的刺绣立领，两端钉有纽扣，肩窝设计得很大，足有33厘米。",
    src="R20-S08", mat="缎料／金绒／灯芯绒／毛呢", col="黑、红、蓝（同文「坎肩除黑色外，还能选择红色或蓝色」）",
    wear="套在长衣外，2cm 立领，肩窝 33cm",
    grade="B", indep="独立",
    note="肩窝数值 S07 记 35cm、S08 记 33cm，两说不合并，并列保留（差 2cm 可能是量点不同）。")
add(rid="R20-015", branch="diannan", place="鹤庆县金墩乡甸南",
    part="part-18", pname="围腰", sub="新娘大围腰",
    quote="系黑色围腰，围腰长而大，全长72厘米，上口宽72厘米，下口宽96厘米，左右两侧各镶宽l4厘米直条绿色丝绸边",
    src="R20-S07", mat="绸面，绿色丝绸镶边", col="黑色，绿色镶边", wear="腰间系，自然展平",
    grade="A", indep="独立",
    note="原文两侧镶边宽度 S07 作 14cm、S09（论文）作 16cm，并列不合并。")
add(rid="R20-016", branch="diannan", place="鹤庆县金墩乡甸南",
    part="part-22", pname="飘带", sub="围腰带（飘带）",
    quote="围腰带长58厘米，宽3.5厘米，选用碎花面料制作，围腰在腰间系好后自然展平，围腰带不紧束。",
    src="R20-S07", mat="碎花面料", col="碎花（多色）", wear="系于腰间，不紧束",
    grade="A", indep="独立",
    note="本库甸南「飘带 58」的实测值与本文一致（v2 README §四-1）。")
add(rid="R20-017", branch="diannan", place="鹤庆县金墩乡甸南",
    part="part-24", pname="方巾", sub="围腰方巾",
    quote="然后在围腰的左上部系一块绣花方巾，方巾用粉红色丝绸料制作，边长43厘米，四周用长8－10厘米的翠绿绦须镶边，然后对角叠成三角形状，别在围腰左上部，起装饰作用。",
    src="R20-S07", mat="粉红丝绸，翠绿绦须", col="粉红，翠绿", wear="对角叠成三角，别在围腰左上部",
    grade="A", indep="独立",
    note="方巾与围腰是两个部件，须分开记：围腰是底，方巾是斜别在围腰左上角的装饰件，不可合成一行。")
add(rid="R20-018", branch="diannan", place="鹤庆县金墩乡甸南",
    part="part-25", pname="大裆裤", sub="新娘宽腰大裆裤",
    quote="新娘裤一般穿用黑色面料制作的宽腰大裆裤，待裤子穿好后，在裤腿的下口8－10厘米处用扎脚带将裤腿束紧。",
    src="R20-S07", mat="黑色面料，扎脚带", col="黑色", wear="宽腰大裆，裤腿下口 8–10cm 处扎紧",
    grade="A", indep="独立",
    note="「宽腰」与「扎脚带束裤腿」是同一部件的两处结构，均已原文给出；裤长本文未记，不补。")
add(rid="R20-019", branch="diannan", place="鹤庆县金墩乡甸南",
    part="part-30", pname="船头鞋", sub="船形绣花鞋",
    quote="鞋的面料用桃红色绸缎制作……鞋底一般用三层牛皮制作，鞋似“船”形，俗称“船形绣花鞋”。",
    src="R20-S07", mat="桃红绸缎鞋面，三层牛皮鞋底", col="桃红", wear="鞋似船形，后跟缀杏叶状鞋叶",
    grade="A", indep="独立",
    note="同文另记鞋面两侧绣花边、鞋叶上绣「如意」；鞋底「三层牛皮」是本库船头鞋里唯一给出层数的文本。")
add(rid="R20-020", branch="diannan", place="鹤庆县金墩乡甸南",
    part="part-33", pname="银三件", sub="针筒银链",
    quote="而针筒银链长40厘米，它是由l2条银链排列组合，在银链的中段有“石锁”状的饰物连接下部，银链下端缀有栩栩如生的十二生肖属相，针筒银链挂在胸的左前侧",
    src="R20-S07", mat="银（12 条银链）", col="银白", wear="挂在胸的左前侧",
    grade="A", indep="独立", note="银料出自鹤庆新华村，原文同段有交代。")
add(rid="R20-021", branch="diannan", place="鹤庆县金墩乡甸南（化龙村口述）",
    part="part-15", pname="袖套", sub="活袖套",
    quote="衣袖外再另加长22厘米，宽25厘米的袖套，上面依次有11道宽度不一的花边，用针线串在长衣袖口上，并使长衣袖口露出2厘米……袖套一般以蓝色缎子为底，上绣金色、粉色、桃红等颜色的纹样。",
    src="R20-S08", mat="蓝色缎子", col="蓝底，金／粉／桃红纹样",
    wear="套在长衣袖外，用针线串在袖口，露长衣袖口 2cm",
    grade="B", indep="独立",
    note="原文强调袖套可随身材调位再用针固定，是甸南少见的「可调结构」记载。")

# ---------------------------------------------------------------- 被拒条目
# 拒收类型固定取值：泛述无部件 / 部件不全 / 非当代 / 同源不独立 / 出处不可核
R = []
def rej(**kw):
    R.append(kw)

rej(rid="R20-J01", branch="zhoucheng", place="洱滨区（周城、喜洲、挖色）", part="part-11／part-12",
    quote="上身穿白色紧袖裳，外套红或蓝色右衽领褂，在领褂的纽扣上挂三须或五须银链",
    src="R20-S01", rtype="部件不全", missing="材质",
    why="部位（紧袖裳／右衽领褂）、颜色（白／红／蓝）、穿法（外套、右衽）都有，但全句无一个面料词；「裳」「领褂」是服类名，不是材质。按四要素口径不计。")
rej(rid="R20-J02", branch="zhoucheng", place="洱滨区（周城、喜洲、挖色）", part="part-18",
    quote="腰系绣花短围裙或系净白色底外镶一圈黑色边的素面短围腰",
    src="R20-S01", rtype="部件不全", missing="材质",
    why="部位、颜色（净白底＋黑边）、穿法（腰系）齐，唯缺材质。周城围腰一格因此仍补不上。")
rej(rid="R20-J03", branch="zhoucheng", place="洱滨区（周城、喜洲、挖色）", part="part-25",
    quote="下穿白色或蓝色滚边长裤，裤腿边镶宽窄花边，花边上面绣各类花卉图案",
    src="R20-S01", rtype="部件不全", missing="材质",
    why="颜色与工艺齐，面料缺；「花边」是装饰件不是裤料。")
rej(rid="R20-J04", branch="zhoucheng", place="洱滨区（周城、喜洲、挖色）", part="part-29",
    quote="脚穿绣花尖鞋，又名“白姐鞋”（“柏姐鞋”），鞋面为红、粉、绿、黑等色，绣有艳丽的花纹",
    src="R20-S01", rtype="部件不全", missing="材质",
    why="鞋面颜色列了四种，材质只到「鞋面」这一部位名，未写布／缎／皮。")
rej(rid="R20-J05", branch="zhoucheng", place="大理市喜洲镇周城村", part="part-01",
    quote="老妈妈们则用扎染布的包头帕将头发包起，衣着的颜色以黑色和深蓝色为主",
    src="R20-S05", rtype="部件不全", missing="颜色",
    why="材质（扎染布）与穿法（将头发包起）都在，但颜色一句写的是「衣着」，不是包头帕；不得由「扎染」推成蓝白。")
rej(rid="R20-J06", branch="zhoucheng", place="大理市喜洲镇周城村", part="part-11",
    quote="类似旗袍的大红长袍在进婆家之前要被扯去前衣襟的下半块，以示此后将为人妻为人母。",
    src="R20-S05", rtype="部件不全", missing="材质",
    why="颜色（大红）与穿法（进婆家前扯去前襟下半块）极具体，但无面料；「类似旗袍」是款式类比不是材质。")
rej(rid="R20-J07", branch="zhoucheng", place="大理市喜洲镇周城村", part="part-30",
    quote="脚上穿着形似小驳船的“分头鞋”，古朴庄重。",
    src="R20-S05", rtype="部件不全", missing="材质、颜色",
    why="只有形制比喻（形似小驳船）与鞋名，材质与颜色皆无。")
rej(rid="R20-J08", branch="zhoucheng", place="周城（展签题名）", part="part-11",
    quote="身着两件长至膝盖外红内绿长衣，长衣的下摆及袖口由多层滚边和绣花图案组成",
    src="R20-S06", rtype="部件不全", missing="材质",
    why="层次（两件、外红内绿）与工艺（多层滚边＋绣花）齐，面料缺。")
rej(rid="R20-J09", branch="zhoucheng", place="周城（展签题名）", part="part-25",
    quote="下身穿绿色直筒长裤，膝盖下绣有两圈绣花图案和喜鹊图，裤脚边绣花",
    src="R20-S06", rtype="部件不全", missing="材质",
    why="颜色、版型、刺绣位置都在，唯独没有面料；不能把「直筒」当材质。")
rej(rid="R20-J10", branch="zhoucheng", place="周城（展签题名）", part="part-29",
    quote="脚穿绣花鞋",
    src="R20-S06", rtype="部件不全", missing="材质、颜色",
    why="四要素只中「部位」一条，属展签最短句。")
rej(rid="R20-J11", branch="xizhou", place="周城、喜洲一带", part="part-22／part-01",
    quote="周城、喜洲一带白族喜以扎染飘带、头巾和挂包作装饰。",
    src="R20-S02", rtype="部件不全", missing="颜色、穿法",
    why="这是省级非遗名录里唯一点名喜洲的一句：部位（飘带／头巾／挂包）与工艺材质（扎染）在，但无颜色、无佩戴动作；「作装饰」太泛，不构成穿法。")
rej(rid="R20-J12", branch="xizhou", place="周城、喜洲一带", part="part-22／part-01",
    quote="周城、喜洲一带白族还以扎染飘带、头巾和挂包作装饰。",
    src="R20-S03", rtype="同源不独立", missing="颜色、穿法",
    why="与 R20-J11 同一段原文的转载（古建中国转录州非遗萃编），既同一处缺项，也不构成第二份独立证据。")
rej(rid="R20-J13", branch="xizhou", place="喜洲镇（征自 1980 年代）", part="part-01／part-12／part-11",
    quote="头帕为扎染布和挑花布叠成，共10层，边坠白线绳流苏，为青年女装。……坎肩为鲜红色条绒地圆领右衽，下摆以五彩线绣缠枝花卉。……上衣映丹蓝，圆领，对襟，元纽，前襟短后襟长。",
    src="R20-S13", rtype="非当代", missing="—",
    why="这是本轮最接近喜洲「日常装」的一条逐部件文本（部位＋材质条绒／扎染布／挑花布＋颜色映丹蓝／鲜红＋穿法叠 10 层），但著录写明「20 世纪 80 年代大理市喜洲镇征集」，成衣年代在 20 世纪中叶，不满足「2000 年后」。按 01-evidence「不得把 1980 年代描述当作当代」拒收；同时出处为商业转载，未能核到原馆著录号。")
rej(rid="R20-J14", branch="zhoucheng", place="周城（征自 1980 年代）", part="part-08",
    quote="帽以铁丝网成塔形帽胎，内衬布，帽面满饰五彩缤纷的花和料珠为饰。额前嵌钉一组亮珠串呈帘形饰，两侧垂白色珠串于耳部。",
    src="R20-S13", rtype="非当代", missing="—",
    why="周城新娘冠唯一给出「塔形帽胎／铁丝网／料珠／额前珠帘」结构的一条，但同样标「20 世纪 80 年代……周城征集」，属 20 世纪中叶成衣，不作当代依据。")
rej(rid="R20-J15", branch="heqing", place="鹤庆甸北", part="part-10／part-11／part-12",
    quote="甸北青年女子的衣服色彩比较艳丽，由衬衣、长衣和领褂构成。衬衣颜色多为白色，衣领是鸡冠状的大披领，穿在长衣里面；而长衣则前短后长，颜色多为蓝色；领褂是最外层，一般有红色、藏青色。",
    src="R20-S09", rtype="部件不全", missing="材质",
    why="层次关系（衬衣在长衣里、领褂最外层）与颜色都写得很好，但三件衣服一个面料词也没有；缺材质即不计。")
rej(rid="R20-J16", branch="heqing", place="鹤庆甸北", part="part-28",
    quote="为了劳作，人们便用绑腿布把小腿部分绑起。",
    src="R20-S09", rtype="部件不全", missing="颜色",
    why="部位（小腿）、材质（绑腿布）、穿法（绑起）齐，唯无颜色。")
rej(rid="R20-J17", branch="heqing", place="鹤庆甸北", part="part-02",
    quote="新娘的头巾由两块蓝色为底，白色的狗牙状镶边组成",
    src="R20-S09", rtype="部件不全", missing="材质、穿法",
    why="颜色与构成（两块、蓝底白狗牙边）具体，但未写布料，也未写戴法；与已婚黑巾的「一层层盘绕」不同，不能套用。")
rej(rid="R20-J18", branch="heqing", place="鹤庆甸北", part="part-03",
    quote="随着生活节奏变快，方便易戴的圆帽慢慢普及",
    src="R20-S11", rtype="泛述无部件", missing="材质、颜色、穿法",
    why="只交代「圆帽取代头巾」这一变迁，帽子的材质、颜色、戴法一概未写。")
rej(rid="R20-J19", branch="diannan", place="鹤庆甸南", part="part-10",
    quote="衬衣款式与一般白族服饰相似。唯袖口处较有特色，用五色花边叠接而成；",
    src="R20-S08", rtype="部件不全", missing="材质、穿法",
    why="「款式与一般白族服饰相似」本身就是泛述；只有袖口花边一处具体。")
rej(rid="R20-J20", branch="diannan", place="鹤庆甸南", part="part-12",
    quote="坎肩则大多为藏青色，在坎肩的右侧缝有一道黑色的镶边，扣子在右肩头这有一对，在右腰部位有一颗，坎肩就是被这三个扣子固定",
    src="R20-S09", rtype="部件不全", missing="材质",
    why="三粒扣的固定位置（右肩头一对、右腰一颗）是全库少见的可核结构，但只写颜色与镶边，不写面料。")
rej(rid="R20-J21", branch="diannan", place="鹤庆甸南", part="part-18",
    quote="而围腰是一块上窄下宽的扇形，主要由蓝色和藏青色构成，飘带是碎花，与甸北的最大区别在于飘带是往前系的。",
    src="R20-S09", rtype="部件不全", missing="材质",
    why="「飘带往前系」是与甸北的关键差异，可核；但围腰与飘带的材质都缺，「碎花」是花色不是面料。")
rej(rid="R20-J22", branch="diannan", place="鹤庆甸南坝沙河南", part="part-03",
    quote="甸南坝沙河南妇女戴“千褶百皱荷包形黑色大圆帽”，象征头顶日月。",
    src="R20-S10", rtype="部件不全", missing="材质",
    why="形制（千褶百皱荷包形）、颜色（黑）与戴法（戴）都在，但未写面料，且「坝沙河」非金墩甸南五村，地点另有歧义。")
rej(rid="R20-J23", branch="zhoucheng", place="周城街巷", part="—",
    quote="她们身着白族传统服饰，并非为了节庆或表演，只是日复一日的寻常打扮。发髻整齐，围腰、头饰、绣花鞋，每一样都妥帖而端庄",
    src="R20-S12", rtype="泛述无部件", missing="材质、颜色、穿法",
    why="典型「整段泛述」：只列部件名（围腰／头饰／绣花鞋）＋形容（妥帖端庄），没有任何可写成形制的具体项。这是本轮最该被拒的一类。")
rej(rid="R20-J24", branch="zhoucheng／xizhou", place="大理市郊", part="—",
    quote="金花的穿戴则沿袭得比较完整。基本款式由包头、小领或无领搭襟旁扣内衣、领褂、有飘带的围腰、直筒吊裆裤、绣花布鞋组成",
    src="R20-S01", rtype="泛述无部件", missing="材质、颜色、穿法",
    why="类名清单式泛述：七个部件名排开，无一条给材质／颜色／穿法。本库 v2 已记过同类问题（给类名清单擅自加形制修饰语），此处不再从这类句子取部件描述。")

# ---------------------------------------------------------------- 判据
def flags(row):
    return dict(has_part=bool(row.get("part") and row["part"] != "—"),
                has_mat=bool(row.get("mat")), has_col=bool(row.get("col")),
                has_wear=bool(row.get("wear")))

BRANCHES = [
    ("zhoucheng", "周城（大理）"),
    ("xizhou", "喜洲（大理）"),
    ("heqing", "鹤庆（松桂六合，含甸北）"),
    ("diannan", "甸南（剑川／鹤庆交界）"),
]

def check():
    errs = []
    ids = [r["rid"] for r in P] + [r["rid"] for r in R]
    if len(ids) != len(set(ids)):
        errs.append("rid 重复")
    for row in P:
        f = flags(row)
        if not all(f.values()):
            errs.append(f"{row['rid']} 合格行四要素不全: {f}")
        if row["src"] not in SRC:
            errs.append(f"{row['rid']} 引用未知来源 {row['src']}")
        if not row.get("quote"):
            errs.append(f"{row['rid']} 缺原文")
    for row in R:
        f = flags(row)
        if all(f.values()) and row["rtype"] in ("部件不全",):
            errs.append(f"{row['rid']} 标为部件不全但四要素已齐")
        if row["rtype"] not in ("泛述无部件", "部件不全", "非当代", "同源不独立", "出处不可核"):
            errs.append(f"{row['rid']} 拒收类型不在枚举内: {row['rtype']}")
    # 严格：strict / publishable 一律 0
    for row in P:
        if row.get("strict") or row.get("publishable"):
            errs.append(f"{row['rid']} strict/publishable 必须为 0")
    return errs

# ---------------------------------------------------------------- 输出
COLS = ["rid", "branch_id", "branch_cn", "place_raw", "part_id", "part_name", "item_sub",
        "quote", "src_id", "src_title", "src_org", "src_url", "src_type", "year",
        "author_org", "is_contemporary", "is_per_part",
        "has_part", "has_material", "has_color", "has_wear",
        "material_words", "color_words", "wear_words",
        "evidence_grade", "strict", "publishable", "license", "independence", "note"]
BNAME = dict(BRANCHES)

def write_parts():
    path = os.path.join(HERE, "contemporary-parts.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLS)
        for r in P:
            s = SRC[r["src"]]
            f4 = flags(r)
            w.writerow([r["rid"], r["branch"], BNAME[r["branch"]], r["place"], r["part"], r["pname"],
                        r.get("sub", ""), r["quote"], r["src"], s["title"], s["org"], s["url"],
                        s["stype"], s["year"], s["org"], "是", "是",
                        "是" if f4["has_part"] else "否", "是" if f4["has_mat"] else "否",
                        "是" if f4["has_col"] else "否", "是" if f4["has_wear"] else "否",
                        r["mat"], r["col"], r["wear"], r["grade"], 0, 0,
                        "reference-only（仅核形制，不随书分发）", r["indep"], r["note"]])
    return path

RJ_COLS = ["rid", "branch_id", "branch_cn", "place_raw", "part_id", "quote", "src_id",
           "src_title", "src_url", "year", "reject_type", "missing_element", "why_not", "evidence_grade"]

def write_rejects():
    path = os.path.join(HERE, "rejects.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(RJ_COLS)
        for r in R:
            s = SRC[r["src"]]
            b = r["branch"].split("／")[0]
            w.writerow([r["rid"], r["branch"], BNAME.get(b, r["branch"]), r["place"], r["part"],
                        r["quote"], r["src"], s["title"], s["url"], s["year"],
                        r["rtype"], r["missing"], r["why"], s["grade"]])
    return path

def write_sources():
    path = os.path.join(HERE, "sources.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["sid", "title", "org", "url", "type", "year", "evidence_grade",
                    "accessed", "strict", "publishable", "license", "note"])
        for s in SOURCES:
            w.writerow([s["sid"], s["title"], s["org"], s["url"], s["stype"], s["year"],
                        s["grade"], s["accessed"], 0, 0,
                        "reference-only（仅核形制，不随书分发）", s["note"]])
    return path

BY_COLS = ["branch_id", "branch_cn", "rows_4of4", "rows_shared_same_source", "parts_covered",
           "parts_still_missing", "c3_before", "c3_after", "c3_scope_note", "gap_note"]

BY = {
    "zhoucheng": dict(rows=4, shared=0,
        covered="part-01 头帕（扎染头巾、风花雪月包头）、part-08 新娘冠（高顶花帽／绒球花冠）",
        still="part-18 围腰、part-21 腰带、part-25 大裆裤、part-29／30 鞋、part-33 银三件（日常装全线）",
        before="否（v2：本支无当代逐部件文本）",
        after="部分成立：仅「头帕／新娘冠」两格可打勾",
        scope="头帕与新娘冠两格合计 4 条四要素齐全，其中头帕一条（R20-001）原文点名周城村。但日常装的围腰、腰带、裤、鞋四格全部卡在「缺材质」——州级与市级文本写颜色、写穿法、写工艺，就是不写面料。故判据③不能对整支打勾。",
        gap="围腰／腰带／裤／鞋四格的当代文本仍无面料词；须待带尺实量或传承人口述补面料。"),
    "xizhou": dict(rows=0, shared=1,
        covered="（无独立条）",
        still="part-01 头帕、part-11 长衣、part-12 领褂、part-18 围腰、part-25 大裆裤、part-29 鞋",
        before="否（v2：本支无当代逐部件文本）",
        after="否",
        scope="喜洲没有一条独立合格文本。唯一同时点名喜洲的当代逐部件句是州级片区文本（R20-002），与周城共用同一句，按 01-evidence 独立性只计一份，不能算喜洲独有。省级非遗名录里点名喜洲的那句（J11）只写「扎染飘带、头巾和挂包作装饰」，颜色与穿法皆缺。",
        gap="喜洲日常装／赶街装：既无独立逐部件文本，也无面料词。这是三支里最实的一处缺口，不建议用周城文本顶替。"),
    "heqing": dict(rows=5, shared=0,
        covered="part-02 扇面包头（甸北方巾、蓝天白云头巾）、part-01 头帕（已婚黑巾、劳作白头巾、松桂尖尖头）",
        still="part-10 衬衣、part-11 长衣、part-12 领褂、part-18 围腰、part-25 大裆裤、part-28 绑腿、part-29 鞋",
        before="否（v2：本支无当代逐部件文本）",
        after="是：头饰格可打勾（头巾／包头 5 条）",
        scope="甸北头巾四条（R20-005/006/007/008）＋松桂黑布包头一条（R20-009），部位、材质、颜色、穿法四要素齐，且三条给出可核算术（1尺2寸见方／3丈6尺／365圈／24纵子／2丈4尺）。日常上衣「衬衣—长衣—领褂」三层的层次写得很清，但三件都没写面料（J15），故只有头饰格成立。",
        gap="上衣三件套缺面料词；绑腿缺颜色；甸北圆帽只有「取代头巾」的变迁叙述，无逐部件描述。"),
    "diannan": dict(rows=12, shared=0,
        covered="part-04 盘盘帽、part-11 长衣、part-12 领褂、part-15 袖套、part-18 围腰、part-22 飘带、part-24 方巾、part-25 大裆裤、part-30 船头鞋、part-33 银三件",
        still="part-10 衬衣（只有袖口具体）、part-01 头帕、part-02 扇面包头、part-28 绑腿",
        before="是（v2：E-L001 已握）",
        after="是（本轮为增补，状态不变）",
        scope="甸南是本轮文本最厚的一支：县级政府页（R20-S07）＋省级传承人口述（R20-S08）两源互证，10 个部件四要素齐全，帽褶 60、帽花 7cm、围腰 72/72/96、飘带 58×3.5、方巾 43、银链 40cm、肩窝 33/35cm 等数值全部带原文。注意：甸南属 diannan 支系，不属于鹤庆(heqing) 支系，故这 12 条不改变鹤庆支的判据③。",
        gap="衬衣只有袖口一处具体；肩窝 33 与 35 两说并列未合；两侧镶边 14 与 16cm 两说并列未合。"),
}

def write_by():
    path = os.path.join(HERE, "by-branch.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(BY_COLS)
        for bid, bcn in BRANCHES:
            d = BY[bid]
            n = sum(1 for r in P if r["branch"] == bid)
            assert n == d["rows"], (bid, n, d["rows"])
            w.writerow([bid, bcn, n, d["shared"], d["covered"], d["still"],
                        d["before"], d["after"], d["scope"], d["gap"]])
    return path

# ---------------------------------------------------------------- 报告
def write_html():
    os.makedirs(BUILD, exist_ok=True)
    path = os.path.join(BUILD, "report.html")
    e = html.escape
    total = len(P)
    per = {bid: sum(1 for r in P if r["branch"] == bid) for bid, _ in BRANCHES}
    rows = []
    for r in P:
        rows.append(
            f'<tr class="prow" data-branch="{r["branch"]}">'
            f'<td>{e(r["rid"])}</td><td>{e(BNAME[r["branch"]])}</td>'
            f'<td>{e(r["pname"])}<br><span class="sub">{e(r.get("sub",""))}</span></td>'
            f'<td class="q">{e(r["quote"])}</td>'
            f'<td>{e(r["mat"])}</td><td>{e(r["col"])}</td><td>{e(r["wear"])}</td>'
            f'<td>{e(r["grade"])}</td><td>{e(r["src"])}</td></tr>')
    rjs = []
    for r in R:
        rjs.append(
            f'<tr class="jrow"><td>{e(r["rid"])}</td><td>{e(BNAME.get(r["branch"].split("／")[0], r["branch"]))}</td>'
            f'<td class="q">{e(r["quote"])}</td><td>{e(r["rtype"])}</td>'
            f'<td>{e(r["missing"])}</td><td>{e(r["why"])}</td></tr>')
    bys = []
    for bid, bcn in BRANCHES:
        d = BY[bid]
        bys.append(f'<tr><td>{e(bcn)}</td><td>{per[bid]}</td><td>{e(d["before"])}</td>'
                   f'<td>{e(d["after"])}</td><td>{e(d["scope"])}</td></tr>')
    doc = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 当代逐部件文本 · {total} 条合格 / {len(R)} 条被拒</title>
<style>
:root{{--ink:#1b1b1f;--mut:#5c5c66;--line:#d8d5cc;--bg:#faf8f3;--acc:#8a3b2e}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.65 -apple-system,"Songti SC","Noto Serif SC",serif}}
header{{padding:28px 20px 18px;border-bottom:2px solid var(--ink)}}
h1{{margin:0 0 8px;font-size:23px;letter-spacing:.5px}}
.lede{{color:var(--mut);font-size:13.5px;max-width:56em}}
.stats{{display:flex;flex-wrap:wrap;gap:10px;padding:16px 20px}}
.stat{{background:#fff;border:1px solid var(--line);padding:10px 14px;min-width:118px}}
.stat b{{display:block;font-size:22px}}
.stat span{{color:var(--mut);font-size:12px}}
section{{padding:6px 20px 26px}}
h2{{font-size:17px;border-left:4px solid var(--acc);padding-left:9px;margin:26px 0 10px}}
h3{{font-size:14.5px;margin:18px 0 6px}}
.tablewrap{{overflow-x:auto;border:1px solid var(--line);background:#fff}}
table{{border-collapse:collapse;width:100%;font-size:12.5px;font-family:-apple-system,"PingFang SC",sans-serif}}
th,td{{border-bottom:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}}
th{{background:#f2efe7;position:sticky;top:0;font-weight:600}}
td.q{{min-width:22em}}
.sub{{color:var(--mut);font-size:11px}}
.note{{color:var(--mut);font-size:12.5px;max-width:60em}}
footer{{padding:16px 20px 40px;color:var(--mut);font-size:12px;border-top:1px solid var(--line)}}
@media (max-width:520px){{
  body{{font-size:14px}} h1{{font-size:19px}} header,section,.stats{{padding-left:12px;padding-right:12px}}
  /* 表格在窄屏横向滚动（与 v2 同口径：允许在 .tablewrap 内部滚，不许撑破文档） */
  table{{min-width:660px;font-size:11.5px}}
  td.q{{min-width:18em}}
}}
</style></head><body>
<header><h1>R20 · 当代逐部件文本（周城／喜洲／鹤庆）</h1>
<p class="lede">判据③「同代原文依据」收紧为四要素：部位＋材质＋颜色＋穿法。四中四条才算，缺一条进 rejects。strict 与 publishable 一律 0，只用 evidence_grade。不推送、不联系机构、不登录、不绕墙。</p></header>
<div class="stats">
<div class="stat"><b>{total}</b><span>合格条数</span></div>
<div class="stat"><b>{len(R)}</b><span>被拒条数</span></div>
<div class="stat"><b>{per['zhoucheng']}</b><span>周城</span></div>
<div class="stat"><b>{per['xizhou']}</b><span>喜洲</span></div>
<div class="stat"><b>{per['heqing']}</b><span>鹤庆</span></div>
<div class="stat"><b>{per['diannan']}</b><span>甸南（增补）</span></div>
</div>
<section>
<h2>一 · 支系汇总与判据③</h2>
<div class="tablewrap"><table>
<thead><tr><th>支系</th><th>合格条</th><th>本轮前</th><th>本轮后</th><th>说明</th></tr></thead>
<tbody>{''.join(bys)}</tbody></table></div>
<h2>二 · 合格条目（{total}）</h2>
<div class="tablewrap"><table>
<thead><tr><th>rid</th><th>支系</th><th>部件</th><th>原文（节录）</th><th>材质</th><th>颜色</th><th>穿法</th><th>级</th><th>源</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<h2>三 · 被拒条目（{len(R)}）</h2>
<p class="note">拒收不是为了删，是为了把「为什么不算」写死：缺的是材质、颜色还是穿法，一眼可查。</p>
<div class="tablewrap"><table>
<thead><tr><th>rid</th><th>支系</th><th>原文（节录）</th><th>拒收类型</th><th>缺什么</th><th>为什么不算</th></tr></thead>
<tbody>{''.join(rjs)}</tbody></table></div>
</section>
<footer>atlas-texts-r20-contemporary-parts · 生成于 build_r20.py · 本页无外链、无图片，断网可用</footer>
</body></html>
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)
    return path

# ---------------------------------------------------------------- main
def main():
    errs = check()
    if errs:
        print("断言失败：")
        for x in errs:
            print(" -", x)
        sys.exit(2)
    if "--check" in sys.argv:
        print(f"OK 合格 {len(P)} 条 / 被拒 {len(R)} 条；四要素断言全过。")
        return
    p1 = write_parts(); p2 = write_rejects(); p3 = write_sources(); p4 = write_by(); p5 = write_html()
    for p in (p1, p2, p3, p4, p5):
        print("wrote", os.path.relpath(p, WS))
    print(f"合格 {len(P)} 条 / 被拒 {len(R)} 条")


if __name__ == "__main__":
    main()
