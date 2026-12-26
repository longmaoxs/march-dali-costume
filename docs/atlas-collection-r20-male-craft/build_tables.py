#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 男性劳作／技艺／渔牧／老年男性证据表生成器。

数据以本文件的 R 列表为准；CSV 一律由脚本生成，不手改。
输入：build/atlas-collection-r20-male-craft/{raw.jsonl, prior-index.json, candidates/*.jpg}
输出：docs/atlas-collection-r20-male-craft/{evidence,sources,dedup,coverage,image-delta,review,gap-fill-report,literature}.csv + evidence/*.jpg
"""
import csv
import hashlib
import json
import shutil
from collections import Counter, OrderedDict
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ROOT = REPO.parent
BUILD = REPO / "build" / "atlas-collection-r20-male-craft"
EV = HERE / "evidence"

# ---------------------------------------------------------------- 来源族
SOURCES = OrderedDict([
    ("F20-01", dict(
        name="云南网《盐马古道遇弥井——千年盐井的“咸”与“淡”》",
        url="https://m.yunnan.cn/system/2022/09/27/032296180.shtml",
        publisher="云南网", media="图文", author="云南网记者（署名见原页）",
        published="2022-09-27", shoot="2022 年前后",
        capture="公开网页正文 img（云南网移动端）", admitted=0,
        note="弥沙乡弥井村 61 幅候选多为盐井／巷道／盐田外景；唯一人物近景（图注称“身着白族传统服饰‘衣子比甲’的妇女”）主体为妇女，另有舞牛祭祀巡游图性别未注，按“性别只在明确时记”全部未入账")),
    ("F20-03", dict(
        name="昭通新闻网转载新华网《听！洱海渔灯“三重奏”》",
        url="https://www.ztnews.net/article/show-477974.html",
        publisher="新华网（昭通新闻网转载）", media="图文", author="新华网 赵普凡 摄",
        published="2025-12", shoot="2025-11-12",
        capture="公开网页正文 img（转载页）", admitted=1,
        note="洱海鱼类生态调控（开海）捕捞，入账 1 幅；正文明确“大理市挖色镇海印村渔民杨瑞兴”，村籍原文可依")),
    ("F20-05", dict(
        name="新浪新闻《渔舟唱晚 洱海千年》（2011 双廊古渔村专题）",
        url="http://news.sina.com.cn/c/2011-10-24/070923351246.shtml",
        publisher="新浪新闻（转载）", media="图文", author="原稿署名见页面（云南网／春城晚报系）",
        published="2011-10-24", shoot="2011 年前",
        capture="公开网页正文 img（新浪）", admitted=2,
        note="双廊拉网群像 1 幅（A）、鱼鹰渔夫专题头图 1 幅（B）；页面未附逐图图注，村籍只到“双廊古镇”")),
    ("F20-06", dict(
        name="大理白族自治州人民政府《大理非遗｜剑川黑陶》",
        url="https://www.dali.gov.cn/dlzrmzf/c101725/pc/content/1968887108138536960/content_1968887108138536960.html",
        publisher="大理白族自治州人民政府", media="图文", author="州政府网站编辑部（署名见原页）",
        published="2024", shoot="未载",
        capture="公开网页正文 img（州政府站）", admitted=1,
        note="董月畅／董志明家庭黑陶作坊 1 幅（院内取土备料）；页面无逐图图注，人物身份只能据正文推定")),
    ("F20-08", dict(
        name="新浪新闻转载新华网《剑川白族土陶》（吴丹 摄）",
        url="https://k.sina.com.cn/article_2810373291_a782e4ab02002ii5x.html",
        publisher="新华网（新浪转载）", media="图集", author="新华网 吴丹 摄",
        published="2022-06", shoot="2022-06-15",
        capture="公开网页正文 img（新浪）", admitted=2,
        note="甸南镇董志明家传习所 2 幅（拉坯、窑前持坯）；图集说明给出“剑川县甸南镇”，村名未出")),
    ("F20-11", dict(
        name="人民日报《云南剑川：滇藏交界处的“文献名邦”》",
        url="http://paper.people.com.cn/rmrb/html/2023-04/29/nw.D110000renmrb_20230429_1-07.htm",
        publisher="人民日报", media="图文", author="徐 俊 摄（人民视觉）",
        published="2023-04-29", shoot="2023 年前",
        capture="公开网页正文 img（人民日报电子版）", admitted=1,
        note="“剑川木雕匠人正在雕刻” 1 幅；近景只到头部与双手，着现代T恤，按 C 记")),
    ("F20-13", dict(
        name="三联中读《旅人旧梦：外国摄影者眼中的大理社会与文化（1903—1952）》",
        url="http://mpre.lifeweek.com.cn/h5/article/detail?artId=2465",
        publisher="三联生活周刊（中读）", media="图文", author="谢阁兰（Victor Segalen）等摄；文 佚名",
        published="2017-06-28", shoot="1909—1917（谢阁兰在华）；1924—1940 年代（教堂影像）",
        capture="公开网页正文 img（三联中读 H5）", admitted=6,
        note="入账 6 幅：谢阁兰马帮三图（图五—图七）、滇缅公路修筑（图二十一）、教堂木料搬运（图二十四）、教堂庭院信众（图二十八）。另有“毛皮长大衣男子”一幅因民族归属无法判定（疑藏族商旅）弃收")),
    ("F20-14", dict(
        name="界面新闻《石钟山石窟：一千年的造像与守护》",
        url="https://m.jiemian.com/article/10187522.html",
        publisher="界面新闻", media="图文", author="界面新闻记者 摄",
        published="2023-10", shoot="2023 年",
        capture="公开网页正文 img（界面新闻移动端）", admitted=1,
        note="石钟山石窟保护人员工作服 1 幅；该组图注与图序未严格对位，主体身份标注从宽，且属文保而非石匠")),
    ("F20-15", dict(
        name="人民政协网《寸发标：一锤一錾 敲出民族团结“同心圆”》",
        url="http://www.rmzxw.com.cn/c/2025-11-10/3816711.shtml",
        publisher="人民政协网", media="图文", author="图片由受访者提供",
        published="2025-11-10", shoot="未载",
        capture="公开网页正文 img（人民政协网）", admitted=1,
        note="寸发标錾刻 1 幅；正文明确“鹤庆县新华村”，是银匠一类的核心样本")),
    ("F20-20", dict(
        name="人民画报《沙溪：茶马古道上幸存的古集市》",
        url="http://www.rmhb.com.cn/yszg/yssy/202012/t20201228_800231184.html",
        publisher="人民画报", media="图文", author="人民画报摄影（署名见原页）",
        published="2020-12-28", shoot="2020 年前",
        capture="公开网页正文 img（人民画报）", admitted=3,
        note="入账 3 幅：赶马人牵驮骡（“传统的劳作方式”）、赶牛过玉津桥、兴教寺前群众文艺表演；其余为建筑与游客，未取")),
    ("F20-22", dict(
        name="云南网《云游非遗故事会｜段四兴：剑川木雕的守与传》",
        url="https://www.ls.gov.cn/2024/0625/42395.html",
        publisher="云南网（泸水市人民政府网转载）", media="图文", author="云南网记者 摄／供图",
        published="2024-06-25", shoot="2024 年",
        capture="公开网页正文 img（转载页）", admitted=3,
        note="入账 3 幅：潜心创作（A）、演播间访谈（B）、木雕上墙安装（C）；正文只到“剑川”，村籍记未注")),
    ("F20-23", dict(
        name="云南网《看！慈祥的奶奶笑了……》（剑川县“手机镜头里的扶贫故事”摄影比赛作品）",
        url="https://m.yunnan.cn/system/2019/06/24/030306961.shtml",
        publisher="云南网", media="图文", author="刘志红 摄（作品《自力更生 木雕创收》）",
        published="2019-06-24", shoot="2019 年前",
        capture="公开网页正文 img（云南网移动端）", admitted=1,
        note="羊岑乡兴文村杨元松工作室雕刻场景 1 幅；同页背背篓、火塘等图为女性或彝族村落，未取")),
    ("F20-27", dict(
        name="昆明信息港转载《春城晚报》《云顶村：最后一个穿羊皮衣的村》",
        url="https://m.kunming.cn/news/c/2017-12-10/4874556.shtml",
        publisher="春城晚报（昆明信息港转载）", media="图文", author="春城晚报记者 摄",
        published="2017-12-10", shoot="2017-12",
        capture="公开网页正文 img（昆明信息港移动端）", admitted=2,
        note="云龙县白石镇云顶村 2 幅（老年男性翻毛羊皮褂、骑摩托穿羊皮衣）；同页另 3 幅为妇女与婴儿，未取")),
])

# ---------------------------------------------------------------- 记录
R = []


def rec(cid, rid, family, item_no, locality, occasion, person, gender, age,
        role, parts, view, wear, caption, quote, identity_basis, limits,
        grade, detail, item_title, village_basis, era="2026"):
    R.append(dict(cid=cid, record_id=rid, family=family, item_no=item_no,
                  locality=locality, occasion=occasion, person=person, gender=gender,
                  age=age, role=role, parts=parts, view=view, wear=wear,
                  caption=caption, quote=quote, identity_basis=identity_basis,
                  limits=limits, grade=grade, detail=detail, item_title=item_title,
                  village_basis=village_basis, era=era))


# ---------------- 一、赶马人与驮运
rec("F20-13-05", "R20-001", "F20-13", "05", "未注|未注|未注", "马帮行进（丽江至大理道中）",
    "骑马的马帮头（谢阁兰雇用的赶马人）", "男", "未述", "赶马人／马锅头",
    "宽檐毡帽；浅色对襟长袖上衣（下摆过胯）；深色束脚长裤；小腿缠绑腿；手持短鞭",
    "全身（侧面骑行）", "路上／劳作",
    "（图五）谢阁兰行进于丽江至大理中途",
    "（图五）谢阁兰行进于丽江至大理中途；（图六）马帮装卸货物；（图七）谢阁兰与马帮同行",
    "图注明确为谢阁兰一行在马帮道上的行进照；主体为成年男性骑手，性别由画面明确",
    "图注不落县村；拍摄者谢阁兰（Victor Segalen），摄于其在华期间（1909—1917），具体年份原文未载",
    "B",
    "绑腿与束脚裤的结构在本幅最清楚，是“赶马人下肢护具”的直接图证；帽檐与上衣细节受逆光压制",
    "盐马古道赶马人·骑手的绑腿与束脚裤", "图注只作“丽江至大理中途”，无县村名，按口径记未注", "1909—1917")

rec("F20-13-06", "R20-002", "F20-13", "06", "未注|未注|未注", "马帮装卸货物",
    "装卸驮子的赶马人（三人）", "男", "未述", "赶马人／驮夫",
    "白布缠头（包头，前额打结）；深色对襟短衫（前襟敞开）；宽腿长裤；草鞋／赤足",
    "全身（背影与侧身）", "劳作",
    "（图六）马帮装卸货物",
    "（图六）马帮装卸货物",
    "图注点明“马帮装卸货物”，画面三名成年男性协作上驮，性别由画面明确",
    "图注不落县村；背向主体，正面服饰细节不可见",
    "B",
    "中央男子白布包头的缠法与层次清楚，可作“男式缠头在驮运劳作中的实用形态”样本；三人皆为短打扮",
    "盐马古道赶马人·装驮时的白布缠头", "图注只作“马帮装卸货物”，无地名", "1909—1917")

rec("F20-13-07", "R20-003", "F20-13", "07", "未注|未注|未注", "马帮行进（驮运途中歇脚）",
    "与马帮同行的三名男性（含谢阁兰及其驮夫）", "男", "未述", "赶马人／同行者",
    "浅色对襟立领上衣（布扣可见）；深色宽腿裤；一人呢帽、一人布巾包头；斜挎布包",
    "全身（站立，中景）", "路上",
    "（图七）谢阁兰与马帮同行",
    "（图七）谢阁兰与马帮同行",
    "图注点明“与马帮同行”，画面三名成年男性与两匹驮马，性别由画面明确",
    "图注不落县村；三人中哪一位是谢阁兰本人原文未标，本条目只记“同行男性”，不做身份指派",
    "B",
    "白色对襟的门襟与布扣在逆光下仍可辨；远处可看出领褂的有无，但层次读不出",
    "盐马古道赶马人·同行者的白色对襟", "图注只作“与马帮同行”，无地名", "1909—1917")

rec("F20-20-21", "R20-004", "F20-20", "21", "剑川县|沙溪镇|寺登村", "驮运／赶马（沙溪古道）",
    "赶马村民（牵两匹驮骡）", "男", "未述", "赶马人",
    "深色对襟上衣（前襟可见）；深色宽腿长裤；头戴深色包头／软帽；肩挎布带",
    "全身（侧背身，行走）", "劳作",
    "现在沙溪的群众还保留着传统的劳作方式。",
    "现在沙溪的群众还保留着传统的劳作方式。",
    "图注点明“传统的劳作方式”，画面为单一男性赶马者牵两匹驮骡，性别由画面明确",
    "图注未点村；村籍按正文“沙溪古镇”“沙溪寺登街”落寺登村，属推定；逆光剪影，衣色过深",
    "B",
    "驮架、驮篓与赶马人走位关系清楚，是“当代沙溪仍用骡马驮运”的现场图；服饰只能读轮廓",
    "沙溪古道·牵骡驮运的赶马人", "正文与图注均作“沙溪古镇”“沙溪寺登街”", "2020-12")

# ---------------- 二、木匠／石匠／银匠／陶匠
rec("F20-22-04", "R20-005", "F20-22", "04", "剑川县|未注|未注", "木雕劳作（工作台前修光）",
    "段四兴（剑川木雕国家级非遗代表性传承人）", "男", "未述（正文称“两鬓斑白”）", "木雕匠人／传承人",
    "白色对襟立领上衣（布扣一路到底）；蓝底白花无袖领褂（满绣团花与几何边）；深色下装（画面未及）",
    "半身（俯身，正面偏侧）", "劳作",
    "潜心创作的段四兴 供图",
    "潜心创作的段四兴 供图；正文“段四兴…国家级非物质文化遗产代表性项目（剑川木雕）国家级代表性传承人”",
    "图注点名段四兴，正文给出传承人身份与“两鬓斑白”的年龄线索；性别由画面与称谓明确",
    "图注不落村；画面只到腰以上，下装与鞋不可见",
    "A",
    "对襟布扣、领褂镶边与团花满绣三要素齐全，且手执凿、锤正在修光，是本轮“工匠劳作＋白族男装”最完整的一幅",
    "剑川木雕·段四兴修光时的对襟与领褂", "正文只作“剑川是滇西的一个小县城”，无村名", "2024-06")

rec("F20-22-03", "R20-006", "F20-22", "03", "剑川县|未注|未注", "非遗访谈（云南网演播间）",
    "段四兴", "男", "未述（正文称“两鬓斑白”）", "木雕匠人／传承人",
    "蓝底白花无袖领褂（细白线绣团花）；白色翻领衬衫（内）；短发",
    "半身（正面坐姿）", "常服（上节目）",
    "近日，记者在云南网演播间“云游非遗故事会”系列专场直播现场，对话……段四兴",
    "近日，记者在云南网演播间“云游非遗故事会”系列专场直播现场，对话国家级非物质文化遗产代表性项目（剑川木雕）国家级代表性传承人段四兴。",
    "图注与正文均点名段四兴；性别由画面明确",
    "非劳作现场，是演播间访谈；图注不落村",
    "B",
    "正面平光下领褂的门襟、镶边与团花纹样最清楚，可作领褂纹样的比对基准；场景为演播间，非工作现场",
    "剑川木雕·段四兴访谈时的蓝底白花领褂", "正文只作“剑川”，无村名", "2024-06")

rec("F20-22-05", "R20-007", "F20-22", "05", "剑川县|未注|未注", "木雕上墙安装（工地）",
    "木雕安装工匠（身份未具名）", "男", "未述", "木雕安装工",
    "灰色圆领卫衣（袖口收紧）；深色牛仔裤；短发",
    "全身（侧身，抬臂扶板）", "劳作",
    "（云南网该文配图，未附独立图注）",
    "段四兴和他的团队在迪庆州、怒江州等多地长期举办木雕技艺培训班……",
    "画面为成年男性单独作业，性别由画面明确；身份未在图注具名",
    "图注缺失，人物是否为段四兴本人不能确证，本条目只记“木雕安装工匠”",
    "C",
    "仰头扶板上墙，可见木雕成品的厚度与安装工序；着现代便装，无民族服饰要素",
    "剑川木雕·成板上墙安装", "正文只作“剑川”，无村名", "2024-06")

rec("F20-11-12", "R20-008", "F20-11", "12", "剑川县|未注|未注", "木雕劳作（雕刻）",
    "剑川木雕匠人（未具名）", "男", "未述", "木雕匠人",
    "深灰印花T恤（圆领短袖）；腕戴白色手镯／腕带",
    "近景（头肩与双手）", "劳作",
    "剑川木雕匠人正在雕刻。 徐 俊摄（人民视觉）",
    "剑川木雕匠人正在雕刻。 徐 俊摄（人民视觉）",
    "图注直接写明“剑川木雕匠人”，性别由画面明确",
    "图注不落姓名与村；只到近景，服饰仅T恤",
    "C",
    "运刀手势与凿、坏料的关系清楚，可作“雕刻手势”的图解；服饰为现代T恤，无民族要素",
    "剑川木雕·运刀手势近景", "图注只作“剑川”，无村名", "2023-04")

rec("F20-23-12", "R20-009", "F20-23", "12", "剑川县|羊岑乡|兴文村", "木雕工坊劳作（助残培训车间）",
    "杨元松工作室的雕刻学徒（五名男性）", "男", "未述", "木雕学徒",
    "现代便装：短袖T恤／卫衣／牛仔裤；一人系围裙式工作服；一人着红色工装外套",
    "全身（车间全景，多人）", "劳作",
    "作品：《自力更生 木雕创收》 作者：刘志红——这张照片拍摄的是羊岑乡兴文村党员致富带头人杨元松的工作室里的雕刻场景。",
    "这张照片拍摄的是羊岑乡兴文村党员致富带头人杨元松的工作室里的雕刻场景。杨元松多年来用心授艺，累计免费培训100余名农村劳动力，其中有30余名残疾人，目前还有6名残疾人在他的工作室工作。",
    "图注点明村名与工作室；画面五名作业者均为成年男性，性别由画面明确",
    "图注未逐个具名；服饰为现代便装，无民族要素",
    "C",
    "五人围案作业、案上凿锤与坯料关系清楚，是“剑川木雕工坊劳作组织”的场合图；无民族服饰",
    "剑川木雕·兴文村工坊的集体雕刻", "图注“羊岑乡兴文村党员致富带头人杨元松的工作室”", "2019-06")

rec("F20-15-02", "R20-010", "F20-15", "02", "鹤庆县|未注|新华村", "银器錾刻（作坊）",
    "寸发标（国家级非遗代表性传承人、中国工艺美术大师）", "男", "未述", "银匠",
    "蓝底白花无袖领褂（白线绣团花与几何边）；黑白格纹衬衫（内）；细框眼镜",
    "半身（正面，低首錾刻）", "劳作",
    "寸发标专注于手工银器錾刻。（图片由受访者提供）",
    "寸发标专注于手工银器錾刻。（图片由受访者提供）；正文“寸发标的家乡在云南省大理白族自治州鹤庆县新华村”",
    "图注点名寸发标；正文给出“鹤庆县新华村”村籍与传承人身份；性别由画面明确",
    "图注不落乡镇；画面只到胸腹，下装不可见",
    "A",
    "领褂的立领、门襟、下摆镶边与格纹内衬层次齐全；手中錾子与银片工序明确，是银匠一类的标准样本",
    "鹤庆银匠·寸发标錾刻时的蓝底白花领褂", "正文“云南省大理白族自治州鹤庆县新华村”", "2025-11")

rec("F20-14-23", "R20-011", "F20-14", "23", "剑川县|未注|未注", "石窟保护（石作现场）",
    "石钟山石窟保护工作人员（与学者对谈）", "男", "未述", "文保／石作现场人员",
    "藏青色连体工作服（胸前口袋带绿色标识）；深灰圆领T恤（内）",
    "半身（正面站立，双手交握）", "工作现场",
    "（界面新闻组图图注：段钟鹏正在和学者吴东升探讨佛教手印／工作人员在给游客讲解）",
    "这里每一天都有工作人员巡山沙登箐区域……段钟鹏在扫地。工作人员杨金亮在做当日工作的收尾工作。",
    "画面为两名成年男性，性别明确；具体姓名不能与图序对位",
    "该组图注未逐图对应，主体是否即段钟鹏未能确证；本人是石窟保护人员，不是石匠，本条目按“石作现场人员”记，不作匠人认定",
    "C",
    "连体工作服的形制（胸袋、标识、袖口）可辨，是石作／文保一线的工作装；无民族服饰要素",
    "石钟山石窟·文保工作服", "正文只作“石钟山石窟”“剑川”，无村名", "2023-10")

rec("F20-08-10", "R20-012", "F20-08", "10", "剑川县|甸南镇|未注", "制陶（拉坯）",
    "董志明（白族土陶传习所）", "男", "未述", "陶匠",
    "藏青POLO衫（紫红罗纹袖口与领口）；深色牛仔裤",
    "全身（坐姿，正面偏侧）", "劳作",
    "（新浪转载新华网图集，未逐图附注；图集说明：剑川县甸南镇董志明家中的剑川白族土陶传习所，6月15日摄，新华网吴丹摄）",
    "近日，在云南省大理白族自治州剑川县甸南镇董志明家中的剑川白族土陶传习所……（新华网 吴丹 摄）",
    "图集说明点明甸南镇与董志明家传习所；画面主体为成年男性，性别由画面明确",
    "图集未逐图附注，具体是董志明本人还是其父董月畅，原页不能确证，本条目按“传习所男性陶匠”记；村名未出",
    "C",
    "双手抱泥在轮盘上定中心，拉坯手势与泥团关系清楚；着现代便装",
    "剑川黑陶·拉坯定中心", "图集说明“剑川县甸南镇董志明家中”，无村名", "2022-06")

rec("F20-08-11", "R20-013", "F20-08", "11", "剑川县|甸南镇|未注", "制陶（窑前）",
    "董志明（白族土陶传习所）", "男", "未述", "陶匠",
    "浅灰西装外套；白色圆领T恤",
    "全身（侧身站立，手持陶坯）", "作坊",
    "（同上图集说明；该幅未附独立图注）",
    "进入董志明正在照料的后院，只见一大一小两个土窑并排而立……",
    "图集与正文均指向董志明家后院土窑；画面主体为成年男性，性别由画面明确",
    "图注未逐图对应；西装外套为受访／讲解场合着装，不是干窑时的劳作装",
    "C",
    "手持黑陶坯与身后馒头窑同框，可作“窑与坯”的关系图；人物着装偏讲解场合",
    "剑川黑陶·窑前的持坯讲解", "图集说明“剑川县甸南镇”，无村名", "2022-06")

rec("F20-06-06", "R20-014", "F20-06", "06", "剑川县|未注|未注", "制陶（取土备料）",
    "黑陶作坊男性（身份未在图注标明）", "男", "未述", "陶匠／作坊成员",
    "灰色圆领卫衣（左胸小标）；深色牛仔裤；腰间挂钥匙",
    "全身（站立，双手捧土块）", "劳作",
    "（页面未附图注）",
    "黑陶的意义在于每一件都是独一无二的。董志明总结。……进入董志明正在照料的后院，只见一大一小两个土窑并排而立",
    "画面为成年男性单人在土料堆前，性别由画面明确；身份只能据正文家庭作坊推定",
    "页面无逐图图注，人物身份不能确证；县乡村名在该页未出，按口径记未注",
    "C",
    "怀抱土块立于土料堆前，是“取土—备料”环节的现场图；着现代便装",
    "剑川黑陶·院内取土备料", "该页正文未出县乡村名", "2024")

# ---------------- 三、山区劳作（筑路、搬运、放牧）
rec("F20-13-21", "R20-015", "F20-13", "21", "未注|未注|未注", "公路修筑（滇缅公路）",
    "筑路民工（十余人，露天歇息）", "男（群体）", "未述", "筑路民工",
    "深色短打上衣；宽腿裤；部分戴宽檐帽或缠头；赤足",
    "群体远景（坐卧于路侧）", "劳作／歇息",
    "（图二十一 修建中的滇缅公路）",
    "（图二十一 修建中的滇缅公路）",
    "图注点明“修建中的滇缅公路”，画面为露天歇息的筑路工群体，按图注与场合判为男性群体",
    "群体远景，个体服饰不可逐一辨认；图注不落县村",
    "C",
    "路侧坐卧的一排民工与身后路基、料堆关系清楚，是“山区重体力劳作男性场合”的场合图，非服饰细读样本",
    "滇缅公路修筑·路侧歇息的民工", "图注无地名", "1938")

rec("F20-13-24", "R20-016", "F20-13", "24", "大理市|未注|未注", "木料搬运（大理天主教堂营造）",
    "抬运原木的工匠（十余人）", "男（群体）", "未述", "木作工匠／劳役",
    "深色短衫；宽腿裤；部分缠头或戴帽；赤足",
    "群体中景（合抬原木行进）", "劳作",
    "（图二十四）从林中运输教堂建筑所需木材",
    "（图二十四）从林中运输教堂建筑所需木材；正文“从森林砍伐、运送木料、抛光打磨木柱……”",
    "图注点明运木工序；画面为成队男性合抬原木，按图注与场合判为男性群体",
    "群体中景，个体服饰只到轮廓；村名未出，行政区只落大理市（教堂在大理古城）",
    "C",
    "绳杠、抬肩与队列的组织方式清楚，是“山区运木”工序的实证；服饰细节不可读",
    "大理天主教堂营造·林中运木", "图注作“大理天主教堂”，无村名", "1924—1930年代")

rec("F20-20-20", "R20-017", "F20-20", "20", "剑川县|沙溪镇|寺登村", "放牧／赶牛过桥（日常劳作）",
    "赶牛村民（前引者）与随行三人", "男", "未述", "牧者／村民",
    "深色拉链夹克；深色长裤；鸭舌帽；颈间挂白色布巾；后随者戴草帽、穿浅色上衣",
    "全身（行走，侧身）", "劳作",
    "沙溪古镇玉津桥联通着黑惠江两岸的群众。",
    "沙溪古镇玉津桥联通着黑惠江两岸的群众。",
    "图注点明玉津桥与过桥群众；前引者为成年男性，性别由画面明确",
    "图注未点村；村籍按“沙溪古镇”落寺登村，属推定；着装为当代日常装",
    "B",
    "帽、颈巾、拉链夹克三件可辨，牛群与石桥构成“放牧过桥”的完整劳作现场",
    "沙溪玉津桥·赶牛过桥的牧者", "图注“沙溪古镇玉津桥”，无村名", "2020-12")

# ---------------- 四、渔民
rec("F20-03-05", "R20-018", "F20-03", "05", "大理市|挖色镇|海印村", "洱海生态调控捕捞（开海下网）",
    "杨瑞兴（渔民，画面右侧戴帽者）与同伴", "男", "未述", "渔民",
    "亮蓝连帽防水罩衣（另一人着深灰防水服）；深色夹克与红色内层袖口；皮／毡帽；橡胶手套；船头堆放电瓶式渔灯",
    "全身（船上作业，正面偏侧）", "劳作",
    "渔民杨瑞兴（右1）正在洱海里下渔网、布渔灯（摄于11月12日）。新华网 赵普凡 摄",
    "渔民杨瑞兴（右1）正在洱海里下渔网、布渔灯（摄于11月12日）。新华网 赵普凡 摄；正文“大理市挖色镇海印村渔民杨瑞兴”",
    "图注点名杨瑞兴并标注“右1”；正文给出“大理市挖色镇海印村”村籍；两名成年男性，性别明确",
    "图注未记岁数；渔灯与网具遮挡部分衣身",
    "A",
    "防水罩衣、红色袖口、橡胶手套三件齐备，配渔网与渔灯，是“洱海开海捕捞作业装”最完整的样本",
    "洱海开海·海印村渔民下网布灯", "正文“大理市挖色镇海印村”", "2025-11")

rec("F20-05-10", "R20-019", "F20-05", "10", "大理市|双廊镇|未注", "洱海拉网（开海集体拉网）",
    "拉网人群（前排多名白族成年男子，间有妇女）", "男（群体）", "未述", "渔民／村民",
    "白布包头（部分于额前打结）；白色对襟上衣；蓝色对襟领褂或蓝布围腰；宽腿裤；赤足涉水；妇女着白族女装（红蓝领褂、包头与头饰）",
    "全身（岸边列队拉网，群体）", "劳作",
    "（云南网 2011 年洱海专题配图，页面未附逐图图注）",
    "双廊古镇的居民，祖祖辈辈以打鱼为生，几乎每家都有帆船、捕鱼船，撒网、拉网、缥网。",
    "正文点明双廊居民以打鱼为生并逐一列出撒网／拉网／缥网；画面前排多名成年男性，白布包头与白对襟在近景可辨",
    "页面无逐图图注；村名未出，只到“双廊古镇”，按口径记未注",
    "A",
    "前排男子的白布包头＋白对襟＋蓝领褂三层结构在读图距离内可辨，是“洱海开海拉网”最完整的男性群像",
    "洱海拉网·双廊男子的包头与对襟", "正文只作“双廊古镇”，无行政村", "2011-10")

rec("F20-05-11", "R20-020", "F20-05", "11", "大理市|未注|未注", "鱼鹰捕鱼（洱海）",
    "洱海鱼鹰渔夫（未具名）", "男", "未述", "渔民",
    "宽檐竹编斗笠；白色对襟上衣；深色无袖领褂（外）；手持竹篙；船头立鱼鹰（鸬鹚）",
    "半身（侧背身，乘船）", "劳作",
    "渔舟唱晚 洱海千年（云南网专题页头图）",
    "“享渔沟之饶，据淤田之利”……洱海鱼族颇多，视他水所出较美",
    "专题页头图，人物为成年男性渔夫，性别由画面明确；具体姓名未载",
    "该图为专题版式合成，压有大字标题与站标；村名未出",
    "B",
    "斗笠、白对襟与深色领褂在逆光剪影下轮廓清楚，是“洱海鱼鹰渔夫”的经典图像；版式压字影响细节",
    "洱海鱼鹰渔夫·斗笠与白对襟", "正文只作“洱海”，无行政区与村", "2011-10")

# ---------------- 五、老年男性／羊皮褂／长衫／包头
rec("F20-27-06", "R20-021", "F20-27", "06", "云龙县|白石镇|云顶村", "日常（冬日着羊皮褂）",
    "云顶村白族老年男性（未具名）", "男", "老年（须发皆白；正文只称“白族群众”）", "村民",
    "翻毛羊皮褂（羊毛朝外，前襟敞开）；深色对襟内衫；深色布帽／皮帽；身后檐下挂满玉米",
    "半身（正面，近景）", "日常／御寒",
    "（春城晚报图注三则）挡风保暖，羊皮衣很实用。／羊皮衣是乡愁。／羊皮衣也是时尚。",
    "寒冬时节，云龙县白石镇云顶村的白族群众又穿起了羊皮衣，这是该县最后一个穿羊皮衣的山村……男子穿羊皮褂，妇女穿羊皮衣",
    "正文明确“男子穿羊皮褂”并按性别区分羊皮褂／羊皮衣；画面主体为老年男性，性别与年龄由画面明确",
    "三条图注与图序未严格对位，本幅取“挡风保暖，羊皮衣很实用”一则的可能性大；未记岁数",
    "A",
    "翻毛羊皮褂的毛面、领口与前襟开合在近景内可辨，是“云龙山地白族男性羊皮褂”最直接的一幅，且与正文“男子穿羊皮褂”互证",
    "云顶村·老年男性的翻毛羊皮褂", "正文“云龙县白石镇云顶村”", "2017-12")

rec("F20-27-05", "R20-022", "F20-27", "05", "云龙县|白石镇|云顶村", "出行（骑车穿羊皮衣）",
    "云顶村白族男性（未具名）", "男", "未述", "村民",
    "翻毛羊皮长褂（毛面朝外，前襟敞）；深色内衫；深色长裤；骑行头盔／帽",
    "全身（骑坐摩托车，侧身）", "日常／出行",
    "（春城晚报图注三则；该幅对应“羊皮衣也是时尚”一则的可能性大）",
    "云顶村的白族群众却依然保留了穿羊皮衣的习惯，成为该县最后一个穿羊皮衣的山村。",
    "正文点明云顶村白族群众冬穿羊皮衣；画面主体为成年男性，性别由画面明确",
    "图注与图序未严格对位；骑行姿态下前襟与下摆被压叠，结构只能读轮廓",
    "B",
    "羊皮褂在骑行姿态下仍可辨毛面与前襟开合，是“羊皮衣当代日常用法”的补充样本",
    "云顶村·骑摩托穿羊皮衣的男子", "正文“云龙县白石镇云顶村”", "2017-12")

rec("F20-20-16", "R20-023", "F20-20", "16", "剑川县|沙溪镇|寺登村", "群众文艺表演（兴教寺前集会）",
    "兴教寺前围观与参演群众", "男（群体）", "未述", "村民",
    "白布包头；白色对襟上衣；蓝色领褂；草帽；深色长裤",
    "群体全景", "集会／表演",
    "沙溪寺登街上的群众文艺表演。",
    "沙溪寺登街上的群众文艺表演。",
    "图注点明“群众文艺表演”；人群前排多名戴白布包头、穿白对襟的成年男性可辨，按画面判为男性在场",
    "数百人场合图，个体不可逐一读图，不能据以读单件结构；性别按群体记",
    "C",
    "兴教寺山门与人群的规模关系清楚，可作“沙溪男性包头与白对襟的日常在场率”的场合证据；个体服饰不可细读",
    "沙溪寺登街·集会人群中的男性包头", "图注“沙溪寺登街”，无行政村", "2020-12")

rec("F20-13-28", "R20-024", "F20-13", "28", "大理市|未注|未注", "宗教活动（弥撒散场）",
    "大理天主教堂庭院信众（男女杂处）", "男（群体）", "未述", "信众",
    "及踝长衫／长袍；礼帽；对襟短褂；妇女着长袍与头巾",
    "群体中景（庭院散场）", "常服／礼服",
    "（图二十八）弥撒结束后的天主教堂庭院",
    "（图二十八）弥撒结束后的天主教堂庭院；正文“弥撒结束后教堂院子中云集的信众”",
    "图注点明弥撒散场的信众群；画面右侧数名男性着长衫戴礼帽可辨，性别按群体记",
    "中景人群，个体不可逐一读图；村名未出，行政区只落大理市",
    "C",
    "长衫下摆与礼帽在人群中可辨，是“民国大理男性长衫在场”的场合图；不能据以读面料与剪裁",
    "大理天主教堂·散场信众中的长衫男子", "图注作“大理天主教堂”，无村名", "1930—40年代")


def main():
    EV.mkdir(exist_ok=True)
    raw = {}
    for line in (BUILD / "raw.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if "cid" in r:
            raw[r["cid"]] = r
    prior = json.loads((BUILD / "prior-index.json").read_text(encoding="utf-8"))
    base_dh = list(prior["dhash"])

    def ham(a, b):
        return bin(int(a, 16) ^ int(b, 16)).count("1")

    rows, drow = [], []
    for rec_ in R:
        src = BUILD / "candidates" / f"{rec_['cid']}.jpg"
        dst = EV / f"{rec_['record_id']}.jpg"
        shutil.copy2(src, dst)
        im = Image.open(dst)
        b = dst.read_bytes()
        sha = hashlib.sha256(b).hexdigest()
        dh = raw[rec_["cid"]]["dhash"]
        best = sorted((ham(dh, d), d) for d in base_dh)[0]
        loc = (prior["dhash"].get(best[1]) or [["", "", ""]])[0]
        row = dict(
            record_id=rec_["record_id"], source_url=SOURCES[rec_["family"]]["url"],
            source_family=rec_["family"], locator=f"正文图 {rec_['item_no']}",
            quote=rec_["quote"], branch="dali-ba", locality=rec_["locality"],
            era=rec_["era"], kind="photo", sha256=sha,
            local_path=f"evidence/{rec_['record_id']}.jpg",
            person_or_object=rec_["person"], gender=rec_["gender"], age=rec_["age"],
            marital_status="未述", role=rec_["role"], occasion=rec_["occasion"],
            parts=rec_["parts"], view=rec_["view"], wear_state=rec_["wear"],
            rights="媒体公发图，仅内部研究比对；未取得著作权人授权、无人物肖像许可",
            status="net_new", limits=rec_["limits"], published_at=SOURCES[rec_["family"]]["published"],
            pixel_size=f"{im.width}x{im.height}", prior_url=loc[2] or "",
            prior_hash=best[1], prior_visual=f"库内最近邻 dHash 距离 {best[0]}（阈值≤4 判近重）",
            detail_review=rec_["detail"], family_id=rec_["family"], item_no=rec_["item_no"],
            item_title=rec_["item_title"], caption=rec_["caption"],
            source_media_url=raw[rec_["cid"]]["url"],
            attribution=SOURCES[rec_["family"]]["author"],
            identity_basis=rec_["identity_basis"],
            sha_dhash="".join(str(bin(int(c, 16))[2:].zfill(4)) for c in dh),
            bytes=len(b), source_credit=SOURCES[rec_["family"]]["publisher"],
            decision="admit", strict_delta=0, publishable_delta=0,
            evidence_grade=rec_["grade"])
        rows.append(row)

    # ---------------- evidence.csv
    cols = ["record_id", "source_url", "source_family", "locator", "quote", "branch",
            "locality", "era", "kind", "sha256", "local_path", "person_or_object",
            "gender", "age", "marital_status", "role", "occasion", "parts", "view",
            "wear_state", "rights", "status", "limits", "published_at", "pixel_size",
            "prior_url", "prior_hash", "prior_visual", "detail_review", "family_id",
            "item_no", "item_title", "caption", "source_media_url", "attribution",
            "identity_basis", "sha_dhash", "bytes", "source_credit", "decision",
            "strict_delta", "publishable_delta", "evidence_grade"]
    with open(HERE / "evidence.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    # ---------------- dedup.csv（全量候选，含判旧）
    ded = []
    for cid, r in raw.items():
        if not r.get("ok"):
            continue
        if min(r["w"], r["h"]) < 240 and r["dhash_near"] <= 4:
            continue
        fam = r["family_id"]
        state = "exclude_dup" if r["dhash_near"] <= 4 else (
            "exclude_dup" if r.get("dup_in_round") else "cand")
        hit = next((x for x in R if x["cid"] == cid), None)
        reason = ""
        if r["dhash_near"] <= 4:
            best = sorted((ham(r["dhash"], d), d) for d in base_dh)[0]
            loc = (prior["dhash"].get(best[1]) or [["?", "", ""]])[0]
            reason = f"旧账近重：{loc[0]} {loc[1]}（距离 {best[0]}）"
        elif r.get("dup_in_round"):
            reason = f"本轮内重复：{r['dup_in_round']}"
        elif not hit:
            reason = "主体非男性／非服饰可辨，未入账"
        ded.append(dict(
            cand_id=cid, family_id=fam, family_key=fam.lower(), idx=r["cid"].split("-")[-1],
            media_url=r["url"], sha256=r["sha256"], sha_dhash=r["dhash"],
            pixel_size=f"{r['w']}x{r['h']}", bytes=r["bytes"],
            exact_old_sha="no", near_old_id="", near_distance=r["dhash_near"],
            near_rule="hamming<=4 判近重（旧账全零占位已剔除）",
            size_ok="yes" if min(r["w"], r["h"]) >= 240 else "no",
            subject_screen="male_costume" if hit else ("dup" if state == "exclude_dup" else "screen_out"),
            admitted="yes" if hit else "no",
            exclude_reason="" if hit else reason,
            decision="admit" if hit else state,
            evidence_grade=hit["grade"] if hit else "",
            locality=hit["locality"] if hit else "",
            occasion=hit["occasion"] if hit else "",
            note=hit["detail"] if hit else ""))
    with open(HERE / "dedup.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=[
            "cand_id", "family_id", "family_key", "idx", "media_url", "sha256",
            "sha_dhash", "pixel_size", "bytes", "exact_old_sha", "near_old_id",
            "near_distance", "near_rule", "size_ok", "subject_screen", "admitted",
            "exclude_reason", "decision", "evidence_grade", "locality", "occasion", "note"])
        w.writeheader()
        w.writerows(ded)

    # ---------------- sources.csv
    with open(HERE / "sources.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["family_id", "name", "url", "publisher", "media", "author",
                    "published", "shoot", "capture_method", "admitted_count", "status_note"])
        for k, v in SOURCES.items():
            n = sum(1 for r in rows if r["family_id"] == k)
            w.writerow([k, v["name"], v["url"], v["publisher"], v["media"], v["author"],
                        v["published"], v["shoot"], v["capture"], n, v["note"]])

    # ---------------- image-delta.csv
    with open(HERE / "image-delta.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["delta_id", "record_id", "family_id", "item_no", "locality", "occasion",
                    "sha256", "sha_dhash", "pixel_size", "bytes", "prior_hash",
                    "prior_distance", "net_new", "strict_delta", "publishable_delta",
                    "rights_class", "status", "caption_verbatim", "village_basis_verbatim",
                    "notes", "evidence_grade"])
        for i, r in enumerate(rows, 1):
            w.writerow([f"D20-{i:03d}", r["record_id"], r["family_id"], r["item_no"],
                        r["locality"], r["occasion"], r["sha256"], r["sha_dhash"],
                        r["pixel_size"], r["bytes"], r["prior_hash"],
                        r["prior_visual"].split("距离 ")[1].split("（")[0], "yes", 0, 0,
                        "media_public", "net_new", r["caption"], r["limits"],
                        r["detail_review"], r["evidence_grade"]])

    # ---------------- review.csv
    with open(HERE / "review.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["review_id", "record_id", "family_id", "item_no", "locality", "occasion",
                    "clothing_visibility", "identity_basis", "age_marital_stated",
                    "caption_verbatim", "village_basis_verbatim", "rights_note",
                    "strict_ok", "publishable_ok", "reviewer_note", "verdict", "era",
                    "evidence_grade"])
        for i, (rec_, r) in enumerate(zip(R, rows), 1):
            vis = "full_readable" if r["evidence_grade"] == "A" else (
                "partial_readable" if r["evidence_grade"] == "B" else "context_only")
            w.writerow([f"V20-{i:03d}", r["record_id"], r["family_id"], r["item_no"],
                        r["locality"], r["occasion"], vis, rec_["identity_basis"],
                        rec_["age"], r["caption"], rec_["village_basis"],
                        "媒体公发，署名见 sources.csv；仅研究登记，不推送、不再分发",
                        0, 0, rec_["detail"], "admit", r["era"], r["evidence_grade"]])

    # ---------------- coverage.csv
    cov = OrderedDict()
    for r in rows:
        c, t, v = r["locality"].split("|")
        key = (c, t, v)
        e = cov.setdefault(key, {"n": 0, "occ": set()})
        e["n"] += 1
        e["occ"].add(r["occasion"])
    with open(HERE / "coverage.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["county", "township", "village", "records", "occasions",
                    "villages_covered", "note"])
        for (c, t, v), e in cov.items():
            note = ""
            if v == "未注":
                note = "图注／正文未出行政村名，按口径只到上级，不计入村覆盖"
            w.writerow([c, t, v, e["n"], "、".join(sorted(e["occ"])),
                        "yes" if v != "未注" else "—", note])

    # ---------------- gap-fill-report.csv
    gaps = [
        ("剑川县|沙溪镇|寺登村", "赶马人（当代驮运）", 1, "已补：人民画报牵骡赶马 1 幅（B）"),
        ("剑川县|未注|未注", "木匠劳作男装", 2, "已补：段四兴修光（A）、演播间领褂（B）"),
        ("剑川县|羊岑乡|兴文村", "木雕工坊集体劳作", 1, "已补：杨元松工作室 1 幅（C）"),
        ("鹤庆县|未注|新华村", "银匠劳作", 1, "已补：寸发标錾刻 1 幅（A）"),
        ("剑川县|甸南镇|未注", "陶匠劳作", 2, "已补：拉坯 1 幅、窑前持坯 1 幅（均 C）"),
        ("大理市|挖色镇|海印村", "渔民开海下网", 1, "已补：杨瑞兴下网布灯 1 幅（A）"),
        ("大理市|双廊镇|未注", "渔民拉网群像", 1, "已补：白布包头＋白对襟拉网 1 幅（A）"),
        ("云龙县|白石镇|云顶村", "老年男性／羊皮褂", 2, "已补：翻毛羊皮褂老人（A）、骑摩托羊皮衣（B）"),
        ("未注|—|—", "历史马帮（赶马人）", 4, "已补：谢阁兰马帮三图（B×3）、滇缅公路筑路工（C）"),
        ("剑川县|弥沙乡|弥井村", "盐帮背夫／盐工", 0, "弥井村 61 幅候选全为盐井、盐田、巷道外景；唯一人物近景图注作“身着‘衣子比甲’的妇女”，舞牛图为祭祀表演且性别未注，按“性别只在明确时记”全部未入账"),
        ("剑川县|未注|未注", "石匠／石作工序", 0, "石宝山—石钟山一带只找到石窟文保人员工作服 1 幅（C，且非石匠），无采石、凿石、雕刻石构件的人物图"),
        ("永平县|—|—", "核桃采收", 0, "漾濞／永平核桃稿主体为彝族村落或整版报纸扫描，无可用男性劳作图"),
        ("云龙县|—|—", "采药／砍柴／背运", 0, "检索仅得民族植物学论文与文字报道（含云龙白族药用植物研究 PDF），无男性劳作照片"),
        ("洱源县|—|—", "陶匠／土陶", 0, "洱源陶业仅有产品与窑址文字，未见工匠人物图"),
        ("大理市|未注|未注", "麂皮褂（男性）", 0, "麂皮褂只见于州政府服饰条文的文字描述，未见男性身着实物图；三联老照片中一件毛皮长大衣因民族归属疑为藏族商旅，弃收"),
        ("大理市|未注|未注", "老年男性长衫（单幅可读）", 0, "仅得教堂庭院人群（C，个体不可读）；未找到单幅全身长衫老人的公开图"),
    ]
    with open(HERE / "gap-fill-report.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["gap_rank", "priority_tier", "cell_kind", "county", "town", "village",
                    "occasion", "before_net_new", "filled_now", "net_new_added",
                    "record_ids", "status", "reason"])
        for i, (cell, occ, n, reason) in enumerate(gaps, 1):
            c, t, v = cell.split("|")
            ids = "；".join(r["record_id"] for r in rows
                            if r["locality"].startswith(f"{c}|") and (v == "—" or r["locality"].endswith(v)))
            w.writerow([i, "P1" if n else "P2", "gap_cell", c, t, v, occ, 0,
                        "yes" if n else "no", n, ids if n else "",
                        "filled" if n else "still_zero", reason])

    # ---------------- literature.csv
    lit = [
        ("L20-01", "政府网站条文", "白族服饰（大理白族自治州人民政府）",
         "https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html",
         "大理州人民政府网", "2026-04-07",
         "缠白布包头，上衣穿立领对襟布纽衣，俗称“三滴水”……外穿一件麂皮或山羊皮的领褂，下穿白或蓝色大裆裤",
         "大理市|—|—", "形制参考：坝区男装包头、三层对襟与麂皮／山羊皮领褂",
         "纯文字条文，配图与 r13-dali-ba 撞图，不计净新；本轮麂皮褂仍无图"),
        ("L20-02", "报纸图文条文", "云顶村：最后一个穿羊皮衣的村（春城晚报）",
         "https://m.kunming.cn/news/c/2017-12-10/4874556.shtml",
         "春城晚报／昆明信息港", "2017-12-10",
         "半山腰一般穿山羊皮，高寒山区穿绵羊皮，男子穿羊皮褂，妇女穿羊皮衣；天气冷了将羊毛穿在里面，天气热了又把羊毛翻到外面",
         "云龙县|白石镇|云顶村", "形制参考：男／女羊皮衣区分与毛面内外翻穿法",
         "同页 2 幅男性羊皮褂入账（R20-021／022）"),
        ("L20-03", "老照片文献", "旅人旧梦：外国摄影者眼中的大理社会与文化（1903—1952）",
         "http://mpre.lifeweek.com.cn/h5/article/detail?artId=2465",
         "三联生活周刊（中读）", "2017-06-28",
         "谢阁兰在大理途中所拍摄的马帮与驮夫，象征着将他从对中国的想象带入到现实世界的文明引路人……在他之后的文学作品《出征：真国之旅》中，“马帮”成为了一个特别的意象，甚至有专门一章《驮夫》",
         "未注|—|—", "文本依据：谢阁兰马帮三图的出处与拍摄者",
         "同页 6 幅老照片入账（R20-001～003、015、016、024）"),
        ("L20-04", "地方志式图文", "盐马古道遇弥井——千年盐井的“咸”与“淡”（云南网）",
         "https://m.yunnan.cn/system/2022/09/27/032296180.shtml",
         "云南网", "2022-09-27",
         "这里孕育了滇西地区四大盐井（诺邓井、乔后井、啦鸡井、弥沙井）之一的弥沙井，成为了“盐马古道”的发源地之一，与著名盐马古道重镇沙溪仅一山之隔",
         "剑川县|弥沙乡|弥井村", "背景依据：弥沙井在盐马古道中的位置，用于赶马人／背夫一类的语境说明",
         "仅作背景引文，该页人物图均未入账（性别不符或未注）"),
    ]
    with open(HERE / "literature.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["lit_id", "kind", "title", "source_url", "media", "published",
                    "claim_verbatim", "locality", "branch", "rights", "use_in_round",
                    "recorded_note", "excluded_from_count", "reason"])
        for lid, kind, title, url, media, pub, claim, loc, use, note in lit:
            w.writerow([lid, kind, title, url, media, pub, claim, loc, "dali-ba",
                        "公开网页引文", use, note, "yes", "文本／他县图，不计净新"])

    # 统一 LF，避免 CRLF 抖动
    for p in HERE.glob("*.csv"):
        t = p.read_bytes().replace(b"\r\n", b"\n")
        p.write_bytes(t)

    print(json.dumps({
        "records": len(rows),
        "grades": dict(Counter(r["evidence_grade"] for r in rows)),
        "counties": dict(Counter(r["locality"].split("|")[0] for r in rows)),
        "villages": sorted({r["locality"] for r in rows if not r["locality"].endswith("未注")}),
        "dedup_rows": len(ded),
        "dup_excluded": sum(1 for d in ded if d["decision"] == "exclude_dup"),
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
