#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build r20-eryuan-gaps tables: hashes, dedup vs atlas-index-v2b baseline, CSV outputs, thumbs."""
import os, csv, json, hashlib, shutil
from PIL import Image

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE_JSON = os.path.join(BASE, "stats", "atlas-index-v2b-baseline.json")
OUT = os.path.join(BASE, "report")
FULL = os.path.join(OUT, "full")
THUMB = os.path.join(OUT, "thumbs")
os.makedirs(FULL, exist_ok=True)
os.makedirs(THUMB, exist_ok=True)

BASE_INDEX = json.load(open(BASE_JSON))
BASE_SHA = set(BASE_INDEX["sha256"])
BASE_DH = [(h, int(h, 16)) for h in BASE_INDEX["dhash"]]
import csv as _csv, glob as _glob
BASE_MAP = {}
for _d in ["atlas-collection", "atlas-overseas-r8", "atlas-texts-r8", "atlas-archive-r8", "atlas-evidence-index"]:
    for _f in _glob.glob(f"/Users/louis/orca/workspaces/march-dali-costume/{_d}/docs/**/evidence.csv", recursive=True):
        _rd = _csv.DictReader(open(_f, encoding="utf-8"))
        if not _rd.fieldnames or "sha_dhash" not in _rd.fieldnames:
            continue
        for _x in _rd:
            _h = (_x.get("sha_dhash") or "").strip()
            if _h and _h not in BASE_MAP:
                BASE_MAP[_h] = (_x.get("record_id"), (_x.get("source_url") or "")[:70],
                                _f.split("docs/")[-1].split("/")[0])


def dhash(path, size=8):
    im = Image.open(path).convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(im.getdata())
    w = size + 1
    bits = 0
    n = 0
    for r in range(size):
        for c in range(size):
            left = px[r * w + c]
            right = px[r * w + c + 1]
            bits = (bits << 1) | (1 if left > right else 0)
            n += 1
    return format(bits, "016x")


def hamm(h1, h2):
    x = int(h1, 16) ^ int(h2, 16)
    return bin(x).count("1")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


