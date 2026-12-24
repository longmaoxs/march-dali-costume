# -*- coding: utf-8 -*-
"""Author all r13-heqing ledgers. Reproducible: reads build manifest + dedup probe, writes docs/atlas-collection-r13-heqing/*.csv
Run: /usr/bin/python3 docs/atlas-collection-r13-heqing/build_tables.py
"""
import csv, hashlib, os
from pathlib import Path

PROJ = Path('/Users/louis/orca/workspaces/march-dali-costume/atlas-collection-r7')
BASE = PROJ / 'build/atlas-collection-r13-heqing'
DOCS = PROJ / 'docs/atlas-collection-r13-heqing'
DOCS.mkdir(parents=True, exist_ok=True)

MAN = {}
for line in open(BASE / 'download-manifest.tsv', encoding='utf-8').read().splitlines():
    f = line.split('\t')
    if len(f) < 9 or f[8] != 'ok':
        continue
    MAN[f[0]] = dict(family=f[1], page=f[2], url=f[3], sha=f[4], dh=f[5], w=f[6], h=f[7], st=f[8])

PROBE = {}
for r in csv.DictReader(open(BASE / 'dedup-probe.tsv', encoding='utf-8'), delimiter='\t'):
    PROBE[r['slug']] = r

ORIG = BASE / 'images' / 'originals'
def rel(slug):
    for e in ('.jpg', '.jpeg', '.png', '.webp'):
        f = ORIG / (slug + e)
        if f.exists():
            return 'build/atlas-collection-r13-heqing/images/originals/' + slug + e
    return 'MISSING'

PAGE = {
    'JIMGOODMAN-HEQING': dict(
        title='Unexplored Lijiang: Heqing（Jim Goodman）',
        out='destinationlijiang.com（英文旅行站）',
        pub='2020-04-17',
        credit='Jim Goodman（页面注：All uncredited images: Jim Goodman）',
        rights='internal-only；页面未声明开放许可，未获书面授权；不推送、不转载'),
    'YNDAILY-FIREGRASS-2026': dict(
        title='鹤庆：火草衣里藏匠心（云南日报）', out='云南日报 yndaily.com', pub='2026-11-04',
        credit='段志宇、赵俊松 摄（云南日报）', rights='internal-only；报纸版权，未获转载授权'),
    'HEQINGRONGMEI-SHUAHAI-2026': dict(
        title='鹤庆草海：耍海节（鹤庆融媒 经新浪转载）', out='新浪财经（转载自鹤庆融媒）', pub='2026-07-17',
        credit='鹤庆县融媒体中心（原发）', rights='internal-only；转载页未署原作者，授权链不清'),
    'YUNNAN-MOONSTREET-2026': dict(
        title='2026大理情歌会月亮街田野音乐会唱响鹤庆（云南网）', out='云南网 m.yunnan.cn', pub='2026-11-02',
        credit='杨淑香 寸春蕾 刘林灵（云南网）', rights='internal-only；云南网版权页，未获转载授权'),
    'DALIWENLV-CIXIU-2022': dict(
        title='鹤庆印象丨刺绣风采（大理文旅）', out='大理文旅 m.daliwenlv.com', pub='2022-08-01',
        credit='大理文旅（页面未逐图署名）', rights='internal-only；未署摄影者，授权链不清'),
    'CNR-CAOHAI-2025': dict(
        title='【你好，小镇】云南草海：小锤叮铛（央广网）', out='央广网 news.cnr.cn', pub='2025-10-31',
        credit='魏文青（央广网记者）/ 鹤庆融媒 / 陈涛 / 李光明', rights='internal-only；页面版权归央广网，未经授权不得转载'),
    'PEOPLE-FIREGRASS-2026': dict(
        title='鹤庆：火草衣（人民网云南频道）', out='人民网云南频道', pub='2026-11-03',
        credit='人民网云南频道（转载云南日报图）', rights='internal-only；人民网版权，未获转载授权'),
    'DALIRIBAO-MOONSTREET-2025': dict(
        title='大理情歌会“月亮街”田野音乐会鹤庆专场浪漫开唱（大理日报）', out='大理日报 dalidaily.dlzrm.cn', pub='2025-08-14',
        credit='王静 杨淑香 文／图（大理日报）', rights='internal-only；报纸版权'),
    'DLZRM-SILVERWEEK-2025': dict(
        title='连嗨5天！鹤庆草海荷香醉人，“银都”文化艺术周与你不见不散（风花雪月网）', out='风花雪月网 dlzrm.cn', pub='2025-08-07',
        credit='通讯员：张珍（鹤庆县草海镇政府）；部分内容来源于“鹤庆融媒”',
        rights='internal-only；网页未声明许可，节会宣传图无逐图署名'),
    'DALIWENLV-P4905-2022': dict(
        title='【中国最美乡愁带】搭旅游列车去高原水乡避暑纳凉（大理文旅）', out='大理文旅 m.daliwenlv.com', pub='2022-07-31',
        credit='大理文旅（页面未逐图署名）', rights='internal-only；未署摄影者'),
    'SOHU-KUAEE-2019': dict(
        title='绞雄心，在2018年拍下的99张图片｜鹤庆风情画（搜狐）', out='搜狐 sohu.com', pub='2019-01-21',
        credit='绞雄心 摄（页面水印“鹤庆夸萼氏人文地理”）', rights='internal-only；搜狐页未见许可，原图懒加载加密地址未能直取'),
    'KMSJ-DIANNAN-BRIDE-2020': dict(
        title='白族服饰精品展（昆明信息港）', out='昆明信息港 wl.km.gov.cn', pub='2020-06-09',
        credit='昆明信息港 记者甘凌菲', rights='internal-only'),
    'TT-MAWEN-2026': dict(
        title='把风花雪月戴在头上（今日头条 九派观天下）', out='今日头条 m.toutiao.com', pub='2026-07-21',
        credit='马雯 摄（甸南白族新娘装图；其余未署名）', rights='internal-only；头条号转载，授权链不清'),
}

