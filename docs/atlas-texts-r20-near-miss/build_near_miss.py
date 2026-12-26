#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""判据③「近合格 46 条」补证：逐条回原页重读，缺一项就捞一项。

输入（只读，不改上游）：
  ../atlas-texts-r20-caption-corpus/qualified.csv   档位、四要素命中
  ../atlas-texts-r20-caption-corpus/caption-corpus.csv  图注原文、来源文件、record_ids
  ../atlas-texts-r20-caption-corpus/elements.csv    逐条逐要素命中（含 canonical 部件号）
  ../atlas-texts-r20-caption-corpus/criterion3-matrix.csv  ③可判性矩阵（branch×part）
  ../../<各征集轮>/evidence.csv                      record 原行（source_url / caption / caption_basis / parts）

本目录新增：
  results/read-log.csv      逐条重读记录（页码、读到的段落、结论）——人眼判读的底账
  near-miss.csv             46 条近合格清单（缺哪项、原页能不能补）
  patched.csv               补句结果表（verbatim 原句 + locator + 归属判定）
  false-missing.csv         假缺清单（词表未认 / 账内截短 / 账内自述）
  criterion3-after.csv      补句后③矩阵（branch×part，before/after/lexicon 三种口径）
  summary.json              一切计数

口径（本轮继承，不另立）：
  - 合格＝部位＋材质＋颜色＋穿法四项齐；差一项＝近合格。不改判据定义，只补句子。
  - 「直证」＝原页正文/藏品说明/展签直接写这一件或这一图；「通述」＝原页只写同类形制、
    未绑定此件；「自述」＝账内目视记录，非原页原文。只有直证计入合格句。
  - 地名门槛：原文有村/镇/县/族名才进③；只有州名不进。
  - strict=0、publishable=0；只用 evidence_grade；不推送、不联系机构、不登录、不绕墙。