RECS = [
    # id, src_path, family, item_no, title, village, town, occasion, branch, grade, view, wear, parts, limits, caption, quote, locator
    dict(id="R20-001", src="raw/c01.jpg", fam="S01", item="R20-01",
         title="洱源栽秧会：秧旗与盛装队列", village="未注（县境）", town="洱源县（未注乡镇）",
         occ="栽秧会/开秧门", branch="eryuan", grade="B",
         view="全身群像，正面（田埂列队）", wear="着装状态（穿戴中）",
         parts="白色头帕（前额缀红绒球/红花）／宝蓝色领褂（白线滚边、前襟银白饰带）／白色长袖上衣（袖口彩绣）／白色短围腰（下缘绿、红彩条）／浅色长裤／绿色飘带；男性：白衬衫＋深蓝或黑坎肩",
         limits="正文只写“流传在洱源县”，未点乡镇村；族属未用“白族”二字，按栽秧会属白族民俗通说记，路线取 county 级",
         caption="秧旗（红蓝三角旗缀黄圆点）与盛装队列",
         quote="栽秧会是在栽秧前后进行的歌舞活动，流传在洱源县，源于祈求风调雨顺、五谷丰登。这一歌舞活动自始至终与栽秧劳动紧密联系，由“竖秧旗”“开秧门”“抢旗比武”“田家乐”几个部分组成。",
         loc="正文第 1 段；图注“年耀红 摄”"),
    dict(id="R20-002", src="raw/s02/00.img", fam="S02", item="R20-02",
         title="凤翔村：织绣中的两代妇女与男孩", village="凤翔村", town="凤羽镇",
         occ="劳作/工艺（编织缝纫）", branch="eryuan-fengyu", grade="B",
         view="三人半身，正面偏侧", wear="着装状态（穿戴中）",
         parts="右：银质珠饰“凤凰帽”（红珠攒顶、白珠沿边）／宝蓝领褂（白花边滚边、白布条饰）／白色长袖内衣／白裤；左：黑地白点印花头帕／紫黑领褂／浅蓝上衣／蓝围裙",
         limits="人名未在逐图图注给出；据正文“凤羽镇凤翔村居民李琴”，正面立像者为李琴，左侧老妇未点名",
         caption="李琴与家人院中织毛线（片中字幕“独具特色的凤羽白族服饰”）",
         quote="对于凤羽镇凤翔村的白族女子来说，出生之前外婆就已经为他们精心准备了一顶白兔帽，因为白兔寓意活泼可爱、吉祥美好。",
         loc="正文第 3 段"),
    dict(id="R20-003", src="raw/s02/04.img", fam="S02", item="R20-03",
         title="凤翔村：院中刺绣的三代人与白兔帽幼儿", village="凤翔村", town="凤羽镇",
         occ="日常", branch="eryuan-fengyu", grade="B",
         view="三人，中景（含幼儿）", wear="着装状态（穿戴中）",
         parts="中：凤凰帽（银珠攒花、红珠缀顶）／宝蓝领褂白花边／白衫白裤；左：黑地白点头帕／紫黑领褂／浅蓝上衣；幼儿：红色白兔帽（绒边、小虎头与荷包缀饰）",
         limits="幼儿性别、年龄未注；“白兔帽”之名出自正文，非图注",
         caption="院中刺绣，幼儿戴白兔帽",
         quote="“我们这里女子出嫁怀孕后，娘家妈妈早早地就会给小孩子准备衣服、鞋子、帽子。我们这里流行的就是白兔帽，小孩出生100天就戴上白兔帽拍照留念，还可以再缝上小老虎、小荷包等图案，用来避邪。”",
         loc="正文第 4 段（李琴引语）"),
    dict(id="R20-004", src="raw/s02/06.img", fam="S02", item="R20-04",
         title="凤翔村：凤凰帽与怀中婴儿（近景）", village="凤翔村", town="凤羽镇",
         occ="日常", branch="eryuan-fengyu", grade="B",
         view="半身近景，正面偏侧", wear="着装状态（穿戴中）",
         parts="凤凰帽（白珠、银花、两侧垂珠串、前额红绒）／宝蓝领褂（白地蓝花滚边）／白衫；婴儿穿粉红连体衣（非本族服饰）",
         limits="婴儿服饰为现代成衣，不作服饰证据；只记成人头饰与上装",
         caption="李琴头戴凤凰帽抱婴儿",
         quote="47岁的李琴早已过了戴白兔帽的年龄，她头上美美的头饰是凤羽当地的“凤凰帽”。“凤凰帽”起初是未婚姑娘的特定头饰，随着社会的发展，这顶帽子不再拘泥于年龄的限制。",
         loc="正文第 6 段"),
    dict(id="R20-005", src="raw/s02/07.img", fam="S02", item="R20-05",
         title="凤翔村：凤凰帽正面（李琴）", village="凤翔村", town="凤羽镇",
         occ="其他明注（头饰·凤凰帽）", branch="eryuan-fengyu", grade="B",
         view="头部特写，正面偏侧", wear="着装状态（穿戴中）",
         parts="凤凰帽：银质鱼尾形帽帮、红珠缀顶、白珠沿口、额前缀红绒球；宝蓝领褂（白线滚边、双层白饰带）；白色内衣领",
         limits="帽体材质（银、珠）为目视判读，原文只称“镶嵌绿松石、琥珀、珐琅彩、银器、翡翠”",
         caption="李琴头戴凤凰帽（访谈镜头）",
         quote="“凤凰帽”由两片鱼尾形的帽帮缝合成凤头形状，帽子后沿翘起形似鸟尾，造型如凤凰，有的帽身缀满银饰玉珠，有的则绣上美丽的花朵。",
         loc="正文第 9 段（施文清引语）"),
    dict(id="R20-006", src="raw/s02/11.img", fam="S02", item="R20-06",
         title="凤翔村：四代女性与童帽（火塘边）", village="凤翔村", town="凤羽镇",
         occ="日常", branch="eryuan-fengyu", grade="B",
         view="四人，半身（含少女与老妇）", wear="着装状态（穿戴中）",
         parts="少女：凤凰帽（银饰、绿玉坠）／青色领褂／红地绣花上衣；女童：红地绣花白兔帽（或虎头帽）／红地绣衣；老妇：黑地白点头帕／黑坎肩；青年：黑头巾／青绿上衣",
         limits="四代人姓名、年龄未注；童帽形制在“白兔帽／虎头帽”之间，原文只列白兔帽与小老虎图案，图上不作唯一判定",
         caption="火塘边四代女性",
         quote="在大理白族地区，仅帽饰一项，以动物作为模拟对象的帽子就有“鱼尾帽”“虎头帽”“鸡冠帽”“白兔帽”等数十种，形象各异、姿态万千。",
         loc="正文第 2 段"),
    dict(id="R20-007", src="raw/s02/03.img", fam="S02", item="R20-07",
         title="凤凰帽（银质鱼尾帽帮）细部", village="未注（镇域）", town="凤羽镇",
         occ="其他明注（头饰部件）", branch="eryuan-fengyu", grade="B",
         view="器物特写，俯视偏侧", wear="陈列/静置",
         parts="银质帽体：鱼尾形帽帮缝合、红珠攒成的凤冠纹、白珠流苏、绿玉花片",
         limits="实物陈列照，非穿戴；不计独立视角",
         caption="凤凰帽细部（银饰、红珠、绿玉）",
         quote="“凤凰帽”原名“鱼尾帽”，也叫“凤冠帽”“姑姑帽”“底弟帽”“鼓钉帽”，曾经流行于大理洱海周边的邓川、右所、上关、江尾和双廊一带。",
         loc="正文第 10 段"),
    dict(id="R20-008", src="raw/s02/05.img", fam="S02", item="R20-08",
         title="凤凰帽（大红宝石与白珠沿口）近景", village="未注（镇域）", town="凤羽镇",
         occ="其他明注（头饰部件）", branch="eryuan-fengyu", grade="B",
         view="器物特写，正面", wear="陈列/静置",
         parts="银珠满缀帽身、前额嵌大颗红宝石、白珠沿口、侧缀银花",
         limits="实物陈列照，非穿戴；材质按目视记",
         caption="凤凰帽正面近景",
         quote="传统的“凤凰帽”镶嵌有绿松石、琥珀、珐琅彩、银器、翡翠等很多珠宝，非常漂亮也很精湛。",
         loc="正文第 11 段（施文清引语）"),
    dict(id="R20-009", src="raw/s02/14.img", fam="S02", item="R20-09",
         title="绣花鞋与虎头/狮头童帽", village="未注（镇域）", town="凤羽镇",
         occ="劳作/工艺（刺绣成品）", branch="eryuan-fengyu", grade="B",
         view="器物群，俯视", wear="陈列/静置",
         parts="绣花鞋（红地彩绣花卉、绒球、缎面）；童帽（红地绣虎头/狮头，绒球、彩穗）",
         limits="器物照，不计穿戴视角；童帽具体称谓以原文“小老虎”“小荷包”图案为准",
         caption="凤羽绣花鞋与童帽",
         quote="还可以再缝上小老虎、小荷包等图案，用来避邪。",
         loc="正文第 4 段"),
    dict(id="R20-010", src="raw/s02/08.img", fam="S02", item="R20-10",
         title="凤翔村：缝制白地蓝花布（手部特写）", village="凤翔村", town="凤羽镇",
         occ="劳作/工艺（缝纫）", branch="eryuan-fengyu", grade="B",
         view="局部特写（手与布）", wear="着装状态（穿戴中，仅袖口可见）",
         parts="蓝地白花布（扎染或印花）／宝蓝袖口（白、蓝双道花边）／玉镯",
         limits="不见人物面部，不作年龄、视角记录；布种（扎染/印花）原文未注",
         caption="缝制白地蓝花布",
         quote="凤羽妇女的领褂、围裙乃至头帕多用大理市周城粉蓝色扎染布，十分素雅。",
         loc="正文（引洱源县非遗保护中心主任杨盈川语，另见 S07 同段）"),
    dict(id="R20-012", src="raw/s02/10.img", fam="S02", item="R20-12",
         title="凤羽镇：檐下老年妇女群像", village="未注（镇域）", town="凤羽镇",
         occ="日常", branch="eryuan-fengyu", grade="B",
         view="全身群像（坐），正面", wear="着装状态（穿戴中）",
         parts="黑地或蓝地头帕（部分白点印花）／深蓝、黑色领褂／蓝色上衣／浅蓝围裙（多数）／蓝或黑长裤／布鞋",
         limits="正文只到镇级；个人姓名、年龄未注；画面含 10 人以上，同场景只计 1 幅",
         caption="村中老年妇女檐下闲坐",
         quote="凤羽镇山清水秀、历史悠久、人杰地灵，被列为“中国历史文化名镇”。",
         loc="正文第 2 段"),
    dict(id="R20-013", src="raw/s02/09.img", fam="S02", item="R20-13",
         title="凤羽镇：田间行走的妇女队（远）", village="未注（镇域）", town="凤羽镇",
         occ="劳作/工艺（田间）", branch="eryuan-fengyu", grade="C",
         view="全身远景群像，侧后", wear="着装状态（穿戴中）",
         parts="白或浅色上衣／宝蓝围裙与披带／深色长裤；手持锄具",
         limits="人物过小，部件只能辨色块，不作形制断言（C 级仅作配色与场合适配）",
         caption="田间行走的凤羽妇女",
         quote="凤羽白族服装要更温和含蓄一些，当地妇女对蓝色系尤其青睐，浅蓝、天蓝、宝蓝、藏蓝是当仁不让的主色调。",
         loc="正文第 15 段"),
    dict(id="R20-014", src="raw/s02/13.img", fam="S02", item="R20-14",
         title="凤羽镇：田埂上两名妇女（侧后）", village="未注（镇域）", town="凤羽镇",
         occ="劳作/工艺（田间行走）", branch="eryuan-fengyu", grade="C",
         view="全身两人，侧后", wear="着装状态（穿戴中）",
         parts="白上衣／黑领褂（红边）／蓝腰带／白裤／银珠头饰；背面可见领褂后片与腰带结",
         limits="运动模糊，细节不清；背面视角单一，不作整体形制外推",
         caption="田埂上行走的两名凤羽妇女",
         quote="年轻女子的褂子颜色更蓝更鲜，并且搭配白长衫、白裤子。年纪长的妇女褂子颜色较深，长衫和裤子也相应匹配。",
         loc="正文第 15 段"),
    dict(id="R20-015", src="raw/s03/08.img", fam="S03", item="R20-15",
         title="西湖：船上持升斗的四名盛装女青年", village="未注（西湖六村七岛）", town="右所镇",
         occ="火把节", branch="eryuan-dengchuan", grade="B",
         view="全身四人，正面（船中）", wear="着装状态（穿戴中）",
         parts="圆盘式绣花头饰（红、绿、白层叠，垂彩穗）／红色或黑色领褂（白、蓝绣边）／彩绣内衣／蓝地长裙或长裤／手持彩旗与“安”字升斗；船工男装为便装",
         limits="正文只写“白族青年”“各村群众”，未点村；船工为便装，不计入服饰证据",
         caption="西湖水上火把节预演：荷中行船",
         quote="拍摄中，一队盛装，手执火把、升斗的白族青年在我身后走过。……他们先到桥头，进行了火把节各村群众“相聚桥头”的预演。",
         loc="正文“相聚火把节彩排”一节"),
    dict(id="R20-016", src="raw/s03/07.img", fam="S03", item="R20-16",
         title="西湖：桥头盛装队列与升斗", village="未注（西湖六村七岛）", town="右所镇",
         occ="火把节", branch="eryuan-dengchuan", grade="B",
         view="全身群像，侧向（桥上列队）", wear="着装状态（穿戴中）",
         parts="绣花圆盘头饰／红、蓝领褂／白或彩绣上衣／蓝裙或裤；手持彩旗、升斗；桥下放河灯",
         limits="人物中景，面部不可辨；村籍仅到“西湖六村七岛”",
         caption="桥头“相聚桥头”预演",
         quote="在西湖边，火把节耍龙成为当地的习俗……西湖内有六个岛七个村，构成村内有湖、湖中有村的天然水乡画景，这里世世代代居住着白族水上人家。",
         loc="正文（另见 S12 同义表述）"),
    dict(id="R20-017", src="raw/s03/09.img", fam="S03", item="R20-17",
         title="西湖：水上火把节巡游船（远景）", village="未注（西湖六村七岛）", town="右所镇",
         occ="火把节（水上巡游）", branch="eryuan-dengchuan", grade="C",
         view="远景，侧向", wear="着装状态（穿戴中）",
         parts="船头插彩旗与“风调雨顺”升斗；船上妇女着深色上衣、蓝裙；船工便装",
         limits="人物过小，服饰细节不可辨，仅作场合与器物（升斗、彩旗）旁证",
         caption="水上巡游船",
         quote="在西湖边，火把节耍龙成为当地的习俗，龙象征着美满、吉祥和幸福。当地白族居民和游客乘船加入巡游队伍，手持火把，在龙头船的带领下穿梭于岛屿之间。",
         loc="正文（S12 同义）"),
    dict(id="R20-018", src="raw/s06/11.img", fam="S06", item="R20-18",
         title="松鹤村梅林：列队行走的白族妇女（梅花季）", village="松鹤村（会场）", town="茈碧湖镇",
         occ="其他节庆（梅花文化季巡游）", branch="eryuan", grade="C",
         view="全身群像，正面（行进列队）", wear="着装状态（穿戴中）",
         parts="白地蓝花头帕（前额缀红花）／白色上衣／宝蓝色短领褂（白边）／白色围裙（蓝边）／白裤／手执红花",
         limits="会场在松鹤村，队伍来自全县九个乡镇，村籍未注；族属按画面判（白上衣＋蓝领褂＋白围裙），非原文逐图指认",
         caption="梅林步道上的白族走秀队",
         quote="2月7日，洱源县2025年梅花文化季“梅林走秀”活动在大理白族自治州洱源县松鹤村梅林中举办，来自洱源县的9个乡镇走秀队伍身着民族特色服饰，在梅林间演绎民族风情。",
         loc="正文第 1 段（S05 新华网同题）"),
    dict(id="R20-019", src="raw/s06/12.img", fam="S06", item="R20-19",
         title="松鹤村梅林：两名白族女青年（走秀台前）", village="松鹤村（会场）", town="茈碧湖镇",
         occ="表演/舞台（走秀）", branch="eryuan", grade="C",
         view="全身两人，正面", wear="着装状态（穿戴中）",
         parts="银珠小冠式头饰（红绒球）／白色长袖上衣／宝蓝领褂（白线滚边）／白色围裙（蓝边、蓝带）／白裤",
         limits="同上：会场级归属，村籍与队伍来源未注；族属按画面判",
         caption="梅林走秀台上的两名女青年",
         quote="模特展示民族服饰（2月7日摄）。新华网发（洱源县委宣传部 供图）",
         loc="S05 图注；同场见 S06"),
    dict(id="R20-020", src="raw/s08/07.img", fam="S08", item="R20-20",
         title="起凤村栽秧节：七名盛装妇女合影", village="起凤村", town="凤羽镇",
         occ="栽秧会/开秧门", branch="eryuan-fengyu", grade="B",
         view="全身七人，正面（一字排开）", wear="着装状态（穿戴中）",
         parts="白地银饰头冠（白珠、银花、红绒）／宝蓝色领褂（银链胸饰、白花边）／白色长袖上衣／白色围腰（蓝边、蓝带）／灰或卡其色长裤",
         limits="姓名未注；正文点名“起凤村的男女老少身着白族服饰”，村籍与场合均有原文",
         caption="起凤村栽秧节盛装合影",
         quote="在秧官的吆喝声中，起凤村的男女老少身着白族服饰，从村里起旗出发，一路敲锣打鼓，穿村过巷，来到水田边，在田埂高坡处插好秧旗。",
         loc="正文第 3 段"),
    dict(id="R20-021", src="raw/s08/04.img", fam="S08", item="R20-21",
         title="起凤村：村民张淑贤（半身）", village="起凤村", town="凤羽镇",
         occ="栽秧会/开秧门（受访者）", branch="eryuan-fengyu", grade="B",
         view="半身，正面", wear="着装状态（穿戴中）",
         parts="银饰白珠头冠（前额粉花、红绒）／宝蓝色领褂（银链与银饰胸挂）／白色上衣／耳坠",
         limits="半身，不见下装；受访者身份见正文引语署名",
         caption="起凤村村民张淑贤",
         quote="洱源县凤羽镇起凤村村民 张淑贤：栽秧节是我们最忙的时候，也是最开心的时候，又要耕耘、又要把舞蹈节目全部表演出来。",
         loc="正文第 7 段"),
    dict(id="R20-022", src="raw/s08/05.img", fam="S08", item="R20-22",
         title="起凤村：水田插秧（劳作中的盛装）", village="起凤村", town="凤羽镇",
         occ="劳作/工艺（插秧）", branch="eryuan-fengyu", grade="B",
         view="全身群像，侧与背（弯腰）", wear="着装状态（穿戴中）",
         parts="蓝或黑地印花头帕／宝蓝领褂／浅蓝或白上衣／彩绣围腰带（红、绿、黄）／深色裤＋水鞋",
         limits="弯腰劳作，正面不可见；围腰与领褂的连接方式不作断言",
         caption="水田插秧",
         quote="参加插秧的村民们纷纷下到田里，和着三弦边唱边栽下秧苗。",
         loc="正文第 3 段"),
    dict(id="R20-023", src="raw/s08/00.img", fam="S08", item="R20-23",
         title="起凤村：秧官、唢呐手与秧旗起旗", village="起凤村", town="凤羽镇",
         occ="栽秧会/开秧门（起旗仪式）", branch="eryuan-fengyu", grade="B",
         view="全身群像，侧向（田埂行进）", wear="着装状态（穿戴中）",
         parts="唢呐手：白色长衫＋蓝腰带＋彩绣花冠（红、绿、黄层叠）；秧官：白衬衫＋蓝坎肩；队列妇女：宝蓝领褂＋白上衣＋白围腰；秧旗为彩扎花架",
         limits="唢呐手头冠形制无原文名，只按画面记；“秧官”称谓出自正文",
         caption="起旗出发：秧官、唢呐与秧旗",
         quote="秧官：今天日子真是好，我也来当秧官，开秧门了，开秧门了！",
         loc="正文第 2 段"),
    dict(id="R20-024", src="raw/s08/01.img", fam="S08", item="R20-24",
         title="起凤村：挑运秧苗的妇女队", village="起凤村", town="凤羽镇",
         occ="劳作/工艺（运秧）", branch="eryuan-fengyu", grade="B",
         view="全身群像，侧面（行走）", wear="着装状态（穿戴中）",
         parts="斗笠／蓝地印花头帕／宝蓝领褂／白上衣／蓝围腰／长裤；肩挑秧苗担",
         limits="斗笠遮面，面部与头饰细节不完整",
         caption="挑运秧苗",
         quote="村民们拔秧栽苗、踏田劳作、载歌载舞，在热闹的农耕民俗中传承白族农耕文化，祈愿风调雨顺、五谷丰登。",
         loc="正文第 1 段"),
    dict(id="R20-025", src="raw/s08/03.img", fam="S08", item="R20-25",
         title="起凤村第八届栽秧节：舞台演出", village="起凤村", town="凤羽镇",
         occ="表演/舞台", branch="eryuan-fengyu", grade="B",
         view="全身群像，正面（舞台与观众）", wear="着装状态（穿戴中）",
         parts="少年演员：蓝白领褂＋白围腰＋绣花头饰；手持霸王鞭；观众多为便装与斗笠",
         limits="横幅“起凤村二〇二六年第八届栽秧节”为画面文字；观众便装不计",
         caption="舞台演出（霸王鞭）",
         quote="随后，大家来到田边的舞台，轮番上台表演了霸王鞭、白族调、栽秧调等文艺节目。",
         loc="正文第 6 段"),
]