EX_PUBLIC = 'no-public-ceiling'

# ---------- include records ----------
I = []
def add(slug, **kw):
    I.append((slug, kw))

# --- Jim Goodman, Heqing (坝区/县城) ---
add('jg-01', branch='heqing-unlocated', locality='鹤庆坝区（原文未注村名）', era='未注（页面2020-04-17；作者自述为早年旅行途中拍摄）',
    kind='person-full', po='两名白族妇女，田间并行', g='女', a='未注（画面为成年女性）', m='未注',
    role='坝区农户（日常）', occ='田间日常', parts='头巾|上衣|领褂|围腰|长裤', view='全身·侧后',
    wear='worn', cap='原文无逐图图注；《Unexplored Lijiang: Heqing》正文“The Bai people of Heqing”段首配图（坝区田间两名白族妇女）',
    basis='原文段名“The Bai people of Heqing（鹤庆白族）”为本图所属段，正文未注村名；不推断具体村寨',
    lim='原文未注村名、拍摄年份与人物关系；逆光剪影，头饰细节不可读；仅可作坝区日常着装轮廓证据',
    note='坝区内白上衣+深色领褂+白围腰的日常组合；未见婚否标识')

add('jg-05', branch='heqing-countytown', locality='鹤庆县城（云鹤镇）街市，原文“Heqing city”', era='未注（页面2020-04-17）',
    kind='scene', po='县城街市人群与摊档（云鹤楼前景）', g='未注', a='未注', m='未注',
    role='赶集人群', occ='街市赶集', parts='—', view='街景·中景',
    wear='worn', cap='原文无逐图图注；正文述县城街市贸易、旧时马帮时代的市场中心',
    basis='原文“Heqing city is situated…”段所述县城街市；图面为云鹤楼前街景',
    lim='人物小、服饰不可辨；仅作“县城作为八乡镇赶集汇聚点”的场合证据，不作着装证据',
    note='不计入人物着装形制证据，仅场合')

