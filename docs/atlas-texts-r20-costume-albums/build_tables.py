#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 服饰图录系统提取：albums / entries / by-part-ranges / fuzzy / provenance / upgrade-candidates。

口径
----
* 只计净新；strict 与 publishable 一律 0；只用 evidence_grade（A/B/C/D）。
* 逐字抄尺寸，原文写法与单位照抄；凡原文用「约为／约／足有／左右」的，fuzzy=是 并单列进 fuzzy.csv。
* 条目若为转引馆藏品卡（体例含征集年代/地点、馆名），记为转引，不算新独立源，并写祖本。
* 数字来自推文图版（规格尺寸表图片）的，标 read_from="图版读数"，须核原书。

运行：python3 build_tables.py [--check]
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TODAY = "2026-12-26"

# --------------------------------------------------------------------------
# 1. 图录／图册／标准／在线馆藏台账
# --------------------------------------------------------------------------
ALBUMS = [
    dict(album_id="ALB-01", short="滇之锦绣",
         title="滇之锦绣：云南特有少数民族服饰考析",
         author_org="云南省标准化研究院 编著",
         publisher="中国标准出版社", year="2017",
         kind="图录（标准配套）",
         access="部分可读（公开书介摘录）",
         access_note="北京服装学院图书馆「基金资助图书 NO.4」推文，2026-04-14 经搜狐转载；白族部分仅「内容摘录」一节，非全书",
         bai_entries=7, entries_with_size=5,
         url="https://www.sohu.com/a/1009172116_121106842",
         grade="B",
         note="白族章依 DB53/T 776.1《白族服饰 第1部分：洱海区域》编写，支系层级只到「洱海区域」，不落县村"),
    dict(album_id="ALB-02", short="DB53/T 776.1",
         title="白族服饰 第1部分：洱海区域（DB53/T 776.1-2016）",
         author_org="云南省质量技术监督局 批准发布",
         publisher="云南省地方标准", year="2016",
         kind="地方标准",
         access="题录可读，正文不可读",
         access_note="全国标准信息公共服务平台有题录（备案号 52118-2017，发布 2016-09-10，实施 2016-12-01）；「查看文本」进入 /portal/online/ 后返回空框架页，无正文、无 PDF",
         bai_entries=0, entries_with_size=0,
         url="https://dbba.sacinfo.org.cn/stdDetail/46458bb96b49f182a49d57579b841406",
         grade="A",
         note="仅题录可读；与 ALB-01 同一项目、同一批实物：拿到全文也不能与 ALB-01 互证"),
    dict(album_id="ALB-03", short="白族服饰图案",
         title="白族服饰图案",
         author_org="云南省民族研究所 编；杨均、李和林、白庆芳 收集整理",
         publisher="四川美术出版社", year="1986.1",
         kind="图案集（画册）",
         access="仅书目，需借阅",
         access_note="中国艺术研究院艺术与文献馆馆藏页、知识贝壳词条均只有著录（50 余幅彩绘图案，围腰/头巾/鞋帽各部），无内页、无尺寸",
         bai_entries=0, entries_with_size=0,
         url="https://lib.zgysyjy.org.cn/book/detail/316699.html",
         grade="D",
         note="图案集以纹样为主，原书即使到手也大概率不给成品尺寸"),
    dict(album_id="ALB-04", short="大理白族服饰",
         title="大理白族服饰",
         author_org="大理市非物质文化遗产保护管理所 编（周丽斌、杨建华 主编）",
         publisher="云南美术出版社", year="2016／2017",
         kind="图录（地方）",
         access="仅书目，需购买",
         access_note="豆瓣条目 ISBN 978-7-5489-2529-3、定价 100 元；两家高校 OPAC 可证书目（88 页、彩图、26cm）。正文与图版无公开可读页，按规则不买",
         bai_entries=0, entries_with_size=0,
         url="https://book.douban.com/isbn/978-7-5489-2529-3/",
         grade="D",
         note="出版年两处不一致（2016 与 2017-3），未核印本"),
    dict(album_id="ALB-05", short="中国民族服饰全集",
         title="中国民族服饰全集",
         author_org="未核定（同名异书）",
         publisher="未核定（见注）", year="未核定",
         kind="图录（多卷）",
         access="未见公开可读正文",
         access_note="检索到至少三个不同出版主体使用该题名：广东人民出版社（2006 年前后版权输出报道）、四川美术出版社《中国民族服饰全集（第一辑）》（2023 年度出版资助项目）、邓启耀参与的中国民族服饰全集丛书。未能定位到白族卷正文或任何尺寸页",
         bai_entries=0, entries_with_size=0,
         url="https://www.scxhcf.cn/tongzhigonggao/202312/196.html",
         grade="D",
         note="同名异书是书目陷阱：未定本之前不得引用"),
    dict(album_id="ALB-06", short="云南少数民族服饰",
         title="云南少数民族服饰（题名待定本）",
         author_org="未核定",
         publisher="未核定", year="未核定",
         kind="图录",
         access="未见公开可读正文",
         access_note="多轮检索只回到同一批二手转录页（丽人服装网、州政府页），未获该书正文、图版或尺寸页",
         bai_entries=0, entries_with_size=0,
         url="",
         grade="D",
         note="与 ALB-06 同名相近的还有《云南少数民族服饰艺术》（邓启耀，1994 画册），未证为同一书"),
    dict(album_id="ALB-07", short="云民博在线藏品",
         title="云南民族博物馆 在线藏品（馆藏著录）",
         author_org="云南民族博物馆",
         publisher="ynnmuseum.cn", year="在线，抓取于 2026-12-26",
         kind="馆藏品卡（不是图录，是图录转引的祖本层）",
         access="可读（全站 209 条）",
         access_note="七个藏品栏目逐页抓取 209 条；其中白族 11 条，服饰类仅 2 条，且两条都不给尺寸",
         bai_entries=2, entries_with_size=0,
         url="https://www.ynnmuseum.cn/collection-1/show-43.html",
         grade="A",
         note="含尺寸的白族件只有背扇底样（纸样）、扎染布、瓦猫、甲马等非服装件"),
    dict(album_id="ALB-08", short="大理州博鉴赏",
         title="大理白族自治州博物馆「鉴赏」在线藏品",
         author_org="大理白族自治州博物馆",
         publisher="dlzbwg.cn", year="在线，抓取于 2026-12-26",
         kind="馆藏品卡",
         access="可读（八个门类 259 条）",
         access_note="getAppreciationList.go 逐门类抓取 259 条；白族服饰 0 条（栏目以陶、瓷、青铜、佛教文物、石器、近代文物、杂项为主）",
         bai_entries=0, entries_with_size=0,
         url="https://www.dlzbwg.cn/appreciation.go",
         grade="D",
         note="该馆白族服饰 60 余件（套）见于巡展报道，但线上不著录、不给尺寸"),
    dict(album_id="ALB-09", short="省博展签",
         title="《蝴蝶泉边好梳妆——白族服饰精品展》展签文本（报道转录）",
         author_org="云南省博物馆（2020-06-13 至 08-16）",
         publisher="人民网云南／昆明信息港／央广网 等报道转录", year="2020",
         kind="展签（展览说明）",
         access="可读（报道转录）",
         access_note="六套服饰逐套给「部件构成」（剑川金华新娘服、洱源腊坪新娘服、宾川新娘服、大理坝区金花服、海东老年赶会服、上关鱼尾帽金花服），全篇无一处给尺寸；未见配套图录出版信息",
         bai_entries=6, entries_with_size=0,
         url="http://wl.km.gov.cn/c/2020-06-09/3572659.shtml",
         grade="B",
         note="展签体例是「穿什么」而非「多大」，对本轮 8 个部件补不了值"),
    dict(album_id="ALB-10", short="丽人服装网著录",
         title="白族女装分类（含 4 件藏品著录）",
         author_org="丽人服装网（未署名）",
         publisher="ef43.com.cn", year="2016-04-12",
         kind="藏品著录转录页（非图录）",
         access="首次可读，复访 504",
         access_note="2026-12-26 检索摘要可见全文四件著录；直接复访 http://m.ef43.com.cn/data/2016-04-12/220254.html 返回 504 Gateway Time-out，未能二次逐字核对",
         bai_entries=4, entries_with_size=4,
         url="http://m.ef43.com.cn/data/2016-04-12/220254.html",
         grade="C",
         note="体例为馆藏品卡（含「20 世纪 50 年代…征集」），但未标馆名与藏品号 → 一律按转引处理"),
]

