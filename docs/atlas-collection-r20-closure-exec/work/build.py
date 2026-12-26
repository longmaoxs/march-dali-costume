# -*- coding: utf-8 -*-
"""R20 closure-exec: build executed.csv / no-source.csv / remaining-clusters.csv from targets + village evidence."""
import csv, json, collections, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-26"

# 村名 -> 本轮实采证据（q=检索入口, src=代表性来源, img=是否见影像, px=像素, cap=图注是否写村, ctx=正文是否点村, occ=所见图场合, note=判断）
V = {
 "诺邓村": dict(q="云龙 诺邓村 火把节 白族 服饰 图片｜云龙 诺邓村 接本主 回避肃静",
   src=["腾讯/云南文旅厅《诺邓村白族传统文化保护区》(2020-03-10)", "凤凰网《边陲田野笔记·古村诺邓》(2021-08-19)", "学习强国《解码云龙县服饰》", "云南档案网《云南特有少数民族图文档案》"],
   img="yes", px="641x427", cap="no", ctx="yes", occ="接本主/仪仗",
   note="见执“回避/肃静”牌的白族男子列队图，页面主体为诺邓村但图注无村名；场合为本主仪仗而非火把节"),
 "桑岭村": dict(q="剑川 桑岭村 火把节 白族 服饰",
   src=["人大社会学视野网《石龙村田野日志》", "中国民俗学网", "州政府《白族服饰》", "浙理工采风展"],
   img="none", px="", cap="no", ctx="no", occ="",
   note="石龙村日志详记火把节组织（竖火把由新生儿父亲承担），但无桑岭影像"),
 "沙坪村": dict(q="大理 上关镇 沙坪村 开海节 白族 服饰｜沙坪 火把节",
   src=["州政府/大理市政府《白族服饰》", "新浪《沙坪街子1988年，赶街中的白族女子》(640x640)", "广西艺院书目（列“上关镇妇女偏襟马甲”藏品名）"],
   img="yes", px="640x640", cap="yes", ctx="yes", occ="赶街/集市(1988老照片)",
   note="唯一落村图为1988沙坪集市赶街，图注明写“上关镇沙坪集市”；场合为赶街，该格存量已有3条，不入账。开海节/火把节零影像"),
 "大达村": dict(q="云龙 长新乡 大达村 火把节 白族",
   src=["网易《大理非遗·吹吹腔》", "新浪《张杰兴：大达村吹吹腔》", "云南日报", "中工网", "云南非遗网"],
   img="yes", px="800x535", cap="yes", ctx="yes", occ="表演/戏装(吹吹腔)",
   note="吹吹腔剧照图注写“大达村春节演出《扫平江南》”，但为戏装，非常服/节日装；火把节零影像"),
 "天池村": dict(q="云龙 天池村 火把节 白族 服饰",
   src=["州政府/大理市政府《白族服饰》", "民族文化资源网", "搜狐《云龙山地白族服饰》(720x1204 两男孩披蓑衣)"],
   img="yes", px="720x1204", cap="no", ctx="no", occ="日常(县域图)",
   note="所见图为云龙山地白族男孩披蓑衣，无村名；天池村零影像"),
 "挖色村": dict(q="大理 挖色村 火把节 白族 竖火把 图片",
   src=["大理融媒《挖色火把节也太热闹了！》(2026-08-08)", "大理融媒《火把节，海映万焰星火》", "网易/腾讯《火映苍洱》"],
   img="yes", px="960x540", cap="no", ctx="part", occ="火把节",
   note="两张图（盛装妇女群像、竖火把夜景）清晰，正文只写“挖色镇各村”，图注与正文均未点名挖色村"),
 "马久邑村": dict(q="马久邑村 绕三灵 白族 服饰 图注｜马久邑 其他节庆",
   src=["大理发布《绕!三!灵!啦!》(1080x1365)", "云南省博物馆《蝴蝶泉边好梳妆》", "云南非遗网（赵丕鼎）", "国家旅游地理"],
   img="yes", px="1080x1365", cap="no", ctx="yes", occ="绕三灵",
   note="绕三灵盛装群像，正文提“去庆洞村、去马久邑”，图注不落村；表演/其他节庆零村级图注"),
 "河矣城": dict(q="河矣城 洱海神祠 绕三灵 白族 服饰",
   src=["《历史与社会》PDF（杨琼记绕山林）", "大理发布", "云南非遗网（赵彩庭）", "大理融媒"],
   img="yes", px="884x566", cap="no", ctx="yes", occ="绕三灵/龙舞",
   note="寺前龙舞图与盛装群像，图注均不点河矣城；村名仅在正文叙述"),
 "大城村": dict(q="大理 挖色镇 大城村 白族 服饰 村民｜“最美乡村” 大城村",
   src=["大理融媒《最美乡村：质朴天然，“慢”在大城》(2023-07-28, 网易转载)", "关注森林《大理古村落·大城村》", "腾讯《月半文明说》(2023-08-15)"],
   img="yes", px="750x500", cap="part", ctx="yes", occ="日常(择菜)/赶街",
   note="择菜、街市图均见白族着装，图注段落以“大城村日出而作……”收束但未逐图点村；sha 无法校验（CDN 取图失败），不能判净新"),
 "才村": dict(q="大理镇 才村 白族 服饰 村民 生活",
   src=["州政府/大理市政府《白族服饰》", "起点《大理才村腊月二十三》", "OlaChina 英文导览", "云南档案网"],
   img="none", px="", cap="no", ctx="no", occ="",
   note="仅文字（“本地白族大姐的服饰……戴遮阳帽”），零影像"),
 "河尾村": dict(q="上关镇 河尾村 白族 服饰",
   src=["州政府/大理市政府《白族服饰》", "江尾街稿", "白族女装分类稿", "大理旅游网"],
   img="none", px="", cap="no", ctx="no", occ="",
   note="零影像，结果全为县域通用"),
 "桃源村": dict(q="喜洲镇 桃源村 白族 服饰 村民",
   src=["浙理工采风展（周城图）", "州政府/民族文化资源库", "忻州日报《苍山洱海，山水间的家》", "头条《白族婚礼宴席》（桃源白族民俗村，图为堂屋陈设）"],
   img="yes", px="", cap="no", ctx="yes", occ="婚礼(室内陈设)",
   note="婚礼稿图为堂屋陈设无着装人物；桃源村零可用着装影像"),
 "上关村（江尾街）": dict(q="上关村 江尾街 白族 服饰 集市",
   src=["腾讯/搜狐《江尾街能买些啥》(960x480)", "大理融媒《上关，挺好闲的》(1080x700)", "凤凰网(960x719 街景)", "新浪1988沙坪老照片"],
   img="yes", px="1080x719", cap="no", ctx="yes", occ="赶街/集市",
   note="街景前景有白族蓝领褂妇女，图注不落“上关村”；地址行写“上关镇综合农贸市场（江尾街）”"),
 "大建旁村": dict(q="双廊镇 大建旁村 白族 服饰 村民",
   src=["云南网《大年初四接“本主”》(550x733)", "双廊镇志类页", "民族文化资源库"],
   img="yes", px="550x733", cap="no", ctx="yes", occ="本主节",
   note="接本主盛装队伍图，云南网水印可读，正文点名大建旁村；图注不落村"),
 "长育村": dict(q="双廊镇 长育村 白族 服饰",
   src=["图虫《大理长育村接本主》(1200x800)", "州政府/大理市政府《白族服饰》", "民族文化资源库"],
   img="yes", px="1200x800", cap="yes", ctx="yes", occ="本主节",
   note="图虫标题即“大理长育村接本主”，落村落场合；该场合存量已有2条"),
 "青山村": dict(q="双廊镇 青山村 白族 服饰 成年礼",
   src=["大理旅游网", "民族文化资源库", "凤凰网《“搿角子”成人礼》", "民委《白族》"],
   img="none", px="", cap="no", ctx="no", occ="",
   note="零影像；成人礼/头饰文本指剑川、丽江九河，非青山村"),
 "光邑村": dict(q="挖色镇 光邑村 白族 服饰",
   src=["大理融媒《“接本主”共祈愿》(1080x720)", "州政府/大理旅游网", "搜狐《挖色记》"],
   img="yes", px="1080x720", cap="yes", ctx="yes", occ="本主节",
   note="画面横幅“光邑本主节文艺联欢会”，横幅字落村；该场合存量已有4条"),
 "康廊村": dict(q="挖色镇 康廊村 白族 服饰 本主",
   src=["开屏新闻/大理发布《海印接本主》", "上科大挖色实践纪实", "蚂蜂窝挖色", "莲池会论文（田野含康廊村）"],
   img="none", px="", cap="no", ctx="no", occ="",
   note="康廊无独立影像；本主节格为 E0“待核”，按关格判定不采集"),
 "海印村": dict(q="大理 海印村 火把节 白族｜海印 接本主",
   src=["大理融媒《火把节，海映万焰星火》(960x540, 小普陀广场)", "开屏新闻/大理发布《海印接本主》", "上科大挖色实践纪实"],
   img="yes", px="960x540", cap="part", ctx="yes", occ="火把节/本主节",
   note="海印小普陀广场火把节群像与接本主图，场合均已有存量（本主10、开海1、祭仪1）"),
 "弥井村": dict(q="剑川 弥沙乡 弥井村 白族 服饰",
   src=["网易/搜狐《盐马古道遇弥井》(2022-09/10)", "昆明信息港《剑川弥井》(2022-04-26, 800x534)", "搜狐《四月八农耕文化》", "大理文旅《弥沙河畔春意浓》", "搜狐《弥井纪实》(2017)"],
   img="yes", px="800x534", cap="yes", ctx="yes", occ="四月八农耕文化节(民俗宗教活动)",
   note="图注“弥井村里的妇女们穿上剑川传统服饰‘衣子比甲’，盛装参加弥井农历四月初八农耕文化节”落村落服饰；场合为四月八节庆巡游，格表无对应格，不硬塞进祭仪"),
 "石龙村": dict(q="剑川 沙溪镇 石龙村 白族 日常 服饰",
   src=["人民画报《剑川白族民间歌舞乐之乡——石龙》(2020-12-28)", "豆丁田野论文（石龙日常装）", "州政府《白族服饰》", "剑川型服饰论文"],
   img="yes", px="900x604", cap="yes", ctx="yes", occ="表演/歌舞",
   note="图注“身着剑川传统白族服装的石龙村群众”落村落服饰，但图为霸王鞭歌舞场面；日常存量已有1条，表演15条"),
 "三河村": dict(q="剑川 金华镇 三河村 白族 丧葬 孝服",
   src=["期刊网《剑川民间传统丧葬习俗探析》", "云南省图书馆《丧葬习俗》(640x382)", "新浪/天堂纪念通稿"],
   img="yes", px="640x382", cap="no", ctx="no", occ="丧葬(无村名)",
   note="孝布六尺/八尺、孝衣孝鞋细节详备但未点村；出殡图为县域通稿，无村籍"),
 "黄梅村": dict(q="兰坪 营盘镇 黄梅村 白族 服饰",
   src=["搜狐/新华网《年猪饭民俗展演》(2026-12-11/18, 900x511)", "怒江大峡谷网《开益》(2025-01-17)", "云南日报《腊八节》(2026-01-29, 1400x933)", "兰坪县政府第一届腊八节(1080x720)"],
   img="yes", px="1400x933", cap="part", ctx="yes", occ="其他节庆(年猪饭/腊八)/劳作(背松毛)",
   note="村名在正文（黄梅村/黄梅水库）与活动地点；图注“背松毛传统劳动活动”不落村"),
 "文兴社区": dict(q="兰坪 金顶镇 文兴社区 白族 服饰",
   src=["兰坪县政府《二月会阅庙仪式》(553x312)", "兰坪县政府《非遗进校园·白族刺绣》(553x257)", "云南网《张岳芳：针尖上的艺术》(666x442)", "云南民族博物馆藏品页"],
   img="yes", px="553x312", cap="no", ctx="part", occ="祭仪(阅庙)/劳作(刺绣教学)",
   note="社区级图 553x312、553x257 短边不足 400px（门槛不放宽）；张岳芳刺绣图未点村"),
 "萂村": dict(q="宾川 萂村 白族 服饰 劳作 日常",
   src=["腾讯《非遗宾川·萂村拾韵——萂村白族服饰》(2026-04-28, 823x586/567x456)", "宾川融媒《〈萂村〉影像文献档案刊印》", "搜狐《萂村白族刺绣的绣娘绣郎》(1080x720 绣品特写)", "关注森林《奶奶的剪纸》(450x253)", "云南网/乡土文化能人《萂村白族刺绣》"],
   img="yes", px="823x586", cap="no", ctx="yes", occ="服饰陈列/刺绣工艺",
   note="群像与三视图清晰但不逐图点村；刺绣做工图仅 450x253（短边不足 400px）或 1080x720 静物无人物"),
 "萂村黑家邑": dict(q="宾川 萂村 黑家邑 白族 服饰",
   src=["宾川融媒《正月初二接本主／正月初六送本主·黑家邑》(2026-02-10, 1280x853)", "腾讯《萂村白族服饰》", "关注森林《萂村游记》(1024x677)"],
   img="yes", px="1280x853", cap="part", ctx="yes", occ="本主节(耍龙)",
   note="耍龙图正文点“黑家邑古村”，图注不落村；日常/劳作/丧葬/婚礼零影像"),
 "沙址村": dict(q="鸡足山镇 沙址村 白族 日常 劳作 服饰｜沙址 火把节",
   src=["宾川融媒《鸡足山镇白族刺绣 指尖上的幸福传承》(2021-04-29, 900x506)", "云南网/新华网同题(919x517)", "搜狐《指尖上的技艺》(1080x622 鞋垫在手)", "人民图片《宾川县沙址村村民欢度火把节》(2019-07-27)"],
   img="yes", px="1080x622", cap="no", ctx="yes", occ="劳作/工艺(刺绣)/火把节",
   note="刺绣图落“沙址村委会白草龙村”（正文），图注不落村、画面无着装人物；人民图片火把节图说明落沙址村但场合无对应格"),
 "文盛街": dict(q="弥渡 密祉 文盛街 白族 服饰 日常生活",
   src=["云南非遗保护网《弥渡县密祉乡文盛街村汉族传统文化生态保护区》", "州政府/大理市政府《白族服饰》", "云南档案网", "Chinese-Showcase 英文稿"],
   img="none", px="", cap="no", ctx="no", occ="",
   note="官方名录将文盛街列为“汉族传统文化生态保护区”，姊妹装为清末汉族风格；族属与格定义需先核，零白族影像"),
 "大营村（七宣）": dict(q="祥云 禾甸 大营村 七宣 白族 服饰",
   src=["关注森林《崇尚自然 乐享田园——祥云县七宣村》(1080x608)", "云南网《祥云七宣村…万人欢庆哑巴节》(800x532)", "风花雪月网《祥云大山里的“双料”非遗村》(1080x720)", "腾讯《农文旅融合发展》(641x427)"],
   img="yes", px="1080x720", cap="no", ctx="yes", occ="哑巴节(彝族)",
   note="哑巴节为七宣彝族村节庆，着装以彝族为主；白族着装仅零星出现于多民族杂居场景，图注不落村"),
 "新华村": dict(q="鹤庆 草海镇 新华村 白族 服饰 日常",
   src=["州政府《白族服饰》（新华村制银）", "州政府《穿在身上的“风花雪月”》(1000x1502 甸南新娘装)", "大理旅游网", "搜狐《鹤庆白族服饰的“一点红”》", "期刊网《甸南与甸北白族服饰差异》"],
   img="yes", px="1000x1502", cap="no", ctx="part", occ="新娘装(甸南型)",
   note="新华村在文中仅作为“制银之乡”出现，着银饰的新娘装图为鹤庆甸南型，不落新华村"),
 "化龙村": dict(q="鹤庆 金墩乡 化龙村 白族 服饰",
   src=["鹤庆县政府《匠心、技艺、情怀，惊艳时光的甸南刺绣》(2020-04-30, 600x689)", "搜狐《甸南刺绣传承人杨文焕》", "云南网《杨文焕：一针六十年》", "云南省委统战部《甸南刺绣 绣出美好生活》(460x345)", "文旅头条《鹤庆化龙村：迷人的白族新娘装》"],
   img="yes", px="600x689", cap="yes", ctx="yes", occ="劳作/工艺(刺绣)",
   note="杨文焕着甸南装持童帽，图后首段“鹤庆县金墩乡化龙村，杨文焕在这里用飞针走线……”即图注段、落村落人；但该图 sha256 已在 records-v5（登记为“展览/陈列”），属存量，非净新"),
 "西城尾村": dict(q="大理 银桥镇 西城尾村 白族 服饰 丧事",
   src=["新京报《故乡里的中国⑮｜通过小红书，在大理过别样春节》(2024-02-23)", "腾讯同题", "美篇《下关人的葬礼》", "云南省图书馆《丧葬习俗》"],
   img="yes", px="1080x1920", cap="no", ctx="yes", occ="日常(老人新年照)",
   note="正文写“为银桥镇西城尾村的老人策划这次拍摄”“四位奶奶穿靛蓝对襟上衣”，图注不落村；丧事仅通稿文字，零影像"),
 "城北村": dict(q="喜洲镇 城北村 白族 婚礼 嫁衣",
   src=["今日头条/九派《苍山洱海间，一场活态传承的白族传统婚礼》(1080x1080, 湾桥镇)", "网易《白族传统婚俗——正喜》(660x372, 周城)", "腾讯/大理文旅《去有风的地方》婚服稿", "浙理工采风展"],
   img="yes", px="1080x1080", cap="no", ctx="no", occ="婚礼(湾桥/周城)",
   note="白族婚礼图均为湾桥镇、周城村，画面无城北村标识；城北村婚礼零影像"),
 "古生村": dict(q="古生村 火把节 白族 服饰",
   src=["腾讯/网易《大理古村落·古生村》火把节节选", "大理融媒《火映苍洱》(163 截屏 660x256)", "R20 torches 轮已落账 2 幅（火把节 C）"],
   img="yes", px="660x256", cap="no", ctx="yes", occ="火把节",
   note="火把节截屏图短边 256px 不合格；该格（其他节庆）已由存量 2 幅火把节 C 级落账，属存量关格"),
 "龙龛村": dict(q="大理 龙龛村 白族 服饰 村民",
   src=["腾讯《大理风物丨龙下登村“耍香龙”》(2024-08-16, 960x640)", "简书《七月的龙龛耍香龙》", "美篇《游在云南大理龙龛古渡》", "州政府《白族服饰》"],
   img="yes", px="960x640", cap="yes", ctx="yes", occ="耍香龙(七月民俗)",
   note="落村图为龙下登村（龙龛村委会）耍香龙，图注段点村；该民俗场合已有存量"),
}