add('jg-06', branch='heqing-countytown', locality='鹤庆县城（云鹤镇）街市，原文“Heqing city”', era='未注（页面2020-04-17）',
    kind='person-full', po='两名年轻白族女性并立，旁为成衣货架', g='女', a='青年（原文“Younger women”）', m='未注',
    role='赶集青年女性', occ='街市赶集/购衣', parts='头巾|上衣|领褂|围腰|长裤|鞋', view='全身·正面',
    wear='worn', cap='原文无逐图图注；正文“Younger women usually donned white blouses, lighter colored trousers and a red, maroon or black vest”段配图',
    basis='原文将本图所属段限定为“Bai women of all ages… younger women”，并指县城（Heqing city）街市；村籍未注',
    lim='未注姓名与村籍；头巾折叠方式仅可读大致轮廓；成衣货架说明部分服饰为市售成衣',
    note='白上衣+红/深红领褂+浅蓝围腰+粉地白边折巾；两名人物着装高度一致，可作“县城青年装”样本')

add('jg-08', branch='heqing-countytown', locality='鹤庆县城（云鹤镇）街市，原文“Heqing city”', era='未注（页面2020-04-17）',
    kind='person-half', po='中老年白族女性，戴宽檐布帽，手执秤具', g='女', a='中老年（画面）', m='未注',
    role='摊贩/赶集者', occ='街市交易', parts='宽檐布帽|白上衣|深色领褂|紫红领口', view='半身·正面',
    wear='worn', cap='原文无逐图图注；正文“Gray ‘Mao caps’ with bigger brims were the commonest headgear”段配图',
    basis='原文将该帽式述为县城最常见头饰（Gray Mao caps with bigger brims），图面帽式为灰褐宽檐；村籍未注',
    lim='未注姓名村籍；帽体结构（帽箍/帽檐层次）受光影响不可细分；手执器具用途未注',
    note='“灰色毛式帽+大帽檐”为县城中老年常见头饰，与甸南/松桂黑帽形制不同')

# --- 月亮街 田野音乐会（草海镇 新华/银匠村 古戏台）---
ms_common = dict(branch='heqing-caohai', locality='草海镇新华村·银匠村古戏台', era='2026-11-01（活动；页面2026-11-02）',
    g='女', a='未注（画面为成年女性）', m='未注', role='参演者（本地文艺队/歌手）', occ='月亮街田野音乐会演出',
    basis='原文“2026大理情歌会月亮街田野音乐会唱响鹤庆”“月落银匠村”“新华村…银匠村戏台”；图面为古戏台前演出与观众，村籍按活动地点（新华村银匠村）',
    lim='为舞台演出服，非日常装；未注演者姓名与所属村；舞台光色影响纹样判读；不推断年龄婚况')
add('ms-01', kind='performance', po='两名女歌手在古戏台前持话筒演唱', parts='头饰|上衣|围腰|长裤', view='全身·正面',
    cap='原文无逐图图注；《2026大理情歌会月亮街田野音乐会唱响鹤庆》演出段配图（古戏台前演唱）', wear='staged',
    note='演出装：头饰与围腰成套，疑为本地文艺队统一装；须与日常装分开', **ms_common)
add('ms-02', kind='performance', po='女歌手独唱，头饰为高髻式包头', parts='头饰|上衣|领褂|围腰', view='全身·正面',
    cap='原文无逐图图注；同上演出段配图（单人独唱）', wear='staged',
    note='包头高耸，与坝区折巾式不同；演出场合使用', **ms_common)
add('ms-03', kind='performance', po='两名女歌手对唱', parts='头饰|上衣|围腰|长裤', view='全身·正面',
    cap='原文无逐图图注；同上演出段配图（对唱）', wear='staged',
    note='原文节目单含“民歌对唱《蝴蝶泉边》”，但未逐图对应节目', **ms_common)
add('ms-04', kind='performance', po='女歌手演唱，侧身', parts='头饰|上衣|围腰', view='全身·侧',
    cap='原文无逐图图注；同上演出段配图', wear='staged',
    note='侧身可读围腰系法与飘带', **ms_common)
add('ms-07', kind='performance', po='演出者与观众同框，前景为参演女性', parts='头饰|上衣|围腰|长裤', view='全身·正面',
    cap='原文无逐图图注；同上演出段配图（演出现场）', wear='staged',
    note='可读演出装与观众日常装对比', **ms_common)

