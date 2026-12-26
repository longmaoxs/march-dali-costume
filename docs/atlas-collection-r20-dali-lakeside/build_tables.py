#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate every table for r20-dali-lakeside from the curated selection below.

Reads build/candidates/<slug>.csv (produced by harvest.py) for fingerprints,
copies the admitted originals into build/originals/, writes thumbs into
report/thumbs/, and emits evidence.csv / image-delta.csv / dedup.csv /
review.csv / sources.csv / search-log.csv / coverage.csv / gap-fill-report.csv /
literature.csv.
"""
import csv, json, os, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, 'build')
THUMBS = os.path.join(HERE, 'report', 'thumbs')
ORIG = os.path.join(BUILD, 'originals')

SRC = {
    'tiejiang': dict(
        page='https://view.inews.qq.com/k/20240611A09ZPZ00?no-redirect=1&web_channel=wap&openApp=false',
        title='大理·人物｜杨玉章：千锤百炼，炉火人生',
        publisher='腾讯新闻（大理融媒·大理市融媒体中心官方账号）', date='2024-06-11',
        family='F01'),
    'gaodian': dict(
        page='https://news.qq.com/rain/a/20241219A08AQP00',
        title='挖色糕点：传统老味道 闯出广阔新天地',
        publisher='腾讯新闻（转载页，署名未注）', date='2024-12-19',
        family='F02'),
    'sanjinhua': dict(
        page='https://m.toutiao.com/group/7613378769071489542/',
        title='康廊村给你惊喜的地方',
        publisher='今日头条（账号：走乡串镇pj，图文水印）', date='未注',
        family='F03'),
    'caicun': dict(
        page='https://m.toutiao.com/group/6283018708983185665/',
        title='去苍山洱海边，来一场风花雪月',
        publisher='今日头条（文·图：薪淇，账号名未注）', date='未注',
        family='F04'),
    'longkan': dict(
        page='https://m.toutiao.com/group/6779487777466614276/',
        title='明日之湖——青年作家北雁环洱海田野调查笔记之十',
        publisher='今日头条（大理市融媒体中心账号，署名：北雁）', date='2020-01-08',
        family='F05'),
    'gusheng_tt': dict(
        page='https://m.toutiao.com/group/7258083357798793740/',
        title='最美乡村：古生村——绿水青山 乡愁古生',
        publisher='今日头条（大理融媒账号，账号名未注）', date='未注',
        family='F06'),
    'gusheng_pp': dict(
        page='https://m.thepaper.cn/newsDetail_forward_30138569',
        title='云南大理洱海边上有个2000年历史传统村落｜村庄里的中国',
        publisher='澎湃新闻·澎湃号·湃客（超级乡村研究所）', date='2025-02-17',
        family='F07'),
    'taoyuan': dict(
        page='https://news.qq.com/rain/a/20230203A08YD700',
        title='人大代表风采｜杨跃平：办好群众贴心事 建设幸福桃源村',
        publisher='腾讯新闻', date='2023-02-03',
        family='F08'),
    'chongyang': dict(
        page='http://m.toutiao.com/group/7567279421116252706/',
        title='实名羡慕！想过这样的节',
        publisher='今日头条（大理融媒账号，账号名未注）', date='2025-10-31',
        family='F09'),
    'dalidaily': dict(
        page='https://dalidaily.dlzrm.cn/pad/202507/31/content_72348.html',
        title='大理日报图片报道（2025-07-31）',
        publisher='大理日报（数字报）', date='2025-07-31',
        family='F10'),
}

# cand_no indexes into build/candidates/<slug>.csv (1-based, harvest order)
PICKS = [
    dict(rec='L20-001', slug='tiejiang', cand_no=4, county='大理市', town='挖色镇',
         village='康廊村', locality='挖色镇康廊村3组（铁匠铺内）',
         occasion='日常（村内打铁铺劳作）', category='daily', cell='C-LS-01',
         view='背视偏侧（女主人）；正面（男主人）', staged='否',
         people='男 1／女 1，中年',
         parts='女：深色长袖上衣、朱红布围腰（腰后系蓝带）、深色长裤，发上包粉红格纹方巾并在脑后扎结；男：白T恤＋帆布围裙。围腰下摆与袜鞋被铁砧、柴堆遮挡。',
         headwear='粉红格纹方巾包头，脑后打结，无银饰可见',
         caption='无（正文无逐图说明）',
         basis='“走进挖色镇康廊村3组，时不时有叮叮当当的敲打声传来……在一间摆放着火炉、煤炭、水缸、铁钳、锤子等工具的白族民居中”',
         grade='B',
         limits='人物仅占画面下半，围腰纹样细节不足；铁匠铺属劳作场合，按“铺子”归日常，未计入工艺专格'),
    dict(rec='L20-002', slug='gaodian', cand_no=6, county='大理市', town='挖色镇',
         village='康廊村', locality='挖色镇康廊村（王思义糕点坊柜台前）',
         occasion='日常（村内糕点铺营业）', category='daily', cell='C-LS-01',
         view='侧视（近景，头部与肩部）', staged='否',
         people='女 1／男 1，中老年',
         parts='女：棕绿格纹呢外套，内见深色立领；头帕之下露出耳部银耳环。上身以下被柜台与画面裁切。男：深色上衣＋蓝色围裙、口罩、一次性手套。',
         headwear='粉红印花头帕，额前压白色布带，顶部露发；耳戴银环',
         caption='无（正文点名店主王思义，未逐图注人物）',
         basis='“走进挖色镇康廊村村民王思义的糕点坊，坊里飘出的阵阵香气让人垂涎”',
         grade='A',
         limits='仅上半身；外套为现代成衣，民族特征集中在头帕与耳饰，作“头饰细节”用，不能读作整套形制'),
    dict(rec='L20-003', slug='sanjinhua', cand_no=11, county='大理市', town='挖色镇',
         village='康廊村', locality='挖色镇康廊村（村内老宅门楼前）',
         occasion='展示（民宿房东女儿盛装出镜，双联构图）', category='staged_portrait',
         cell='C-LS-13', view='正面（左）／正面偏侧（右）', staged='是',
         people='女 1（同人两帧），青年',
         parts='白布衬衫＋蓝袖，外罩深红对襟坎肩式上衣，黑色绣花围腰（缘边白蓝几何纹），白色长裤；腰侧垂绣带。',
         headwear='红花环＋白色纱布巾罩顶，两侧垂带；耳戴银坠',
         caption='无（正文：“房东得知我们爱摄影，家里的三朵金花，身着艳丽的民族服饰，又当导游又出镜”）',
         basis='“选择挖色镇康廊村那麓湾民宿……房东得知我们爱摄影，家里的三朵金花，身着艳丽的民族服饰”',
         grade='B',
         limits='摆拍；双联拼图非单幅，人物占比小；盛装为待客／出镜状态，不可当日常穿着'),
    dict(rec='L20-004', slug='caicun', cand_no=4, county='大理市', town='大理镇',
         village='才村', locality='大理镇才村村委会小邑庄（菜市场口）',
         occasion='赶街（村内菜市场买菜）', category='daily', cell='C-LS-04',
         view='背视、侧视多角度（4 人）', staged='否',
         people='女 4（另幼童 1、男 1 为路人），中老年为主',
         parts='白布衬衫外罩红底黑边对襟短上衣（一人为蓝布上衣），白色长裤，腰系蓝白围腰；蹲地者着蓝布上衣＋深蓝围腰。菜筐、竹篮置于脚边。',
         headwear='蓝白布包头（前额打蓝色蝴蝶结），一人头帕上再加蓝布罩',
         caption='“小邑庄菜市场”（正文图注位）',
         basis='“才村村公所辖小邑庄、瓦村、南才村、北才村、龙凤村”＋图注“小邑庄菜市场”',
         grade='A',
         limits='背景为村内市场，非镇级街子；围腰纹样仅可辨缘边，细节不足'),
    dict(rec='L20-005', slug='longkan', cand_no=6, county='大理市', town='大理镇',
         village='龙龛村', locality='龙龛村（村内客事流水席，院内长桌）',
         occasion='日常（村内客事吃席）', category='daily', cell='C-LS-07',
         view='正面偏俯视（长桌两侧）', staged='否',
         people='女 6 以上、幼童 1，中老年为主',
         parts='左侧数人白布衬衫＋牛仔裤／便裤，头戴宽檐草帽（帽檐缀品红绒线）；右后方两人着白族盛装：红底绣花上衣、白布衬衫、绣花围腰，一人戴花饰头帕。',
         headwear='宽檐草帽＋品红绒线流苏（劳作帽）；盛装者戴红底绣花头帕',
         caption='无（正文：作家沿洱海入村所见客事）',
         basis='“2018年4月7日……丰呈庄前走进龙龛就感觉这是一个非常不错的村子”',
         grade='B',
         limits='盛装者仅两人且在画面后侧，围腰纹样不清；客事场合不等于节庆，按日常计'),
    dict(rec='L20-006', slug='dalidaily', cand_no=1, county='大理市', town='大理镇',
         village='龙龛村', locality='龙龛村（田间收大葱）',
         occasion='日常（田间收获归家）', category='daily', cell='C-LS-07',
         view='侧视、背视（多人）', staged='否',
         people='男 5（另有 1 人在后景）', age='未注',
         parts='多为深色便装、迷彩／工装裤，一人着白衬衫；未见对襟上衣与围腰，头部为便帽或空顶。',
         headwear='便帽／空顶（未戴头帕）',
         caption='无（图片报道，逐图注未提供）',
         basis='“大理市大理镇龙龛村村民在收获大葱”（图片报道说明）',
         grade='C',
         limits='男装已完全日常化，画面里读不到民族构件；只作“田间场景＋男装退场”的证据，不作形制依据'),
    dict(rec='L20-007', slug='taoyuan', cand_no=4, county='大理市', town='喜洲镇',
         village='桃源村', locality='喜洲镇桃源村（村内田间）',
         occasion='日常（村内保洁劳作）', category='daily', cell='C-LS-05',
         view='正面（半身）', staged='否',
         people='女 1，中年',
         parts='外穿橙色保洁马甲（印“劲旅”字样），内着深色花纹上衣、砖红色高领内搭；头帕之下可见耳部。马甲以下被画面裁切。',
         headwear='红绿花布圈状头帕，前额压白色布带，脑后垂白色布带',
         caption='无（正文点名桃源村，未逐图注人物）',
         basis='“杨跃平是大理市喜洲镇桃源村党总支书记、村委会主任……如今走进桃源村，村庄道路宽阔、平坦、干净”',
         grade='A',
         limits='头饰清晰、服装为工装＋日常便服；身上民族构件止于头帕，不能读作整套形制'),
    dict(rec='L20-008', slug='gusheng_pp', cand_no=8, county='大理市', town='湾桥镇',
         village='古生村', locality='湾桥镇古生村（古戏台前广场）',
         occasion='表演（村文艺队扇舞演出）', category='performance',
         cell='C-LS-12', view='正面（群像）', staged='是',
         people='女 7 以上，中年',
         parts='统一演出服：红底白边对襟上衣，胸前绣花团花，白色长裤，红色绣花鞋；手持粉绿渐变绸扇，队形成排。',
         headwear='白色布质头帕，额前束红色花饰带',
         caption='无（正文：村庄里的中国·古生村）',
         basis='“云南大理洱海边上有个2000年历史传统村落……古生村”',
         grade='B',
         limits='演出服为文艺队统一配制，形制与日常穿着不同；广场阳光直射，围腰细节过曝'),
    dict(rec='L20-009', slug='gusheng_tt', cand_no=12, county='大理市', town='湾桥镇',
         village='古生村', locality='湾桥镇古生村（古戏台）',
         occasion='其他节庆（戏台前舞狮）', category='festival', cell='C-LS-11',
         view='正面偏侧（仰视）', staged='否',
         people='男 3 以上，中青年',
         parts='舞狮者着白色灯笼裤、红色绑腿，上衣为蓝白拼色短打；旁立者着红绸披挂、蓝色长衫，头缠红巾。',
         headwear='红布包头（舞狮者）；另一人戴演出头巾',
         caption='无（正文为最美乡村系列，未逐图注）',
         basis='“最美乡村：古生村——绿水青山 乡愁古生”',
         grade='B',
         limits='现场抓拍的节庆表演，非舞台；人物面部多为侧背，服装纹样细节不清'),
    dict(rec='L20-010', slug='gusheng_pp', cand_no=9, county='大理市', town='湾桥镇',
         village='古生村', locality='湾桥镇古生村（院内心）',
         occasion='日常（村内客事吃席）', category='daily', cell='C-LS-14',
         view='俯视（围桌）', staged='否',
         people='女 7 以上，老年为主',
         parts='蓝布／紫红布对襟上衣，外罩深色罩衣；年长者头包红、紫、品红各色头帕，一人戴宽檐草帽。桌面为矮方桌，菜碗密排。',
         headwear='红、紫、品红布质头帕（缠裹式），一人草帽',
         caption='无（正文：村庄里的中国·古生村）',
         basis='“云南大理洱海边上有个2000年历史传统村落……古生村”',
         grade='A',
         limits='多人正脸，仅取服饰可读部分；客事性质由场景（矮桌流水席、院坝）判断，正文未点明事由'),
    dict(rec='L20-011', slug='chongyang', cand_no=5, county='大理市', town='喜洲镇',
         village='城北村', locality='喜洲镇沙村村委会城北村（老年活动中心院坝）',
         occasion='表演（重阳节敬老活动·城北文艺队）', category='performance',
         cell='C-LS-16', view='正面（群像）', staged='是',
         people='女 5，中老年',
         parts='演出服三套配色：玫红上衣＋玫红长裤（白边滚条）、红上衣＋白裤、紫红上衣＋紫红裤；胸前缀银泡排扣，腰系绣带；动作举臂成排。',
         headwear='红底白花头帕，额前束银色／白色饰带',
         caption='无（正文：“城北文艺队的歌舞表演精彩纷呈”）',
         basis='“10月29日上午 喜洲镇沙村村委会城北村老年活动中心……城北文艺队的歌舞表演精彩纷呈”',
         grade='B',
         limits='演出服为文艺队统一配制；村名按原文写“沙村村委会城北村”，未与“喜洲镇城北村（中国传统村落）”强行合并'),
]

LIT = [
    ('LIT-01', 'F01', '腾讯新闻·大理融媒《大理·人物｜杨玉章：千锤百炼，炉火人生》',
     'https://view.inews.qq.com/k/20240611A09ZPZ00',
     '走进挖色镇康廊村3组，时不时有叮叮当当的敲打声传来。寻声而去，在一间摆放着火炉、煤炭、水缸、铁钳、锤子等工具的白族民居中，一位中年人将铁器从火炉中取出，移至大铁墩上，敲击、定型、冷却',
     '把“铁匠铺”锚定为康廊村3组的日常生产空间，支撑 L20-001 的村籍与场合'),
    ('LIT-02', 'F02', '腾讯新闻《挖色糕点：传统老味道 闯出广阔新天地》',
     'https://news.qq.com/rain/a/20241219A08AQP00',
     '走进挖色镇康廊村村民王思义的糕点坊，坊里飘出的阵阵香气让人垂涎……每隔两三天，王思义和妻子张银美就会将做出来的糕点摆到附近的集市上去售卖',
     '支撑 L20-002 的村籍；同时说明“糕点出坊去集市”这一条日常—赶街链路，但集市地点原文只写“附近”，故本轮不据此记赶街格'),
    ('LIT-03', 'F03', '今日头条·走乡串镇pj《康廊村给你惊喜的地方》',
     'https://m.toutiao.com/group/7613378769071489542/',
     '那麓湾民宿是白族人开的，房东得知我们爱摄影，家里的三朵金花，身着艳丽的民族服饰，又当导游又出镜，展现出了白族姑娘热情开朗、善良淳朴、好客和勤劳的传统习俗',
     '证明 L20-003 是“盛装出镜”而非日常穿着，故单列 staged，不折入日常格'),
    ('LIT-04', 'F04', '今日头条《去苍山洱海边，来一场风花雪月》（文·图：薪淇）',
     'https://m.toutiao.com/group/6283018708983185665/',
     '才村村公所辖小邑庄、瓦村、南才村、北才村、龙凤村',
     '给出才村的行政村—自然村构成，是 L20-004 落“才村村委会小邑庄”的依据'),
    ('LIT-05', 'F04', '今日头条《去苍山洱海边，来一场风花雪月》（文·图：薪淇）',
     'https://m.toutiao.com/group/6283018708983185665/',
     '南北才村世世代代以打鱼为生的白族人，现在多做旅游相关生意',
     '说明才村生计转型，解释为何“赶街”画面仍由中老年女性承担'),
    ('LIT-06', 'F05', '今日头条·北雁《明日之湖——青年作家北雁环洱海田野调查笔记之十》',
     'https://m.toutiao.com/group/6779487777466614276/',
     '2018年4月7日星期六 中雨 丰呈庄前走进龙龛就感觉这是一个非常不错的村子。用青石条砖铺成的主街贯通南北',
     '给出 L20-005 的时间、天气与村籍，属田野笔记体裁'),
    ('LIT-07', 'F07', '澎湃新闻·湃客《村庄里的中国·古生村》',
     'https://m.thepaper.cn/newsDetail_forward_30138569',
     '云南大理洱海边上有个2000年历史传统村落，避开都市喧嚣，沉浸式体验白族原生态生活',
     'L20-008／L20-010 的村籍依据；页面为图集式长文，逐图无注'),
    ('LIT-08', 'F08', '腾讯新闻《人大代表风采｜杨跃平：办好群众贴心事 建设幸福桃源村》',
     'https://news.qq.com/rain/a/20230203A08YD700',
     '桃源村背靠苍山、面朝洱海，地理位置优越，旅游资源丰富……如今走进桃源村，村庄道路宽阔、平坦、干净',
     'L20-007 的村籍依据；同段“聘请保洁员做好村庄日常保洁”解释了保洁马甲这一着装情境'),
    ('LIT-09', 'F09', '今日头条·大理融媒《实名羡慕！想过这样的节》',
     'http://m.toutiao.com/group/7567279421116252706/',
     '10月29日上午 喜洲镇沙村村委会城北村老年活动中心 暖意融融，笑语盈盈……城北文艺队的歌舞表演精彩纷呈',
     'L20-011 的村籍与场合依据（重阳节敬老活动），并提示城北村隶属沙村村委会'),
    ('LIT-10', 'F10', '大理日报数字报 2025-07-31 图片报道',
     'https://dalidaily.dlzrm.cn/pad/202507/31/content_72348.html',
     '大理市大理镇龙龛村村民在收获大葱（图片报道说明）',
     'L20-006 的村籍与劳作场景依据；男装已日常化，无民族构件'),
    ('LIT-11', 'F11', '人民网云南频道《白族习俗拾零》',
     'http://yn.people.com.cn/n2/2020/0216/c378439-33799642.html',
     '正客那天，还有总理、礼房、帮厨、吹打、烧水、端茶、上菜、煮饭、收拾、洗碗等各种司职人员，流水席从早到晚一时不停',
     '解释“客事流水席”的执事分工，是判断 L20-005 场合性质的文字支撑（该页无对应图，纯文字依据）'),
    ('LIT-12', 'F12', '云南网《在喜洲邂逅白族“栽秧会”》',
     'https://m.yunnan.cn/system/2023/06/14/032629025.shtml',
     '走“秧旗”的队伍，从喜洲正义门出发，经市上街过四方街，再经市坪街，来到城北村喜林苑西侧的稻田边',
     '记录城北村是喜洲栽秧会主会场所在地，说明该村节庆图源存在但本轮只取到田间插秧画面，未能落到“供桌／供品”'),
    ('LIT-13', 'F13', '大理州人民政府《大理白族建房习俗》',
     'https://www.dali.gov.cn/dlzrmzf/c101708/pc/content/1968886671180140544/content_1968886671180140544.html',
     '在上粱前，得将彩披挂好。对联贴好。要杀一只红公鸡，并把鸡血点于三根正粱的中部',
     '为“祭仪／供物”一格的器物清单（公鸡、彩披、八卦、馒头）提供官方文本，说明该格所缺的是图不是文'),
]


SLUGMAP = {
    'tiejiang': 'qq-kanglang-tiejiang',
    'gaodian': 'qq-kanglang-gaodian',
    'sanjinhua': 'toutiao-kanglang-sanJinhua',
    'caicun': 'toutiao-caicun',
    'longkan': 'toutiao-longkan',
    'gusheng_tt': 'toutiao-gusheng-cun',
    'gusheng_pp': 'thepaper-gusheng',
    'taoyuan': 'qq-taoyuan-cunzhishu',
    'chongyang': 'toutiao-chengbei-chongyang',
    'dalidaily': 'dailydaily-longkan-harvest',
}


def load_cands(slug):
    f = SLUGMAP.get(slug, slug)
    return list(csv.DictReader(open(os.path.join(BUILD, 'candidates', f + '.csv'), encoding='utf-8')))


def main():
    os.makedirs(THUMBS, exist_ok=True)
    os.makedirs(ORIG, exist_ok=True)
    rows_ev, rows_dl, rows_rv = [], [], []
    for p in PICKS:
        c = load_cands(p['slug'])[p['cand_no'] - 1]
        s = SRC[p['slug']]
        fam_dir = os.path.join(ORIG, s['family'])
        os.makedirs(fam_dir, exist_ok=True)
        dest = os.path.join(fam_dir, p['rec'] + '.jpg')
        shutil.copyfile(os.path.join(HERE, c['path']), dest)
        im = Image.open(dest)
        w, h = im.size
        th = im.copy()
        th.thumbnail((520, 520))
        th.convert('RGB').save(os.path.join(THUMBS, p['rec'] + '.jpg'), 'JPEG', quality=82)
        rows_ev.append({
            'record_id': p['rec'], 'source_url': s['page'], 'source_family': s['family'],
            'locator': '%s#img%s' % (s['family'], p['cand_no']),
            'quote': p['basis'], 'branch': '服饰', 'locality': p['locality'],
            'era': s['date'], 'kind': 'photo', 'sha256': c['sha256'],
            'local_path': os.path.relpath(dest, HERE), 'person_or_object': p['people'],
            'gender': '女' if '女' in p['people'] else '男',
            'age': '中老年' if '中老年' in p['people'] else ('中年' if '中年' in p['people'] else '未注'),
            'marital_status': '未注', 'role': '村民', 'occasion': p['occasion'],
            'category': p['category'], 'parts': p['parts'], 'headwear': p['headwear'], 'view': p['view'],
            'wear_state': '盛装' if p['staged'] == '是' else '便装',
            'staged': p['staged'], 'rights': 'internal-only',
            'status': 'admitted', 'limits': p['limits'], 'published_at': s['date'],
            'pixel_size': '%dx%d' % (w, h), 'prior_url': '', 'prior_hash': '', 'prior_visual': '',
            'detail_review': '见 review.csv', 'family_id': s['family'], 'item_no': str(p['cand_no']),
            'item_title': s['title'], 'caption': p['caption'], 'source_media_url': c['media_url'],
            'attribution': s['publisher'], 'identity_basis': p['basis'],
            'sha_dhash': c['sha_dhash'], 'bytes': str(c['bytes']), 'source_credit': s['publisher'],
            'decision': 'admit', 'strict_delta': '0', 'publishable_delta': '0',
            'evidence_grade': p['grade'], 'cell_id': p['cell'],
        })
        rows_dl.append({
            'delta_id': 'D-' + p['rec'], 'record_id': p['rec'], 'family_id': s['family'],
            'item_no': str(p['cand_no']), 'locality': p['locality'], 'occasion': p['occasion'],
            'category': p['category'], 'sha256': c['sha256'], 'sha_dhash': c['sha_dhash'],
            'pixel_size': '%dx%d' % (w, h), 'bytes': c['bytes'],
            'prior_hash': 'none（基线 21,149 SHA／17,822 dHash 内未见同图）',
            'prior_distance': '', 'net_new': '1', 'strict_delta': '0', 'publishable_delta': '0',
            'rights_class': 'internal-only', 'status': 'admitted',
            'caption_verbatim': p['caption'], 'village_basis_verbatim': p['basis'],
            'evidence_grade': p['grade'], 'cell_id': p['cell'],
        })
        rows_rv.append({
            'record_id': p['rec'], 'cell_id': p['cell'],
            'dress_visibility': p['grade'], 'age_marital_ethnic': '年龄／婚况／族属：未注，未推断',
            'staged': p['staged'], 'strict': '0', 'publishable': '0',
            'verdict': 'admit', 'note': p['limits'],
        })

    def dump(name, rows, fields):
        with open(os.path.join(HERE, name), 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
        print(name, len(rows))

    dump('evidence.csv', rows_ev, list(rows_ev[0].keys()))
    dump('image-delta.csv', rows_dl, list(rows_dl[0].keys()))
    dump('review.csv', rows_rv, list(rows_rv[0].keys()))

    # literature
    dump('literature.csv', [
        {'lit_id': a, 'family_id': b, 'source': c2, 'url': d, 'quote_verbatim': e, 'use_in_this_round': f}
        for a, b, c2, d, e, f in LIT],
        ['lit_id', 'family_id', 'source', 'url', 'quote_verbatim', 'use_in_this_round'])

    # sources
    src_rows = []
    for slug, s in SRC.items():
        n = sum(1 for p in PICKS if p['slug'] == slug)
        src_rows.append({
            'family_id': s['family'], 'publisher': s['publisher'], 'title': s['title'],
            'url': s['page'], 'published_at': s['date'],
            'admitted_images': n,
            'fetch_method': 'HTTP GET（Python urllib，桌面 UA；头条域用移动 UA＋Referer），无 cookie、无登录',
            'rights': 'internal-only（媒体公开页，未取得再发布授权）',
        })
    src_rows.append({
        'family_id': 'F11', 'publisher': '人民网云南频道', 'title': '白族习俗拾零',
        'url': 'http://yn.people.com.cn/n2/2020/0216/c378439-33799642.html',
        'published_at': '2020-02-16', 'admitted_images': 0,
        'fetch_method': 'HTTP GET（仅取文字，页内无白族服饰图）', 'rights': 'internal-only'})
    src_rows.append({
        'family_id': 'F12', 'publisher': '云南网', 'title': '在喜洲邂逅白族“栽秧会”',
        'url': 'https://m.yunnan.cn/system/2023/06/14/032629025.shtml',
        'published_at': '2023-06-14', 'admitted_images': 0,
        'fetch_method': 'HTTP GET（页面图片全为占位，未取到实体图）', 'rights': 'internal-only'})
    src_rows.append({
        'family_id': 'F13', 'publisher': '大理白族自治州人民政府', 'title': '大理白族建房习俗',
        'url': 'https://www.dali.gov.cn/dlzrmzf/c101708/pc/content/1968886671180140544/content_1968886671180140544.html',
        'published_at': '2021-09-01', 'admitted_images': 0,
        'fetch_method': 'HTTP GET（文字页，无对应图）', 'rights': 'internal-only'})
    dump('sources.csv', src_rows, list(src_rows[0].keys()))

    # search log
    log = [
        ('Q-01', '挖色镇 康廊村 白族 服饰 图片', 'general_search', '头条「走乡串镇pj」康廊村图文＋163/腾讯 康廊稿件', '2 页入抓取', 'F03/F01'),
        ('Q-02', '大理 才村 菜市场 早市 白族 老人 卖菜', 'general_search', '头条「去苍山洱海边」＋简书才村文', 'F04；简书页只取到背篓与洱海景，无人物照，弃', 'F04'),
        ('Q-03', '龙龛村 白族 洱海 村民 日常生活 图文报道', 'general_search', '头条北雁田野笔记；大理日报图片报道', 'F05/F10', 'F05,F10'),
        ('Q-04', '喜洲镇 桃源村 白族 村民 洱海 桃花节', 'general_search', '腾讯人大代表稿；搜狐科普馆；美篇游记；新浪博客', 'F08；美篇/新浪两页图未取到（meipian 0 图）', 'F08'),
        ('Q-05', '湾桥镇 古生村 火把节 本主节 白族 活动 图片', 'general_search', '头条最美乡村·古生村；澎湃村庄里的中国', 'F06/F07', 'F06,F07'),
        ('Q-06', '喜洲镇 城北村 本主节 接本主 供品 白族', 'general_search', '无村籍明确的供桌图；只取到州政府建房习俗文字', '祭仪格留空', 'F13'),
        ('Q-07', '大理市 银桥镇 西城尾村 绕三灵 文艺演出 白族', 'general_search', '腾讯/新京报西城尾老人年照项目', '抓取 11 图，SHA/dHash 全部命中基线（r13 已收），净新 0', '—'),
        ('Q-08', '喜洲 城北村 洞经会 老妈妈 供桌 香烛 白族 祭祀 图片', 'general_search', '只有神都/周城本主庙文字稿', '非城北村，不用', '—'),
        ('Q-09', '大理融媒 喜洲镇城北村 白族 群众 活动 文艺队 演出', 'general_search', '头条「实名羡慕！想过这样的节」', 'F09，取到城北文艺队演出 1 幅', 'F09'),
        ('Q-10', '乡愁大理 最美乡村 喜洲镇城北村 大理融媒', 'general_search', '无对应系列页', '0', '—'),
        ('F-01', 'https://www.jianshu.com/p/ba50fc176669', 'fetch+harvest', '简书《才村》', '正文人物图未在 HTML 内（懒加载），只取到背篓、洱海、门楼 11 图，无着装，弃', '—'),
        ('F-02', 'https://www.sohu.com/a/494697588_121123685', 'harvest', '搜狐·洱海生态廊道科普馆（才村/桃源段）', '2 图均为风景，无人物着装，弃', '—'),
        ('F-03', 'https://www.sohu.com/a/232548765_750248', 'harvest', '搜狐·喜洲插秧节侧记', '1 图：城北村田间插秧，人物过小且为劳作，未入册', '—'),
        ('F-04', 'https://blog.sina.com.cn/s/blog_89400a050102x12q.html', 'harvest', '新浪博客·喜洲栽秧会', '0 图（图床链接需带尺寸参数，未取到实体图）', '—'),
        ('F-05', 'https://m.yunnan.cn/system/2023/06/14/032629025.shtml', 'harvest', '云南网·在喜洲邂逅白族栽秧会', '0 图（页面图全为占位）', '—'),
        ('F-06', 'https://m.yunnan.cn/system/2019/10/23/030471006.shtml', 'harvest', '云南网·喜洲稻米文化节', '0 图（同上）', '—'),
        ('F-07', 'https://www.meipian.cn/5ln2q0b8', 'harvest', '美篇·洱海一日游（含桃源村）', '0 图（图床需登录态，未绕）', '—'),
        ('F-08', 'https://m.toutiao.com/group/7165778806232416802/', 'harvest', '头条·喜洲十城二十村', '14 图，多为建筑与街景，1 图 dHash 命中基线，其余无着装，弃', '—'),
    ]
    dump('search-log.csv', [
        {'log_id': a, 'query_or_url': b, 'tool': c2, 'result': d, 'action': e, 'source_family': f}
        for a, b, c2, d, e, f in log],
        ['log_id', 'query_or_url', 'tool', 'result', 'action', 'source_family'])

    # coverage
    cells = [
        ('C-LS-01', '挖色镇康廊村', 'daily', '日常：村内铺子（铁匠铺、糕点坊）'),
        ('C-LS-02', '挖色镇康廊村', 'daily', '赶街：村内集市／街子'),
        ('C-LS-03', '大理镇才村', 'daily', '日常：村口、铺子、公交、田间归家'),
        ('C-LS-04', '大理镇才村', 'daily', '赶街：小邑庄菜市场'),
        ('C-LS-05', '喜洲镇桃源村', 'daily', '日常：村内劳作、村口'),
        ('C-LS-06', '喜洲镇桃源村', 'daily', '赶街：村内集市'),
        ('C-LS-07', '大理镇龙龛村', 'daily', '日常：客事、田间'),
        ('C-LS-08', '大理镇龙龛村', 'daily', '赶街：村内集市'),
        ('C-LS-09', '银桥镇西城尾村', 'festival', '其他节庆（春节年照／盛装）'),
        ('C-LS-10', '银桥镇西城尾村', 'performance', '表演／舞台'),
        ('C-LS-11', '湾桥镇古生村', 'festival', '其他节庆（戏台前舞狮）'),
        ('C-LS-12', '湾桥镇古生村', 'performance', '表演／舞台（文艺队演出）'),
        ('C-LS-13', '挖色镇康廊村', 'staged_portrait', '盛装出镜（单列，不入日常）'),
        ('C-LS-14', '湾桥镇古生村', 'daily', '日常：客事吃席'),
        ('C-LS-15', '喜洲镇城北村', 'ritual', '祭仪／供物（供桌、供品、执事着装）'),
        ('C-LS-16', '喜洲镇城北村', 'performance', '表演／舞台（重阳文艺队）'),
    ]
    cov = []
    for cid, place, cat, label in cells:
        n = sum(1 for p in PICKS if p['cell'] == cid)
        grades = [p['grade'] for p in PICKS if p['cell'] == cid]
        cov.append({'cell_id': cid, 'place': place, 'category': cat, 'cell': label,
                    'images_added': n, 'filled': 'yes' if n else 'no',
                    'grades': '/'.join(grades) if grades else '',
                    'status': 'filled' if n else 'open'})
    dump('coverage.csv', cov, ['cell_id', 'place', 'category', 'cell', 'images_added', 'filled', 'grades', 'status'])
    print('coverage written')


if __name__ == '__main__':
    main()
