#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Round r18 adjudication: interpretive fields only, keyed by cand_id.

Technical fields (sha256, sha_dhash, pixel size, bytes, media url, page title,
publish date, local path) are read back from build/candidates/*.csv at build time,
so this file contains no hash or size that a person typed.

Fields
  locality      村/街落点，缺则写“镇级”，不推断村级
  town          所属乡镇（街道）
  village_basis 原文中证明村籍的那一句，逐字抄录
  village_status  determined / paragraph_pos / township_only / specimen
  occasion      场合
  caption      原图注；无逐图说明写“无”
  part          服饰与器物的判读（只写看得见的）
  view          视角
  wear          穿着状态
  people        人物（性别/年龄段/数量）
  grade         A=结构性可判读 B=可读但受遮挡/距离限制 C=仅群体层面或服饰不可辨
  limits        本幅的限制
  role_objects  角色/器物
"""
DATA = {
    # ---------------- 挖色镇 海印村 接本主 2025-02-07 ----------------
    "F02-c02": dict(
        locality="海印村", town="挖色镇", village_status="determined",
        village_basis="2月7日，大理市挖色镇海印村沉浸在一片欢乐与祥和之中，一年一度的“接本主”民俗活动如期举行。",
        occasion="接本主", caption="无",
        part="抬龛男子短夹克、便裤；右侧女性头裹素色头帕、着深色上衣。围腰与绣花细节被人群遮挡，不可判读。",
        view="正面偏侧", wear="节庆便装与盛装混穿", people="男 4／女 3，中青年为主",
        grade="B", limits="队伍紧凑，围腰与鞋被遮挡", role_objects="彩扎神龛、抬杠"),
    "F02-c04": dict(
        locality="海印村", town="挖色镇", village_status="determined",
        village_basis="2月7日，大理市挖色镇海印村沉浸在一片欢乐与祥和之中，一年一度的“接本主”民俗活动如期举行。",
        occasion="接本主", caption="无",
        part="舞狮者着彩扎狮衣（表演装）；夹道村民为冬季便装，个别女性包头帕。",
        view="正面", wear="表演装／便装", people="男 2 舞狮者，群众数十",
        grade="C", limits="服饰主体为狮具，人物衣着被遮挡", role_objects="红狮头、彩球"),
    "F02-c05": dict(
        locality="海印村", town="挖色镇", village_status="determined",
        village_basis="2月7日，大理市挖色镇海印村沉浸在一片欢乐与祥和之中，一年一度的“接本主”民俗活动如期举行。",
        occasion="接本主", caption="无",
        part="抬轿男子普遍着深色夹克与工装裤；左侧女性包头帕。轿衣为红绿彩绣，非人体服饰。",
        view="侧 3/4", wear="便装", people="男 6，围观女若干",
        grade="C", limits="人体服饰以冬装为主，白族服饰部件仅头帕可辨", role_objects="彩扎神轿、抬杠"),
    "F02-c06": dict(
        locality="海印村", town="挖色镇", village_status="determined",
        village_basis="2月7日，大理市挖色镇海印村沉浸在一片欢乐与祥和之中，一年一度的“接本主”民俗活动如期举行。",
        occasion="接本主", caption="无",
        part="金花队：红地立领上衣配白色长袖内衬，红白拼色绣花围腰系彩带，白色长裤，头顶红色包头并缀绒球与花饰，耳坠明显；手持霸王鞭与花束。",
        view="正面，四人并列", wear="节日盛装，全新整洁", people="女 4，中年",
        grade="A", limits="裤脚与鞋被前排遮挡", role_objects="霸王鞭、花束"),
    "F02-c07": dict(
        locality="海印村", town="挖色镇", village_status="determined",
        village_basis="2月7日，大理市挖色镇海印村沉浸在一片欢乐与祥和之中，一年一度的“接本主”民俗活动如期举行。",
        occasion="接本主", caption="无",
        part="舞狮者着蓝色狮衣；随行村民冬季便装，个别女性包头帕。远景可见洱海岸线。",
        view="正面", wear="表演装／便装", people="男 10 余，群众数十",
        grade="C", limits="人物小，服饰细节不可判读", role_objects="蓝狮、彩旗"),

    # ---------------- 凤仪镇 火把节 2025-07-19 ----------------
    "F03-c02": dict(
        locality="凤仪镇（集镇）", town="凤仪镇", village_status="township_only",
        village_basis="7月19日（农历六月二十五），一年一度的传统火把节到来。一大清早，凤仪镇各族群众就忙着抬火把。",
        occasion="火把节", caption="无",
        part="竖火把与围观人群；夜间逆光，衣着仅可辨为夏季便装。",
        view="仰视全景", wear="便装", people="群众数十",
        grade="C", limits="夜间逆光，服饰完全不可判读", role_objects="大火把、升斗、彩旗"),
    "F03-c03": dict(
        locality="凤仪镇（集镇）", town="凤仪镇", village_status="township_only",
        village_basis="7月19日（农历六月二十五），一年一度的传统火把节到来。一大清早，凤仪镇各族群众就忙着抬火把。",
        occasion="火把节", caption="无",
        part="撒松香、耍小火把的人群；火光下衣着为短袖便装，未见白族服饰部件。",
        view="正面中景", wear="便装", people="男 10 余",
        grade="C", limits="强光与烟尘遮挡，服饰不可判读", role_objects="小火把、松香粉"),

    # ---------------- 挖色镇 光邑村 接本主 2023-03-01 ----------------
    "F08-c01": dict(
        locality="光邑村", town="挖色镇", village_status="determined",
        village_basis="3月1日，大理市挖色镇光邑村迎来了一年一度的接本主民俗活动。村里的老老少少穿上节日的盛装。",
        occasion="接本主", caption="村里的老老少少穿上节日的盛装，迎着明媚的春光“接本主”，个个喜笑颜开",
        part="白色长袖上衣外罩红色对襟短坎肩，红白拼色绣花围腰系彩带，白色长裤；头顶红色包头缀绒球，戴墨镜与耳饰；手持彩巾。",
        view="正面，行进列队", wear="节日盛装", people="女 5 可见，中年",
        grade="A", limits="后排腿部被前排遮挡，鞋不可见", role_objects="彩巾、霸王鞭"),
    "F08-c02": dict(
        locality="光邑村", town="挖色镇", village_status="determined",
        village_basis="3月1日，大理市挖色镇光邑村迎来了一年一度的接本主民俗活动。村里的老老少少穿上节日的盛装。",
        occasion="接本主", caption="每途经一户人家，主人都会燃起松香、点燃鞭炮，欢迎“本主”",
        part="倚栏观礼的老年女性：头裹白地印花毛巾并以黑帕压边，蓝、红上衣，深色围腰系带，长裤。",
        view="正面半身", wear="盛装（观礼）", people="女 5，老年",
        grade="B", limits="下半身被栏杆遮挡，围腰纹样模糊", role_objects="铁栏、松香烟"),
    "F08-c03": dict(
        locality="光邑村", town="挖色镇", village_status="determined",
        village_basis="3月1日，大理市挖色镇光邑村迎来了一年一度的接本主民俗活动。村里的老老少少穿上节日的盛装。",
        occasion="接本主", caption="无（横幅可读“光邑本主节文艺联欢会”）",
        part="院内文艺队：红坎肩配白袖、红白绣花围腰、白裤，红色包头；队形整齐。",
        view="俯拍正面", wear="节日盛装", people="女 8 以上，中年",
        grade="B", limits="俯拍距离较远，绣纹细节不足", role_objects="院内横幅、音响"),

    # ---------------- 挖色镇（村级未注）本主节 2018-02 ----------------
    "F09-c01": dict(
        locality="挖色（原文未点村）", town="挖色镇", village_status="township_only",
        village_basis="标题《热闹非凡的挖色本主节》；“挖色村和海印村迎送的本主分为上本主和下本主”见同镇文献。",
        occasion="本主节（迎本主）", caption="村民摆起丰盛的果品香案迎接本主的到来",
        part="持香列队的女性：黑、蓝头帕包头，蓝或青上衣，深色绣花围腰，长裤；前排老者戴帽。",
        view="侧面，队列纵深", wear="节日盛装", people="女 8 以上，中老年为主",
        grade="B", limits="香案烟雾遮挡，围腰纹样不可细辨", role_objects="香案、供果、香烛"),
    "F09-c02": dict(
        locality="挖色（原文未点村）", town="挖色镇", village_status="township_only",
        village_basis="标题《热闹非凡的挖色本主节》",
        occasion="本主节（迎本主）", caption="盛大的接本主活动（神轿行经街巷）",
        part="抬轿与随行以冬季便装为主，个别女性包头帕；服饰主体被烟雾与人墙遮挡。",
        view="正面中景", wear="便装", people="男 10 余，群众数十",
        grade="C", limits="烟雾浓，服饰不可判读", role_objects="神轿、松香"),
    "F09-c03": dict(
        locality="挖色（原文未点村）", town="挖色镇", village_status="township_only",
        village_basis="标题《热闹非凡的挖色本主节》",
        occasion="本主节（迎本主）", caption="村民们一路耍龙耍狮，唱大本曲，打霸王鞭，跳双飞燕，载歌载舞，接本主进村",
        part="沿路舞龙队列与两侧观众，均为便装；远处可见海与山。",
        view="侧面远景", wear="便装", people="男 20 余",
        grade="C", limits="远景，服饰不可判读", role_objects="布龙、彩旗"),

    # ---------------- 挖色村 正月初八 接本主 2023-01-29 ----------------
    "F10-c04": dict(
        locality="挖色村", town="挖色镇", village_status="determined",
        village_basis="挖色村第四党支部书记、村民小组长 杨克湫（采访说明）",
        occasion="接本主（正月初八）", caption="挖色村第四党支部书记、村民小组长 杨克湫",
        part="男：黑色宽檐礼帽，白色立领对襟衬衣，外罩深蓝对襟比甲，襟边与下摆绣白色团花，红色内衬露出领口；面色黧黑，中老年。",
        view="正面近景半身", wear="节日男装（礼帽＋比甲）", people="男 1，中老年",
        grade="A", limits="下裳不入画", role_objects="话筒、彩扎背景"),

    # ---------------- 双廊镇 大建旁村 ----------------
    "F11-c01": dict(
        locality="大建旁村", town="双廊镇", village_status="determined",
        village_basis="大年初四一大早，大理市双廊镇大建旁村迎“本主”的队伍就浩浩荡荡地出发了",
        occasion="接本主（正月初四）", caption="大年初四一大早，大理市双廊镇大建旁村迎“本主”的队伍就浩浩荡荡地出发了",
        part="舞龙者与随行村民，冬季便装为主，远处可见白族民居门楼。",
        view="正面中景", wear="便装", people="男 8 余，群众数十",
        grade="C", limits="图片源为转载低分辨率（539×405），服饰不可判读", role_objects="布龙、民居门楼"),
    "F12-c01": dict(
        locality="大建旁村", town="双廊镇", village_status="determined",
        village_basis="大年初四迎“本主”。秦蒙琳 摄（稿中双廊镇大建旁村接本主）",
        occasion="接本主（正月初四）", caption="大年初四迎“本主”。秦蒙琳 摄",
        part="龙灯队在本主庙前盘龙，队员夏季/冬季便装混杂；庙门彩绘与对联清楚。",
        view="正面全景", wear="便装", people="男 10 余，群众数十",
        grade="C", limits="以庙宇与龙为主，人物服饰不可判读", role_objects="布龙、本主庙门楼"),

    # ---------------- 海东镇 金梭岛村 ----------------
    "F13-c01": dict(
        locality="金梭岛村", town="海东镇", village_status="determined",
        village_basis="金梭岛村欢庆本主节（标题）；村民们身着节日盛装，组成接佛队伍",
        occasion="接本主（接佛）", caption="村民们身着节日盛装，组成接佛队伍，前往指定地点恭迎本主佛像",
        part="抬像者深色便装；两侧女性头裹白色毛巾帕，蓝上衣，深色围腰；神像着彩衣。",
        view="正面中景", wear="盛装与便装混穿", people="男 4、女 6，中老年",
        grade="B", limits="画面为小幅转载（533×430），绣纹不可判读", role_objects="本主坐像、抬架"),
    "F13-c02": dict(
        locality="金梭岛村", town="海东镇", village_status="determined",
        village_basis="金梭岛村欢庆本主节（标题）",
        occasion="接本主（陆路巡游）", caption="水路巡游结束后，村民们继续护佑神像沿村中主道路开展陆路巡游",
        part="前导执红旗者便装；队中女性包头帕、着红蓝上衣；神轿彩绣。",
        view="正面偏侧", wear="盛装与便装混穿", people="男 6、女 4",
        grade="B", limits="队伍行进，下半身多被遮挡", role_objects="红旗、神轿"),

    # ---------------- 海东镇 文笔村 ----------------
    "F14-c01": dict(
        locality="文笔村", town="海东镇", village_status="determined",
        village_basis="全村老小身着节日盛装，一路敲锣打鼓，耍起狮子来到老太庙（文笔村）",
        occasion="接本主", caption="全村老小身着节日盛装，一路敲锣打鼓，耍起狮子来到老太庙",
        part="前排女性白毛巾包头（白族包头的日常形制），白上衣、深色对襟坎肩，深色围腰系带，长裤；手端供盘。",
        view="正面近景", wear="节日盛装", people="女 4、男 2，中老年",
        grade="A", limits="围腰以下被供盘与人群遮挡", role_objects="供盘、香烛、老太庙门"),
    "F14-c02": dict(
        locality="文笔村", town="海东镇", village_status="determined",
        village_basis="将本主张公太婆及其儿子阿亮和孙子共16尊雕像，用銮轿抬着绕村子一圈（文笔村）",
        occasion="接本主（绕村）", caption="将本主张公太婆及其儿子阿亮和孙子共16尊雕像，用銮轿抬着绕村子一圈",
        part="执旗与抬轿者均为便装；銮轿与神像彩衣为器物。",
        view="背面偏侧", wear="便装", people="男 6",
        grade="C", limits="人物多背向镜头，服饰不可判读", role_objects="红旗、銮轿"),

    # ---------------- 海东镇 文笔村 2026 ----------------
    "F15-c01": dict(
        locality="文笔村", town="海东镇", village_status="determined",
        village_basis="文笔村：“接本主”民俗活动热闹启幕。村民身着盛装、敲锣打鼓、舞狮鸣炮",
        occasion="接本主", caption="文笔村：“接本主”民俗活动热闹启幕。村民身着盛装、敲锣打鼓、舞狮鸣炮",
        part="火盆与彩旗之间的人群，红衣队列前排；个体服饰被烟雾与人群遮挡。",
        view="正面全景", wear="盛装（群体）", people="群众数十",
        grade="C", limits="烟雾弥漫，只见红衣成片，部件不可判读", role_objects="火盆、彩旗、狮具"),
    "F15-c02": dict(
        locality="文笔村", town="海东镇", village_status="determined",
        village_basis="从老太庙将16尊本主雕像抬至村中心供奉祭拜（文笔村）",
        occasion="接本主", caption="从老太庙将16尊本主雕像抬至村中心供奉祭拜",
        part="抬像男子便装；神像戴冠、披红。巷道两侧为白族民居门楼。",
        view="正面中景", wear="便装", people="男 5",
        grade="C", limits="以神像为主体，人体服饰不可判读", role_objects="本主坐像、抬架、门楼"),

    # ---------------- 海东镇 赶集 ----------------
    "F16-c01": dict(
        locality="海东镇（村籍未注）", town="海东镇", village_status="township_only",
        village_basis="大理海东镇的赶集日（标题）；正文未点村",
        occasion="赶街", caption="赶集那天，一位身穿黑色上衣的老年女性背着一个大篮子，在市场里穿梭",
        part="老年女性：黑色上衣、深色长裤、头裹印花头巾，背大竹篮，竹篮压弯背影。",
        view="背面偏侧", wear="日常", people="女 1，老年",
        grade="B", limits="背向镜头，正面部件不可见；来源为美篇个人图文（750×500）", role_objects="竹背篮、集市摊棚"),

    # ---------------- 挖色镇 大城村 集市 ----------------
    "F19-c01": dict(
        locality="大城村", town="挖色镇", village_status="paragraph_pos",
        village_basis="大城村隶属云南省大理白族自治州大理市挖色镇……每逢集市，不止大城村，周边村子的村民们也都会来到集市购买",
        occasion="赶街", caption="每逢集市，不止大城村，周边村子的村民们也都会来到集市购买",
        part="前景女性头戴花饰宽檐帽、外罩蓝布围裙、白手套；后排摊贩便装；牌坊彩画清楚。",
        view="正面中景", wear="日常（劳作）", people="女 1 前景、男 2、群众数十",
        grade="B", limits="村籍按正文段落位置判读，图注未点村；帽饰非典型白族包头", role_objects="牌坊、菜摊、背篓"),

    # ---------------- 挖色 本主庙 迎送 ----------------
    "F20-c01": dict(
        locality="挖色（原文未点村）", town="挖色镇", village_status="township_only",
        village_basis="挖色各村对本主的崇拜也有差异……最早的本主庙是南诏阁逻凤时期修建的沙漠庙",
        occasion="本主节（迎送）", caption="挖色各村对本主的崇拜也有差异（本主庙门前迎送场景）",
        part="庙门前人群：女性多头裹白毛巾帕、蓝上衣；男性便装；香炉烟浓。",
        view="正面全景", wear="盛装与便装混穿", people="群众数十",
        grade="B", limits="人物密集，围腰与绣纹不可判读", role_objects="本主庙门楼、香炉、彩旗"),
    "F20-c02": dict(
        locality="大城村", town="挖色镇", village_status="paragraph_pos",
        village_basis="大城村过本主节规格较高，按皇家礼仪迎送出像本主",
        occasion="本主节（出像迎送）", caption="大城村过本主节规格较高，按皇家礼仪迎送出像本主",
        part="抬像者便装；红帐、彩绣轿衣、神像冠服为器物；两侧民居门楼与石阶。",
        view="侧面中景", wear="便装", people="男 8 余",
        grade="C", limits="人物服饰为便装，红帐遮挡主体", role_objects="红帐、神像、抬架"),

    # ---------------- 凤仪镇 春醮会（2018 搜狐） ----------------
    "F21-c01": dict(
        locality="凤仪镇（四条街）", town="凤仪镇", village_status="township_only",
        village_basis="每年由凤仪的东、西、南、北四条街轮流主办",
        occasion="春醮会（正月十五）", caption="来自凤仪镇各个村委会的文艺队都齐聚这里，大家身着节日的盛装",
        part="街景全景，彩旗与人群；个体服饰不可判读。",
        view="俯拍街景", wear="便装与表演装混杂", people="群众百余",
        grade="C", limits="距离远，服饰不可判读", role_objects="彩旗、街屋"),
    "F21-c02": dict(
        locality="凤仪镇（四条街）", town="凤仪镇", village_status="township_only",
        village_basis="每年由凤仪的东、西、南、北四条街轮流主办",
        occasion="春醮会（高跷表演）", caption="有舞龙的，有跳舞的，有打腰鼓的，一条街从街头到街尾",
        part="踩高跷扮相：女着粉色绣花上衣与长裙、头戴花冠式头饰；男着黄绿戏衣、戴高帽；均为表演扮相。",
        view="正面全身", wear="表演扮相（戏装）", people="女 1、男 1，青壮年",
        grade="B", limits="属戏曲扮相，不可当作日常白族服饰", role_objects="高跷、彩扇"),
    "F21-c03": dict(
        locality="凤仪镇（四条街）", town="凤仪镇", village_status="township_only",
        village_basis="每年由凤仪的东、西、南、北四条街轮流主办",
        occasion="春醮会（游街巡演）", caption="除了文艺队为群众们表演节目，还将进行游街巡演",
        part="舞龙队统一着装：白色上衣、蓝地绣花坎肩、白裤；鼓乐手黄衣；龙身为彩扎。",
        view="正面群像", wear="表演装", people="男 10 余",
        grade="B", limits="集体合影，个体细节被压缩", role_objects="布龙、鼓、彩旗"),

    # ---------------- 凤仪镇 春醮会 2025 云南网 ----------------
    "F23-c03": dict(
        locality="凤仪镇（四条街）", town="凤仪镇", village_status="township_only",
        village_basis="来自凤仪镇各村委会的文艺队齐聚",
        occasion="春醮会（迎会巡游）", caption="无（正文：文艺队齐聚，舞龙舞狮、秧歌花灯等轮番上演）",
        part="秧歌队群像：红衣、花帽、彩扇，动作整齐；作为表演装记录。",
        view="正面中景", wear="表演装", people="女 8 以上",
        grade="B", limits="人群交叠，单人形制难分离", role_objects="彩扇、花帽"),
    "F23-c04": dict(
        locality="凤仪镇（四条街）", town="凤仪镇", village_status="township_only",
        village_basis="来自凤仪镇各村委会的文艺队齐聚",
        occasion="春醮会（迎会巡游）", caption="无（正文：花灯舞蹈队身着传统服饰，携手踏歌）",
        part="花灯队女性：黄色上衣、绿色长裙、红腰带，手持花束与彩巾，头饰高耸。",
        view="正面半身", wear="表演装", people="女 2 清晰，后随数人",
        grade="B", limits="表演扮相，非日常服饰；下摆被前景遮挡", role_objects="花束、彩巾"),
    "F23-c08": dict(
        locality="凤仪镇（四条街）", town="凤仪镇", village_status="township_only",
        village_basis="来自凤仪镇各村委会的文艺队齐聚",
        occasion="春醮会（迎会巡游）", caption="无（正文：秧歌花灯、民间杂艺等传统表演轮番上演）",
        part="彩衣扮相群像：红地绣花衣配绿腰带、头戴花冠式头饰，面部浓妆；属迎会扮相。",
        view="正面群像", wear="表演扮相", people="女 5、男 2",
        grade="B", limits="扮相与日常服饰需分开记账", role_objects="彩衣、花冠、彩带"),

    # ---------------- 凤仪镇 春醮会 2026 云南网 ----------------
    "F24-c09": dict(
        locality="凤仪镇（四条街）", town="凤仪镇", village_status="township_only",
        village_basis="巡游队伍从凤仪北街浩荡出发，沿着中心街道蜿蜒前行",
        occasion="春醮会（迎会巡游）", caption="无（正文：龙灯队、舞狮队、四帅马队、主帅等巡游方阵）",
        part="儿童彩装队列：红、绿、黄拼色上衣与长裤，头戴彩冠；手持小旗。",
        view="正面中景", wear="表演装", people="儿童 6 以上",
        grade="B", limits="儿童扮相，非成人日常形制", role_objects="小旗、彩冠"),
    "F24-c10": dict(
        locality="凤仪镇（四条街）", town="凤仪镇", village_status="township_only",
        village_basis="巡游队伍从凤仪北街浩荡出发，沿着中心街道蜿蜒前行",
        occasion="春醮会（竹马扮相）", caption="无（正文：彩扎台阁、龙船等传统道具，皆是老人们精心扎制而成）",
        part="骑竹马扮相的老妇：黄衣红裙、胸系竹马道具，头裹头帕并戴墨镜；旁有执扇者。",
        view="正面半身", wear="表演扮相", people="女 2，老年",
        grade="B", limits="竹马遮挡躯干，只见上半身与头饰", role_objects="竹马道具、团扇"),
    "F24-c16": dict(
        locality="凤仪镇（四条街）", town="凤仪镇", village_status="township_only",
        village_basis="巡游队伍从凤仪北街浩荡出发，沿着中心街道蜿蜒前行",
        occasion="春醮会（观会）", caption="无（正文：队伍所经之处，观众纷纷拿出手机记录精彩瞬间）",
        part="观会老年女性：头裹印花头巾并簪花，蓝色上衣，深色外褂；面部有彩绘痕迹。",
        view="正面特写", wear="盛装（观会）", people="女 1，老年",
        grade="B", limits="仅半身，围腰与下裳不可见", role_objects="手机、人群"),

    # ---------------- 上关镇 兆邑村 传习所 ----------------
    "F25-c02": dict(
        locality="兆邑村", town="上关镇", village_status="determined",
        village_basis="大理生态文化保护实验区—白族服饰传习所坐落在大理市上关镇兆邑村",
        occasion="服饰传习（培训班）", caption="无（横幅：大理文化生态保护实验区 白族服饰技艺传习所传承培训班）",
        part="两排学员合影：成人头裹白毛巾帕并压黑帕，儿童着红色绣花上衣与围裙；前排置绣片与工具。",
        view="正面合影", wear="盛装（课堂）", people="女 12、儿童 5",
        grade="B", limits="合影距离，个体绣纹不可判读", role_objects="横幅、绣片、针线"),
    "F25-c03": dict(
        locality="兆邑村", town="上关镇", village_status="determined",
        village_basis="大理生态文化保护实验区—白族服饰传习所坐落在大理市上关镇兆邑村",
        occasion="服饰传习（展厅）", caption="无（正文：传习所一楼就是一个展厅）",
        part="刘茂菲坐于绣案前：白色头帕压黑帕并簪花，红色外套，蓝色围裙；身后模特着深色对襟衣与绣花围腰。",
        view="正面中景", wear="日常劳作（传习）", people="女 1，中年",
        grade="A", limits="模特为陈列品，需与真人分开读", role_objects="绣案、模特、书法条幅"),
    "F25-c04": dict(
        locality="兆邑村", town="上关镇", village_status="determined",
        village_basis="大理生态文化保护实验区—白族服饰传习所坐落在大理市上关镇兆邑村",
        occasion="服饰传习（刺绣）", caption="无（正文：每天过来学习的学员就是坐在这里，相互学习，一起创作）",
        part="围桌刺绣的学员：白毛巾帕包头、深色对襟上衣、蓝布围裙；桌面铺绣片与彩线。",
        view="侧上俯拍", wear="日常劳作", people="女 6，中年",
        grade="B", limits="低头姿态，头饰正面不可见", role_objects="绣片、彩线、木桌"),
    "F25-c05": dict(
        locality="兆邑村", town="上关镇", village_status="determined",
        village_basis="大理生态文化保护实验区—白族服饰传习所坐落在大理市上关镇兆邑村",
        occasion="服饰传习（刺绣）", caption="无（正文：年纪最大的76岁，年纪最小的仅有10岁）",
        part="五人刺绣：白头帕压黑帕、红或蓝上衣、深色围腰；右侧女童着粉衣；桌面绷绣架。",
        view="正面围坐", wear="日常劳作", people="女 4、女童 2",
        grade="B", limits="围坐遮挡下裳", role_objects="绣架、绷子"),
    "F25-c06": dict(
        locality="兆邑村", town="上关镇", village_status="determined",
        village_basis="大理生态文化保护实验区—白族服饰传习所坐落在大理市上关镇兆邑村",
        occasion="服饰传习（授艺）", caption="无（正文：刘茂菲的爱人李文飞也是白族服饰市级传承人）",
        part="刘茂菲俯身为女童整理衣领：白色立领上衣外罩黑地绣花坎肩，袖口与襟边绣花清楚；女童着紫色绣花上衣。",
        view="侧面近景", wear="日常劳作（盛装）", people="女 2（成年、儿童）",
        grade="A", limits="下裳不入画", role_objects="绣花坎肩、衣领"),
    "F25-c07": dict(
        locality="兆邑村", town="上关镇", village_status="determined",
        village_basis="大理生态文化保护实验区—白族服饰传习所坐落在大理市上关镇兆邑村",
        occasion="服饰传习（刺绣）", caption="无（正文：段秀全几乎天天都会来）",
        part="两位老妇对坐理线：白毛巾帕包头、蓝地绣花上衣、黑色围腰；手部动作清楚。",
        view="正面半身", wear="日常劳作", people="女 2，老年",
        grade="A", limits="下半身被桌沿遮挡", role_objects="绣线、布片"),
    "F25-c12": dict(
        locality="兆邑村", town="上关镇", village_status="determined",
        village_basis="大理生态文化保护实验区—白族服饰传习所坐落在大理市上关镇兆邑村",
        occasion="服饰传习（陈列）", caption="无（正文：旁边的展览室里展出的是刘茂菲的一些白族服饰藏品以及学员作品）",
        part="六具模特分列：白地绣花上衣配黑坎肩、红地绣花衣、蓝地长衣等，头饰有白头帕、黑帕、花冠三类；可作形制比对。",
        view="正面全景", wear="陈列品", people="模特 6（无人）",
        grade="A", limits="陈列品，非穿着状态；不能据此判定某村形制", role_objects="模特、展柜"),

    # ---------------- 挖色镇 开海节 2023-10-21 ----------------
    "F26-c01": dict(
        locality="挖色（码头）", town="挖色镇", village_status="township_only",
        village_basis="在挖色码头小广场上，大理各族人民唱歌、跳舞、舞龙舞狮",
        occasion="开海节（生态调控启动仪式）", caption="当天，还举行了渔获物公益拍卖及捐款活动",
        part="台上女性着白族盛装（红上衣、白围腰、头帕），男性着蓝布对襟褂；人物小。",
        view="正面中景", wear="节庆盛装", people="男 3、女 2",
        grade="B", limits="距离较远，绣纹不可判读", role_objects="舞台、拍卖台"),
    "F26-c02": dict(
        locality="挖色（码头）", town="挖色镇", village_status="township_only",
        village_basis="在挖色码头小广场上，大理各族人民唱歌、跳舞、舞龙舞狮",
        occasion="开海节（广场歌舞）", caption="在挖色码头小广场上，大理各族人民唱歌、跳舞、舞龙舞狮",
        part="围圈起舞的妇女：白毛巾帕包头、蓝上衣配白围腰、深色长裤；动作张开双臂。",
        view="背面群像", wear="节庆盛装", people="女 10 余",
        grade="B", limits="多背向镜头，正面围腰纹样不可见", role_objects="广场、彩旗、洱海"),

    # ---------------- 挖色镇 康廊村 渔事 ----------------
    "F27-c01": dict(
        locality="康廊村", town="挖色镇", village_status="determined",
        village_basis="挖色镇康廊村的村民王绍发在晚饭后就开始整理网具准备出海捕鱼",
        occasion="渔事（夜捕归港）", caption="当天边露出鱼肚白，渔民们一夜未眠捕得的鱼，被鱼商收购而空",
        part="渔船上人影，着深色作业服；服饰部件与颜色均不可判读。",
        view="侧逆光远景", wear="劳作", people="男 2（剪影）",
        grade="C", limits="逆光剪影，服饰不可判读，仅作渔事场合证据", role_objects="木渔船、渔网、鱼灯"),

    # ---------------- 海东镇 向阳村 ----------------
    "F28-c01": dict(
        locality="向阳村", town="海东镇", village_status="determined",
        village_basis="向阳村迎新春：非遗大本曲表演、歌舞表演（地点：向阳村委会院内）",
        occasion="迎新春（文艺汇演）", caption="向阳村迎新春：非遗大本曲表演、歌舞表演",
        part="舞台群舞：红上衣、白围腰、白帽/白头饰，队形成排；观众围于台前。",
        view="俯拍全景", wear="表演盛装", people="女 10 余、观众数十",
        grade="B", limits="俯拍距离远，个体形制难分离", role_objects="舞台、彩旗、院坝"),

    # ---------------- 云南省博 白族服饰精品展（标本） ----------------
    "F30-c01": dict(
        locality="海东（镇级）", town="海东镇", village_status="specimen",
        village_basis="展签：“海东老年赶会服”",
        occasion="服饰标本（赶会）", caption="海东老年赶会服：头戴蓝色围巾、黑色纱帕包头，上身穿右祍深色前短后长的长衣，领口、衣边及袖口用黑布条滚边，外穿右祍领褂，胸前挂三须银链。腰系双面绣花把手的黑色素面围腰，下身穿直筒长裤，脚穿船型绣花鞋。肩挂精美的绣花香包，绣花图案精美，色彩艳丽，香包下缀银饰或手工编织毛线装饰。胸前挂一串佛珠，手拿罄铃。",
        part="蓝地斜角包头（压黑纱帕）、深色右衽前短后长长衣外罩右衽领褂、黑色素面围腰（双面绣花把手）、直筒长裤、船型绣花鞋、绣花香包与三须银链、罄铃。",
        view="正面全身，深色背景", wear="成套着装（展陈）", people="女 1，中年",
        grade="A", limits="影棚标本，非现场穿着；镇级归属，村级未注", role_objects="绣花香包、银链、罄铃"),
    "F30-c02": dict(
        locality="绕三灵（无村籍）", town="—", village_status="specimen",
        village_basis="展签：“白族绕三灵服装”（男）",
        occasion="服饰标本（绕三灵男装）", caption="男服头戴四方小八角帽。戴饰绒球的墨镜顶绣蝴蝶花卉纹，帽沿下缀有红、黄、蓝、绿的绒球。身穿浅色对襟衣，外套深色比甲。下身穿深色裤子，脚穿饰绒球的绣花布凉鞋。",
        part="四方小八角帽缀彩色绒球、浅色对襟衣、深色比甲、深色长裤、绣花布凉鞋。",
        view="正面全身", wear="成套着装（展陈）", people="男 1，青年",
        grade="A", limits="影棚标本；无村籍，仅可作绕三灵场合形制", role_objects="八角帽、绒球、凉鞋"),
    "F30-c03": dict(
        locality="绕三灵（无村籍）", town="—", village_status="specimen",
        village_basis="展签：“白族绕三灵服装”（男女合影）",
        occasion="服饰标本（绕三灵男女装）", caption="白族绕三灵服装（男女合影）",
        part="男：八角帽、对襟衣、深色比甲、蓝裤；女：红地绣花上衣配白袖、黑坎肩、绣花围裙，头戴花冠式头饰并覆白帕。二人持道具。",
        view="正面全身合影", wear="成套着装（展陈）", people="男 1、女 1，青年",
        grade="A", limits="影棚标本；无村籍", role_objects="花冠、绣花围裙、道具"),

    # ---------------- 上关镇 兆邑村 刘茂菲工作室 2025 ----------------
    "F32-c01": dict(
        locality="兆邑村", town="上关镇", village_status="determined",
        village_basis="走进大理市上关镇兆邑村刘茂菲的云南民族服饰工作室",
        occasion="服饰传习（工作室陈列）", caption="走进大理市上关镇兆邑村刘茂菲的云南民族服饰工作室……与身着白族传统盛装的模特交相辉映",
        part="前排模特戴红花冠式头饰（绢花与绒球堆叠）、黑地绣花披肩、佩绣花香包并系长流苏；后排模特着蓝地长衣、绣花围腰与白头帕。",
        view="正面中景，侧光", wear="陈列品", people="模特 4（无人）",
        grade="A", limits="玻璃展柜反光；陈列品不能等同某村穿着实例", role_objects="花冠、绣花香包、流苏"),

    # ---------------- 海东镇 文笔村 咬犁头 2025 ----------------
    "F31-c02": dict(
        locality="文笔村", town="海东镇", village_status="determined",
        village_basis="这是文笔村一年一度的咬犁头，也是文笔村春节门前会接佛节的传统表演节目",
        occasion="咬犁头（非遗展演）", caption="三个长者在香案前放声唱着“入神词”，唱毕，走到火场",
        part="香案前长者：红色长袖上衣、深色裤，头戴黑帽或光头；鞋为黑布鞋。",
        view="正面中景", wear="仪式便装（红上衣）", people="男 3，老年",
        grade="C", limits="以仪式动作与香案为主，服饰部件有限", role_objects="香案、供品、犁头、火塘"),
    "F31-c03": dict(
        locality="文笔村", town="海东镇", village_status="determined",
        village_basis="这是文笔村一年一度的咬犁头，也是文笔村春节门前会接佛节的传统表演节目",
        occasion="咬犁头（非遗展演）", caption="咬犁头的人上前将犁头咬住，随后脚下生风飞跑起来",
        part="赤脚、红衣红裤的咬犁头者与执红旗者；围观群众冬装。",
        view="正面中景", wear="仪式装", people="男 2、群众数十",
        grade="C", limits="动态抓拍，衣物飘动细节不足", role_objects="犁头、红旗、火塘"),
}