# --------------------------------------------------------------------------
# 2. 逐条条目
# --------------------------------------------------------------------------
ENTRIES = [
    # ---- ALB-01 滇之锦绣（公开摘录） ----
    dict(eid="E01", album="ALB-01", branch_scope="洱海区域（州域，未落县村）", county="—", village="—",
         item="白族头帕（长方形布＋内衬较厚软布）", part="头帕宽",
         size_verbatim="大小约为20 cm×50 cm", unit="cm",
         value_norm="20×50", fuzzy="是", fuzzy_word="约为",
         period="20 世纪中期普遍流行款式（书的方法说明）",
         holder="民间收藏者／非遗传承人实物（未标人名）",
         plate_no="白族·头帕图（无编号）",
         trans="否", urtext="项目组田野收集实物（书内自述：实物全部来自非遗传承人与民间收藏者）",
         read_from="正文", note="已在账（D013／IC05，FAM-S25）；本轮补记其模糊词与支系口径"),
    dict(eid="E02", album="ALB-01", branch_scope="洱海区域（州域，未落县村）", county="—", village="—",
         item="女装领褂 衣长", part="上衣衣长",
         size_verbatim="衣长 L　净尺寸 65　成品尺寸 65", unit="cm",
         value_norm="65", fuzzy="否", fuzzy_word="",
         period="20 世纪中期", holder="项目组收集实物（未标）",
         plate_no="女装领褂结构图·规格尺寸表（号型 160/84A）",
         trans="否", urtext="项目组田野收集实物＋国家标准号型",
         read_from="图版读数", note="版型规格，不是单件实测；图上数值按图读取，须核原书印刷"),
    dict(eid="E03", album="ALB-01", branch_scope="洱海区域（州域，未落县村）", county="—", village="—",
         item="女装领褂 肩宽", part="上衣（版型规格）",
         size_verbatim="肩宽 S　净尺寸 16　成品尺寸 16", unit="cm",
         value_norm="16", fuzzy="否", fuzzy_word="",
         period="20 世纪中期", holder="项目组收集实物（未标）",
         plate_no="同上规格表", trans="否", urtext="同上", read_from="图版读数",
         note="半肩宽口径，未说明；不可与通袖长混用"),
    dict(eid="E04", album="ALB-01", branch_scope="洱海区域（州域，未落县村）", county="—", village="—",
         item="女装领褂 领围", part="上衣（版型规格）",
         size_verbatim="领围 N　净尺寸 34　放松量 2　成品尺寸 36", unit="cm",
         value_norm="34／36", fuzzy="否", fuzzy_word="",
         period="20 世纪中期", holder="项目组收集实物（未标）",
         plate_no="同上规格表", trans="否", urtext="同上", read_from="图版读数", note=""),
    dict(eid="E05", album="ALB-01", branch_scope="洱海区域（州域，未落县村）", county="—", village="—",
         item="女装领褂 胸围", part="上衣（版型规格）",
         size_verbatim="胸围 B　净尺寸 84　放松量 16　成品尺寸 100", unit="cm",
         value_norm="84／100", fuzzy="否", fuzzy_word="",
         period="20 世纪中期", holder="项目组收集实物（未标）",
         plate_no="同上规格表", trans="否", urtext="同上", read_from="图版读数", note=""),
    dict(eid="E06", album="ALB-01", branch_scope="洱海区域（州域，未落县村）", county="—", village="—",
         item="白族女士鞋（船头鞋、圆口鞋）", part="鞋通长",
         size_verbatim="（原文只写「平底…鞋面有刺绣图案…后跟处缝布鞋拔」，无任何数值）", unit="—",
         value_norm="", fuzzy="否", fuzzy_word="",
         period="20 世纪中期", holder="项目组收集实物（未标）",
         plate_no="白族绣花鞋图（两双，无编号）", trans="否", urtext="同上",
         read_from="正文", note="有部件无尺寸"),
    dict(eid="E07", album="ALB-01", branch_scope="洱海区域（州域，未落县村）", county="—", village="—",
         item="女装领褂前片／后片结构图", part="摆宽",
         size_verbatim="（结构图为裁片线稿，除规格表外未给摆宽、下摆弧长数值）", unit="—",
         value_norm="", fuzzy="否", fuzzy_word="",
         period="20 世纪中期", holder="—", plate_no="女装领褂结构图",
         trans="否", urtext="同上", read_from="图版", note="有部件无尺寸；摆宽仍缺"),
    # ---- ALB-09 省博展签 ----
    dict(eid="E08", album="ALB-09", branch_scope="剑川·金华", county="剑川县", village="金华（县城）",
         item="新娘服整套", part="整套", size_verbatim="（展签只列部件：黑包头／青色右衽衬衫／黑蓝拼接比甲／白羊毛披毡／深色长裤／挑花飘带浅蓝镶边大围腰／千层底圆口绣花鞋）",
         unit="—", value_norm="", fuzzy="否", fuzzy_word="", period="2020 年展出（藏品年代未注）",
         holder="云南省博物馆", plate_no="展签（报道转录）", trans="是（转引展签）",
         urtext="云南省博物馆展签", read_from="正文", note="有部件无尺寸"),
    dict(eid="E09", album="ALB-09", branch_scope="洱源·腊坪", county="洱源县", village="腊坪",
         item="新娘服整套", part="整套",
         size_verbatim="（展签：多层挑花带绒球包头／白色右衽上衣／红色右衽比甲／深色长裤／绣花围腰＋挑花护腰＋绣花撑腰＋挑花飘带）",
         unit="—", value_norm="", fuzzy="否", fuzzy_word="", period="2020 年展出",
         holder="云南省博物馆", plate_no="展签（报道转录）", trans="是（转引展签）",
         urtext="云南省博物馆展签", read_from="正文", note="有部件无尺寸"),
    dict(eid="E10", album="ALB-09", branch_scope="宾川", county="宾川县", village="—",
         item="新娘服整套", part="整套",
         size_verbatim="（展签：绣花勒子／绿色右衽长衣，下摆万字图案滚边／绿色阔腿裤，裤脚双五节芳草图案滚边／粉色缎面绣花鞋）",
         unit="—", value_norm="", fuzzy="否", fuzzy_word="", period="2020 年展出",
         holder="云南省博物馆", plate_no="展签（报道转录）", trans="是（转引展签）",
         urtext="云南省博物馆展签", read_from="正文", note="有部件无尺寸"),
    dict(eid="E11", album="ALB-09", branch_scope="大理坝区（州域）", county="大理市", village="—",
         item="金花服整套", part="整套",
         size_verbatim="（展签：风花雪月包头／白色右衽衬衣，湖蓝色饰花边袖口／红色比甲／黑色绣花镶边大围腰／绿色长裤，裤脚饰花边／绣花鞋）",
         unit="—", value_norm="", fuzzy="否", fuzzy_word="", period="2020 年展出",
         holder="云南省博物馆", plate_no="展签（报道转录）", trans="是（转引展签）",
         urtext="云南省博物馆展签", read_from="正文", note="有部件无尺寸"),
    dict(eid="E12", album="ALB-09", branch_scope="大理·海东", county="大理市", village="海东",
         item="老年赶会服整套", part="整套",
         size_verbatim="（展览名录列「海东老年赶会服」，报道未展开部件与尺寸）", unit="—",
         value_norm="", fuzzy="否", fuzzy_word="", period="2020 年展出",
         holder="云南省博物馆", plate_no="展签（报道转录）", trans="是（转引展签）",
         urtext="云南省博物馆展签", read_from="正文", note="仅见名录，部件与尺寸均缺"),
    dict(eid="E13", album="ALB-09", branch_scope="大理·上关", county="大理市", village="上关",
         item="鱼尾帽金花服整套", part="整套",
         size_verbatim="（展览名录列「上关鱼尾帽金花服」，报道未展开部件与尺寸）", unit="—",
         value_norm="", fuzzy="否", fuzzy_word="", period="2020 年展出",
         holder="云南省博物馆", plate_no="展签（报道转录）", trans="是（转引展签）",
         urtext="云南省博物馆展签", read_from="正文", note="仅见名录"),
    # ---- ALB-07 云民博在线藏品 ----
    dict(eid="E14", album="ALB-07", branch_scope="大理（县未注）", county="大理", village="—",
         item="白族女服（中老年传统服装）", part="整套",
         size_verbatim="（藏品页只给族属、地区、质地：白族／云南大理／棉、丝绒质；无尺寸）", unit="—",
         value_norm="", fuzzy="否", fuzzy_word="", period="未注",
         holder="云南民族博物馆", plate_no="collection-1/show-43", trans="否（馆藏著录本身）",
         urtext="馆藏著录", read_from="正文", note="有部件无尺寸：绣花缀丝穗头帕、白布圆领右衽长袖衣、红丝绒圆领右衽坎肩、黑丝绒绣花长围裙、蓝布长裤"),
    dict(eid="E15", album="ALB-07", branch_scope="兰坪（勒墨人）", county="兰坪县（怒江州）", village="—",
         item="白族女服（勒墨人传统服装）", part="整套",
         size_verbatim="（藏品页：白族／云南兰坪／麻、贝质；无尺寸）", unit="—",
         value_norm="", fuzzy="否", fuzzy_word="", period="未注",
         holder="云南民族博物馆", plate_no="collection-1/show-44", trans="否（馆藏著录本身）",
         urtext="馆藏著录", read_from="正文", note="部件：缀海贝白纽扣头箍、麻布无领右衽长袖衣、海贝腰带、彩布拼贴缀贝壳长围裙、黑布镶花边长摆裙"),
    dict(eid="E16", album="ALB-07", branch_scope="大理（县未注）", county="大理", village="—",
         item="背扇底样（刺绣纸样，杨慧英作）", part="背被长宽",
         size_verbatim="长53 厘米 宽36 厘米", unit="cm", value_norm="53×36",
         fuzzy="否", fuzzy_word="", period="当代（省级非遗传承人作品）",
         holder="云南民族博物馆", plate_no="collection-6/show-228（旧站 detail/4756）",
         trans="否（馆藏著录本身）", urtext="馆藏著录", read_from="正文",
         note="已在账（D071／IC23 三机构之一）；纸样不是成品，只能作量级"),
    dict(eid="E17", album="ALB-07", branch_scope="大理（县未注）", county="大理", village="—",
         item="扎染布", part="（非部件）",
         size_verbatim="长49 厘米 宽41 厘米", unit="cm", value_norm="49×41",
         fuzzy="否", fuzzy_word="", period="未注",
         holder="云南民族博物馆", plate_no="collection-6/show-220", trans="否", urtext="馆藏著录",
         read_from="正文", note="布料，不是成衣部件，不入部件区间"),
    # ---- ALB-10 丽人服装网转录的藏品著录 ----
    dict(eid="E18", album="ALB-10", branch_scope="大理·下关", county="大理市", village="下关",
         item="白族女长衫", part="上衣衣长／通袖长",
         size_verbatim="衣长95.5厘米，袖通长149厘米", unit="cm", value_norm="衣长95.5／通袖149",
         fuzzy="否", fuzzy_word="", period="20 世纪 50 年代大理下关征集",
         holder="未标馆名（体例为馆藏品卡）", plate_no="—", trans="是",
         urtext="某馆藏品卡（未公开可核）", read_from="正文",
         note="已在账 D038／IC10；转引，不计新独立源"),
    dict(eid="E19", album="ALB-10", branch_scope="大理·江尾沙坪", county="大理市", village="江尾乡沙坪",
         item="白族女装（含领褂、围腰、鞋）", part="上衣衣长／摆宽／围腰长宽／鞋通长",
         size_verbatim="衣长108厘米，褂长61.5厘米，摆宽61厘米，围腰74厘米，摆宽95厘米，鞋通长22厘米",
         unit="cm", value_norm="衣长108／褂长61.5／上衣摆宽61／围腰74／围腰摆宽95／鞋通长22",
         fuzzy="否", fuzzy_word="", period="20 世纪 50 年代大理江尾乡沙坪征集",
         holder="未标馆名（体例为馆藏品卡）", plate_no="—", trans="是",
         urtext="某馆藏品卡（未公开可核）", read_from="正文",
         note="已在账 D039–D043／IC07／IC20／IC21；原文两处「摆宽」分指上衣与围腰，勿混"),
    dict(eid="E20", album="ALB-10", branch_scope="大理·喜洲周城", county="大理市", village="周城",
         item="白族新娘服（帽＋衣）", part="上衣衣长／通袖长",
         size_verbatim="帽高40厘米，径15厘米，衣长96厘米，通长124厘米", unit="cm",
         value_norm="帽高40／帽径15／衣长96／通长124",
         fuzzy="否", fuzzy_word="", period="20 世纪 80 年代大理市喜洲镇周城征集",
         holder="未标馆名（体例为馆藏品卡）", plate_no="—", trans="是",
         urtext="某馆藏品卡（未公开可核）", read_from="正文",
         note="本轮首次把该条与 IC08 周城型三件并看：这是第四件、且带帽径，但同为转引，不计独立"),
    dict(eid="E21", album="ALB-10", branch_scope="大理·喜洲", county="大理市", village="喜洲",
         item="白族女装", part="上衣衣长／摆宽／袖长",
         size_verbatim="（账内记为：衣长111厘米、前襟长50厘米、袖长31厘米、后襟长92厘米；本轮复访页面 504，未二次逐字核）",
         unit="cm", value_norm="衣长111／前襟50／袖长31／后襟92",
         fuzzy="否", fuzzy_word="", period="未注",
         holder="未标馆名（体例为馆藏品卡）", plate_no="—", trans="是",
         urtext="某馆藏品卡（未公开可核）", read_from="账内转录",
         note="已在账 D034–D037／IC09；本轮未取得页面复核，按账内值引用"),
]