STRUCT = {"丧葬/孝服", "祭仪/供物", "婚礼/嫁衣"}

rows = list(csv.DictReader(open(os.path.join(BASE, "work/targets.csv")))
)
def vinfo(v): return V.get(v, dict(q="—", src=[], img="none", px="", cap="no", ctx="no", occ="", note="本轮未取得村名级结果"))

exec_rows, ns_rows = [], []
def vkey(r):
    v = r["village"].strip()
    if v: return v
    s_ = r["site"].strip()
    for sep in ("（", "("):
        if sep in s_: s_ = s_.split(sep)[0]
    return {"马久邑": "马久邑村"}.get(s_, s_)

for r in rows:
    v = vkey(r)
    info = vinfo(v)
    occ = r["occasion"]
    if r["recommendation"] == "待核":
        outcome, kind = "not_collected", "cell_undefined"
        grade, net = "", 0
        note = "E0 待核格（格定义不明/疑与本主节重叠）：按关格判定“交矩阵维护者删格或改格，不派采集”，本轮不采不入账"
    elif occ in STRUCT:
        outcome, kind, grade, net = "no_source", "structural_no_public", "", 0
        note = "私域仪礼（%s）：村名级检索未见该场合公开影像；同村仅见：%s。%s" % (
            occ, info["occ"] or "无影像", info["note"])
    elif info["img"] == "none":
        outcome, kind, grade, net = "no_source", "no_image", "", 0
        note = "连图都没有：" + info["note"]
    elif info["cap"] in ("no",):
        outcome, kind, grade, net = "no_source", "image_no_caption", "", 0
        note = "见得到图但图注不落村：" + info["note"]
    elif info["cap"] == "part":
        outcome, kind, grade, net = "no_source", "image_no_caption", "", 0
        note = "见得到图，图注/图注段含蓄点村但不逐图落村，按“图注不落村”记 no_source：" + info["note"]
    else:
        outcome, kind, grade, net = "no_source", "occasion_mismatch", "", 0
        note = "图注落村但场合不属本格：" + info["note"]

    ex = dict(cell_id=r["cell_id"], row_no=r["row_no"], county=r["county"], town=r["town"], village=v,
              site=r["site"], occasion=occ, priority_score=r["priority_score"], priority_tier=r["priority_tier"],
              recommendation=r["recommendation"], entries_searched=info["q"], n_sources=len(info["src"]),
              key_sources=" ; ".join(info["src"]),
              image_seen=("no" if occ in STRUCT else ("yes" if info["img"] == "yes" else "no")),
              image_px=(info["px"] if occ not in STRUCT else ""),
              caption_village=(info["cap"] if occ not in STRUCT else "n/a"),
              context_village=(info["ctx"] if occ not in STRUCT else "n/a"),
              outcome=outcome, no_source_kind=kind, evidence_grade=grade, net_new=net,
              note=note, session_date=DATE)
    exec_rows.append(ex)
    if outcome == "no_source":
        # 缺什么类型材料
        if kind == "structural_no_public":
            need = "活动组织方式（内部授权/在场许可）+ 图片；图注需写村籍"
        elif kind == "no_image":
            need = "图片（村级现场影像）+ 图注写村"
        elif kind == "occasion_mismatch":
            need = "该场合的村级图注（图已有、格不匹配）"
        else:
            need = "图注写村（图已有，缺村籍标注）"
        ns_rows.append(dict(cell_id=r["cell_id"], county=r["county"], town=r["town"], village=v, occasion=occ,
                            priority_score=r["priority_score"], no_source_kind=kind, image_seen=ex["image_seen"],
                            image_px=(info["px"] if occ not in STRUCT else ""),
              caption_village=(info["cap"] if occ not in STRUCT else "n/a"),
              context_village=(info["ctx"] if occ not in STRUCT else "n/a"),
                            need_material=need, representative_source=info["src"][0] if info["src"] else "",
                            note=note, session_date=DATE))

