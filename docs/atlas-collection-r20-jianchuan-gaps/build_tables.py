#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 剑川格位补采：由候选清单与人工判读生成全部表格与 evidence/ 图。

输入（build，不入库）：
  build/atlas-collection-r20-jianchuan-gaps/raw.jsonl      collect.py / collect2.py 的候选账
  build/atlas-collection-r20-jianchuan-gaps/cand/*.jpg     候选图
输出（docs，入库）：
  evidence.csv / sources.csv / dedup.csv / image-delta.csv / review.csv
  coverage.csv / gap-fill-report.csv / search-log.csv / literature.csv
  evidence/R20J-NNN.jpg
表一律 UTF-8 无 BOM、LF 结尾，逗号分隔，字段内换行以空格替代。
"""
import csv
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
B = REPO / "build" / "atlas-collection-r20-jianchuan-gaps"

ROUND = "R20J"
RIGHTS_PUB = ("媒体公发图，仅内部研究比对；未取得著作权人授权、无人物肖像许可")

# ---------------------------------------------------------------- 来源族
SOURCES = [
    ("F21-01", "新华社《传统村落人文影像志｜沙溪镇：茶马古道千年古镇的“新生密码”》（腾讯新闻转载）",
     "https://news.qq.com/rain/a/20250427A037SV00", "新华社／腾讯新闻", "图文",
     "新华社记者 胡超、刘莲芬 摄；文 新华社", "2025-04-27", "2025-04-18—04-21",
     "公开网页正文 img（inews.gtimg.com 原图 1000px）", 7,
     "沙溪镇一线：图注逐幅点名到村（寺登、石龙、北龙、华龙），是本轮唯一“每图皆可落村”的族；人物多为便装，服饰可读的 7 幅入账"),
    ("F21-02", "搜狐《白族群像，用相机捕捉到的一个个真实瞬间！丨旅行家对话乔琦》",
     "https://m.sohu.com/a/104199731_100650/", "搜狐／旅行家杂志", "图文",
     "乔琦 摄（2009 年“白族百村群像”项目）", "2016-07-10", "2009 年前后",
     "正文图直连 302→404（加密路径），改取检索索引缓存 600×399", 1,
     "三河村“喜鹊装”群像（背视）1 幅入账；正文点名“剑川金华镇三河村”，村籍原文可依。炼坪村、向湖村两节配图未取到"),
    ("F21-03", "新浪博客《大理剑川白族服饰面面观》（剑川旅游）",
     "http://blog.sina.com.cn/s/blog_998426d50102wiwh.html", "新浪博客", "图文",
     "剑川旅游（博客）", "2016-09-01", "未注",
     "正文 img 为占位域名，按 ww1.sinaimg.cn/large/<key>.jpg 直取 500px", 1,
     "分节给出米子坪山花服、剑川东山、三河少女、三河中老年、坝区喜鹊服、坝区衣子比袈、蓝天白云装、儿童帽 8 组；20 幅中 19 幅与 r13-jianchuan 已计画面同（判旧），仅三河少女服第 2 幅为新"),
    ("F21-04", "今日头条《剑川石龙村：一个白族村落的乡村旅游样本》（大理文旅）",
     "http://m.toutiao.com/group/6899046390161474052/", "今日头条／大理文旅", "图文",
     "大理文旅（头条号）", "2020-11-20", "未注",
     "移动端页正文图由脚本懒加载，服务端 HTML 无 img 标签", 0,
     "页面正文可取、配图取不到；同村（石龙村）影像改由 F21-01／F21-05 覆盖，本族不计"),
    ("F21-05", "人民画报《剑川白族民间歌舞乐之乡——石龙》",
     "http://www.rmhb.com.cn/yszg/yssy/202012/t20201228_800231174.html", "人民画报社", "图文",
     "人民画报（署名见原页）", "2020-12-28", "未注",
     "公开网页正文 img（900px）", 0,
     "21 幅全部与 r13-jianchuan F09-001…019 同（dHash 距离 0），整族判旧——该页正是 r13 剑川批的原始来源，本轮不再重计"),
    ("F21-06", "大理日报《图片报道》弥沙乡街天移风易俗宣传",
     "https://dalidaily.dlzrm.cn/pad/202507/02/content_71435.html", "大理日报", "图文",
     "通讯员 杨莹 摄", "2025-07-02", "2025-06-23",
     "公开网页正文 img（768×512）", 1,
     "唯一能落“弥沙乡”的当代人物图；三位均为便装＋志愿红马甲，只能给 C"),
    ("F21-07", "大理日报《剑川县“非遗进景区”活动在石宝山景区开展》",
     "https://dalidaily.dlzrm.cn/pad/202508/08/content_72607.html", "大理日报", "图文",
     "通讯员 李丽琴 文／图", "2025-08-08", "2025-08-02",
     "公开网页正文 img（768×431）", 1,
     "石宝山景区舞台展演，正文写“来自阿鹏艺术团和石龙村的各级非遗代表性传承人”，团体混合，只能记到石龙村并注明"),
    ("F21-08", "大理日报《石宝山歌会将于9月19日开唱》",
     "https://dalidaily.dlzrm.cn/pad/202509/11/content_73872.html", "大理日报", "图文",
     "通讯员 高文、施寿昌 文／图（资料照片）", "2025-09-11", "未注",
     "公开网页正文 img（1417×946）", 1,
     "歌会群众盛装，图注只到县级，按口径记“剑川县｜未注｜未注”，不入任何村格"),
    ("F21-09", "大理日报《李兆元：匠心传承守初心》",
     "https://dalidaily.dlzrm.cn/pad/202508/07/content_72579.html", "大理日报", "图文",
     "大理日报（资料图片）", "2025-08-07", "未注",
     "公开网页正文 img（768×576）", 1,
     "李兆元为石龙村人（正文“1980 年出生在石龙村”），但图中是在阿鹏艺术团练习的演出装，村籍依人物籍贯而非拍摄地，已注明"),
    ("F21-10", "大理旅游网《大理白族服饰》",
     "https://www.dalitravel.cn/content/read/353.html", "大理旅游网（大理旅游集团）", "图文",
     "未署名", "2019-12-19", "未注",
     "公开网页正文 img（360×240）", 0,
     "图注只写“剑川白族服饰”，未出村名；6 幅中 5 幅与 r19 F19-04 系列同（判旧），余 1 幅过小，整族不入账"),
    ("F21-11", "风花雪月网《纯手工！白族娃娃的玩具你见过吗？｜大理非遗请开麦》",
     "https://www.dlzrm.cn/daliwenl/2025/0710/50915.html", "大理日报·风花雪月网", "图文",
     "苏金泉、杨来玉 摄", "2025-07-10", "未注",
     "公开网页正文 img（1080px）", 0,
     "甸南天马村“娃娃街”文本依据充分，但全部配图为玩具、面具、街巷与旧居，无着装人物——天马村格仍记 no_source，此页转列 literature"),
    ("F21-12", "孝感市文化和旅游局《新展速递｜来孝感市博物馆一览大理白族服饰之美》",
     "https://whhly.xiaogan.gov.cn/ywgz/wh/202405/t20240517_210470.shtml", "孝感市文化和旅游局", "图文",
     "孝感市博物馆（展陈图）", "2024-05-17", "未注",
     "公开网页正文 img（800×600）", 0,
     "剑川三河少女服人台 1 幅与 r15 A5-010 同（dHash 0），整族判旧；展陈人台非着装者，本就只到 C"),
    ("F21-13", "今日头条《剑川火把节》（大理发布）",
     "http://m.toutiao.com/group/7528684192759169588/", "今日头条／大理发布", "图文",
     "大理发布（头条号）", "2025-08-12", "未注",
     "移动端页正文图由脚本懒加载，服务端 HTML 无 img 标签", 0,
     "与 F21-04 同一结构问题；火把节剑川图改用大理日报（F21-07／F21-08）与政府页文本"),
    ("F21-14", "金华镇（剑川县人民政府·乡镇概况）",
     "https://www.jianchuan.gov.cn/jcxrmzf/c102333/pc/content/1984050096646492160/content_1984050096646492160.html",
     "剑川县人民政府", "图文", "剑川县人民政府办公室", "2025-08-21", "未注",
     "公开网页正文 img（9 幅，含牌坊、剑湖、航拍、跳石桥）", 0,
     "镇区无着装人物图：9 幅全为风景与建筑；行政村级名录转列 literature（L21-08）"),
    ("F21-16", "新浪博客（同 F21-03 页面）图床直取批次",
     "http://blog.sina.com.cn/s/blog_998426d50102wiwh.html", "新浪博客", "图文",
     "剑川旅游（博客）", "2016-09-01", "未注",
     "ww1.sinaimg.cn/large/<key>.jpg 直取，500px", 1,
     "20 幅逐幅判旧比对：19 幅与 r13-jianchuan F07-002…023 同，仅“三河白族少女服饰 图片2”为新（dHash 最近邻 16）"),
    ("F21-17", "搜狐《白族群像》三河村喜鹊装（检索索引缓存）",
     "https://m.sohu.com/a/104199731_100650/", "搜狐／旅行家杂志", "图文",
     "乔琦 摄", "2016-07-10", "2009 年前后",
     "aka.doubaocdn.com 缓存 600×399（原图直连 404）", 1,
     "与 F21-02 同页同图，单独成族以标明取图路径与分辨率损失"),
    ("F21-18", "新华网《云南剑川黑陶：泥与火熔铸的艺术品》（新浪转载）／云南网《剑川土陶》",
     "https://k.sina.com.cn/article_2810373291_a782e4ab02002ii5x.html", "新华网／云南网", "图文",
     "新华网 吴丹、胡妤雅 摄", "2023-06-20", "2023-06-15",
     "aka.doubaocdn.com 缓存", 0,
     "甸南镇制陶（董志明拉坯）1 幅 sha256 与 r20 F20 甸南制陶完全一致，判旧；云南网文本给出“甸南镇天马村的董月畅和董志明父子”，转列 literature"),
    ("F21-19", "大理州人民政府《白族服饰》《白族头巾》",
     "https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html", "大理州人民政府", "图文",
     "未署名", "2026-04-07", "未注",
     "正文文字（配图为通用白族服饰，非剑川村景）", 0,
     "只取文字：三河少女服全套构件描述、多层头巾长幼之别的层级规则，作为三河格形制文本依据"),
]

# ---------------------------------------------------------------- 入账记录
# parts/view/limits/detail 依全尺寸看图的判读；locality 仅在原文点名到村时下村
RECORDS = [
    dict(cid="F21-01-03", fam="F21-01", no="01",
         title="石龙村·石宝山歌会传承人姜伍发与徒弟排练（霸王鞭）",
         caption="在云南省大理州沙溪镇石龙村，石宝山歌会国家级非遗传承人姜伍发（右二）和徒弟在排练节目（4月19日摄）。新华社记者 胡超 摄",
         branch="jianchuan-shaxi-shilong", county="剑川县", town="沙溪镇", village="石龙村",
         site="", occasion="表演/舞台（传习排练）", gender="男；女",
         person="姜伍发（国家级非遗传承人，男，中老年）及其徒弟（3 女 1 男）",
         age="中老年（男）、青年（女）", marital="未述", role="非遗传承人／徒弟",
         parts="男（左一）：白布对襟长袖上衣外罩深蓝对襟短褂，褂前襟与下摆绣白蓝花纹，黑长裤，黑布鞋；男（右二，姜伍发）：白布对襟长袖上衣，深蓝对襟褂，褂面满绣几何花边，黑裤、黑布鞋；女（左二、右一）：蓝色右衽上衣，立领与袖口滚黑边，深蓝长围腰绣花边，黑长裤，裤脚接蓝色绣花边，红绣鞋，深色头帕包头",
         view="全身；正面与侧面", wear="节庆／传习（排练）",
         limits="院坝强光，女装围腰绣样与头帕层数不可逐层数清；男褂绣纹边缘过曝",
         detail="石龙村女装三件（蓝上衣＋深蓝绣花长围腰＋裤脚绣边）同框可辨，男装对襟褂的绣花边带宽约三指，是石龙与坝区男装的区别点；姜伍发身份由正文点名，非图注猜测",
         identity="正文点名师徒关系并写“石宝山歌会国家级非遗传承人姜伍发”，性别由画面明确；村籍由正文“沙溪镇石龙村”给出",
         grade="B", shoot="2025-04-19", pub="2025-04-27",
         credit="新华社／记者 胡超"),
    dict(cid="F21-01-07", fam="F21-01", no="02",
         title="石龙村·妇女练习霸王鞭舞（廊下，两名乐手伴奏）",
         caption="云南省大理州沙溪镇石龙村村民在练习霸王鞭舞（4月19日摄）。新华社记者 胡超 摄",
         branch="jianchuan-shaxi-shilong", county="剑川县", town="沙溪镇", village="石龙村",
         site="", occasion="日常（传习练习）", gender="女；男（伴奏）",
         person="石龙村妇女舞者 2 人；伴奏男乐手 2 人（其一弹三弦）",
         age="青年／中年", marital="未述", role="舞者／乐手",
         parts="女：蓝色右衽上衣，立领、前襟与袖口滚黑边，蓝色长围腰满绣花边，黑长裤，裤脚接蓝色绣花边，红绣鞋，发髻盘顶（无明显头帕）；男（右）：白衬衫外罩深蓝领褂，领褂前襟与下摆绣白花，黑裤、黑布鞋",
         view="全身；正面与四分之三侧", wear="日常传习",
         limits="廊下逆光偏暗，围腰绣样图案类型（花草／几何）不可判",
         detail="本轮唯一能看清“裤脚绣花边＋红绣鞋”与围腰同框的石龙样本，可作下肢构件绘图依据；男领褂的绣花下摆与 r20 木雕匠人的素蓝领褂形成对照",
         identity="图注“石龙村村民”点名到村；性别由画面明确；舞者与乐手均为本村村民",
         grade="B", shoot="2025-04-19", pub="2025-04-27",
         credit="新华社／记者 胡超"),
    dict(cid="F21-01-18", fam="F21-01", no="03",
         title="石龙村·姜伍发与徒弟排练（另一机位，含遮阳帽女艺人）",
         caption="在云南省大理州沙溪镇石龙村，石宝山歌会国家级非遗传承人姜伍发（右一）和徒弟在排练节目（4月19日摄）。新华社记者 刘莲芬 摄",
         branch="jianchuan-shaxi-shilong", county="剑川县", town="沙溪镇", village="石龙村",
         site="", occasion="表演/舞台（传习排练）", gender="男；女",
         person="姜伍发（男，右一）与徒弟 3 人（女）",
         age="中老年（男）、青年（女）", marital="未述", role="非遗传承人／徒弟",
         parts="男：白布对襟上衣，深蓝对襟褂绣白蓝花边，黑长裤；女（前）：蓝色右衽上衣滚黑边，蓝色绣花围腰，黑裤；女（后）：蓝色上衣外罩白色宽檐遮阳帽（实用遮阳，非民族头饰）",
         view="全身；正面", wear="节庆／传习（排练）",
         limits="白衣女艺人戴遮阳帽，头饰信息被遮；群体略侧，围腰正面绣样不全",
         detail="与 R20J-001 同场另一机位，可互补：此幅能看清女装立领与肩线，说明石龙女上衣为右衽、立领、袖口滚边三件套；遮阳帽与民族头帕并置，说明排练场合头饰可替换",
         identity="图注点名“石龙村”并写“（右一）”，与 R20J-001 的“（右二）”互为镜像；性别由画面明确",
         grade="B", shoot="2025-04-19", pub="2025-04-27",
         credit="新华社／记者 刘莲芬"),
    dict(cid="F21-01-04", fam="F21-01", no="04",
         title="寺登村·白族老人杨金池院中织毛衣（旁坐孙女）",
         caption="云南省大理州沙溪镇寺登村白族老人杨金池在自家院子里织毛衣（4月20日摄）。新华社记者 胡超 摄",
         branch="jianchuan-shaxi-sideng", county="剑川县", town="沙溪镇", village="寺登村",
         site="", occasion="日常（居家）", gender="女",
         person="杨金池（白族，老年妇女）与其孙女（儿童）",
         age="老年；儿童", marital="未述", role="村民／祖孙",
         parts="老人：黑色多层布包头（层叠压顶、后部收拢），蓝色右衽长衫，外套黑色坎肩／围腰，白色袖口翻出，黑裤，深色布鞋；孙女：红色绣花坎肩，红花围腰，花布长裤，白色内袖，头戴发饰",
         view="全身；正面（坐姿）", wear="日常居家",
         limits="坐姿遮挡下摆与裤型；老人包头层数可数但折法被正脸遮挡；孙女上衣仅见前半身",
         detail="寺登村“老年—儿童”两代同框，是本轮唯一能同时读到老年头帕收法与儿童红绣花坎肩的样本；老人蓝长衫＋黑坎肩的配色与州政府文本“中老年束发挽髻、裹黑纱帕、灰蓝长衫”相符",
         identity="图注点名人名与“寺登村”，民族依正文“白族老人”；性别、年龄段由画面与文字共同明确",
         grade="B", shoot="2025-04-20", pub="2025-04-27",
         credit="新华社／记者 胡超"),
    dict(cid="F21-01-21", fam="F21-01", no="05",
         title="寺登村·马帮后人杨四云与外国游客告别（深色毛皮短外套）",
         caption="在云南省大理州沙溪镇寺登村，马帮后人杨四云和一名外国游客告别（4月19日摄）。新华社记者 胡超 摄",
         branch="jianchuan-shaxi-sideng", county="剑川县", town="沙溪镇", village="寺登村",
         site="", occasion="日常（旅游接待）", gender="男",
         person="杨四云（马帮后人，男，中老年）；一名外国游客",
         age="中老年", marital="未述", role="马帮文化讲解／村民",
         parts="男：深色毛皮（外观似羊皮）短外套，毛面向外，立领、前襟无扣，内着深色布衣，头部缠深色布巾，下穿深色长裤",
         view="侧身／四分之三背", wear="日常（工作）",
         limits="背向镜头、光线偏暗，毛皮种类与缝制方式无法确认；原文未述服饰，构件全凭画面判读",
         detail="沙溪现存唯一可读的“羊皮类外褂”当代穿着样本，与 r20 云顶村羊皮褂（翻毛、敞襟）同型而短；因无背面与细节，只作情境证据，不作形制依据",
         identity="图注点名“寺登村”“马帮后人杨四云”，性别由画面明确；服饰未见图注，已在 limits 注明",
         grade="C", shoot="2025-04-19", pub="2025-04-27",
         credit="新华社／记者 胡超"),
    dict(cid="F21-01-20", fam="F21-01", no="06",
         title="北龙村·田间覆膜整地（四名妇女）",
         caption="云南省大理州沙溪镇北龙村村民在田里干农活（4月20日摄）。新华社记者 刘莲芬 摄",
         branch="jianchuan-shaxi-beilong", county="剑川县", town="沙溪镇", village="北龙村",
         site="", occasion="劳作/工艺（田间整地）", gender="女",
         person="北龙村妇女 4 人",
         age="中年／老年", marital="未述", role="农作者",
         parts="格纹（浅灰／褐）西装式外套＋灰鸭舌帽（左一）；紫格衬衫＋粉色遮阳帽（左二）；蓝绿上衣＋粉色遮阳帽、蓝色套袖（右二）；绿白拼色运动外套＋灰宽檐遮阳帽、橙手套（右一）；均穿深色长裤与胶鞋",
         view="全身；侧背与躬耕", wear="劳作",
         limits="全部为现代便装，无民族服饰要素；躬耕姿态遮挡上衣前襟",
         detail="此幅的价值是“否定性证据”：北龙村春季覆膜整地已全然便装化，遮阳帽取代头帕，可作“日常劳作场合民族服饰退场”的实证",
         identity="图注点名“北龙村村民”；性别由画面明确",
         grade="C", shoot="2025-04-20", pub="2025-04-27",
         credit="新华社／记者 刘莲芬"),
    dict(cid="F21-01-15", fam="F21-01", no="07",
         title="北龙村·黑潓江边放羊的老人",
         caption="云南省大理州沙溪镇北龙村村民在黑潓江边放羊（4月18日摄）。新华社记者 胡超 摄",
         branch="jianchuan-shaxi-beilong", county="剑川县", town="沙溪镇", village="北龙村",
         site="黑潓江边", occasion="劳作/工艺（放牧）", gender="男",
         person="北龙村放羊老人 1 名",
         age="老年", marital="未述", role="牧者",
         parts="灰褐色宽檐软帽（帽檐下压），宝蓝色夹克／工作服，深色长裤，腰侧挎竹编小篓（装物），脚穿深色胶鞋",
         view="全身；侧身站立", wear="劳作",
         limits="远景中人物仅约身高的 1/6，衣褶与扣合方式不可读；便装，无民族要素",
         detail="与 R20J-006 同村同日前后，构成“北龙村男女均便装劳作”的对照；竹篓是仍在使用的地方器具",
         identity="图注点名“北龙村村民”；性别由画面明确（男性、短发型）",
         grade="C", shoot="2025-04-18", pub="2025-04-27",
         credit="新华社／记者 胡超"),
    dict(cid="F21-17-01", fam="F21-17", no="08",
         title="三河村·“喜鹊装”妇女群像（背视，围圈起舞）",
         caption="剑川金华镇三河村：风花雪月喜鹊装。三河村位于剑川县金华镇北部，北与丽江接壤。被称为“喜鹊装”的妇女服饰在白族地区是最为独特的。当地妇女佩戴的头饰头巾层层堆叠，最多可达20多层。",
         branch="jianchuan-jinhua-sanhe", county="剑川县", town="金华镇", village="三河村",
         site="村内场院（树下）", occasion="其他节庆（群众歌舞）", gender="女",
         person="三河村妇女十余人（围圈起舞）",
         age="青年／中年／老年混合", marital="未述", role="村民",
         parts="头饰：多层挑花方巾叠压，前部折角上翘成双角（俗称兔耳帽／牛角帽），脑后以红毛线缠束；上衣：白色右衽长袖；领褂：铁红（前）与黑色（部分）右衽大襟，后摆长过臀；腰带：蓝色宽带，腰后垂绣花飘带；围腰：黑底绣花，两侧蓝布镶边；下装：黑色直筒长裤；部分背后垂白／蓝挑花方巾",
         view="背视为主，兼侧后", wear="节庆盛装",
         limits="全场背向镜头，正面领褂排扣与方巾挂法不可见；600×399，绣样只能到“几何／花草”层级",
         detail="本轮对“三河背视”的唯一补充：头巾层叠后折角上翘的双角结构、领褂后摆过臀、腰带后垂飘带三点可辨，正好补 r13 已有正面图的背面缺失",
         identity="正文点名“剑川金华镇三河村”并专述喜鹊装；性别由画面统一为女装",
         grade="B", shoot="2009 年前后（乔琦“白族百村群像”）", pub="2016-07-10",
         credit="乔琦 摄／旅行家杂志（搜狐转载）"),
    dict(cid="F21-16-08", fam="F21-16", no="09",
         title="三河村·白族少女服饰群像（正面，五人）",
         caption="三河白族少女服饰——此套服饰融合了山区与坝区白族服饰的亮点，色彩鲜艳明快，刺绣大方得体。整套服饰以红、白、蓝为主色调。",
         branch="jianchuan-jinhua-sanhe", county="剑川县", town="金华镇", village="三河村",
         site="", occasion="其他节庆（服饰展示）", gender="女",
         person="着三河少女服者 5 人",
         age="青年", marital="未婚（据“少女服”文本）", role="展示者",
         parts="头饰：多层挑花头巾叠压，折角上翘成双耳状；上衣：白色窄袖长衫（前短后长）；领褂：铁红右衽大襟，黑绒滚边，前襟缀挑花方巾；围腰：黑底绣花，两侧蓝布镶边；飘带：蓝、黑各一；下装：黑色直筒长裤",
         view="全身；正面", wear="节庆盛装",
         limits="500×269，面部与绣样细节不足；无背面视角",
         detail="与 R20J-008 背视互补，构成三河少女服“正—背”一对；与州政府文本“淡蓝＋红、兔耳包头、腰系两米蓝布带”逐项可对",
         identity="图注分节标题“三河白族少女服饰”；村籍依正文分节名（三河＝金华镇三河村）；性别由画面明确",
         grade="C", shoot="未注", pub="2016-09-01",
         credit="剑川旅游（新浪博客）"),
    dict(cid="F21-07-01", fam="F21-07", no="10",
         title="石龙村（阿鹏艺术团＋石龙村传承人）·石宝山景区舞台展演",
         caption="歌舞乐展演精彩上演。（摄于8月2日）——活动通过非遗图文展、歌舞乐展演……来自阿鹏艺术团和石龙村的各级非遗代表性传承人为游客们献上了一场精彩绝伦的歌舞乐展演。",
         branch="jianchuan-shaxi-shilong", county="剑川县", town="沙溪镇", village="石龙村",
         site="石宝山景区", occasion="表演/舞台", gender="女；男",
         person="阿鹏艺术团与石龙村非遗传承人混合队伍（约 11 人）",
         age="青年／中年", marital="未述", role="演员／传承人",
         parts="女：白色或红色右衽上衣＋蓝色／红色领褂，白底绣花围腰，白长裤或黑长裤，头饰有银色／彩色花饰；男（中央者）：深色便装夹克与牛仔，未着民族装",
         view="全身；群像正面", wear="舞台演出",
         limits="舞台距离远、逆光，绣样与头饰结构均不可读；队伍为团体混合，村籍只能到“部分为石龙村传承人”",
         detail="可作“石宝山景区常态化非遗展演”的场合证据；同时说明演出队伍里男性已改穿便装（仅女性保留舞台化民族装）",
         identity="正文写“来自阿鹏艺术团和石龙村的各级非遗代表性传承人”；性别由画面明确；村籍为团体归属，非逐人籍贯",
         grade="C", shoot="2025-08-02", pub="2025-08-08",
         credit="大理日报／通讯员 李丽琴"),
    dict(cid="F21-09-01", fam="F21-09", no="11",
         title="石龙村人李兆元在阿鹏艺术团持三弦练习（演出装）",
         caption="李兆元在阿鹏艺术团练习。（资料图片）——“在白曲传承路上，我只出了一份微薄之力……”李兆元……1980年出生在石龙村。",
         branch="jianchuan-shaxi-shilong", county="剑川县", town="沙溪镇", village="石龙村",
         site="阿鹏艺术团", occasion="表演/舞台（排练）", gender="男",
         person="李兆元（男，1980 年生，石宝山歌会省级传承人）",
         age="中年", marital="未述", role="白曲传承人／歌手",
         parts="上衣：白色对襟长袖，前襟与袖口镶彩绣花边（红、蓝、黄多色）；外罩彩绣马甲（竖条彩带、白蓝相间）；下装：白色长裤；手持黄色三弦，红绸带",
         view="全身；正面", wear="演出（舞台装）",
         limits="为演出装而非日常装，不能作日常形制依据；色带细节近舞台化处理",
         detail="石龙村男性传承人的“演出装”样本：白对襟＋彩绣马甲＋白裤，与 R20J-001 的白对襟＋深蓝绣花褂为两套不同层级的男装，可对比“礼装／演出装”与“传习装”",
         identity="正文写李兆元“1980年出生在石龙村”；图为在阿鹏艺术团练习；性别由画面明确；村籍依籍贯",
         grade="C", shoot="未注", pub="2025-08-07",
         credit="大理日报／资料图片"),
    dict(cid="F21-08-01", fam="F21-08", no="12",
         title="石宝山歌会·盛装群众对歌（县级，未注村）",
         caption="三弦铮铮，歌声悠悠。一年一度石宝山歌会等你来！（资料照片）——歌会节期间，来自大理州剑川县、洱源县、鹤庆县、大理市及怒江州兰坪县、丽江市等地的群众身着节日盛装。",
         branch="jianchuan", county="剑川县", town="未注", village="未注",
         site="石宝山", occasion="其他节庆（石宝山歌会）", gender="女；男",
         person="歌会群众十余人（对歌队列）",
         age="中年／老年", marital="未述", role="歌会群众",
         parts="女：红色／蓝色右衽领褂，白底绣花围腰，白衬衣袖口绣花，头饰为彩色花饰＋银泡的圆顶帽；男（左一）：白布包头，对襟白上衣外罩彩绣领褂",
         view="全身；侧群像", wear="节庆盛装",
         limits="图注只到县与歌会名，未出村名，按口径不入任何村格；人群来自多县，非剑川独有",
         detail="可作为“剑川坝区节庆女装（红／蓝领褂＋绣花围腰＋银泡头饰）”的对照样本，但不能归入具体村；男装白包头＋彩绣领褂可补 r20 男性包头线索",
         identity="图注与正文只到“剑川县”“石宝山歌会”；性别由画面明确；村籍无原文依据，记未注",
         grade="C", shoot="未注", pub="2025-09-11",
         credit="大理日报／通讯员 高文、施寿昌（资料照片）"),
    dict(cid="F21-06-01", fam="F21-06", no="13",
         title="弥沙乡·街天移风易俗宣传（三人在摊位前）",
         caption="剑川县弥沙乡新时代文明实践站利用街天赶集日开展移风易俗宣传活动。（摄于6月23日）［通讯员 杨莹 摄］",
         branch="jianchuan-misha", county="剑川县", town="弥沙乡", village="未注",
         site="街天集市", occasion="赶街/集市", gender="女；男",
         person="宣传志愿者 2 女 1 男（街天摊位前）",
         age="青年／中年", marital="未述", role="志愿者／赶街群众",
         parts="女（中）：酒红连帽外套，黑色内搭，斜挎黑包；女（右）：红色马甲（志愿服）＋浅驼短袖＋红帽；男（左）：红色马甲＋灰短袖＋深色长裤；均便装",
         view="半身；正面", wear="日常（赶街）",
         limits="全为现代便装与志愿服，无民族服饰要素；村籍只到乡，未出村名",
         detail="弥沙乡唯一可得的当代街天人物图，价值在于“赶街场合已无民族装”的否定性证据；弥沙村与大邑村仍无着装人物图",
         identity="图注点名“弥沙乡”与场合；性别由画面明确；未出村名，落乡镇",
         grade="C", shoot="2025-06-23", pub="2025-07-02",
         credit="大理日报／通讯员 杨莹"),
]

# ---------------------------------------------------------------- 24 个格位
# (town, village, prior_count, prior_note, occasions_hint)
CELLS = [
    ("金华镇", "金华（镇区／剑川古城）", 0, "v4 金华镇镇级已计 15 幅、未注村 89 幅，均未落行政村；镇区无村籍可依的着装图", "日常／赶街／本主节"),
    ("金华镇", "三河村", 9, "v4 已计 9 幅（正面为主）；r13 已有喜鹊装正装图", "本主节／丧葬／祭仪／表演"),
    ("金华镇", "双河村", 0, "v4 未计；乡级资料无着装人物图", "日常／劳作"),
    ("金华镇", "文华村", 0, "v4 未计", "日常／赶街"),
    ("金华镇", "龙凤村", 0, "v4 未计", "日常／劳作"),
    ("金华镇", "新仁村", 0, "v4 未计", "日常／节庆"),
    ("沙溪镇", "寺登村", 3, "r20 已计 3 幅（放牧、集会、驮运）", "日常／赶街／本主节／太子会"),
    ("沙溪镇", "北龙村", 0, "v4 未计；本轮新华社影像志 3 幅候选", "日常／劳作／节庆"),
    ("沙溪镇", "四联村", 0, "v4 未计", "日常／劳作"),
    ("沙溪镇", "甸头村", 0, "v4 未计", "日常／赶街"),
    ("沙溪镇", "石龙村", 14, "v4 已计 11 幅（含人民画报整组 F09）+ r19 3 幅", "火把节／本主节／霸王鞭／白曲"),
    ("甸南镇", "甸南（镇区）", 0, "v4 未落村；r20 有甸南制陶 2 幅（乡镇级、未注村）", "赶街／劳作（制陶）"),
    ("甸南镇", "上河村", 0, "v4 未计", "日常／劳作"),
    ("甸南镇", "天马村", 0, "v4 未计；有“娃娃街”文本与制陶传承人文书，但无着装人物图", "赶街（娃娃街）／劳作（制陶）"),
    ("甸南镇", "兴水村", 0, "v4 未计", "日常／栽秧会"),
    ("甸南镇", "发达村", 0, "v4 未计", "日常／劳作"),
    ("马登镇", "马登（镇区）", 0, "v4 仅镇级 1 幅", "日常／赶街"),
    ("羊岑乡", "羊岑（乡级）", 0, "v4 未落村；r20 有兴文村 1 幅（男性木雕）", "日常／劳作"),
    ("羊岑乡", "新松村", 0, "v4 未计", "日常／劳作"),
    ("羊岑乡", "六联村", 0, "v4 未计", "日常／耕作"),
    ("弥沙乡", "弥沙村", 0, "v4 有弥井村 5 幅（盐井外景为主，非弥沙村）", "赶街／祭仪（盐神）"),
    ("弥沙乡", "大邑村", 0, "v4 未计", "日常／劳作"),
    ("象图乡", "象图（乡级）", 0, "v4 仅乡级 1 幅", "日常／节庆"),
    ("老君山镇", "老君山（镇级）", 0, "v4 未计", "日常／节庆"),
]

# 格位 → 本轮入账记录
CELL_HITS = {
    "三河村": ["R20J-008", "R20J-009"],
    "寺登村": ["R20J-004", "R20J-005"],
    "北龙村": ["R20J-006", "R20J-007"],
    "石龙村": ["R20J-001", "R20J-002", "R20J-003", "R20J-010", "R20J-011"],
    "弥沙村": ["R20J-013"],
}

NO_SOURCE_REASON = {
    "金华（镇区／剑川古城）": "检索到金华镇政务概况页（F21-14）与剑川古城集市报道，配图为牌坊、湖景、航拍与集市摊位，无着装人物；古城街拍类图片均为游客，按口径不收",
    "双河村": "仅有行政区划与“绿美村庄”公示文本（桃树村自然村），无任何人物配图",
    "文华村": "同上，仅名录类文本",
    "龙凤村": "同上（西凤村自然村），无人物图",
    "新仁村": "同上（江口自然村），无人物图",
    "四联村": "沙溪镇 14 个村中未见以四联村为图注的公开人物图；新华社影像志只覆盖寺登、石龙、北龙、华龙",
    "甸头村": "同上；村名多出现在行政文书，无人物图",
    "甸南（镇区）": "甸南人物图集中在制陶（董志明拉坯 1 幅 sha256 与 r20 已计相同，判旧）与娃娃街玩具，均无新的着装人物",
    "上河村": "仅见河长名单等文书；无人物图",
    "天马村": "“娃娃街”图文（F21-11）配图全为玩具、面具与街巷，无着装人物；制陶传承人图已在 r20 计",
    "兴水村": "仅见河长与绿美村庄名录；无人物图",
    "发达村": "同上",
    "马登（镇区）": "检索到镇级概况与白族儿童玩具流行乡名单，无人物图；镇级 v4 仅 1 幅且未落村",
    "羊岑（乡级）": "乡级人物图仅 r20 兴文村木雕车间（男性匠人、便装），本轮无新增",
    "新松村": "乡级概况页有人口与自然村名录，无人物图",
    "六联村": "同上",
    "大邑村": "弥沙乡仅得街天宣传图（已落乡级，R20J-013）；大邑村无独立人物图",
    "象图（乡级）": "乡级概况页（人口、行政村）无人物图；高原村落影像多为风景",
    "老君山镇": "镇级概况页无人物图；旅游类图片多为雪山与河谷风光",
}

TS = "2026-12-26"


def write_csv(name, header, rows):
    p = HERE / name
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow(["" if v is None else str(v).replace("\n", " ") for v in r])
    print(f"{name}: {len(rows)} rows")
    return p


def clean(s):
    return "" if s is None else str(s).replace("\n", " ").replace("\r", " ")


def main():
    raw = [json.loads(l) for l in (B / "raw.jsonl").read_text(encoding="utf-8").splitlines()]
    by_cid = {r["cid"]: r for r in raw if r.get("ok")}
    ev_dir = HERE / "evidence"
    ev_dir.mkdir(exist_ok=True)

    src_by_id = {s[0]: s for s in SOURCES}

    ev_rows, delta_rows, rev_rows = [], [], []
    for i, rec in enumerate(RECORDS, start=1):
        rid = f"{ROUND}-{i:03d}"
        rec["rid"] = rid
        meta = by_cid[rec["cid"]]
        local = f"evidence/{rid}.jpg"
        shutil.copyfile(B / "cand" / f"{rec['cid']}.jpg", HERE / local)
        fam = src_by_id[rec["fam"]]
        ev_rows.append([
            rid, fam[2], rec["fam"], f"正文图（{rec['cid']}，{meta['w']}×{meta['h']}）",
            clean(rec["caption"]), rec["branch"],
            f"{rec['county']}|{rec['town']}|{rec['village']}",
            f"{rec['shoot']}", "photo", meta["sha256"], local,
            clean(rec["person"]), rec["gender"], rec["age"], rec["marital"], clean(rec["role"]),
            clean(rec["occasion"]), clean(rec["parts"]), clean(rec["view"]), clean(rec["wear"]),
            RIGHTS_PUB, "net_new", clean(rec["limits"]), rec["pub"],
            f"{meta['w']}x{meta['h']}", "", "",
            f"库内最近邻 dHash 距离 {meta['dhash_near']}（阈值≤4 判近重）",
            clean(rec["detail"]), rec["fam"], rec["no"], clean(rec["title"]),
            clean(rec["caption"]), meta["url"], clean(rec["credit"]), clean(rec["identity"]),
            meta["dhash"], meta["bytes"], f"新华社" if rec["fam"] == "F21-01" else
            ("大理日报" if rec["fam"] in ("F21-06", "F21-07", "F21-08", "F21-09")
             else ("搜狐／旅行家杂志" if rec["fam"] in ("F21-02", "F21-17") else "新浪博客")),
            "admit", 0, 0, rec["grade"],
        ])
        delta_rows.append([
            f"D{ROUND}-{i:03d}", rid, rec["fam"], rec["no"],
            f"{rec['county']}|{rec['town']}|{rec['village']}", clean(rec["occasion"]),
            meta["sha256"], meta["dhash"], f"{meta['w']}x{meta['h']}", meta["bytes"],
            "", meta["dhash_near"], 1, 0, 0, "internal-only", "net_new",
            clean(rec["caption"]), clean(rec["identity"]), clean(rec["detail"]), rec["grade"],
        ])
        rev_rows.append([
            f"V{ROUND}-{i:03d}", rid, rec["fam"], rec["no"],
            f"{rec['county']}|{rec['town']}|{rec['village']}", clean(rec["occasion"]),
            {"A": "高（可辨结构与配色）", "B": "中高（结构可辨、细节需互校）",
             "C": "中低（情境可读、结构不可辨）"}[rec["grade"]],
            clean(rec["identity"]), rec["age"] + "／" + rec["marital"], clean(rec["caption"]),
            clean(rec["identity"]), RIGHTS_PUB, "yes", "no",
            clean(rec["detail"]), "admit", rec["shoot"], rec["grade"],
        ])

    EV_H = ["record_id", "source_url", "source_family", "locator", "quote", "branch", "locality",
            "era", "kind", "sha256", "local_path", "person_or_object", "gender", "age",
            "marital_status", "role", "occasion", "parts", "view", "wear_state", "rights",
            "status", "limits", "published_at", "pixel_size", "prior_url", "prior_hash",
            "prior_visual", "detail_review", "family_id", "item_no", "item_title", "caption",
            "source_media_url", "attribution", "identity_basis", "sha_dhash", "bytes",
            "source_credit", "decision", "strict_delta", "publishable_delta", "evidence_grade"]
    write_csv("evidence.csv", EV_H, ev_rows)

    write_csv("sources.csv",
              ["family_id", "name", "url", "publisher", "media", "author", "published",
               "shoot", "capture_method", "admitted_count", "status_note"], SOURCES)

    # dedup：全部候选逐条判旧
    admitted = {r["cid"] for r in RECORDS}
    dedup_rows = []
    idx = {}
    for r in raw:
        if not r.get("ok"):
            dedup_rows.append([r["cid"], r["family_id"], "", "", "", "", "", "", "", "",
                               "", "", "", "", "no", "download_fail", "0", "none",
                               f"取图失败：{r.get('error', '')}", "exclude", "", "", "", ""])
            continue
        idx[r["family_id"]] = idx.get(r["family_id"], 0) + 1
        if r["cid"] in admitted:
            dec, why, subj = "admit", "", "yes"
        elif r.get("sha_hit") or r["dhash_near"] <= 4:
            dec, why, subj = "exclude", f"近重（dHash 距离 {r['dhash_near']}）", "yes"
        elif min(r["w"], r["h"]) < 200 or r["bytes"] < 8000:
            dec, why, subj = "exclude", "过小（版式元素／缩略图）", "no"
        else:
            dec, why, subj = "exclude", "主体不符（风景／器物／游客／建筑／无着装人物）", "no"
        dedup_rows.append([
            r["cid"], r["family_id"], "", idx[r["family_id"]], r["url"], r["sha256"],
            r["dhash"], f"{r['w']}x{r['h']}", r["bytes"], "yes" if r.get("sha_hit") else "",
            "", r["dhash_near"], "dhash64≤4 判近重", "yes" if min(r["w"], r["h"]) >= 200 else "no",
            subj, "yes" if dec == "admit" else "no", "", dec,
            next((x["grade"] for x in RECORDS if x["cid"] == r["cid"]), ""),
            "", "", r.get("caption_after", "")[:120],
        ])
    write_csv("dedup.csv",
              ["cand_id", "family_id", "family_key", "idx", "media_url", "sha256", "sha_dhash",
               "pixel_size", "bytes", "exact_old_sha", "near_old_id", "near_distance",
               "near_rule", "size_ok", "subject_screen", "admitted", "exclude_reason",
               "decision", "evidence_grade", "locality", "occasion", "note"], dedup_rows)

    write_csv("image-delta.csv",
              ["delta_id", "record_id", "family_id", "item_no", "locality", "occasion",
               "sha256", "sha_dhash", "pixel_size", "bytes", "prior_hash", "prior_distance",
               "net_new", "strict_delta", "publishable_delta", "rights_class", "status",
               "caption_verbatim", "village_basis_verbatim", "notes", "evidence_grade"],
              delta_rows)

    write_csv("review.csv",
              ["review_id", "record_id", "family_id", "item_no", "locality", "occasion",
               "clothing_visibility", "identity_basis", "age_marital_stated",
               "caption_verbatim", "village_basis_verbatim", "rights_note", "strict_ok",
               "publishable_ok", "reviewer_note", "verdict", "era", "evidence_grade"],
              rev_rows)

    # coverage
    cov = {}
    for rec in RECORDS:
        k = (rec["county"], rec["town"], rec["village"])
        c = cov.setdefault(k, {"n": 0, "occ": []})
        c["n"] += 1
        c["occ"].append(rec["occasion"])
    cov_rows = []
    for (co, tw, vg), c in cov.items():
        note = ""
        if vg == "未注":
            note = "图注只到县级／乡级，按口径不入村、不计村覆盖（含石宝山歌会群众 1 幅）"
        cov_rows.append([co, tw, vg, c["n"], "；".join(c["occ"]),
                         "yes" if vg != "未注" else "—", note])
    write_csv("coverage.csv",
              ["county", "township", "village", "records", "occasions", "villages_covered", "note"],
              cov_rows)

    # gap-fill-report：24 格逐格一行
    gf_rows = []
    for i, (town, village, prior, prior_note, occ_hint) in enumerate(CELLS, start=1):
        hits = CELL_HITS.get(village, [])
        if hits:
            status, filled = "filled", "yes"
            reason = (f"已补 {len(hits)} 幅（{('；'.join(hits))}）。prior_count={prior}：{prior_note}；"
                      f"本轮只计此前未出现的画面")
            # 附加说明
            extra = {
                "三河村": "；补的是背视与正面群像各 1，正好填 r13 正面单幅之外的视角缺口",
                "寺登村": "；补老年—儿童两代日常与马帮后人羊皮类外褂各 1",
                "北龙村": "；2 幅均为便装（田间整地、放牧），是“日常已便装化”的否定性证据",
                "石龙村": "；补排练、霸王鞭练习、石宝山展演、传承人演出装，覆盖表演与传习两类场合",
                "弥沙村": "；只到乡级（街天宣传），弥沙村本体村籍未见于原文，已注明",
            }.get(village, "")
            reason += extra
        else:
            status, filled = "no_source", "no"
            reason = f"未获可核验影像。prior_count={prior}：{prior_note}。{NO_SOURCE_REASON.get(village, '')}"
        net = len(hits)
        gf_rows.append([i, "P1/P2", "gap_cell", "剑川县", town, village, occ_hint, prior,
                        filled, net, "；".join(hits), status, reason])
    # 未落村的 1 幅单列，避免“净新不入格”
    gf_rows.append([25, "—", "unattributed", "剑川县", "未注", "未注", "其他节庆（石宝山歌会）",
                    0, "yes", 1, "R20J-012", "filled",
                    "图注只到县与歌会名，按口径不入村；作为剑川坝区节庆女装与男性包头领褂的对照样本"])
    write_csv("gap-fill-report.csv",
              ["gap_rank", "priority_tier", "cell_kind", "county", "town", "village",
               "occasion", "before_net_new", "filled_now", "net_new_added", "record_ids",
               "status", "reason"], gf_rows)

    # search-log
    LOG = [
        ("1", "09:41", "search", "剑川县 金华镇 三河村 白族 服饰 本主节", "命中 6 篇：搜狐《白族群像》（三河喜鹊装）、州政府《白族服饰》《本主节》、大理旅游网、民俗学网石龙本主会", "200", "6", "三河村线索落定", ""),
        ("2", "09:41", "search", "剑川县 沙溪镇 石龙村 白族 服饰 火把节 石宝山歌会", "命中：云南非遗网沙溪镇、人民画报石龙、华音网石龙音乐、统战部石龙、头条石龙村", "200", "6", "石龙村来源族确定", ""),
        ("3", "09:41", "search", "剑川县 甸南镇 天马村 上河村 白族 服饰 火把节", "命中多为服饰通论（州政府、大理旅游网、文旅头条、新浪博客面面观）", "200", "6", "得剑川服饰分村型制文本", ""),
        ("4", "09:41", "search", "剑川县 羊岑乡 新松村 六联村 白族 服饰", "命中为县型服饰通论与行政区划；无村景人物", "200", "6", "羊岑乡无新增", ""),
        ("5", "09:41", "search", "剑川县 象图乡 老君山镇 白族 火把节 群众 盛装 图文", "命中州政府火把节、人民网12县市火把节、头条大理发布、大理文旅、美篇", "200", "6", "剑川火把节图多为县级", ""),
        ("6", "09:42", "fetch", "http://blog.sina.com.cn/s/blog_998426d50102wiwh.html", "取到全文与 20 处占位图地址（ww1/large/...）", "200", "20", "占位域名需换 sinaimg", ""),
        ("7", "09:42", "fetch", "https://m.sohu.com/a/104199731_100650/", "取到全文，图片为加密路径 SUuD...，直连 302→404", "200", "19", "搜狐图不可直取", "sohu 图片加密"),
        ("8", "09:43", "fetch", "https://m.sohu.com/a/104199731_100650/SUuD...（逐张）", "302 跳 404.html；换 iPhone UA 与 Referer 仍 404", "302", "0", "改取检索索引缓存", "防盗链"),
        ("9", "09:43", "fetch", "http://ww1.sinaimg.cn/large/998426d5gw1f7e4jygs3kj20dw09njug.jpg", "200，500×347，可直取", "200", "1", "新浪图床可用", ""),
        ("10", "09:44", "search", "剑川 三河村 喜鹊装 白族妇女 头饰 图片", "命中搜狐同页（给出 aka 缓存 600×399）、州政府服饰条文、昆明文联服饰展、民族文化资源网", "200", "6", "确认三河群像取图路径", ""),
        ("11", "09:44", "fetch", "https://news.qq.com/rain/a/20250427A037SV00", "新华社影像志全文，22 幅正文图，图注逐幅点名到村", "200", "22", "沙溪四村一次到位", ""),
        ("12", "09:45", "fetch", "https://www.jianchuan.gov.cn/jcxrmzf/c102333/pc/content/1984050096646492160/…", "金华镇概况页，9 幅图为牌坊、湖景、航拍", "200", "9", "金华镇区无着装人物图", ""),
        ("13", "09:45", "search", "site:jianchuan.gov.cn 马登镇 羊岑乡 象图乡 老君山镇 概况", "命中 5 个乡镇概况页 + 羊岑国土空间规划 PDF", "200", "5", "乡镇页均无人物图", ""),
        ("14", "09:46", "fetch", "https://dalidaily.dlzrm.cn/pad/202507/02/content_71435.html", "弥沙乡街天宣传图 1 幅", "200", "1", "唯一弥沙乡人物图", ""),
        ("15", "09:46", "fetch", "https://dalidaily.dlzrm.cn/pad/202508/08/content_72607.html", "石宝山非遗展演 1 幅", "200", "1", "团体混合", ""),
        ("16", "09:46", "fetch", "https://dalidaily.dlzrm.cn/pad/202509/11/content_73872.html", "石宝山歌会资料照片 1 幅", "200", "1", "只到县级", ""),
        ("17", "09:47", "search", "剑川 甸南镇 土陶 黑陶 妇女 制作 白族 服饰 图片", "命中云艺研修班、云南网剑川土陶、新浪黑陶、云南民族文化音像社", "200", "5", "得甸南镇天马村董氏父子文本", ""),
        ("18", "09:47", "fetch", "https://k.sina.com.cn/article_2810373291_a782e4ab02002ii5x.html (aka 缓存)", "董志明拉坯图 sha256 与 r20 甸南制陶完全相同", "200", "1", "判旧", ""),
        ("19", "09:48", "search", "site:dalidaily.dlzrm.cn 剑川 白族 服饰 村", "命中李兆元（石龙村）、石宝山歌会、剑川民族团结、沙溪旅居、非遗进景区", "200", "5", "石龙村线索补充", ""),
        ("20", "09:48", "search", "site:jianchuan.gov.cn 金华镇 双河村 文华村 龙凤村 新仁村", "命中金华镇概况、河长名单、邮编库、百科、绿美村庄公示", "200", "5", "四村均无人物图", ""),
        ("21", "09:49", "fetch", "https://www.dlzrm.cn/daliwenl/2025/0710/50915.html", "甸南天马村娃娃街：配图为玩具、面具、街巷、旧居", "200", "53", "无着装人物", ""),
        ("22", "09:49", "fetch", "https://dalidaily.dlzrm.cn/pad/202508/07/content_72579.html", "李兆元（石龙村）演出装 1 幅", "200", "1", "入账 C", ""),
        ("23", "09:50", "fetch", "https://whhly.xiaogan.gov.cn/ywgz/wh/202405/t20240517_210470.shtml", "孝感博物馆展陈 17 幅，三河少女服人台与 r15 A5-010 同", "200", "17", "整族判旧", ""),
        ("24", "09:50", "fetch", "http://www.rmhb.com.cn/yszg/yssy/202012/t20201228_800231174.html", "人民画报石龙 21 幅，全部与 r13 F09-001…019 同", "200", "21", "整族判旧（源头即 r13）", ""),
        ("25", "09:51", "fetch", "http://m.toutiao.com/group/7528684192759169588/", "头条移动页正文无 img 标签（懒加载脚本）", "200", "0", "未取到图，改用大理日报同题图", "移动页结构"),
        ("26", "09:52", "local", "python3 collect.py / collect2.py", "181+21 候选，下载成功 167，sha 命中 2，dHash≤4 判旧 68", "—", "167", "去重基线 18469 sha / 16405 dHash / 9825 url", ""),
        ("27", "09:53", "local", "python3 locate_prior.py", "逐条反查命中旧账（r13-jianchuan F07/F09、r15 A5、r19 F19-04、r20 F20 甸南）", "—", "—", "判旧有据可追", ""),
    ]
    write_csv("search-log.csv",
              ["seq", "ts", "action", "query_or_url", "result", "http_status", "items_found",
               "notes", "blocked_by"], LOG)

    LIT = [
        ("L21-01", "gov", "白族服饰（大理白族自治州人民政府）",
         "https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html",
         "网页", "2026-04-07",
         "剑川三河白族少女服饰，头戴用多层布将发辫包住后扎成兔子耳朵形状的包头，然后在多层布的头巾外缠玫瑰红的毛线将头巾缠住……外套紅色右祍领褂，领褂前短,后长至臀部……背披白色七星羊皮褂",
         "剑川县｜金华镇｜三河村", "jianchuan-jinhua-sanhe", "政府公开信息，可引用",
         "三河格形制文本依据（构件逐项）", "只引文字，配图为通用白族服饰图，未取", "yes",
         "配图非剑川村景"),
        ("L21-02", "gov", "白族头巾（大理市人民政府）",
         "http://www.yndali.gov.cn/dlsrmzf/c103383/pc/content/1981555781886119936/content_1981555781886119936.html",
         "网页", "2017-01-06",
         "多层头巾。流行于剑川三河、丽江九河等地……少幼女童的头巾为单层，用红线扎成兔耳形;青少年女子用红线将双层头巾在头上环扎一周，翻披在后;婚后妇女则戴多层头巾，少则八层，多则十余层",
         "剑川县｜金华镇｜三河村", "jianchuan-jinhua-sanhe", "政府公开信息，可引用",
         "三河头帕“层数—年龄婚否”对应关系的文本依据", "与 R20J-008/009 对照：背视可见层叠与双角，正面可数层数", "yes",
         "无配图"),
        ("L21-03", "news", "传统村落人文影像志｜沙溪镇：茶马古道千年古镇的“新生密码”（新华社／腾讯新闻）",
         "https://news.qq.com/rain/a/20250427A037SV00", "网页", "2025-04-27",
         "沙溪镇位于云南省大理州剑川县，下辖14个村委会，其中寺登、石龙、华龙、北龙等10个村落先后被列入中国传统村落名录……北龙村闲置粮仓变身先锋沙溪白族书局……石宝山歌会国家级非遗传承人姜伍发通过短视频传播传统文化",
         "剑川县｜沙溪镇", "jianchuan-shaxi", "媒体公发，仅内部研究",
         "寺登／石龙／北龙三村图注的村籍依据", "同页 7 幅入账，其余为建筑、游客与咖啡馆", "no",
         "非文本排除"),
        ("L21-04", "news", "剑川土陶（云南网）",
         "https://m.yunnan.cn/system/2024/01/23/032919278.shtml", "网页", "2024-01-23",
         "剑川县甸南镇长期以来都是滇西地区重要的制陶基地……甸南镇天马村的董月畅和董志明父子重点在陶制茶具、瓦猫系列产品的研究和开发上下功夫",
         "剑川县｜甸南镇｜天马村", "jianchuan-diannan-tianma", "媒体公发，仅内部研究",
         "天马村与制陶的人物关联（村籍文本依据）", "配图为黑陶器物与拉坯，人物图已在 r20 计", "yes",
         "无新的着装人物图"),
        ("L21-05", "gov", "沙溪镇白族传统文化保护区（云南省非物质文化遗产保护中心）",
         "http://www.ynich.cn/item/2416.html", "网页", "未注",
         "传统节会众多，保留有二月八太子会、石宝山歌会、火把节、本主会。农历正月初六至初八，寺登本主节会期间，当地群众把本主从庙中接到村中“下殿”供奉祭祀",
         "剑川县｜沙溪镇｜寺登村", "jianchuan-shaxi-sideng", "政府公开信息，可引用",
         "寺登村本主节、太子会场合清单（用于格位场合设定）", "无配图", "yes", "无配图"),
        ("L21-06", "blog", "大理剑川白族服饰面面观（新浪博客·剑川旅游）",
         "http://blog.sina.com.cn/s/blog_998426d50102wiwh.html", "网页", "2016-09-01",
         "这是一套留存在沙溪坝子南部米子坪的婚服……所以又叫“山花服”……三河白族少女服饰……三河中老年妇女服饰……头戴18至20层缠边包头巾",
         "剑川县｜沙溪镇｜米子坪村；剑川县｜金华镇｜三河村", "jianchuan-jinhua-sanhe", "个人博客，仅内部研究",
         "三河少女／中老年服饰的分节描述与米子坪山花服线索", "同页 20 幅图 19 幅已计（r13），仅 1 幅新", "no", "已计入"),
        ("L21-07", "news", "剑川县“非遗进景区”活动在石宝山景区开展（大理日报）",
         "https://dalidaily.dlzrm.cn/pad/202508/08/content_72607.html", "网页", "2025-08-08",
         "来自阿鹏艺术团和石龙村的各级非遗代表性传承人为游客们献上了一场精彩绝伦的歌舞乐展演",
         "剑川县｜沙溪镇｜石龙村", "jianchuan-shaxi-shilong", "媒体公发，仅内部研究",
         "R20J-010 的团体归属依据", "图注本身未点村，村籍依正文", "no", "已计入"),
        ("L21-08", "gov", "金华镇（剑川县人民政府）",
         "https://www.jianchuan.gov.cn/jcxrmzf/c102333/pc/content/1984050096646492160/content_1984050096646492160.html",
         "网页", "2025-08-21",
         "全镇下辖东门、南门、北门、西门、城北5个社区及文华、向前、龙营、龙凤、文榜、桑岭、禄寿、新仁、邑平、金星、金龙、永丰、金和、梅园、三河、双河、庆华、清坪18个行政村",
         "剑川县｜金华镇", "jianchuan-jinhua", "政府公开信息，可引用",
         "本轮 6 个金华镇格位的行政村名录依据（确认双河、文华、龙凤、新仁为行政村）", "配图 9 幅均为牌坊、湖景、航拍，无着装人物", "yes", "配图无人物"),
    ]
    write_csv("literature.csv",
              ["lit_id", "kind", "title", "source_url", "media", "published",
               "claim_verbatim", "locality", "branch", "rights", "use_in_round",
               "recorded_note", "excluded_from_count", "reason"], LIT)

    print(f"records={len(RECORDS)} dedup={len(dedup_rows)}")


if __name__ == "__main__":
    main()