# --------------------------------------------------------------------------
# 3. 模糊表述
# --------------------------------------------------------------------------
FUZZY = [
    dict(fid="F01", eid="E01", album="ALB-01", item="白族头帕", part="头帕宽",
         verbatim="大小约为20 cm×50 cm", word="约为",
         handling="单列，不并入精确值；可作量级（20×50 量级），不得作定值入判据②"),
    dict(fid="F02", eid="—", album="—（州页旁证）", item="甸南新娘坎肩肩窝", part="上衣衣长",
         verbatim="坎肩肩窝特别大，足有35 厘米", word="足有",
         handling="已在账 D；「足有」是强调式约量，与县页「足有33厘米」并存，两者同族且数值不同，均不作定值"),
    dict(fid="F03", eid="—", album="—（州页旁证）", item="剑川三河腰带", part="围腰长宽",
         verbatim="在腰上系 两米 长的蓝色布带一条", word="（整数化表述）",
         handling="2 m 为概略整数，未说明量法（绕腰/展开），不作围腰长"),
    dict(fid="F04", eid="—", album="—（州页旁证）", item="山区花衣袖第一道黑布", part="上衣衣长",
         verbatim="第一道用一条约8公分宽的黑布在大衣袖上滚一圈", word="约",
         handling="饰边宽度，非部件尺寸；「约」字保留，不入区间"),
]

