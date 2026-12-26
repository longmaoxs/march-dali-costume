#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""atlas-texts-r20-county-cloth 的唯一数据源。

    python3 make_tables.py all        # 生成全部 CSV + verify/report.html
    python3 make_tables.py src|cloth|quota|sales|exec|nosrc|html

列约定见 README.md。所有原文逐字抄录，不改字、不补字；方括号内为本次加注。
"""

import csv
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 来源台账
SOURCES = [
    dict(source_id="CC01", name="洱海区域城镇经济的发展（《洱海区域古代城市体系研究》第五章第四节）",
         author_publisher="吴晓亮（云南大学）／墨客网转载，随文附注引康熙《剑川州志》、咸丰《邓川州志》、光绪《浪穹县志略》、《大理县志稿》、民国《新纂云南通志》",
         type="学术专著章节（网络转载，含原书脚注编号与卷次）", year="2017",
         url="https://www.mokecn.com/culture/info_15242.html",
         locator_note="第五章第四节「（二）商品种类、数量的增多和商品流通范围的扩大」及「2．次中心区的城市手工业」；页末注【8】光绪《浪穹县志》卷2、【9】咸丰《邓川州志》卷3、卷4、【40】咸丰《邓川州志》卷4、【41】康熙《剑川州志》卷16、【42】光绪《浪穹县志略》卷2、【43】《大理县志稿》卷6、【44】民国《新纂云南通志》卷142《棉织》",
         grade="B", status="ok",
         used_for="剑川、洱源（浪穹、邓川）、鹤庆、云龙的清代纺织记载与「不兴纺织」「购之磬上」原文"),
    dict(source_id="CC02", name="近代云南植棉运动失败原因初探",
         author_publisher="云南农业大学学报（社会科学）", type="学术论文 PDF", year="2019",
         url="https://xb.ynau.edu.cn/jwk_sk/cn/article/pdf/preview/10.3969/j.issn.1004-390X(s).201910001.pdf",
         locator_note="「（一）金沙江流域的河谷地区」节；引 1920 年云南省实业厅调查、1937 年冯泽芳迤西考察、1933—1935 年省立棉场调查",
         grade="B", status="ok",
         used_for="宾川植棉面积、棉户数、牛井坝中心地位；金沙江流域宜棉县名单（鹤庆、宾川在列）"),
    dict(source_id="CC03", name="民国时期云南农业推广的成就与经验",
         author_publisher="湖南农业大学学报（社会科学版）", type="学术论文 PDF", year="2012",
         url="https://skxb.hunau.edu.cn/hnnydxxbsk/article/pdf/201206015",
         locator_note="「二、建立农业实验及推广体系／1. 农事、棉业等试验场（所）」；注〔7〕",
         grade="B", status="ok",
         used_for="1933 年云南省棉业试验场设于宾川县牛井街、收官田四十亩"),
    dict(source_id="CC04", name="兰坪县 2019 年度民族文化项目建设公示",
         author_publisher="兰坪白族普米族自治县民族宗教事务局", type="政府公开文件", year="2019",
         url="https://www.lanping.gov.cn/xxgk/K39591712/info/2019-115757.html",
         locator_note="「二、兰坪县普米族纺织技艺保护传承」第 4 条建设内容",
         grade="A", status="ok",
         used_for="兰坪县普米族纺织技艺传习车间的羊毛加工／纺线／纺织分区与古法纺织普查"),
    dict(source_id="CC05", name="兰坪兔峨乡：藏在「毯」中的传承 织进「包」里的文化",
         author_publisher="怒江大峡谷网（转学习强国怒江学习平台）", type="新闻报道", year="2024",
         url="https://www.nujiang.cn/2024/0327/154862.html",
         locator_note="正文第 2—4 段，兔峨乡永福社区",
         grade="C", status="ok",
         used_for="兰坪兔峨乡以腰机织布的现状（乡镇级）"),
    dict(source_id="CC06", name="象图乡象图村：百年古村绘就乡村振兴新图景",
         author_publisher="剑川县人民政府", type="政府网站报道", year="2026",
         url="http://www.jianchuan.gov.cn/jcxrmzf/c102421/pc/content/2077684199530221568/content_2077684199530221568.html",
         locator_note="正文第 3 段及村支书李春海引语",
         grade="A", status="ok",
         used_for="剑川县象图乡象图村手工麻布「十五六道工序」至今流传（村级）"),
    dict(source_id="CC07", name="云南鹤庆舒氏家族的兴衰之路",
         author_publisher="新浪博客「大理阿成」转载", type="网络转载（转引地方文史叙述）", year="2014",
         url="https://blog.sina.com.cn/s/blog_130cf963d0102v7nd.html",
         locator_note="第 3—4 段，述 1886 年丁槐家族引进机械织纱、兴盛和赊纱收布",
         grade="C", status="ok",
         used_for="鹤庆土布业的技术来源（机械织纱、赊纱收布）、鹤庆为云南四大土布基地之说"),
    dict(source_id="CC08", name="穿越回八十年前，大理鹤庆白族的人生百态",
         author_publisher="今日头条「大水渼夜谭」", type="网络转载（转引《鹤庆文史资料》第一辑）", year="2023",
         url="http://m.toutiao.com/group/7202079926055928357/",
         locator_note="第 16 条「瓷器」前后段，引《鹤庆文史资料》第一辑「后期，呈德祥（施博夫）、段启鹏、段建石几家又引进小铁机织布」",
         grade="C", status="ok",
         used_for="鹤庆土布品质民谚、小铁机织布、织袜与染布业（县级）"),
    dict(source_id="CC09", name="光绪《鹤庆州志》影印本（卷八、卷十四至卷三十）",
         author_publisher="云南省地方志编纂委员会办公室·云南数字方志馆（云南省图书馆藏本）", type="古籍影印（图像，无文本层）", year="清光绪",
         url="https://dfz.yn.gov.cn/portal/sj/record/main/literature/detail?id=b0316d1dbd1849fc97b0df8eb71d1904",
         locator_note="卷八（b0316d1d…）、卷十四至十八（c700f384…）、卷十九至二十（86d58985…）、卷二十一至二十三（271abb39…）、卷二十四至二十五（2034907e…）、卷二十六至三十（860adb51…）；平台仅开放逐页图像，无目录正文",
         grade="A", status="image_only_spa404",
         used_for="鹤庆清代州志条目结构核验；正文未能逐页转录，故不据此立论"),
    dict(source_id="CC10", name="中央人民政府政务院关于实行棉布计划收购和计划供应的命令",
         author_publisher="政务院第 224 次政务会议通过；广东省人民政府公报转载", type="法规原文", year="1954",
         url="http://www.gd.gov.cn/zwgk/gongbao/1954/9/content/mpost_3353412.html",
         locator_note="第一条（未设花纱布公司地区由供销合作社办理）、第四条（分区、定量、凭证供应）、第五条（定量由各省规定）",
         grade="A", status="ok",
         used_for="县级只是执行层的制度依据"),
    dict(source_id="CC11", name="关于工业品优先供应农村、加强下乡工业品计划管理的若干规定（商业部、供销合作总社）",
         author_publisher="商业部、中华全国供销合作总社；北大法宝收录", type="部门规章原文", year="1980 年代",
         url="https://law.pkulaw.com/Readbugui/b0312313876eb4d6bdfb.html",
         locator_note="第四条：单列批发给供销社的计划品种十六种，含棉布、涤棉布、中长纤维布",
         grade="A", status="ok",
         used_for="县级供销社作为棉布下乡唯一计划通道的制度依据"),
    dict(source_id="CC12", name="计划经济时期农村代购代销店问题探析",
         author_publisher="当代中国研究所·国史网", type="学术论文", year="2023",
         url="http://hprc.org.cn/gsyj/jjs/hyyxs/202307/t20230719_5669160.html",
         locator_note="「（二）农村代购代销店的经营范围」段，引代购代销员回忆",
         grade="B", status="ok",
         used_for="村一级代销店「按人头代发计划供应的布票、棉线票、棉絮票」"),
    dict(source_id="CC13", name="民族贸易暖民心",
         author_publisher="中共云南省委党史研究室·云南党史网", type="党史专题文章", year="2025",
         url="http://www.ynds.yn.gov.cn/html/weiraozhongxinfuwudaju/2025/5/19/e01e944c-8698-4eac-b221-25ec5c378adf.html",
         locator_note="第 3—5 段，1952 年云南省委规定与边疆各县民族贸易公司",
         grade="B", status="ok",
         used_for="云南边疆县（含兰坪）由民族贸易公司承担生活必需品供应的省级安排"),
    dict(source_id="CC14", name="兰坪白族普米族自治县志·商业志目录",
         author_publisher="历史仓库（lscangku.com）书目页", type="书目信息（仅目录，正文付费未购）", year="2003",
         url="https://lscangku.com/book_detail?id=31362",
         locator_note="「第四章 日用消费品购销／第一节 棉针织品」「第二节 日用百货 五金交电」",
         grade="C", status="toc_only_403",
         used_for="证明兰坪县志确有「棉针织品」专节；正文未取得，不据此立论"),
    dict(source_id="CC15", name="剑川县供销合作社志目录",
         author_publisher="历史仓库（lscangku.com）书目页", type="书目信息（仅目录，正文付费未购）", year="1991",
         url="https://lscangku.com/book_detail?id=59619",
         locator_note="「第四章 对私营商业、手工业的社会主义改造／第一节 …二、统购统销后农村市场及私营商业状况」",
         grade="C", status="toc_only_403",
         used_for="剑川县级执行层章节存在性；正文未取得"),
    dict(source_id="CC16", name="洱源县志目录",
         author_publisher="历史仓库（lscangku.com）书目页", type="书目信息（仅目录，正文付费未购）", year="1996",
         url="https://lscangku.com/book_detail?id=25553",
         locator_note="「卷十八 商业」「卷十七 粮油」等卷目",
         grade="C", status="toc_only_403",
         used_for="洱源县志商业卷存在性；正文未取得"),
    dict(source_id="CC17", name="宾川县志目录",
         author_publisher="历史仓库（lscangku.com）书目页", type="书目信息（仅目录，正文付费未购）", year="1990 年代",
         url="https://www.lscangku.com/book_detail?id=13009",
         locator_note="「商业志／第二节 集体商业 一 供销合作社」「购进／销售」",
         grade="C", status="toc_only_403",
         used_for="宾川县志商业志章节结构；正文未取得"),
    dict(source_id="CC18", name="鹤庆县志目录",
         author_publisher="历史仓库（lscangku.com）书目页", type="书目信息（仅目录，正文付费未购）", year="1990 年代",
         url="https://lscangku.com/book_detail?id=49043",
         locator_note="「第十章 商业／第三节 商品购销」",
         grade="C", status="toc_only_403",
         used_for="鹤庆县志商业章结构；正文未取得"),
    dict(source_id="CC19", name="云龙县志（1992 版）著录信息",
         author_publisher="县志馆（xianzhiguan.com）书目页", type="书目信息（仅著录，正文付费未购）", year="1992",
         url="https://www.xianzhiguan.com/fangzhi/18241.html",
         locator_note="「XFZ40946.云龙县志 1992版.pdf」条",
         grade="C", status="toc_only_403",
         used_for="云龙县志 1992 版存在性与 ISBN 线索；正文未取得"),
    dict(source_id="CC20", name="剑川县马登供销社有限公司等基层社工商登记",
         author_publisher="企查查／水滴信用／启信宝（国家企业信用信息公示系统转载）", type="工商登记（转载）", year="2026",
         url="https://m.qcc.com/firm/0b0d87329ef08f9f7a71e20ca4236f34.html",
         locator_note="剑川：马登（qcc 0b0d8732…）、沙溪（shuidi 0ffc3d42…）、羊岑（shuidi 353dbf33…）、甸南（qcc ed4515f9…）、弥沙下登综合服务社（shuidi 2a0d7d7d…）",
         grade="C", status="ok_bot567",
         used_for="剑川 5 个乡镇基层社现营「针织品／针纺织品」；弥沙下登综合服务社营业期限起 1952-03-01"),
    dict(source_id="CC21", name="洱源供销东方商号物流配送有限公司等工商登记",
         author_publisher="企查查（国家企业信用信息公示系统转载）", type="工商登记（转载）", year="2026",
         url="https://m.qcc.com/firm/5889dfe2c9a36de390834ebdcfeb415d.html",
         locator_note="洱源县三营镇勋庄；另洱源县供销合作社联合社（g643fe73…）、凤羽训珍商店（fe3cb8e0…）",
         grade="C", status="ok_bot567",
         used_for="洱源乡镇层供销系统经营针织品的登记痕迹"),
    dict(source_id="CC22", name="鹤庆县松桂供销合作社工商登记",
         author_publisher="企查查（国家企业信用信息公示系统转载）", type="工商登记（转载）", year="2026",
         url="https://m.qcc.com/firm/d5d1f569b8486f9b22722eab76b9a1a5.html",
         locator_note="松桂镇；经营范围首列「百货、针纺织品」",
         grade="C", status="ok_bot567",
         used_for="鹤庆松桂镇基层社经营针纺织品（乡镇级）"),
    dict(source_id="CC23", name="云龙县供销合作社长新综合服务社等工商登记",
         author_publisher="企查查／启信宝（国家企业信用信息公示系统转载）", type="工商登记（转载）", year="2026",
         url="https://m.qcc.com/firm/2b008cad1dc5ce3dc2e1c222494cc44d.html",
         locator_note="长新乡（qcc 2b008cad…）、团结（qcc 9ed44a37…）、诺邓镇盛龙社有资产（qixin cf29414c…）",
         grade="C", status="ok_bot567",
         used_for="云龙县乡两级供销社经营针纺织品（乡镇级／县级公司）"),
    dict(source_id="CC24", name="宾川县古底、宾居、力角、大营、牛井供销社工商登记",
         author_publisher="启信宝／企查查／水滴信用（国家企业信用信息公示系统转载）", type="工商登记（转载）", year="2026",
         url="https://www.qixin.com/company/82665851-b40a-4ad2-8f39-55ee9d56e7db",
         locator_note="古底（qixin 82665851…）、宾居（qcc a9385cd2…）、力角（shuidi 00d92bca…）、大营（shuidi 7c021208…）、牛井（shuidi 29d47222…）",
         grade="C", status="ok_bot567",
         used_for="宾川 5 个乡镇基层社经营针纺织品；大营第一综合服务社曾用名「鞋帽门市部」"),
    dict(source_id="CC25", name="兰坪县金顶、石登、中排供销有限责任公司工商登记",
         author_publisher="爱企查／水滴信用（国家企业信用信息公示系统转载）", type="工商登记（转载）", year="2026",
         url="https://shuidi.cn/company-0fcb03f36099778916fc617472dfbbf8.html",
         locator_note="金顶镇文兴街、石登乡石登街、中排乡中排街，均 2004 年改制登记",
         grade="C", status="ok_bot567",
         used_for="兰坪三乡镇供销公司经营针纺织品（乡镇级）"),
    dict(source_id="CC26", name="中国居民供应票证（布票定量条目）",
         author_publisher="维基百科条目（转引中共中央 1969 年通知）", type="百科条目", year="2026",
         url="http://www.shturl.cc/3de9ac50ab0365ca056ec903cf40dfd7",
         locator_note="「其它票证」节：1969 年 3 月 4 日中共中央通知，人均棉布定量 16 尺 1 寸",
         grade="C", status="link_dead",
         used_for="全国口径对照，不进本地列"),
    dict(source_id="CC27", name="宾川县大营镇宝丰寺村傈僳族火草布（传承人谷秀峰）",
         author_publisher="全国党媒信息公共平台／搜狐转载", type="新闻报道", year="2025",
         url="https://www.hubpd.com/hubpd/rss/zaker/index.html?contentId=3746994889976843206",
         locator_note="「开屏人物｜火草成衣，指尖生花」正文第 3—5 段",
         grade="C", status="ok",
         used_for="宾川大营镇宝丰寺村火草布织造（村级，非棉）"),
]

# ---------------------------------------------------------------- 县内布类记载
CLOTH_COLS = ["row_id", "county", "township", "village", "level", "period", "topic",
              "statement", "quote", "source_id", "locator", "is_local",
              "evidence_grade", "note", "dup_of"]

CLOTH = [
    dict(row_id="CC-C01", county="剑川", township="", village="", level="县（州）", period="清康熙",
         topic="织布业之有", statement="康熙《剑川州志》记纺织为「兴利之大者」，说明清初剑川已有成规模的家庭纺织。",
         quote="康熙年间的剑川纺织已经是「兴利之大者」",
         source_id="CC01", locator="注【41】康熙《剑川州志》卷16（转引，原书卷次已注，页码未核）",
         is_local="yes", evidence_grade="B",
         note="转引自学术专著；原文四字为专著引号内直引，可信度高于一般转述，但未见原书影印", dup_of=""),
    dict(row_id="CC-C02", county="剑川", township="", village="", level="县（州）", period="清初",
         topic="棉店与商品布", statement="清初有人「开棉店，兴纺织」，棉纺织品成为剑川州商品大宗——布是买来卖的商品，不只是自织自用。",
         quote="清朝初年，有人「开棉店，兴纺织」，使棉纺织品又成为剑川州的商品大宗。",
         source_id="CC01", locator="第五章第四节「（二）商品种类、数量的增多…」；「开棉店，兴纺织」为引号内直引",
         is_local="yes", evidence_grade="B",
         note="「开棉店」指向棉纱／棉花贸易，说明剑川织布依赖输入原料", dup_of=""),
    dict(row_id="CC-C03", county="剑川", township="", village="", level="县（州）", period="清",
         topic="手工业不足以养人", statement="剑川「工多而值寡」，手艺人「仰食他邦者十之八九」，纺织属副业而非支柱。",
         quote="故文献记载是「工多而值寡」，使得「仰食他邦者十之八九」。",
         source_id="CC01", locator="第五章第四节「3．边缘区城镇手工业」首段",
         is_local="yes", evidence_grade="B",
         note="解释为何剑川布业记载少而木石匠记载多", dup_of=""),
    dict(row_id="CC-C04", county="剑川", township="象图乡", village="象图村", level="村", period="2026（现状）",
         topic="手工麻布", statement="象图村至今保留十五六道工序的手工麻布织造，原料为麻，非棉。",
         quote="传承十五六道工序的手工麻布……「传统的手工织布至今依然流传，织出的麻布精细精致、经久耐用」",
         source_id="CC06", locator="正文第 3 段、村支书李春海引语",
         is_local="yes", evidence_grade="A",
         note="村级；麻布不等于棉布，只证明「本村织布」这一事实仍在", dup_of=""),
    dict(row_id="CC-C05", county="洱源", township="邓川", village="", level="县（州）", period="清咸丰前后—19 世纪末",
         topic="不兴纺织", statement="邓川州至 19 世纪末仍「不兴纺织」，是洱海区域内的纺织空白点。",
         quote="在19世纪末的时候，云南许多地方的纺织业都开始有所发展，但邓川州仍然「不兴纺织」就说明此",
         source_id="CC01", locator="注【9】咸丰《邓川州志》卷3、卷4（转引，卷次已注，页码未核）",
         is_local="yes", evidence_grade="B",
         note="与相邻的浪穹（今洱源县城）形成同县内一有一无的对照", dup_of=""),
    dict(row_id="CC-C06", county="洱源", township="邓川", village="", level="县（州）", period="清咸丰前后",
         topic="棉布全靠输入", statement="邓川所需棉布「皆购之磬上」，棉价高至一亩粮入方能购布三匹——布是买来的。",
         quote="人们所需棉布「皆购之磬上」。据记载，当时的棉价比较高，几乎一亩粮食的收人才能购棉布三匹",
         source_id="CC01", locator="注【40】咸丰《邓川州志》卷4",
         is_local="yes", evidence_grade="B",
         note="「磬上」当指洱海东岸挖色一带集市；原文用「收人」，疑为「收入」之讹，照录不改", dup_of=""),
    dict(row_id="CC-C07", county="洱源", township="浪穹（今茈碧湖镇一带）", village="", level="县（州）", period="清光绪前后",
         topic="纺织渐兴", statement="浪穹县「纺织之利亦渐兴」，与邓川的「不兴纺织」同期并存。",
         quote="光绪年前后浪穹县也有「纺织之利亦渐兴」的记载",
         source_id="CC01", locator="注【42】光绪《浪穹县志略》卷2（注【8】作光绪《浪穹县志》卷2）",
         is_local="yes", evidence_grade="B",
         note="两处脚注书名略异（《浪穹县志》／《浪穹县志略》），原书未核，标为待核", dup_of=""),
    dict(row_id="CC-C08", county="鹤庆", township="", village="", level="县（府）", period="清康熙",
         topic="府志物产无手工业品", statement="康熙《鹤庆府志》卷十二《物产》只列农产品，看不到手工业产品记录——清代前期鹤庆州志层面没有「布」的位置。",
         quote="在清朝康熙《鹤庆府志》卷十二《物产》里，除了农产品外看不到鹤庆府的手工业产品记录。",
         source_id="CC01", locator="第五章第四节「3．边缘区城镇手工业」",
         is_local="yes", evidence_grade="B",
         note="否定性证据：不能据此说鹤庆不织布，只能说州志物产不载", dup_of=""),
    dict(row_id="CC-C09", county="鹤庆", township="", village="", level="县", period="1886—民国",
         topic="土布业的技术来源", statement="1886 年丁槐家族自四川引入机械织纱，舒氏兴盛和请师傅教民织土布、赊纱收布，鹤庆城乡「机杼之声相闻」。",
         quote="1886年，丁槐家族从四川引进了机械织纱技术，舒氏家族商号又对手工纺纱技术进行了改良，并从外地聘请师傅教百姓织土布……一时间鹤庆城乡「机杼之声相闻」",
         source_id="CC07", locator="第 3—4 段",
         is_local="yes", evidence_grade="C",
         note="网络转载的地方文史叙述，未见原始刊物；「机杼之声相闻」是套语，宜作旁证", dup_of=""),
    dict(row_id="CC-C10", county="鹤庆", township="", village="", level="县", period="1886—民国",
         topic="赊纱收布（包买制）", statement="无钱进货的织户可从兴盛和赊纱，织完以土布返销商号——鹤庆土布是包买制下的商品生产。",
         quote="没有钱进货的百姓可从兴盛和商号赊货，等织完后又将土布返销兴盛和商号",
         source_id="CC07", locator="第 3 段",
         is_local="yes", evidence_grade="C",
         note="与周城 1980 年代扎染「来料加工」形态可比，但一为纱、一为布", dup_of=""),
    dict(row_id="CC-C11", county="鹤庆", township="", village="", level="县", period="民国",
         topic="土布口碑与四大基地之说", statement="民谚「鹤庆布破一洞，洋布破一路」；鹤庆被称为云南四大土布基地之一。",
         quote="鹤庆土布质量好，闻名各地，民间说：「鹤庆布破一洞，洋布破一路，破一洞犹可缝，破一路不可缝」",
         source_id="CC08", locator="第 16 条后段（引《鹤庆文史资料》）",
         is_local="yes", evidence_grade="C",
         note="「四大土布基地」为博客表述，未见统计来源，入 C", dup_of=""),
    dict(row_id="CC-C12", county="鹤庆", township="", village="", level="县", period="民国",
         topic="小铁机与织袜染布", statement="鹤庆后期引进小铁机织布，城内另有以织袜为业者，织布织袜之盛带动染布业。",
         quote="后期，呈德祥（施博夫）、段启鹏、段建石几家又引进小铁机织布。……织布、织袜业的兴盛，还带动了染布业的兴盛",
         source_id="CC08", locator="第 16 条前段（引《鹤庆文史资料》第一辑）",
         is_local="yes", evidence_grade="C",
         note="「小铁机」是土机向机织过渡的物证，与大理坝区「川人来榆设机授徒」可对照", dup_of=""),
    dict(row_id="CC-C13", county="鹤庆", township="六合乡", village="（白依人村寨）", level="村", period="20 世纪至今",
         topic="火草布与麻布", statement="六合乡白依人绩麻、纺线、采火草，以火草与苎麻织火草布，属非棉织物。",
         quote="他们绩麻、纺线、采火草，以火草和苎麻为原料……纺织火草布，缝制火草衣",
         source_id="CC08", locator="同篇「白依人的火草衣」节（新浪博客同题文互见）",
         is_local="yes", evidence_grade="C",
         note="与宾川傈僳族火草布同技异族，可作「本县织不织布」的非棉答案", dup_of=""),
    dict(row_id="CC-C14", county="宾川", township="牛井、宾东、宾西、平川、宾居、炼洞", village="", level="县", period="1920",
         topic="植棉面积与棉户", statement="1920 年云南省实业厅调查：宾川宾东、宾西、牛东、牛西、平川、宾居县城、炼洞等处植棉七万余亩，种棉之户约一千五百户。",
         quote="据1920年云南省实业厅调查，在宾东、宾西、牛东、牛西、平川、宾居县城，炼洞等处，植棉之田有七万余亩，种棉之户约一千五百户。",
         source_id="CC02", locator="「（一）金沙江流域的河谷地区」节",
         is_local="yes", evidence_grade="B",
         note="宾川是本州唯一有县级植棉亩数的县；棉产本地，布则另论", dup_of=""),
    dict(row_id="CC-C15", county="宾川", township="牛井坝", village="", level="县", period="1937",
         topic="迤西棉产中心", statement="冯泽芳 1937 年考察：迤西棉产以宾川最多，宾川又以牛井坝为中心，牛井附近当年植棉六千亩以上。",
         quote="「迤西棉产以宾川县为最多，而宾川县又以牛井坝为中心。据省立棉场之调查，牛井附近本年植棉面积有六千亩以上」",
         source_id="CC02", locator="同节，引冯泽芳 1937 年迤西考察",
         is_local="yes", evidence_grade="B",
         note="与 1920 年七万余亩差距大，两者口径不同（全县宜棉田／当年实播），不可直接相减", dup_of=""),
    dict(row_id="CC-C16", county="宾川", township="牛井街", village="", level="县", period="1933—1935",
         topic="省立棉业试验场设于县内", statement="1933 年云南省实业厅在宾川牛井街筹建棉业试验场，收官田四十亩；1935 年改名云南省第一棉业试验场。",
         quote="1933年10月，云南省实业厅筹建棉业试验场，选场址于宾川县牛井街，收官田40亩。1934年3月，成立云南省棉业试验场……1935年……将场名更为云南省第一棉业试验场。",
         source_id="CC03", locator="「二、建立农业实验及推广体系／1.」段，注〔7〕",
         is_local="yes", evidence_grade="B",
         note="省级机构落在县内，属「县内的省级执行点」，不是县级自办", dup_of=""),
    dict(row_id="CC-C17", county="宾川", township="大营镇", village="宝丰寺村", level="村", period="20 世纪至今",
         topic="火草布（非棉）", statement="宝丰寺村傈僳族以麻线为经、火草线作纬织火草布，传承人谷秀峰 2020 年列为州级代表性传承人。",
         quote="过去，还以麻线为经、火草线作纬纺织火草布，来增加布料的韧性。家住大理州宾川县大营镇宝丰寺村的谷秀峰……2020年12月，她被大理州政府公布为火草纺织制作技艺（傈僳族火草布制作技艺）代表性传承人。",
         source_id="CC27", locator="正文第 2—3 段",
         is_local="yes", evidence_grade="C",
         note="村级；证明宾川有织布传统，但所织非棉", dup_of=""),
    dict(row_id="CC-C18", county="云龙", township="", village="", level="县（州）", period="明清",
         topic="手工业结构以矿盐为主", statement="云龙州明清手工业以铜、银、铁、盐为支柱，区域手工业叙述中未见纺织一项。",
         quote="明清以后，边缘区城镇的手工业有发展，尤以云龙为代表，其铜、银、铁等金属矿业的兴起不仅成为云龙州蓬勃兴起的重要原因",
         source_id="CC01", locator="第五章第四节「3．边缘区城镇手工业」",
         is_local="yes", evidence_grade="B",
         note="否定性证据；作者列云龙物产时未及布，不能反证无布", dup_of=""),
    dict(row_id="CC-C19", county="兰坪", township="", village="", level="县", period="20 世纪至今",
         topic="麻布与羊毛织物", statement="兰坪普米族妇女「普遍穿麻布或毛线裙子」，衣料以自纺麻布与氆氇为主，棉布绸缎为「细布」，旧时只用于寿衣、嫁妆与礼服。",
         quote="兰坪普米妇女服饰受当地白族影响较深，普遍穿麻布或毛线裙子",
         source_id="CC05", locator="转述段（该篇另引《云南通志》「衣布有粗布：自纺的麻布和氆氇，细布：内地产的棉布和绸缎」）",
         is_local="yes", evidence_grade="C",
         note="「细布＝内地棉布」是兰坪棉布来源的间接证据：棉布靠输入，本地织麻", dup_of=""),
    dict(row_id="CC-C20", county="兰坪", township="兔峨乡", village="永福社区", level="乡镇", period="2024",
         topic="腰机织布现状", statement="兔峨乡妇女以腰机（便携简易织机）织布，原料为彩线，产品为毯、包等。",
         quote="在兰坪县兔峨乡最常见的织布方式便是利用腰机作为织布工具、搭配彩线",
         source_id="CC05", locator="正文第 2—3 段",
         is_local="yes", evidence_grade="C",
         note="乡镇级；证明织布技术在兰坪未断，但不涉及棉布定量", dup_of=""),
    dict(row_id="CC-C21", county="兰坪", township="", village="", level="县", period="2019",
         topic="古法纺织普查与车间", statement="县民宗局项目建羊毛加工、纺线、纺织三个车间，并组调查组逐村逐人建档，梳理白族、普米族、傈僳族等纺织技艺。",
         quote="其中建传统羊毛加工车间30㎡、纺线车间20 ㎡、纺织车间30㎡……形成图文并茂的兰坪县民间古法纺织技艺调查报告，罗列到村到人基本档案。",
         source_id="CC04", locator="「二、兰坪县普米族纺织技艺保护传承」第 4 条",
         is_local="yes", evidence_grade="A",
         note="县级政府文件，是本轮六县中唯一 A 级纺织类原文", dup_of=""),
]

# ---------------------------------------------------------------- 定量
QUOTA_COLS = ["quota_id", "scope", "level", "period", "quota_value", "unit", "basis",
              "quote", "source_id", "locator", "is_local", "evidence_grade", "note", "dup_of"]

QUOTA = [
    dict(quota_id="CQ20-01", scope="全国（城市与农村统一定量）", level="全国", period="1969 年起",
         quota_value="16.1", unit="市尺／人·年", basis="布票（按人，固定定量）",
         quote="1969年3月4日，中共中央发出通知，规定人均棉布定量为16尺1寸。",
         source_id="CC26", locator="「其它票证」节",
         is_local="no", evidence_grade="C",
         note="非本地。仅作省以上定量的时间坐标；百科条目转引，原通知未核", dup_of=""),
    dict(quota_id="CQ20-02", scope="云南省", level="省", period="1950—1970 年代",
         quota_value="15.7", unit="市尺／人·年", basis="布票（不分大人小孩）",
         quote="不分大人小孩，每年每人一丈五尺七寸。",
         source_id="CC26", locator="同上条相邻叙述（本目录前批 LS15 已录）",
         is_local="no", evidence_grade="C",
         note="非本地，且与前批 LS15 同一来源，疑与贵州 1982 年票面混记；本条计 0",
         dup_of="atlas-texts-r20-local-cloth/quota.csv#LQ20-07"),
]

# ---------------------------------------------------------------- 销量
SALES_COLS = ["row_id", "county", "period", "metric", "value", "unit", "quote",
              "source_id", "locator", "is_local", "evidence_grade", "note", "dup_of"]

SALES = []  # 六县均无「棉布销售量」原文，逐县记入 no-source.csv

# ---------------------------------------------------------------- 执行层
EXEC_COLS = ["row_id", "county", "township", "level", "period", "mechanism", "actor",
             "statement", "quote", "source_id", "locator", "evidence_grade", "note", "dup_of"]

EXEC = [
    dict(row_id="CE20-01", county="（全国）", township="", level="中央", period="1954-09-15 起",
         mechanism="统购统销的办理主体", actor="中国花纱布公司／供销合作社",
         statement="未设花纱布公司的地区，棉布统购统销由供销合作社办理——县以下布的入口从一开始就在供销社手里。",
         quote="在中国花纱布公司尙未設立機構的地區，此項統購、統銷工作，由中國花紗布公司委託其他國營商業機構或供銷合作社辦理。",
         source_id="CC10", locator="第一条第二款",
         evidence_grade="A", note="制度依据；解释为何县级材料都指向供销社", dup_of=""),
    dict(row_id="CE20-02", county="（全国）", township="", level="中央", period="1980 年代",
         mechanism="计划品种单列批发", actor="商业部、供销合作总社",
         statement="棉布、涤棉布、中长纤维布被列入「单列批发给供销社」的十六种计划品种，县级商业与供销社须联合编制下达。",
         quote="单列批发给供销社的计划品种，定为自行车、缝纫机、手表、火柴、肥皂、洗衣粉、棉布、涤棉布、中长纤维布、毛线、煤油、铁丝、圆钉、食糖、铁锅、陶瓷饭碗，共十六种。",
         source_id="CC11", locator="第二章 第四条",
         evidence_grade="A", note="县级「布的来路」由这条规定，不是县自定", dup_of=""),
    dict(row_id="CE20-03", county="（全国）", township="", level="村", period="1960—1970 年代",
         mechanism="票证按人头代发", actor="农村代购代销店",
         statement="农村代购代销店为供销社按人头代发计划供应的布票、棉线票、棉絮票——票证的最后一环落在村。",
         quote="他所在的农村代购代销店还要为供销社按人头代发计划供应的布票、棉线票、棉絮票。",
         source_id="CC12", locator="「（二）农村代购代销店的经营范围」段",
         evidence_grade="B", note="原文为全国性论述中的代销员回忆，未指明县；层级记「村」", dup_of=""),
    dict(row_id="CE20-04", county="（云南省）", township="", level="省", period="1952 起",
         mechanism="民族贸易机构", actor="民族贸易公司／民族贸易小组",
         statement="1952 年云南省委规定民族贸易由政府投资，边疆各县陆续成立民族贸易公司与小组，承担生活必需品供应。",
         quote="随后，边疆各县陆续成立了民族贸易公司、民族贸易小组等民贸机构。",
         source_id="CC13", locator="第 4—5 段",
         evidence_grade="B", note="兰坪属边疆民族县，适用此线；但原文未列县名", dup_of=""),
    dict(row_id="CE20-05", county="剑川", township="", level="县", period="1954 后",
         mechanism="县级执行章节", actor="剑川县供销合作社",
         statement="《剑川县供销合作社志》设「统购统销后农村市场及私营商业状况」一节，说明该县把棉布统购统销记在供销社志而非商业志。",
         quote="二、统购统销后农村市场及私营商业状况（《剑川县供销合作社志》第四章第一节）",
         source_id="CC15", locator="目录第 4 章第 1 节第 2 目",
         evidence_grade="C", note="仅有目录，正文付费未购；不得据此引用数字", dup_of=""),
    dict(row_id="CE20-06", county="剑川", township="弥沙乡", level="乡镇", period="1952-03-01 起",
         mechanism="基层社网点", actor="剑川县弥沙供销合作社下登综合服务社",
         statement="弥沙下登综合服务社营业期限自 1952 年 3 月 1 日起算，是剑川现存最早的基层社网点登记。",
         quote="营业期限：1952-03-01 至 无固定期限",
         source_id="CC20", locator="水滴信用「剑川县弥沙供销合作社下登综合服务社」工商信息",
         evidence_grade="C", note="工商登记的营业期限可上溯至 1952 年，与统购统销起点同年，属制度痕迹", dup_of=""),
    dict(row_id="CE20-07", county="剑川", township="马登镇", level="乡镇", period="1998（改制登记）",
         mechanism="基层社经营针纺织品", actor="剑川县马登供销社有限公司",
         statement="马登供销社经营范围含「针织品」，曾用名「剑川县马登供销合作社」。",
         quote="日用百货、日用杂品、针织品、五金家电……",
         source_id="CC20", locator="企查查「剑川县马登供销社有限公司」经营范围",
         evidence_grade="C", note="改制后登记，非当年台账；只证「乡镇社卖布」的延续", dup_of=""),
    dict(row_id="CE20-08", county="剑川", township="沙溪镇", level="乡镇", period="2017 核准",
         mechanism="基层社经营针织品", actor="剑川县沙溪供销合作社",
         statement="沙溪供销合作社（寺登街）经营范围含针织品，成立日期 1990-08-01。",
         quote="日用百货、日用杂品、针织品、五金交电、化工产品、农副产品、其他食品、中西成药",
         source_id="CC20", locator="水滴信用「剑川县沙溪供销合作社」经营范围",
         evidence_grade="C", note="", dup_of=""),
    dict(row_id="CE20-09", county="剑川", township="羊岑乡", level="乡镇", period="1952-03-01 起",
         mechanism="基层社经营针织品", actor="剑川县羊岑供销合作社",
         statement="羊岑供销合作社营业期限亦自 1952 年 3 月 1 日起算，经营针织品。",
         quote="经营范围：百货、副食、针织品、五金交电、化工产品、农药化肥……营业期限：1952-03-01 至 无固定期限",
         source_id="CC20", locator="水滴信用「剑川县羊岑供销合作社」",
         evidence_grade="C", note="与弥沙下登同日，疑同批登记口径，非独立史实", dup_of=""),
    dict(row_id="CE20-10", county="洱源", township="三营镇", level="乡镇", period="2015 起",
         mechanism="供销系统配送", actor="洱源供销东方商号物流配送有限公司",
         statement="洱源供销系统在三营镇设物流配送公司，经营针织品。",
         quote="货物配送、仓储……百货、针织品、五金交电……",
         source_id="CC21", locator="企查查「洱源供销东方商号物流配送有限公司」",
         evidence_grade="C", note="当代主体，与 1950—80 年代布票无直接关系，只证「供销—针织品」的通道延续", dup_of=""),
    dict(row_id="CE20-11", county="鹤庆", township="松桂镇", level="乡镇", period="1990 起",
         mechanism="基层社经营针纺织品", actor="鹤庆县松桂供销合作社",
         statement="松桂供销社 1990 年成立，经营范围首列「百货、针纺织品」。",
         quote="百货、针纺织品、五金、农药、农膜、化肥及其他农业生产资料……",
         source_id="CC22", locator="企查查「鹤庆县松桂供销合作社」经营范围",
         evidence_grade="C", note="股东为鹤庆县供销合作社联合社", dup_of=""),
    dict(row_id="CE20-12", county="云龙", township="长新乡", level="乡镇", period="2000 起",
         mechanism="乡级综合服务社", actor="云龙县供销合作社长新综合服务社",
         statement="长新综合服务社（原长新街日杂门市部）经营针纺织品。",
         quote="日用百货、日用杂品、五金、烟草制品、针纺织品、食盐、烟花爆竹……",
         source_id="CC23", locator="企查查「云龙县供销合作社长新综合服务社」",
         evidence_grade="C", note="曾用名显示由日杂门市部转来", dup_of=""),
    dict(row_id="CE20-13", county="云龙", township="诺邓镇", level="县", period="2013 起",
         mechanism="县联社资产公司", actor="云龙县供销社盛龙社有资产经营有限责任公司",
         statement="云龙县供销社资产公司经营范围含「针纺织品及原料销售」，地址在诺邓镇人民路。",
         quote="针纺织品及原料销售；住房租赁；初级农产品收购……",
         source_id="CC23", locator="启信宝「云龙县供销社盛龙社有资产经营有限责任公司」",
         evidence_grade="C", note="县联社层面的资产公司，非零售门市", dup_of=""),
    dict(row_id="CE20-14", county="宾川", township="平川镇（古底）", level="乡镇", period="1990 起",
         mechanism="基层社经营针纺织品", actor="宾川县古底供销合作社",
         statement="古底供销社经营范围含针纺织品，地址平川镇古底街。",
         quote="化肥、农膜、日用百货、针纺织品、建筑五金、家用电器、烟花爆竹、日用杂品零售。",
         source_id="CC24", locator="启信宝「宾川县古底供销合作社」",
         evidence_grade="C", note="", dup_of=""),
    dict(row_id="CE20-15", county="宾川", township="宾居镇", level="乡镇", period="1998 起",
         mechanism="基层社经营针纺织品", actor="宾川县宾居供销合作社",
         statement="宾居供销社（股份合作制）经营针纺织品。",
         quote="日用杂品、针纺织品、五金交电、日用百货、烟花爆竹零售。",
         source_id="CC24", locator="企查查「宾川县宾居供销合作社」",
         evidence_grade="C", note="", dup_of=""),
    dict(row_id="CE20-16", county="宾川", township="力角镇", level="乡镇", period="1990 起",
         mechanism="基层社经营针纺织品", actor="宾川县力角供销合作社",
         statement="力角供销社经营日用百货与针纺织品。",
         quote="日用百货、针纺织品、五金交电、文化用品、日用杂品、农副产品……",
         source_id="CC24", locator="水滴信用「宾川县力角供销合作社」",
         evidence_grade="C", note="", dup_of=""),
    dict(row_id="CE20-17", county="宾川", township="金牛镇（牛井）", level="乡镇", period="1990 起",
         mechanism="基层社经营针纺织品", actor="宾川县牛井供销合作社",
         statement="牛井供销社经营针纺织品——植棉中心同时也是棉布零售网点所在。",
         quote="日用百货、针纺织品、五金交电、化工、文化用品、农副产品、化肥、农膜、烟花爆竹零售。",
         source_id="CC24", locator="水滴信用「宾川县牛井供销合作社」",
         evidence_grade="C", note="与 C15 的牛井坝植棉中心互证", dup_of=""),
    dict(row_id="CE20-18", county="宾川", township="大营镇", level="乡镇", period="1990 起",
         mechanism="基层社门市部", actor="宾川县大营供销合作社第一综合服务社",
         statement="大营供销社第一综合服务社曾用名「大营供销社鞋帽门市部」「大营供销合作社第一门市部」，经营针纺织品、鞋帽。",
         quote="曾用名列表：宾川县大营供销合作社第一门市部、宾川县大营供销社鞋帽门市部",
         source_id="CC24", locator="水滴信用「宾川县大营供销合作社第一综合服务社」曾用名与经营范围",
         evidence_grade="C", note="「鞋帽门市部」说明乡镇网点按品类分柜，布与鞋帽常同柜", dup_of=""),
    dict(row_id="CE20-19", county="兰坪", township="金顶镇", level="乡镇", period="2004 改制",
         mechanism="乡镇供销公司", actor="兰坪县金顶供销有限责任公司",
         statement="金顶供销公司经营针纺织品，地址金顶镇文兴街。",
         quote="经营范围包括针纺织品、化肥、鞋帽、文化用品、日用百货……",
         source_id="CC25", locator="爱企查「兰坪县金顶供销有限责任公司」",
         evidence_grade="C", note="", dup_of=""),
    dict(row_id="CE20-20", county="兰坪", township="石登乡", level="乡镇", period="2004 改制",
         mechanism="乡镇供销公司", actor="兰坪县石登供销有限责任公司",
         statement="石登供销公司经营针纺织品。",
         quote="针纺织品、日用百货、五金交电、矿产品、化肥、农具……",
         source_id="CC25", locator="水滴信用「兰坪县石登供销有限责任公司」",
         evidence_grade="C", note="", dup_of=""),
    dict(row_id="CE20-21", county="兰坪", township="中排乡", level="乡镇", period="2004 改制",
         mechanism="乡镇供销公司", actor="兰坪县中排供销有限责任公司",
         statement="中排供销公司经营针纺织品。",
         quote="针纺织品、农业生产资料、鞋帽、文化用品、建筑材料……",
         source_id="CC25", locator="水滴信用「兰坪县中排供销有限责任公司」",
         evidence_grade="C", note="", dup_of=""),
]

# ---------------------------------------------------------------- 无源
NOSRC_COLS = ["ns_id", "county", "category", "what_sought", "entry_points_tried", "result", "date_tried", "note"]

_DFZ = ("云南数字方志馆 dfz.yn.gov.cn（州志、旧志图像库，逐页图像无文本层，未开放六县新编县志正文）")
_TOC = ("lscangku.com／xianzhiguan.com／lfglib.cn 书目页（仅目录与著录，正文付费，未购买）")
_GOV = ("六县人民政府网与县融媒体（站内检索「棉布」「布票」「供销社」）")

NOSRC = [
    dict(ns_id="NS20-01", county="剑川", category="定量（尺数）",
         what_sought="县志或县供销社志中棉布／民用布定量原文（按人尺数）",
         entry_points_tried=f"{_TOC}；{_DFZ}；{_GOV}；通用搜索「剑川 棉布 定量 布票」",
         result="no_source", date_tried="2026-12-26",
         note="《剑川县供销合作社志》（1991）目录有「统购统销后农村市场」节，无正文；未购买电子版"),
    dict(ns_id="NS20-02", county="剑川", category="销量（棉布销售量）",
         what_sought="县商业志／供销社志棉布销售量序列（万米）",
         entry_points_tried=f"{_TOC}；{_DFZ}；{_GOV}",
         result="no_source", date_tried="2026-12-26", note="县级销量表未见于任何公开文本"),
    dict(ns_id="NS20-03", county="洱源", category="定量（尺数）",
         what_sought="县志商业卷棉布定量原文",
         entry_points_tried=f"{_TOC}（《洱源县志》1996 卷十八 商业）；{_DFZ}；{_GOV}",
         result="no_source", date_tried="2026-12-26", note="卷目可见，正文未见"),
    dict(ns_id="NS20-04", county="洱源", category="销量（棉布销售量）",
         what_sought="县棉布销售量序列",
         entry_points_tried=f"{_TOC}；{_DFZ}", result="no_source", date_tried="2026-12-26",
         note="同县 1930 年代土布产量亦未见县级统计"),
    dict(ns_id="NS20-05", county="鹤庆", category="定量（尺数）",
         what_sought="县志商业章「商品购销」中棉布定量与凭票办法原文",
         entry_points_tried=f"{_TOC}（《鹤庆县志》第十章 商业 第三节 商品购销）；{_DFZ}（光绪《鹤庆州志》仅图像）；{_GOV}",
         result="no_source", date_tried="2026-12-26",
         note="光绪州志可逐页看图但无检索，未做全书目视；新编县志正文未取得"),
    dict(ns_id="NS20-06", county="鹤庆", category="销量（棉布销售量）",
         what_sought="县棉布购进／销售数量",
         entry_points_tried=f"{_TOC}；{_GOV}", result="no_source", date_tried="2026-12-26",
         note="仅有土布工艺类记载，无购销数字"),
    dict(ns_id="NS20-07", county="云龙", category="定量（尺数）",
         what_sought="县志棉布定量原文",
         entry_points_tried=f"{_TOC}（《云龙县志》1992 版著录，无目录明细）；{_DFZ}；{_GOV}",
         result="no_source", date_tried="2026-12-26", note="连目录都未取得，仅见著录"),
    dict(ns_id="NS20-08", county="云龙", category="销量（棉布销售量）",
         what_sought="县棉布销售量",
         entry_points_tried=f"{_TOC}；{_GOV}", result="no_source", date_tried="2026-12-26", note=""),
    dict(ns_id="NS20-09", county="云龙", category="土布（本县织不织布）",
         what_sought="云龙本地纺织／土布记载，或明确的「不兴纺织」类否定记载",
         entry_points_tried=f"{_DFZ}；{_GOV}；通用搜索「云龙 土布／织布／漕涧／宝丰」；{_TOC}",
         result="no_source", date_tried="2026-12-26",
         note="只找到明清手工业以矿盐为主的描述（CC01），属「未提及」而非「明言不织」，故单列 no_source"),
    dict(ns_id="NS20-10", county="宾川", category="定量（尺数）",
         what_sought="县志商业志棉布定量原文",
         entry_points_tried=f"{_TOC}（《宾川县志》商业志 供销合作社／购进／销售）；{_DFZ}；{_GOV}",
         result="no_source", date_tried="2026-12-26", note="目录结构完整，正文未取得"),
    dict(ns_id="NS20-11", county="宾川", category="销量（棉布销售量）",
         what_sought="县棉布销售量／调入量",
         entry_points_tried=f"{_TOC}；{_GOV}", result="no_source", date_tried="2026-12-26",
         note="宾川产棉，理论上应有「土布换粮」类记载，未找到"),
    dict(ns_id="NS20-12", county="兰坪", category="定量（尺数）",
         what_sought="县志「第四章 日用消费品购销 第一节 棉针织品」定量原文",
         entry_points_tried=f"{_TOC}（《兰坪白族普米族自治县志》2003，目录可见该节）；{_DFZ}；{_GOV}",
         result="no_source", date_tried="2026-12-26",
         note="六县中唯一定位到「棉针织品」专节的县志，仍只有目录"),
    dict(ns_id="NS20-13", county="兰坪", category="销量（棉布销售量）",
         what_sought="县棉布销量或调入量",
         entry_points_tried=f"{_TOC}；{_GOV}；通用搜索「兰坪 棉布 供应 指标」",
         result="no_source", date_tried="2026-12-26",
         note="只找到民族贸易政策层面材料（CE20-04），无数字"),
]


def write_csv(name, cols, rows):
    path = os.path.join(ROOT, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})
    print("%-24s %3d 行" % (name, len(rows)))


def build_src():
    write_csv("sources.csv",
              ["source_id", "name", "author_publisher", "type", "year", "url",
               "locator_note", "grade", "status", "used_for"], SOURCES)


def build_cloth():
    write_csv("county-cloth.csv", CLOTH_COLS, CLOTH)


def build_quota():
    write_csv("quota.csv", QUOTA_COLS, QUOTA)


def build_sales():
    write_csv("sales.csv", SALES_COLS, SALES)


def build_exec():
    write_csv("execution-layer.csv", EXEC_COLS, EXEC)


def build_nosrc():
    write_csv("no-source.csv", NOSRC_COLS, NOSRC)


TEMPLATE = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>六县棉布台账 · atlas-texts-r20-county-cloth</title>
<style>
:root{--ink:#1c1c1e;--muted:#6b6b70;--line:#e3e0d8;--bg:#fbfaf7;--accent:#8c2f1e}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.7 -apple-system,"PingFang SC","Songti SC",serif;padding:26px 18px 56px}
.wrap{max-width:1180px;margin:0 auto}
h1{font-size:22px;margin:0 0 6px;letter-spacing:.02em}
.sub{color:var(--muted);font-size:13px;margin-bottom:20px}
h2{font-size:17px;margin:30px 0 12px;border-left:4px solid var(--accent);padding-left:9px}
h3{font-size:13px;margin:20px 0 6px;color:#6b6b70;font-weight:600;letter-spacing:.04em}
.kpi{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 6px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 14px;min-width:112px}
.kpi b{display:block;font-size:20px;line-height:1.2}
.kpi span{color:var(--muted);font-size:12px}
.scroll{overflow-x:auto;border:1px solid var(--line);border-radius:10px;background:#fff}
table{border-collapse:collapse;width:100%;font-size:12.5px;table-layout:auto}
@media (max-width:760px){table{min-width:820px}}
th,td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top;word-break:break-word}
thead th{background:#f4f1ea;font-weight:600;white-space:nowrap}
tbody tr:nth-child(even){background:#fdfcf9}
td.c{text-align:center;white-space:nowrap}
td.w{min-width:96px}
td.long{min-width:210px;max-width:360px}
.ev{margin-top:6px;padding-top:5px;border-top:1px dashed #e3e0d8;color:#8a8578;font-size:11.5px;line-height:1.55}
.ev b{color:#5c574c;font-weight:600}
.matrix th{background:#f4f1ea;white-space:nowrap}
.note{color:var(--muted);font-size:12.5px;margin-top:8px}
.hint{color:var(--muted);font-size:11.5px;margin:6px 0 0}
footer{margin-top:34px;color:var(--muted);font-size:12px;border-top:1px solid var(--line);padding-top:12px}
</style></head><body><div class="wrap">
<h1>六县棉布台账 · 剑川／洱源／鹤庆／云龙／宾川／兰坪</h1>
<div class="sub">大理白族服饰图鉴 · 文本证据线 · R20 第三批 · 2026-12-26 · 只抄原文，省以上标非本地</div>
<div class="kpi">
  <div><b>@@CLOTH@@</b><span>县内布类记载</span></div>
  <div><b>@@QUOTA@@</b><span>定量（本地 0）</span></div>
  <div><b>@@SALES@@</b><span>销量（本地 0）</span></div>
  <div><b>@@EXEC@@</b><span>执行层痕迹</span></div>
  <div><b>@@NOSRC@@</b><span>no_source</span></div>
  <div><b>@@TOTAL@@</b><span>合计条目</span></div>
</div>
<h2>一、六县 × 三类矩阵</h2>
<div class="scroll"><table class="matrix"><thead><tr><th>县</th><th>布类记载</th><th>定量</th><th>销量</th><th>执行层</th><th>no_source</th></tr></thead>
<tbody>@@MATRIX@@</tbody></table></div>
<p class="note">定量与销量两列全为 0：六县均未取得本地尺数与销量原文，逐县记入 no-source.csv。手机端表格可横向滑动。</p>
<h2>二、县内布类记载</h2>
<p class="hint">原文逐字抄录；灰线下方为来源编号、卷次页码定位与证据等级。</p>
@@T_CLOTH@@
<h2>三、定量</h2>
@@T_QUOTA@@
<p class="note">本表只有两条，且均为非本地（全国／省），仅作时间坐标；省级一条与前批 LQ20-07 同一来源，计 0。</p>
<h2>四、销量</h2>
<div class="scroll"><table><thead><tr><th>县</th><th>棉布销售量</th></tr></thead><tbody>
<tr><td>六县合计</td><td>0 条 —— sales.csv 为空表，原本要找的县级棉布销售量序列一条也未取得</td></tr>
</tbody></table></div>
<h2>五、执行层痕迹</h2>
<p class="hint">中央与省级 3 条说明「定量权不在县」，乡镇 15 条是供销社实际卖布、发票的落点。</p>
@@T_EXEC@@
<h2>六、无源记录</h2>
@@T_NOSRC@@
<footer>strict = 0，publishable = 0；仅用 evidence_grade（A/B/C）。只抄原文，未推送、未联系机构、未登录、未绕墙、未购书。</footer>
</div></body></html>"""


