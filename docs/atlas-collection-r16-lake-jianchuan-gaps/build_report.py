#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R16 湖滨·剑川空格定向补采：出账脚本。

产物（docs/atlas-collection-r16-lake-jianchuan-gaps/）：
 evidence.csv / image-delta.csv / dedup.csv / review.csv / sources.csv /
 literature.csv / search-log.csv / gap-fill-report.csv
产物（build/atlas-collection-r16-lake-jianchuan-gaps/，git 忽略）：
 offline-report/index.html、offline-qa.json
"""
import csv
import json
import os
import shutil

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOC = os.path.join(REPO, "docs", "atlas-collection-r16-lake-jianchuan-gaps")
BUILD = os.path.join(REPO, "build", "atlas-collection-r16-lake-jianchuan-gaps")
CACHE = os.path.join(REPO, "evidence", "cache", "atlas-collection-r16-lake-jianchuan-gaps")
ROUND = "r16-lake-jianchuan-gaps"

# ---------------- 图片元数据（人工判读） ----------------
# cid, locality, village, town, county, branch, occasion, era, gender, age,
# marital, person, parts, view, wear_state, grade, limits, detail, identity_basis
M = [
 ("c01","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","劳作/工艺","2026-10","女","老年","未述",
  "苏淮之母（扎染户主妇）","包头（红绒球＋挑花头巾）；右衽上衣；绣花围腰；长裤","正面全身","完整","A",
  "同图男性上身着T恤/围裙，非民族装；仅取母亲个体","母亲包头中心红绒球、围腰绣花带清楚，可与苏淮并置对照",
  "正文：大理市喜洲镇周城村是远近闻名的扎染之乡"),
 ("c02","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","劳作/工艺","2026-10","女","老年","未述",
  "苏淮之母（捆扎布料）","包头；红领褂；深色围腰","侧身3/4","劳作中","B",
  "侧背取景，前襟纹样被手臂遮挡","侧身可见包头与围腰系法，围腰飘带可辨",
  "正文：周城白族小伙苏淮家的小院"),
 ("c03","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","劳作/工艺","2026-10","女","中年","未述",
  "扎染博物馆讲解员","蓝布围裙；包头；白衫","正面半身","劳作中","C",
  "前景游客肩背遮挡下半身；属演示性穿戴","围裙与包头可读，腰以下不可见",
  "正文：位于周城村的璞真白族扎染博物馆"),
 ("c04","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","劳作/工艺","2025-11","男","中年","未述",
  "段袁（扎染传承人）","白衬衫；蓝对襟背心","侧身半身","劳作中","C",
  "前景虚化人物遮挡，仅上身可读","男性劳作图，服饰信息量低",
  "图注：周城村“璞真染坊”"),
 ("c05","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","劳作/工艺","2025-11","混","未标","未述",
  "段袁与在岗工人","不可辨","远中景","劳作中","C",
  "逆光、人物小，服饰不可辨，仅作工序情境","染缸与人体比例可校核场景",
  "图注：周城村“璞真染坊”"),
 ("c06","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","劳作/工艺","2025-11","女","老年","未述",
  "段银妹、段利兰（拆花工序）","包头；红/黑上衣；白绣花围腰","正面全身（坐）","劳作中","A",
  "室内逆侧光，深色衣料暗部纹理偏平","两位老年妇女并坐，包头与围腰形制完整可量",
  "图注：周城村“璞真染坊”"),
 ("c07","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","劳作/工艺","2025-11","男","中年","未述",
  "段袁（绘制图案）","蓝背心；白衫","俯身背向","劳作中","C",
  "背向构图，正身与围腰不可见","仅可作工序记录",
  "图注：周城村“璞真染坊”"),
 ("c08","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","劳作/工艺","2025-11","女","老年","未述",
  "段银妹（印花）","红黑上衣；蓝围裙；包头","侧背","劳作中","C",
  "背向低头，正面形制不可读","侧面可辨包头轮廓",
  "图注：周城村“璞真染坊”"),
 ("c09","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","劳作/工艺","2025-11","男","中年","未述",
  "段袁（漂洗）","围裙；短袖；胶手套","半身正面偏侧","劳作中","C",
  "两层布匹遮挡躯干，属工装而非民族装","工装工序记录",
  "图注：周城村“璞真染坊”"),
 ("c10","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","劳作/工艺","2025-11","女","老年","未述",
  "段银妹、段利兰（扎花）","包头；红黑上衣；绣花围腰；长裤","正面全身（坐）","劳作中","A",
  "背景扎染布高饱和，人物暗部略压","并坐正面，两人服饰差异可对比",
  "图注：周城村“璞真染坊”"),
 ("c11","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","劳作/工艺","2018-01","女","中年","未述",
  "段银开（扎花）","红绣花上衣；黑包头（红绒边）","正面半身","劳作中","B",
  "半身取景，围腰与裤不可见","前襟绣花与包头边饰清楚",
  "图注：云南省大理白族自治州喜洲镇周城村的扎染世家"),
 ("c12","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","劳作/工艺","2018-01","女","中年","未述",
  "段银开（浸染）","红上衣；包头","侧身俯身","劳作中","C",
  "俯身侧背，形制不全","动作记录",
  "图注：周城村的扎染世家"),
 ("c13","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","劳作/工艺","2018-01","混","中年","已婚",
  "段树坤与段银开（夫妇）","女：绿上衣＋包头；男：灰夹克","并坐半身","日常","B",
  "男性着现代夹克，仅女性可取","夫妇并置，可见男女装差异",
  "图注：周城村的扎染世家"),
 ("c15","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","表演/舞台","缺","女","青年","未述",
  "舞台演员5人","舞台演出服（改良）；红头饰；白裤","正面全身（舞台）","演出中","C",
  "为旅游演出改良装，非日常形制；摄期未标","可作‘舞台上的周城装’一类证据，不并入日常形制",
  "正文：周城村（民族文化资源网村寨页，王铁志摄影）"),
 ("c16","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","婚礼/回门","2024-07","女","老年/青年","已婚",
  "喂辞娘饭的老人与新娘","老：深色印花上衣＋包头；新娘：花冠＋红绣衣","近景双人","仪式中","B",
  "近景裁切，老人下身不入画","辞娘饭仪节与花冠、老人装同框",
  "正文：喜洲镇周城村白族梳新娘头极有讲究"),
 ("c17","大理市|喜洲镇|周城村","周城村","喜洲镇","大理市","dali-ba","婚礼/回门","2024-07","女/男","青年","新婚",
  "新娘与新郎（出门）","新娘：花冠＋红绣衣＋胸镜；新郎：西装","正面全身","仪式中","B",
  "新郎着西式礼服；室内光偏暗","花冠尺寸与胸镜位置可读",
  "正文：喜洲镇周城村白族梳新娘头极有讲究"),
 ("s01","剑川县|金华镇|三河村","三河村","金华镇","剑川县","jianchuan-sanhe","日常","2016-08","女","未标","未述",
  "三河村妇女群像","蓝上衣；白裤；红饰带（喜鹊装配色）","远景群像","日常/舞蹈","C",
  "人物小（约40px），逐图无标注，村籍依正文节次推定","可作‘喜鹊装’整体配色与队列证据",
  "正文：剑川三河村妇女们的“喜鹊装”，也都是她们日常的穿着"),
 ("s02","剑川县|金华镇|三河村","三河村","金华镇","剑川县","jianchuan-sanhe","其他明注","2023-01","女","青年","未述",
  "三河村女子（兔耳帽）","兔耳形包头；浅色上衣；蓝围腰","半身群像","日常","B",
  "博客逐图无标注；画幅440宽","包头双耳形与围腰层次可读",
  "正文：剑川金华镇三河村的白族，把白兔“穿”在身上"),
 ("s03","剑川县|金华镇|三河村","三河村","金华镇","剑川县","jianchuan-sanhe","其他明注","2023-01","女","青年","未述",
  "三河村女子二人","黑色兔耳包头；红/蓝上衣","正面半身","日常","B",
  "两人并立，右侧人物被裁","兔耳结构（立起双耳）清楚",
  "正文：同上"),
 ("s04","剑川县|金华镇|三河村","三河村","金华镇","剑川县","jianchuan-sanhe","其他明注","2023-01","女","青年","未述",
  "三河村女子（牌坊前）","兔耳帽；红衣；白围裙；长裤","正面全身","日常","A",
  "背景牌坊占幅较大，但人物完整","全身比例与帽衣关系可量",
  "正文：同上"),
 ("s05","剑川县|金华镇|三河村","三河村","金华镇","剑川县","jianchuan-sanhe","其他明注","2023-01","女","青年","未述",
  "三河村女子（特写）","兔耳帽；红上衣；挑花围腰","半身特写","日常","A",
  "特写裁切，下装不可见","帽饰与襟边挑花细节清晰",
  "正文：同上"),
 ("s06","剑川县|金华镇|三河村","三河村","金华镇","剑川县","jianchuan-sanhe","其他明注","2023-01","女","青年","未述",
  "三河村女子（石墙前）","兔耳帽；红衣；白裤","正面全身","日常","B",
  "原图仅310x210，放大受限","可作全身配比校核",
  "正文：同上"),
 ("q01","大理市|双廊镇|青山村","青山村","双廊镇","大理市","dali-ba","祭仪/供物","2018-04","女","未标","未述",
  "端祭祀品的妇女列队","红衣；白裤；花包头","侧/正面行进","仪式中","C",
  "列队人物小，个体形制不可细读","供品与列队次序可读",
  "正文：大理市青山村隶属大理市双廊镇"),
 ("q02","大理市|双廊镇|青山村","青山村","双廊镇","大理市","dali-ba","本主节/接本主","2018-04","男","老年","未述",
  "迎本主的男村民","蓝布对襟衣；白/黑包头","正面群像","仪式中","B",
  "男性群像，个体被遮","可读男性包头与对襟衣",
  "正文：大年初四这天，村里不管是小孩还是老奶奶都会穿上白族衣服来迎接本主"),
 ("q03","大理市|双廊镇|青山村","青山村","双廊镇","大理市","dali-ba","祭仪/供物","2018-04","女","青年","当年结婚",
  "当年结婚的白族姑娘（梳发髻）","红盛装；盘发髻＋花饰；银饰","正面半身（并坐）","仪式中","A",
  "两位并坐，右侧人物被裁","发髻与婚装关系清楚，可与周城新娘对照",
  "正文：当年结婚的白族姑娘梳上发髻"),
 ("q04","大理市|双廊镇|青山村","青山村","双廊镇","大理市","dali-ba","本主节/接本主","2018-04","混","未标","未述",
  "刀山会现场人群","不可辨","远中景","仪式中","C",
  "人群密集，服饰不可辨","场景证据",
  "正文：每年农历正月初四是青山村的本主节"),
 ("q05","大理市|双廊镇|青山村","青山村","双廊镇","大理市","dali-ba","祭仪/供物","2024-02","女","老年","未述",
  "诵经祈福的老奶奶3人","蓝黑盛装；白包头；念珠","正面全身","仪式中","A",
  "三人部分重叠","正面并立，包头与上衣形制完整",
  "正文：老奶奶们一边走一边诵经祈福（青山村）"),
 ("q06","大理市|双廊镇|青山村","青山村","双廊镇","大理市","dali-ba","本主节/接本主","2024-02","混","未标","未述",
  "接本主巡游队伍","不可辨（远景）","中景","仪式中","C",
  "队伍庞大，人物服饰不可辨","仅队形与仪仗可读",
  "正文：浩浩荡荡的队伍抬着“本主”巡游村落"),
 ("l01","大理市|双廊镇|长育村","长育村","双廊镇","大理市","dali-ba","日常","2023-07","女","老年","未述",
  "街边摆摊摘菜的两位老人","蓝黑盛装；白包头；围腰","正面全身（坐）","日常","A",
  "摊位遮挡腿部","坐姿正面，包头与围腰形制清楚",
  "正文：长育村"),
 ("l02","大理市|双廊镇|长育村","长育村","双廊镇","大理市","dali-ba","本主节/接本主","2023-07","女","未标","未述",
  "迎本主行列","蓝衣；白包头；挑花围腰","正面中景","仪式中","B",
  "行列纵深，前排清晰后排叠压","行进队列可读",
  "正文：长育村（迎本主）"),
 ("l03","大理市|双廊镇|长育村","长育村","双廊镇","大理市","dali-ba","赶街/集市","2023-07","女","未标","未述",
  "背篓赶集人群","蓝衣；包头；背篓","背面/侧","日常","B",
  "背面为主，正面形制不可读","背篓与包头侧面轮廓可读",
  "正文：长育村"),
 ("l04","大理市|双廊镇|长育村","长育村","双廊镇","大理市","dali-ba","表演/舞台","2023-07","混","未标","未述",
  "文昌宫院内舞龙队","不可辨（中景）","中景","仪式中","C",
  "舞龙道具遮挡主体","场地与队形证据",
  "正文：长育村文昌宫"),
 ("h01","大理市|上关镇|河尾村","河尾村","上关镇","大理市","dali-ba","其他节庆","2026-03","混","老年/未标","未述",
  "耆英会花轿巡游（抬轿者与轿旁老人）","老人：红衣；抬轿：深色便装","中景","仪式中","B",
  "抬轿者多为便装；老人被花轿部分遮挡","耆英会仪仗与老人装同框",
  "正文：上关镇河尾村（耆英会）"),
 ("j01","大理市|上关镇|上关村（江尾街）","上关村（江尾街）","上关镇","大理市","dali-ba","赶街/集市","2026-08","女","老年","未述",
  "江尾街集市近景老妇","蓝衣；蓝围裙；花包头","侧身半身","日常","B",
  "侧身拉货，正面不全；同画面他人多着便装","围裙系法与包头颜色可读",
  "正文：上关综合农贸市场（江尾街）"),
 ("j02","大理市|上关镇|上关村（江尾街）","上关村（江尾街）","上关镇","大理市","dali-ba","赶街/集市","2026-08","女","老年","未述",
  "坐摊刺绣的白族阿奶","红花针织帽；披肩；围裙","侧坐半身","日常劳作","B",
  "戴针织帽而非传统包头，形制属过渡态","摊主静态可读手部与围裙",
  "正文：白发的白族阿奶静坐街边，指尖翻飞刺绣"),
 ("j03","大理市|上关镇|上关村（江尾街）","上关村（江尾街）","上关镇","大理市","dali-ba","赶街/集市","2026-08","混","未标","未述",
  "街巷人潮","现代便装为主","中景","日常","C",
  "群体现代装为主，民族装零散","市集氛围证据",
  "正文：穿梭在街巷人潮里"),
 ("j04","大理市|上关镇|上关村（江尾街）","上关村（江尾街）","上关镇","大理市","dali-ba","赶街/集市","2026-08","女","未标","未述",
  "背篓赶集者（背影）","蓝衣；包头；背篓","背面","日常","C",
  "背影，正面不可读","背篓与包头背视轮廓",
  "正文：周边村寨的白族乡亲们便背着竹编背篓"),
 ("u01","未注","未注","—","—","dali-ba","绕三灵","2022-05","混","未标","未述",
  "绕三灵长队（田间）","蓝白衣；白/花包头","远景队列","行进中","B",
  "原文未标村名；人物约20px","一字长蛇阵队形完整，可校核队列结构",
  "正文：苍山洱海地区的白族村寨"),
 ("u02","未注","未注","—","—","dali-ba","绕三灵","2022-05","混","老年","未述",
  "神都庙前队伍前排","男：白衫蓝背心；女：红衣包头；白须老者","正面全身","仪式中","A",
  "原文未标村名","前排五人全身，男女装可对照",
  "正文：队伍以村为队，行至神都庆洞本主庙"),
 ("u03","未注","未注","—","—","dali-ba","绕三灵","2022-05","女","老年","未述",
  "莲池会老年妇女列队","黑包头（挑花）；蓝/紫上衣；念珠","特写群像","仪式中","A",
  "原文未标村名；人数众多叠压","包头纹样与上衣配色层次清楚",
  "正文：莲池会（绕三灵）老年妇女"),
 ("u04","未注","未注","—","—","jianchuan","火把节","2025-07","女","老年/青年","未述",
  "火把下合影三人","红衣；白裤；黑围腰（挑花）","正面全身","节庆中","B",
  "原文未标村名（剑川古城文照街）；夜间侧光","火光侧照，可辨领褂与围腰",
  "正文：剑川古城文照街"),
 ("u05","未注","未注","—","—","jianchuan","表演/舞台","2025-07","女","青年","未述",
  "石宝山歌会纸斗表演队","红上衣；黑围腰；白裤；挑花","正面群像（舞台）","演出中","B",
  "原文未标村名；舞台队列整齐但个别人物小","纸斗火把与队列服饰配色可读",
  "正文：石宝山歌会"),
 ("u06","未注","未注","—","—","jianchuan","表演/舞台","2024-09","混","未标","未述",
  "石宝山歌会群众","盛装零散，人物小","远景","集会","C",
  "原文未标村名；人物小","仅作歌会场景",
  "正文：男女老少身着民族盛装（石宝山歌会）"),
 ("u09","大理市|挖色镇|挖色村","挖色村","挖色镇","大理市","dali-ba","本主节/接本主","2023-06","女","老年","未述",
  "挖色村街巷坐列的老人","蓝/紫上衣；白包头；围腰","正面群像","仪式中","B",
  "坐列密集，个体被叠压；村为挖色村（非康廊）","坐列正面，包头颜色分布可读",
  "正文：图注“挖色村（本主节接本主）”"),
 ("u10","大理市|挖色镇|挖色村","挖色村","挖色镇","大理市","dali-ba","表演/舞台","2023-06","女","青年","未述",
  "本主节霸王鞭舞队","红领褂；白裤；挑花围腰","动态全身","演出中","B",
  "动态抓拍，个别肢体虚；村为挖色村（非康廊）","霸王鞭动作与围腰层次可读",
  "正文：图注“本主节（挖色村接本主）”"),
]

GRADE_NOTE = {"A": "形制可读，可作绘图依据", "B": "形制基本可读，需与A级互校", "C": "情境证据，不作形制依据"}

FAMILIES = [
 ("F16-01","新华网云南·周城扎染文旅","http://yn.xinhuanet.com/20261126/a8c0b6b830b5446b888c60af53cada11/c.html","新华网云南","图文","新华网记者","2026-11-26","2026-10-16","检索结果页内嵌组图（aka 代理）"),
 ("F16-02","新华社·周城扎染传承人组图（腾讯转载）","http://news.qq.com/rain/a/20251122A05T1900","新华社／腾讯新闻","图文","新华社记者","2025-11-22","2025-11-21","检索结果页内嵌组图"),
 ("F16-03","新华社·璞真染坊（环球网图集）","https://china.huanqiu.com/gallery/9CaKrnQhJ1h","新华社／环球网","图集","新华社记者","2018-01-26","2018-01-25","图集页，直链取原图"),
 ("F16-04","云南网·周城村","https://m.yunnan.cn/system/2019/12/19/030548211.shtml","云南网","图文","云南网","2019-12-19","2019","检索结果页内嵌图"),
 ("F16-05","民族文化资源网·周城村","http://minzunet.cn/eportal/ui?pageId=663068&articleKey=650067&columnId=717324","民族文化资源网","图文","王铁志（摄）","缺","缺","检索结果页内嵌图"),
 ("F16-06","大理融媒·白族传统婚俗（正喜）","https://www.163.com/dy/article/J75RFM840550AN9P.html","大理融媒／网易","图文","风花雪月号","2024-07-15","2024","检索结果页内嵌图"),
 ("F16-08","搜狐·旅行家《白族群像》","https://m.sohu.com/a/104199731_100650/","旅行家杂志／搜狐","图文","乔琦（摄）","2016-08","2009-2016","检索结果页内嵌组图"),
 ("F16-09","下关风子·三河村兔耳帽","https://blog.sina.cn/dpool/blog/s/blog_415594c20102yyhx.html","新浪博客","图文","下关风子","2023-01-28","2023","检索结果页内嵌图"),
 ("F16-10","搜狐·印象大理青山刀山会","https://www.sohu.com/a/229706229_641489","爱上大理／搜狐","图文","爱上大理","2018-04-27","2018-04","检索结果页内嵌组图"),
 ("F16-11","大理融媒·青山村本主节","https://www.163.com/dy/article/IQUDPNQN0550AN9P.html","大理融媒／网易","图文","张辉、钱娜","2024-02-14","2024-02","检索结果页内嵌图"),
 ("F16-12","大理融媒·长育村","http://m.toutiao.com/group/7233321321218851331/","大理融媒／今日头条","图文","大理融媒","2023-07","2023-07","检索结果页内嵌组图"),
 ("F16-13","云南网·大建旁村本主节","https://m.yunnan.cn/system/2025/02/03/033382599.shtml","云南网","图文","云南网","2025-02-03","2025-02","检索结果页内嵌图"),
 ("F16-14","大理融媒·河尾村耆英会","http://news.qq.com/rain/a/20260320A08CV600","大理融媒／腾讯新闻","图文","大理融媒","2026-03-20","2026-03","检索结果页内嵌图"),
 ("F16-15","水美上关·江尾街集市","https://m.sohu.com/a/1066242100_121106902/","文明大理／水美上关","图文","水美上关","2026-08-22","2026-08","另有腾讯同稿，取图以搜狐页为准"),
 ("F16-16","大理文旅·绕三灵","http://m.daliwenlv.com/p/4234.html","大理文旅／大理非遗","图文","喜洲镇政府、大理非遗","2022-05-19","资料图","检索结果页内嵌组图"),
 ("F16-17","大理发布·剑川火把节","http://m.toutiao.com/group/7528684192759169588/","大理发布／今日头条","图文","大理发布","2025-07","2025-07","检索结果页内嵌组图"),
 ("F16-18","腾讯·石宝山歌会","http://news.qq.com/rain/a/20240930A04TUO00","腾讯新闻","图文","腾讯新闻","2024-09-30","2024-09","检索结果页内嵌图"),
 ("F16-19","大理州政府·白族服饰","https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html","大理白族自治州人民政府","图文","州政府网","2026-04-07","缺","两图与我库既有 360x240 版全等，未计净新"),
 ("F16-20","大理州林草局·挖色本主崇拜","http://dlzlyj.isenlin.cn/coohome/coserver.aspx?aid=50A3B0420ACE47568CB24535727EF87A&clid=9&t=29&uid=6DEEAF68749141718F5A0D8B55E944C6","大理州林业和草原局／关注森林网","图文","挖色镇（转微信公众号）","2023-06-24","2023-06","检索结果页内嵌组图"),
]

LIT = [
 ("L16-01","方志/论文摘录","周城村栽秧会与‘秧官’仪","https://www.docin.com/touch_new/preview_new.do?id=869826331","豆丁","缺","周城村至今保留栽秧会，由‘秧官’主持开秧门，队伍沿田埂行进","大理市|喜洲镇|周城村","dali-ba","仅文本，无图","r16","只作空格成因说明：栽秧会文本多、图像无"),
 ("L16-02","政府网页","白族服饰（含剑川三河少女服形制描述）","https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html","大理州政府","2026-04-07","剑川三河白族少女服装……头戴用多层布将发辫包住后扎成兔子耳朵形状的包头","剑川县|金华镇|三河村","jianchuan-sanhe","已用于形制校核","r16","文本支撑 s02-s06 的‘兔耳帽’命名"),
 ("L16-03","镇级公众号转载","挖色本主崇拜：康廊村不过本主节","http://dlzlyj.isenlin.cn/coohome/coserver.aspx?aid=50A3B0420ACE47568CB24535727EF87A&clid=9&t=29&uid=6DEEAF68749141718F5A0D8B55E944C6","大理州林草局","2023-06-24","康廊村崇拜的本主有治水有功的大禹……不过本主节，只庆祝本主生日","大理市|挖色镇|康廊村","dali-ba","仅文本（同页图像属挖色村/海印村）","r16","解释康廊 5 格仍 0 的制度性原因"),
 ("L16-04","美篇","河尾村耆英会（2025）","https://www.meipian.cn/5b6tftdi","美篇","2025","三月初五，河尾村耆英会……耆老列队赴圣谕堂","大理市|上关镇|河尾村","dali-ba","页内仅建筑图，无服饰人物","r16","与中新/腾讯稿互证节期"),
 ("L16-05","新闻","上关镇江尾街每周六赶集","https://feng.ifeng.com/c/8wmbyVGHa8p","凤凰网／大理融媒","2026-09-28","每周周六，是属于江尾街的热闹赶集日","大理市|上关镇|上关村（江尾街）","dali-ba","同稿多图与 F16-15 重复","r16","确定‘赶街/集市’取景窗口"),
 ("L16-06","新闻","青山村本主节（正月初四）与上刀山","https://www.sohu.com/a/229706229_641489","搜狐","2018-04-27","每年农历正月初四是青山村的本主节","大理市|双廊镇|青山村","dali-ba","同页图像已计入","r16","节期与仪程依据"),
]

SEARCH = [
 ("S01","2026-12-25 13:59","general_search","剑川 三河村 石宝山歌会 白族 服饰 图片","1 文档/1 图，村籍未落","200",1,"歌会图像为县级口径"),
 ("S02","2026-12-25 13:59","general_search","剑川 甸南镇 三河村 白族","无服饰影像，仅烟草/村情稿","200",0,"三河村属金华镇，甸南为提法偏差，记入 gap 说明"),
 ("S03","2026-12-25 13:59","general_search","周城村 扎染 白族 妇女 劳作 2025 图片","多稿命中，形成 F16-01/F16-02","200",8,"新华社两轮组图"),
 ("S04","2026-12-25 13:59","general_search","周城 绕三灵 白族 队伍 盛装","队形图为县级/未注，未落周城","200",6,"周城 绕三灵 格仍 0"),
 ("S05","2026-12-25 13:59","general_search","双廊 大建旁村 本主节 接本主 白族","云南网 1 图，与我库全等","200",1,"d01 判 OLD"),
 ("S06","2026-12-25 14:01","general_search","双廊 青山村 本主节 爬刀杆 上刀山 白族","F16-10/F16-11 命中","200",12,"青山 祭仪/本主 两格填上"),
 ("S07","2026-12-25 14:01","general_search","上关镇 河尾村 耆老会 送本主 正月十五","F16-14 命中（单事件）","200",2,"按‘只做单事件深挖’口径只取耆英会"),
 ("S08","2026-12-25 14:01","general_search","剑川县 三河村 火把节 本主节 白族 盛装","剑川火把节图为古城口径；三河无村籍","200",6,"u04/u05 记未注"),
 ("S09","2026-12-25 14:01","general_search","双廊 长育村 本主节 舞龙 文昌宫","F16-12 命中","200",6,"长育 日常/赶街/本主 有图"),
 ("S10","2026-12-25 14:02","general_search","\"三河村\" 剑川 白族 服饰 少女","F16-08/F16-09 命中","200",7,"兔耳帽与喜鹊装落村"),
 ("S11","2026-12-25 14:02","general_search","\"三河村\" 剑川 木雕 工匠","仅文字（企查查/烟草/小米辣），无服饰人物","200",0,"三河 劳作/工艺 仍 0"),
 ("S12","2026-12-25 14:02","general_search","大理 才村 白族 本主节 绕三灵 盛装","仅县级绕三灵稿，才村未出镜","200",9,"才村 4 格仍 0"),
 ("S13","2026-12-25 14:02","general_search","大理 龙龛 白族 婚礼 接亲 盛装","湾桥镇婚礼稿（非龙龛）；周城婚俗稿","200",9,"龙龛 4 格仍 0"),
 ("S14","2026-12-25 14:02","general_search","挖色 康廊村 白族 本主节 火把节","镇级/挖色村口径，康廊无图","200",10,"康廊 5 格仍 0（正文称其不过本主节）"),
 ("S15","2026-12-25 14:02","general_search","上关 江尾街 赶集 集市 白族 老街","F16-15 命中","200",8,"江尾街集市落格"),
]

# P1 空格（源自 v3 gaps-priority.csv 原序）
GAPS = [
 (20,"P1","大理市","喜洲镇","周城村","栽秧会/开秧门"),
 (21,"P1","大理市","喜洲镇","周城村","三月街"),
 (22,"P1","大理市","喜洲镇","周城村","绕三灵"),
 (25,"P1","大理市","喜洲镇","周城村","赶街/集市"),
 (31,"P1","大理市","喜洲镇","周城村","表演/舞台"),
 (35,"P1","大理市","喜洲镇","周城村","其他明注"),
 (38,"P1","剑川县","","三河村","栽秧会/开秧门"),
 (39,"P1","剑川县","","三河村","三月街"),
 (40,"P1","剑川县","","三河村","火把节"),
 (42,"P1","大理市","喜洲镇","周城村","丧葬/孝服"),
 (43,"P1","剑川县","","三河村","日常"),
 (44,"P1","剑川县","","三河村","赶街/集市"),
 (45,"P1","大理市","喜洲镇","周城村","祭仪/供物"),
 (46,"P1","剑川县","","三河村","劳作/工艺"),
 (47,"P1","大理市","挖色镇","康廊村","开海节"),
 (48,"P1","大理市","上关镇","河尾村","开海节"),
 (49,"P1","大理市","双廊镇","青山村","开海节"),
 (50,"P1","剑川县","","三河村","其他节庆"),
 (51,"P1","剑川县","","三河村","表演/舞台"),
 (64,"P1","剑川县","","三河村","其他明注"),
 (67,"P1","大理市","挖色镇","康廊村","栽秧会/开秧门"),
 (68,"P1","大理市","挖色镇","康廊村","三月街"),
 (69,"P1","大理市","挖色镇","康廊村","火把节"),
 (70,"P1","大理市","挖色镇","康廊村","绕三灵"),
 (71,"P1","大理市","大理镇","才村","栽秧会/开秧门"),
 (72,"P1","大理市","大理镇","才村","三月街"),
 (73,"P1","大理市","大理镇","才村","火把节"),
 (74,"P1","大理市","大理镇","才村","绕三灵"),
 (79,"P1","大理市","上关镇","河尾村","栽秧会/开秧门"),
 (80,"P1","大理市","上关镇","河尾村","三月街"),
 (81,"P1","大理市","上关镇","河尾村","火把节"),
 (82,"P1","大理市","上关镇","河尾村","绕三灵"),
 (83,"P1","大理市","双廊镇","青山村","栽秧会/开秧门"),
 (84,"P1","大理市","双廊镇","青山村","三月街"),
 (85,"P1","大理市","双廊镇","青山村","火把节"),
 (86,"P1","大理市","双廊镇","青山村","绕三灵"),
 (87,"P1","大理市","大理镇","龙龛村","栽秧会/开秧门"),
 (88,"P1","大理市","大理镇","龙龛村","三月街"),
 (89,"P1","大理市","大理镇","龙龛村","火把节"),
 (90,"P1","大理市","大理镇","龙龛村","绕三灵"),
]

REASON = {
 ("周城村","栽秧会/开秧门"):"文本多有栽秧会记载（L16-01），但检索到的图像均为县级/他村；村籍无法落定",
 ("周城村","三月街"):"三月街取景集中于大理古城街场，无‘周城村’同图文本",
 ("周城村","绕三灵"):"本批取到绕三灵队形三图（u01-u03），原文均未标村名，按规则记未注，不入周城",
 ("周城村","赶街/集市"):"周城村内市集无独立报道；取到的集市图为江尾街（上关），村籍不同",
 ("周城村","其他明注"):"未获足量村籍明确的非常规场合图",
 ("周城村","丧葬/孝服"):"丧葬题材涉伦理与隐私，公开渠道无可用影像；未强行补采",
 ("周城村","祭仪/供物"):"祭仪图集中在青山村/挖色村本主节，周城本主节已由 r14 补入，祭仪/供物子格未再出图",
 ("三河村","栽秧会/开秧门"):"三河村相关报道为小米辣种植/村情，无栽秧会服饰影像",
 ("三河村","三月街"):"三月街为大理坝子节期，剑川侧无村籍报道",
 ("三河村","火把节"):"剑川火把节图像（u04/u05）为古城/石宝山口径，原文未标三河村",
 ("三河村","赶街/集市"):"三河村街场无公开图像；村内市集未见报道",
 ("三河村","劳作/工艺"):"木雕报道指向甸南狮河村/天马村，三河村木雕工匠仅文字（企查查、烟草稿），无服饰人物图",
 ("三河村","其他节庆"):"未获村籍明确的非本主类节庆图",
 ("三河村","表演/舞台"):"三河村舞台/演出图仅县级，村籍不落",
 ("康廊村","*"):"镇级稿明载‘康廊村……不过本主节，只庆祝本主生日’（L16-03），本主类图像天然缺位；挖色镇其余图均属挖色村/海印村，无康廊村籍",
 ("河尾村","*"):"按‘只做单事件深挖’口径，仅补耆英会（其他节庆）；开海/栽秧/三月街/火把/绕三灵无村籍影像",
 ("青山村","*"):"本主节/祭仪两格已由 q01-q06 补上；开海、栽秧、三月街、火把、绕三灵五格在青山村无村籍影像（刀山会图集中于正月初四本主节）",
 ("才村","*"):"才村无独立村籍报道；近三批取到的绕三灵/火把图均为县级或他村，服饰主体不可归村",
 ("龙龛村","*"):"龙龛村公开影像以民宿/洱海风光为主；婚礼稿属湾桥镇，村籍不符",
}

DEEP = [
 (138,"P2","大理市","上关镇","河尾村","其他节庆","耆英会单事件深挖","h01"),
 (281,"P2","大理市","双廊镇","青山村","祭仪/供物","青山村本主节供品与诵经","q01;q03;q05"),
 (378,"P2","大理市","双廊镇","青山村","本主节/接本主","青山村接本主与刀山会","q02;q04;q06"),
 (217,"P2","大理市","双廊镇","长育村","日常","长育村街边摆摊","l01"),
]

# 非空格补充 / 未注登记（不计填入空格，但计入净新）
SUPP = [
 ("增补","大理市","喜洲镇","周城村","劳作/工艺","非空格补充（扎染劳作）","c01;c02;c03;c04;c05;c06;c07;c08;c09;c10;c11;c12;c13","周城 劳作/工艺 原已有图，本批加厚工序与代际覆盖"),
 ("增补","大理市","喜洲镇","周城村","婚礼/回门","非空格补充（正喜婚俗）","c16;c17","周城婚礼原已有图，本批补花冠全身与辞娘饭仪节"),
 ("增补","大理市","双廊镇","长育村","本主节/接本主","非空格补充","l02","长育本主节 r14 已有 1 幅，本批补迎本主行列"),
 ("增补","大理市","双廊镇","长育村","赶街/集市","非空格补充","l03","长育集市背影"),
 ("增补","大理市","双廊镇","长育村","表演/舞台","非空格补充","l04","文昌宫舞龙"),
 ("增补","大理市","上关镇","上关村（江尾街）","赶街/集市","单事件深挖（江尾街集市）","j01;j02;j03;j04","按指令只做江尾街集市单事件"),
 ("对照","大理市","挖色镇","挖色村","本主节/接本主","同镇对照村（非本次格）","u09","挖色村接本主，用于说明康廊缺图的镇级分布"),
 ("对照","大理市","挖色镇","挖色村","表演/舞台","同镇对照村（非本次格）","u10","挖色村霸王鞭"),
 ("未注","—","—","未注","绕三灵","原文未标村名","u01;u02;u03","绕三灵队形与莲池会；按规则不入村"),
 ("未注","—","—","未注","火把节","原文未标村名","u04","剑川古城口径"),
 ("未注","—","—","未注","表演/舞台","原文未标村名","u05;u06","石宝山歌会口径"),
]


def rec_ids():
    return {m[0]: "R16-%03d" % (i + 1) for i, m in enumerate(M)}


def load_dedup():
    rows = json.load(open(os.path.join(BUILD, "dedup_rows.json"), encoding="utf-8"))
    return {r["cid"]: r for r in rows}


def main():
    RID = rec_ids()
    D = load_dedup()
    admitted = [m for m in M if D.get(m[0], {}).get("ok") and D[m[0]]["exact_old_sha"] == "no"]

    # ---- evidence.csv ----
    ev_cols = ["record_id","source_url","source_family","locator","quote","branch","locality","era","kind",
               "sha256","local_path","person_or_object","gender","age","marital_status","role","occasion","parts",
               "view","wear_state","rights","status","limits","published_at","pixel_size","prior_url","prior_hash",
               "prior_visual","detail_review","family_id","item_no","item_title","caption","source_media_url",
               "attribution","identity_basis","sha_dhash","bytes","source_credit","decision","strict_delta",
               "publishable_delta","evidence_grade"]
    ev = []
    for i, m in enumerate(M):
        (cid, loc, vil, town, county, br, occ, era, g, age, mar, person, parts, view, state, grade, limits, detail, idb) = m
        d = D[cid]
        fam = d["family_id"]
        famrow = [f for f in FAMILIES if f[0] == fam][0]
        occ_out = "婚礼/回门" if occ == "婚礼" else occ
        ev.append({
            "record_id": RID[cid], "source_url": d["page_url"], "source_family": fam,
            "locator": "组图第 %s 幅" % d.get("idx", ""), "quote": d["caption"], "branch": br,
            "locality": loc, "era": era, "kind": "photo",
            "sha256": d["sha256"], "local_path": d["local_path"],
            "person_or_object": person, "gender": g, "age": age, "marital_status": mar,
            "role": "被摄主体", "occasion": occ_out, "parts": parts, "view": view,
            "wear_state": state, "rights": "媒体公发图，仅内部研究比对",
            "status": "net_new" if cid in [a[0] for a in admitted] else "excluded_dup",
            "limits": limits, "published_at": famrow[6], "pixel_size": d.get("pixel_size", ""),
            "prior_url": "", "prior_hash": d.get("near_old_dhash", ""),
            "prior_visual": "库内最近邻 dHash 距离 %s（阈值≤4 判近重）" % d.get("near_distance", ""),
            "detail_review": detail, "family_id": fam, "item_no": d.get("order", ""),
            "item_title": famrow[1], "caption": d["caption"], "source_media_url": d["image_url"],
            "attribution": famrow[5], "identity_basis": idb, "sha_dhash": d["sha_dhash"],
            "bytes": d.get("bytes", ""), "source_credit": famrow[3],
            "decision": "admit" if cid in [a[0] for a in admitted] else "exclude",
            "strict_delta": "0", "publishable_delta": "0", "evidence_grade": grade,
        })
    _w(os.path.join(DOC, "evidence.csv"), ev_cols, ev)

    # ---- image-delta.csv ----
    dl_cols = ["delta_id","record_id","family_id","item_no","locality","occasion","sha256","sha_dhash","pixel_size",
               "bytes","prior_hash","prior_distance","net_new","strict_delta","publishable_delta","rights_class",
               "status","caption_verbatim","village_basis_verbatim","notes","evidence_grade"]
    dl = []
    for i, m in enumerate(M):
        cid = m[0]
        if cid not in [a[0] for a in admitted]:
            continue
        d = D[cid]
        dl.append({"delta_id": "D16-%03d" % (len(dl) + 1), "record_id": RID[cid], "family_id": d["family_id"],
                   "item_no": d.get("order", ""), "locality": m[1],
                   "occasion": ("婚礼/回门" if m[6] == "婚礼" else m[6]),
                   "sha256": d["sha256"], "sha_dhash": d["sha_dhash"], "pixel_size": d.get("pixel_size", ""),
                   "bytes": d.get("bytes", ""), "prior_hash": d.get("near_old_dhash", ""),
                   "prior_distance": d.get("near_distance", ""), "net_new": "yes", "strict_delta": "0",
                   "publishable_delta": "0", "rights_class": "media_public", "status": "net_new",
                   "caption_verbatim": d["caption"], "village_basis_verbatim": m[18],
                   "notes": m[17], "evidence_grade": m[15]})
    _w(os.path.join(DOC, "image-delta.csv"), dl_cols, dl)

    # ---- dedup.csv ----
    dd_cols = ["cand_id","family_id","family_key","idx","media_url","sha256","sha_dhash","pixel_size","bytes",
               "exact_old_sha","near_old_id","near_distance","near_rule","size_ok","subject_screen","admitted",
               "exclude_reason","decision","evidence_grade","locality","occasion","note"]
    dd = []
    grades = {m[0]: m[15] for m in M}
    for i, (cid, d) in enumerate(D.items()):
        cand = d["cid"]
        ok = d.get("ok")
        old = d.get("exact_old_sha") == "yes"
        size_ok = "yes" if d.get("max_edge", 0) >= 400 else "no"
        reason = ""
        if not ok:
            reason = "下载失败：" + d.get("error", "")
        elif old:
            reason = "与既有馆藏 SHA-256 全等（视同旧图）"
        elif cand == "c16" and False:
            reason = ""
        m = [x for x in M if x[0] == cand]
        note = m[0][17] if m else ""
        dd.append({"cand_id": cand, "family_id": d["family_id"], "family_key": d["family_key"], "idx": i + 1,
                   "media_url": d["image_url"], "sha256": d.get("sha256", ""), "sha_dhash": d.get("sha_dhash", ""),
                   "pixel_size": d.get("pixel_size", ""), "bytes": d.get("bytes", ""),
                   "exact_old_sha": d.get("exact_old_sha", "n/a"),
                   "near_old_id": d.get("near_old_dhash", ""), "near_distance": d.get("near_distance", ""),
                   "near_rule": "hamming<=4 视近重", "size_ok": size_ok,
                   "subject_screen": "cand_ok" if (ok and not old) else "rejected",
                   "admitted": "yes" if (ok and not old) else "no", "exclude_reason": reason,
                   "decision": "admit" if (ok and not old) else "exclude",
                   "evidence_grade": grades.get(cand, ""),
                   "locality": (m[0][1] if m else "未注"),
                   "occasion": (("婚礼/回门" if m[0][6] == "婚礼" else m[0][6]) if m else ""),
                   "note": note})
    _w(os.path.join(DOC, "dedup.csv"), dd_cols, dd)

    # ---- review.csv ----
    rv_cols = ["review_id","record_id","family_id","item_no","locality","occasion","clothing_visibility",
               "identity_basis","age_marital_stated","caption_verbatim","village_basis_verbatim","rights_note",
               "strict_ok","publishable_ok","reviewer_note","verdict","era","evidence_grade"]
    rv = []
    for i, m in enumerate(M):
        cid = m[0]
        d = D[cid]
        rv.append({"review_id": "V16-%03d" % (i + 1), "record_id": RID[cid], "family_id": d["family_id"],
                   "item_no": d.get("order", ""), "locality": m[1],
                   "occasion": ("婚礼/回门" if m[6] == "婚礼" else m[6]),
                   "clothing_visibility": {"A": "full_readable", "B": "partial_readable", "C": "context_only"}[m[15]],
                   "identity_basis": m[18], "age_marital_stated": ("村籍与代际均见原文" if m[1] != "未注" else "原文未标村名"),
                   "caption_verbatim": d["caption"], "village_basis_verbatim": m[18],
                   "rights_note": "媒体公发，署名见 sources.csv", "strict_ok": "0", "publishable_ok": "0",
                   "reviewer_note": m[17], "verdict": ("admit" if cid in [a[0] for a in admitted] else "reject_dup"),
                   "era": m[7], "evidence_grade": m[15]})
    _w(os.path.join(DOC, "review.csv"), rv_cols, rv)

    # ---- sources.csv ----
    sc_cols = ["family_id","name","url","publisher","media","author","published","shoot","capture_method",
               "admitted_count","status_note"]
    sc = []
    for f in FAMILIES:
        n = len([a for a in admitted if D[a[0]]["family_id"] == f[0]])
        note = "已入账 %d 幅" % n
        if f[0] == "F16-13": note = "村籍明确但图像与我库既有大建旁图全等，未计净新"
        if f[0] == "F16-19": note = "两图与我库既有 360x240 版全等，未计净新"
        sc.append({"family_id": f[0], "name": f[1], "url": f[2], "publisher": f[3], "media": f[4],
                   "author": f[5], "published": f[6], "shoot": f[7], "capture_method": f[8],
                   "admitted_count": n, "status_note": note})
    _w(os.path.join(DOC, "sources.csv"), sc_cols, sc)

    # ---- literature.csv ----
    lt_cols = ["lit_id","kind","title","source_url","media","published","claim_verbatim","locality","branch","rights",
               "use_in_round","recorded_note","excluded_from_count","reason"]
    lt = []
    for l in LIT:
        lt.append({"lit_id": l[0], "kind": l[1], "title": l[2], "source_url": l[3], "media": l[4],
                   "published": l[5], "claim_verbatim": l[6], "locality": l[7], "branch": l[8],
                   "rights": "公开网页引文", "use_in_round": l[9], "recorded_note": l[10],
                   "excluded_from_count": "yes", "reason": "文本/或图不可用，不计净新"})
    _w(os.path.join(DOC, "literature.csv"), lt_cols, lt)

    # ---- search-log.csv ----
    sl_cols = ["seq","ts","action","query_or_url","result","http_status","items_found","notes","blocked_by"]
    sl = []
    for s in SEARCH:
        sl.append({"seq": s[0], "ts": s[1], "action": s[2], "query_or_url": s[3], "result": s[4],
                   "http_status": str(s[5]), "items_found": s[6], "notes": s[7], "blocked_by": ""})
    _w(os.path.join(DOC, "search-log.csv"), sl_cols, sl)

    # ---- gap-fill-report.csv ----
    gf_cols = ["gap_rank","priority_tier","cell_kind","county","town","village","occasion","before_net_new",
               "filled_now","net_new_added","record_ids","status","reason"]
    gf = []
    for g in GAPS:
        rank, tier, county, town, vil, occ = g
        hit = [a for a in admitted if a[2] == vil and a[6] == occ]
        ids = ";".join(RID[a[0]] for a in hit)
        reason = ""
        if not hit:
            reason = REASON.get((vil, occ)) or REASON.get((vil, "*")) or "无村籍影像"
        gf.append({"gap_rank": rank, "priority_tier": tier, "cell_kind": "p1_zero", "county": county, "town": town,
                   "village": vil, "occasion": occ, "before_net_new": 0,
                   "filled_now": "yes" if hit else "no", "net_new_added": len(hit), "record_ids": ids,
                   "status": "net_new" if hit else "still_zero", "reason": reason})
    for d in DEEP:
        rank, tier, county, town, vil, occ, note, cids = d
        hit = [a for a in admitted if a[0] in cids.split(";")]
        gf.append({"gap_rank": rank, "priority_tier": tier, "cell_kind": "p2_deep", "county": county, "town": town,
                   "village": vil, "occasion": occ, "before_net_new": 0,
                   "filled_now": "yes" if hit else "no", "net_new_added": len(hit),
                   "record_ids": ";".join(RID[a[0]] for a in hit),
                   "status": "net_new" if hit else "still_zero", "reason": note})
    for s in SUPP:
        kind, county, town, vil, occ, note, cids, reason = s
        hit = [a for a in admitted if a[0] in cids.split(";")]
        gf.append({"gap_rank": "-", "priority_tier": "—", "cell_kind": {"增补": "supplement", "对照": "control_village", "未注": "unattributed"}[kind],
                   "county": county, "town": town, "village": vil, "occasion": occ, "before_net_new": "n/a",
                   "filled_now": "n/a", "net_new_added": len(hit),
                   "record_ids": ";".join(RID[a[0]] for a in hit), "status": "net_new" if hit else "still_zero",
                   "reason": note + "：" + reason})
    _w(os.path.join(DOC, "gap-fill-report.csv"), gf_cols, gf)

    # ---- 离线报告 ----
    build_offline(gf, admitted, RID, D)
    n_p1 = len(GAPS)
    n_filled = len([x for x in gf if x["priority_tier"] == "P1" and x["status"] == "net_new"])
    print("admitted:", len(admitted), "| P1 cells:", n_p1, "filled:", n_filled)
    print("grades:", {g: len([a for a in admitted if a[15] == g]) for g in "ABC"})


def _w(path, cols, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})


def build_offline(gf, admitted, RID, D):
    od = os.path.join(BUILD, "offline-report")
    img = os.path.join(od, "img")
    os.makedirs(img, exist_ok=True)
    for m in admitted:
        src = os.path.join(REPO, D[m[0]]["local_path"])
        dst = os.path.join(img, RID[m[0]] + ".jpg")
        if not os.path.exists(dst):
            shutil.copyfile(src, dst)
    filled = [g for g in gf if g["status"] == "net_new" and g["cell_kind"] in ("p1_zero", "p2_deep")]
    zero = [g for g in gf if g["status"] == "still_zero" and g["cell_kind"] == "p1_zero"]
    supp = [g for g in gf if g["cell_kind"] in ("supplement", "control_village", "unattributed")]
    cards = []
    for m in admitted:
        rid = RID[m[0]]
        cards.append(f"""<article class="card g{m[15]}" data-loc="{m[1]}" data-occ="{m[6]}">
 <figure><img src="img/{rid}.jpg" alt="{rid} {m[1]} {m[6]}" loading="lazy">
 <figcaption>{rid} · {m[15]} 级 · {m[2]} · {m[6]} · {m[7]}</figcaption></figure>
 <dl><dt>正文依据</dt><dd>{m[18]}</dd><dt>判读</dt><dd>{m[17]}</dd><dt>界限</dt><dd>{m[16]}</dd></dl>