# --- 大理日报 月亮街（报纸图）---
add('drb-01', branch='heqing-caohai', locality='草海镇银匠村古戏台', era='2025-08-10（摄）／2025-08-14（刊）',
    kind='performance', po='音乐会现场，台上台下同框', g='未注', a='未注', m='未注',
    role='参演者与观众', occ='月亮街田野音乐会（第三届银都鹤庆文化艺术周）',
    parts='头饰|上衣|围腰（台上）；其余不可辨', view='全景·台上台下',
    wear='staged', cap='报纸图注“音乐会现场。（摄于8月10日）”',
    basis='图注与正文“在草海镇银匠村古戏台浪漫开唱”同指该场地；正文述白族传统情歌《田埂调》对唱',
    lim='报纸低分辨率，人物面部与纹样不可辨；仅作“白族传统情歌搬上戏台”的场合证据',
    note='同年同地同活动的另一媒体版本，与云南网2026专场为不同年度场次')

# --- 央广网 草海 新华 银匠 ---
cnr_common = dict(branch='heqing-caohai', locality='草海镇新华村（银匠村）', era='2025-10（采访；页面2025-10-31）',
    role='银匠/学徒', occ='银器锻制劳作', basis='原文“草海镇新华村…2000余家银铜器加工作坊”“银匠们围坐在一起制作银器”；图注逐图署名',
    lim='劳作场合，非民族服饰场合；围裙/工作服不构成服饰证据；不推断年龄婚况族属')
add('cnr-01', kind='craft-labor', po='寸发标在徒弟帮助下錾刻银器（画面为两名男性工匠）', g='男', a='未注（画面为成年男性）', m='未注',
    parts='围裙|工作服|套袖', view='半身·侧',
    cap='原图注：“寸发标正在徒弟的帮助下錾刻（央广网记者 魏文青 摄）”', wear='worn',
    note='国家级非遗传承人寸发标；工作围裙为劳作防护，非节庆服饰', **cnr_common)
add('cnr-02', kind='craft-labor', po='多名银匠围坐錾刻（院墙前）', g='男', a='未注（画面为成年男性）', m='未注',
    parts='围裙|工作服', view='群像·侧面',
    cap='原图注：“银匠们围坐在一起制作银器（央广网发 鹤庆融媒供图）”', wear='worn',
    note='生产场景群像，可作“一户一品、前店后坊”的场合证据', **cnr_common)
add('cnr-03', kind='craft-object', po='银壶、银杯、银盘成套陈列', g='—', a='—', m='—',
    parts='—', view='器物·静物',
    cap='原图注：“新华村匠人制作的精美银器（央广网发 陈涛 摄）”', wear='unworn',
    note='器物证据；与“银饰工艺场合”相关但无穿戴主体', **cnr_common)

# --- 风花雪月网（银都鹤庆文化艺术周）---
add('sw-08', branch='heqing-caohai', locality='草海镇（西草海荷塘；艺术周宣传页）', era='2025-07~08（页面2025-08-07）',
    kind='person-full', po='一名年轻女性立于荷塘，黑圆帽+浅蓝上衣+黑领褂+绣花长围腰', g='女', a='青年（画面）', m='未注',
    role='荷塘写真模特/游客', occ='草海荷花季拍照', parts='黑圆帽|浅蓝长袖上衣|黑领褂（红花绣）|绣花长围腰|长裤', view='全身·正面偏侧',
    wear='staged', cap='页面无逐图图注；正文“身着汉服、旗袍、白族服饰的女孩穿梭于荷花丛中”',
    basis='原文将荷塘拍照者归为“汉服、旗袍、白族服饰”三类，未逐图指认；本图黑领褂+黑圆帽+绣花围腰与鹤庆坝区白族装一致，按形制判为白族服饰，村籍未注',
    lim='宣传写真，非田野实录；未注姓名村籍与拍摄者；不能据此断年龄婚况；黑帽为软圆帽，与甸南盘盘帽不同',
    note='可作“鹤庆坝区黑领褂+黑圆帽+绣花长围腰”的当代穿着样本，但属摆拍')