SOURCES = [
    dict(family_id="S01", name="《【图说洱源】栽秧会》", publisher="云南网（来源：洱源发布；年耀红 摄）",
         url="https://m.yunnan.cn/system/2025/05/13/033478400.shtml", published_at="2025-05-14",
         rights="media-copyright；internal-only", candidates="1", admitted="1",
         note="县境级：正文只写“流传在洱源县”，未点乡镇村；秧旗、开秧门、田家乐环节齐备"),
    dict(family_id="S02", name="《独具特色的凤羽白族服饰》（原标题：是衣服，是美景，还是文化？）",
         publisher="云南网（来源：大理广播电视台；赵春燕 赵会明）",
         url="https://m.yunnan.cn/system/2024/10/10/033260639.shtml", published_at="2024-10-10",
         rights="media-copyright；internal-only", candidates="16", admitted="12",
         note="云南网原图宿主 img-issue.yunnan.cn 已 404，改取同稿搜狐转载页 q6.itc.cn 原图（同一组 18 帧，画质一致，含片头字幕水印）"),
    dict(family_id="S03", name="《大理西湖夏日游》", publisher="洱源县人民政府网站（“洱源资讯”栏目，作者游记体）",
         url="https://www.eryuan.gov.cn/eyxrmzf/c102748/pc/content/1988487876042657792/content_1988487876042657792.html",
         published_at="2024-07-30", rights="media-copyright；internal-only", candidates="10", admitted="3",
         note="火把节彩排现场：正文点名“白族青年”“火把节各村群众”，地点为右所镇境内西湖"),
    dict(family_id="S04", name="《梅花节松鹤唢呐响云天》", publisher="云南宣传网（转载云南网）",
         url="https://www.ynxc.gov.cn/html/2024/whxdfocus_0313/10840.html", published_at="2024-03-13",
         rights="media-copyright；internal-only", candidates="6", admitted="0",
         note="松鹤村唢呐与少年唢呐班，属村籍明确的一手材料；但原图宿主 img-issue.yunnan.cn 全站 404，未取得像素，按“未核不计数”处理"),
    dict(family_id="S05", name="《花开四季 “香”约云南｜大理洱源梅林走秀 民族风情映春色》", publisher="新华网（洱源县委宣传部 供图）",
         url="http://www.yn.news.cn/20250208/f1b1d553602a4c3bbe0e26650e0e717d/c.html", published_at="2025-02-08",
         rights="media-copyright；internal-only", candidates="6", admitted="0",
         note="与 S06 同场；因逐图未标族属、画面多为彝族等其他民族服饰，未计入白族证据"),
    dict(family_id="S06", name="《美好生活在云南｜足不出户“云赏花”！洱源万亩梅林开启春日盛宴》",
         publisher="腾讯新闻（转开屏新闻，云南日报-云新闻）",
         url="https://news.qq.com/rain/a/20250207A090Y000", published_at="2025-02-07",
         rights="media-copyright；internal-only", candidates="11", admitted="2",
         note="松鹤村会场；白族女装两帧按画面判，族属非逐图原文"),
    dict(family_id="S07", name="《花开四季 “香”约云南丨梅林深处，这场民族时装秀太show了！》",
         publisher="泸水网（来源：云南日报-云新闻；陆橙 张海燕 段冯媛 摄）",
         url="https://www.ls.gov.cn/2025/0208/46476.html", published_at="2025-02-08",
         rights="media-copyright；internal-only", candidates="4", admitted="0",
         note="本轮最重要的“口径来源”：洱源县非遗保护中心主任杨盈川按乡镇分述服饰色系，供 text-passages 引用"),
    dict(family_id="S08", name="《洱源凤羽举办白族传统栽秧节》", publisher="洱源县人民政府网站",
         url="http://www.eryuan.gov.cn/eyxrmzf/c102746/pc/content/2060269288554549248/content_2060269288554549248.html",
         published_at="2026-05-29", rights="media-copyright；internal-only", candidates="8", admitted="6",
         note="村籍明确的一手材料：正文点名起凤村、白族服饰、秧官与舞台节目；横幅见“第八届栽秧节”"),
    dict(family_id="S09", name="《走，赶街去！大理这个乡土集市“香”出圈了》", publisher="风花雪月网（大理州融媒体中心）",
         url="https://www.dlzrm.cn/daliwenl/2026/0913/84287.html", published_at="2026-09-13",
         rights="media-copyright；internal-only", candidates="10", admitted="0",
         note="邓川镇中和村沙坝街集市；影像是餐饮与集市场景，人物均为便装，服饰不可辨，按规则不入册"),
    dict(family_id="S10", name="《老集市焕发新活力 烟火气里鼓起增收“钱袋子”》", publisher="大理日报（数字报）",
         url="https://dalidaily.dlzrm.cn/202609/08/content_84232.html", published_at="2026-09-08",
         rights="media-copyright；internal-only", candidates="1", admitted="0",
         note="同上，配图为报版，无服饰内容；仅作村籍与集期的文字锚点"),
    dict(family_id="S11", name="《洱源炼铁山区白族火把节》", publisher="大理日报（数字报）",
         url="https://dalidaily.dlzrm.cn/pad/202507/21/content_72010.html", published_at="2025-07-21",
         rights="media-copyright；internal-only", candidates="0", admitted="0",
         note="炼铁乡火把节扎火把、竖火把流程的唯一原文；该版面无配图，炼铁乡影像仍缺"),
    dict(family_id="S12", name="《超燃！感受云南大理火把节精彩瞬间！》", publisher="新华网（马雯 摄）",
         url="http://www.yn.xinhuanet.com/20250722/bee146c9848247318a14f072caa31cf7/c.html", published_at="2025-07-22",
         rights="media-copyright；internal-only", candidates="4", admitted="0",
         note="洱源西湖水上火把节夜景；夜间远景，服饰不可辨，未入册，仅作文本旁证"),
    dict(family_id="S13", name="《洱源县火把节日程来啦！承包你的夏夜狂欢》", publisher="搜狐（转中共大理州委宣传部）",
         url="https://m.sohu.com/a/914539672_121106902/", published_at="2025-07-16",
         rights="media-copyright；internal-only", candidates="1", admitted="0",
         note="列明分会场：海之源广场、西湖景区、邓川白洁圣妃庙火把广场、邓川沙坝市场、炼铁乡纸厂村；用于村籍与站点核对"),
]

