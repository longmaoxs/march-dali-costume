#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 r20-fresh-villages 的六本账 + evidence/sources/dedup/search-log。

所有判词、理由码、引用原文都是本轮**实际检索与目视**结果，逐行可回查到
sources.csv 的 SID 与 search-log.csv 的 seq。脚本不联网，只做落盘格式化，
因此可用 `python3 build_tables.py` 复现同一批表（数据即本文件内的常量）。
"""
import csv, os, hashlib, json

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 渠道定义
CH = {
    "C1": "县镇官方页与融媒（县政府/县融媒中心/镇村公众号/非遗名录）",
    "C2": "州级媒体（大理日报/大理发布/云南网/开屏新闻/风花雪月网）",
    "C3": "公开摄影与文旅博客（美篇/携程/8264/马蜂窝/简书/游记/小红书）",
}

# ---------------------------------------------------------------- 来源台账
SOURCES = [
    ("S01", "大理古村落·大城村｜三峰山下“桃花源”", "大理州“大理古村落”系列（腾讯新闻首发，网易/关注森林同源转载）",
     "http://news.qq.com/rain/a/20230511A06MHY00", "2023-05-11", "media-copyright", "镜头：村口牌坊集市、三位白族妇女刺绣、老人与儿童挑花"),
    ("S02", "大理生活实录之我的摆烂人生（游记）", "8264 户外", "https://m.8264.com/thread-5679209-2.html", "2022-05-16", "ugc-copyright", "原文：“大城村是日期尾数为3和8的日子”，记村内集市日期"),
    ("S03", "开海了！大理市2023年洱海生态调控启动暨开海仪式举行", "关注森林（转载大理市融媒）",
     "http://www.isenlin.cn/sf_69B69052FF28401182173D346D6BEB33_209_A952252C215.html", "2023-10-22", "media-copyright",
     "原文：“在挖色码头小广场上……为开海节营造了浓烈喜庆的氛围”——只落场地，不落村"),
    ("S04", "听！洱海渔灯“三重奏”", "云南日报网／新华网云南", "http://www.yndaily.com/html/2025/yunxinwen_1230/139979.html", "2025-12-30",
     "media-copyright", "点名的渔民村是海印村，非本轮村"),
    ("S05", "挖色火把节也太热闹了！", "腾讯新闻（转挖色镇稿）", "http://news.qq.com/rain/a/20260808A0BFYB00", "2026-08-08", "media-copyright",
     "原文：“挖色镇各村开展丰富多彩的节庆活动”——只到镇，未点村"),
    ("S06", "探寻白族文化——暑期社会实践云南挖色小分队活动纪实", "上海科技大学书院", "https://life.shanghaitech.edu.cn/bksshsj/2017/0727/c13428a1081922/page.htm",
     "2017-07-27", "ugc-copyright", "原文：“在挖色村，我们观摩并体验了火把节相关活动……五个方阵”；配图全为学生合影，无服饰帧"),
    ("S07", "海印村“接本主”热闹非凡", "开屏新闻（今日头条）", "http://m.toutiao.com/group/7469747115548213812/", "2025-02-10", "media-copyright", "海印村场合，非本轮村"),
    ("S08", "洱海之约——孔海南的二十年②｜一座小院：湖边民房里的实验室", "新浪财经／搜狐（转云南日报）",
     "https://finance.sina.com.cn/wm/2026-11-12/doc-iniyntuz3753605.shtml", "2026-11-12", "media-copyright",
     "原文：“在大理白族自治州大理市上关镇沙坪村……敲打银器的声音”；配图为院落与座谈，无服饰"),
    ("S09", "罗时江见证治水传奇", "云南日报", "https://yndaily.yunnan.cn/html/2026/20261211/20261211_001/20261211_001_04.html", "2026-12-11", "media-copyright",
     "点名沙坪村巡护员，无服饰帧"),
    ("S10", "故乡里的中国⑮ 通过小红书，在大理过别样春节", "新京报", "https://m.bjnews.com.cn/detail/1708661999168633.html", "2024-02-23", "media-copyright",
     "原文：“为银桥镇西城尾村的老人策划了这次拍摄”；配图为小红书九宫格截图（1080×1080），非单幅实拍"),
    ("S11", "喜洲：古镇的午后", "三联生活周刊", "http://mpre.lifeweek.com.cn/mobile/audioText/?artId=64960", "2019-01-16", "media-copyright", "城北村喜林苑，配图为村口马车"),
    ("S12", "【十城二十村】苍洱之间的白族风情——大理喜洲", "澎湃新闻", "https://m.thepaper.cn/baijiahao_20716099", "2022-11-12", "media-copyright", "把城北村列为传统村落，配图为喜洲大院门楼"),
    ("S13", "诺邓村白族传统文化保护区", "云南省非物质文化遗产保护中心", "http://www.ynich.cn/item/2417.html", "n.d.", "gov-open",
     "原文：火把节“六月二十四……立火把祛邪”；“每月初一、十五赶大街，每月初八、二十三赶小街”；并记诺邓白族服饰形制"),
    ("S14", "看见中国｜千年白族村诺邓", "澎湃新闻", "https://m.thepaper.cn/newsDetail_forward_2428313", "2018-09-12", "media-copyright",
     "配图为村落、盐井、火腿、驮马，无服饰帧"),
    ("S15", "民族团结进步的桑岭样本", "中国民族宗教网", "http://www.mzb.com.cn/mzbzt/dlzmztjjbdcgsj/gz/202003/t20200326_60496.htm", "2020-03-26",
     "media-copyright", "配图“桑岭村各族村民共同跳起民族舞蹈”仅 600×359，短边 359<400"),
    ("S16", "画里画外美美生活丨桑岭“老友”记", "搜狐／云南日报客户端转载", "https://www.sohu.com/a/1021231955_100121976", "2026-05-11", "media-copyright",
     "配图为院落舞蹈群像，图片经 CDN 裁切为 200×200 缩略图，原图未放出"),
    ("S17", "桑岭村：各民族都是“阿夫甲”", "云南网", "https://m.yunnan.cn/system/2026/04/29/033986820.shtml", "2026-04-29", "media-copyright",
     "配图 1280×853，舞台演出，横幅“赏千年流苏 居乡愁桑岭”"),
    ("S18", "【非遗宾川·萂村拾韵】火舞映古村 文脉润乡愁——萂村白族火把节", "宾川县融媒体中心", "http://www.bcrmtzx.com/folder120/folder121/folder138/2026-05-18/k6QCj4hdj7guBIOM.html",
     "2026-05-18", "media-copyright", "图文摘自《萂村——非物质文化文献档案》；16 图，逐图目视，仅 1 帧白族盛装可用"),
    ("S19", "【非遗宾川·萂村拾韵】一袭华服载文脉 一针一线绣乡愁——萂村白族服饰", "腾讯新闻（转宾川融媒）",
     "http://news.qq.com/rain/a/20260428A06P3900", "2026-04-28", "media-copyright", "转载页图片被裁为 200×200 头像，原图未放出"),
    ("S20", "萂村游记", "关注森林", "http://www.isenlin.cn/sf_10E297B3E86E4B2CB604BB790C998048_209_66941814367.html", "2023-09-22", "media-copyright",
     "配图 1024×677：接天子仪仗，白族妇女戴竹编凉帽（C 级转载）"),
    ("S21", "高手在民间！萂村白族妇女亮绝活，仅帽子就特别惊艳", "搜狐", "https://www.sohu.com/a/216310100_99955861", "2018-01-12", "media-copyright", "凉帽三式文字在，图片为懒加载未取回"),
    ("S22", "原滋原味的白族大达村", "彩龙社区", "https://www.clzg.cn/article/16845.html", "2018-06-07", "ugc-copyright", "图文游记，图片懒加载未取回"),
    ("S23", "大理乡土文化能人｜张杰兴：六十余载倾心传承白族吹吹腔", "德宏网", "https://www.edehong.com/xinwen/znlgc/2026/0718/261098.html", "2026-07-18", "media-copyright",
     "配图 1079×607：村戏台演出，演员着戏装（非白族日常服饰）"),
    ("S24", "张杰兴：大达村吹吹腔源于一次访亲", "新浪", "https://k.sina.cn/article_7517400647_1c0126e4705903ngnk.html", "2022-07-06", "media-copyright", "纯文字"),
    ("S25", "最美乡村之—云龙天池村", "风花雪月网", "https://www.dlzrm.cn/daliwenl/2025/0408/45140.html", "2025-04-08", "media-copyright", "配图 1053×594 远景，人物 <30px"),
    ("S26", "大理云龙天池村：绿美村庄 生态家园", "人民网云南频道", "http://yn.people.com.cn/news/yunnan/BIG5/n2/2023/0815/c396820-40532313.html", "2023-08-15", "media-copyright",
     "梨园与村貌，无服饰帧"),
    ("S27", "云南大理洱海边上有个2000年历史传统村落", "澎湃号·湃客", "https://www.thepaper.cn/newsDetail_forward_30138569", "2025-02-17", "media-copyright", "古生村春节，文字有，无服饰帧"),
    ("S28", "一家亲，咱携手奔富路！（民族团结石榴情⑦）", "人民日报海外版", "http://paper.people.com.cn/rmrbhwb/html/2021-01/07/content_2027782.htm", "2021-01-07",
     "media-copyright", "配图 400×252：古生村七月二十三本主节，短边 252<400"),
    ("S29", "龙母祠·耍海会·洱水祠", "大理日报", "https://dalidaily.dlzrm.cn/pad/202509/24/content_74300.html", "2025-09-24", "media-copyright",
     "原文写耍海会花船“身着白族服饰的青年男女”，含才村，但未点具体村图注"),
    ("S30", "七月的龙龛耍香龙", "简书", "https://www.jianshu.com/p/51ce138b4062", "2024-08-23", "ugc-copyright",
     "原文记灯笼队 5–7 岁女孩着白族服装；配图为页面插画与头像，非现场实拍"),
    ("S31", "明日之湖——青年作家北雁环洱海田野调查（上关与沙坪／龙龛）", "腾讯新闻", "http://news.qq.com/rain/a/20200405A0ISE900", "2020-04-05", "media-copyright",
     "文字记沙坪洋人街非物资集市；配图为景区牌楼"),
    ("S32", "避开人潮，“五一”来挖色镇这样玩！", "腾讯新闻", "http://news.qq.com/rain/a/20250503A06J3500", "2025-05-03", "media-copyright", "镇级导览，无村名图注"),
    ("S33", "【魅力挖色】挖色本主崇拜", "大理州林草局·关注森林", "http://dlzlyj.isenlin.cn/coohome/coserver.aspx?aid=50A3B0420ACE47568CB24535727EF87A&clid=9&t=29&uid=6DEEAF68749141718F5A0D8B55E944C6",
     "2023-06-24", "media-copyright", "挖色村/海印村迎送上/下本主，纯文字"),
    ("S34", "大理市挖色镇国土空间规划（2021—2035年）草案公示稿", "大理市人民政府", "https://www.yndali.gov.cn/dlsrmzf/c106753/2018963738441322496/wUplLX2u.pdf",
     "n.d.", "gov-open", "村庄分类：光邑村为“集聚发展类”，规划未列其为渔村"),
    ("S35", "光邑村（百科条目）", "抖音百科", "https://m.baike.com/wiki/%E5%85%89%E9%82%91%E6%9D%91/3437556", "2023-10-26", "ugc-reference",
     "“地处挖色镇中央，距挖色镇政府所在地1公里，到镇道路为水泥路”"),
    ("S36", "夏日，追忆最古老村庄——长育！", "携程游记", "https://you.ctrip.com/travels/yunnan100007/3954904.html", "2020-06-22", "ugc-copyright", "配图为村景拼字图，无人物服饰"),
    ("S37", "大理古村落·长育村｜山环水抱间的“慢”村落", "腾讯新闻（网易/关注森林同源）", "http://news.qq.com/rain/a/20230515A047YX00", "2023-05-15", "media-copyright",
     "配图 450×338：村街两位白族老妇，短边 338<400"),
    ("S38", "长育村：荷花畔的人家", "搜狐", "https://www.sohu.com/a/237848402_99901123", "2018-06-25", "media-copyright", "村景与荷塘，无服饰帧"),
    ("S39", "白族刺绣文化研究——以大理市上关镇河尾村为例", "原创力文档（学位论文全文）", "https://m.book118.com/html/2015/0302/12860384.shtm", "2017-08-29",
     "academic-copyright", "文字记河尾村刺绣“多不打样，凭心构想”，图片为扫描页"),
    ("S40", "贺上关镇河尾耆英会（微博转载诗记）", "新浪微博（转）", "https://www.sina.cn/news/detail/5278648443610272.html", "2026-03-20", "ugc-copyright",
     "原文：二月二河尾村八十老人乘花轿巡村，“穿新衣来佩彩带”；无图"),
    ("S41", "人大代表风采｜杨跃平：办好群众贴心事 建设幸福桃源村", "腾讯新闻", "http://news.qq.com/rain/a/20230203A08YD700", "2023-02-03", "media-copyright",
     "配图为桃源村牌坊与街景，无服饰"),
    ("S42", "COP15·基投行动⑪｜洱海生态廊道线上科普馆（桃源码头）", "搜狐", "https://www.sohu.com/a/494697588_121123685", "2021-10-12", "media-copyright", "桃源码头航拍，无人物服饰"),
    ("S43", "夏日追忆／双廊大建旁村田野调查（旅游社会学文本）", "360文秘网／豆丁（田野调查转录）", "https://www.360wenmi.com/f/cnkey6d62b65.html", "2026-01-13", "ugc-reference",
     "原文：大建旁原住民“摇橹捕鱼……有几百年历史”，无开海节图注"),
    ("S44", "民族文化（开海节红山半岛祭祀）", "马蜂窝攻略", "https://m.mafengwo.cn/gl/detail.php?id=17124&mddid=10198", "n.d.", "ugc-copyright",
     "原文：开海节祭祀在“双廊镇红山半岛”举行——场地不在本村"),
    ("S45", "“耍海会”“绕海会”“海灯会”", "大理白族自治州人民政府", "https://www.dali.gov.cn/dlzrmzf/c101707/pc/content/1968886676829868032/content_1968886676829868032.html",
     "2020-11-20", "gov-open", "原文：“规模最大的是八月初八日才村的耍海会”"),
    ("S46", "白族服饰", "大理白族自治州人民政府", "https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html",
     "2026-04-07", "gov-open", "州域通用服饰文本，无村名图注"),
    ("S47", "大理白族本主节（春节实地记录）", "南方+", "https://static.nfapp.southcn.com/content/202402/19/c8612657.html", "2024-02-19", "media-copyright",
     "本主节仪仗，未点村"),
]

# ---------------------------------------------------------------- 逐村检索记录
# 每村：查询串 + 命中要点（原文摘句）→ 供 scan-results 引用
VILLAGE_QUERIES = {
    "V01": [("挖色镇 大城村 开海节", "S03,S04", "开海仪式在挖色码头小广场；渔灯稿点名海印村渔民"),
            ("\"大城村\" 挖色 白族 服饰", "S01,S02", "命中大理古村落·大城村（含刺绣、集市、老人与儿童三组图）"),
            ("\"大城村\" 火把节 挖色", "S01,S02", "仅命中同一篇古村落稿（讲集市，不提火把节）"),
            ("\"大城村\" 栽秧会 开秧门", "", "全部为同名村（四川岳池/甘肃甘谷/四川平武/云南昌宁大城村）")],
    "V02": [("挖色村 大理 白族 服饰 节庆", "S05,S06,S07", "挖色火把节只写“各村”；上科大纪实点名“在挖色村……火把节”但配图是学生合影"),
            ("挖色镇 大城村 开海节", "S03", "开海在挖色码头，原文未点挖色村")],
    "V03": [("上关镇 沙坪村 白族 火把节 开海节", "", "无村名命中，回落州级火把节通稿"),
            ("\"沙坪村\" 上关 洱海 白族", "S08,S09,S31", "孔海南小院银器店、罗时江巡护、沙坪洋人街——无服饰帧")],
    "V04": [("\"西城尾村\" 大理 银桥", "S10", "新京报点名西城尾村老人拍摄新年照，配图为小红书九宫格截图"),
            ("\"西城尾村\" 丧葬 孝服", "", "无任何原文")],
    "V05": [("\"马久邑村\" 大理 白族 火把节 栽秧", "", "全部回落为绕三灵/火把节通用文本，无村名图注")],
    "V06": [("\"城北村\" 喜洲 本主节 婚礼 白族", "S11,S12", "三联写城北村喜林苑；澎湃把城北村列入传统村落；配图为村口马车与大院门楼")],
    "V07": [("\"诺邓村\" 火把节 白族 服饰 集市", "S13,S14", "非遗名录给火把节（六月二十四）与村内大街/小街集市原文；澎湃配图为村落/盐井/火腿/驮马")],
    "V08": [("\"桑岭村\" 剑川 火把节 白族 服饰", "S15,S16,S17", "三篇均点名桑岭村；民宗网图 600×359 不合格，搜狐图被裁 200×200，云南网图 1280×853（舞台演出）")],
    "V09": [("\"萂村\" 宾川 白族 火把节 服饰", "S18,S19,S20,S21", "宾川融媒“萂村拾韵”系列两篇：火把节 16 图（含 8192×6144 盛装排）、服饰专稿（腾讯转载图被压成头像）")],
    "V10": [("\"大达村\" 云龙 白族 火把节 服饰", "S22,S23,S24", "大达村=吹吹腔村：戏台演出图 1079×607、颁奖舞台图 1080×576；火把节无村名图")],
    "V11": [("\"天池村\" 云龙 诺邓镇 白族 服饰 火把节", "S25,S26", "梨园/村貌远景，人物过小；无火把节、无集市")],
    "V12": [("\"古生村\" 湾桥 白族 服饰 节庆", "S27,S28", "人民日报海外版本主节图 400×252（短边 252<400）；其余为村景与食堂合影")],
    "V13": [("\"才村\" 大理 白族 服饰 耍海会", "S29,S45", "耍海会文字点名才村，图未见村名图注")],
    "V14": [("\"桃源村\" 喜洲 白族 服饰 扎染 码头", "S41,S42", "桃源码头航拍与村牌坊，无服饰帧")],
    "V15": [("\"河尾村\" 上关 白族 集市 服饰", "S39,S40", "河尾村刺绣论文（文字）、耆英会诗记（文字，无图）")],
    "V16": [("\"龙龛村\" 大理 集市 白族 服饰", "S30,S31", "简书记耍香龙灯笼队 5–7 岁女孩着白族服装，但配图为插画")],
    "V17": [("\"光邑村\" 挖色 白族 开海 渔民", "S34,S35,S32", "规划与条目标明光邑村在挖色镇中央（非湖岸渔村）；无开海节图")],
    "V18": [("\"长育村\" 双廊 白族 渔村 开海 上关 江尾街 集市", "S36,S37,S38", "古村落稿配图 450×338（短边 338<400），两位白族老妇在村街；无开海节图")],
    "V19": [("\"长育村\"…… 上关 江尾街 集市", "", "“江尾街”仅见于其他文献讨论江尾村土壤，无开海节图注")],
    "V20": [("\"大建旁村\" 双廊 白族 开海 渔民", "S43,S44", "田野文本记大建旁世代捕鱼；开海节祭祀在红山半岛，不在本村")],
}

# ---------------------------------------------------------------- 逐格三态
# (cell_id, C1, C2, C3, 判词码, 依据说明)
# state 取值：V=有图且落村名可用；N=有图但图注不落村（未注）；X=无源；B=页面打不开/需登录/图未放出
CELLS = {
 "V01-C1": ("N", "N", "X", "site_not_in_village", "开海仪式在挖色码头小广场（S03），渔民稿点名海印村（S04）；大城村在镇中心东 3 公里，非湖岸作业点"),
 "V01-C2": ("X", "X", "X", "homonym_noise", "“大城村 栽秧会”全被四川岳池/甘肃甘谷/四川平武/云南昌宁同名村占据；大理市大城村无栽秧会原文"),
 "V01-C3": ("N", "N", "X", "caption_no_village", "挖色镇火把节稿只写“各村开展”（S05）；古村落稿（S01）通篇不提火把节"),
 "V01-C4": ("N", "N", "X", "image_shows_other_occasion", "古村落稿（S01）有“身着白族服饰的村民”群像，但可用帧都在刺绣与赶集，无纯日常场景帧"),
 "V01-C5": ("V", "N", "X", "filled", "S01 三帧：两位白族妇女刺绣（1000×750）、老人带两童挑花（1080×608）、集市牌坊白族老妇（1000×750）"),
 "V02-C1": ("N", "N", "X", "caption_no_village", "开海仪式场地即挖色码头，疑在本村，但原文只写“挖色码头”（S03），按规则不落村"),
 "V02-C2": ("X", "X", "X", "no_image_of_occasion", "无任何“挖色村 栽秧会”原文或图"),
 "V02-C3": ("N", "X", "X", "text_only", "上科大纪实点名“在挖色村……火把节……五个方阵”（S06），但配图为学生合影，无服饰帧；镇稿只到镇（S05）"),
 "V02-C4": ("X", "X", "X", "no_image_of_occasion", "挖色村为镇政府驻地，公开稿皆写镇，无村内日常场景帧"),
 "V02-C5": ("X", "X", "X", "market_not_in_village", "挖色街为镇级街场（日期尾数 0/5，见 S02 对读），村内无独立街场"),
 "V02-C6": ("X", "X", "X", "no_image_of_occasion", "无劳作/工艺帧；本主崇拜稿（S33）为纯文字"),
 "V03-C1": ("X", "X", "X", "no_image_of_occasion", "沙坪在罗时江入湖口，公开稿为治水与巡护（S09），无开海节作业图"),
 "V03-C2": ("X", "X", "X", "no_image_of_occasion", "无栽秧会原文或图"),
 "V03-C3": ("X", "X", "X", "no_image_of_occasion", "无火把节村名图注"),
 "V03-C4": ("X", "X", "X", "person_not_villager", "沙坪洋人街被原文明确为“旅游休闲村街”而非物资集市（S31），日常帧无村民主体"),
 "V03-C5": ("X", "N", "X", "image_not_clothing", "苏家银器店有原文（S08）但配图为院落与座谈；锤银过程无服饰帧"),
 "V04-C1": ("X", "N", "N", "composite_screenshot", "新京报（S10）点名西城尾村老人新年照，但配图为小红书九宫格截图 1080×1080，非单幅实拍"),
 "V04-C2": ("X", "X", "X", "no_image_of_occasion", "丧葬/孝服无任何原文或图；公开检索零命中"),
 "V05-C1": ("X", "X", "X", "caption_no_village", "绕三灵四站点通稿（S46 类）只写站点与县，无“马久邑村栽秧会”图注"),
 "V05-C2": ("X", "X", "X", "caption_no_village", "火把节通用稿只到州/镇"),
 "V05-C3": ("X", "X", "X", "visitor_only", "马久邑为环海民宿带，公开“日常”帧主体为游客/旅拍"),
 "V05-C4": ("X", "X", "X", "market_not_in_village", "村内无独立街场；赶街需到喜洲/大理古城"),
 "V05-C5": ("X", "X", "X", "no_image_of_occasion", "无劳作/工艺帧"),
 "V05-C6": ("X", "X", "X", "no_image_of_occasion", "“其他节庆”无村名依据"),
 "V05-C7": ("X", "X", "X", "no_image_of_occasion", "无舞台/表演帧"),
 "V06-C1": ("N", "N", "X", "caption_no_village", "喜洲本主节稿只写喜洲镇；城北村本主庙在文中有，但无图注落村"),
 "V06-C2": ("X", "X", "X", "no_image_of_occasion", "婚礼/回门无任何原文或图"),
 "V07-C1": ("X", "X", "X", "text_only", "非遗名录（S13）给“六月二十四火把节”，但无图"),
 "V07-C2": ("X", "X", "X", "text_only", "日常无图；澎湃（S14）配图为村落/盐井/火腿"),
 "V07-C3": ("X", "X", "X", "text_only", "原文有“每月初一、十五赶大街，每月初八、二十三赶小街”（S13）——村内自有街子，但无影像"),
 "V07-C4": ("X", "X", "X", "image_not_clothing", "盐井/火腿/驮马等劳作帧有，但无白族服饰人物"),
 "V08-C1": ("X", "X", "X", "no_image_of_occasion", "无栽秧会原文或图"),
 "V08-C2": ("X", "X", "X", "no_image_of_occasion", "无火把节村名图注"),
 "V08-C3": ("X", "X", "X", "below_400px", "民宗网（S15）600×359、搜狐（S16）被裁 200×200；院落舞蹈帧均不合门槛"),
 "V08-C4": ("X", "X", "X", "no_image_of_occasion", "无集市原文或图"),
 "V08-C5": ("X", "X", "X", "no_image_of_occasion", "无劳作/工艺帧"),
 "V09-C1": ("V", "X", "X", "filled", "宾川融媒（S18）16 图逐图目视：8192×6144 一帧白族盛装妇女列队于火把前"),
 "V09-C2": ("B", "B", "X", "page_blocked", "宾川融媒服饰专稿原图未放出（腾讯转载压成 200×200）；搜狐凉帽稿图片懒加载未取回"),
 "V09-C3": ("X", "X", "X", "market_not_in_village", "萂村集市未见于公开图注；本主“接天子”仪仗（S20）属另一场合"),
 "V09-C4": ("B", "N", "X", "image_not_clothing", "关注森林游记（S20）接天子仪仗图 1024×677 为转载 C 级；服饰专稿原图未放出"),
 "V10-C1": ("X", "X", "X", "no_image_of_occasion", "火把节无村名图注；村域主角是吹吹腔"),
 "V10-C2": ("X", "X", "X", "no_image_of_occasion", "无日常帧；彩龙社区游记图懒加载未取回（S22）"),
 "V10-C3": ("X", "X", "X", "market_not_in_village", "村内无街场原文"),
 "V10-C4": ("X", "X", "X", "image_not_clothing", "戏装/舞台装（S23）不属日常服饰"),
 "V11-C1": ("X", "X", "X", "no_image_of_occasion", "无火把节原文或图"),
 "V11-C2": ("X", "X", "X", "below_400px", "风花雪月网（S25）1053×594 远景，人物 <30px，不可用"),
 "V11-C3": ("X", "X", "X", "market_not_in_village", "村内无街场原文"),
 "V12-C1": ("X", "X", "X", "below_400px", "人民日报海外版本主节帧 400×252，短边 252<400，按门槛不取"),
 "V13-C1": ("X", "X", "X", "visitor_only", "才村为旅拍/民宿村，公开帧主体为游客"),
 "V13-C2": ("X", "X", "X", "no_image_of_occasion", "无劳作帧；耍海会（S29/S45）属另一场合且无村名图注"),
 "V14-C1": ("X", "X", "X", "visitor_only", "桃源码头为旅游码头，公开帧为航拍与牌坊"),
 "V15-C1": ("X", "X", "X", "person_not_villager", "无日常村民帧"),
 "V15-C2": ("X", "X", "X", "market_not_in_village", "江尾街为集市所在（镇级），河尾村内无街场原文"),
 "V15-C3": ("X", "X", "X", "text_only", "刺绣论文（S39）有文字无可用图；耆英会（S40）纯文字"),
 "V16-C1": ("X", "X", "X", "market_not_in_village", "龙龛集市未见原文；村东渡口牌坊为景物"),
 "V16-C2": ("X", "X", "X", "text_only", "耍香龙（S30）有儿童着装文字，但配图为插画"),
 "V17-C1": ("X", "X", "X", "site_not_in_village", "光邑村“地处挖色镇中央”（S35），非洱海作业渔村；开海节作业在湖岸"),
 "V18-C1": ("X", "X", "X", "site_not_in_village", "开海节祭祀在红山半岛（S44）；长育村无开海作业图注"),
 "V19-C1": ("X", "X", "X", "site_not_in_village", "上关村（江尾街）为市集聚落，开海节图注未落村"),
 "V20-C1": ("X", "X", "X", "site_not_in_village", "大建旁世代捕鱼（S43），但开海节祭祀在红山半岛（S44），村内无该场合图"),
}

# ---------------------------------------------------------------- 净新记录
FILLED = [
 dict(record_id="R20FV-001", cell="V09-C1", village="萂村（黑家邑）", town="大营镇", county="宾川县",
      occasion="火把节", sid="S18", file="hac09.jpg", caption="农历六月二十五，千年白族古村萂村被喜庆与炽热包裹……身着盛装的白族群众杀猪宰羊、共庆佳节",
      subject="火把前一字排开的白族盛装妇女（老龄为主，侧面/半侧）",
      parts="白布包头（蓝白地、彩绣边）／蓝地上衣外罩深色领褂／彩绣围腰／黑长裤",
      grade="B", grade_basis="县级融媒＋摘自《萂村非物质文化文献档案》；正文点名村与场合，服饰可逐项指认；无逐图图注故不列 A",
      basis="article_scope+caption", age="60+（依目视，原文未标）", angle="侧面（多人并排）",
      limits="原文无逐图图注，服饰归属依“文内单村专稿＋画面火把场合”推定；年龄为目视记，未标"),
 dict(record_id="R20FV-002", cell="V01-C5", village="大城村", town="挖色镇", county="大理市",
      occasion="劳作/工艺", sid="S01", file="dc07.jpg", caption="大城村以农耕为主，木雕、刺绣等白族技艺传承延绵不绝（正文）；图中两位老年妇女在院中刺绣",
      subject="两位老年白族妇女相对而坐，低头绣白色布片",
      parts="白头帕（红绿彩绣边、短须穗）／蓝地长衫／大红领褂（彩绣边）／黑围裙／腰间系带",
      grade="B", grade_basis="州级“大理古村落”系列稿（腾讯首发、网易/关注森林同源）；单村专稿，正文点名村与技艺",
      basis="article_scope", age="60+（目视）", angle="正面（坐姿，半身）",
      limits="无逐图图注；同源三站按一篇计，不重复计入"),
 dict(record_id="R20FV-003", cell="V01-C5", village="大城村", town="挖色镇", county="大理市",
      occasion="劳作/工艺", sid="S01", file="dc02.jpg", caption="（同稿）在大城村如此浓郁文化背景下，孕育出了勤劳朴实的白族人民；图为老人带两名女童在黄门前挑花",
      subject="老年妇女与两名女童（约 7–12 岁）在雕花木门前做针线",
      parts="老人：黑地头帕＋红领褂／蓝衫；女童：白头帕＋红背心／蓝衫（右侧女童着红白绣衣）",
      grade="B", grade_basis="同 S01；为全轮唯一同时含老年与学龄女童的白族服饰帧",
      basis="article_scope", age="60+ 与 7–12（目视，原文未标）", angle="正面（三人并坐）",
      limits="年龄为目视区间，非原文；不得据此填年龄档结论，只记“目视”"),
 dict(record_id="R20FV-004", cell="新格：大城村×赶街/集市", village="大城村", town="挖色镇", county="大理市",
      occasion="赶街/集市", sid="S01/S02", file="dc05.jpg", caption="每逢集市，不止大城村，周边村子的村民们也都会来到集市购买（正文）；原文另记“每月3号、8号…是大城村集市”",
      subject="村口牌坊下的集市，前景一位白族老年妇女戴黑地彩绣头帕",
      parts="黑地头帕（彩绣边、短须穗）／深色上衣",
      grade="B", grade_basis="州级古村落稿＋8264 游记互证村内集市日期",
      basis="article_scope", age="60+（目视）", angle="正面（半身，逆光）",
      limits="村内赶街此前已有 2 幅（R13-023/024，sha 不同），此帧为第三幅；只增幅不加格"),
 dict(record_id="R20FV-005", cell="新格：桑岭村×表演/舞台", village="桑岭村", town="金华镇", county="剑川县",
      occasion="表演/舞台", sid="S17", file="sl22.jpg", caption="桑岭村：各民族都是“阿夫甲”；图中舞台横幅“赏千年流苏 居乡愁桑岭”",
      subject="四名演员在舞台上表演白族歌舞（两女两男，动作定格）",
      parts="女：白地彩绣上衣＋红黑领褂＋彩色头饰；男：白衫＋红坎肩＋黑裤",
      grade="B", grade_basis="云南网（州级党媒）＋画面内横幅自证桑岭；演出装，不作日常形制依据",
      basis="in_image_text", age="18–40（目视）", angle="正面（舞台全身）",
      limits="演出装（staged），只作配色与舞台形制参考，不得外推日常形制"),
 dict(record_id="R20FV-006", cell="新格：大达村×表演/舞台", village="大达村", town="长新乡", county="云龙县",
      occasion="表演/舞台", sid="S23", file="dd5.jpg", caption="张杰兴：六十余载倾心传承白族吹吹腔——大达村戏台演出",
      subject="村戏台上的吹吹腔演出（后台视角，一名戴蓝帽、红黄戏装者在前，台上一名戴黑髯口者）",
      parts="戏装：红地黄花上衣／黄裤／蓝帽；对手戏角色着黑蟒、戴长髯",
      grade="C", grade_basis="州外/邻州媒体转载，戏装非白族日常服饰，只作“村内戏曲服饰”参考",
      basis="article_scope", age="41–59（目视）", angle="背面/侧后（后台视角）",
      limits="戏装≠日常服饰；只记“村内演出装”，不进日常形制结论"),
]

# ---------------------------------------------------------------- 落选候选
DEDUP = [
 ("D01","S18","hac01.jpg","900×116","横幅条，非照片"),
 ("D02","S18","hac02.jpg","1116×518","宾川宣传横幅图"),
 ("D03","S18","hac03.jpg","1440×966","“福 2026”节庆海报"),
 ("D04","S18","hac04.jpg","1000×750","农田全景，无人物"),
 ("D05","S18","hac05.jpg","1920×1280","村庄航拍，无人物可辨"),
 ("D06","S18","hac06.jpg","1920×1280","火把与人群，人物过小、背影为主，服饰不可指认"),
 ("D07","S18","hac07.jpg","1280×853","老年男性坐于火把杆旁，着现代夹克"),
 ("D08","S18","hac08.jpg","1920×1280","男子抱火把果串，现代衣着"),
 ("D09","S18","hac10.jpg","1920×1280","竖火把众人，人物 <80px"),
 ("D10","S18","hac11.jpg","1280×1920","夜间火把远景"),
 ("D11","S18","hac12.jpg","1620×1080","夜间撒木香粉群像，现代衣着"),
 ("D12","S18","hac13.jpg","1727×1280","过火把小场景，现代衣着"),
 ("D13","S18","hac14.jpg","1920×1280","人群，现代衣着"),
 ("D14","S18","hac15/16","1920×700／750×435","栏目二维码与投稿箱"),
 ("D15","S01","dc01.jpg","1080×608","村庄航拍"),
 ("D16","S01","dc03.jpg","1000×750","崇福寺门楼"),
 ("D17","S01","dc04.jpg","810×608","屋檐斗拱"),
 ("D18","S01","dc06.jpg","1000×750","农妇洗菜，现代衣着＋遮阳帽"),
 ("D19","S01","dc08.jpg","800×532","酸辣鱼特写"),
 ("D20","S01","dc09.jpg","1080×1620","防灾减灾宣传海报（非本村）"),
 ("D21","S15","—","600×359","桑岭村舞蹈群像，短边 359<400"),
 ("D22","S16","—","200×200","院落舞蹈，CDN 仅放出 200 缩略图"),
 ("D23","S28","—","400×252","古生村本主节，短边 252<400"),
 ("D24","S37","—","450×338","长育村街两位老妇，短边 338<400"),
 ("D25","S10","—","1080×1080","小红书九宫格截图，非单幅实拍"),
 ("D26","S23","dd4.jpg","1080×576","颁奖台单人，着现代西装"),
 ("D27","S06","st01/st03","4032×3024／2048×1360","实践队合影与车厢照，无服饰"),
 ("D28","S08","sp1/sp2/sp4","1080×810 等","沙坪村院落与座谈，无服饰"),
 ("D29","S14","nd1–nd5","600×397 等","诺邓村落/盐井/驮马/火腿，无服饰"),
 ("D30","S30","lk01–lk07","—","简书页面插画与头像，非现场实拍"),
 ("D31","S25","—","1053×594","天池村远景，人物 <30px"),
 ("D32","S41","—","641×427","桃源村牌坊与街景"),
]

# ---------------------------------------------------------------- 判词
VERDICTS = [
 ("V01","大城村","大理市","挖色镇","已到底（可关格）","5 格中 1 格（劳作/工艺）本轮填上，且一次进 3 幅；余 4 格分别是开海节（场地在挖色码头）、栽秧会（全为同名村噪声）、火把节（镇稿只到镇）、日常（可用帧全落在刺绣与赶集，无纯日常）——都不是没搜到，是原本就没有落村图注的可能"),
 ("V02","挖色村","大理市","挖色镇","结构性不可填","开海节场地即挖色码头属本村范围但原文从不写村名；赶街为镇级街场；上科大纪实虽点名“挖色村火把节”并描述五方阵，配图却全是学生合影——文字有、影像无，属图源侧结构问题"),
 ("V03","沙坪村","大理市","上关镇","已到底","公开稿全部围绕罗时江治水与孔海南小院（院落/座谈/巡护），无服饰帧；开海作业点不在本村河段"),
 ("V04","西城尾村","大理市","银桥镇","已到底","唯一相关素材是新京报转引的小红书九宫格截图（1080×1080），非单幅实拍，按门槛不收；丧葬/孝服零命中"),
 ("V05","马久邑村","大理市","大理镇","已到底（可关格）","7 格全空且理由一致：绕三灵站点通稿只写站点、民宿带日常帧主体为游客、村内无独立街场"),
 ("V06","城北村","大理市","喜洲镇","可继续深挖（窄）","本主节在喜洲镇域确实存在、城北村有本主庙，但现有稿只写镇；值得再排一轮的唯一角度是“喜洲本主节 城北村 迎本主”村级公众号"),
 ("V07","诺邓村","云龙县","诺邓镇","可继续深挖","非遗名录原文把火把节（六月二十四）与村内集市（初一十五赶大街、初八二十三赶小街）都点到了——**结构上不是不可填，缺的是影像**；下一步只能靠村史馆/村落公众号/村民自摄"),
 ("V08","桑岭村","剑川县","金华镇","可继续深挖（窄）","本轮在“表演/舞台”新格进 1 幅（云南网 1280×853）；日常与赶街两格现有图分别是 359px 与 200px 缩略，属门槛问题不是没有图，换原图源可再试"),
 ("V09","萂村（黑家邑）","宾川县","大营镇","可继续深挖","本轮在火把节格进 1 幅（8192×6144）；萂村有整本《萂村》影像档案与县融媒“拾韵”系列，服饰专稿原图未放出（现只拿到 200px 头像），换入口（宾川融媒站内直链/县图书馆）仍有量"),
 ("V10","大达村","云龙县","长新乡","结构性不可填（本村不办火把节）","大达村的公开影像主角是吹吹腔（戏台／传习所／戏装），本轮已在“表演/舞台”新格进 1 幅；火把节、赶街、日常均无原文依据——该村不是“没采”，是本轮 4 格与它的实际民俗不对位"),
 ("V11","天池村","云龙县","诺邓镇","结构性不可填","本村公开影像只有梨园、村貌与天池，人物均远景（1053×594 内人物 <30px）；火把节与集市无任何原文"),
 ("V12","古生村","大理市","湾桥镇","可继续深挖（窄）","本主节（七月二十三）在人民日报海外版有原文与图，但图仅 400×252；换大图源（云南日报原图、央视乡约）可补"),
 ("V13","才村","大理市","大理镇","已到底","才村为旅拍民宿村，公开“日常”帧主体为游客与租赁装；耍海会虽点名才村但属另一场合且无村名图注"),
 ("V14","桃源村","大理市","喜洲镇","已到底","桃源码头为旅游码头，公开帧为航拍与牌坊；日常帧主体为游客"),
 ("V15","河尾村","大理市","上关镇","可继续深挖（窄）","河尾村有两样独家：刺绣论文（文字）与二月二耆英会（诗记，无图）。耆英会若能在微博/公众号找到现场图，就是一条带村名的节庆线"),
 ("V16","龙龛村","大理市","大理镇","已到底（本轮两格）；另存未落格线索","耍香龙灯笼队“5–7 岁女孩着白族服装”是难得的儿童档原文线索，但简书配图为插画，且该场合不属本轮两格（赶街/劳作），故按“无具体入口”关格，线索引至下一轮新格"),
 ("V17","光邑村","大理市","挖色镇","结构性不可填（本村不办开海）","光邑村“地处挖色镇中央”（百科/规划），非湖岸作业渔村；开海节影像全在码头与湖面"),
 ("V18","长育村","大理市","双廊镇","已到底","古村落稿有两位白族老妇在村街，但原图 450×338 且无更大源；开海节祭祀在红山半岛"),
 ("V19","上关村（江尾街）","大理市","上关镇","已到底","江尾街是集市聚落，公开稿为治水与规划；开海节图注不落村"),
 ("V20","大建旁村","大理市","双廊镇","已到底（可关格）","大建旁世代捕鱼有大量文字（田野调查），但开海节祭祀在红山半岛、村内无该场合影像"),
]

# ---------------------------------------------------------------- 写盘
def w(name, header, rows):
    p = os.path.join(HERE, name)
    with open(p, "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(header)
        wr.writerows(rows)
    print(name, len(rows))
    return p


def main():
    vlist = list(csv.DictReader(open(os.path.join(HERE, "village-list.csv"), encoding="utf-8")))
    fmt = []
    for r in vlist:
        p, s, t, v, o = r["cell_id"], r["priority_rank"], r["priority_score"], r["village"], r["occasion"]
        if p in CELLS:
            fmt.append((p, int(s), int(t), r["county"], v, o))
    print("cells", len(fmt))

    # scan-results.csv：60 格 × 3 通道 = 180 行
    rows = []
    for cid, rank, score, county, village, occ in fmt:
        c1, c2, c3, code, why = CELLS[cid]
        vid = cid.split("-")[0]
        qs = "；".join(q for q, _, _ in VILLAGE_QUERIES.get(vid, []))
        sids = {}
        for q, s, _ in VILLAGE_QUERIES.get(vid, []):
            for x in s.split(","):
                if x.strip():
                    sids[x.strip()] = 1
        for ch, st in (("C1", c1), ("C2", c2), ("C3", c3)):
            rows.append([cid, vid, county, village, occ, rank, score, ch, CH[ch],
                         "village_level" if ch != "C1" else "dedicated", qs,
                         {"V": "village_captioned", "N": "caption_no_village", "X": "no_source", "B": "blocked"}[st],
                         code if st != "V" else "filled",
                         why, ",".join(sorted(sids)) if st != "X" else ""])
    w("scan-results.csv", ["cell_id", "village_id", "county", "village", "occasion", "priority_rank", "priority_score",
                           "channel", "channel_name", "scan_depth", "queries", "state", "reason_code", "reason_detail", "sources"],
      rows)

    # filled.csv
    frows = []
    for d in FILLED:
        img = os.path.join(HERE, "report", "thumbs", d["record_id"] + ".jpg")
        sha = hashlib.sha256(open(img, "rb").read()).hexdigest() if os.path.exists(img) else ""
        from PIL import Image
        wpx, hpx = Image.open(img).size if os.path.exists(img) else (0, 0)
        sz = os.path.getsize(img) if os.path.exists(img) else 0
        d["sha"], d["wh"], d["bytes"] = sha, f"{wpx}x{hpx}", sz
        frows.append([d["record_id"], d["cell"], d["county"], d["town"], d["village"], d["occasion"], d["sid"],
                      0, 0, d["grade"], f"{wpx}x{hpx}", min(wpx, hpx), sha[:16], d["bytes"], d["basis"], d["sha"], "", d["limits"]])
    w("filled.csv", ["record_id", "cell_id", "county", "town", "village", "occasion", "source_sid", "strict_delta",
                     "publishable_delta", "evidence_grade", "pixel_size", "short_side", "sha256_16", "bytes",
                     "village_basis", "sha256", "dup_of", "limits"], frows)

    # evidence.csv（沿用仓库主账字段子集）
    ev = []
    for d in FILLED:
        ev.append([d["record_id"], d["county"], d["town"], d["village"], d["occasion"], d["subject"], d["parts"],
                   d["age"], d["angle"], d["wear_state"] if "wear_state" in d else "穿戴中", d["grade"],
                   d["grade_basis"], d["caption"], d["sid"], d["basis"], d["sha"], d["wh"], d["limits"]])
    w("evidence.csv", ["record_id", "county", "town", "village", "occasion", "subject", "parts", "age", "angle",
                       "wear_state", "evidence_grade", "grade_basis", "caption_or_context", "source_sid",
                       "village_basis", "sha256", "pixel_size", "limits"], ev)

    # no-source.csv：58 格（filled 的 2 格除外）
    ns = []
    for cid, rank, score, county, village, occ in fmt:
        c1, c2, c3, code, why = CELLS[cid]
        if "V" in (c1, c2, c3):
            continue
        states = [{"C1": c1, "C2": c2, "C3": c3}[k] for k in ("C1", "C2", "C3")]
        st = {"V": "filled", "N": "有图但图注不落村", "X": "no_source", "B": "页面打不开/图未放出"}
        ns.append([cid, county, village, occ, rank, score,
                   "|".join(st[s] for s in states), code, why,
                   "是" if any(s != "X" for s in states) else "否"])
    w("no-source.csv", ["cell_id", "county", "village", "occasion", "priority_rank", "priority_score",
                        "three_channel_states", "reason_code", "reason_detail", "any_image_seen"], ns)

    # verdict.csv
    vrows = []
    for vid, village, county, town, verdict, why in VERDICTS:
        cells = [c for c in fmt if c[0].startswith(vid + "-")]
        filled_n = sum(1 for c in cells if "V" in CELLS[c[0]][:3])
        vrows.append([vid, county, town, village, len(cells), filled_n, len(cells) - filled_n, verdict, why])
    w("verdict.csv", ["village_id", "county", "town", "village", "cells_scanned", "cells_filled",
                      "cells_still_open", "verdict", "verdict_basis"], vrows)

    # remaining.csv：可继续深挖的村格（按 分值 降序）
    keep = {v[0]: v[4] for v in VERDICTS}
    # 只把“有具体下一步入口”的格留在剩余可采清单；其余即便村判词为可深挖也关格
    KEEP_CELLS = {"V06-C1", "V07-C1", "V07-C2", "V07-C3", "V08-C3", "V09-C2", "V09-C4",
                  "V12-C1", "V15-C3"}
    rem = []
    for cid, rank, score, county, village, occ in fmt:
        vid = cid.split("-")[0]
        vd = keep[vid]
        if "V" in CELLS[cid][:3]:
            act = "filled"
        elif cid in KEEP_CELLS:
            act = "keep（再排一轮）"
        elif vd.startswith("结构性"):
            act = "close（结构性不可填）"
        else:
            act = "close（已到底，无具体入口）"
        rem.append([cid, county, village, occ, rank, score, vd, act,
                    CELLS[cid][4] if act != "filled" else "本轮已进 " + str(sum(1 for f in FILLED if f["cell"] == cid)) + " 幅"])
    rem.sort(key=lambda r: (0 if r[7].startswith("keep") else 1, -int(r[5])))
    w("remaining.csv", ["cell_id", "county", "village", "occasion", "priority_rank", "priority_score", "village_verdict",
                        "action", "note"], rem)

    # sources.csv
    w("sources.csv", ["sid", "title", "publisher", "url", "published_at", "rights", "what_it_gives"],
      [list(s) for s in SOURCES])

    # dedup.csv
    w("dedup.csv", ["cand_id", "source_sid", "file", "pixel_size", "reject_reason"], [list(d) for d in DEDUP])

    # search-log.csv
    log = []
    n = 0
    for vid in sorted(VILLAGE_QUERIES):
        for q, sids, note in VILLAGE_QUERIES[vid]:
            n += 1
            hit = "有村名命中" if sids else "无村名命中"
            log.append([n, vid, q, hit, sids, note])
    w("search-log.csv", ["seq", "village_id", "query", "result", "sources", "note"], log)


if __name__ == "__main__":
    main()