add('sw-24', branch='heqing-caohai', locality='草海镇（银匠村/草海广场群众文艺活动）', era='2025-08（艺术周期间；页面2025-08-07）',
    kind='performance', po='白族妇女舞蹈队在古戏台前群舞（约8人）', g='女', a='未注（画面为成年女性）', m='未注',
    role='群众文艺队队员', occ='群众文艺系列活动暨云南舞蹈大家跳', parts='头饰（红白折巾）|白上衣|紫红领褂|绣花围腰|白裤|绣花鞋', view='群像·全身',
    wear='staged', cap='页面无逐图图注；活动条目“群众文艺系列活动暨云南舞蹈大家跳”“群众文艺擂台和篝火晚会等”',
    basis='页面将该组图列入“银都鹤庆”文化艺术周草海镇活动日程，图面为银匠村古戏台前白族妇女舞蹈队；村籍按活动地点',
    lim='演出统一装，非日常；未注队伍所属村；红白配色与坝区日常装差异较大，须按演出装登记',
    note='成套性最好的一张：红白折巾包头+紫红领褂+绣花围腰+白裤+绣花鞋')

# --- 大理文旅 刺绣（甸南 金墩）---
cx_common = dict(branch='heqing-jindun', locality='金墩乡（甸南片区；原文“鹤庆甸南”，化龙村为刺绣名村）',
    era='2022-08-01（页面）', g='—', a='—', m='—', role='绣品/器物', occ='刺绣陈列',
    basis='原文“鹤庆的甸南刺绣”“金墩乡化龙村…云南十大刺绣名村”；图面为绣品陈列，村籍按“甸南（金墩乡）”，不细指自然村',
    lim='绣品/器物图，无穿戴主体；未注绣娘姓名与拍摄者；纹样寓意按原文，不额外推断')
add('cx-01', kind='object-detail', po='多顶童帽并置（狮子帽/老虎帽/翘尾帽/公子帽/牌坊帽一类）', parts='童帽', view='器物·俯视',
    cap='原文无逐图图注；《鹤庆印象丨刺绣风采》童帽段配图', wear='unworn',
    note='原文逐类列出童帽名目，图面未见逐帽标注，故不逐帽定名', **cx_common)
add('cx-02', kind='object-detail', po='童帽与绣花鞋、围嘴等成套陈列', parts='童帽|绣花鞋|围嘴', view='器物·俯视',
    cap='原文无逐图图注；同上童帽/绣花鞋段配图', wear='unworn', note='童装用物成套', **cx_common)
add('cx-04', kind='object-detail', po='绣花童鞋（虎头鞋一类）平置', parts='绣花鞋', view='器物·俯视',
    cap='原文无逐图图注；正文“虎头帽、虎头鞋、围嘴、站腰、绷子、腰靠”', wear='unworn', note='', **cx_common)
add('cx-05', kind='object-detail', po='绣片/荷包/帽花等小件铺陈', parts='绣片|帽花|荷包', view='器物·俯视',
    cap='原文无逐图图注；正文“观赏性的衣领、帽花、荷包、衣袖”', wear='unworn', note='', **cx_common)
add('cx-06', kind='object-detail', po='绣花腰带/飘带铺陈', parts='腰带|飘带', view='器物·俯视',
    cap='原文无逐图图注；正文“实用型的鞋子、帽子、腰带、手绢”', wear='unworn', note='', **cx_common)
add('cx-07', kind='object-detail', po='绣片细部（针法与配色）', parts='绣片', view='细部·微距',
    cap='原文无逐图图注；正文述“针脚中的细密心思”', wear='unworn', note='针法细部，可作工艺参照', **cx_common)
add('cx-08', kind='person-full', po='身着甸南白族新娘装的女性全身像', g='女', a='成年（画面）', m='新娘装（服饰类型，非婚况推断）',
    parts='盘盘帽|多层绣花袖上衣|坎肩|大围腰|方巾|长裤|绣花鞋', view='全身·正面',
    cap='原文无逐图图注；正文“鹤庆甸南白族新娘装独具民族特色…黑与红的基本色调”段配图', wear='worn',
    branch='heqing-jindun', locality='金墩乡（甸南片区；原文“鹤庆甸南”，化龙村为刺绣名村）', era='2022-08-01（页面）',
    role='穿戴者（模特/展示）', occ='刺绣代表作展示',
    basis='原文“鹤庆甸南白族新娘装独具民族特色…黑与红的基本色调”“鹤庆甸南新娘装也可以说是云南最美的新娘装之一”；图面平顶盘盘帽+黑红主调与之相符；村籍按“甸南（金墩乡）”，不细指自然村',
    lim='未注模特/穿戴者姓名与拍摄者；是否为非遗展示摆拍未注；不得由此推断个人婚否',
    note='甸南新娘装全身样本（黑红主调+平顶帽+宽大围腰）')