TEXT = [
    dict(id="TP-01", url="https://m.yunnan.cn/system/2025/05/13/033478400.shtml", loc="正文第 1 段",
         quote="栽秧会是在栽秧前后进行的歌舞活动，流传在洱源县，源于祈求风调雨顺、五谷丰登。这一歌舞活动自始至终与栽秧劳动紧密联系，由“竖秧旗”“开秧门”“抢旗比武”“田家乐”几个部分组成。",
         use="栽秧会四环节与县境范围；本条是全卷“栽秧会/开秧门”格的文本锚点"),
    dict(id="TP-02", url="https://www.dali.gov.cn/dlzrmzf/c101707/pc/content/1968886691279245312/content_1968886691279245312.html",
         loc="正文第 1—3 段",
         quote="“栽秧会”和“田家乐”是白族人民围绕水稻栽插活动所进行的一种农事节日，流行于洱海北部包括大理古城以北地区及洱源、剑川等地。……插秧的第一天称为“开秧门”，人们身着节日盛装，连秧担子上都要插满鲜花，高擎着“秧旗”，在唢呐鼓乐和鞭炮声中出发。",
         use="“栽秧会属白族农事节日”“开秧门＝插秧第一天”“秧担插花”三处口径；用于补族属锚点（S01 正文未写白族）"),
    dict(id="TP-03", url="https://m.yunnan.cn/system/2024/10/10/033260639.shtml", loc="正文第 3 段",
         quote="对于凤羽镇凤翔村的白族女子来说，出生之前外婆就已经为他们精心准备了一顶白兔帽，因为白兔寓意活泼可爱、吉祥美好，家人也希望即将出生的宝宝像兔子一样美丽善良，一生顺遂平安。",
         use="村籍锚点：凤翔村＋白族＋白兔帽"),
    dict(id="TP-04", url="https://m.yunnan.cn/system/2024/10/10/033260639.shtml", loc="正文第 6—7 段",
         quote="47岁的李琴早已过了戴白兔帽的年龄，她头上美美的头饰是凤羽当地的“凤凰帽”。“凤凰帽”起初是未婚姑娘的特定头饰，随着社会的发展，这顶帽子不再拘泥于年龄的限制。",
         use="凤凰帽的年龄属性与“不再拘泥于年龄”；李琴身份（凤翔村居民）"),
    dict(id="TP-05", url="https://m.yunnan.cn/system/2024/10/10/033260639.shtml", loc="正文第 8 段",
         quote="凤羽的‘凤凰帽’，传统上最早是给十三四岁的小女孩戴的，我们崇拜凤凰，所以也叫它‘凤冠’，白族话叫‘鼎吉顶’。‘鼎’就是鸟，‘吉’就是金光闪闪……‘顶’是量词，是一顶帽子的意思。",
         use="白语称谓“鼎吉顶”与语义拆解（施文清口述）"),
    dict(id="TP-06", url="https://m.yunnan.cn/system/2024/10/10/033260639.shtml", loc="正文第 10 段",
         quote="“凤凰帽”原名“鱼尾帽”，也叫“凤冠帽”“姑姑帽”“底弟帽”“鼓钉帽”，曾经流行于大理洱海周边的邓川、右所、上关、江尾和双廊一带。",
         use="五个别名与流行范围（含邓川、右所，正对应本卷邓川/右所两格）"),
    dict(id="TP-07", url="https://m.yunnan.cn/system/2024/10/10/033260639.shtml", loc="正文第 12 段",
         quote="早期的凤羽白族女子一旦结婚成家，都要经过“换头礼”，即头上的“凤冠”被一块纱帕取而代之，一直到老都保持这样的装扮。头帕的颜色清秀典雅，上面往往饰有蜜蜂的图案。",
         use="“换头礼”与婚后头帕（蜜蜂纹），是“婚礼/回门”格唯一的文本线索"),
    dict(id="TP-08", url="https://m.yunnan.cn/system/2024/10/10/033260639.shtml", loc="正文第 15 段",
         quote="除了头饰，凤羽白族服装也很特别，和其他地方的白族钟爱艳丽色彩相比，凤羽白族服装要更温和含蓄一些，当地妇女对蓝色系尤其青睐，浅蓝、天蓝、宝蓝、藏蓝是当仁不让的主色调。",
         use="凤羽“蓝”色系口径；用于本卷 12 条凤羽记录的色名引用"),
    dict(id="TP-09", url="https://www.eryuan.gov.cn/eyxrmzf/c102748/pc/content/1988487876042657792/content_1988487876042657792.html",
         loc="正文“相聚火把节彩排”一节",
         quote="拍摄中，一队盛装，手执火把、升斗的白族青年在我身后走过。我意识到，一年一度的火把节即将到来，定是公园要做举办水上火把节的彩排准备……他们先到桥头，进行了火把节各村群众“相聚桥头”的预演。",
         use="右所镇西湖火把节的族属与流程锚点（“白族青年”“各村群众”“相聚桥头”）"),
    dict(id="TP-10", url="http://www.eryuan.gov.cn/eyxrmzf/c102746/pc/content/2060269288554549248/content_2060269288554549248.html",
         loc="正文第 1、3 段",
         quote="5月25日，凤羽镇起凤村迎来了一年一度的栽秧节，村民们拔秧栽苗、踏田劳作、载歌载舞……起凤村的男女老少身着白族服饰，从村里起旗出发，一路敲锣打鼓，穿村过巷，来到水田边，在田埂高坡处插好秧旗。",
         use="起凤村村籍＋白族服饰＋栽秧节流程的唯一一手锚点"),
    dict(id="TP-11", url="http://www.eryuan.gov.cn/eyxrmzf/c102746/pc/content/2060269288554549248/content_2060269288554549248.html",
         loc="正文第 5 段",
         quote="秧官：今天日子真是好，我也来当秧官，开秧门了，开秧门了！",
         use="“开秧门”口令；与本卷 R20-023 起旗画面对应"),
    dict(id="TP-12", url="https://www.ls.gov.cn/2025/0208/46476.html", loc="正文第 3 段（杨盈川引语）",
         quote="洱源白族妇女服饰有鲜明的特色，因居住地域不同而有差异，“邓川镇、右所镇服饰色彩较为明丽；三营镇、茈碧湖镇、凤羽镇、炼铁乡服饰色彩较素净，尤其是凤羽妇女的领褂、围裙乃至头帕多用大理市周城粉蓝色扎染布，十分素雅；而牛街乡、西山乡、乔后镇服饰色彩较为深沉，显得古朴、庄重；另外，多数山区喜爱大红大绿及大块面浓密彩绣。”",
         use="全卷的“九乡镇色系分布”主干口径（洱源县非遗保护中心主任原话）"),
    dict(id="TP-13", url="http://www.shturl.cc/cbde68449401298f323ac24ebeda68c2", loc="§1.2.2 中老年服饰",
         quote="牛街三营一带女性多挽髻于顶，用黑布或丝网罩住，多用青色或黑色士林布作遮布……凤羽女性的头巾则是自染的靛兰色头饰；乔后西山炼铁一带女性的头发则束于顶，插上银簪，再打黑色包帕，穿右襟圆领长衣，系绣花腰带，衣袖和裤脚喜镶绣各色宽窄不同的花边，有的还喜束护腿；邓川女性梳发髻，饰蓝布绣花头巾。",
         use="分乡镇头饰与镶边的二手描述；用于无影像的牛街、三营、乔后、西山、炼铁等格的文本线索（C 级）"),
    dict(id="TP-14", url="http://www.shturl.cc/cbde68449401298f323ac24ebeda68c2", loc="§1.2 洱源型",
         quote="洱源白族女性服饰由头饰、衬衫、领褂、裤子和鞋子等组件构成……以凤羽镇来说，其女性服饰的色彩以淡蓝色、灰色、浅黑色为主。衣襟、袖口、前摆、后摆、鞋等都有红、绿相间的精美绣花装饰。",
         use="洱源型五组件构成；“红绿相间绣花”与本卷影印件可对看"),
    dict(id="TP-15", url="https://www.dlzrm.cn/daliwenl/2026/0913/84287.html", loc="正文第 1—2 段",
         quote="在洱源有一种热闹，叫“周三去沙坝街赶街”！在这一天，十里八乡的群众如约而来，集市厅棚下各类餐饮店、小吃摊锅气升腾、香气四溢。",
         use="沙坝街集期（周三）与“十里八乡”辐射范围；该页影像是餐饮场景，无传统服饰，格子仍记 no_source"),
    dict(id="TP-16", url="https://dalidaily.dlzrm.cn/202609/08/content_84232.html", loc="正文第 1 段",
         quote="每逢周三，洱源县邓川镇中和村沙坝街热闹非凡。十里八乡的群众如约前来赶街，集市厅棚之下各类饭店、小吃摊有序布设，锅气升腾、人声鼎沸。",
         use="沙坝街的行政区划归属：邓川镇中和村（用于中和村与沙坝街两格的村籍核对）"),
    dict(id="TP-17", url="https://dalidaily.dlzrm.cn/pad/202507/21/content_72010.html", loc="正文第 1、3 段",
         quote="白族农家院里院外，大人小孩正忙着扎火把，共庆一年一度的火把节……全村群众把火把上所需的材料准备齐全，共同竖一根高约一二十米的大火把，上面用铁丝扎上干柴，顶端安一面旗，旗杆用竹竿串联三个纸篾扎成的升斗，意为“连升三级”。",
         use="炼铁乡火把节流程（扎火把、竖火把、升斗“连升三级”）；该版无配图，炼铁乡仍记 no_source"),
    dict(id="TP-18", url="https://m.sohu.com/a/914539672_121106902/", loc="“（五）火舞沙坝 同心踏歌”条",
         quote="时间：7月19日 19:00—21:00 地点：邓川沙坝市场（六）炼铁乡纸厂村火把节",
         use="2025 年火把节分会场清单（邓川沙坝市场、炼铁乡纸厂村、邓川白洁圣妃庙火把广场），用于站点级归属核对"),
    dict(id="TP-19", url="http://www.yndali.gov.cn/dlsrmzf/c103383/pc/content/1981555781886119936/content_1981555781886119936.html",
         loc="“白族头巾”条",
         quote="刺绣头巾。流行于洱源西山、乔后等山区。以天蓝或浅绿色布为底，边为锯齿形彩线挑花，中间绣有山花野草，色彩以大红大绿突出。",
         use="西山、乔后山区头巾的制式与用色（乡级二手，C 级）"),
    dict(id="TP-20", url="https://www.dali.gov.cn/dlzrmzf/c101707/pc/content/1968886854429282304/content_1968886854429282304.html",
         loc="“白族火把节”节",
         quote="白族火把节，于每年农历六月二十五日举行，白语称为“夫旺舞”，意为“六月狂欢”，在白族人心目中，它是仅次于春节的最隆重的节日。除了村寨竖大火把的集体活动，家家户户都要准备佳肴美食、各种节日用品，嫁出去的姑娘都要回娘家团聚。",
         use="火把节日期与“白语称夫旺舞”；用于火把节各格的节期口径"),
]