# --------------------------------------------------------------------------
# 4. 来源关系（是否转引馆藏品卡）
# --------------------------------------------------------------------------
PROV = [
    dict(pid="PR-01", album="ALB-01", text="《滇之锦绣》白族章（摘录）",
         is_trans="否", urtext="项目组田野收集实物（书内自述：实物全部来自非遗传承人与民间收藏者）",
         basis="原文自述实物来源与调查方法（15 县 20 乡镇 24 自然村，1200 余份资料）；逐件未标村与收藏者",
         grade="B", independent="是（但支系只到洱海区域）"),
    dict(pid="PR-02", album="ALB-02", text="DB53/T 776.1-2016 标准",
         is_trans="否（但同族）", urtext="同上项目组的同一批实物",
         basis="ALB-01「依据上述 16 项标准编写」，白族标准即 DB53/T 776.1；两者同项目、同批实物 → 同一来源族",
         grade="A", independent="否（与 ALB-01 同族，不得互证）"),
    dict(pid="PR-03", album="ALB-10", text="丽人服装网 4 件藏品著录",
         is_trans="是", urtext="某馆藏品卡（未公开可核）",
         basis="体例为藏品卡（族属＋征集年代＋征集地＋尺寸＋形制描述），但未标馆名与藏品号；与既有 dimensions 的省博卡同族",
         grade="C", independent="否（转引）"),
    dict(pid="PR-04", album="ALB-07", text="云民博 背扇底样 53×36",
         is_trans="否（馆藏著录本身）", urtext="云南民族博物馆藏品页",
         basis="馆方在线著录，直接给长宽；已在账 IC23 三机构之一", grade="A", independent="是"),
    dict(pid="PR-05", album="ALB-09", text="省博展签（报道转录）",
         is_trans="是（转引展签）", urtext="云南省博物馆展签",
         basis="六套逐套给部件构成，均无尺寸；只可作部件清单与命名对照", grade="B", independent="不作为数值源"),
    dict(pid="PR-06", album="ALB-03", text="《白族服饰图案》（1986）",
         is_trans="无法判", urtext="未见正文", basis="仅书目页，无内页", grade="D", independent="不可用"),
    dict(pid="PR-07", album="ALB-04", text="《大理白族服饰》（2016／2017）",
         is_trans="无法判", urtext="未见正文", basis="仅豆瓣条目与两家 OPAC 书目；需购买", grade="D", independent="不可用"),
    dict(pid="PR-08", album="ALB-05", text="《中国民族服饰全集》",
         is_trans="无法判", urtext="未定本", basis="同名异书至少三种出版主体，无法确定所指版本", grade="D", independent="不可用"),
    dict(pid="PR-09", album="ALB-06", text="《云南少数民族服饰》",
         is_trans="无法判", urtext="未定本", basis="未获正文或图版，版本亦未定", grade="D", independent="不可用"),
]