# --- 大理文旅 p4905 手工白棉纸 ---
add('lv-13', branch='heqing-unlocated', locality='页面未注村名（仅述鹤庆手工白棉纸传承）', era='2022-07-31（页面）',
    kind='craft-labor', po='女性匠人在帘架前抄纸，头巾+围裙', g='女', a='未注（画面为成年女性）', m='未注',
    role='造纸匠人', occ='手工白棉纸抄纸劳作', parts='头巾|上衣|围裙', view='全身·侧背',
    wear='worn', cap='页面无逐图图注；正文“鹤庆新华村…手工造纸、甸南刺绣、泥塑瓦猫等”',
    basis='原文仅述鹤庆手工造纸（与新华村非遗进驻并列），未注具体村与人物；不推断为松桂龙珠或其他村',
    lim='劳作装，非节庆盛装；头巾与围裙为防护/日常用；未注姓名；不可据此断村籍',
    note='日常劳作装（蓝布头巾+围裙），可作“非节庆场合”参照')

# --- 今日头条 马雯 摄 甸南新娘装（拼贴）---
add('tw-01', branch='heqing-jindun', locality='甸南（金墩乡）；页面未注自然村', era='2026-07-21（页面）',
    kind='montage', po='拼贴：老人持旧照、双人新娘装合影、绣品摊、绣品细部', g='女', a='老人/青年（画面）', m='未注（含新娘装穿戴者）',
    role='拼贴人物', occ='报道配图', parts='盘盘帽/头饰|上衣|领褂|围腰|绣花鞋（局部）', view='拼贴·多格',
    wear='worn', cap='原图注：“甸南白族新娘装 马雯 摄”',
    basis='图注明确“甸南白族新娘装 马雯 摄”；正文述鹤庆甸南新娘装形制（盘式帽、六层绣花袖、坎肩、宽裤、围腰、方巾、扎脚带、船形绣花鞋）',
    lim='拼贴图，多格不同人物与年代；不可作单幅着装证据；部分格为旧照翻拍',
    note='仅作“甸南新娘装当代存续”线索，publishable=no')

# ---------- excluded ----------
SH_REASON = '耍海节场景/荷塘/集市/饮食/公益海报：画面无可读服饰主体，按排除记录（非净新）'
EX = []
def addx(slug, decision, reason, extra=''):
    EX.append((slug, decision, reason))

for s in ['sh-01','sh-02','sh-03','sh-04','sh-05','sh-06','sh-07','sh-08','sh-09','sh-10','sh-11','sh-12','sh-13','sh-14']:
    addx(s, 'exclude-no-dress', SH_REASON)
for s in ['fg-%02d' % i for i in range(1, 9)]:
    addx(s, 'exclude-scope', '六合彝族乡彝族支系（白依人）“火草衣”，非白族服饰；且与 atlas-collection-round6/originals/baiyi-*.jpg 同一图（dHash=0），round6 已判 excluded-scope，沿用')
addx('pf-01', 'exclude-scope', '与云南日报 fg-01 同一图（SHA 完全相同）；内容同属六合白依人彝族火草衣，非白族')
for s in ['kx-01','kx-02','kx-03','kx-04','kx-05']:
    addx(s, 'exclude-scope', '画面为六合彝族乡白依人（蓝白衣+彩色腰带+黑垂颈头巾）节庆/球赛/建筑；支系为彝族，按既有口径不入白族支系；kx-05 为云鹤楼建筑')
