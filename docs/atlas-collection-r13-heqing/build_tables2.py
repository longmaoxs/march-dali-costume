# ---------- pass 2: verbatim quotes, byte sizes, remaining ledgers ----------
import csv as _csv
from pathlib import Path
PROJ = Path('/Users/louis/orca/workspaces/march-dali-costume/atlas-collection-r7')
DOCS = PROJ / 'docs/atlas-collection-r13-heqing'

QUOTE = {
 'jg-01': 'Minority dress｜Bai women of all ages dressed in traditional style, basically consisting of a long-sleeved blouse, side-fastened vest, trousers, apron and cap or turban.',
 'jg-05': 'traditional Bai homes and shop-houses still dominated the two streets north of the tower. Noodle-makers, potters and carpenters plied their trades outside their houses in the small lanes of the quarter.',
 'jg-06': 'Younger women usually donned white blouses, lighter colored trousers and a red, maroon or black vest.',
 'jg-08': "Gray 'Mao caps' with bigger brims were the commonest headgear.",
 'jg-07': 'The most colorful people in the city were women of the White Yi minority, from Liuhe Autonomous Yi District in the mountains east of Songgui. Their distinctive clothing item was a calf-length, long-sleeved tunic, in various shades of blue with contrasting bands on the sleeves.',
 'ms-01': '月落银匠村，歌起田野间｜2026大理情歌会月亮街田野音乐会唱响鹤庆…白族原生态调子、传统民乐、原创民谣',
 'ms-02': '再把鹤庆代代相传的“月亮街”古老民俗…搬上舞台',
 'ms-03': '民歌对唱《蝴蝶泉边》、葫芦丝演奏《有一个美丽的地方》',
 'ms-04': '音乐会以“调子客”自由对歌开场…十多个节目依次登场',
 'ms-07': '现场观众里，有着不少唱了一辈子山歌的本地调子客',
 'drb-01': '8月10日晚，大理情歌会“月亮街”田野音乐会鹤庆专场在草海镇银匠村古戏台浪漫开唱。',
 'cnr-01': '寸发标正在徒弟的帮助下錾刻（央广网记者 魏文青 摄）',
 'cnr-02': '银匠们围坐在一起制作银器（央广网发 鹤庆融媒供图）',
 'cnr-03': '新华村匠人制作的精美银器（央广网发 陈涛 摄）',
 'sw-08': '身着汉服、旗袍、白族服饰的女孩穿梭于荷花丛中，让荷叶作背景、荷香作陪衬',
 'sw-24': '群众文艺系列活动暨云南舞蹈大家跳活动…活动内容：群众文艺擂台和篝火晚会等',
 'cx-01': '孩童的服饰中，印象最深刻的是那一顶顶色彩鲜艳、绣工精致的童帽。',
 'cx-02': '童帽…造型大方、线条流畅的狮子帽，色彩明艳、虎虎生威的老虎帽，精巧别致、活泼可爱的翘尾帽，高雅富丽、古韵悠长的公子帽，别具一格、特色鲜明的牌坊帽',
 'cx-04': '实用型的鞋子、帽子、腰带、手绢等…虎头帽、虎头鞋、围嘴、站腰、绷子、腰靠',
 'cx-05': '观赏性的衣领、帽花、荷包、衣袖等…礼仪类的寿帐、楹联、字画等',
 'cx-06': '鹤庆甸南，刺绣穿插在人生的每一个阶段。实用型的鞋子、帽子、腰带、手绢等',
 'cx-07': '一双双巧手，把颜色的搭配、图案的灵动、造型的别致、绣工的精巧融合起来',
 'cx-08': '鹤庆甸南白族新娘装独具民族特色，做工考究，颇有晚清宫廷服饰韵味，色彩明丽，黑与红的基本色调…',
 'lv-13': '鹤庆新华村…手工造纸、甸南刺绣、泥塑瓦猫等，让游客在领略新华村手工银器魅力的同时…',
 'tw-01': '整套服饰以黑色为主色调，包括了盘式帽、上衣(六层绣花袖)、坎肩、宽裤、围腰、方巾、扎脚带、布袜、如意船形绣花鞋等',
 'cx-03': '孩童的服饰中…童帽',
 'cx-09': '鹤庆甸南，刺绣穿插在人生的每一个阶段',
 'lv-11': '从普通绣娘，到工艺大师，甸南刺绣的风采',
 'km-01': '### 宾川白族新娘服 头戴绣花勒子，身穿绿色右衽长衣…脚著粉色缎面绣花鞋',
 'fg-01': '织火草布（云南日报图组，正文述六合彝族乡五星村白依人火草衣全流程）',
 'fg-02': '火草衣成品展示',
 'fg-03': '山间采火草',
 'fg-04': '剥离火草叶背火草绒搓线',
 'fg-05': '围坐一起，剥离火草叶背后的火草绒，用手搓捻成线',
 'fg-06': '围坐剥苎麻皮，抽成细长麻纤维',
 'fg-07': '彝族白依人在纺线',
 'fg-08': '山间采火草',
}