# --------------------------------------------------------------------------
# 5. 逐部件区间
# --------------------------------------------------------------------------
RANGES = [
    dict(part="头帕宽", n_branch_round=1, range_round="20×50（模糊）", src_round=0,
         note_round="仅洱海区域一条，且原文「约为」；已在账 D013，FAM-S25 单条",
         n_branch_ledger=4, best_now="1", gap="甸南/剑川/云龙/鹤庆四型都缺实物长宽",
         ledger_scope="甸北 1 尺 2 寸；周城 44×15；云龙宽 1 尺长 2.4 丈；剑川 4 尺见方；州域 20×50"),
    dict(part="上衣衣长", n_branch_round=1, range_round="65（号型 160/84A 成品尺寸，非单件实测）", src_round=0,
         note_round="ALB-01 领褂规格表；属版型，不是实物量值，不能计入「支系有值」",
         n_branch_ledger=3, best_now="2＋", gap="周城型已有 2＋（71.5—122.8）；缺剑川、云龙、宾川",
         ledger_scope="喜洲 111；沙坪 108；周城型 71.5／87／111.5／122.8"),
    dict(part="通袖长", n_branch_round=0, range_round="—", src_round=0,
         note_round="图录未给通袖长；账内仅下关 149 与周城通长 124，两口径不明",
         n_branch_ledger=2, best_now="1", gap="量法（通袖/袖长/连肩）三说未统一"),
    dict(part="摆宽", n_branch_round=0, range_round="—", src_round=0,
         note_round="结构图未标摆宽；沙坪「摆宽 61／95」分指上衣与围腰，须拆开",
         n_branch_ledger=2, best_now="2＋", gap="除沙坪、周城型外无第三地"),
    dict(part="围腰长宽", n_branch_round=0, range_round="—", src_round=0,
         note_round="图录里围腰只作部件提及，无尺寸",
         n_branch_ledger=3, best_now="2＋", gap="甸南新娘围腰 72/72/96 仍单腿"),
    dict(part="裤长裤脚", n_branch_round=0, range_round="—", src_round=0,
         note_round="图录只写「深色长裤／绿色阔腿裤」，裤脚写「滚边」不给宽",
         n_branch_ledger=1, best_now="1", gap="裤长仅省博卡 98；甸南只有束口位置"),
    dict(part="鞋通长", n_branch_round=0, range_round="—", src_round=0,
         note_round="ALB-01 只说「平底」；省博展签只给「千层底」「缎面」",
         n_branch_ledger=1, best_now="1", gap="仅沙坪 22，甸南/剑川/宾川全缺"),
    dict(part="背被长宽", n_branch_round=0, range_round="53×36（纸样，非成品）", src_round=0,
         note_round="纸样已在账，不新增；成品背被仍只有中国美术馆 68×192 与中央民大 46×66",
         n_branch_ledger=3, best_now="2＋", gap="成品件缺长宽口径说明（是否含背带）"),
]