addx('cx-03', 'exclude-dup', '与 atlas-collection-round6/originals/ys-03.jpg dHash=2（同一绣品构图另帧），不重复计净增')
addx('cx-09', 'exclude-dup', '与 atlas-collection-round9/originals/heqing-diannan2020-04.jpg dHash=0（同一绣品陈列），不重复计净增')
addx('lv-11', 'exclude-dup', '与 cx-09 同图（dHash=0），甸南绣品陈列重复帧')
addx('km-01', 'exclude-dup-misattrib', '页面图序错位：实际画面为宾川白族新娘服（绿色长衣+绣花勒子），且与旧库 photos/binchuan/p01-bride-full.jpg dHash=1，同一图；既非甸南亦非净新')
addx('tw-02', 'exclude-scope', '人台/展架陈列白族女装四套，页面未指村籍与具体支系，仅可作“坝区展示”泛证；无穿戴主体，不入本台账')
addx('cnr-04', 'exclude-no-dress', '草海镇夕阳全景，无服饰主体')
for s in ['sw-%02d' % i for i in range(1, 33) if i not in (8, 24)]:
    if s in ('sw-28','sw-29','sw-30'):
        addx(s, 'exclude-dup', '海报/广告版式拼图，与旧库同图（dHash=0）；且非服饰证据')
    elif s in ('sw-09','sw-10','sw-11'):
        addx(s, 'exclude-scope', '荷塘游客/母女写真：页面未指认白族身份与村籍，人物为游客/摆拍；不推断族属与年龄，不入白族着装证据')
    elif s in ('sw-15','sw-16','sw-23'):
        addx(s, 'exclude-scope', '汉服/旗袍/礼服走秀或古装模特，非白族服饰')
    else:
        addx(s, 'exclude-no-dress', '荷花/银器/糕点/活动海报/马拉松/篝火远景等：无可读服饰主体')
for s in ['lv-%02d' % i for i in range(1, 21) if i not in (11, 13)]:
    addx(s, 'exclude-no-dress', '风景/建筑/饮食/瓦猫/车票截图等：无可读服饰主体')
addx('jg-02', 'exclude-no-dress', '门楼建筑，无服饰主体')
for s in ['jg-03','jg-04','jg-09','jg-10','jg-11','jg-12']:
    addx(s, 'exclude-no-dress', '湿地/建筑/集市器物/风景：无服饰主体')
addx('jg-07', 'exclude-scope', '画面为六合彝族乡白依人（蓝衣对比袖箍+彩色宽腰带+黑色垂颈头巾），与同页白依人段描述逐条一致；虽页面图序紧邻松桂段，仍按支系归彝族，不入白族；易误挂松桂，须留痕')
for s in ['ms-05','ms-06','ms-08']:
    addx(s, 'exclude-no-dress', '三弦墙饰/观众席/场地夜赛：无可读服饰主体')

# ---------- write ----------
def row_common(slug):
    m = MAN[slug]; p = PROBE[slug]
    return m, p

EVID_COLS = ['record_id','source_url','source_family','locator','quote','branch','locality','era','kind','sha256','local_path',
 'person_or_object','gender','age','marital_status','role','occasion','parts','view','wear_state','rights','status','limits',
 'published_at','pixel_size','prior_url','prior_hash','prior_visual','detail_review','family_id','item_no','item_title','caption',
 'source_media_url','attribution','identity_basis','sha_dhash','bytes','source_credit','decision','strict_delta','publishable_delta']

ev = []
for idx, (slug, kw) in enumerate(I, start=1):
    m, p = row_common(slug)
    fam = m['family']; pg = PAGE[fam]
    loc = '页面正文/图注'
    ev.append(dict(
        record_id='HQ13-' + slug.upper(), source_url=m['page'], source_family=fam, locator=loc,
        quote=m['page'],  # replaced below by family quote map
        branch=kw['branch'], locality=kw['locality'], era=kw['era'], kind=kw['kind'],
        sha256=m['sha'], local_path=rel(slug),
        person_or_object=kw['po'], gender=kw['g'], age=kw['a'], marital_status=kw['m'], role=kw['role'], occasion=kw['occ'],
        parts=kw['parts'], view=kw['view'], wear_state=kw['wear'], rights=pg['rights'], status='research', limits=kw['lim'],
        published_at=pg['pub'], pixel_size='%s×%s' % (m['w'], m['h']), prior_url='', prior_hash='',
        prior_visual='旧库无同一图（见 dedup.csv 最近距离 %s）' % p['nearest_d'],
        detail_review='原图+SHA/dHash+联系表复核；%s' % kw['note'] if kw.get('note') else '原图+联系表复核',
        family_id=fam, item_no=str(idx), item_title=kw['po'][:40], caption=kw['cap'],
        source_media_url=m['url'], attribution=pg['credit'], identity_basis=kw['basis'],
        sha_dhash=m['sha'][:8] + m['dh'][:8], bytes='', source_credit=pg['out'] + '｜' + pg['pub'],
        decision='include-net-new', strict_delta='yes', publishable_delta='no（授权未获/未声明许可）'))

