#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 村志／乡镇志批次：唯一数据源。

    python3 make_tables.py all

生成 gazetteer-sources.csv / sentence-passages.csv / by-village.csv /
no-access.csv 与 verify/report.html。所有数字由本文件内的常量推出，
改数据只改这里，不要手改 CSV。
"""

import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
VER = os.path.join(HERE, "verify")

COM_ZC = ("https://upload.wikimedia.org/wikipedia/commons/e/ed/"
          "SSID-11534906_%E9%9B%B2%E5%8D%97%E5%A4%A7%E7%90%86%E5%91%A8%E5%9F%8E%E5%BF%97%E7%A8%BF.pdf")

# ---------------------------------------------------------------- 来源台账
# gz_id, name, level, place, editor, publisher, year, isbn, pub_type,
# url, access, access_note, dup_of, grade, used_for
SOURCES = [
    ["GZ01", "云南大理周城志稿", "村（行政村）", "大理市喜洲镇周城村",
     "中国人民大学历史系《云南大理周城志稿》编写组", "自印（中国人民大学历史系）", "1985", "无",
     "村志稿（扫描 PDF，130 页残卷）", COM_ZC, "full_scan",
     "扫描件无文本层，逐页目视转录；书页 = PDF 页 − 7（PDF 76 = 书页 69，PDF 109 = 书页 102）。"
     "第六章 习俗 二、服饰 起书页 101（PDF 108），第五章 第一节 物质生活 起书页 68（PDF 75）",
     "LS06（docs/atlas-texts-r20-local-cloth/sources.csv）", "A",
     "周城男子全套与包头／裤管尺数、妇女围腰三级长度与腰带、婚否银饰标记、女装造价倍数、玉手镯价格"],
    ["GZ02", "挖色镇志", "乡镇", "大理市挖色镇",
     "挖色镇志编纂委员会（主编杨天文）", "团结出版社", "2021（版权页记 2020）", "978-7-5126-8055-5",
     "乡镇志", "https://lscangku.com/book_detail?id=13180", "paid",
     "书目页与内容简介可读（16 篇 46 章）；PDF 需付费（标价 ¥17），纸本可购；未在任何公开站点见到正文",
     "", "B", "只作篇目定位与「镇志存在」的书证"],
    ["GZ03", "剑川沙溪古镇二十年图志", "乡镇", "剑川县沙溪镇",
     "剑川县地方志编纂委员会办公室承办（李德琦）", "方志出版社", "2021-12",
     "978-7-5144-5029-3", "镇志／图志",
     "https://book.cppinfo.cn/Encyclopedias/home/index?id=4558918", "toc_only",
     "国家出版发行信息平台可读全目录（9 章，第八章 多彩沙溪：民风民俗／美食特产／传统生活）；正文未公开；"
     "孔网纸本标价 ¥456.87", "", "B", "篇目定位：服饰最可能落在第八章第一节"],
    ["GZ04", "金星村志", "村", "大理市（乡镇待核）",
     "华克祥（编纂）", "版权页未详（ISBN 为 962 段）", "2004", "962-450-050-9",
     "村志", "https://lscangku.com/book_detail?id=54926", "paid",
     "书目页可读（含凡例）；正文 PDF 付费，另需站点账号", "", "C",
     "只登记「大理市有村级志书」这一事实"],
    ["GZ05", "大波那村志", "村", "祥云县（乡镇待核）",
     "大波那村志编纂委员会", "云南民族出版社", "2008", "未详",
     "村志（苍山文丛第三辑）", "https://lscangku.com/book_detail?id=9573", "paid",
     "书目页与章节目录可读（第一章 自然地理 …）；正文付费", "", "C",
     "只登记「祥云县有村志」，章节中未见服饰专节"],
    ["GZ06", "温泉村志", "村", "南涧县拥翠乡温泉村",
     "温泉村志编纂委员会", "未详（自筹出版）", "2025", "未详", "村志（南涧首部）",
     "https://dalidaily.dlzrm.cn/202511/26/content_75963.html", "news_only",
     "只有《大理日报》2025-11-26 出版消息：12 篇 8 章、约 11 万字、上限 1958.1、下限 2021.12；未见正文、未见篇目",
     "", "C", "证明大理州 2025 年仍有新村志出版，但无正文可引"],
    ["GZ07", "中国名村·云南诺邓（书目写作「邓诺」）", "村", "云龙县诺邓村",
     "中国民间文艺家协会组编（总主编罗杨）", "知识产权出版社", "2014—2017", "未详",
     "名村丛书（非志体）", "https://book.cppinfo.cn/Encyclopedias/home/index?id=3158314", "print_only",
     "十二册丛书目录可读，诺邓卷含「风俗大观」类目；无电子正文，纸本在售", "", "C",
     "篇目级线索：风俗大观一节可能含服饰"],
    ["GZ08", "中国名镇·云南喜洲", "乡镇", "大理市喜洲镇",
     "中国民间文艺家协会组编（撰稿寸云激）", "知识产权出版社", "2014", "978-7-5130-1958-3",
     "名镇丛书（非志体）", "https://opac.ahu.edu.cn/#/searchList/bookDetails/245888", "print_only",
     "馆藏书目可读：239 页、彩图，含「风俗大观」；无电子正文", "", "C", "篇目级线索"],
    ["GZ09", "中国名镇·云南沙溪", "乡镇", "剑川县沙溪镇",
     "中国民间文艺家协会组编", "知识产权出版社", "2017", "9787513048064", "名镇丛书（非志体）",
     "http://ytucn.com/Index/book/book_info?id=3536979", "toc_only",
     "全目录可读（多彩的生活：蕊要节日／风俗习惯／风味小吃及特产）；无正文", "", "C",
     "篇目级线索：风俗习惯一节"],
    ["GZ10", "中国名镇·云南凤羽镇", "乡镇", "洱源县凤羽镇",
     "中国民间文艺家协会组编", "知识产权出版社", "2014—2017", "未详", "名镇丛书（非志体）",
     "http://ytucn.com/Index/book/book_info?id=3536979", "toc_only",
     "只见十二册丛书名单与统一体例，未见单册篇目；无正文", "", "C", "丛书名单级线索"],
    ["GZ11", "中国名镇·云南州城", "乡镇", "宾川县州城镇",
     "中国民间文艺家协会组编", "知识产权出版社", "2014—2017", "未详", "名镇丛书（非志体）",
     "http://ytucn.com/Index/book/book_info?id=3536979", "toc_only",
     "同上，仅有丛书名单；无正文", "", "C", "丛书名单级线索"],
    ["GZ12", "云南数字方志馆", "平台（省志／州县志／其他志书）", "全省",
     "云南省地方志编纂委员会办公室", "云南省地方志编纂委员会办公室", "2020 上线", "—", "数字平台",
     "https://dfz.yn.gov.cn/record/", "platform_no_village",
     "三级目录为省志（第一轮 14、第二轮 68）、州（市）县志、其他志书；未见村志／乡镇志门类，"
     "书页为逐页图像（前批已记 image_only）", "", "—", "平台级：村志不在其收录范围"],
    ["GZ13", "云南古籍数字图书馆", "平台（古籍）", "全省", "云南省图书馆", "云南省图书馆", "—", "—",
     "数字平台", "https://msq.ynlib.cn/index.html", "platform_no_village",
     "馆藏 3865 部 12081 册，以旧志、古籍为主；站内检索未见村志", "", "—", "平台级：旧志为主，无村志"],
    ["GZ14", "中国名村志文化工程实施方案（2022 修订）", "制度", "全国",
     "中国地方志指导小组办公室", "中国方志网", "2022", "—", "制度文件",
     "https://www.difangzhi.cn/tzgg/202202/t20220218_5394583.shtml", "policy_only",
     "申报—评选—编纂—审核—报送—验收流程；未见云南入选村志名单", "", "—",
     "制度级：说明「名村志」是一条有验收程序的正式通道"],
    ["GZ15", "承续乡土文化促进乡村振兴——德宏州《大寨村志》编纂出版纪实", "村（他州参照）",
     "德宏州太平镇大寨村", "云南省地方志编纂委员会办公室网站", "云南省地方志编纂委员会办公室", "2022",
     "—", "网站专稿", "https://dfz.yn.gov.cn/portal/",
     "article_only",
     "记 2021 年出版、9 篇 28 章、村民自筹 204806 元；只有编纂纪实，无正文；村不在大理。原文页为 SPA 路由（/portal/sj/xwxq/993ecb75…/01），curl 取 404，正文经检索快照读到，故此处只挂站点首页", "", "C",
     "参照级：云南村志的实际产出形态（自筹、自印、篇目含「民族」篇）"],
    ["GZ16", "大理白族自治州第三轮志书编纂工作启动", "制度（州）", "大理州 12 县市",
     "中国方志网／大理州志编纂委员会办公室", "中国方志网", "2026-11", "—", "制度／新闻",
     "https://www.difangzhi.cn/zs/zsbz/202611/t20261125_6081028.shtml", "policy_only",
     "2026-11-18 动员会明确「同步推进州志、县（市）志、部门专业志及镇村志编纂」；镇村志仍在编，无正文", "", "—",
     "制度级：说明镇村志是当下在编任务，正文尚未产出"],
]

# ---------------------------------------------------------------- 原句
# row_id, village, county, township, gz_id, chapter, book_page, pdf_page,
# quote, category, level, quant_flag, quant_value, quant_unit, dup_of, note
SP = [
    ["SP20-01", "周城", "大理市", "喜洲镇", "GZ01",
     "第六章 习俗 · 二、服饰", "102", "109",
     "衣对襟汗褂或中山装，青年小伙子则喜欢穿西装革履，只有到节庆日（如绕三灵会时）才穿民族服装。"
     "内穿白衬衣一件，外披黑白、兰色于襟褂子三至五件（布纽扣三个一对，约四对），外套黑领褂一件，"
     "头上打白布包头（长二丈四尺，宽二尺，两头绣花，吊有玻璃圆珠，）大短裤一条（裤管约八至九寸）"
     "腿上打的是绣花绑腿（白布），系绣花拖鬃裤带，脚穿扎满红绒珠的芝麻草鞋（花线做的，有各种颜色的花草鞋），"
     "又称“凤凰头鞋”。",
     "服饰", "村", "no", "", "", "", "",
     "男子全套原句。「于襟」疑为「羊襟」、「拖鬃」二字待核，均按扫描原样照录，未改字"],
    ["SP20-02", "周城", "大理市", "喜洲镇", "GZ01",
     "第六章 习俗 · 二、服饰", "102", "109",
     "头上打白布包头（长二丈四尺，宽二尺，两头绣花，吊有玻璃圆珠，）",
     "数量", "村", "yes", "24／2", "尺（长／宽）", "SP20-01",
     "尺值不折算；「二丈四尺」按原句保留丈尺写法"],
    ["SP20-03", "周城", "大理市", "喜洲镇", "GZ01",
     "第六章 习俗 · 二、服饰", "102", "109",
     "大短裤一条（裤管约八至九寸）",
     "数量", "村", "yes", "8—9", "寸（裤管）", "SP20-01", "区间原句，不改写为单值"],
    ["SP20-04", "周城", "大理市", "喜洲镇", "GZ01",
     "第六章 习俗 · 二、服饰", "102", "109",
     "外披黑白、兰色于襟褂子三至五件（布纽扣三个一对，约四对）",
     "数量", "村", "yes", "3—5", "件（褂子）", "SP20-01", "件数与纽扣对数同句"],
    ["SP20-05", "周城", "大理市", "喜洲镇", "GZ01",
     "第六章 习俗 · 二、服饰", "102", "109",
     "这里的妇女服饰还一直保持着本民族的传统装束，她们除了戴耳环、头簪、银链子、玉手镯、戒指等饰品外，"
     "最突出的就是头上的装束和围腰的变化，根据她们的服饰打扮可以判断出女人的大概年龄。",
     "族属", "村", "no", "", "", "", "",
     "「本民族」为原句族属表述；未写「白族」二字，按原样记"],
    ["SP20-06", "周城", "大理市", "喜洲镇", "GZ01",
     "第六章 习俗 · 二、服饰", "103", "110",
     "女性从老到少一律都系围腰，少女们喜欢把围腰盖至膝盖以上，即恰到好处地显示少女的青春朝气又衬出女性柔美的体态。"
     "围腰带子用漂白布缝制，在围带上及边脚上还要用白丝线，绣上花样，如福寿花、万字花、石榴花、蝴蝶花、蜜蜂采图案。"
     "中年妇女的围腰则过膝，色彩由暖色转向冷色，花色由繁变简，不再象少女们那样浓艳耀目。"
     "老年妇女的围腰更长，一直没过小腿，而且是黑色或兰色。",
     "服饰", "村", "no", "", "", "", "",
     "围腰三级长度按年龄分段，是本批最有形制价值的一句；「蜜蜂采」原句疑脱「花」字，照录"],
    ["SP20-07", "周城", "大理市", "喜洲镇", "GZ01",
     "第六章 习俗 · 二、服饰", "103", "110",
     "然后用一条很宽的几尺长的束腰带，将腰部紧紧束起，再系上围腰。",
     "数量", "村", "yes", "几尺", "尺（长，未给数）", "",
     "只给「几尺」不给实数，按区间不明记（unknown），不折算"],
    ["SP20-08", "周城", "大理市", "喜洲镇", "GZ01",
     "第六章 习俗 · 二、服饰", "103", "110",
     "结婚后的妇女则是另一种发式。他们把头发分成三瓣，盘在后脑上成为挽髻，梳成皇后头，绾以鬃子或缠以黑色包头帕。",
     "服饰", "村", "no", "", "", "", "",
     "婚后发式与黑色包头帕；「鬃子」待核"],
    ["SP20-09", "周城", "大理市", "喜洲镇", "GZ01",
     "第六章 习俗 · 二、服饰", "103", "110",
     "解放前中青年妇女的坎肩上缝花边，裤脚上也缝花边四串，裤子一般是红、绿色，老年妇女的衣服、裤管都较大，颜色不鲜，"
     "一般为兰、黑色。现在妇女的裤子与汉族妇女一样。",
     "服饰", "村", "no", "", "", "", "",
     "「解放前」给出时段下限；末句为当代同化说明，一并照录不改"],
    ["SP20-10", "周城", "大理市", "喜洲镇", "GZ01",
     "第六章 习俗 · 二、服饰", "103", "110",
     "定婚的女孩或已经结了婚的妇女则在右边裤子上拴一串银的鱼骨，或三条、五条不限，左手腕戴一只玉镯，"
     "这些都标志着她们已有了人家或结了婚了。",
     "服饰", "村", "no", "", "", "", "",
     "婚否标记物；「银的鱼骨」即前文「腌鱼骨」银饰，原件此处无「制」字"],
    ["SP20-11", "周城", "大理市", "喜洲镇", "GZ01",
     "第五章 第一节 物质生活 · 穿着方面", "69", "76",
     "穿着方面：过去，人们还需要穿相当数量的自制土布服装，现在，已绝大部份购置衣料和成衣，用于穿著的费用大大增加。"
     "服装的质地也从过去的布质面料转为化纤、毛料等。在服装样式上也有所变化：男子已不单纯穿中山装，"
     "而是热衷于西服、猎装、花格衫、牛仔裤等。",
     "服饰", "村", "no", "", "", "", "",
     "「穿着方面」为段首标目；同段后半转写男子样式变化，另起一行照录"],
    ["SP20-12", "周城", "大理市", "喜洲镇", "GZ01",
     "第五章 第一节 物质生活 · 穿着方面", "69", "76",
     "据调查，一件白族女装的造价相当于同等面料汉族服装的三倍到四倍。与服装相应的头饰和手饰也更加丰富，价格也更昂贵。",
     "数量", "村", "yes", "3—4", "倍（造价／同料汉装）", "",
     "唯一「女装成本」定量，为比值不是尺数"],
    ["SP20-13", "周城", "大理市", "喜洲镇", "GZ01",
     "第五章 第一节 物质生活 · 穿着方面", "70", "77",
     "周城妇女的一双玉手镯价格最贵的可达2500元—2800元。另外白族妇女改穿时装的也越来越多，一般青年妇女都有时装，"
     "她们经常换着穿。",
     "数量", "村", "yes", "2500—2800", "元（一双玉手镯）", "",
     "1980 年代价格；同一段接「居住方面」，服饰段至此结束"],
    ["SP20-14", "周城", "大理市", "喜洲镇", "GZ01",
     "第六章 习俗 · 一、婚姻", "78", "85",
     "饭后，给姑娘送一付名叫腌鱼骨的银首饰和玉镯及其它礼物。",
     "服饰", "村", "no", "", "", "", "",
     "订婚馈赠首饰原句；「一付」为原书写法"],
    ["SP20-15", "周城", "大理市", "喜洲镇", "GZ01",
     "第六章 习俗 · 二、服饰", "101—102", "108—109",
     "周城的白族男子的服饰大体与汉族相同",
     "族属", "村", "no", "", "", "", "",
     "该句跨页断开，后半在书页 102 起句「衣对襟汗褂或中山装」；此处只录完整可见的前半句"],
]

# ---------------------------------------------------------------- 逐村
# village, county, township, gazetteer, exists, readable, sentences, clothing,
# quant, level, best_grade, status, note
BY_VILLAGE = [
    ["周城", "大理市", "喜洲镇", "云南大理周城志稿（1985）", "yes", "yes", "12", "8", "6", "村", "A",
     "read_out",
     "本轮唯一读到正文的村志；服饰为独立小节（第六章 二、服饰，书页 101—103）＋物质生活「穿着方面」（69—70）。"
     "源与前批 LS06 同（dup），但服饰章节前批未取句，故句子净新、来源不净新"],
    ["喜洲", "大理市", "喜洲镇", "中国名镇·云南喜洲（2014）；另有《大理喜洲翔龙村张氏族谱》等族谱见文",
     "yes", "no", "0", "0", "0", "镇", "C", "catalog_only", "名镇卷为「丛书」非志体，纸本无电子正文"],
    ["沙溪", "剑川县", "沙溪镇", "剑川沙溪古镇二十年图志（2021）；中国名镇·云南沙溪（2017）", "yes", "no",
     "0", "0", "0", "镇", "B", "toc_only",
     "两部都有目录可读，服饰最可能落在图志第八章第一节「民风民俗」或名镇卷「风俗习惯」"],
    ["挖色", "大理市", "挖色镇", "挖色镇志（2021）", "yes", "no", "0", "0", "0", "镇", "B", "paid",
     "16 篇 46 章，2022-07 出版发布会；正文只在付费库与纸本"],
    ["诺邓", "云龙县", "诺邓镇（果郎）", "中国名村·云南诺邓（2014—2017）", "yes", "no", "0", "0", "0", "村", "C",
     "print_only", "内容提要写明含「风俗大观」；无正文。书目页把村名写作「邓诺」，按原样记"],
    ["双廊", "大理市", "双廊镇", "—", "no", "no", "0", "0", "0", "—", "—", "none",
     "以「双廊＋志／村史／文史资料」检索，未见任何村志或镇志出版物；属「查过没有」，不是「读不到」"],
    ["萂村", "宾川县", "大营镇", "—", "no", "no", "0", "0", "0", "—", "—", "none",
     "检索只回《宾川州志》《鸡足山志》等旧志扫描，无萂村村志"],
    ["沙坪", "未核", "未核", "—", "no", "no", "0", "0", "0", "—", "—", "none",
     "村籍（县／镇）未取得原文依据，按纪律不推；同名的沙坪村在州内不止一处，本轮不立论"],
    ["甸南", "鹤庆县", "甸南镇", "—", "no", "no", "0", "0", "0", "—", "—", "none",
     "甸南新娘装是州内知名形制，但检索未见甸南镇志或村志；只有州政府「白族服饰」网页散文（非志体，不进表）"],
    ["梨园", "未核", "未核", "—", "no", "no", "0", "0", "0", "—", "—", "none",
     "「梨园」在州内同名村不止一处，未见村志；不按县名推村名"],
]

# ---------------------------------------------------------------- no-access
# na_id, item, place, year, where_seen, reason, tried, status
NA = [
    ["NA20-01", "挖色镇志", "大理市挖色镇", "2021", "历史仓库 lscangku.com 书目页",
     "付费（PDF ¥17）＋纸本", "书目页、内容简介、出版新闻（大理融媒 2022-07-30）", "paid"],
    ["NA20-02", "剑川沙溪古镇二十年图志", "剑川县沙溪镇", "2021", "国家出版发行信息平台 书目百科",
     "纸本（孔网 ¥456.87），无电子正文", "全目录、内容提要、孔网书页", "print_only"],
    ["NA20-03", "金星村志", "大理市", "2004", "历史仓库 lscangku.com 书目页",
     "付费＋需站点账号", "书目页、凡例", "paid"],
    ["NA20-04", "大波那村志", "祥云县", "2008", "历史仓库 lscangku.com 书目页",
     "付费＋纸本", "书目页、章节目录", "paid"],
    ["NA20-05", "温泉村志", "南涧县拥翠乡温泉村", "2025", "《大理日报》2025-11-26 第 7 版",
     "只有出版消息，无正文、无篇目", "报纸正文（消息全文）、县融媒转载", "news_only"],
    ["NA20-06", "中国名村·云南诺邓／中国名镇·云南喜洲／沙溪／凤羽镇／州城（丛书 5 册）",
     "云龙、大理、剑川、洱源、宾川", "2014—2017", "知识产权出版社书目页、馆藏 OPAC",
     "纸本；丛书非志体", "内容提要、部分册目录", "print_only"],
    ["NA20-07", "云南数字方志馆全库（村志门类）", "全省", "2020—", "dfz.yn.gov.cn/record",
     "平台无村志／乡镇志门类；书页为逐页图像无文本层", "三级目录（省志 14＋68、州县志、其他志书）", "platform_no_village"],
    ["NA20-08", "云南古籍数字图书馆", "全省", "—", "msq.ynlib.cn", "馆藏为古籍旧志，检索无村志",
     "站内首页与馆藏统计（3865 部）", "platform_no_village"],
    ["NA20-09", "Internet Archive（archive.org）全站检索", "—", "—", "archive.org advancedsearch",
     "网络不可达（curl 两次 30—40 s 超时，000）", "两次 GET，均连接超时", "unreachable"],
    ["NA20-10", "维基共享资源（Commons）其他云南村志扫描", "—", "—", "commons.wikimedia.org API",
     "除周城志稿外无第二部云南村志；日文 NDL 村志不属云南",
     "依次检索 村志／SSID 云南／喜洲／双廊／诺邓／挖色／萂村 等 10 组词", "absent"],
    ["NA20-11", "洱源／剑川／鹤庆县政协文史资料（服饰篇）", "洱源、剑川、鹤庆", "—", "公开检索",
     "未见任何在线正文或篇目；检索无结果", "两轮中文检索（含 pdf 词）", "absent"],
]


def w(name, rows, header):
    path = os.path.join(HERE, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(header)
        cw.writerows(rows)
    print("wrote %-28s %d rows" % (name, len(rows)))


def csvs():
    w("gazetteer-sources.csv", SOURCES,
      ["gz_id", "name", "level", "place", "editor", "publisher", "year", "isbn", "pub_type",
       "url", "access", "access_note", "dup_of", "grade", "used_for"])
    w("sentence-passages.csv", SP,
      ["row_id", "village", "county", "township", "gz_id", "chapter", "book_page", "pdf_page",
       "quote", "category", "level", "quant_flag", "quant_value", "quant_unit", "dup_of", "note"])
    w("by-village.csv", BY_VILLAGE,
      ["village", "county", "township", "gazetteer", "gazetteer_exists", "body_readable",
       "sentences", "clothing_sentences", "quant_sentences", "level", "best_grade", "status", "note"])
    w("no-access.csv", NA,
      ["na_id", "item", "place", "year", "where_seen", "reason", "tried", "status"])


def report():
    def table(header, rows, cls="", nw=()):
        h = "".join("<th>%s</th>" % html.escape(x) for x in header)
        body = ""
        for r in rows:
            body += "<tr>" + "".join(
                '<td class="nw">%s</td>' % html.escape(str(x)) if i in nw
                else "<td>%s</td>" % html.escape(str(x))
                for i, x in enumerate(r)) + "</tr>\n"
        return ('<div class="scroll"><table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
                % (cls, h, body))

    src_rows = [[s[0], s[1], s[2], s[3], s[5], s[6], s[10]] for s in SOURCES]
    sp_rows = [[p[0], p[1], p[4], "%s（PDF %s）" % (p[6], p[7]), p[8], p[9], p[10], p[12], p[13]]
               for p in SP]
    bv_rows = BY_VILLAGE
    na_rows = NA

    full = sum(1 for s in SOURCES if s[10] == "full_scan")
    paid = sum(1 for s in SOURCES if s[10] == "paid")
    doc = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>R20 村志／乡镇志 · 检索报告</title>
<style>
:root{--ink:#1b1b1b;--mut:#666;--line:#d8d2c4;--bg:#faf7f0;--acc:#8c1d1d}
*{box-sizing:border-box}
body{margin:0;padding:32px 24px 64px;background:var(--bg);color:var(--ink);
 font:16px/1.7 "Songti SC","Noto Serif SC",serif;max-width:1180px;margin:0 auto}
h1{font-size:28px;line-height:1.3;margin:0 0 4px;letter-spacing:.04em}
.sub{color:var(--mut);font-size:14px;margin-bottom:28px}
h2{font-size:20px;margin:44px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
p{margin:10px 0}
.kpis{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0 8px}
.kpi{flex:1 1 150px;border:1px solid var(--line);background:#fff;padding:12px 14px}
.kpi b{display:block;font-size:24px;line-height:1.2}
.kpi span{font-size:13px;color:var(--mut)}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);background:#fff}
table{border-collapse:collapse;width:100%%;font-size:14px}
th,td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
th{background:#f2ece0;font-weight:600;white-space:nowrap}
td.q{min-width:320px}
td.nw{white-space:nowrap}
.q-table td{min-width:74px}
.q-table td:nth-child(4){min-width:160px}
.tag{display:inline-block;font-size:12px;padding:1px 6px;border:1px solid var(--line);color:var(--mut)}
.note{font-size:13px;color:var(--mut)}
@media (max-width:430px){body{padding:20px 14px 48px}h1{font-size:22px}}
</style></head><body>
<h1>村志、乡镇志、自然村简志</h1>
<div class="sub">大理白族自治州 · R20 新源类试点 · 2026-12-26 · 分支 <code>atlas-r20-film</code> ·
 手机端表格可横向滑动</div>

<div class="kpis">
  <div class="kpi"><b>%(n_src)d</b><span>盘点出版物／平台</span></div>
  <div class="kpi"><b>%(n_full)d</b><span>读到正文</span></div>
  <div class="kpi"><b>%(n_sp)d</b><span>原句（净新 %(n_net)d）</span></div>
  <div class="kpi"><b>%(n_cloth)d</b><span>服饰句</span></div>
  <div class="kpi"><b>%(n_quant)d</b><span>定量句</span></div>
  <div class="kpi"><b>1</b><span>落村（周城）</span></div>
  <div class="kpi"><b>%(n_na)d</b><span>读不到</span></div>
  <div class="kpi"><b>0</b><span>净新图幅</span></div>
</div>
<p class="note">strict = 0，publishable = 0；只用 evidence_grade。唯一可读来源与前批 LS06 同源（dup），
本批取的是前批未取的「服饰」章节，故句子净新、来源不净新。</p>

<h2>一、来源台账 · gazetteer-sources.csv</h2>
%(t_src)s

<h2>二、服饰／族属／数量原句 · sentence-passages.csv</h2>
<p class="note">定量句的 <code>dup_of</code> 指回母句，避免把一句数成两处；尺值一律不折算。</p>
%(t_sp)s

<h2>三、逐村 · by-village.csv</h2>
%(t_bv)s

<h2>四、读不到 · no-access.csv</h2>
%(t_na)s

<p class="note">403／429／验证码：本轮未遇。仅 archive.org 连接超时（000），如实记 unreachable 后停手。</p>
</body></html>""" % dict(
        n_src=len(SOURCES), n_full=full, n_sp=len(SP),
        n_net=sum(1 for p in SP if not p[14]),
        n_cloth=sum(1 for p in SP if p[9] == "服饰"),
        n_quant=sum(1 for p in SP if p[11] == "yes"),
        n_na=len(NA),
        t_src=table(["id", "名称", "层级", "地点", "出版方", "年份", "可达状态"], src_rows, "q-table", (0, 2, 5, 6)),
        t_sp=table(["id", "村", "来源", "书页", "原句", "类", "层级", "定量值", "单位"], sp_rows, "q-table", (0, 1, 2, 3, 5, 6, 7, 8)),
        t_bv=table(["村", "县", "乡镇", "志书", "有", "可读", "句", "服饰", "定量", "层级", "级", "状态"], bv_rows, "q-table", (0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11)),
        t_na=table(["id", "条目", "地点", "年", "何处见到", "读不到的原因", "试过什么", "状态"], na_rows, "q-table", (0, 3, 7)),
    )
    os.makedirs(VER, exist_ok=True)
    with open(os.path.join(VER, "report.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    print("wrote verify/report.html")


if __name__ == "__main__":
    csvs()
    report()