# --------------------------------------------------------------------------
# 6. 逐支系能否升到「② 2＋」
# --------------------------------------------------------------------------
UPGRADE = [
    dict(branch="heqing-diannan", name="鹤庆·甸南", part="头帕宽／围腰长宽／袖长／裤长裤脚",
         before="1（FAM-DN 一条腿：陈萍 2014 祖本及其转录）", offered="0",
         after="1", verdict="不能升",
         reason="图录里没有甸南条目；甸南全套数值仍只在陈萍文一条链上"),
    dict(branch="heqing-dianbei", name="鹤庆·甸北", part="头帕宽",
         before="1（FAM-HQ-WIKI／FAM-HQ-ESSAY，同象征公式不计互证）", offered="0",
         after="1", verdict="不能升",
         reason="图录只到「洱海区域」层级，甸北方巾实尺寸仍缺"),
    dict(branch="dali-zhoucheng", name="大理·周城", part="上衣衣长／摆宽／围腰长宽",
         before="2＋（省博卡＋辅仁 CTCCC＋画册）", offered="1（画册 80×55 已计入；本轮 +0）",
         after="2＋", verdict="维持（无新增）",
         reason="画册那条支系未注、页码待查，已在账；假如图录能给出处，也只是补注，不是加腿"),
    dict(branch="dali-xizhou", name="大理·喜洲", part="上衣衣长／袖长",
         before="1（藏品著录一页两件）", offered="0（同页数据已在账，且为转引）",
         after="1", verdict="不能升",
         reason="喜洲四数（111/50/31/92）与本轮所见同页，属同一转引，不可自证"),
    dict(branch="jianchuan-jinhua", name="剑川·金华", part="整套／鞋通长",
         before="0（仅部件清单）", offered="0（展签只给部件，无尺寸）",
         after="0", verdict="不能升",
         reason="省博展签是「穿什么」体例，对本项目 8 个部件一个数都不给"),
    dict(branch="eryuan-laping", name="洱源·腊坪", part="整套／围腰长宽",
         before="0", offered="0（展签只给部件）", after="0", verdict="不能升",
         reason="同上；腊坪山地型仍无任何绝对尺寸"),
    dict(branch="binchuan", name="宾川", part="整套／裤长裤脚",
         before="0", offered="0（展签只给滚边纹样名，无尺寸）", after="0", verdict="不能升",
         reason="「裤脚双五节芳草图案滚边」是纹样，不是尺寸"),
    dict(branch="dali-haidong", name="大理·海东", part="整套",
         before="0", offered="0（仅见展览名录一行）", after="0", verdict="不能升",
         reason="海东老年赶会服只在名录出现，部件与尺寸都缺"),
    dict(branch="dali-shangguan", name="大理·上关", part="整套",
         before="0", offered="0（仅见名录）", after="0", verdict="不能升",
         reason="鱼尾帽金花服同样只有名录，没有帽径或帽高"),
    dict(branch="dali-yunnan", name="大理（州域通用）", part="头帕宽／上衣衣长",
         before="1（FAM-S25 单条）", offered="0（ALB-01 即该条来源，非新增）",
         after="1", verdict="不能升",
         reason="ALB-01 与 DB53/T 776.1 同族；再拿到标准全文也只算同源补证，不能凑成 2＋"),
    dict(branch="yunlong-guanping", name="云龙（含关坪）", part="头帕宽",
         before="1（徐东海文）", offered="0", after="1", verdict="不能升",
         reason="云龙在图录与展签里都只出现描述性文字（菱形大包头），无长宽"),
    dict(branch="lanping", name="兰坪（勒墨人）", part="整套",
         before="0", offered="0（云民博藏品页无尺寸）", after="0", verdict="不能升",
         reason="馆藏著录给了部件清单（海贝头箍、麻布衣、贝壳长围裙），一个尺寸都没有"),
    dict(branch="lijiang-jiuhe", name="丽江·九河", part="头帕宽",
         before="0", offered="0", after="0", verdict="不能升",
         reason="本轮 10 个来源里九河一次未出现"),
]