with open(DOCS / 'evidence.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=EVID_COLS); w.writeheader()
    for r in ev: w.writerow(r)

DELTA_COLS = ['record_id','family_id','source_url','source_media_url','local_path','sha256','dhash','width','height','bytes','branch','locality','caption','view','parts','person_or_object','kind','status','strict_delta','publishable_delta']
with open(DOCS / 'image-delta.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=DELTA_COLS); w.writeheader()
    for r in ev:
        m = MAN[[s for s, _ in I if 'HQ13-' + s.upper() == r['record_id']][0]]
        w.writerow(dict(record_id=r['record_id'], family_id=r['family_id'], source_url=r['source_url'], source_media_url=r['source_media_url'],
            local_path=r['local_path'], sha256=r['sha256'], dhash=m['dh'], width=m['w'], height=m['h'], bytes=os.path.getsize(PROJ / r['local_path']),
            branch=r['branch'], locality=r['locality'], caption=r['caption'], view=r['view'], parts=r['parts'],
            person_or_object=r['person_or_object'], kind=r['kind'], status='net-new-strict-only', strict_delta='yes', publishable_delta='no'))

DED_COLS = ['cid','family','source_title','source_page','media_url','local_file','sha256','dhash','width','height','bytes','baseline_exact','nearest_old_dhash_distance','nearest_old_file','decision','include','reason','exclusion_reason']
with open(DOCS / 'dedup.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=DED_COLS); w.writeheader()
    inc = {s: kw for s, kw in I}
    order = [s for s, _ in I] + [s for s, _, _ in EX]
    for slug in order:
        if slug not in MAN or slug not in PROBE: continue
        m = MAN[slug]; p = PROBE[slug]; fam = m['family']
        if slug in inc:
            w.writerow(dict(cid=slug, family=fam, source_title=PAGE[fam]['title'], source_page=m['page'], media_url=m['url'],
                local_file=rel(slug),
                sha256=m['sha'], dhash=m['dh'], width=m['w'], height=m['h'], bytes='', baseline_exact=p['exact_old'],
                nearest_old_dhash_distance=p['nearest_d'], nearest_old_file=p['nearest_path'], decision='net-new', include='yes',
                reason='旧库 SHA/dHash 均不命中（最近距离 %s）' % p['nearest_d'], exclusion_reason=''))
    for slug, dec, reason in EX:
        if slug not in MAN or slug not in PROBE: continue
        m = MAN[slug]; p = PROBE[slug]; fam = m['family']
        w.writerow(dict(cid=slug, family=fam, source_title=PAGE[fam]['title'], source_page=m['page'], media_url=m['url'],
            local_file=rel(slug),
            sha256=m['sha'], dhash=m['dh'], width=m['w'], height=m['h'], bytes='', baseline_exact=p['exact_old'],
            nearest_old_dhash_distance=p['nearest_d'], nearest_old_file=p['nearest_path'], decision=dec, include='no',
            reason='', exclusion_reason=reason))

REV_COLS = ['cid','family','decision','include','source_title','caption','visual_category','age_attested','gender_attested','marital_attested','ethnicity_attested','branch_attested','identity_basis','limits','visible_structure','review_note','review_level']
with open(DOCS / 'review.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=REV_COLS); w.writeheader()
    for r in ev:
        w.writerow(dict(cid=r['record_id'], family=r['family_id'], decision='include-net-new', include='yes',
            source_title=PAGE[r['family_id']]['title'], caption=r['caption'], visual_category=r['kind'],
            age_attested=r['age'], gender_attested=r['gender'], marital_attested=r['marital_status'],
            ethnicity_attested='白族（原文/形制）' if r['branch'] not in ('heqing-unlocated',) else '白族（原文“The Bai people of Heqing”/鹤庆白族）',
            branch_attested=r['locality'], identity_basis=r['identity_basis'], limits=r['limits'],
            visible_structure=r['parts'], review_note=r['detail_review'], review_level='A-原文+图注；B-仅形制判读' ))
print('evidence', len(ev), 'excluded', len(EX))