# patch quotes + bytes into evidence.csv
rows = list(_csv.DictReader(open(DOCS / 'evidence.csv', encoding='utf-8')))
for r in rows:
    slug = r['record_id'].replace('HQ13-', '').lower()
    if slug in QUOTE:
        r['quote'] = QUOTE[slug]
    lp = r['local_path']
    r['bytes'] = str((PROJ / lp).stat().st_size) if (PROJ / lp).exists() else ''
with open(DOCS / 'evidence.csv', 'w', encoding='utf-8', newline='') as f:
    w = _csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

# ---------- sources.csv ----------
SRC = [
 dict(family_id='JIMGOODMAN-HEQING', family_name='destinationlijiang.com｜Unexplored Lijiang: Heqing（Jim Goodman）',
      channel='英文旅行网站·作者署名图集', source_urls='https://www.destinationlijiang.com/en/blog/item/4300/unexplored-lijiang-heqing',
      date_or_access='2020-04-17（访问2026-12-24）', note='作者署名（All uncredited images: Jim Goodman）；首见“松桂黑色圆贝雷帽+左檐宝石星饰”与“六合白依人蓝衣/彩腰带/黑垂颈头巾”文字；同页仅1幅白族人物全身（jg-01）与2幅县城着装（jg-06/jg-08）'),
 dict(family_id='YNDAILY-FIREGRASS-2026', family_name='云南日报｜六合彝族乡白依人火草衣',
      channel='州/省党报', source_urls='http://www.yndaily.com/html/2026/yunxinwen_1104/146071.html',
      date_or_access='2026-11-04（访问2026-12-24）', note='8图与 atlas-collection-round6/originals/baiyi-*.jpg 逐一 dHash=0 同图；round6 已判 excluded-scope（彝族支系，非白族）'),
 dict(family_id='HEQINGRONGMEI-SHUAHAI-2026', family_name='鹤庆融媒（经新浪财经转载）｜草海耍海节',
      channel='县融媒（转载）', source_urls='https://finance.sina.com.cn/wm/2026-07-17/doc-iniickaz8280517.shtml',
      date_or_access='2026-07-17（访问2026-12-24）', note='14图逐一看图：荷塘、市集、饮食、公益海报为主，无可读服饰主体；不因“节庆”名义凑数'),
 dict(family_id='YUNNAN-MOONSTREET-2026', family_name='云南网｜2026大理情歌会月亮街田野音乐会（鹤庆专场）',
      channel='省级党媒网站', source_urls='https://m.yunnan.cn/system/2026/11/02/034187216.shtml',
      date_or_access='2026-11-02（访问2026-12-24）', note='草海镇新华村银匠村古戏台演出；5幅演出装可取，3幅（三弦墙饰/观众席/场地）无服饰主体'),
 dict(family_id='DALIWENLV-CIXIU-2022', family_name='大理文旅｜鹤庆印象丨刺绣风采（甸南刺绣）',
      channel='州文旅官方号', source_urls='http://m.daliwenlv.com/p/4914.html',
      date_or_access='2022-08-01（访问2026-12-24）', note='甸南（金墩乡）童帽五类+绣花鞋+新娘装；9图中7幅净新，2幅与旧库同图'),
 dict(family_id='CNR-CAOHAI-2025', family_name='央广网｜【你好，小镇】云南草海：小锤叮铛',
      channel='央媒地方频道', source_urls='http://news.cnr.cn/local/dftj/20251031/t20251031_527415213.shtml',
      date_or_access='2025-10-31（访问2026-12-24）', note='新华村银匠劳作与银器陈列（逐图署名：魏文青/鹤庆融媒/陈涛/李光明）；3幅劳作+器物，1幅全景排除；正文提供“耍海节/荷花会”民俗句'),
 dict(family_id='PEOPLE-FIREGRASS-2026', family_name='人民网云南频道｜鹤庆火草衣',
      channel='央媒地方频道', source_urls='http://yn.people.com.cn/n2/2026/1103/c372456-41739969.html',
      date_or_access='2026-11-03（访问2026-12-24）', note='1图与云南日报 fg-01 SHA 完全相同；同属白依人彝族火草衣，排除'),
 dict(family_id='DALIRIBAO-MOONSTREET-2025', family_name='大理日报｜月亮街田野音乐会鹤庆专场浪漫开唱',
      channel='州党报', source_urls='https://dalidaily.dlzrm.cn/pad/202508/14/content_72922.html',
      date_or_access='2025-08-14（访问2026-12-24）', note='报纸单图（王静/杨淑香 摄）；同年同地另一场次，与云南网2026专场不重复'),
 dict(family_id='DLZRM-SILVERWEEK-2025', family_name='风花雪月网（大理州融媒体）｜银都鹤庆文化艺术周日程',
      channel='州融媒网站', source_urls='https://www.dlzrm.cn/daliwenl/2025/0807/53003.html',
      date_or_access='2025-08-07（访问2026-12-24）', note='32图：荷花写真/汉服旗袍模特/海报/马拉松占多数；仅2幅入账（荷田白族装、群众文艺群舞），3幅海报与旧库同图'),
 dict(family_id='DALIWENLV-P4905-2022', family_name='大理文旅｜旅游列车去高原水乡（新华村/手工造纸）',
      channel='州文旅官方号', source_urls='http://m.daliwenlv.com/p/4905.html',
      date_or_access='2022-07-31（访问2026-12-24）', note='20图：牌坊/银壶/瓦猫/菜色/车票为主；1幅手工造纸匠人（未注村名）入账，1幅绣品与旧库同图'),
 dict(family_id='SOHU-KUAEE-2019', family_name='搜狐｜绞雄心 2018 年 99 张鹤庆图片（夸萼/白依人）',
      channel='自媒体图集（个人摄影）', source_urls='https://www.sohu.com/a/290659817_706533',
      date_or_access='2019-01-21（访问2026-12-24）', note='原图懒加载加密地址不可直取，仅取索引代理副本5幅；人物均为六合白依人（彝族），按既有口径排除；其“火草衣作嫁妆/迎亲/敬献火草衣”文字入 literature 作邻族对照'),
 dict(family_id='KMSJ-DIANNAN-BRIDE-2020', family_name='昆明信息港｜白族服饰精品展（鹤庆甸南新娘服条目）',
      channel='市级媒体·公开临展报道', source_urls='http://wl.km.gov.cn/c/2020-06-09/3572659.shtml',
      date_or_access='2020-06-09（访问2026-12-24）', note='页面图序错位：甸南条目下的配图实为宾川新娘服，且与旧库 binchuan/p01-bride-full.jpg 同一图（dHash=1）→ 不入账；其文字“鹤庆甸南白族新娘服”全套结构入 literature'),
 dict(family_id='TT-MAWEN-2026', family_name='今日头条（九派观天下）｜把风花雪月戴在头上',
      channel='聚合号转载', source_urls='http://m.toutiao.com/group/7664991209533833737/',
      date_or_access='2026-07-21（访问2026-12-24）', note='“甸南白族新娘装 马雯 摄”为拼贴图，入账1幅（strict only, 不可发布）；人台陈列图无村籍，排除'),
]
with open(DOCS / 'sources.csv', 'w', encoding='utf-8', newline='') as f:
    cols = ['family_id','family_name','channel','source_urls','date_or_access','net_new_images','dedup_old_or_alias','literature_rows','strict','publishable','notes']
    w = _csv.DictWriter(f, fieldnames=cols); w.writeheader()
    inc_by_fam = {}
    for r in rows:
        inc_by_fam[r['family_id']] = inc_by_fam.get(r['family_id'], 0) + 1
    for s in SRC:
        s2 = dict(s)
        s2['net_new_images'] = str(inc_by_fam.get(s['family_id'], 0))
        s2['strict'] = 'yes' if inc_by_fam.get(s['family_id'], 0) else 'no'
        s2['publishable'] = '0（授权未获）'
        s2['literal'] = ''
        s2['dedup_old_or_alias'] = ''
        s2['literature_rows'] = ''
        s2['notes'] = s.pop('note')
        w.writerow({k: s2[k] for k in cols})
print('sources written')
