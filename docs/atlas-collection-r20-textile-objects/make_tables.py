# -*- coding: utf-8 -*-
"""生成 r20 各表（sources / material-evidence / process-steps / objects / literature）。

运行：/usr/bin/python3 docs/atlas-collection-r20-textile-objects/make_tables.py
说明：本脚本只是把已核对的原文与题注落成 CSV；每条 quote_original 均为逐字摘录。
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = 'atlas-collection-r20-textile-objects'
CACHE_REL = 'images'  # 相对 evidence/cache/<RUN>/

# ---------------------------------------------------------------- sources
SOURCES = [
    dict(source_id='R01', family_id='扎染与靛蓝', source_layer='国家级名录',
         publisher='中国非物质文化遗产网·中国非物质文化遗产数字博物馆', author='（未署名）',
         title='白族扎染技艺（项目序号376，项目编号Ⅷ-26）', published_at='2006（第一批）',
         source_url='https://www.ihchina.cn/project_details/14304/',
         place='云南省大理市（周城、喜洲；巍山大仓、庙街）', branch_scope='白族（国家级项目）',
         evidence_type='text+photo', access='公开无登录', rights_status='官方名录页，引用自由',
         notes='工序总述（画刷图案、绞扎、浸泡、染布、蒸煮、晒干、拆线、碾布）、原料、工具、传承人（段银开05-2739、张仕绅01-0145）；原文作“板兰根”'),
    dict(source_id='R02', family_id='扎染与靛蓝', source_layer='学术长文（行业机构转载）',
         publisher='中国非物质文化遗产网（原载中国民俗网）', author='董秀团',
         title='大理周城白族的扎染工艺', published_at='2009-04-14',
         source_url='https://www.ihchina.cn/news_1_details/11139.html',
         place='大理市喜洲镇周城村', branch_scope='白族（周城）',
         evidence_type='text', access='公开无登录', rights_status='转载页，引用自由',
         notes='本轮工序、色名、纹样名的主干出处：扎花/浸染/拆线/漂洗四段原文、蓝底白花与青黄绿红底白花、纹样四类清单、土靛与洋靛、58户450余架织机'),
    dict(source_id='R03', family_id='扎染与靛蓝', source_layer='州级政府',
         publisher='大理白族自治州人民政府', author='（未署名，述张翔）',
         title='张翔：将爷爷的扎染技艺用心传承下去', published_at='2020-11-19',
         source_url='https://www.dali.gov.cn/dlzrmzf/c101725/pc/content/1968887141365813248/content_1968887141365813248.html',
         place='大理市周城', branch_scope='白族（周城）', evidence_type='text',
         access='公开无登录', rights_status='政府网站资料',
         notes='针法名的唯一公开清单：小蜜蜂、平缝、折缝、豌豆花、马齿花（又叫城墙）、蜘蛛花、合下缝、串梅花；9000余图谱整理为2000个'),
    dict(source_id='R04', family_id='银饰锻造', source_layer='国家级名录',
         publisher='中国非物质文化遗产网·中国非物质文化遗产数字博物馆', author='（未署名）',
         title='银饰锻制技艺（鹤庆银器锻制技艺）（项目序号390，项目编号Ⅷ-40）',
         published_at='2014（第四批）', source_url='https://www.ihchina.cn/project_details/14338',
         place='鹤庆县新华村', branch_scope='白族（鹤庆）', evidence_type='text+photo',
         access='公开无登录', rights_status='官方名录页，引用自由',
         notes='六道主流程（熔炼、压片、抽丝、制模、浇模、錾花）与鎏金/错金/镶嵌/掐丝/烧蓝/点珐琅/抽丝编盘；器类清单含帽链、胸链、百家锁、银包木碗'),
    dict(source_id='R05', family_id='服饰形制', source_layer='州级政府',
         publisher='大理白族自治州人民政府', author='（未署名）', title='白族服饰',
         published_at='2026-04-07',
         source_url='https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html',
         place='大理、洱源、剑川、鹤庆、云龙', branch_scope='白族（州级综述）', evidence_type='text+photo',
         access='公开无登录', rights_status='政府网站资料图/未授权',
         notes='三滴水、三须/五须银链（针筒、鱼、牙签、耳勺）、白姐鞋、风花雪月头饰、七星羊皮褂、扁矛形挑花飘带'),
    dict(source_id='R06', family_id='服饰形制', source_layer='州级政府',
         publisher='大理白族自治州人民政府', author='（未署名）',
         title='穿在身上的“风花雪月”，大理白族服饰演绎“最炫民族风”', published_at='2026-04-07',
         source_url='https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886790038327296/content_1968886790038327296.html',
         place='大理', branch_scope='白族', evidence_type='text+photo', access='公开无登录',
         rights_status='政府网站资料图/未授权',
         notes='金花基本款式构成（包头、内衣、领褂、飘带围腰、直筒吊裆裤、绣花布鞋）与荷包、口弦包等佩件；2017 年列入第四批省级非遗'),
    dict(source_id='R07', family_id='服饰形制', source_layer='县级政府',
         publisher='鹤庆县人民政府', author='（未署名）', title='甸南白族新娘装及其特点',
         published_at='2020-08-28',
         source_url='https://www.heqing.gov.cn/hqxrmzf/c102552/pc/content/1982704327012225024/content_1982704327012225024.html',
         place='鹤庆县金墩乡甸南', branch_scope='白族（甸南）', evidence_type='text',
         access='公开无登录', rights_status='政府网站资料',
         notes='本轮尺寸证据的主干：帽60道褶、袖套22×25cm、围腰72/72/96cm、方巾43cm、飘带58×3cm、三须12条40cm银链、手镯三种丝径'),
    dict(source_id='R08', family_id='刺绣', source_layer='州级文旅号',
         publisher='大理文旅（大理州文化和旅游局）', author='谢同希',
         title='【艺术大理】雍容大气的鹤庆甸南白族服饰', published_at='2022-05-28',
         source_url='http://www.daliwenlv.com/p/4313.html',
         place='鹤庆县金墩乡化龙村', branch_scope='白族（甸南）', evidence_type='text+photo',
         access='公开无登录', rights_status='媒体图/未授权',
         notes='按部位的纹样清单（袖套、方巾、鞋、鞋叶、云肩）、鹭鸶登莲与富贵三多、桂花辫纹镶边、丝线与棉线之别'),
    dict(source_id='R09', family_id='刺绣', source_layer='省级音像出版机构',
         publisher='云南民族文化音像出版社', author='（未署名）',
         title='白族刺绣：针脚里的花样生活', published_at='2019-03-25',
         source_url='http://www.ynmzyx.cn/zh-hans/content/483',
         place='大理', branch_scope='白族', evidence_type='text', access='本轮访问 503',
         rights_status='机构网页，引用需注明',
         notes='五大针法（平绣、锁绣、打花、挑花、盘绣）与各自适用位置的唯一系统表述；本轮以检索快照文本核对，页面未能直连'),
    dict(source_id='R10', family_id='布扎', source_layer='省级宣传部门',
         publisher='云南宣传网（原载大理日报）', author='李丽琴',
         title='多姿多彩的剑川白族布扎', published_at='2025-02-11',
         source_url='https://www.ynxc.gov.cn/html/2025/whxdfocus_0211/3019847.html',
         place='剑川县金华镇', branch_scope='白族（剑川）', evidence_type='text+photo',
         access='公开无登录', rights_status='媒体图/未授权',
         notes='《剑川县志》端午布扎饰物清单、2009 年列入第二批省级非遗、张德和作品入藏北京民族博物馆与云南民族博物馆'),
    dict(source_id='R11', family_id='织造', source_layer='省级党报',
         publisher='云南日报-云新闻（人民网供稿）', author='符皓、段志宇、赵俊松',
         title='在大理爱上生活｜野草做衣传千年', published_at='2026-11-04',
         source_url='http://www.yndaily.com/html/2026/yunxinwen_1104/146071.html',
         place='鹤庆县六合彝族乡', branch_scope='彝族支系白依人（非白族）', evidence_type='text+photo',
         access='公开无登录', rights_status='媒体图/未授权',
         notes='火草布全流程 20 余道工序与“苎麻作经、火草作纬”的硬事实；用于纠偏，不作白族织造依据'),
    dict(source_id='R12', family_id='刺绣', source_layer='州市发布',
         publisher='云南网（转大理发布）', author='（未署名）',
         title='杨文焕：一针六十年，绣活白族魂', published_at='2026-09-15',
         source_url='https://m.yunnan.cn/system/2026/09/15/034151381.shtml',
         place='鹤庆县金墩乡化龙村', branch_scope='白族（甸南）', evidence_type='text+photo',
         access='公开无登录', rights_status='媒体图/未授权',
         notes='甸南针法三名（连生绣/一批绣、溶线绣、藤金绣）、帽式十余种、双串胸链（生活支柱链+十二生肖链）、白族话称新娘装为“毛衣”'),
    dict(source_id='R13', family_id='海外馆藏', source_layer='博物馆聚合（API）',
         publisher='Europeana / Statens museer för världskultur（SMVK，斯德哥尔摩）', author='（机构记录）',
         title='Europeana 藏品记录：SMVK 白族及相关中国藏品', published_at='2026-12-26 检索',
         source_url='https://api.europeana.eu/record/v2/search.json?wskey=api2demo&query=%22Bai%20People%22',
         place='瑞典·斯德哥尔摩', branch_scope='白族（2012.02.0001–0002 题注明标 Bai People）', evidence_type='object record+image',
         access='公开 API（demo key，限流）', rights_status='CC0 1.0（2012.02.*）；其余见各条',
         notes='题注原文为瑞典语；2012.02.0001/0002 由 SMVK 直接标注 “Bai People”，是海外馆藏中少见的明确族属记录'),
    dict(source_id='R14', family_id='海外馆藏', source_layer='博物馆聚合（API）',
         publisher='Europeana / Shoes or no shoes（比利时）', author='（机构记录）',
         title='Europeana 藏品记录：Bai Tribe 鞋履 14 条', published_at='2026-12-26 检索',
         source_url='https://api.europeana.eu/record/v2/search.json?wksay=api2demo&query=%22Bai%22',
         place='比利时', branch_scope='白族（题注作 Bai Tribe / Bai Zu Tribe）', evidence_type='object record',
         access='公开 API（demo key，限流）', rights_status='In Copyright（仅可用元数据）',
         notes='鞋面材质与工艺的英文题注（红绸、紫棉、丝绣、多层布底、草编凉鞋、童鞋套鞋），无尺寸'),
    dict(source_id='R15', family_id='服饰形制', source_layer='州属旅游企业',
         publisher='大理旅游网（大理旅游集团）', author='（未署名）', title='大理白族服饰',
         published_at='2019-12-19', source_url='https://www.dalitravel.cn/content/read/353.html',
         place='大理市（周城、喜洲、挖色）', branch_scope='白族（洱滨区）', evidence_type='text',
         access='公开无登录', rights_status='网站图文，引用需注明',
         notes='洱滨区（含挖色）服饰逐件描述、三滴水、三须五须银链'),
    dict(source_id='R16', family_id='服饰形制', source_layer='民族文化资源库',
         publisher='中国民族文化资源库', author='（未署名）', title='白族服饰',
         published_at='—',
         source_url='http://www.mzzyk.com/mzwhzyk/674771/682290/682292/810194/index.html',
         place='大理', branch_scope='白族', evidence_type='text', access='公开无登录',
         rights_status='资料库页面，引用需注明',
         notes='与 R05 同源文本的独立镜像，用于交叉核对（三须五须银链、白姐鞋、风花雪月头饰）'),
]

# ---------------------------------------------------------------- material evidence
M = []
def me(cat, material, technique, color_name, color_family, pattern_name, place, practice,
       claim, quote, sid, grade, rights, note=''):
    M.append(dict(category=cat, material=material, technique=technique, color_name=color_name,
                  color_family=color_family, pattern_name=pattern_name, place=place,
                  practice=practice, claim=claim, quote_original=quote, source_id=sid,
                  evidence_grade=grade, rights=rights, note=note))

# 色名
me('色名', '棉白布', '蓝靛浸染', '蓝底白花', '蓝', '', '大理·周城', '扎染',
   '扎染的主色调是蓝白，一般图案均为蓝底白花', '周城扎染的色彩主要是蓝色和白色。蓝白二色是白族扎染的主色调或者说是基调，一般的图案均为蓝底白花。',
   'R02', 'A', '转载页，引用自由', '色名为扎染色调名，非色值')
me('色名', '棉白布', '蓝靛浸染', '青底白花', '青', '', '大理·周城', '扎染',
   '除蓝底白花外，尚有少量青底白花', '此外，还有少量其它色彩，如青底白花、黄底白花、绿底白花、红底白花等。',
   'R02', 'A', '转载页，引用自由', '原文将青、黄、绿、红四底并列一句，见下三条同引')
me('色名', '棉白布', '套色染', '黄底白花', '黄', '', '大理·周城', '扎染',
   '黄底白花是少量变体之一', '此外，还有少量其它色彩，如青底白花、黄底白花、绿底白花、红底白花等。',
   'R02', 'A', '转载页，引用自由', '')
me('色名', '棉白布', '套色染', '绿底白花', '绿', '', '大理·周城', '扎染',
   '绿底白花是少量变体之一', '此外，还有少量其它色彩，如青底白花、黄底白花、绿底白花、红底白花等。',
   'R02', 'A', '转载页，引用自由', '')
me('色名', '棉白布', '套色染', '红底白花', '红', '', '大理·周城', '扎染',
   '红底白花是少量变体之一', '此外，还有少量其它色彩，如青底白花、黄底白花、绿底白花、红底白花等。',
   'R02', 'A', '转载页，引用自由', '')
me('色名', '—', '—', '青白', '青／白', '', '大理·周城', '扎染',
   '青白相配被解释为“青青白白，光明磊落”', '而青色（包括蓝色）则有希望、纯朴、真挚等义。青白结合即表示“青青白白，光明磊落”。',
   'R02', 'A', '转载页，引用自由', '色名的语义，不是色值')
me('色名', '棉布', '—', '士林兰', '蓝', '', '鹤庆·甸南', '新娘装',
   '帽口另衬一条士林兰布', '帽口下另有一条士林兰布衬子。', 'R07', 'A', '政府网站资料',
   '“士林兰”为染料商品名转成的色名，原字作“兰”')
me('色名', '缎', '—', '粉红／桃红／大红', '红', '', '鹤庆·甸南', '新娘装长衣',
   '甸南新娘长衣常取粉红、桃红、大红或黑色缎料', '长衣常用粉红、桃红、大红或黑色缎料做成，颜色与坎肩黑红搭配，显示出一种大自然的和谐美；',
   'R07', 'A', '政府网站资料', '“桃红”为面料色名；r19 已确认非白语色词')
me('色名', '缎', '—', '翠绿', '绿', '', '鹤庆·甸南', '方巾镶边',
   '方巾四周用翠绿绦须镶边', '边长43厘米，四周用长10厘米的翠绿绦须镶边', 'R07', 'A', '政府网站资料', '')
me('色名', '—', '—', '粉绿／雪白', '绿／白', '', '鹤庆·甸南', '系帕、手绢',
   '系帕与手绢底料为粉绿或雪白', '底料为粉绿或雪白色，四周用大红绦须镶边', 'R07', 'A', '政府网站资料', '')
me('色名', '—', '—', '黑与红', '黑／红', '', '鹤庆·甸南', '新娘装基调',
   '甸南新娘装以黑与红为基本色调', '其衣着黑与红色是基本色调，宽松大方是基本款式，样式和色彩是最鲜明的标志，体现出一种自然美的质感。',
   'R07', 'A', '政府网站资料', '')
me('色名', '—', '—', '藏青', '蓝', '', '大理', '男装三滴水',
   '男装三滴水外层为黑色或藏青', '最里的一件穿白色、中间一件穿蓝色、最外一件穿黑色或是藏青色的外衣',
   'R05', 'A', '政府网站资料图/未授权', '')
me('色名', '绒线', '—', '大红', '红', '', '大理', '头饰',
   '头饰以大红绒线缠发辫', '将发辫盘绣花头帕外，缠以大红绒线，形如满月，一侧垂下雪白的缨穗飘飘洒洒',
   'R05', 'A', '政府网站资料图/未授权', '')
me('色名', '棉', '靛蓝染色', 'Indigofärgad（靛蓝）', '蓝', '', '云南', '扎染布',
   '瑞典馆藏白族扎染布的题注只给“靛蓝染色”，未记色阶', 'Ny typ av batik producerat av Baifolket i Yunnanprovinsen. Indigofärgad.',
   'R13', 'A', 'CC0 1.0', '原文为瑞典语；独立馆藏色名，仅到“靛蓝”粒度')

# 纹样名
me('纹样', '—', '扎花（缝扎）', '', '', '蝴蝶', '大理·周城', '扎染',
   '蝴蝶是周城扎染最核心的纹样', '故蝴蝶成为周城白族扎染图案中一个常常出现、恒久不变的纹饰，寄托了人们对生育的一种希冀和追求。',
   'R02', 'A', '转载页，引用自由', '原文并引金少萍《白族扎染——从传统到现代》四种解释')
me('纹样', '—', '扎花', '', '', '蜜蜂', '大理·周城', '扎染',
   '动物类纹样含蜜蜂', '动物类纹样有蝴蝶、蜜蜂、鱼、毛虫、蚯蚓、喜鹊、白鹤、凤凰等；', 'R02', 'A', '转载页，引用自由', '')
me('纹样', '—', '扎花', '', '', '喜鹊', '大理·周城', '扎染',
   '动物类纹样含喜鹊', '动物类纹样有蝴蝶、蜜蜂、鱼、毛虫、蚯蚓、喜鹊、白鹤、凤凰等；', 'R02', 'A', '转载页，引用自由', '')
me('纹样', '—', '扎花', '', '', '白鹤', '大理·周城', '扎染',
   '动物类纹样含白鹤', '动物类纹样有蝴蝶、蜜蜂、鱼、毛虫、蚯蚓、喜鹊、白鹤、凤凰等；', 'R02', 'A', '转载页，引用自由', '')
me('纹样', '—', '扎花', '', '', '凤凰', '大理·周城', '扎染',
   '动物类纹样含凤凰', '动物类纹样有蝴蝶、蜜蜂、鱼、毛虫、蚯蚓、喜鹊、白鹤、凤凰等；', 'R02', 'A', '转载页，引用自由', '')
me('纹样', '—', '扎花', '', '', '鱼', '大理·周城', '扎染',
   '动物类纹样含鱼', '动物类纹样有蝴蝶、蜜蜂、鱼、毛虫、蚯蚓、喜鹊、白鹤、凤凰等；', 'R02', 'A', '转载页，引用自由', '')
me('纹样', '—', '扎花', '', '', '叶子花', '大理·周城', '扎染',
   '植物纹样含叶子花', '植物纹样如叶子花、菊花、郁金香等；', 'R02', 'A', '转载页，引用自由', '')
me('纹样', '—', '扎花', '', '', '菊花', '大理·周城', '扎染',
   '植物纹样含菊花', '植物纹样如叶子花、菊花、郁金香等；', 'R02', 'A', '转载页，引用自由', '')
me('纹样', '—', '扎花', '', '', '郁金香', '大理·周城', '扎染',
   '植物纹样含郁金香（外来花名已入传统图谱）', '植物纹样如叶子花、菊花、郁金香等；', 'R02', 'A', '转载页，引用自由', '')
me('纹样', '—', '扎花', '', '', '蝴蝶泉／三塔／苍山', '大理·周城', '扎染',
   '自然景观类纹样含蝴蝶泉、三塔、苍山', '自然景观类有蝴蝶泉、三塔、苍山及日月星辰、山水河流等；', 'R02', 'A', '转载页，引用自由', '')
me('纹样', '—', '扎花', '', '', '三角花／六角花／八角花', '大理·周城', '扎染',
   '几何类纹样含三角花、六角花、八角花', '其它图形类有三角花、六角花、八角花、菱形、圆形、齿形、凸字形、凹字形，还有八卦图和福、禄、寿、喜等字体。',
   'R02', 'A', '转载页，引用自由', '')
me('纹样', '—', '扎花', '', '', '八卦图', '大理·周城', '扎染',
   '八卦图入扎染图谱', '其它图形类有三角花、六角花、八角花、菱形、圆形、齿形、凸字形、凹字形，还有八卦图和福、禄、寿、喜等字体。',
   'R02', 'A', '转载页，引用自由', '')
me('纹样', '—', '扎花', '', '', '福／禄／寿／喜（字纹）', '大理·周城', '扎染',
   '汉字“福禄寿喜”作纹样', '还有八卦图和福、禄、寿、喜等字体。', 'R02', 'A', '转载页，引用自由', '')
me('纹样', '—', '扎花针法', '', '', '马齿花（又叫城墙）', '大理·周城', '扎染',
   '马齿花是后起的针法名，俗称“城墙”', '后来，才渐渐有了马齿花（又叫城墙）、蜘蛛花、合下缝、串梅花等；', 'R03', 'A', '政府网站资料', '')
me('纹样', '—', '扎花针法', '', '', '蜘蛛花', '大理·周城', '扎染',
   '蜘蛛花为后起针法名', '后来，才渐渐有了马齿花（又叫城墙）、蜘蛛花、合下缝、串梅花等；', 'R03', 'A', '政府网站资料', '')
me('纹样', '—', '扎花针法', '', '', '小蜜蜂', '大理·周城', '扎染',
   '小蜜蜂是四种早期针法之一', '就针法而言，过去只有小蜜蜂、平缝、折缝和豌豆花4种', 'R03', 'A', '政府网站资料', '针法名兼纹样名')
me('纹样', '—', '扎花针法', '', '', '豌豆花', '大理·周城', '扎染',
   '豌豆花是四种早期针法之一', '就针法而言，过去只有小蜜蜂、平缝、折缝和豌豆花4种', 'R03', 'A', '政府网站资料', '')
me('纹样', '—', '扎花针法', '', '', '串梅花', '大理·周城', '扎染',
   '串梅花为后起针法名', '后来，才渐渐有了马齿花（又叫城墙）、蜘蛛花、合下缝、串梅花等；', 'R03', 'A', '政府网站资料', '')
me('纹样', '—', '扎花针法', '', '', '合下缝', '大理·周城', '扎染',
   '合下缝为后起针法名', '后来，才渐渐有了马齿花（又叫城墙）、蜘蛛花、合下缝、串梅花等；', 'R03', 'A', '政府网站资料', '')
me('纹样', '—', '刺绣', '', '', '龙凤', '鹤庆·甸南', '袖套',
   '长衣袖套多绣龙凤', '长衣的袖套之上多绣龙凤、飞鸟、牡丹、荷花、菊花等图案；', 'R08', 'A', '媒体图/未授权', '')
me('纹样', '—', '刺绣', '', '', '牡丹／荷花／茶花', '鹤庆·甸南', '袖套、方巾',
   '牡丹、荷花见于袖套与方巾，方巾另有茶花', '腰间方巾上多绣牡丹、茶花、荷花等图案；', 'R08', 'A', '媒体图/未授权', '')
me('纹样', '—', '刺绣', '', '', '凤戏牡丹／狮子滚绣球／三叶菜', '鹤庆·甸南', '绣花鞋',
   '绣花鞋两侧取凤戏牡丹、狮子滚绣球、三叶菜、飞鸟', '绣花鞋两侧多选择凤戏牡丹、狮子滚绣球、三叶菜、飞鸟等图案', 'R08', 'A', '媒体图/未授权', '')
me('纹样', '—', '刺绣', '', '', '蝴蝶（鞋叶）', '鹤庆·甸南', '鞋叶',
   '鞋后跟杏叶形鞋叶上多绣蝴蝶', '而鞋后跟上部缀着的杏叶形状鞋叶上则多选择蝴蝶图案。', 'R08', 'A', '媒体图/未授权', '部位级证据')
me('纹样', '—', '刺绣', '', '', '鹭鸶登莲／富贵三多', '鹤庆·甸南', '刺绣',
   '鹭鸶登莲取“年年有余”，富贵三多取“多福多寿多子”', '鹭鸶登莲和富贵三多都是她极为钟爱的图案，分别代表了年年有余和多福多寿多子。',
   'R08', 'A', '媒体图/未授权', '')
me('纹样', '—', '刺绣', '', '', '桂花辫纹', '鹤庆·甸南', '云肩镶边',
   '复原云肩以桂花辫纹镶边', '这块云肩由两层荷花瓣状的绣片围成圈，固定在一个圆形波浪边的绣花衣领上，每一片花瓣上都绣满了寓意吉祥美好的图案，再以桂花辫纹样镶边，针脚精致细腻。',
   'R08', 'A', '媒体图/未授权', '云肩为 2016 年据老绣片复原')
me('纹样', '羊毛／羊皮', '—', '', '', '七星', '大理', '羊皮褂',
   '背披“七星羊皮褂”', '背披白色七星羊皮褂。', 'R05', 'A', '政府网站资料图/未授权',
   '“七星”指羊皮褂上所缀圆片之数，原文未展开')
me('纹样', '—', '—', '', '', '风花雪月（头饰意象）', '大理', '头饰',
   '头饰以上关花、下关风、苍山雪、洱海月四景作比', '而今姑娘的头饰让人一看就联想到大理的“风花雪月”四大美景。',
   'R05', 'A', '政府网站资料图/未授权', '原文只说“让人联想到”，未逐件对应；不可据此断部件')
me('纹样', '—', '挑花', '', '', '蝴蝶纹／菊花纹／梅花纹', '大理市郊', '挑花',
   '大理市郊以蝴蝶纹、菊花纹、梅花纹挑花装饰', '大理市郊白族服饰以白、蓝两色为主，用蝴蝶纹、菊花纹、梅花纹挑花纹样装饰',
   'R15', 'B', '网站图文，引用需注明', '旅游企业站点，作 B 级旁证')

# 材质与工艺
me('布料', '棉白布／棉麻混纺白布', '—', '', '', '', '大理·周城', '扎染',
   '扎染以棉白布或棉麻混纺白布为原料', '扎染一般以棉白布或棉麻混纺白布为原料，染料主要是植物蓝靛（云南民间俗称板兰根）。',
   'R01', 'A', '官方名录页，引用自由', '')
me('布料', '土布（自织）', '—', '', '', '', '大理·周城', '扎染',
   '早期用本村自织土布，今日自织者仅二三户', '以前，扎染所用的是本村或周围村庄的村民自己织造、生产的土布，现在，虽这种自织的土布已不多用',
   'R02', 'A', '转载页，引用自由', '同段记“村里共有58户织布，有450多架织机”')
me('染料', '板兰根（植物蓝靛）', '制靛', '蓝靛', '蓝', '', '大理·周城', '扎染',
   '主染料为植物蓝靛，民间俗称板兰根', '染料主要是植物蓝靛（云南民间俗称板兰根）', 'R01', 'A', '官方名录页，引用自由', '原文用“兰”字')
me('染料', '土靛（湿靛）', '木桶发酵', '', '', '', '大理·周城', '扎染',
   '本地自种自制的靛称“土靛”或“湿靛”', '周城扎染传统使用的染料，当地称为“土靛”或“湿靛”，是用村民种植的浸染植物加入各种辅料配制而成的。',
   'R02', 'A', '转载页，引用自由', '')
me('染料', '洋靛（干靛，化学染料）', '加热煮染', '', '', '', '大理·周城', '扎染',
   '民国年间洋靛进入，一次成色、缩短工期', '相对于“土靛”而言的“洋靛”指从国外进口的化学染料，又称“干靛”。', 'R02', 'A', '转载页，引用自由', '')
me('布料', '麻（丝、麻、蚕织）', '—', '', '', '', '洱海地区', '织造',
   '唐初洱海地区已有丝麻蚕织', '《西洱河风土记》载：“有丝、麻、蚕织之事，出绢、丝、布、麻，幅广七寸以下，染色有非帛。”',
   'R02', 'A', '转载页，引用自由', '古籍原文经二手引，未见原书')
me('工艺', '陶制纺轮、纺坠', '—', '', '', '', '大理·苍山马龙遗址', '纺纱',
   '新石器遗址出土纺轮纺坠 40 件，形制多样', '其中大理苍山马龙遗址中仅是陶制纺轮、纺坠就有车轮形、圆锥形、梯形、珍珠形等40件。',
   'R02', 'A', '转载页，引用自由', '考古证据，非白族文献')
me('工艺', '银（纯银）', '熔炼／压片／抽丝／制模／浇模／錾花', '', '', '', '鹤庆·新华村', '银饰锻造',
   '鹤庆银器六道主流程', '主要流程包括熔炼、压片、抽丝、制模、浇模、錾花等。', 'R04', 'A', '官方名录页，引用自由', '')
me('工艺', '银', '鎏金／错金／镶嵌／掐丝／烧蓝／点珐琅／抽丝编盘', '', '', '', '鹤庆·新华村', '银饰锻造',
   '在錾花之外另有七种装饰工艺并用', '鹤庆银器锻制技艺的特殊之处在于，汇集鎏金、错金、镶嵌、掐丝、烧蓝、点珐琅、抽丝编盘等各种工艺',
   'R04', 'A', '官方名录页，引用自由', '')
me('工艺', '银', '錾刻', '', '', '', '鹤庆·新华村', '银饰锻造',
   '錾刻讲究力度与心手合一', '其中，錾刻工艺尤为讲究，每位匠人都有自己的方法和技巧，讲求恰到好处的力度和心手合一的敲打，将各式花样印刻在银器之上。',
   'R04', 'A', '官方名录页，引用自由', '')
me('工艺', '银', '锻制', '', '', '', '鹤庆·新华村', '银饰件类',
   '器类含帽链、胸链、百家锁、手镯、戒指、耳环、银包木碗', '有壶、九龙杯、鹤阳八景酒具、手镯、戒指、项链、耳环、银包木碗、青稞酒壶、净水壶、大中小法号、唢呐、百家锁、胸佩、胸链、帽链、门环、藏刀、佛盒、寺庙宝顶等。',
   'R04', 'A', '官方名录页，引用自由', '件名即佩戴位置线索')
me('工艺', '银', '拉丝', '', '', '', '鹤庆·甸南', '三须',
   '三须由 12 条 40cm 银链并排，中部银锁、上端银鹤、下端十二生肖', '与手绢一并系配的还有用各长40厘米的12条细银链并排组合的三须。',
   'R07', 'A', '政府网站资料', '同段：这三须出自当地新华村白族匠人之手')
me('工艺', '银', '拉丝／扭丝', '', '', '', '鹤庆·甸南', '银手镯',
   '银手镯分细丝、粗丝、粗夹细三种', '银质手镯分为细丝、粗丝和粗夹细三种。', 'R07', 'A', '政府网站资料',
   '同段记细丝、粗丝的丝径与镯径')
me('工艺', '银', '空心锻制', '', '', '', '鹤庆·甸南', '坎肩纽扣',
   '坎肩用空心圆形银纽扣', '纽扣常用空心圆形银质做成。', 'R07', 'A', '政府网站资料', '')
me('刺绣', '丝线／棉线', '平绣／锁绣／打花／挑花／盘绣', '', '', '', '大理', '刺绣',
   '白族刺绣五针法，各有适用范围', '白族刺绣的针法独到，常见的刺绣针法包括平绣、锁绣、打花、挑花、盘绣等。',
   'R09', 'B', '机构网页，引用需注明', '页面本轮 503，据检索快照核对')
me('刺绣', '丝线／棉线', '连生绣（一批绣）／溶线绣／藤金绣', '', '', '', '鹤庆·甸南', '新娘装刺绣',
   '甸南以连生绣为骨架，辅以溶线绣、藤金绣', '针法：以连生绣（一批绣）为骨架，牢固不变形，适配日常活动；辅以溶线绣、藤金绣，针法繁复、立体感强。',
   'R12', 'A', '媒体图/未授权', '')
me('刺绣', '丝线', '—', '', '', '', '鹤庆·甸南', '刺绣',
   '甸南绣不追求满绣，以丝线为主、棉线为辅', '这也是甸南绣法与大理绣、彝族绣最大的差别，后两者大多追求“满绣”，即整一块满满的全绣。',
   'R08', 'A', '媒体图/未授权', '同段记丝线易断、棉线容错高')
me('刺绣', '纸样／画稿', '剪纸／绘画做底', '', '', '', '大理', '刺绣',
   '绣前以绘画或剪纸做底样', '白族刺绣绣前或是绘画或是剪纸做底，再用各色彩线配绣。', 'R09', 'B', '机构网页，引用需注明', '')
me('布扎', '布、艾蒿、香料、雄黄', '缝制填充', '', '', '十二生肖／猴／虎／狮／兔／太极／童子／金鱼／绣球／西瓜籽／花串', '剑川', '布扎',
   '《剑川县志》列端午布扎饰物名目', '端午节……剑川儿童有的手戴内装香蒿的丝绣猴、虎、狮、兔、太极、童子、金鱼、绣球、西瓜籽、花串等布扎饰物，玲珑可爱、香味扑鼻。',
   'R10', 'A', '媒体图/未授权', '县志原文经报道转引')
me('布扎', '布、香草', '缝制', '', '', '', '剑川', '布扎',
   '布扎由驱虫香囊演化，2009 年入第二批省级名录', '2009年8月，白族布扎被云南省人民政府公布列入第二批省级非物质文化遗产代表性项目保护名录。',
   'R10', 'A', '媒体图/未授权', '')
me('布料', '苎麻（经）／火草绒（纬）', '绩麻、纺线、织布', '', '', '', '鹤庆·六合彝族乡', '火草布',
   '火草布以苎麻为经、火草为纬，织者是彝族支系白依人，不是白族', '织布时，需要用韧性强的苎麻线做经线，火草线当纬线。',
   'R11', 'A（负证据）', '媒体图/未授权', '本轮纠偏项：不得写入白族织造')
me('布料', '黑丝绒／金绒／灯芯绒', '—', '', '', '', '鹤庆·甸南', '新娘装',
   '甸南帽、坎肩取黑丝绒、金绒或灯芯绒', '帽子，形如平底锅状，一般用黑色丝绒、金绒或灯芯绒做面料', 'R07', 'A', '政府网站资料', '')
me('布料', '蚕丝缎面', '—', '', '', '', '鹤庆·甸南', '新娘装',
   '甸南以蚕丝缎面为尊，内衬棉布', '面料：以蚕丝缎面为尊，内衬棉布，挺括不变形。', 'R12', 'A', '媒体图/未授权', '')
me('色名', '棉', '靛蓝染色', '靛蓝（题注 Indigofärgad）', '蓝', '', '云南', '扎染布',
   '第二件馆藏同样只记靛蓝染色', 'Ny typ av batik producerad av Baifolket i Yunnanprovinsen. Indigofärgad',
   'R13', 'A', 'CC0 1.0', '与 OB01 同批，题注仅差一字（producerad/producerat）')

# ---------------------------------------------------------------- process steps
P = []
def ps(theme, theme_name, no, step, detail, quote, sid, place, tool, diagram, img, grade, note=''):
    P.append(dict(theme=theme, theme_name=theme_name, step_no=no, step_name=step, detail=detail,
                  quote_original=quote, source_id=sid, place=place, tool=tool,
                  diagram_ref=diagram, image_ref=img, evidence_grade=grade, note=note))

T1, T1N = 'T1', '扎染工艺全流程（周城／喜洲）'
ps(T1, T1N, 1, '画刷图案', '在白布上刷印设计好的纹样稿，作为扎花依据',
   '扎染的主要步骤有画刷图案、绞扎、浸泡、染布、蒸煮、晒干、拆线、碾布等，技术关键是绞扎手法和染色技艺，染缸、染棒、晒架、石碾等是扎染的主要工具。',
   'R01', '大理·周城', '刷子、模板', '步骤 1/8（名录总述）', '', 'A', '名录只列步骤名，未展开操作细节')
ps(T1, T1N, 2, '绞扎（扎花）', '折、叠、挤、缝、卷、撮，把图案部位缝紧成疙瘩',
   '扎花是用手工缝扎布料的工序，即用折、叠、挤、缝、卷、撮等方法在白布上扎出各种花纹图案。',
   'R02', '大理·周城', '针、线', '步骤 2/8，见 OB01／OB02 成品对照', '2012.02.0001.jpg', 'A', '漏扎、错扎、多扎均影响成形；未扎紧则纹样不清晰')
ps(T1, T1N, 3, '浸泡', '扎好的布先浸水，使纤维吸水便于上染匀',
   '染料配好后，就可将浸泡过的布拧干放入染缸中浸染。', 'R02', '大理·周城', '木盆', '步骤 3/8', '', 'A', '')
ps(T1, T1N, 4, '发缸配染料', '第一次配料称“发缸”，掌缸人按色深配靛与辅料',
   '第一次配放染料，民间称为“发缸”，掌握配料多少、负责添放原料的人称为“掌缸人”。',
   'R02', '大理·周城', '木染缸、染棒、土靛、辅料', '步骤 4/8', '', 'A', '')
ps(T1, T1N, 5, '浸染（冷染）', '土靛冷染，滤水晾晒后再浸，反复数次定深浅',
   '用土靛染布，需用冷染的方法。', 'R02', '大理·周城', '大染缸、染棒', '步骤 5/8', '', 'A',
   '同段：“染过一遍后，要滤水、晾晒，然后又再一次浸染，根据布料需要的颜色深浅度，反复浸染数次。”')
ps(T1, T1N, 6, '蒸煮', '名录所列工序之一，用于固色',
   '扎染的主要步骤有画刷图案、绞扎、浸泡、染布、蒸煮、晒干、拆线、碾布等', 'R01', '大理·周城', '灶、锅',
   '步骤 6/8', '', 'A', '名录未说明蒸煮时长与温度')
ps(T1, T1N, 7, '晒干', '出缸后晾晒氧化、定色',
   '染过一遍后，要滤水、晾晒，然后又再一次浸染', 'R02', '大理·周城', '晒架（木棍、竹杆或钢材搭成）',
   '步骤 7/8', '', 'A', '')
ps(T1, T1N, 8, '拆线', '把扎花时的缝线拆掉，花纹显现；须细心，拆破即废',
   '浸染后的布料，晾干后就可以拆线了。拆线就是将扎花时缝、扎过的地方的线拆掉，使图案花纹显现出来。',
   'R02', '大理·周城', '拆线针（手拆）', '步骤 8/8', '', 'A', '多由熟悉扎花的妇女担任')
ps(T1, T1N, 9, '漂洗、脱水', '清水漂去浮色，漂洗程度按所需深浅控制',
   '漂洗就是将浸染后拆线的布料放在水中清洗。', 'R02', '大理·周城', '木缸或水泥水池', '补充工序 9',
   '', 'A', '今有脱水机、烘干机替代人工晾晒')
ps(T1, T1N, 10, '碾布（后道）', '石碾压平布面；今以烫平机取代',
   '过去，漂洗、晾干后的扎染布料，要用石碾压平整。现在，这种方法已不多用，扎染厂则用烫平机取代了石碾。',
   'R02', '大理·周城', '石碾／烫平机', '补充工序 10', '', 'A', '')

T2, T2N = 'T2', '织布与麻、毡（含非白族对照）'
ps(T2, T2N, 1, '自织土布', '周城解放初 58 户织布、450 余架织机，土布供染布与服饰局部',
   '据统计，解放初，村里共有58户织布，有450多架织机。', 'R02', '大理·周城', '织机', '织布 1', '', 'A',
   '今仅二三户老妇仍用古织机，土布只作服饰局部装饰')
ps(T2, T2N, 2, '采火草／割苎麻', '火草布第一步：山野采火草、割苎麻',
   '制作火草衣工序复杂，先后要经过采火草、搓火草线、割苎麻、剥麻皮、绩麻、纺线、染线、纺纱、织布、制衣等20多道工序。',
   'R11', '鹤庆·六合彝族乡', '—', '火草布 1/10', '', 'A（负证据）', '彝族支系白依人技艺，非白族')
ps(T2, T2N, 3, '剥麻皮、绩麻', '剥苎麻皮抽细长纤维，绩接成纱',
   '彝族白依人围坐剥苎麻皮，抽成细长的麻纤维。', 'R11', '鹤庆·六合彝族乡', '手', '火草布 2/10', '', 'A（负证据）',
   '图注原文')
ps(T2, T2N, 4, '搓火草线', '剥火草叶背绒，手搓捻成线',
   '剥离火草叶背后的火草绒，用手搓捻成线。', 'R11', '鹤庆·六合彝族乡', '手', '火草布 3/10', '', 'A（负证据）', '图注原文')
ps(T2, T2N, 5, '纺线、染线、纺纱', '麻线与火草线分别纺、染',
   '先后要经过采火草、搓火草线、割苎麻、剥麻皮、绩麻、纺线、染线、纺纱、织布、制衣等20多道工序。',
   'R11', '鹤庆·六合彝族乡', '纺轮／纺车', '火草布 4/10', '', 'A（负证据）', '')
ps(T2, T2N, 6, '织布（麻经火草纬）', '苎麻线作经、火草线作纬，上机织成',
   '搓制完成的火草线质地柔软且韧性不足，无法直接上机织布。织布时，需要用韧性强的苎麻线做经线，火草线当纬线。',
   'R11', '鹤庆·六合彝族乡', '织机', '火草布 5/10', '', 'A（负证据）', '')
ps(T2, T2N, 7, '制衣与配饰', '火草布可制衣、挎包、头巾、配饰',
   '火草布经裁剪、缝制，不仅能做成传统的火草衣，还可以制作成彝族白依人的挎包、头巾、配饰等生活实用物件。',
   'R11', '鹤庆·六合彝族乡', '针线', '火草布 6/10', '', 'A（负证据）', '')

T3, T3N = 'T3', '刺绣针法与纹样（甸南／大理）'
ps(T3, T3N, 1, '做底', '绘画或剪纸做底样，再配色线',
   '白族刺绣绣前或是绘画或是剪纸做底，再用各色彩线配绣。', 'R09', '大理', '纸样、画笔', '刺绣 1/6', '', 'B',
   '据检索快照，页面本轮 503')
ps(T3, T3N, 2, '平绣', '用于小面积，如鞋面',
   '平绣主要用于绣制面积比较小的东西，如鞋面之类', 'R09', '大理', '绣花针、花绷', '刺绣 2/6', '', 'B', '')
ps(T3, T3N, 3, '锁绣', '用于勾勒物象轮廓',
   '而锁绣则比较适合于绣制物象的轮廓', 'R09', '大理', '绣花针', '刺绣 3/6', '', 'B', '')
ps(T3, T3N, 4, '打花（打籽）', '表现动物眼睛与花蕊',
   '打花多用于表现动物的眼睛和各种花朵的花蕊，效果活灵活现，生动逼真', 'R09', '大理', '绣花针', '刺绣 4/6', '', 'B', '')
ps(T3, T3N, 5, '挑花', '多用于衣角与背面',
   '挑花多用于绣衣角和背面之处', 'R09', '大理', '绣花针', '刺绣 5/6', '', 'B', '')
ps(T3, T3N, 6, '盘绣', '针脚分明暗，轮廓突出有浮雕感',
   '盘绣则因针脚分明暗两部分，绣出的纹饰轮廓突出、立体感较强，纹样具有浮雕效果，广受人们喜爱。', 'R09', '大理', '绣花针、捻线',
   '刺绣 6/6', '', 'B', '')
ps(T3, T3N, 7, '连生绣（一批绣）／溶线绣／藤金绣', '甸南新娘装的骨架针法与两种辅针',
   '针法：以连生绣（一批绣）为骨架，牢固不变形，适配日常活动；辅以溶线绣、藤金绣，针法繁复、立体感强。',
   'R12', '鹤庆·甸南', '绣花针', '甸南针法', '', 'A', '甸南与大理绣、彝族绣之别在于不追求满绣')

T4, T4N = 'T4', '布扎（剑川）'
ps(T4, T4N, 1, '配香料', '艾蒿、香料、雄黄缝入布囊随身佩戴，后演为布扎',
   '人们把艾蒿、香料、雄黄等中草药缝在布囊内随身佩戴，后来逐渐演变成布扎工艺品', 'R10', '剑川', '布、香料', '布扎 1/3', '', 'A', '')
ps(T4, T4N, 2, '缝制成型', '按生肖、人物、花果等题材缝制成小件',
   '选取题材多为十二生肖、白族民间传说、历史人物和代表吉祥如意的物品', 'R10', '剑川', '针线', '布扎 2/3', '', 'A', '')
ps(T4, T4N, 3, '佩戴与悬挂', '端午给儿童佩戴；迁居悬“八卦”求平安',
   '搬新家时，人们喜欢在家中悬挂“八卦”以求家宅平安；年轻女孩有了意中之人，也会通过赠送荷包等小件布扎表白心意。',
   'R10', '剑川', '—', '布扎 3/3', '', 'A', '')

T5, T5N = 'T5', '银饰锻造（鹤庆新华村）'
ps(T5, T5N, 1, '熔炼', '纯银为主料，先熔炼',
   '主要流程包括熔炼、压片、抽丝、制模、浇模、錾花等。', 'R04', '鹤庆·新华村', '炉、坩埚', '银饰 1/7', '', 'A', '')
ps(T5, T5N, 2, '压片', '锻打成片料，供錾刻与成型',
   '主要流程包括熔炼、压片、抽丝、制模、浇模、錾花等。', 'R04', '鹤庆·新华村', '砧、锤', '银饰 2/7', '', 'A', '')
ps(T5, T5N, 3, '抽丝', '拉制银丝，供扭丝、编盘、三须链',
   '当地艺人用纯银为主料，以镂雕和纯银抽丝编盘工艺相结合，根据所需制品形态、规格进行锻制加工。',
   'R04', '鹤庆·新华村', '拉丝板', '银饰 3/7', '', 'A', '')
ps(T5, T5N, 4, '制模／浇模', '按器形制模浇铸坯件',
   '主要流程包括熔炼、压片、抽丝、制模、浇模、錾花等。', 'R04', '鹤庆·新华村', '模具', '银饰 4/7', '', 'A', '')
ps(T5, T5N, 5, '錾花', '錾刻花样，力度与手感为关键技术',
   '其中，錾刻工艺尤为讲究，每位匠人都有自己的方法和技巧，讲求恰到好处的力度和心手合一的敲打，将各式花样印刻在银器之上。',
   'R04', '鹤庆·新华村', '錾子、锤', '银饰 5/7', '', 'A', '')
ps(T5, T5N, 6, '装饰工艺并施', '鎏金、错金、镶嵌、掐丝、烧蓝、点珐琅、抽丝编盘',
   '鹤庆银器锻制技艺的特殊之处在于，汇集鎏金、错金、镶嵌、掐丝、烧蓝、点珐琅、抽丝编盘等各种工艺，在小小的方寸间，将各式花样印刻在银器之上。',
   'R04', '鹤庆·新华村', '—', '银饰 6/7', '', 'A', '')
ps(T5, T5N, 7, '成器与佩戴', '帽链、胸链、百家锁、三须、手镯分别对应头部、胸前、腰间',
   '有壶、九龙杯、鹤阳八景酒具、手镯、戒指、项链、耳环、银包木碗、青稞酒壶、净水壶、大中小法号、唢呐、百家锁、胸佩、胸链、帽链、门环、藏刀、佛盒、寺庙宝顶等。',
   'R04', '鹤庆·新华村', '—', '银饰 7/7', '', 'A',
   '佩戴位置的直接记述见 R07（三须、帽花）与 R05（领褂纽扣挂三须或五须银链）')

# ---------------------------------------------------------------- objects
O = []
def ob(oid, inst, no, name, otype, cap, mat, dim, date_place, pattern, part, isrc, ifile,
       page, lic, lclass, grade, note):
    O.append(dict(object_id=oid, institution=inst, collection_no=no, object_name=name,
                  object_type=otype, caption_original=cap, material=mat, dimensions=dim,
                  date_place=date_place, pattern=pattern, part=part, image_source=isrc,
                  image_file=ifile, page_url=page, license=lic, license_class=lclass,
                  evidence_grade=grade, note=note))

SMVK = 'Statens museer för världskultur / 民族志博物馆（斯德哥尔摩）'
ob('OB01', SMVK, '2012.02.0001', '白族扎染布（方巾，中心团花）', '织物/扎染',
   'Ny typ av batik producerat av Baifolket i Yunnanprovinsen. Indigofärgad.',
   '未标注（题注记靛蓝染色）', '未标注', 'China / Bai / Yunnan；采集年未标',
   '（判读）中心为重瓣团花，四角与外框为连续小簇纹，蓝白二色；机构题注未给纹样名',
   '整幅方巾', 'Europeana / SMVK', 'images/2012.02.0001.jpg',
   'https://www.europeana.eu/item/91608/SMVK_VKM_objekt_2403125', 'CC0 1.0', 'CC0', 'A',
   '题注明标 Bai People，是海外馆藏中少见的明确族属；机构用词为 batik，实际为扎染（绞缬）')
ob('OB02', SMVK, '2012.02.0002', '白族扎染布（方巾，满地小团花）', '织物/扎染',
   'Ny typ av batik producerad av Baifolket i Yunnanprovinsen. Indigofärgad',
   '未标注（题注记靛蓝染色）', '未标注', 'China / Bai / Yunnan；采集年未标',
   '（判读）满地规则排列的圆形小团花，边饰两道细带；机构题注未给纹样名',
   '整幅方巾', 'Europeana / SMVK', 'images/2012.02.0002.jpg',
   'https://www.europeana.eu/item/91608/SMVK_VKM_objekt_2403126', 'CC0 1.0', 'CC0', 'A',
   '与 OB01 同批；题注 producerad/producerat 仅差一词')
ob('OB03', SMVK, '1986.16.0001', '蓝色斜襟上衣', '服饰/上衣',
   'Rak klädnad av klarblått, kypertvävt bomullstyg. Jackans högra framstycke är avskuret under ärmhålan. Låg ståndkrage och sned knäppning, Dekorerad i övre delen av vänster framstycke med applikation i svart och turkos samt mönstervävt, rosa band.',
   '棉（kypertvävt bomullstyg，斜纹棉布）', '未标注', 'China；入藏 1986',
   '（判读）袖口红黑白织带、左襟黑青贴花与粉色织带；器身素蓝',
   '上衣（斜襟、立领、袖口）', 'Europeana / SMVK', 'images/1986.16.0001.jpg',
   'https://www.europeana.eu/item/91619/SMVK_EM_objekt_1219630', 'CC0 1.0', 'CC0', 'B',
   '题注只写 China，未标族属；形制与白族斜襟上衣相符，引用时须写“题注未标族属”')
ob('OB04', SMVK, '1986.16.0003', '黑绒平绣围腰', '服饰/围腰',
   'Förkläde av svart sammet och en bred bård nedtill samt längs kanterna. Den breda nedre bården består av ett plattsömsbroderi med rosa, gult och orange blommor kantat med mönstervävda band.',
   '黑丝绒（sammet）＋棉布里；绣线', '未标注（题注：宽度未含系带量）', 'China；入藏 1986',
   '（判读）下缘宽花边：平绣折枝花（粉、黄、橙）＋红绿几何织带两层；主体素黑绒',
   '围腰（下缘花边、系带）', 'Europeana / SMVK', 'images/1986.16.0003.jpg',
   'https://www.europeana.eu/item/91619/SMVK_EM_objekt_1219578', 'CC0 1.0', 'CC0', 'B',
   '题注未标族属；与白族围腰“黑绒底＋平绣花边＋织带镶边”的通行做法高度相符，需回馆核对')
ob('OB05', SMVK, '1986.16.0004', '挑花头带（附红蓝格布衬）', '服饰/头饰',
   'En huvudbonad i form av ett avlångt band, med mönster i rosa och grönt sytt i ryateknik. på baksidan ett röd- och blårutigt, glest vävt tyg vars fransade kanter sticker fram. Huvudbonaden är vadderad och i ena kortsidan sitter en lång, vit frans.',
   '棉／毛（题注未标纤维）；内填絮', '未标注', 'China；入藏 1986',
   '（判读）正面粉绿图案为绒绣（rya 技法），反面红蓝格稀织布、白流苏；标签 1986.16.4 可见',
   '头饰（额带、流苏）', 'Europeana / SMVK', 'images/1986.16.0004_alt.jpg',
   'https://www.europeana.eu/item/91619/SMVK_EM_objekt_1219557', 'CC0 1.0', 'CC0', 'B',
   '正反两面同拍；题注未标族属')
ob('OB06', SMVK, '1986.16.0008', '方形满绣荷包（附三枚三角坠）', '服饰/佩件',
   'En kvadratiskt sydd väska av bomulltyg monterad på hård kärna. På ena sidan blått bomullstyg med maskinbroderi i vit sytråd. Andra sidan täcks av ett tätt plattsömsbroderi i främst rött, rosa, svart och grönt.',
   '棉布、硬衬；丝棉绣线', '未标注', 'China；入藏 1986',
   '（判读）正面满地平绣（红、粉、黑、绿），下方垂三枚三角绣坠与流苏；背面白地机绣',
   '佩件（荷包、流苏坠）', 'Europeana / SMVK', 'images/1986.16.0008_alt2.jpg',
   'https://www.europeana.eu/item/91619/SMVK_EM_objekt_1219561', 'CC0 1.0', 'CC0', 'B',
   '平绣密度与配色可作“满绣/非满绣”对照；题注未标族属')

SONS = 'Shoes or no shoes（比利时）'
ob('OB07', SONS, 'europeana_fashion_144', '白族女绣花鞋（红绸）', '服饰/鞋',
   'Red silk with silk embroidery, multi layered cloth outsole.', '红绸面、丝绣线、多层布底', '未标注',
   'Bai Tribe；采集地未标', '（题注未描述纹样，仅记材质工艺）', '鞋面、鞋底', 'Europeana / SONS', '',
   'https://www.europeana.eu/item/2048222/europeana_fashion_144', 'In Copyright', 'InC', 'B',
   '仅可用元数据，图片不可转载')
ob('OB08', SONS, 'europeana_fashion_131', '白族女绣花鞋（红绸，布底）', '服饰/鞋',
   'Red silk, silk embroidery, cloth soles.', '红绸、丝绣、布底', '未标注', 'Bai Zu Tribe',
   '（题注未描述纹样）', '鞋面、鞋底', 'Europeana / SONS', '',
   'https://www.europeana.eu/item/2048222/europeana_fashion_131', 'In Copyright', 'InC', 'B', '仅元数据')
ob('OB09', SONS, 'europeana_fashion_141', '白族女绣花鞋（紫棉）', '服饰/鞋',
   'Purple cotton, silk embroidery, cloth soles.', '紫棉布、丝绣、布底', '未标注', 'Bai Zu Tribe',
   '（题注未描述纹样）', '鞋面', 'Europeana / SONS', '',
   'https://www.europeana.eu/item/2048222/europeana_fashion_141', 'In Copyright', 'InC', 'B',
   '紫棉地是色名与材质的组合证据')
ob('OB10', SONS, 'europeana_fashion_133', '白族女绣花鞋（平莲）', '服饰/鞋',
   'Silk embroidery on red silk, multi layered cloth sole.', '红绸、丝绣、多层布底', '未标注',
   'Bai Zu Tribe（题注作 flat lotus）', '题注称 flat lotus（平莲），未展开', '鞋面', 'Europeana / SONS', '',
   'https://www.europeana.eu/item/2048222/europeana_fashion_133', 'In Copyright', 'InC', 'B',
   '“flat lotus”为机构自造英文词，未回译中文名，不作纹样名使用')
ob('OB11', SONS, 'europeana_fashion_175', '白族儿童鞋（带套鞋）', '服饰/鞋',
   "Purl thread embroidered cloth upper, multi layered cloth sole.", '布面、金属丝线（purl）绣、多层布底',
   '未标注', 'Gorro Bai Tribe', '（题注未描述纹样）', '童鞋、套鞋', 'Europeana / SONS', '',
   'https://www.europeana.eu/item/2048222/europeana_fashion_175', 'In Copyright', 'InC', 'B',
   '唯一儿童鞋条目；“Gorro”疑为西班牙语帽，题注用词不一致')
ob('OB12', SONS, 'europeana_fashion_1478', '白族草鞋（framer straw sandals）', '服饰/鞋',
   'Bai tribe - Framers straw sandals.', '草（题注未细分）', '未标注', 'Bai tribe；疑“Farmer”误拼',
   '（题注无描述）', '鞋', 'Europeana / SONS', '',
   'https://www.europeana.eu/item/2048222/europeana_fashion_1478', 'In Copyright', 'InC', 'B',
   '题注拼写有误（Framers），照录')

# ---- 本轮新增实物：Commons 馆藏影像（省博／民博／大阪民博／普洱市博／East-West Center）
ob('OB13', 'East-West Center（夏威夷）', '未标注（Commons 影像）', '白族背婴带', '服饰/背被',
   'Bai baby carrier from Yunnan, China, cotton, horse hair and felt, 20th century, East-West Center',
   '棉、马尾、毡', '未标注', '云南；20 世纪',
   '（判读）红地满绣团花与卷草，中袋为彩色几何织锦；垂带同绣',
   '背被（整器）', 'Commons（CC0）', 'commons/0010.jpg',
   'https://commons.wikimedia.org/wiki/File:Bai_baby_carrier_from_Yunnan,_China,_East-West_Center.JPG',
   'CC0 1.0', 'CC0', 'A', '题注给全三种材质，是本轮背被类最完整的材质证据')
ob('OB14', '云南省博物馆', '未标注（馆方未公开编号）', '白族背孩带', '服饰/背被',
   'Bai child carrier. Clothing in the Yunnan Provincial Museum, Kunming, Yunnan, China.',
   '未标注（画面为布地刺绣）', '未标注', '云南；年代未标注',
   '（判读）黑地彩绣，中心团花＋四周八瓣对称，展签可见“白族背孩带”字样',
   '背被（整器）', 'Commons / 云南省博展厅', 'commons/0011.jpg',
   'https://commons.wikimedia.org/wiki/File:Bai_child_carrier_-_Yunnan_Provincial_Museum_-_DSC02169.JPG',
   'Public domain', 'PD', 'A', '作品本身释出公有领域；馆藏号未见')
ob('OB15', '云南省博物馆', '未标注（馆方未公开编号）', '白族扎染布（一）', '织物/扎染',
   'Bai fabric, tie-dyed. Clothing in the Yunnan Provincial Museum, Kunming, Yunnan, China.',
   '棉（题注未标，据布面判断待核）', '未标注', '云南；年代未标注',
   '（判读）深蓝地白花，主纹为折枝花簇与几何带；馆方题注未给纹样名',
   '整幅', 'Commons / 云南省博展厅', 'commons/0012.jpg',
   'https://commons.wikimedia.org/wiki/File:Bai_fabric,_tie-dyed_-_Yunnan_Provincial_Museum_-_DSC02211.JPG',
   'Public domain', 'PD', 'A', '同一展柜三连拍之一')
ob('OB16', '云南省博物馆', '未标注（馆方未公开编号）', '白族扎染布（二）', '织物/扎染',
   'Bai fabric, tie-dyed. Clothing in the Yunnan Provincial Museum, Kunming, Yunnan, China.',
   '棉（待核）', '未标注', '云南；年代未标注',
   '（判读）展柜全景：蓝白扎染衣、包与方巾并置，可见整幅与成衣两种用法',
   '整幅／成衣', 'Commons / 云南省博展厅', 'commons/0013.jpg',
   'https://commons.wikimedia.org/wiki/File:Bai_fabric,_tie-dyed_-_Yunnan_Provincial_Museum_-_DSC02212.JPG',
   'Public domain', 'PD', 'A', '')
ob('OB17', '云南省博物馆', '未标注（馆方未公开编号）', '白族扎染布（三，细节）', '织物/扎染',
   'Bai fabric, tie-dyed. Clothing in the Yunnan Provincial Museum, Kunming, Yunnan, China.',
   '棉（待核）', '未标注', '云南；年代未标注',
   '（判读）绳纹与同心圆点阵，可见扎结留下的放射与冰裂',
   '局部（色晕／冰纹）', 'Commons / 云南省博展厅', 'commons/0014.jpg',
   'https://commons.wikimedia.org/wiki/File:Bai_fabric,_tie-dyed_-_Yunnan_Provincial_Museum_-_DSC02213.JPG',
   'Public domain', 'PD', 'A', '扎结工艺的直接物证')
ob('OB18', '云南民族博物馆', '未标注（馆方未公开编号）', '白族绣花女服', '服饰/上衣',
   'Bai woman embroidered clothes. Clothing exhibited in the Yunnan Nationalities Museum, Kunming, Yunnan, China.',
   '布（题注未细分）', '未标注', '云南；年代未标注',
   '（判读）立领、袖口彩条、黑地围腰、蓝裤；胸前与袖口为平绣花边',
   '上衣、围腰、袖口', 'Commons / 民博展厅', 'commons/0016.jpg',
   'https://commons.wikimedia.org/wiki/File:Bai_woman_embroidered_clothes_-_Yunnan_Nationalities_Museum_-_DSC04341.JPG',
   'Public domain', 'PD', 'A', '整器形制参照，可作绘图基准之一')
ob('OB19', '云南民族博物馆', '未标注（馆方未公开编号）', '白族麻布贝壳饰女服', '服饰/上衣',
   'Bai woman hemp, shell-ornamented clothes. Clothing exhibited in the Yunnan Nationalities Museum, Kunming, Yunnan, China.',
   '麻（hemp）、贝壳', '未标注', '云南；年代未标注',
   '（判读）麻布地，前襟与袖以贝壳缀饰成行；围腰为深色织锦',
   '上衣（前襟、袖）、围腰', 'Commons / 民博展厅', 'commons/0017.jpg',
   'https://commons.wikimedia.org/wiki/File:Bai_woman_hemp%2C_shell-ornamented_clothes_-_Yunnan_Nationalities_Museum_-_DSC04339.JPG',
   'Public domain', 'PD', 'A', '麻布＋贝壳的组合，是白族早期服饰材质的重要实物')
ob('OB20', '云南民族博物馆', '未标注（馆方未公开编号）', '白族扭丝银手镯（一对）', '银饰/手镯',
   'Bai silver bracelets. Jewelry in the Yunnan Nationalities Museum, Kunming, Yunnan, China.',
   '银', '未标注（展签未见尺寸）', '云南；年代未标注',
   '（判读）整器扭丝成麻花状，四只成对陈列；展签“白族扭丝银手镯 / The Bai twisted silver bracelets”',
   '手镯（腕）', 'Commons / 民博展厅', 'commons/0035.jpg',
   'https://commons.wikimedia.org/wiki/File:Bracelet_-_Yunnan_Nationalities_Museum_-_DSC04192.JPG',
   'Public domain', 'PD', 'A', '与鹤庆“细丝／粗丝／粗夹细”三种丝径的说法可对照')
ob('OB21', '私人藏品（Commons 上传）', '未标注', '白族绣花缎领（领花）', '服饰/领饰',
   'Embroidered satin collar Bai Dali, Yunnan 2nd half of the 20th century',
   '缎（satin）、丝线', '未标注', '大理；20 世纪后半叶',
   '（判读）如意云头式圆领，五片花瓣状绣片相连，粉地彩绣花卉，下缀黄绿粉三色流苏',
   '领（领花）', 'Commons（CC0）', 'commons/0058.jpg',
   'https://commons.wikimedia.org/wiki/File:Embroidered_satin_collar.jpg',
   'CC0 1.0', 'CC0', 'A', '唯一给出年代与地点的领花实物；"collar"对应白族“领花”')
ob('OB22', '云南民族博物馆', '未标注（馆方未公开编号）', '白族绣花背被', '织物/背被',
   'Bai embroidered baby-carrying quilt. Fabric exhibited in the Yunnan Nationalities Museum, Kunming, Yunnan, China.',
   '布、丝线（题注未细分）', '未标注', '云南；年代未标注',
   '（判读）红地中心团花＋四周菱形格填花，边缘为深色宽边；下方有馆方说明牌',
   '背被（正面绣片）', 'Commons / 民博展厅', 'commons/0060.jpg',
   'https://commons.wikimedia.org/wiki/File:Fabric_-_Yunnan_Nationalities_Museum_-_DSC04141.JPG',
   'Public domain', 'PD', 'A', '背被绣片的核心参照')
ob('OB23', '云南民族博物馆', '未标注（馆方未公开编号）', '白族扎染方巾', '织物/扎染',
   'Bai tie-dyed cloth. Fabric exhibited in the Yunnan Nationalities Museum, Kunming, Yunnan, China.',
   '棉（待核）', '未标注', '云南；年代未标注',
   '（判读）蓝地白花：中心团花＋四角蝶形＋四周连续卷草边框',
   '整幅（方巾）', 'Commons / 民博展厅', 'commons/0064.jpg',
   'https://commons.wikimedia.org/wiki/File:Fabric_-_Yunnan_Nationalities_Museum_-_DSC04145.JPG',
   'Public domain', 'PD', 'A', '与 SMVK 2012.02.0001 同为“中心团花＋边框”构图，可互证')
ob('OB24', '国立民族学博物馆（大阪）', '2001 年采集（馆藏号未公开）', '白族老男装与已婚青年女装', '服饰/成套',
   '国立民族学博物館（大阪） 老年男性と既婚若年女性の服装（中国、ペー（白）族、2001年収集）',
   '布（题注未细分）', '未标注', '云南；2001 年采集',
   '（判读）男装青蓝对襟上衣＋长裤；女装白上衣、红黑坎肩、深色围腰与绣花头饰',
   '男装（上衣、裤）、女装（上衣、坎肩、围腰、头饰）', 'Commons / 民博（大阪）展陈', 'commons/0120.jpg',
   'https://commons.wikimedia.org/wiki/File:National_Museum_of_Ethnology,_Osaka_-_Costumes_of_old_man_and_married_young_woman_-_Bai_people_in_China_-_Collected_in_2001.jpg',
   'CC BY-SA 3.0', 'CC-BY-SA', 'A', '海外第二家明确标 Bai 的馆藏；题注日文“ペー（白）族”')
ob('OB25', '普洱市博物馆', '未标注（Commons 影像）', '白族男装（展陈）', '服饰/男装',
   '普洱市博物馆收藏的少数民族服饰（文件名：普洱市博物馆-序厅-白族男装）',
   '布（题注未细分）', '未标注', '普洱；年代未标注',
   '（判读）白长袍、黑坎肩、彩绣胸襟与腰带，头缠白巾',
   '男装（整体）', 'Commons（CC BY-SA 4.0）', 'commons/0204.jpg',
   'https://commons.wikimedia.org/wiki/File:普洱市博物馆-序厅-白族男装.jpg',
   'CC BY-SA 4.0', 'CC-BY-SA', 'B', '族属仅见于文件名，题注只写“少数民族服饰”，须回馆核对')
ob('OB26', '大理白族自治州博物馆', '未标注（馆方页面未列编号）', '战国铜卷布轴（椱）', '纺织工具',
   '杆作长条形，中间凹陷呈槽，其中有隔梁一道，两端呈叉形，为纺织工具，汉代称为“椱”。',
   '青铜', '通长19.6厘米、通宽2厘米', '祥云县大波那木椁墓出土；战国',
   '（判读）长条杆形，中段凹槽带隔梁，两端叉形', '织机部件（卷布轴）',
   '大理州博物馆官网·鉴赏', '', 'http://www.dlzbwg.cn/appreciation.go',
   '未声明许可（馆方网站图文）', 'unknown', 'A',
   '本轮唯一从国内馆方接口取到的纺织类实物，尺寸与出土地为馆方原文')

# ---------------------------------------------------------------- literature
LIT = [
    dict(record_id='LIT01', branch='大理白族（周城）', place='大理市喜洲镇周城村', family_id='扎染与靛蓝',
         author='董秀团', title='大理周城白族的扎染工艺', publisher='中国民俗网（中国非物质文化遗产网转载）',
         year='2009', url='https://www.ihchina.cn/news_1_details/11139.html', access='公开无登录',
         quote='扎染工艺主要有扎花、浸染、漂晾三道工序。',
         note='本轮工序与纹样名的主干文献；作者单位未在页面标注'),
    dict(record_id='LIT02', branch='大理白族（周城）', place='周城', family_id='扎染与靛蓝',
         author='金少萍', title='白族扎染——从传统到现代', publisher='（专著，经 LIT01 转引）',
         year='—', url='', access='未见原书',
         quote='一为蝴蝶象征多子和生命繁衍，二为蝴蝶是美丽的化身，三为蝴蝶是忠贞爱情的象征，四为花与蝶的共生。',
         note='蝴蝶母题四种解释的原始出处，仅据转引，未核原书'),
    dict(record_id='LIT03', branch='白族（洱海地区）', place='洱海地区', family_id='织造',
         author='（唐）樊绰', title='蛮书 卷七', publisher='（古籍，经 LIT01 转引）', year='唐',
         url='https://www.ihchina.cn/news_1_details/11139.html', access='未见原书',
         quote='锦文颇有密致奇采，亦有刺绣。', note='南诏丝织与刺绣的早期记载'),
    dict(record_id='LIT04', branch='白族（洱海地区）', place='洱海地区', family_id='织造',
         author='（唐）佚名', title='西洱河风土记', publisher='（古籍，经 LIT01 转引）', year='唐初',
         url='https://www.ihchina.cn/news_1_details/11139.html', access='未见原书',
         quote='有丝、麻、蚕织之事，出绢、丝、布、麻，幅广七寸以下，染色有非帛。', note='唐初纺织品类与幅宽的记载'),
    dict(record_id='LIT05', branch='白族（剑川）', place='剑川县', family_id='布扎',
         author='剑川县志编纂委员会', title='剑川县志', publisher='（县志，经云南宣传网转引）', year='—',
         url='https://www.ynxc.gov.cn/html/2025/whxdfocus_0211/3019847.html', access='未见原书',
         quote='端午节……剑川儿童有的手戴内装香蒿的丝绣猴、虎、狮、兔、太极、童子、金鱼、绣球、西瓜籽、花串等布扎饰物，玲珑可爱、香味扑鼻。',
         note='布扎饰物名目的唯一方志依据'),
    dict(record_id='LIT06', branch='白族（鹤庆）', place='鹤庆县新华村', family_id='银饰锻造',
         author='鹤庆县志编纂委员会', title='鹤庆县志', publisher='（县志，经中国非物质文化遗产网转引）',
         year='—', url='https://www.ihchina.cn/project_details/14338', access='未见原书',
         quote='屯军中有善冶炼和以铜、银加工器具者。村民又习之，诸技艺均能，世代传袭。',
         note='新华村银器技艺来源的核心文献依据（r19 已引，本轮沿用并补证器类）'),
    dict(record_id='LIT07', branch='白族（大理）', place='大理', family_id='织造',
         author='郑回（撰）', title='南诏德化碑', publisher='（碑刻，经 LIT01 转引）', year='唐',
         url='https://www.ihchina.cn/news_1_details/11139.html', access='未见原碑',
         quote='大利流波濯锦', note='喜洲（大厘城）为织锦城的碑刻旁证'),
    dict(record_id='LIT08', branch='白族（鹤庆甸南）', place='鹤庆县金墩乡', family_id='刺绣',
         author='（未署名）', title='甸南白族新娘装及其特点', publisher='鹤庆县人民政府',
         year='2020', url='https://www.heqing.gov.cn/hqxrmzf/c102552/pc/content/1982704327012225024/content_1982704327012225024.html',
         access='公开无登录',
         quote='围腰长且大，它以一块下宽上窄的扇形黑绸为面料，长72厘米，上口宽72厘米，下口宽96厘米',
         note='尺寸数据的政府出处；与实物核对时以本表为准，勿再推算'),
]

def write_csv(name, rows, fields=None):
    if not rows:
        return
    fields = fields or list(rows[0].keys())
    with (HERE / name).open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))

# ---------------- 本轮新增：Commons 馆藏影像与大理州博物馆藏品 API ----------------
SOURCES += [
    dict(source_id='R17', family_id='海外馆藏', source_layer='博物馆影像（Commons 公有领域）',
         publisher='云南省博物馆（Commons 用户上传展品照）', author='Gary Lee Todd',
         title='Bai fabric, tie-dyed / Bai child carrier — Yunnan Provincial Museum', published_at='2017',
         source_url='https://commons.wikimedia.org/wiki/File:Bai_fabric,_tie-dyed_-_Yunnan_Provincial_Museum_-_DSC02211.JPG',
         place='昆明·云南省博物馆', branch_scope='白族', evidence_type='object photo',
         access='公开；PD（作者释出公有领域）', rights_status='Public domain',
         notes='省博展厅实拍：白族扎染布三幅、白族背孩带一件；画面含馆方说明牌'),
    dict(source_id='R18', family_id='海外馆藏', source_layer='博物馆影像（Commons 公有领域）',
         publisher='云南民族博物馆（Commons 用户上传展品照）', author='Gary Lee Todd',
         title='Bai woman embroidered clothes / hemp shell-ornamented clothes / Bai silver bracelets / '
               'Bai embroidered baby-carrying quilt / Bai tie-dyed cloth — Yunnan Nationalities Museum',
         published_at='2017',
         source_url='https://commons.wikimedia.org/wiki/File:Bai_woman_embroidered_clothes_-_Yunnan_Nationalities_Museum_-_DSC04341.JPG',
         place='昆明·云南民族博物馆', branch_scope='白族', evidence_type='object photo',
         access='公开；PD（作者释出公有领域）', rights_status='Public domain',
         notes='民博展厅实拍，题注直接标 Bai；含麻布贝壳饰衣、扭丝银手镯、绣花背被、扎染方巾'),
    dict(source_id='R19', family_id='海外馆藏', source_layer='博物馆展陈（Commons CC BY-SA）',
         publisher='国立民族学博物馆（大阪·民博）', author='（Commons 上传者）',
         title='Costumes of old man and married young woman — Bai people in China, collected 2001',
         published_at='2001（采集）/ 上传年未标',
         source_url='https://commons.wikimedia.org/wiki/File:National_Museum_of_Ethnology,_Osaka_-_Costumes_of_old_man_and_married_young_woman_-_Bai_people_in_China_-_Collected_in_2001.jpg',
         place='日本·吹田', branch_scope='白族（2001 年采集）', evidence_type='object photo',
         access='公开', rights_status='CC BY-SA 3.0',
         notes='海外第二家明确标 Bai 的馆藏；题注为日文“ペー（白）族”'),
    dict(source_id='R20', family_id='国内馆藏', source_layer='州级博物馆官网（接口）',
         publisher='大理白族自治州博物馆', author='（馆方）',
         title='鉴赏·馆藏文物（appreciation，8 个门类全量）', published_at='—',
         source_url='http://www.dlzbwg.cn/appreciation.go',
         place='大理市', branch_scope='大理地区（含白族）', evidence_type='object record',
         access='公开，需 POST getAppreciationList.go 取数', rights_status='馆方网站图文，未声明许可',
         notes='259 条藏品记录，含名称/年代/质地/尺寸/出土地；织物类极少，纺织相关仅战国铜卷布轴一件'),
    dict(source_id='R21', family_id='国内馆藏', source_layer='州市博物馆展陈（Commons CC BY-SA）',
         publisher='普洱市博物馆（Commons 上传）', author='（Commons 上传者）',
         title='普洱市博物馆 序厅 白族男装', published_at='—',
         source_url='https://commons.wikimedia.org/wiki/File:普洱市博物馆-序厅-白族男装.jpg',
         place='普洱市', branch_scope='白族（男装）', evidence_type='object photo',
         access='公开', rights_status='CC BY-SA 4.0',
         notes='题注仅“普洱市博物馆收藏的少数民族服饰”，白族为文件名所标，需回馆核对'),
    dict(source_id='R22', family_id='海外馆藏', source_layer='博物馆藏品（Commons CC0）',
         publisher='East-West Center（夏威夷）', author='（Commons 上传者）',
         title='Bai baby carrier from Yunnan, China, cotton, horse hair and felt, 20th century',
         published_at='20 世纪（藏品年代）',
         source_url='https://commons.wikimedia.org/wiki/File:Bai_baby_carrier_from_Yunnan,_China,_East-West_Center.JPG',
         place='夏威夷·檀香山', branch_scope='白族', evidence_type='object photo',
         access='公开', rights_status='CC0 1.0',
         notes='题注给出材质三件套：棉、马尾、毡；背婴带（背被）形制完整'),
    dict(source_id='R23', family_id='扎染与靛蓝', source_layer='公众拍摄（Commons CC）',
         publisher='Commons 多位上传者（喜洲严家大院、周城、金梭岛、大理古城、祥云）', author='多位',
         title='大理喜洲扎染 / 扎染染缸 / 白族扎染染色 / 扎染颜料原料 / 金梭岛扎染世家',
         published_at='2008–2024',
         source_url='https://commons.wikimedia.org/wiki/Category:Bai_tie-dye',
         place='大理市喜洲、周城、金梭岛、祥云', branch_scope='白族（现场）', evidence_type='process photo',
         access='公开', rights_status='CC BY-SA 2.0 / 4.0、CC BY 2.0（逐条不同）',
         notes='工艺环节影像：染缸、染色、晾晒、染料原料、成品陈列；均为现场实拍，非馆藏'),
]

me('布料', '棉、马尾、毡', '刺绣、镶拼', '', '', '', '云南（白族）', '背婴带',
   '白族背婴带以棉布为地，掺马尾与毡；馆方题注明确给出三种材质', 'Bai baby carrier from Yunnan, China, cotton, horse hair and felt, 20th century, East-West Center',
   'R22', 'A', 'CC0 1.0', '图片来源为海外博物馆藏品，题注为英文原文')
me('布料', '麻（hemp）', '纺织、贝壳缀饰', '', '', '', '云南（白族）', '女服',
   '民博藏白族女服有麻布地、贝壳缀饰一类', 'Bai woman hemp, shell-ornamented clothes. Clothing exhibited in the Yunnan Nationalities Museum',
   'R18', 'A', 'Public domain', '“hemp／shell-ornamented”为馆方英文题注用词')
me('工艺', '银', '扭丝（twisted）', '', '', '', '鹤庆（新华村）', '银手镯',
   '馆方标签称“白族扭丝银手镯”，与鹤庆银匠的扭丝工艺对应', 'Bai silver bracelets. Jewelry in the Yunnan Nationalities Museum',
   'R18', 'A', 'Public domain', '展签中文作“白族扭丝银手镯 / The Bai twisted silver bracelets”')
me('布料', '缎（satin）', '平绣', '', '', '', '大理', '领花',
   '白族绣花缎领，20 世纪后半叶，大理', 'Embroidered satin collar Bai Dali, Yunnan 2nd half of the 20th century',
   'R18', 'A', 'CC0 1.0', 'Commons 条目题注原文；部位为领（领花）')
me('布料', '棉', '扎染', '', '', '', '云南（白族）', '扎染布',
   '省博藏白族扎染布三幅，题注只写“tie-dyed”，未给纹样名',
   'Bai fabric, tie-dyed. Clothing in the Yunnan Provincial Museum, Kunming, Yunnan, China.',
   'R17', 'A', 'Public domain', '三幅为同一展柜连续拍摄（DSC02211–02213）')
me('布料', '棉', '刺绣', '', '', '', '云南（白族）', '背孩带',
   '省博藏白族背孩带（child carrier），展签中文可见“白族背孩带”',
   'Bai child carrier. Clothing in the Yunnan Provincial Museum, Kunming, Yunnan, China.',
   'R17', 'A', 'Public domain', '背被绣片的整器参照')
me('布料', '棉', '刺绣、拼布', '', '', '', '云南（白族）', '背被',
   '民博藏白族绣花背被（baby-carrying quilt）', 'Bai embroidered baby-carrying quilt. Fabric exhibited in the Yunnan Nationalities Museum',
   'R18', 'A', 'Public domain', '背被正面：红地团花＋菱形格')
me('布料', '棉', '扎染', '', '', '', '云南（白族）', '扎染方巾',
   '民博藏白族扎染布（方巾）', 'Bai tie-dyed cloth. Fabric exhibited in the Yunnan Nationalities Museum',
   'R18', 'A', 'Public domain', '中心团花＋四周连续纹边框')
me('工艺', '铜', '铸造', '', '', '', '祥云·大波那', '织机部件',
   '战国铜卷布轴（“椱”），为纺织工具，是云南最早的织机部件实物之一',
   '杆作长条形，中间凹陷呈槽，其中有隔梁一道，两端呈叉形，为纺织工具，汉代称为“椱”。',
   'R20', 'A', '馆方网站图文，未声明许可', '祥云县大波那木椁墓出土，通长19.6、通宽2厘米')
me('布料', '棉', '扎染、刺绣', '', '', '', '云南（白族）', '女装上衣',
   '民博藏白族绣花女服，馆方题注标 Bai', 'Bai woman embroidered clothes. Clothing exhibited in the Yunnan Nationalities Museum',
   'R18', 'A', 'Public domain', '立领、袖口彩条、黑围腰、蓝裤')
me('色名', '棉', '扎染', 'Indigofärgad（靛蓝）', '蓝', '', '云南（白族）', '扎染布',
   '海外馆藏（民博）两件白族扎染布题注均只写靛蓝', 'Indigofärgad', 'R13', 'A', 'CC0 1.0',
   '与 OB01／OB02 同批')

# material-evidence 需要 source_url/publisher/published_at 冗余列
src_by_id = {s['source_id']: s for s in SOURCES}
ME_ROWS = []
for i, r in enumerate(M, 1):
    s = src_by_id[r['source_id']]
    ME_ROWS.append({
        'ev_id': f'ME{i:02d}', 'category': r['category'], 'material': r['material'],
        'technique': r['technique'], 'color_name': r['color_name'],
        'color_family': r['color_family'], 'pattern_name': r['pattern_name'],
        'place': r['place'], 'practice': r['practice'], 'claim': r['claim'],
        'quote_original': r['quote_original'], 'source_id': r['source_id'],
        'source_url': s['source_url'], 'publisher': s['publisher'],
        'published_at': s['published_at'], 'evidence_grade': r['evidence_grade'],
        'rights': r['rights'], 'note': r['note'],
    })

if __name__ == '__main__':
    write_csv('sources.csv', SOURCES)
    write_csv('material-evidence.csv', ME_ROWS)
    write_csv('process-steps.csv', P)
    write_csv('objects.csv', O)
    write_csv('literature.csv', LIT)
    print('done')