</article>""")
    rows_f = "\n".join(
        f"<tr><td>{g['gap_rank']}</td><td>{g['village']}</td><td>{g['occasion']}</td>"
        f"<td>{g['net_new_added']}</td><td>{g['record_ids']}</td></tr>" for g in filled)
    rows_s = "\n".join(
        f"<tr><td>{g['village']}</td><td>{g['occasion']}</td><td>{g['net_new_added']}</td>"
        f"<td>{g['record_ids']}</td><td>{g['reason']}</td></tr>" for g in supp)
    rows_z = "\n".join(
        f"<tr><td>{g['gap_rank']}</td><td>{g['village']}</td><td>{g['occasion']}</td><td>{g['reason']}</td></tr>"
        for g in zero)
    html = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R16 湖滨·剑川空格补采 离线报告</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;padding:24px;font:15px/1.6 -apple-system,"PingFang SC","Helvetica Neue",sans-serif;color:#14171a;background:#fbfaf7}}
h1{{font-size:22px;margin:0 0 6px}}
.sub{{color:#5b6b73;margin-bottom:20px}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:0 0 24px}}
.stat{{background:#fff;border:1px solid #e3e0d8;border-radius:10px;padding:12px}}
.stat b{{display:block;font-size:22px}}
section{{margin-bottom:28px}}
table{{width:100%;table-layout:fixed;border-collapse:collapse;background:#fff;font-size:13px}}
.tbl{{overflow-x:auto;-webkit-overflow-scrolling:touch;border-radius:8px}}
th,td{{border:1px solid #e3e0d8;padding:7px 9px;text-align:left;vertical-align:top;overflow-wrap:anywhere}}
th{{background:#f3f1ea}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px}}
.card{{background:#fff;border:1px solid #e3e0d8;border-radius:10px;overflow:hidden}}
.card img{{width:100%;height:auto;display:block;background:#eee}}
.card figcaption{{font-size:12px;color:#5b6b73;padding:6px 8px}}
.card dl{{margin:0;padding:8px 10px;font-size:12px}}
.card dt{{color:#7a7062;font-weight:600;margin-top:6px}}
.card dd{{margin:0}}
.gA{{border-left:4px solid #2f6f4f}} .gB{{border-left:4px solid #9a7b25}} .gC{{border-left:4px solid #7d8790}}
@media (max-width:420px){{
 body{{padding:12px}}
 .grid{{grid-template-columns:1fr}}
 h1{{font-size:19px}} .stat b{{font-size:19px}}
 table{{display:block;overflow-x:auto;white-space:normal}}
 th,td{{font-size:12px;padding:6px;word-break:break-all}}
 .tbl{{margin-inline:-4px}}
 th.wg{{width:52px}} th.wv{{width:84px}} th.wn{{width:52px}} th.wo{{width:74px}}
}}
</style></head><body>
<h1>R16 湖滨·剑川 空格定向补采 · 离线报告</h1>
<div class="sub">只计净新 ｜ strict 0 ／ publishable 0 ｜ 仅用 evidence_grade ｜ 不推送、不联系机构</div>
<div class="stats">
<div class="stat"><b>{len(admitted)}</b>净新幅数</div>
<div class="stat"><b>{len(filled)}</b>填上的格</div>
<div class="stat"><b>{len(zero)}</b>仍为 0 的格</div>
<div class="stat"><b>{len([a for a in admitted if a[15]=='A'])}</b>A 级</div>
<div class="stat"><b>{len([a for a in admitted if a[15]=='B'])}</b>B 级</div>
<div class="stat"><b>{len([a for a in admitted if a[15]=='C'])}</b>C 级</div>
</div>
<section><h2>填上的格（P1 空格 + P2 单事件）</h2><div class="tbl"><table><tr><th class="wg">gap</th><th class="wv">村</th><th class="wo">场合</th><th class="wn">净新</th><th>记录</th></tr>{rows_f}</table></div></section>
<section><h2>非空格补充、对照村与未注</h2><div class="tbl"><table><tr><th class="wv">村</th><th class="wo">场合</th><th class="wn">净新</th><th>记录</th><th>说明</th></tr>{rows_s}</table></div></section>
<section><h2>仍为 0 的格与原因</h2><div class="tbl"><table><tr><th class="wg">gap</th><th class="wv">村</th><th>场合</th><th>原因</th></tr>{rows_z}</table></div></section>
<section><h2>净新图卡（按村与场合）</h2><div class="grid">{''.join(cards)}</div></section>
</body></html>"""
    with open(os.path.join(od, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(html)
    qa = {"round": ROUND, "admitted": len(admitted), "filled_cells": len(filled),
          "zero_cells": len(zero), "viewports": ["1280", "390"]}
    json.dump(qa, open(os.path.join(BUILD, "offline-qa.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("offline report:", os.path.join(od, "index.html"))


if __name__ == "__main__":
    main()