"""
import collections
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = HERE.parent / "atlas-texts-r20-caption-corpus"


# ---------------------------------------------------------------- 逐条判读结果
# status:
#   patch      补成（原页直证补齐缺项，升为合格）
#   still      仍缺（原页重读确无该要素）
#   generic    通述（原页只写同类形制，不绑定此件，不升级）
#   false      假缺（缺项原本已在文本里，判据/词表/抄录没认出来）
#   unverified 未核（无原页链接，或原页不可达）
DECISIONS = {
"CP0053": dict(
    status="patch", klass="原页直证·藏品说明", missing="material",
    quote="這是一件雲南大理州大理城-沙坪型女盛裝圓領右衽粉紅色上衣，由粉紅色棉布製成圓領右衽上衣，裡布為桃紅色棉布，由圓領邊至右衽處、袖口、下襬及雙側下方開叉處均緄以黑棉布邊，前後片下襬內角處另以黑棉布條做盤纏，共五對盤扣。",
    locator="輔仁大學織品服裝學系中華服飾文化中心 藏品頁 0011000000「藏品簡述」段（http://…/index.php?ch=view&no=0011000000&fm=tcdm02，2026-12-26 读）；同页「族群: 白族」「使用地理範圍: 中國/西南地區/雲南省/大理州」「材質:（原页面字段为空）」",
    added="材质=棉布（面布粉紅棉布、裡布桃紅棉布、邊黑棉布）",
    owner="成立：页内「族群：白族」＋型名「大理城-沙坪型」（聚落名沙坪）",
    in_c3_after="yes",
    note="图注只抄了「名稱｜材質字段 multiple｜尺寸」四项，把同一页的藏品簡述整段漏掉了——典型截短")
,
"CP0149": dict(
    status="generic", klass="通述", missing="material",
    quote="一般九河白族妇女的头包由12条各色长条形布组成，代表一年有12个月。……将各色长条形布缠于头上，形成顶部略窄、下部较宽的筒状头饰。",
    locator="搜狐「九河：在历史沉淀下绽放出别样的人文风貌！」正文第 10–12 行（配图10、配图11 之间，https://www.sohu.com/a/514163621_377121，2026-12-26 读）",
    added="材质=布（各色长条形布、桃花布）；颜色=深蓝、白、粉红；穿法=缠于头上",
    owner="成立：九河白族乡＋白族",
    in_c3_after="yes",
    note="正文是「一般九河白族妇女的头包」的形制通述，与该图筒状头饰同型但未点名此件；按「不得用同支系其他件的话补这一件」不升级")
,
"CP0174": dict(
    status="still", klass="原页无", missing="material",
    quote="白族刺绣非遗传承人杨美池身着一身鲜亮的白族传统服饰，头戴绣着凤凰纹样的包头，长长的白色流苏垂落肩头，脚上穿着形似小驳船的精致绣花鞋",
    locator="云南网大理频道 2026-07-01 正文第 4 段（原句续「笑容温和，眼神明亮…」）（http://dali.yunnan.cn/system/2026/07/01/034063397.shtml）；全文另查「布/棉/丝/绸/缎/绒/麻/纱/毡/皮」均无服饰材质句",
    added="—",
    owner="成立：喜洲镇周城村",
    in_c3_after="yes",
    note="原页写到纹样与流苏，就是不写料子；这条是真缺")
,
"CP0176": dict(
    status="still", klass="原页无", missing="color",
    quote="在队伍最后的“龙丫头”队，“丫头们”却是由小男孩担任。他们头戴一顶草帽，草帽上插满了点燃的香，手中拿着一把由稻草捆绑而成的“扇子”，身上斜肩还挂着一串铜铃，惟妙惟肖。",
    locator="网易「大理…耍香龙」正文「龙丫头」段（https://www.163.com/dy/article/J9O622EH0550AN9P_pdya11y.html）；全文无「白/黑/红/蓝/青/绿/黄/紫/粉」等色名句",
    added="—",
    owner="不成立：只到县级（大理市），原文未落村名",
    in_c3_after="no",
    note="草帽只有「草」没有色，铜铃只有「铜」；原页通篇不写颜色")
,
"CP0352": dict(
    status="still", klass="原页无", missing="material",
    quote="Description Bai Woman (44309003894).jpg Yunnan……Author Rod Waddington from Kergunyah, Australia",
    locator="Wikimedia Commons 文件页 Summary 段与 Structured data 段（https://commons.wikimedia.org/wiki/File:Bai_Woman_(44309003894).jpg，2026-12-26 读）；Structured data 只有 creator/date/licence 字段",
    added="—",
    owner="不成立：图注与页面仅有省名/州名级线索（Yunnan、Bai），无村名",
    in_c3_after="no",
    note="Commons 的 Description 只有一行「Yunnan」，结构化数据全为著作权元数据，无服饰描述")
,
"CP0366": dict(
    status="still", klass="原页无", missing="material",
    quote="Description Dali 568.jpg……中文（中国大陆）：中国 大理",
    locator="Wikimedia Commons 文件页 Summary 段（https://commons.wikimedia.org/wiki/File:Dali_568.jpg）；元数据段仅 Exif",
    added="—",
    owner="不成立：只有「大理」二字，无村名",
    in_c3_after="no",
    note="同一摄影者（gill_penney）Flickr 原件亦无题注；原页真的只有这些")
,
"CP0664": dict(
    status="unverified", klass="原页不可达", missing="color",
    quote="", locator="archive.org 详情页 https://archive.org/details/acrosschrysbeing02colq 两次取页均超时（curl 30s / exit 28，2026-12-26）",
    added="—", owner="不成立：图注无村名/族名（Ta-li 为州级）", in_c3_after="no",
    note="未核；另据图注自述为线刻插圖，设色与否须见原书才可判")
,
"CP0884": dict(
    status="unverified", klass="原页不可达", missing="color",
    quote="", locator="archive.org 详情页 https://archive.org/details/06078151.cn 两次取页均超时（curl 30s / exit 28，2026-12-26）",
    added="—", owner="不成立：图注只有「景東等府」府级地名，无村名", in_c3_after="no",
    note="未核；「白人」的「白」是族称不是色名，图注自身没有色名")
,
"CP0902": dict(
    status="still", klass="原页无", missing="material",
    quote="苍山含黛，洱海流光……扎染衣袂随风流转，三道茶苦甜回甘",
    locator="澎湃「苍洱婚韵，礼续山河」正文导语段与全篇（https://www.thepaper.cn/newsDetail_forward_34453385）；全文「裤」字仅见于图片说明，无裤料句",
    added="—", owner="成立：湾桥镇", in_c3_after="no",
    note="「扎染」是工艺不是料名；裤子的料子原页没有")
,
"CP0904": dict(
    status="still", klass="原页无", missing="material",
    quote="",
    locator="上海科技大学书院 2017-07-27 全文（正文 8 段逐段读），无头巾/上衣的材质句",
    added="—", owner="成立：大理市挖色镇", in_c3_after="yes",
    note="图注里的「腰膝布叠起」是本轮编者目视，不是原页原文，不能当补句")
,
"CP0927": dict(
    status="still", klass="原页无", missing="material",
    quote="傍晚，婚礼接亲仪式后，新娘悄然摘下红蓝配色的流苏少女帽，换上沉稳的棕色帽子。在白族服饰语境中，女性帽饰的更替宣告着女性个体向持重成年人的跨越。",
    locator="中国社会科学网 2026-03-04「服饰语言传达身份更迭」段（https://www.cssn.cn/…/t20260304_5974993.shtml）",
    added="—", owner="成立：新华村", in_c3_after="no",
    note="「流苏」是装饰不是料；帽子的材质原页不写")
,
"CP0933": dict(
    status="still", klass="原页无", missing="material",
    quote="围裙飘带成品真人展示。",
    locator="今日大理「萂村白族刺绣作品」2026-06-02，第 2 幅图说（https://www.dalidaily.com/xs/dls/2026/0602/72232.html）；该页正文为空，只有 7 条一句话图说",
    added="—", owner="成立：宾川县萂村", in_c3_after="no",
    note="整页只有图说，没有正文段可补")
,
"CP0934": dict(
    status="still", klass="原页无", missing="material",
    quote="白族妇女围裙把手刺绣成品。",
    locator="同上页，第 3 幅图说",
    added="—", owner="成立：宾川县萂村", in_c3_after="yes",
    note="同上")
,
"CP0937": dict(
        status="still", klass="原页无", missing="material",
    quote="白族小孩虎头帽刺绣成品。",
    locator="同上页，第 5、6 幅图说（同题重复两次）",
    added="—", owner="成立：宾川县萂村", in_c3_after="yes",
    note="同上")
,
"CP0977": dict(
    status="still", klass="原页无", missing="material",
    quote="与苏杭一带的刺绣不同，大理鹤庆甸南一带的刺绣技艺里有一种活泼和可爱……鹤庆的白家姑娘们结婚时，家里一定会请当地的刺绣高手帮忙缝制一套美丽的刺绣嫁衣。",
    locator="搜狐「白族姑娘数千元的刺绣嫁衣」正文（https://www.sohu.com/a/221013595_404165）；全文只史料子价格与绣法，无面料句",
    added="—", owner="成立：鹤庆县甸南", in_c3_after="yes",
    note="「刺绣」是工艺；料子全篇没有")
,
"CP1073": dict(
    status="unverified", klass="无原页链接", missing="material",
    quote="", locator="该 record 的 source_url 为空（账内只留转载文字，无原页地址）",
    added="—", owner="不成立：无村名/族名", in_c3_after="no",
    note="本轮无从回原页；须先补 source_url 才能核")
,
"CP1096": dict(
    status="still", klass="原页无", missing="material",
    quote="白族宾川萂村少女服……摘要：大理宾川萂村未出嫁的女子所穿的服装",
    locator="脉源网条目「白族宾川萂村少女服」详情页「摘要」栏（https://www.maiyuan.cc/k/6195）",
    added="—", owner="成立：宾川县萂村", in_c3_after="yes",
    note="条目只有摘要一句，无料名；图集本身需登录下载，按本轮规矩不登")
,
"CP1098": dict(
    status="still", klass="原页无", missing="material",
    quote="白族绣花虎头儿童帽……摘要：白族纯手工绣花图案为虎头的儿童所戴的帽子",
    locator="脉源网条目详情页「摘要」栏（https://www.maiyuan.cc/k/6193）",
    added="—", owner="不成立：条目不落村名（只到大理州＋州博物馆）", in_c3_after="no",
    note="同上；该条「哪件对应条目」账内已记未证，本轮也未解")
,
"CP1137": dict(
    status="still", klass="原页无", missing="material",
    quote="中国白族服饰文化……作者: 大理白族自治州博物馆编……出版社: 大理地矿绘图印刷有限责任公司……出版时间: 2014……装帧: 平装……开本: 16开",
    locator="孔夫子旧书网商品页（https://book.kongfz.com/12947/9284594205）书目/图2/图3 区",
    added="—", owner="不成立：图注左端被遮挡", in_c3_after="no",
    note="原页文字部分未含「高顶花帽…」那段；要补须得原书，本轮做不到")
,
"CP1153": dict(
    status="still", klass="原页无", missing="material",
    quote="5月3日，身着民族服饰的当地群众在开幕式上跳舞。当日，2015年云南省大理白族自治州三月街民族节开幕。",
    locator="新华网 2015-05-03 图片说明与正文（http://www.xinhuanet.com/politics/2015-05/03/c_1115160083.htm）全文",
    added="—", owner="不成立：只到「大理市三月街」场名，非村名", in_c3_after="no",
    note="正文只写「身着民族服饰」，无料无色")
,
"CP1160": dict(
    status="still", klass="原页无", missing="material",
    quote="2025年三月街民族节在大理古城赛马场开幕。1000余名演职人员，用一台大型场景歌舞剧《一街千年》，把千年历史搬上了舞台",
    locator="云南网「三月街开幕式相册」2026-04-15（https://m.yunnan.cn/system/2026/04/15/033967777.shtml）全文",
    added="—", owner="不成立：只到县级（大理市），无村名/族名", in_c3_after="yes",
    note="相册稿通篇写节目与年表，不写服装料子")
,
"CP1168": dict(
    status="still", klass="原页无", missing="material",
    quote="随后，大型情景歌舞剧《四时锦绣赋苍洱》震撼上演。1000余名演职人员用情景与歌舞交融的形式，将苍山雪的铺展、洱海水的涌动……尽数搬上舞台。",
    locator="云南宣传网 2026-05-01 正文（https://www.ynxc.gov.cn/html/2026/focus_0501/3033637.html）全文",
    added="—", owner="不成立：只到「大理市三月街赛马场」场名，非村名", in_c3_after="no",
    note="「金黄稻穗」是道具不是衣料")
,
"CP1231": dict(
    status="still", klass="原页无", missing="material",
    quote="《蝴蝶之梦》自2005年2月9日开演以来屡获大奖……把时间浓缩为1个小时，去掉踢踏舞等一类的外来舞蹈",
    locator="新浪「大理人的蝴蝶梦」正文（https://k.sina.cn/article_2948744222_afc2441e019002aar.html）全文",
    added="—", owner="不成立：只到县级（大理市），无村名/族名", in_c3_after="no",
    note="剧评不写演出服面料")
,
"CP1241": dict(
    status="unverified", klass="原页不可达", missing="color",
    quote="", locator="Commons 文件页（PDF 藏本）https://commons.wikimedia.org/wiki/File:Voyage_d%27exploration_en_Indo-Chine… 页面无可读正文，仅著作权与版本信息",
    added="—", owner="不成立：图注只有 Ta-ly（州级）", in_c3_after="no",
    note="未核；木刻插圖本身多为单色，色名恐不可得")
,
"CP1289": dict(
    status="still", klass="原页泛述", missing="material",
    quote="颁奖现场，身着获奖服饰的模特缓步穿行于白族扎染背景前……这些服饰不仅是布料的拼接，更是文化基因的现代转译",
    locator="腾讯新闻·大理融媒 2025-03-01 正文第 3–4 段（https://news.qq.com/rain/a/20250301A07JS800）",
    added="—", owner="不成立：只到县级（大理市），无村名/族名", in_c3_after="no",
    note="「布料的拼接」是对全场获奖服饰的泛语，不指该件，且「布」为泛指料类，不升")
,
"CP1305": dict(
    status="generic", klass="通述", missing="material",
    quote="“凤凰帽”由两片鱼尾形的帽帮缝合成凤头形状……有的帽身缀满银饰玉珠……传统的“凤凰帽”镶嵌有绿松石、琥珀、珐琅彩、银器、翡翠等很多珠宝",
    locator="云南网 2024-10-10 正文（施文清介绍段，第 43–45 行；https://m.yunnan.cn/system/2024/10/10/033260639.shtml）",
    added="材质=银、珠玉、绿松石、琥珀、珐琅彩、翡翠（均属「传统凤凰帽」通述）",
    owner="成立：洱源县凤羽镇凤翔村＋白族", in_c3_after="yes",
    note="通述的是「传统凤凰帽」这一类，不是李琴这一顶；按规矩不升级，留作形制参考")
,
"CP1331": dict(
    status="still", klass="原页无", missing="material",
    quote="当地妇女佩戴的头饰头巾层层堆叠，最多可达20多层。据传，喜鹊装是融合了白族与纳西妇女的服饰特色，整体保持白族风格，披肩却类似纳西族的款式。",
    locator="搜狐「剑川金华镇三河村：风花雪月喜鹊装」正文（https://m.sohu.com/a/104199731_100650/）",
    added="—", owner="成立：剑川县金华镇三河村", in_c3_after="yes",
    note="「层层堆叠」是穿法不是料子；料子原页没有")
,
"CP1457": dict(
    status="unverified", klass="无原页链接", missing="color",
    quote="", locator="该 record 的 source_url 为空（账内为转述段落）",
    added="—", owner="不成立：无村名", in_c3_after="no",
    note="「彩色」为模糊词，本库不收；须回原页才可能取到具体色名")
,
"CP1462": dict(
    status="still", klass="原页无", missing="material",
    quote="夜幕降临，“大理三月嘉年华”民族歌舞打跳与篝火晚会同步上演，让游客在歌舞狂欢中沉浸式体验“三月街”夜晚的热情与浪漫。",
    locator="同上云南宣传网页正文夜间段",
    added="—", owner="不成立：只到县级（大理市），无村名/族名", in_c3_after="no",
    note="夜间活动通稿，无服装料子")
,
"CP1494": dict(
    status="still", klass="原页无", missing="material",
    quote="一身白族长裙的李宝妹招呼一声记者，便如一朵彩云飘进了人群，带着大家踏歌起舞",
    locator="澎湃「高山顶上这场音乐会，不一般！」正文倒数第 2 段（https://m.thepaper.cn/newsDetail_forward_34107494）",
    added="—", owner="不成立：只到山名（石宝山），非村名", in_c3_after="yes",
    note="只写「白族长裙」，无料名")
,
"CP1542": dict(
    status="still", klass="原页无", missing="material",
    quote="图为2026年大理“三月街”民族节开幕式文艺演出。中新社记者 李嘉娴 摄",
    locator="新浪财经转中新社图集 2026-05-01（https://finance.sina.com.cn/roll/2026-05-01/doc-inhwkpti6664798.shtml）；8 条图说全为同一句",
    added="—", owner="不成立：只到县级（大理市），无村名/族名", in_c3_after="no",
    note="图集只有一句通用图说，无正文段")
,
"CP1554": dict(
    status="still", klass="原页无·他件例外", missing="material",
    quote="1号服饰是生活在大理苍山脚下洱海边的白族女性服饰。蓝色包头、红色领褂、黑色围腰和浅蓝色的内衬和长裤……4号服饰是大理州云龙县的白族少女服。黑色包头、白色羊皮披肩",
    locator="云南网 2019-08-13「民族服装服饰设计暨形象大使大赛」正文「大理州参赛队」1–8 号段（https://m.yunnan.cn/system/2019/08/13/030353133.shtml）",
    added="—（全段唯一料名「白色羊皮披肩」属 4 号云龙件，不得借用到本条）",
    owner="不成立：只到州级（大理州），县籍未落", in_c3_after="yes",
    note="这是本轮最典型的「同支系其他件有料、这件没有」——按规矩不借")
,
"CP1555": dict(
    status="still", klass="原页无", missing="color",
    quote="经过激烈的角逐，大理州获得1个“十佳创意民族服装服饰奖”……大理州文化和旅游局供图",
    locator="旅游云南 2019-07-31 正文（https://travel.yunnan.cn/system/2019/07/31/030342333.shtml）",
    added="—", owner="不成立：只到州级（大理州）", in_c3_after="yes",
    note="获奖通稿，「深色」是账内目视，本库不收模糊色")
,
"CP1657": dict(
    status="false", klass="假缺·词表未收「布」", missing="material",
    quote="蓝布对襟白衣",
    locator="孔夫子旧书网《中国白族服饰文化》商品页「图文详情」（https://book.kongfz.com/787609/8017261103）；引文出处见 record AC…「caption」字段",
    added="材质=布（蓝布）",
    owner="成立：族名「白族」（县籍未注，属州外湖南）", in_c3_after="yes",
    note="「蓝布」是真料名，词表只收「棉布/土布/白棉布」等复合词，单字「布」与「色+布」未收——假缺，待原页逐字复核后计入")
,
"CP1724": dict(
    status="still", klass="原页无", missing="material",
    quote="白族出殡的当天是要大办酒席的，五服以内亲属都戴孝，三代以内戴“白孝”，曾孙辈戴“红孝”，重孙辈戴“黄孝”。",
    locator="新浪博客「白族出殡」2009-10-28 正文第 2 段（http://blog.sina.com.cn/s/blog_5937924b0100fz28.html）",
    added="—", owner="成立：大理市喜洲镇城北村", in_c3_after="no",
    note="孝的色有了，孝帽的料没有；同段「一长长的白布」是引路布不是孝帽")
,
"CP1798": dict(
    status="unverified", klass="无原页链接", missing="color",
    quote="", locator="该 record 的 source_url 为空",
    added="—", owner="成立：云龙县（村名未落）", in_c3_after="yes",
    note="账内只留「深色绣花围腰」而「深色」本库不收；须回原页取具体色名")
,
"CP1844": dict(
    status="false", klass="假缺·词表未收「白布」", missing="material",
    quote="白布孝帽……三代以内发白孝，曾孙辈红孝，重孙辈黄孝……孝子孝孙身背一块长白布",
    locator="云南省图书馆数字支撑平台「丧葬习俗」2019-06-17 全文（http://ynscsp.cn/nd.jsp?fromColId=160&id=3479）",
    added="材质=白布（仅见于账内图注，非原页原文）",
    owner="不成立：图注自记「县籍未注」", in_c3_after="no",
    note="「白布」是货真价实的料名，词表漏收；但出处是账内目视，按规矩只记假缺、不升级")
,
"CP1868": dict(
    status="false", klass="假缺·词表未收「X布」", missing="material",
    quote="蓝布腰带……身着民族服装，肩着锄头、扛着犁耙、赶着耕牛",
    locator="兰坪县人民政府 2022-05-09「中排：祈祝丰收“开秧门”」（https://www.lanping.gov.cn/xxgk/727282918/info/2022-194736.html）全文",
    added="材质=布（蓝布）",
    owner="成立：兰坪县中排乡烟川村木瓜邑组（拉玛人/白族支系）", in_c3_after="yes",
    note="与 CP1844 同型：词表未收「色+布」，但补的是账内目视 → 不升级；若修词表，此条会连带命中 part-21 腰带")
,
"CP1869": dict(
    status="false", klass="假缺·词表未收「X布」", missing="material",
    quote="黑布包头",
    locator="云南网 2019-08-15 页面全文（https://m.yunnan.cn/system/2019/08/15/030356099.shtml）",
    added="材质=布（黑布）",
    owner="成立：族名「白族」（原文未落村名）", in_c3_after="yes",
    note="同上；修词表后会连带命中 part-21 腰带")
,
"CP1910": dict(
    status="still", klass="原页无", missing="material",
    quote="“杯日往”，汉语称为“跳二月”，是白族支系拉玛人举行的盛大集会……拉玛人的傩戏表演 怒江州委宣传部 供图",
    locator="云南省文化和旅游厅「早安云南」2022-03-15 全文（https://dct.yn.gov.cn/…/t20220315_1819735.html）",
    added="—", owner="成立：兰坪县河西乡共兴村", in_c3_after="yes",
    note="图文皆无服饰描述；「红／黄长衫、斗笠插香柏枝」全为账内目视")
,
"CP1911": dict(
    status="still", klass="原页无", missing="material",
    quote="1月7日，兰坪县营盘镇开展第一届白族拉玛人“腊八节”文化活动……淋漓尽致地展现出拉玛人的精神世界与独特民俗风情",
    locator="兰坪县人民政府 2025-01-08 全文（https://www.lanping.gov.cn/2025/0108/1656.html）",
    added="—", owner="成立：兰坪县营盘镇", in_c3_after="yes",
    note="活动通稿，无服饰细目")
,
"CP1975": dict(
    status="unverified", klass="无原页链接", missing="material",
    quote="", locator="该 record 的 source_url 为空",
    added="—", owner="不成立：县籍未落、无村名", in_c3_after="no",
    note="图注为形制描述（镶边、系法齐），只差料名；须回原页")
,
"CP2002": dict(
    status="still", klass="原页无", missing="color",
    quote="半岁后，虎头帽成了孩童的“铠甲”。帽檐上威风凛凛的老虎纹样，寄托着“虎虎生威”的祝愿。",
    locator="宾川县融媒体中心「萂村童帽」2025-08-15 全文（http://www.bcrmtzx.com/folder50/folder101/2025-08-15/zAquQpCHgHwa3nUt.html）；同篇「红是辟邪的，金是祈福的」一句属前一顶鸡罩帽，不得借用",
    added="—", owner="成立：宾川县萂村", in_c3_after="yes",
    note="原页对虎头帽只写纹样不写色；紧邻的红/金句是写鸡罩帽的，按规矩不串用")
,
"CP2008": dict(
    status="unverified", klass="无原页链接", missing="color",
    quote="", locator="该 record 的 source_url 为空",
    added="—", owner="不成立：无村名族名", in_c3_after="no",
    note="图注只说「蓑衣与羊皮褂悬挂」，色须回原页")
,
"CP2015": dict(
    status="still", klass="原页无", missing="material",
    quote="队员们穿着白族服饰，手擎彩龙，步法灵活，彩龙在空中翻转腾挪，上下翻飞，气势磅礴。",
    locator="腾讯新闻·大理融媒 2025-01-29 全文（http://news.qq.com/rain/a/20250129A05BMN00）",
    added="—", owner="成立：大理市大理镇", in_c3_after="yes",
    note="只写「穿着白族服饰」，无料无色")
,
"CP2024": dict(
    status="still", klass="原页无", missing="material",
    quote="渐变扎染裙摆如洱海涟漪……这些服饰不仅是布料的拼接，更是文化基因的现代转译",
    locator="腾讯新闻·大理融媒 2025-03-01 正文第 4 段",
    added="—", owner="不成立：只到县级（大理市），无村名/族名", in_c3_after="no",
    note="「扎染」工艺、「布料」泛语，都不构成该裙的料名")
,
}

STATUS_CN = {"patch": "补成", "still": "仍缺", "generic": "通述", "false": "假缺", "unverified": "未核"}


def load_corpus():
    q = {r["caption_id"]: r for r in csv.DictReader(open(CORPUS / "qualified.csv", encoding="utf-8"))}
    corp = {r["caption_id"]: r for r in csv.DictReader(open(CORPUS / "caption-corpus.csv", encoding="utf-8"))}
    elems = list(csv.DictReader(open(CORPUS / "elements.csv", encoding="utf-8")))
    parts = collections.defaultdict(set)
    for r in elems:
        if r["element"] == "部位" and r["has_word"] == "1":
            parts[r["caption_id"]].add(r["canonical"])
    return q, corp, parts


def build_ridx(records):
    idx = {}
    for rec_path in sorted(set(records)):
        p = ROOT / rec_path if not (ROOT / rec_path).exists() else ROOT / rec_path
        cand = [ROOT / rec_path, HERE.parents[2] / rec_path]
        real = next((c for c in cand if c.exists()), None)
        if real is None:
            continue
        for r in csv.DictReader(open(real, encoding="utf-8")):
            idx.setdefault(r.get("record_id", ""), (rec_path, r))
    return idx


def main():
    q, corp, parts = load_corpus()
    near = [r for r in q.values() if r["tier"].startswith("近合格")]
    near.sort(key=lambda r: r["caption_id"])

    # record 原行
    rec_files = set()
    for c in corp.values():
        rec_files.add(c["source_files"])
    all_files = set()
    for s in rec_files:
        for f in s.split("|"):
            all_files.add(f)
    idx = {}
    for f in sorted(all_files):
        for base in (ROOT, ROOT.parent, HERE.parents[2]):
            p = base / f
            if p.exists():
                for r in csv.DictReader(open(p, encoding="utf-8")):
                    idx.setdefault(r.get("record_id", ""), (f, r))
                break

    results = HERE / "results"
    results.mkdir(exist_ok=True)

    # 上游档位基数（三种口径都从同一份 qualified.csv 出发）
    all_rows = list(q.values())
    base_q4 = [r for r in all_rows if r["tier"].startswith("合格")]
    base_c3 = [r for r in base_q4 if r["in_c3"] == "yes"]

    patch_ids = [cid for cid, d in DECISIONS.items() if d["status"] == "patch"]
    false_ids = [cid for cid, d in DECISIONS.items() if d["status"] == "false"]
    patched_q4 = base_q4 + [q[c] for c in patch_ids]
    # 修词表口径：把「假缺」4 条也按已补齐来机械重算（仅作上界，不写进正式计数）
    lex_q4 = patched_q4 + [q[c] for c in false_ids]

    def part_cov(rows):
        cov = collections.Counter()
        for r in rows:
            for p in parts[r["caption_id"]]:
                cov[p] += 1
        return cov

    cov_before, cov_after, cov_lex = part_cov(base_q4), part_cov(patched_q4), part_cov(lex_q4)

    # ---- near-miss.csv
    rows_near = []
    for r in near:
        c = corp[r["caption_id"]]
        d = DECISIONS[r["caption_id"]]
        url = ""
        for rid in c["record_ids"].split("|"):
            if rid in idx:
                url = idx[rid][1].get("source_url", "") or ""
                break
        rows_near.append({
            "caption_id": r["caption_id"],
            "missing_element": {"material": "材质", "color": "颜色", "wear": "穿法"}[d["missing"]],
            "caption_text": r["caption_text"],
            "branch_id": r["branch_id"],
            "county": r["county"],
            "ledger_level": r["ledger_level"],
            "in_c3_before": r["in_c3"],
            "caption_origin": r["caption_origin"],
            "parts_matched": r["parts_terms"],
            "part_ids": ";".join(sorted(parts[r["caption_id"]])),
            "has_material": "材质已有" if r["material_hit"] == "1" else "缺",
            "has_color": "颜色已有" if r["color_hit"] == "1" else "缺",
            "has_wear": "穿法已有" if r["wear_hit"] == "1" else "缺",
            "source_url": url,
            "page_status": {"patch": "已读·可补", "still": "已读·无该要素", "generic": "已读·仅通述",
                            "false": "已读·属假缺", "unverified": "未核（无链接/不可达）"}[d["status"]],
        })
    with open(HERE / "near-miss.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows_near[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows_near)

    # ---- patched.csv（补句结果表）
    rows_patch = []
    for r in near:
        d = DECISIONS[r["caption_id"]]
        rows_patch.append({
            "caption_id": r["caption_id"],
            "missing_element": {"material": "材质", "color": "颜色", "wear": "穿法"}[d["missing"]],
            "result": STATUS_CN[d["status"]],
            "evidence_class": d["klass"],
            "patch_quote": d["quote"],
            "locator": d["locator"],
            "added_element": d["added"],
            "ownership_ok": d["owner"],
            "tier_after": "合格" if d["status"] == "patch" else "近合格（不变）",
            "gate_if_patched": "yes" if d["owner"].startswith("成立") else "no",
            "note": d["note"],
        })
    with open(HERE / "patched.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows_patch[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows_patch)

    # ---- false-missing.csv（假缺专表）
    rows_false = []
    for cid in ["CP0053"] + false_ids:
        d = DECISIONS[cid]
        r = q[cid]
        rows_false.append({
            "caption_id": cid,
            "missing_element": {"material": "材质", "color": "颜色", "wear": "穿法"}[d["missing"]],
            "cause": d["klass"],
            "where_missing_word_lived": ("原页藏品說明段" if cid == "CP0053" else "账内 caption 单元格"),
            "evidence_sentence": d["quote"],
            "locator": d["locator"],
            "upgrade_now": "yes" if d["status"] == "patch" else "no（出处为账内目视，只记不升）",
            "note": d["note"],
        })
    with open(HERE / "false-missing.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows_false[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows_false)

    # ---- criterion3-after.csv（矩阵逐格 before/after）
    mat = list(csv.DictReader(open(CORPUS / "criterion3-matrix.csv", encoding="utf-8")))
    # 新增合格句落在哪个 branch×part 格
    add_cells = collections.Counter()
    for cid in patch_ids:
        br = q[cid]["branch_id"] or "未注"
        for p in parts[cid]:
            add_cells[(br, p)] += 1
    lex_cells = collections.Counter()
    for cid in false_ids:
        br = q[cid]["branch_id"] or "未注"
        for p in parts[cid]:
            lex_cells[(br, p)] += 1
    rows_mat = []
    for r in mat:
        key = (r["branch_id"], r["part_id"] + " " + r["part_name"])
        k2 = (r["branch_id"], r["part_id"])
        r_out = dict(r)
        r_out["q4_before"] = r["q4_all4"]
        r_out["q4_after"] = str(int(r["q4_all4"]) + add_cells.get((r["branch_id"], r["part_id"] + " " + r["part_name"]), 0))
        r_out["q4_after_lexicon"] = str(int(r_out["q4_after"]) + lex_cells.get((r["branch_id"], r["part_id"] + " " + r["part_name"]), 0))
        rows_mat.append(r_out)
    # 兜底：新增合格句若落到矩阵里原本没有的行，补一行
    known = {(r["branch_id"], r["part_id"] + " " + r["part_name"]) for r in mat}
    part_meta = {(r["part_id"] + " " + r["part_name"]): r for r in mat}
    for (br, pname), n in list(add_cells.items()) + list(lex_cells.items()):
        if (br, pname) in known:
            continue
        meta = part_meta.get(pname, {})
        rows_mat.append({
            "branch_id": br, "part_id": pname.split(" ")[0], "part_name": " ".join(pname.split(" ")[1:]),
            "part_group": meta.get("part_group", ""), "mentions": "0", "q4_all4": "0",
            "q3_half": "0", "q3_near": "0", "judgeable": "yes", "note": "本轮补入的格",
            "q4_before": "0", "q4_after": str(n), "q4_after_lexicon": str(n + lex_cells.get((br, pname), 0)),
        })
        known.add((br, pname))
    with open(HERE / "criterion3-after.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows_mat[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows_mat)

    # ---- read-log.csv（人眼判读底账）
    rows_log = []
    for r in near:
        d = DECISIONS[r["caption_id"]]
        rows_log.append({
            "caption_id": r["caption_id"],
            "element_read_for": {"material": "材质", "color": "颜色", "wear": "穿法"}[d["missing"]],
            "read_at_utc8": "2026-12-26",
            "result": STATUS_CN[d["status"]],
            "where_read": d["locator"],
            "verdict": d["note"],
        })
    with open(results / "read-log.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows_log[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows_log)

    # ---- 计数
    cnt = collections.Counter(STATUS_CN[DECISIONS[r["caption_id"]]["status"]] for r in near)
    all_parts = sorted({(r["part_id"], r["part_name"]) for r in mat})
    zero_b = [p for p in all_parts if cov_before.get(f"{p[0]} {p[1]}", 0) == 0]
    zero_a = [p for p in all_parts if cov_after.get(f"{p[0]} {p[1]}", 0) == 0]
    zero_l = [p for p in all_parts if cov_lex.get(f"{p[0]} {p[1]}", 0) == 0]

    summary = {
        "near_miss_total": len(near),
        "by_result": dict(cnt),
        "missing_element_split": dict(collections.Counter(
            {"material": "材质", "color": "颜色", "wear": "穿法"}[DECISIONS[r["caption_id"]]["missing"]] for r in near)),
        "patched_total": len(patch_ids),
        "patched_ids": patch_ids,
        "still_missing": cnt.get("仍缺", 0),
        "generic_not_upgraded": cnt.get("通述", 0),
        "false_missing_total": len(false_ids) + 1,
        "false_missing_upgraded": 1,
        "false_missing_held": len(false_ids),
        "unverified": cnt.get("未核", 0),
        "q4_before": len(base_q4),
        "q4_after": len(patched_q4),
        "q4_after_lexicon_upper": len(lex_q4),
        "q4_in_c3_before": len(base_c3),
        "q4_in_c3_after": len(base_c3) + len([c for c in patch_ids if DECISIONS[c]["owner"].startswith("成立")]),
        "parts_covered_before": len([p for p in all_parts if cov_before.get(f"{p[0]} {p[1]}", 0) > 0]),
        "parts_covered_after": len([p for p in all_parts if cov_after.get(f"{p[0]} {p[1]}", 0) > 0]),
        "parts_covered_after_lexicon": len([p for p in all_parts if cov_lex.get(f"{p[0]} {p[1]}", 0) > 0]),
        "zero_parts_before": len(zero_b),
        "zero_parts_after": len(zero_a),
        "zero_parts_after_lexicon": len(zero_l),
        "zero_parts_list_after": [" ".join(p) for p in zero_a],
        "ownership_downgraded_vs_upstream": len([c for c, d in DECISIONS.items()
                                                   if not d["owner"].startswith("成立") and q[c]["in_c3"] == "yes"]),
        "ownership_downgraded_ids": sorted([c for c, d in DECISIONS.items()
                                            if not d["owner"].startswith("成立") and q[c]["in_c3"] == "yes"]),
        "strict": 0, "publishable": 0, "net_new_images": 0,
        "evidence_grade_only": True,
    }
    (HERE / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    # ---- report/index.html
    write_report(summary, rows_near, rows_patch, rows_false, cov_before, cov_after, all_parts)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def write_report(s, near, patch, fals, cov_b, cov_a, all_parts):
    def table(rows, cols, head=None):
        out = ["<table><thead><tr>" + "".join(f"<th>{c}</th>" for c in (head or cols)) + "</tr></thead><tbody>"]
        for r in rows:
            out.append("<tr>" + "".join(f"<td>{r.get(c, '')}</td>" for c in cols) + "</tr>")
        out.append("</tbody></table>")
        return "".join(out)

    parts_tbl = []
    for pid, pname in all_parts:
        key = f"{pid} {pname}"
        parts_tbl.append({"part": key, "before": cov_b.get(key, 0), "after": cov_a.get(key, 0)})

    html = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>近合格 46 条补句结果（R20 near-miss）</title>
<style>
body{{font:14px/1.6 -apple-system,"PingFang SC","Helvetica Neue",sans-serif;margin:24px;color:#1b1b1f;background:#fff}}
h1{{font-size:20px;margin:0 0 4px}} h2{{font-size:16px;margin:28px 0 8px}}
.meta{{color:#666;font-size:12px}}
.kpi{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}}
.kpi div{{border:1px solid #ddd;border-radius:8px;padding:8px 12px;min-width:120px}}
.kpi b{{display:block;font-size:20px}}
table{{border-collapse:collapse;width:100%;font-size:12px;margin-bottom:8px}}
th,td{{border:1px solid #e2e2e6;padding:5px 7px;text-align:left;vertical-align:top}}
th{{background:#f6f6f8;position:sticky;top:0}}
td{{word-break:break-word}}
td:nth-child(1),td:nth-child(2),td:nth-child(3){{white-space:nowrap}}
.wrap{{overflow-x:auto;-webkit-overflow-scrolling:touch}}
@media (max-width:760px){{table{{min-width:660px}} h1{{font-size:18px}}}}
.ok{{color:#0a6b2d}} .no{{color:#8a2b2b}}
</style></head><body>
<h1>近合格 46 条：回原页补缺项</h1>
<div class="meta">atlas-texts-r20-near-miss · 生成于 2026-12-26 · 数据源 atlas-texts-r20-caption-corpus（只读）· strict=0 · publishable=0</div>
<div class="kpi">
<div>近合格<b>{s['near_miss_total']}</b></div>
<div>补成<b>{s['patched_total']}</b></div>
<div>仍缺<b>{s['still_missing']}</b></div>
<div>通述（不升）<b>{s['generic_not_upgraded']}</b></div>
<div>假缺<b>{s['false_missing_total']}</b></div>
<div>未核<b>{s['unverified']}</b></div>
<div>合格句 13→<b>{s['q4_after']}</b></div>
<div>零合格部件 27→<b>{s['zero_parts_after']}</b></div>
</div>

<h2>一、补句结果表（46 条）</h2>
<div class="wrap">{table(patch, ["caption_id","missing_element","result","evidence_class","added_element","ownership_ok","tier_after","gate_if_patched"], ["编号","缺哪项","结果","证据类型","补到的要素","归属是否成立","判后档位","若补全能否进③"])}</div>

<h2>二、假缺（词表／抄录没认出来的）</h2>
<div class="wrap">{table(fals, ["caption_id","missing_element","cause","where_missing_word_lived","upgrade_now"], ["编号","缺哪项","成因","字在哪","本轮是否升级"])}</div>

<h2>三、部件覆盖（合格句口径）</h2>
<div class="wrap">{table(parts_tbl, ["part","before","after"], ["部件","本轮前合格句","本轮后合格句"])}</div>

<h2>四、口径提醒</h2>
<p>合格＝部位＋材质＋颜色＋穿法四项齐；只有「原页直证」升为合格，「通述」与「账内自述」都不升。地名门槛未动：只有州名／无村名的不进③。</p>
<p>「修词表上界」不计入正式计数：若把词表补上「布／白布／色+布」并把 4 条账内自述当证据，合格句会到 {s['q4_after_lexicon_upper']} 条、部件 {s['parts_covered_after_lexicon']} 个、零合格部件 {s['zero_parts_after_lexicon']} 个——但那是判据修补的活，不是补句的活。</p>
</body></html>"""
    rep = HERE / "report"
    rep.mkdir(exist_ok=True)
    (rep / "index.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