# --------------------------------------------------------------------------
# 7. 对上游的更正
# --------------------------------------------------------------------------
CORRECTIONS = [
    dict(cid="C01", target="atlas-texts-r20-multisource/provenance.csv S25 备注",
         before="同页另有 160/84A 领褂规格表（衣长65 领宽16 胸围96 下摆100）",
         after="应为：衣长 L 65／肩宽 S 16／领围 N 净 34＋放松 2＝成品 36／胸围 B 净 84＋放松 16＝成品 100。表中无「领宽」「下摆」两行",
         basis="2026-12-26 重读搜狐转载的书介原页图版；上轮把「肩宽」记成「领宽」、把净尺寸 84 与成品 100 记成 96"),
    dict(cid="C02", target="dimensions.csv D013 scope",
         before="大理（州域）",
         after="洱海区域（DB53/T 776.1 口径）",
         basis="ALB-01 原文自述白族服饰依 DB53/T 776.1《白族服饰 第1部分：洱海区域》编写；「州域」比原文口径宽"),
    dict(cid="C03", target="provenance.csv S25 角色",
         before="独立（当代标准标本）",
         after="独立，但与 DB53/T 776.1 同族；标准全文到手后两者不得互证",
         basis="书介明言依 16 项云南省地方标准编写，白族对应 DB53/T 776.1；同项目组、同批实物"),
]


