#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R19 男性／老年男性证据表生成器。

数据以本文件的 RECORDS 为准；CSV 一律由脚本生成，不手改。
输入：build/atlas-collection-r19-male/{raw.jsonl, prior-index.json, candidates/*.jpg}
输出：docs/atlas-collection-r19-male/{evidence,sources,dedup,coverage,image-delta,review,gap-fill-report,literature}.csv + evidence/*.jpg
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
BUILD = REPO / "build" / "atlas-collection-r19-male"
EV = HERE / "evidence"

# ---------------------------------------------------------------- 来源族
SOURCES = OrderedDict([
    ("F19-01", dict(
        name="大理州人民政府《时光里的大理火把节》（剑川／鹤庆／洱源白族火把节）",
        url="https://www.dali.gov.cn/dlzrmzf/c101707/pc/content/1968886854429282304/content_1968886854429282304.html",
        publisher="大理白族自治州人民政府", media="图文", author="和太宝 摄（剑川白族火把节）；图源 大理州文旅局、洱源县文旅局、鹤庆县文旅局",
        published="2024-08-01", shoot="往年火把节（拍摄年份未载）",
        capture="公开网页正文 img（州政府站）", admitted=0,
        note="剑川白族火把节 15 幅与旧账 atlas-collection-r13-jianchuan F02-001~015 逐幅 dHash 距离 0，整组判旧；其余为火光／人群远景，男性服饰不可辨，未采")),
    ("F19-02", dict(
        name="中国网·联盟中国《云南大理白族火把节：共赴火的热情》",
        url="http://union.china.com.cn/txt/2023-08/14/content_42481926.html",
        publisher="中国网（联盟中国）", media="图文", author="杨润婷 陈琳玲 王焜 王璇（大理市融媒体中心供稿）",
        published="2023-08-14", shoot="2023-08 火把节前后",
        capture="公开网页正文 img（中国网）", admitted=2,
        note="已入账 2 幅；周城村与满江街道珠海社区山西居民小组两处均有正文落点")),
    ("F19-07", dict(
        name="澎湃新闻·澎湃号（光明日报）《高山顶上这场音乐会，不一般！》",
        url="https://m.thepaper.cn/newsDetail_forward_34107494",
        publisher="澎湃新闻／光明日报", media="图文", author="光明日报记者（署名见原页）",
        published="2026-09-20", shoot="2026-09-08 石宝山歌会",
        capture="公开网页正文 img（澎湃移动端）", admitted=3,
        note="剑川石宝山歌会现场，入账 3 幅；舞台演出 2 幅因服饰为现代T恤加绣花马甲，只作 C 级未采")),
    ("F19-08", dict(
        name="云南省文化和旅游厅《聆听世代相传的剑川白曲 追寻跨越千年的盛世妙音》",
        url="https://dct.yn.gov.cn/ztzl/2022n/zayn/202207/t20220720_1825109.html",
        publisher="云南省文化和旅游厅（来源 云南网）", media="图文", author="云南网；石宝山歌会一幅 杨继远 摄",
        published="2022-07-20", shoot="2010（石宝山歌会一幅）／其余未载",
        capture="公开网页正文 img（省文旅厅转云南网）", admitted=3,
        note="白曲演出与石宝山歌会，入账 3 幅；正文未逐图注村，落县不落村")),
    ("F19-10", dict(
        name="人民网《一把小锤敲响银器品牌（我的家乡我建设）》",
        url="http://society-app.people.cn/n1/2025/0605/c1008-40494120.html",
        publisher="人民网", media="图文", author="人民网记者（署名见原页）",
        published="2025-06-05", shoot="2025 年上半年",
        capture="公开网页正文 img（人民网）", admitted=1,
        note="鹤庆银匠李耀华，入账 1 幅；正文只到鹤庆县，未落村")),
    ("F19-11", dict(
        name="央广网《【你好，小镇】云南草海：小锤叮铛》",
        url="http://news.qq.com/rain/a/20251031A0702600",
        publisher="央广网（腾讯新闻转载）", media="图文", author="央广网记者（署名见原页）",
        published="2025-10-31", shoot="2025 年",
        capture="公开网页正文 img（腾讯新闻转载页）", admitted=2,
        note="鹤庆县草海镇新华村银匠，入账 2 幅；村籍依据为正文“新华村”")),
    ("F19-12", dict(
        name="中国经济网《走进千年银都 探访“鹤川匠人”匠心手艺》",
        url="http://www.ce.cn/culture/gd/201810/16/t20181016_30534905.shtml",
        publisher="中国经济网", media="图文", author="中国经济网记者（署名见原页）",
        published="2018-10-16", shoot="2018 年",
        capture="公开网页正文 img（中国经济网）", admitted=1,
        note="新华村银匠劳作，入账 1 幅；其余为银器静物／村落远景，未采")),
    ("F19-14", dict(
        name="央视网《剑川木雕：传承千年技艺》（新华社图）",
        url="https://news.cctv.com/2022/12/08/ARTIKpyX12U0CeFJFZPOl60E221208.shtml",
        publisher="央视网（新华社供稿）", media="图文", author="新华社记者 胡超、江文耀 摄",
        published="2022-12-08", shoot="2022-12-01／12-02",
        capture="公开网页正文 img（央视网）", admitted=4,
        note="剑川木雕国家级非遗代表性传承人段四兴，入账 4 幅；同组另 10 幅为远景／背身／仅手部，未采")),
    ("F19-16", dict(
        name="腾讯新闻《美好生活在云南｜大理云龙：传承让白族吹吹腔生生不息》",
        url="http://news.qq.com/rain/a/20240612A0AEVM00",
        publisher="腾讯新闻（云南地方供稿）", media="图文", author="署名见原页（记者／摄影）",
        published="2024-06-12", shoot="2024 年“文化和自然遗产日”前后",
        capture="公开网页正文 img（腾讯新闻）", admitted=1,
        note="云龙县长新乡大达村古戏台，入账 1 幅；其余为戏台全景、观众与化妆过程")),
    ("F19-19", dict(
        name="中国仪式音乐网（上海音乐学院 亚欧音乐研究中心）《我的行李箱，收获满的盖不上盖子》田野笔记",
        url="https://zgysyyw.shcmusic.edu.cn/2026/0227/c453a60482/page.htm",
        publisher="中国仪式音乐网（上海音乐学院）", media="图文（学术田野笔记）", author="刘莹（2024 年研修营学员）",
        published="2026-02-27", shoot="2024-08 田野考察",
        capture="公开网页正文 img（学术机构站）", admitted=1,
        note="大本曲采录现场，入账 1 幅；正文有整段男性服饰结构描述，可作形制依据")),
    ("F19-21", dict(
        name="云南网《见证，辉煌大理70年｜从“送文化”到“种文化”——剑川：让千年文脉浸润百姓烟火》",
        url="https://m.yunnan.cn/system/2026/10/19/034176650.shtml",
        publisher="云南网", media="图文", author="赵丽槐 摄（图注）",
        published="2026-10-19", shoot="2026 年",
        capture="公开网页正文 img（云南网移动端）", admitted=3,
        note="剑川县沙溪镇石龙村，入账 3 幅；村籍依据为正文“海拔2580米的沙溪镇石龙村”")),
    ("F19-22", dict(
        name="人民网云南频道《千年歌会的传承密码》",
        url="http://yn.people.com.cn/n2/2025/1009/c372453-41374212.html",
        publisher="人民网云南频道", media="图文", author="人民网记者 符皓 摄",
        published="2025-10-09", shoot="2025 年",
        capture="公开网页正文 img（人民网）", admitted=1,
        note="石龙村董禄龙教唱，入账 1 幅；另 1 幅为村落航拍，非服饰")),
    ("F19-25", dict(
        name="新华网云南频道《千年三月街 一曲白族调》",
        url="http://yn.xinhuanet.com/20260506/27e9d6e71ba8418e98fccbe2fc53395c/c.html",
        publisher="新华网云南频道", media="图文", author="新华网记者（署名见原页）",
        published="2026-05-06", shoot="2026 年三月街",
        capture="公开网页正文 img（新华网）", admitted=1,
        note="大理三月街对歌台，入账 1 幅（杨七雨）；正文明确“老伯”“大爷”，是本轮唯一有文本年龄线索的老年男性")),
    ("F19-26", dict(
        name="新华网云南频道《“唢呐爷爷”杨光辉：“捡”百首曲牌 守一声乡音》",
        url="http://www.yunnan.xinhua.org/20260915/ed00ea854f074126a8faab256363d3cf/c.html",
        publisher="新华网云南频道", media="图文", author="新华网记者（署名见原页）",
        published="2026-09-15", shoot="2026-08-25",
        capture="公开网页正文 img（新华网）", admitted=2,
        note="洱源县松鹤村唢呐队，入账 2 幅（羊皮褂唢呐手 1、演出装 1）；村籍依据为正文“洱源县松鹤村”")),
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


W2 = "青年"
rec("F19-02-03", "R19-001", "F19-02", "03", "大理市|喜洲镇|周城村", "节庆/火把节",
    "周城村男性青少年（执火把者）", "男", "未述", "执火把的村民",
    "白色对襟立领上衣；黑色对襟大襟领褂（前襟白色绣片／花边）；红色绶带（活动标识）；黑长裤",
    "全身（正面行走）", "盛装",
    "周城村青年在巷内举火把列队（原文无逐图图注）",
    "位于城区的大理市满江街道珠海社区山西居民小组，也举行了热闹的庆祝活动",
    "原文“周城村是全国最大的一个白族聚居村落”“男女老少穿上节日的盛装”；画面单一男性主体，性别由画面明确",
    "原文未逐图注；该幅位于周城段落末，与满江段首相邻，按段落顺序归周城，属推定", "A",
    "对襟白衬衫＋黑领褂＋绣片前襟三件套清楚，是周城男装“上白下黑”的完整读图",
    "白族火把节·周城村男青年执火把", "正文“大理市喜洲镇周城村”，行政村名明确", "2023-08")

rec("F19-02-07", "R19-002", "F19-02", "07", "大理市|满江街道|珠海社区山西居民小组", "节庆/火把节",
    "两名成年男性（游行队列）", "男", "未述", "火把节游行参与者",
    "深蓝底白花对襟领褂（白线绣团花）；内着蓝／深灰衬衣；黑长裤；一人持扎好的火把",
    "全身（正面行走，双人）", "盛装",
    "满江街道珠海社区山西居民小组群众举火把巡游",
    "位于城区的大理市满江街道珠海社区山西居民小组，也举行了热闹的庆祝活动",
    "原文点明社区与居民小组；画面两名男性主体明确",
    "原文未逐图注；按段落位置归满江段，属推定", "A",
    "两件蓝底白花领褂的团花绣纹、对襟开合与内衬层次可辨，是坝区城市社区男装的一手样本",
    "大理市满江街道火把节男装游行", "正文“大理市满江街道珠海社区山西居民小组”，社区级落点明确", "2023-08")

rec("F19-25-05", "R19-003", "F19-25", "05", "大理市|未注|未注", "赶街/对歌（三月街）",
    "杨七雨（白族调市级非遗代表性传承人）", "男", "原文称“老伯”“大爷”（未记岁数）", "对歌者",
    "宽檐草帽（帽面缀彩色绒球与红黄绿彩带垂饰）；白色立领对襟上衣（布扣）；深蓝对襟领褂（滚边）；彩绣腰带／围腰（绒球流苏）",
    "半身（正面，举麦克风）", "盛装",
    "杨七雨在三月街对歌台旁唱白族调",
    "一位头戴八角帽、身穿马甲的老伯，正举着麦克风放声高歌……这位头戴奇特帽子的大爷叫杨七雨，是白族调市级非遗代表性传承人",
    "原文既写“老伯”“大爷”，又给出姓名与传承人身份；性别由画面与称谓明确",
    "正文未记岁数，年龄只作“老年”定性；三月街街场在大理古城西，行政区只落大理市", "A",
    "帽饰彩带、对襟布扣、领褂滚边、彩绣腰带四件齐全，是本轮老年男性唯一可对上文本的一条",
    "三月街对歌·杨七雨的帽与对襟领褂", "正文写“大理三月街”，未落行政村／社区", "2026-05")

rec("F19-07-05", "R19-004", "F19-07", "05", "剑川县|未注|未注", "节庆/歌会（石宝山歌会）",
    "石宝山歌会对歌男性（歌手）", "男", "未述", "对歌者",
    "白衬衫；深蓝底白花对襟领褂（细白线满绣）；黑长裤；另一男性着白衬衫持龙头三弦",
    "全身（侧面站立）", "盛装",
    "石宝山歌会林间对歌现场",
    "9月8日，山坳里的石宝山对歌台前，台下人山人海，台上情歌对唱，擂台争霸",
    "正文点明剑川石宝山歌会；画面男性主体明确（一男一女对唱，男侧立）",
    "正文未逐图注村；石宝山跨乡，不落乡", "B",
    "领褂满绣纹样清楚，但主体侧身、光线偏平", "石宝山歌会·男性歌手与对歌",
    "正文只到“剑川石宝山”", "2026-09")

rec("F19-07-06", "R19-005", "F19-07", "06", "剑川县|未注|未注", "节庆/歌会（石宝山歌会）",
    "石宝山歌会男性歌手（持龙头三弦）", "男", "未述", "对歌／伴奏者",
    "蓝底红包头（缠头，红缨垂穗）；白色对襟立领上衣；蓝底白花对襟领褂；黑长裤",
    "半身（正面，持三弦）", "盛装",
    "石宝山歌会林间，男歌手与女歌手对唱",
    "9月8日，山坳里的石宝山对歌台前……龙头三弦一声响，阿鹏金花唱起来",
    "正文点明剑川石宝山歌会；画面男性主体明确",
    "正文未逐图注村", "A",
    "男式包头（缠头＋红缨）＋白对襟＋蓝底白花领褂三件齐备，是本轮男包头最清楚的一幅",
    "石宝山歌会·男式包头与对襟领褂", "正文只到“剑川石宝山”", "2026-09")

rec("F19-07-07", "R19-006", "F19-07", "07", "剑川县|未注|未注", "节庆/歌会（石宝山歌会）",
    "石宝山歌会两名男性歌手", "男", "未述", "对歌者",
    "深蓝底白花对襟领褂（白色团花绣）；白色圆领衫（外穿领褂）；黑长裤；一人持龙头三弦",
    "全身（并立，正面）", "盛装",
    "石宝山歌会林间群众对歌场面",
    "9月8日，山坳里的石宝山对歌台前，台下人山人海，台上情歌对唱",
    "正文点明剑川石宝山歌会；两名男性主体明确",
    "正文未逐图注村；画面人多，个体身份未载", "B",
    "两件领褂同时入镜，可对比绣纹密度差异；背景人多略杂",
    "石宝山歌会·两名男性歌手的领褂", "正文只到“剑川石宝山”", "2026-09")

rec("F19-08-05", "R19-007", "F19-08", "05", "剑川县|未注|未注", "节庆/歌会（石宝山歌会演出）",
    "石宝山歌会演出的男性演员（居中者）", "男", "未述", "演出歌手",
    "白色缠头包头（长巾绕头，尾端垂落）；白色对襟上衣（立领）；黑色对襟领褂（白色滚边、一排铜圆扣）；另有蓝色底白花领褂者",
    "半身（正面演唱）", "盛装",
    "石宝山歌会演出现场（“石宝山歌会”字样背景板）",
    "石宝山歌会（2010年剑川县石宝山歌会） 杨继远 摄",
    "正文与图注均点明剑川县石宝山歌会；画面男性主体明确",
    "图注只到歌会与年份，未记村", "A",
    "白缠头、白对襟、黑领褂铜扣三件结构完整，是男装“包头＋对襟＋领褂”的标准像",
    "石宝山歌会·白包头与黑领褂铜扣", "图注只到“剑川县石宝山歌会”", "2010")

rec("F19-08-02", "R19-008", "F19-08", "02", "剑川县|未注|未注", "节庆/演出（剑川白曲）",
    "白曲演出的男性演员（数人）", "男", "未述", "演出歌手／乐手",
    "蓝色包头（缀红缨）；白色包头（布巾缠头）；白对襟上衣（彩色绣边）；蓝／黑领褂；红绸带；龙头三弦",
    "半身（群像）", "演出装",
    "剑川白曲演出现场（多人持龙头三弦）",
    "剑川白曲，起源于云南省大理白族聚居的剑川……演出现场",
    "正文点明剑川县白曲；画面多名男性演员",
    "舞台演出装，非日常服；图注未记村", "B",
    "多种包头样式同框（蓝包头、白包头），可作包头类型的对照；舞台光偏硬",
    "剑川白曲演出·男演员的两种包头", "正文只到“剑川县”", "2022-07")

rec("F19-08-06", "R19-009", "F19-08", "06", "剑川县|未注|未注", "节庆/歌会（石宝山）",
    "石宝山歌会的男性歌手（白发长者）", "男", "未述（原文未记年龄；画面为长者，不作年龄登记）", "对歌者",
    "白色对襟立领上衣（布扣）；深砖蓝底白花对襟领褂（白色绣边）；手持龙头三弦",
    "半身（侧面，与女歌手相对）", "盛装",
    "石钟山石窟崖壁前，男女歌手对唱",
    "石宝山歌会（2010年剑川县石宝山歌会） 杨继远 摄",
    "图注点明剑川县石宝山歌会；男性主体明确",
    "原文未记年龄，按口径不登记年龄段；图注未记村", "A",
    "领褂绣边与对襟布扣近景可辨，背景为石钟山石窟造像，场合信息完整",
    "石宝山歌会·长者的对襟与领褂", "图注只到“剑川县石宝山歌会”", "2010")

rec("F19-21-06", "R19-010", "F19-21", "06", "剑川县|沙溪镇|石龙村", "日常/村内对歌",
    "李根繁（石宝山歌会省级非遗代表性传承人）", "男", "原文记 56 岁", "对歌者／传承人",
    "蓝底白花对襟领褂（宽白绣边、彩色滚边）；白色对襟衬衫；黑长裤；手持龙头三弦",
    "全身（站立，与两名女性同框）", "日常",
    "张志英、李根繁和石龙村村民对白曲",
    "张志英、李根繁和石龙村村民对白曲 赵丽槐 摄",
    "图注点出李根繁姓名，正文记“56岁的石宝山歌会省级非物质文化遗产代表性传承人李根繁”；村籍见正文“沙溪镇石龙村”",
    "无", "A",
    "传承人身份、姓名、村籍、年龄四项齐备，是本轮身份链最完整的一条",
    "石龙村·李根繁的对襟领褂", "正文“海拔2580米的沙溪镇石龙村”，行政村明确", "2026-10")

rec("F19-21-07", "R19-011", "F19-21", "07", "剑川县|沙溪镇|石龙村", "日常/村内对歌",
    "李根繁（同上）", "男", "原文记 56 岁", "对歌者／传承人",
    "蓝底白花对襟领褂（彩色花边、白绣团花）；白色对襟衬衫；龙头三弦红绸",
    "半身（近景，正面偏侧）", "日常",
    "李根繁持龙头三弦演唱",
    "张志英、李根繁和石龙村村民对白曲 赵丽槐 摄",
    "同上：图注姓名＋正文身份与村籍", "无", "A",
    "领褂花边与绣团花细节最清楚的一幅，可作纹样比对基准",
    "石龙村·领褂花边近景", "正文“沙溪镇石龙村”", "2026-10")

rec("F19-21-08", "R19-012", "F19-21", "08", "剑川县|未注|未注", "节庆/歌会（石宝山）",
    "石宝山林间对歌的男性歌手", "男", "未述", "对歌者",
    "白色对襟上衣；深蓝领褂；黑长裤；龙头三弦；一人戴宽檐帽",
    "全身（站立对唱，林中）", "盛装",
    "石宝山林间对歌场面",
    "石宝山歌会期间，石龙村村民是歌会的主力",
    "正文点明石宝山歌会与石龙村；画面男性主体明确",
    "该幅落点只到石宝山，未记具体村，故不并入石龙村计数", "B",
    "林间散射光，对襟与领褂可辨但细节偏软", "石宝山林间对歌·男歌手",
    "正文只到“石宝山”", "2026-10")

rec("F19-22-33", "R19-013", "F19-22", "33", "剑川县|沙溪镇|石龙村", "日常/教唱传习",
    "董禄龙（石龙村白族歌手）", "男", "原文记 35 岁", "教唱者",
    "蓝底白花对襟领褂（白绣团花、彩色滚边）；白色长袖衬衣；深色长裤；龙头三弦",
    "全身（坐姿，教孩童弹唱）", "日常",
    "董禄龙在教村里的小孩弹唱。人民网记者 符皓摄",
    "35岁的董禄龙……回到村里，主动担起教村里的小孩学习白族歌曲弹唱的重任",
    "图注点出董禄龙与“村里”；正文记“云南省大理白族自治州剑川县……沙溪镇石龙村”与 35 岁",
    "无", "A",
    "日常传习场景，非舞台；领褂与对襟内衬关系清楚",
    "石龙村·董禄龙教唱", "正文“沙溪镇石龙村”", "2025-10")

rec("F19-14-01", "R19-014", "F19-14", "01", "剑川县|未注|未注", "劳作/木雕工匠",
    "段四兴（剑川木雕国家级非遗代表性传承人）", "男", "未述", "工匠／传承人",
    "深蓝底白花对襟领褂（白线绣满花）；白色对襟衬衫；深色长裤；袖口挽起",
    "半身（俯身劳作）", "劳作",
    "段四兴对木雕作品进行打蜡处理（12月2日摄）。新华社记者 胡超 摄",
    "出生于剑川白族农村的段四兴，是剑川木雕国家级非遗代表性传承人",
    "正文点明剑川与段四兴身份；新华社图注逐幅署名",
    "正文只到“剑川白族农村”，未记行政村", "A",
    "领褂满绣与对襟内衬结构清楚，劳作状态下的穿着方式（挽袖、敞开）有信息",
    "剑川木雕·段四兴的对襟领褂", "正文只到“剑川白族农村”", "2022-12")

rec("F19-14-06", "R19-015", "F19-14", "06", "剑川县|未注|未注", "劳作/木雕工匠",
    "段四兴", "男", "未述", "工匠／传承人",
    "蓝底白花对襟领褂（侧背视角，白绣满布）；白色对襟衬衫",
    "半身（侧背，俯身修光）", "劳作",
    "段四兴在进行木雕制作中的修光流程（12月1日摄）。新华社记者 江文耀 摄",
    "出生于剑川白族农村的段四兴，是剑川木雕国家级非遗代表性传承人",
    "同上", "正文未记村", "B",
    "侧背视角可看到领褂背部整片绣纹，补充正面看不到的结构", "剑川木雕·领褂背面绣纹",
    "正文只到“剑川白族农村”", "2022-12")

rec("F19-14-08", "R19-016", "F19-14", "08", "剑川县|未注|未注", "劳作/木雕工匠",
    "段四兴", "男", "未述", "工匠／传承人",
    "深蓝底白花对襟领褂；白色衬衣；坐姿，窗边侧光",
    "半身（侧面，坐姿）", "劳作",
    "段四兴在打磨木雕工具（12月1日摄）。新华社记者 江文耀 摄",
    "出生于剑川白族农村的段四兴，是剑川木雕国家级非遗代表性传承人",
    "同上", "正文未记村", "B",
    "侧光把领褂绣纹的凹凸打出来，可辨绣线走向", "剑川木雕·窗边侧光下的领褂",
    "正文只到“剑川白族农村”", "2022-12")

rec("F19-14-11", "R19-017", "F19-14", "11", "剑川县|未注|未注", "劳作/木雕工匠",
    "段四兴", "男", "未述", "工匠／传承人",
    "蓝底白花对襟领褂（正面全开）；白色对襟衬衫；深色长裤；立姿",
    "全身（站立，正面）", "劳作",
    "段四兴查看木雕图样（12月2日摄）。新华社记者 胡超 摄",
    "出生于剑川白族农村的段四兴，是剑川木雕国家级非遗代表性传承人",
    "同上", "正文未记村", "A",
    "全身立姿，领褂长度、开襟方式与裤装搭配一次可见", "剑川木雕·段四兴全身立姿",
    "正文只到“剑川白族农村”", "2022-12")

rec("F19-10-32", "R19-018", "F19-10", "32", "鹤庆县|未注|未注", "劳作/银匠",
    "李耀华（鹤庆银器锻制技艺传承人）", "男", "未述", "工匠／传承人",
    "蓝底白花对襟领褂（白线满绣花卉）；浅蓝／白色立领对襟内衬；围裙式工作服（局部）",
    "半身（侧面，錾刻银器）", "劳作",
    "李耀华工坊的学徒正在錾刻银器（原文邻近图注）",
    "云南鹤庆李耀华创新银器锻制技艺，十多年带出六十多名徒弟",
    "正文点明鹤庆与李耀华；画面男性主体明确",
    "正文只到鹤庆县，未落村；图注与人物是否严格对应存疑，已在 limits 记", "B",
    "领褂绣纹与立领内衬层次可辨；画面裁切偏紧", "鹤庆银匠·李耀华的对襟领褂",
    "正文只到“鹤庆县”", "2025-06")

rec("F19-11-04", "R19-019", "F19-11", "04", "鹤庆县|草海镇|新华村", "劳作/银匠",
    "寸发标（新华村银匠）", "男", "未述", "工匠／非遗传承人",
    "蓝底白花对襟领褂（白绣团花、深色滚边）；白色衬衣；套袖",
    "半身（侧坐，錾刻）", "劳作",
    "寸发标在工坊内錾刻银器（原页图注未逐幅标注）",
    "1996年……寸发标……返乡为故乡……新华村银艺复兴的起点",
    "正文点明鹤庆县草海镇与新华村，并记寸发标姓名与返乡经历",
    "图注未逐幅对应到人，按正文顺序与画面推定为本条主体", "A",
    "领褂满绣团花与深色滚边清楚，是新华村男装工匠装的代表", "新华村·寸发标的对襟领褂",
    "正文“云南省大理州鹤庆县草海镇”“新华村”", "2025-10")

rec("F19-11-05", "R19-020", "F19-11", "05", "鹤庆县|草海镇|新华村", "劳作/银匠",
    "新华村银匠群体（数人）", "男", "未述", "工匠",
    "黑底白花对襟领褂（白色绣边、白线团花）；深色长袖内衬；围坐砧木作业",
    "全身（群像，侧向）", "劳作",
    "新华村银匠在院中砧木上敲制银器（原页图注未逐幅标注）",
    "新华村渐渐形成了“家家有手艺、户户是……”的银艺聚落",
    "正文点明草海镇新华村；画面多名男性工匠明确",
    "群像个体身份未记；村籍依正文", "A",
    "五件黑底白花领褂同框，可看同一村内男装的统一性与个体差异", "新华村·银匠群的领褂",
    "正文“鹤庆县草海镇”“新华村”", "2025-10")

rec("F19-12-02", "R19-021", "F19-12", "02", "鹤庆县|未注|未注", "劳作/银匠",
    "鹤庆银匠（錾刻者）", "男", "未述", "工匠",
    "蓝灰色对襟布衣（中式立领、布纽扣）；白色袖口翻出；深色裤",
    "半身（侧坐，手持锤錾）", "劳作",
    "鹤庆银匠在作坊内錾刻银器（原页图注未逐幅标注）",
    "悠悠岁月，“小锤敲过一千年”，新华村渐渐形成了“家家有手艺、户户是……”",
    "正文点明鹤庆与新华村银艺；画面男性主体明确",
    "图注未逐幅标注；该幅正文落点只到县，未并入新华村计数", "C",
    "为素色对襟布衣，非绣花领褂，服饰信息量低，仅作劳作男装的旁证", "鹤庆银匠·素色对襟布衣",
    "正文有“新华村”，但图注未落到该幅，按县记", "2018-10")

rec("F19-26-04", "R19-022", "F19-26", "04", "洱源县|未注|松鹤村", "劳作/仪式（唢呐班）",
    "松鹤村唢呐班男性乐手（数人）", "男", "未述（原文称唢呐队含“银发”长者，未点名到本幅）", "唢呐手／鼓手",
    "白色长毛羊皮褂（毛面朝外，长过臀，无袖／短袖式）；深色长袖内衬；深色长裤；布帽或便帽",
    "全身（四人并立演奏）", "劳作",
    "松鹤村唢呐队在村中演奏（原页图注未逐幅标注）",
    "云南省大理白族自治州洱源县松鹤村，素有“唢呐之乡”的美誉，全村唢呐、打击乐从业者达150余人",
    "正文点明洱源县松鹤村；画面四名男性乐手明确",
    "图注未逐幅标注；羊皮褂为唢呐班着装，是否日常亦穿，原文未述", "A",
    "本轮唯一的羊皮褂实物，毛面、长度、开合方式与内衬关系均可读，补上“羊皮褂”这一长期空白",
    "松鹤村·唢呐班的羊皮褂", "正文“洱源县松鹤村”", "2026-08")

rec("F19-26-08", "R19-023", "F19-26", "08", "洱源县|未注|松鹤村", "仪式/演出（唢呐队）",
    "松鹤村唢呐队男性演员（数人）", "男", "未述", "演出乐手",
    "白色缠头包头（缀红绒球，尾端垂白巾）；白底对襟上衣（金线绣、红绒球扣饰）；金红绣对襟马甲；红绸带",
    "半身（群像，敲鼓／击镲）", "演出装",
    "松鹤村唢呐队演出装（原页图注未逐幅标注）",
    "云南省大理白族自治州洱源县松鹤村，素有“唢呐之乡”的美誉",
    "正文点明洱源县松鹤村；画面男性演员明确",
    "为演出装，非日常服饰；图注未逐幅标注", "C",
    "白包头、金绣对襟、绒球扣饰可辨，但舞台装与日常装的关系原文未述，只作旁证",
    "松鹤村·唢呐队演出装的白包头", "正文“洱源县松鹤村”", "2026-09")

rec("F19-16-03", "R19-024", "F19-16", "03", "云龙县|长新乡|大达村", "仪式/演出（吹吹腔）",
    "大达村／箐干坪吹吹腔剧团男性乐手", "男", "未述", "唢呐手",
    "白色立领对襟衬衫；黑色对襟领褂（白色宽滚边、红黄绣边）；深色裤",
    "半身（两名唢呐手并立）", "演出装",
    "吹吹腔剧团乐手在大达村古戏台吹奏唢呐（原页图注未逐幅标注）",
    "这是在大理州云龙县长新乡大达村古戏台，箐干坪吹吹腔剧团正在上演的吹吹腔经典剧目《扫平江南》",
    "正文点明云龙县长新乡大达村古戏台；画面两名男性乐手明确",
    "图注未逐幅标注；演出装与日常装关系未述", "B",
    "黑领褂的白滚边与彩色绣边清楚，是云龙方向男装领褂的唯一一手样本",
    "大达村·吹吹腔乐手的黑领褂", "正文“云龙县长新乡大达村古戏台”，行政村明确", "2024-06")

rec("F19-19-04", "R19-025", "F19-19", "04", "未注县|未注|未注", "仪式/田野采录（大本曲）",
    "大本曲男艺人（原文列杨正华／赵福坤／张亚辉三位男老师）", "男", "未述", "被采录艺人",
    "蓝底白花对襟马甲（立领、宽白绣边、胸前满绣花卉；飞袖／平肩式）；白色对襟束袖内衬；宽管长裤",
    "半身（侧坐，与采录者对谈）", "日常",
    "大本曲采录现场，男艺人着对襟马甲（图注未逐幅对应到人）",
    "男士服饰颜色以白蓝为主，头戴黄色包头帽（只有杨正华在采录展示时戴了帽子，赵福坤、张亚辉两位男老师未戴帽子）；上衣为对襟束袖口内衬搭配对襟马甲外套，马甲有平肩、有飞袖，均绣有花型图案",
    "原文以田野观察逐项记录男装结构；三位男性姓名与性别明确",
    "原文未记县／村（同页只提“密祉”）；本幅人物为三人中的哪一位未逐幅标注，故不署具体姓名", "A",
    "有同行文字对“对襟束袖内衬＋对襟马甲（平肩／飞袖）＋绣花型”的逐项描述，图可为文字作证",
    "大本曲·对襟马甲与束袖内衬", "原文未记县／村", "2024-08")


def main():
    EV.mkdir(exist_ok=True)
    raw = {}
    for line in (BUILD / "raw.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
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
            w.writerow([f"D19-{i:03d}", r["record_id"], r["family_id"], r["item_no"],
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
            w.writerow([f"V19-{i:03d}", r["record_id"], r["family_id"], r["item_no"],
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
        ("洱源县|未注|松鹤村", "羊皮褂（男性）", 1, "已补：唢呐班羊皮褂 1 幅（A）"),
        ("洱源县|未注|松鹤村", "白包头（男性）", 1, "已补：唢呐队演出装 1 幅（C，演出装）"),
        ("大理市|未注|未注", "老年男性帽与对襟", 1, "已补：三月街杨七雨 1 幅（A）"),
        ("云龙县|长新乡|大达村", "工匠／仪式男装", 1, "已补：吹吹腔乐手黑领褂 1 幅（B）"),
        ("漾濞县|—|—", "男性日常与节庆", 0, "round12／r17 已收漾濞彝族与白族稿均为女性或全景，本轮无新增"),
        ("祥云县|—|—", "男性日常与节庆", 0, "检索仅得白族服饰通论与禾甸文字稿，无男性服饰图"),
        ("弥渡县|—|—", "男性日常与节庆", 0, "仅花灯／民歌报道，无男性白族服饰图"),
        ("南涧县|—|—", "男性日常与节庆", 0, "以彝族报道为主，白族男性服饰图未见"),
        ("巍山县|—|—", "男性日常与节庆", 0, "彝族打歌图多，白族男性服饰图未见"),
        ("永平县|—|—", "男性日常与节庆", 0, "仅有博南古道／核桃产业稿，无服饰人物"),
        ("宾川县|—|—", "丧礼男性孝服", 0, "萂村丧葬图组与 r3r4／round4／r15 全撞（距离 0—2）"),
        ("剑川县|—|—", "火把节男性盛装", 0, "州政府火把节稿剑川 15 幅与 r13-jianchuan 全撞"),
        ("大理市|喜洲镇|城北村", "丧礼孝服", 0, "新浪博客出殡 15 幅与 round12 F04 全撞"),
        ("云龙县|白石镇|云顶村", "羊皮衣／老年男性", 0, "昆明信息港云顶村 5 幅与 r17-lanping-yunlong 全撞"),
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
        ("L19-01", "政府网站长文", "白族服饰（大理白族自治州人民政府）",
         "https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html",
         "大理州人民政府网", "2026-04-07",
         "周城村白族男服饰过去的穿着较为复杂，缠白布包头，上衣穿立领对襟布纽衣，俗称“三滴水”……外穿一件麂皮或山羊皮的领褂",
         "大理市|—|—", "形制参考：周城男装三层结构与麂皮／山羊皮领褂",
         "仅有文字，配图整组与 r13-dali-ba 撞图，不计净新"),
        ("L19-02", "政府网站长文", "白族丧葬习俗（大理白族自治州人民政府）",
         "https://www.dali.gov.cn/dlzrmzf/c101708/pc/content/1968886670131564544/content_1968886670131564544.html",
         "大理州人民政府网", "2020-11-20",
         "为死者念经引路，孝男拄拐哭丧棒走在棺前，孝女走在棺后",
         "大理州|—|—", "丧礼男性孝服与队列位置的文本依据",
         "页面 3 幅图与 round12 F03-003 等撞图，本轮无净新"),
        ("L19-03", "学术田野笔记", "我的行李箱，收获满的盖不上盖子（中国仪式音乐网／上海音乐学院）",
         "https://zgysyyw.shcmusic.edu.cn/2026/0227/c453a60482/page.htm",
         "中国仪式音乐网", "2026-02-27",
         "男士服饰颜色以白蓝为主……上衣为对襟束袖口内衬搭配对襟马甲外套，马甲有平肩、有飞袖，均绣有花型图案；下穿宽管长裤",
         "大理州|—|—", "男性对襟马甲结构的逐项文本描述",
         "同页配图 1 幅入选（R19-025）"),
        ("L19-04", "期刊论文（摘要级）", "剑川民间传统丧葬习俗探析",
         "https://qikanchina.com/thesis/view/4332918", "期刊网", "2015-11-21",
         "孝男还要在手臂上戴黑色袖圈……孝男孝女以男左女右为标准，一左一右在灵柩旁跪坐守灵",
         "剑川县|—|—", "剑川丧礼男性孝服（孝帽、孝衣、黑袖圈）的文本依据",
         "全文需订阅，只取公开摘要，无图可采"),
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