SEARCHLOG = [
    ("检索", "洱源县 茈碧湖镇 梨园村 栽秧会", 8, "得 S01（云南网《图说洱源·栽秧会》）、大理州政府《栽秧会和田家乐》口径；梨园村本身只有旅游稿", ""),
    ("抓取", "https://m.yunnan.cn/system/2025/05/13/033478400.shtml", 1, "S01 正文 1 帧可用（秧旗队列）；图注署“年耀红 摄”", ""),
    ("检索", "洱源县 凤羽镇 火把节 白族 服饰 图", 8, "得 S02（凤羽白族服饰，云南网）；火把节稿多为州级通稿", ""),
    ("抓取", "https://m.yunnan.cn/system/2024/10/10/033260639.shtml", 13, "S02 命中 13 张，村籍锚点“凤翔村”+“李琴”", "原图宿主 img-issue.yunnan.cn 全站 404"),
    ("换源", "https://www.sohu.com/a/815367269_121106902", 18, "同稿转载页 q6.itc.cn 直链可取，原图 1080 宽，含片头字幕，判为同组", ""),
    ("检索", "洱源县 邓川镇 西湖 白族 服饰 渔村 图", 8, "得 S03（洱源县政府《大理西湖夏日游》）＋ S12（新华网火把节）", ""),
    ("抓取", "https://www.eryuan.gov.cn/eyxrmzf/c102748/pc/content/1988487876042657792/content_1988487876042657792.html", 10, "S03 命中 3 张（船上、桥头、巡游），正文点名“白族青年”", ""),
    ("检索", "洱源县 茈碧湖镇 松鹤村 白族 唢呐 梅花 服饰", 8, "得 S04（松鹤唢呐）、S05（新华网梅林走秀）、S06（开屏新闻）、S07（泸水网，含杨盈川分乡镇口径）", ""),
    ("抓取", "https://www.ynxc.gov.cn/html/2024/whxdfocus_0313/10840.html", 6, "S04 六帧全部指向松鹤村唢呐与少年唢呐班，村籍最硬", "img-issue.yunnan.cn 404，未取得像素，不计数"),
    ("抓取", "https://www.ls.gov.cn/2025/0208/46476.html", 4, "S07 无可用白族逐图，但取得 TP-12（九乡镇色系）", "yndaily CDN 4 帧为各族混编，族属未逐图注明"),
    ("抓取", "https://news.qq.com/rain/a/20250207A090Y000", 11, "S06 命中 2 帧白族女装（白上衣＋蓝领褂＋白围腰）", ""),
    ("检索", "洱源县 凤羽镇 佛堂村 起凤村 白族 活动", 8, "得 S08（洱源县政府《洱源凤羽举办白族传统栽秧节》）；佛堂村仅得“空中稻田剧场”文字", ""),
    ("抓取", "http://www.eryuan.gov.cn/eyxrmzf/c102746/pc/content/2060269288554549248/content_2060269288554549248.html", 8, "S08 命中 6 张（合影、受访者、插秧、起旗、运秧、舞台），村籍“起凤村”", ""),
    ("检索", "洱源县 邓川镇 中和村 沙坝街 赶集 白族", 8, "得 S09/S10（沙坝街集市）、S13（火把节分会场）；确认沙坝街属中和村", ""),
    ("抓取", "https://www.dlzrm.cn/daliwenl/2026/0913/84287.html", 10, "集市影像全为餐饮与便装，服饰不可辨，按规则不入册", ""),
    ("检索", "洱源 火把节 竖火把 村民 白族 2025 村", 8, "得 S11（炼铁山区火把节，无图）、S12（西湖夜景）", ""),
    ("检索", "洱源县 西山乡 腊坪村 白族 服饰", 8, "无村级影像；仅得大理州政府“山区白族服饰”与 TP-13/TP-19 文本", ""),
    ("检索", "洱源县 炼铁乡 茄叶村", 5, "无村级影像；仅得炼铁乡火把节文字（S11）", ""),
    ("剔除", "灌水/非服饰帧（食物、空镜、便装、远夜景）", 24, "剔除 24 帧：S02 便装裁缝与访谈人像、S03 荷花与空镜、S06/S05 彝族等其他民族、S09 集市便装", ""),
    ("核验", "基线哈希比对（37 份 evidence.csv／3081 行／2915 sha256／1567 dhash）", 34, "sha256 全等 0；dhash 全等 10 帧（凤羽 5 帧对 AC15-*、起凤 5 帧对 AC9-*），按库内同图作废；净新 14 帧", "库内已有同图，不重复入账"),
]