# --------------------------------------------------------------------------
def rows_albums():
    return [dict(r) for r in ALBUMS]


def rows_entries():
    out = []
    for e in ENTRIES:
        has_size = "是" if any(ch.isdigit() for ch in e["size_verbatim"]) and e["unit"] != "—" else "否"
        out.append(dict(eid=e["eid"], album_id=e["album"], branch_scope=e["branch_scope"],
                        county=e["county"], village=e["village"], item=e["item"], part=e["part"],
                        size_verbatim=e["size_verbatim"], unit=e["unit"], value_norm=e["value_norm"],
                        has_size=has_size, fuzzy=e["fuzzy"], fuzzy_word=e["fuzzy_word"],
                        period=e["period"], holder=e["holder"], plate_no=e["plate_no"],
                        is_transcription=e["trans"], urtext=e["urtext"],
                        read_from=e["read_from"], evidence_grade="C" if e["read_from"] == "图版读数" else "B",
                        note=e["note"]))
    return out


def rows_ranges():
    return [dict(r) for r in RANGES]


def write_csv(name, rows, fields):
    path = os.path.join(HERE, name)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def main():
    check = "--check" in sys.argv

    albums = rows_albums()
    entries = rows_entries()
    fuzzy = [dict(r) for r in FUZZY]
    prov = [dict(r) for r in PROV]
    ranges = rows_ranges()
    upgrade = [dict(r) for r in UPGRADE]
    corr = [dict(r) for r in CORRECTIONS]

    n_entries = len(entries)
    n_size = sum(1 for r in entries if r["has_size"] == "是")
    n_fuzzy = len(fuzzy)
    n_readable = sum(1 for r in albums if r["access"].startswith("可读") or r["access"].startswith("部分可读"))
    n_blocked = sum(1 for r in albums if "不可读" in r["access"] or "仅书目" in r["access"] or "未见公开" in r["access"])
    n_upgrade_yes = sum(1 for r in upgrade if r["verdict"].startswith("升") or r["verdict"].startswith("可升"))

    summary = dict(
        albums=len(albums), readable=n_readable, blocked=n_blocked,
        entries=n_entries, with_size=n_size, fuzzy=n_fuzzy,
        upgraded=n_upgrade_yes,
        net_new_images=0,
        strict=0, publishable=0,
    )

    if check:
        print("CHECK", summary)
        for r in entries:
            assert r["eid"] and r["album_id"], r
        assert len({r["eid"] for r in entries}) == len(entries)
        assert len({r["branch"] for r in upgrade}) == len(upgrade)
        return

    write_csv("albums.csv", albums,
              ["album_id", "short", "title", "author_org", "publisher", "year", "kind",
               "access", "access_note", "bai_entries", "entries_with_size", "url", "grade", "note"])
    write_csv("entries.csv", entries,
              ["eid", "album_id", "branch_scope", "county", "village", "item", "part",
               "size_verbatim", "unit", "value_norm", "has_size", "fuzzy", "fuzzy_word",
               "period", "holder", "plate_no", "is_transcription", "urtext", "read_from",
               "evidence_grade", "note"])
    write_csv("fuzzy.csv", fuzzy, ["fid", "eid", "album", "item", "part", "verbatim", "word", "handling"])
    write_csv("provenance.csv", prov,
              ["pid", "album", "text", "is_trans", "urtext", "basis", "grade", "independent"])
    write_csv("by-part-ranges.csv", ranges,
              ["part", "n_branch_round", "range_round", "src_round", "note_round",
               "n_branch_ledger", "best_now", "gap", "ledger_scope"])
    write_csv("upgrade-candidates.csv", upgrade,
              ["branch", "name", "part", "before", "offered", "after", "verdict", "reason"])
    write_csv("corrections.csv", corr, ["cid", "target", "before", "after", "basis"])

    print("SUMMARY", summary)
    for k, v in summary.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