os.chdir(BASE)
with open("executed.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(exec_rows[0].keys())); w.writeheader(); w.writerows(exec_rows)
with open("no-source.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(ns_rows[0].keys())); w.writeheader(); w.writerows(ns_rows)

# 真剩余清单：按县镇聚簇
groups = collections.defaultdict(list)
for r in exec_rows:
    if r["outcome"] == "no_source":
        groups[(r["county"], r["town"])].append(r)
clusters = []
for (county, town), items in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    occ = collections.Counter(i["occasion"] for i in items)
    kinds = collections.Counter(i["no_source_kind"] for i in items)
    villages = sorted(set(i["village"] for i in items))
    priv = sum(occ[k] for k in occ if k in STRUCT)
    # 主缺材料
    if priv / len(items) >= 0.6:
        need = "活动组织方式（私域仪礼的在场授权）+ 图片 + 图注写村籍"
    elif kinds.get("no_image", 0) >= len(items) * 0.5:
        need = "图片（村级现场影像）+ 图注写村"
    else:
        need = "图注写村籍（图多有、村籍无）"
    clusters.append(dict(cluster_id="RC-%02d" % (len(clusters) + 1), county=county, town=town,
                         cells=len(items), villages=" / ".join(villages),
                         occasion_mix=" ".join("%s:%d" % (k, c) for k, c in occ.most_common()),
                         private_domain_share="%.0f%%" % (100.0 * priv / len(items)),
                         no_source_kinds=" ".join("%s:%d" % (k, c) for k, c in kinds.most_common()),
                         missing_material=need,
                         note="私域格占 %d/%d" % (priv, len(items))))
with open("remaining-clusters.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(clusters[0].keys())); w.writeheader(); w.writerows(clusters)

print("executed", len(exec_rows), "no_source", len(ns_rows), "clusters", len(clusters))
print(collections.Counter(r["outcome"] for r in exec_rows))
print(collections.Counter(r["no_source_kind"] for r in exec_rows))