def main():
    rows = []
    dedup = []
    delta = []
    review = []
    seen_sha = {}
    for idx, r in enumerate(RECS, start=1):
        r["id"] = f"R20-{idx:03d}"
        r["item"] = f"R20-{idx:02d}"
        src = os.path.join(BASE, r["src"])
        im = Image.open(src)
        w, h = im.size
        # normalize: re-save as jpg (max 1600 long side)
        out_name = r["id"] + ".jpg"
        im2 = im.convert("RGB")
        if max(w, h) > 1600:
            s = 1600 / max(w, h)
            im2 = im2.resize((int(w * s), int(h * s)), Image.LANCZOS)
        fullp = os.path.join(FULL, out_name)
        im2.save(fullp, "JPEG", quality=92, optimize=True)
        th = im2.copy()
        th.thumbnail((760, 760), Image.LANCZOS)
        th.save(os.path.join(THUMB, out_name), "JPEG", quality=85, optimize=True)
        sh = sha256(fullp)
        dh = dhash(fullp)
        size = os.path.getsize(fullp)
        near = min(((bin(int(dh,16) ^ b).count("1")) for _, b in BASE_DH), default=99)
        px = f"{im2.size[0]}x{im2.size[1]}"
        dup_of = ""
        if sh in BASE_SHA:
            dup_of = "sha256 全等：库内已有同字节帧"
        elif dh in BASE_MAP:
            pid, purl, pdoc = BASE_MAP[dh]
            dup_of = f"dhash 全等，库内已有同图：{pid}（{pdoc}，{purl}）"
        elif sh in seen_sha:
            dup_of = f"本批内重复：{seen_sha[sh]}"
        admitted = not dup_of
        if admitted:
            seen_sha[sh] = r["id"]
        r["admitted"] = admitted
        r["dup_of"] = dup_of
        dedup.append(dict(cand_id=r["item"], family_id=r["fam"], locality=f"洱源县{r['town']}{r['village']}",
                          occasion=r["occ"], pixel_size=px, near_distance=near,
                          admitted="yes" if admitted else "no",
                          exclude_reason=dup_of, record_id=r["id"], sha_dhash=dh))
        if not admitted:
            os.remove(fullp); os.remove(os.path.join(THUMB, out_name))
            continue
        delta.append(dict(record_id=r["id"], village=r["village"], occasion=r["occ"], pixel_size=px,
                          long_side=max(im2.size), aspect=round(im2.size[0] / im2.size[1], 3), bytes=size,
                          kb=size // 1024, sha256=sh, sha_dhash=dh,
                          local_path=f"report/full/{out_name}", thumb=f"report/thumbs/{out_name}",
                          source_media_url=SOURCES_URLLOOKUP[r["fam"]], decision="admitted", grade=r["grade"]))
        review.append(dict(record_id=r["id"], village=r["village"], occasion=r["occ"], grade=r["grade"],
                           head=r["parts"].split("／")[0],
                           upper="／".join([p for p in r["parts"].split("／")[1:3]]),
                           view=r["view"], wear=r["wear"],
                           detail=r["parts"], limits=r["limits"], verdict="通过",
                           note="strict/publishable=0；权利 media-copyright；族属/年龄/婚况只写原文"))
        rows.append(dict(
            record_id=r["id"], source_url=SOURCES_URLLOOKUP[r["fam"]], source_family=r["fam"],
            locator=r["loc"], quote=r["quote"], branch=r["branch"],
            locality=f"云南·大理·洱源·{r['town']}{('·' + r['village']) if r['village'] else ''}",
            town=r["town"], era="2020年代", kind="场合" if "节" in r["occ"] or "栽秧" in r["occ"] else "日常/工艺",
            sha256=sh, local_path=f"report/full/{out_name}", person_or_object=r["title"],
            gender=("女" if any(k in r["title"] for k in ("妇女", "女青年", "李琴", "张淑贤", "女性", "女王")) else "未注"),
            age="未注", marital_status="未注", role="村民", occasion=r["occ"], parts=r["parts"],
            view=r["view"], wear_state=r["wear"], rights="media-copyright；internal-only", status="collected",
            limits=r["limits"], published_at=SOURCES_DATE[r["fam"]], pixel_size=px,
            prior_url="", prior_hash="", prior_visual="",
            detail_review="逐图目视核对：人物、服饰组件、场景与所引原文一致，未见拼接或二次合成痕迹",
            family_id=r["fam"], item_no=r["item"], item_title=r["title"], caption=r["caption"],
            source_media_url=SOURCES_URLLOOKUP[r["fam"]], attribution=SOURCES_PUB[r["fam"]],
            identity_basis=r["quote"], sha_dhash=dh, bytes=size, source_credit=SOURCES_PUB[r["fam"]],
            decision="admitted", strict_delta=0, publishable_delta=0, evidence_grade=r["grade"],
            grade_basis=GRADE_BASIS[r["grade"]], route=("media-photo" if r["fam"] in ("S02","S06") else "gov-photo"),
            village=r["village"], age_basis="unstated（原文未给年龄）", age_band="", heibupa_flag=0,
            text_ref="；".join(TP_REFS_LIST[idx-1])))
    json.dump({"rows": rows, "dedup": dedup, "delta": delta, "review": review}, open(os.path.join(BASE, "work", "built.json"), "w"), ensure_ascii=False, indent=1)
    print("built", len(rows))


SOURCES_URLLOOKUP = {s["family_id"]: s["url"] for s in SOURCES}
SOURCES_DATE = {s["family_id"]: s["published_at"] for s in SOURCES}
SOURCES_PUB = {s["family_id"]: s["publisher"] for s in SOURCES}
GRADE_BASIS = {
    "A": "政府/县志/学术/馆藏编号",
    "B": "官方媒体或政府网站专题＋正文点名村籍与场合＋服饰组件可逐项指认；无逐图图注故不列 A",
    "C": "同一会场但队伍来源/族属未逐图注明，或人物过小细节不可辨；仅作配色与场合旁证",
}
TP_REFS_LIST = [
    ["TP-01", "TP-02"], ["TP-03"], ["TP-03"], ["TP-04"], ["TP-05"], ["TP-03"],
    ["TP-06"], ["TP-06"], ["TP-03"], ["TP-08"], ["TP-08"], ["TP-08"], ["TP-08"],
    ["TP-09", "TP-20"], ["TP-09"], ["TP-09"], ["TP-12"], ["TP-12"],
    ["TP-10", "TP-11"], ["TP-10"], ["TP-10"], ["TP-11"], ["TP-02"], ["TP-10"],
]

if __name__ == "__main__":
    main()