def build_html():
    """生成 verify/report.html：矩阵 + 四张可读表（证据行内嵌原文与定位）。"""
    import html as H

    counties = ["剑川", "洱源", "鹤庆", "云龙", "宾川", "兰坪"]
    cloth_n = {c: sum(1 for r in CLOTH if r["county"] == c) for c in counties}
    exec_n = {c: sum(1 for r in EXEC if r["county"] == c) for c in counties}
    nosrc_n = {c: sum(1 for r in NOSRC if r["county"] == c) for c in counties}
    quota_n = {c: sum(1 for r in QUOTA if r["scope"].startswith(c)) for c in counties}
    sales_n = {c: sum(1 for r in SALES if r["county"] == c) for c in counties}

    def cell(v, cls=""):
        raw = isinstance(v, tuple)
        txt = v[1] if raw else H.escape(str(v or ""))
        return '<td%s>%s</td>' % (' class="%s"' % cls if cls else "", txt)

    def table(headers, rows, title, cls_map=None):
        cls_map = cls_map or {}
        out = ['<h3>%s</h3>' % H.escape(title), '<div class="scroll"><table>']
        out.append("<thead><tr>" + "".join('<th>%s</th>' % H.escape(h) for h in headers) + "</tr></thead><tbody>")
        for r in rows:
            out.append("<tr>" + "".join(cell(v, cls_map.get(i, "")) for i, v in enumerate(r)) + "</tr>")
        out.append("</tbody></table></div>")
        return "\n".join(out)

    def ev(src, loc, grade):
        return '<div class="ev"><b>%s</b> · %s · <i>%s</i></div>' % (
            H.escape(src), H.escape(loc or "—"), H.escape(grade))

    cloth_rows = [[r["county"], r["township"], r["village"], r["level"], r["period"], r["topic"],
                   r["statement"], ("raw", H.escape(r["quote"]) + ev(
                       r["source_id"], r["locator"], r["evidence_grade"]))]
                  for r in CLOTH]
    cloth_tbl = table(["县", "乡镇", "村", "层级", "年代", "事项", "记载", "原文与出处"],
                      cloth_rows, "county-cloth.csv（21 条）",
                      {0: "c", 3: "c", 5: "w", 6: "long", 7: "long"})

    quota_rows = [[r["scope"], r["level"], r["period"], r["quota_value"] + " " + r["unit"],
                   ("raw", H.escape(r["quote"]) + ev(
                       r["source_id"], r["locator"], r["evidence_grade"])),
                   r["is_local"], r["note"]] for r in QUOTA]
    quota_tbl = table(["范围", "层级", "年代", "定量", "原文与出处", "本地", "备注"], quota_rows,
                      "quota.csv（2 条，均为非本地）", {0: "long", 3: "c", 5: "c", 6: "long"})

    exec_rows = [[r["county"], r["township"], r["level"], r["period"], r["mechanism"], r["actor"],
                  r["statement"], ("raw", H.escape(r["quote"]) + ev(
                      r["source_id"], r["locator"], r["evidence_grade"]))]
                 for r in EXEC]
    exec_tbl = table(["县", "乡镇", "层级", "年代", "机制", "主体", "说明", "原文与出处"], exec_rows,
                     "execution-layer.csv（21 条）",
                     {0: "c", 2: "c", 4: "w", 5: "w", 6: "long", 7: "long"})

    ns_rows = [[r["county"], r["category"], r["what_sought"], r["entry_points_tried"], r["result"], r["note"]]
               for r in NOSRC]
    ns_tbl = table(["县", "类别", "要找什么", "试过的入口", "结果", "备注"], ns_rows,
                   "no-source.csv（13 条）", {0: "c", 1: "c", 2: "long", 3: "long", 4: "c", 5: "long"})

    mrows = ["<tr><th>%s</th><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td></tr>"
             % (c, cloth_n[c], quota_n[c], sales_n[c], exec_n[c], nosrc_n[c]) for c in counties]

    total_rows = len(CLOTH) + len(QUOTA) + len(SALES) + len(EXEC) + len(NOSRC)
    doc = TEMPLATE
    for k, v in {
        "@@CLOTH@@": str(len(CLOTH)), "@@QUOTA@@": str(len(QUOTA)),
        "@@SALES@@": str(len(SALES)), "@@EXEC@@": str(len(EXEC)),
        "@@NOSRC@@": str(len(NOSRC)), "@@TOTAL@@": str(total_rows),
        "@@MATRIX@@": "\n".join(mrows),
        "@@T_CLOTH@@": cloth_tbl, "@@T_QUOTA@@": quota_tbl,
        "@@T_EXEC@@": exec_tbl, "@@T_NOSRC@@": ns_tbl,
    }.items():
        doc = doc.replace(k, v)

    path = os.path.join(ROOT, "verify", "report.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)
    print("verify/report.html  %d 字节" % len(doc.encode("utf-8")))

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    table_map = {"src": build_src, "cloth": build_cloth, "quota": build_quota,
                 "sales": build_sales, "exec": build_exec, "nosrc": build_nosrc,
                 "html": build_html}
    if cmd == "all":
        for f in ["src", "cloth", "quota", "sales", "exec", "nosrc", "html"]:
            table_map[f]()
    elif cmd in table_map:
        table_map[cmd]()
    else:
        sys.exit("unknown target: " + cmd)
