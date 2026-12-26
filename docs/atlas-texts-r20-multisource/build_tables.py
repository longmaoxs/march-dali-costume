#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 多源同源核验：生成 numeric-inventory / provenance / same-source / independent-count / single-source。

数据来源（只读，同机兄弟 worktree）：
  jinhua-lane-academic/docs/atlas-texts-r20-dimensions/{dimensions,fabric-yards}.csv
  jinhua-lane-academic/docs/atlas-texts-r20-dimensions-v2/*.csv
  jinhua-lane-academic/docs/atlas-texts-r20-measures-field/*.csv
本脚本不改动上游文件；上游 CSV 的每条数值在 numeric-inventory.csv 里保持原 id，另加谱系字段。

用法：
  python3 build_tables.py [--src-root /path/to/march-dali-costume]
  python3 build_tables.py --check        # 只跑断言，不写文件
"""

import argparse
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SRC_ROOT = "/Users/louis/orca/workspaces/march-dali-costume"

# ---------------------------------------------------------------- 谱系：源登记
# family  = 文本族 id；同一文本族 = 同一原始文献（或逐字/改写派生），互证无效
# role    = 祖本 / 逐字转录 / 编辑改写 / 部分逐字 / 同题异文 / 独立 / 独立（二手汇编）
# proof   = 判同源的证据（逐字重合句、失字、页面自注来源等）
# grade   = A 政府·学术·博物馆 / B 地方媒体·论文转载 / C 自媒体·二手
SRC = {
    # —— 甸南新娘装文本族 FAM-DN（祖本=陈萍 2014，大理州博物馆）
    "DN-ROOT": dict(
        label="陈萍《鹤庆甸南白族新娘服赏析》", author="陈萍（大理州博物馆）",
        org="大理州博物馆", year="2014-11", family="FAM-DN", role="祖本", upstream="",
        url="https://blog.sina.com.cn/s/blog_130cf963d0102v8zd.html", grade="B",
        proof="新浪博客『大理阿成』2014-11-13 全文转载；豆丁网 2014-05-16 同名文档（id=812845584）同文，故最迟 2014 年成文",
    ),
    "DN-DOCIN": dict(
        label="《鹤庆甸南白族新娘装赏析》（豆丁 2014-05-16）", author="陈萍",
        org="大理州博物馆", year="2014-05", family="FAM-DN", role="祖本（同名文档版）", upstream="DN-ROOT",
        url="https://www.docin.com/touch_new/preview_new.do?html=1&id=812845584", grade="C",
        proof="与新浪版同文；保留『帽檐直径为30厘米…60道褶…72厘米…96厘米』同一句序，是本族现存最早的时间戳",
    ),
    "S02": dict(
        label="白族服饰（大理白族自治州人民政府）", author="大理州政府网站编辑",
        org="大理白族自治州人民政府", year="2026-04-07", family="FAM-DN", role="逐字转录（有脱字）", upstream="DN-ROOT",
        url="https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html",
        grade="A",
        proof="『围腰长而大…全长72厘米，上口宽72厘米，下口宽96厘米，左右两侧各镶宽l4厘米直条绿色丝绸边』『使长衣的袖口处露出2－3厘米』『足有35厘米』与陈萍逐字同（含 l4/l5 全角错字）；『细丝即用较细的银丝（直径厘米）』处缺 0.1，陈萍作『直径0.1厘米』→ 转录脱字",
    ),
    "T10": dict(label="白族服饰（州政府页，v2 表引）", author="同 S02", org="大理白族自治州人民政府",
                year="2026-04-07", family="FAM-DN", role="逐字转录（S02 别名）", upstream="S02",
                url="https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html",
                grade="A", proof="与 S02 同一 URL，dimensions-v2 另给一 id"),
    "N04": dict(label="白族服饰（州政府页，measures 表引）", author="同 S02", org="大理白族自治州人民政府",
                year="2026-04-07", family="FAM-DN", role="逐字转录（S02 别名）", upstream="S02",
                url="https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html",
                grade="A", proof="与 S02 同一 URL"),
    "MZYK": dict(
        label="白族服饰（中国民族文化资源库，注明『来源：大理白族自治州人民政府网』）", author="—",
        org="中国民族文化资源库", year="—", family="FAM-DN", role="转录（保留 0.1）", upstream="S02",
        url="http://www.mzzyk.com/mzwhzyk/674771/682290/682292/810194/index.html", grade="C",
        proof="页首自注『来源：大理白族自治州人民政府网』；同段作『细丝就是用较细的银丝(直径0.1厘米)』——证明州政府页的『（直径厘米）』是脱字，不是原文",
    ),
    "DLTRAVEL": dict(
        label="大理白族服饰（大理旅游网）", author="—", org="大理旅游集团", year="2019-12-19",
        family="FAM-DN", role="逐字转录", upstream="DN-ROOT",
        url="https://www.dalitravel.cn/content/read/353.html", grade="C",
        proof="『长衣袖比衫衣袖短l5厘米…一道4厘米宽的花边，然后是五道0．6厘米宽的花边，在是一道l.5厘米宽的花边』与陈萍逐字同（含『在是』错字）",
    ),
    "S03": dict(
        label="甸南白族新娘装及其特点（鹤庆县人民政府）", author="鹤庆县政府网站编辑",
        org="鹤庆县人民政府", year="2020-08-28", family="FAM-DN", role="编辑改写", upstream="DN-ROOT",
        url="https://www.heqing.gov.cn/hqxrmzf/c102552/pc/content/1982704327012225024/content_1982704327012225024.html",
        grade="A",
        proof="句式与祖本同（『围腰长且大』『肩窝特别大，足有』『帽口下另有一条士林兰布衬子』），但把 14→16、35→33（肩窝）、3→3.5（把手宽）、4→3、0.6→0.4、1.5→1、8－10→10、2－3→2 八处数值改过；同段仍保留 60 道褶与 7 厘米葵花",
    ),
    "T21": dict(label="甸南白族新娘装及其特点（v2 表引）", author="同 S03", org="鹤庆县人民政府",
                year="2020-08-28", family="FAM-DN", role="编辑改写（S03 别名）", upstream="S03",
                url="https://www.heqing.gov.cn/hqxrmzf/c102552/pc/content/1982704327012225024/content_1982704327012225024.html",
                grade="A", proof="与 S03 同一 URL"),
    "N05": dict(label="甸南白族新娘装及其特点（measures 表引）", author="同 S03", org="鹤庆县人民政府",
                year="2020-08-28", family="FAM-DN", role="编辑改写（S03 别名）", upstream="S03",
                url="https://www.heqing.gov.cn/hqxrmzf/c102552/pc/content/1982704327012225024/content_1982704327012225024.html",
                grade="A", proof="与 S03 同一 URL"),
    "DN-LUO": dict(
        label="【艺术大理】雍容大气的鹤庆甸南白族服饰（文旅头条／网易转载）", author="罗曼玉（文旅头条记者，杨文焕口述）",
        org="文旅头条", year="2022-05-28", family="FAM-DN", role="部分逐字＋取县页数值", upstream="DN-ROOT + S03",
        url="http://m.wenlvnews.com/p/680156.html", grade="B",
        proof="帽段『分为平顶和帽口两层连体，上层扁平，下层有60道褶，上下两层中间用篾环作衬，帽口边用两道黑辫子镶嵌』与陈萍逐字同（篾/蔑仅字形差）；肩窝 33、绦须 10、露出 2、花边『11道』均随鹤庆县页而非祖本 → 剪贴两版，不是独立调查",
    ),
    "DN-ZHIHU": dict(
        label="『白族服饰精品展』对话策展人（下）精妙细节", author="云南省博物馆展览办 段羽（访谈）",
        org="知乎专栏", year="—", family="FAM-DN", role="待核（同族嫌疑）", upstream="DN-ROOT?",
        url="https://zhuanlan.zhihu.com/p/157866268", grade="C",
        proof="本次复核时该链接被平台合规策略阻断，未能读全文；其帽花 7 厘米、四层结构与陈萍 2014 同数，暂不计为独立源（见 independent-count IC19 备注）",
    ),
    # —— 鹤庆服饰散文／象征数字
    "S08": dict(
        label="朴实大方，实用天成，美仑美奂的鹤庆白族服饰（中财论坛原创）", author="wwmi06（论坛用户）",
        org="中财论坛·春夜听雨", year="2004-10-20", family="FAM-HQ-ESSAY", role="独立（同题异文）", upstream="",
        url="http://bbs.zhongcai.com/forum.php?mod=viewthread&tid=33346", grade="C",
        proof="首页标『[原创]』并附作者授权声明；第一人称散文，与 S07 的百科体不同；但『1尺2寸＝12个月』『二十四丈＝24节气』属象征公式",
    ),
    "T08": dict(label="朴实大方…（v2 表引）", author="同 S08", org="中财论坛", year="2004-10-20",
                family="FAM-HQ-ESSAY", role="独立（S08 别名）", upstream="S08",
                url="http://bbs.zhongcai.com/forum.php?mod=viewthread&tid=33346", grade="C", proof="与 S08 同一 URL"),
    "S07": dict(
        label="白族服饰（中国文物网综合编辑）", author="中国文物网编辑部（综合编辑，无署名）",
        org="中国文物网", year="2011-01-14", family="FAM-HQ-WIKI", role="独立（同题异文）", upstream="",
        url="http://www.wenwuchina.com/a/183/80104.html", grade="B",
        proof="百科体通史稿，逐段引用《云南志》《西洱河风土记》等；与 S08 无引用关系、措辞不同，但同样把甸北数写成象征（『3丈6尺…一年360天』『2丈4尺…24个节令』）",
    ),
    "T11": dict(label="白族服饰（文物网，v2 表引）", author="同 S07", org="中国文物网", year="2011-01-14",
                family="FAM-HQ-WIKI", role="独立（S07 别名）", upstream="S07",
                url="http://www.wenwuchina.com/a/183/80104.html", grade="C", proof="与 S07 同一 URL"),
    # —— 其他独立源
    "S10": dict(label="大理地区白族女性服饰的类型（学术论文 PDF 转载）", author="—", org="—", year="2006-11-01",
                family="FAM-S10", role="独立", upstream="",
                url="http://www.shturl.cc/cbde68449401298f323ac24ebeda68c2", grade="B",
                proof="分型论文，逐型给形制描述；通篇几乎无厘米数（仅六七尺/四尺见方等尺制区间）"),
    "T09": dict(label="大理地区白族女性服饰的类型（v2 表引）", author="—", org="—", year="2006-11-01",
                family="FAM-S10", role="独立（S10 别名）", upstream="S10",
                url="http://www.shturl.cc/cbde68449401298f323ac24ebeda68c2", grade="B", proof="与 S10 同一 URL"),
    "S11": dict(label="白族女装分类（丽人服装网，含 4 件藏品著录）", author="—", org="丽人服装网（转载博物馆藏品卡）",
                year="2016-04-12", family="FAM-S11", role="独立（二手转载）", upstream="",
                url="http://m.ef43.com.cn/data/2016-04-12/220254.html", grade="C",
                proof="藏品卡体例（征集地＋年代＋部位厘米），未注馆藏单位；页面无引用陈萍痕迹，数值体系（喜洲 111/50/31/92、下关 95.5/149、沙坪 108/61.5/61/74/95/22）自成一套",
    ),
    "N06": dict(label="白族女装有哪些？白族女装分类（measures 表引）", author="—", org="丽人服装网", year="2016-04-12",
                family="FAM-S11", role="独立（S11 别名）", upstream="S11",
                url="http://m.ef43.com.cn/data/2016-04-12/220254.html", grade="C", proof="与 S11 同一 URL"),
    "S12": dict(label="白族刺绣：针脚里的花样生活", author="—", org="云南民族文化音像出版社", year="2019-03-25",
                family="FAM-S12", role="独立", upstream="",
                url="http://www.ynmzyx.cn/zh-hans/content/483", grade="B", proof="刺绣专题，挎包与裹背绣球为独有数据"),
    "S15": dict(label="桑植白族服饰", author="—", org="桑植文博馆", year="2021-04-08", family="FAM-S15",
                role="独立（异地白族）", upstream="", url="http://0744fyg.com/feiyidongtai/20210408/1007.html",
                grade="B", proof="湖南桑植，非大理；仅作对照"),
    "S23": dict(label="银艺新语——白族新华银器的造型艺术分析", author="—", org="—", year="2016-01-04",
                family="FAM-S23", role="独立", upstream="",
                url="https://www.docin.com/touch_new/preview_new.do?id=1415058282", grade="B",
                proof="新华村银器专论；扭丝手镯重量为匠作口径，与甸南三须无关"),
    "S24": dict(label="剑川白族传统少女服赏析（李珍明，大理州博物馆）", author="李珍明", org="大理州博物馆·《大理学院学报》增刊",
                year="2005-06", family="FAM-S24", role="独立", upstream="",
                url="https://m.doc88.com/p-9955966702865.html", grade="A", proof="剑川专题论文，但通篇无一处尺寸"),
    "S25": dict(label="《滇之锦绣 云南特有少数民族服饰考析》书介（白族部分）", author="—", org="搜狐转载（书介）",
                year="2026-04-14", family="FAM-S25", role="独立（当代标准标本）", upstream="",
                url="https://www.sohu.com/a/1009172116_121106842", grade="B",
                proof="按国家标准整理的当代标本；头帕 20×50 cm 为唯一该类数值；同页另有 160/84A 领褂规格表（衣长65 领宽16 胸围96 下摆100），属现代号型，不是民族志实测"),
    "S26": dict(label="调研基础资料（鹤庆白族服饰问答）", author="—", org="文庫网（学生调研汇编）", year="2026-03-10",
                family="FAM-S26", role="独立（二手汇编）", upstream="", url="https://www.wenkub.com/doc-113235509.html",
                grade="C", proof="问答体汇编；帽檐 45/46/48 三个数未与号型对应，本库不采用其对应关系"),
    "S29": dict(label="白族妇女头饰（新浪博客）", author="—", org="新浪博客", year="2011-07-03", family="FAM-S29",
                role="独立", upstream="", url="http://blog.sina.com.cn/s/blog_5fa200e60100w14q.html", grade="C",
                proof="个人博客，仅两条约数"),
    "S04": dict(label="中国美术馆藏背扇精品展（作品欣赏）", author="—", org="中国美术馆", year="2024-08-17",
                family="FAM-S04", role="独立（馆藏著录）", upstream="",
                url="https://www.namoc.cn/namoc/xinwen/202408/2ab9caed79404312bfe4c2b929ecea51.shtml", grade="A",
                proof="馆方展讯，标民国、李惠贞捐赠；未说明 192 厘米是否含背带展开"),
    "S05": dict(label="背扇底样（藏品页）", author="杨慧英（作）", org="云南民族博物馆", year="—", family="FAM-S05",
                role="独立（馆藏著录）", upstream="", url="https://ynnmuseum.com/detail/4756.html", grade="A",
                proof="纸质刺绣底样 53×36，与背扇成品不同物"),
    "S06": dict(label="白族绣花人物贴花钉泡背被（大学数字博物馆著录，二手）", author="—", org="中央民族大学民族博物馆（经豆丁转载）",
                year="—", family="FAM-S06", role="独立（二手转载）", upstream="",
                url="https://www.docin.com/touch_new/preview_new.do?id=1826492367", grade="B",
                proof="『幅宽46／通高66』著录体例；未见馆方原始页"),
    # 度量衡
    "T01": dict(label="云南省志·经济志·计量（上海图书馆元数据页转出）", author="云南省志", org="云南省地方志",
                year="—", family="FAM-UNITS-YN", role="独立", upstream="",
                url="https://www.istis.sh.cn/metadata?s=q=subject:%E9%93%82%E7%94%B5%E9%98%BB%E6%B8%A9%E5%BA%A6%E8%AE%A1",
                grade="A", proof="省志原文；大理何时划一无载"),
    "T03": dict(label="大理白族民居建筑的结构与构造浅析", author="—", org="—", year="—", family="FAM-UNITS-DL",
                role="独立", upstream="", url="https://www.docin.com/touch_new/preview_new.do?id=1244445254",
                grade="B", proof="同句并存 32 与 37.6 两尺长，作者未说适用对象"),
    "T04": dict(label="Reconstructing planar dimensions…Long Family Ancestral Hall", author="—",
                org="Journal of Asian Architecture and Building Engineering", year="2026", family="FAM-UNITS-EN1",
                role="独立（转引）", upstream="",
                url="https://www.tandfonline.com/doi/full/10.1080/13467581.2026.2754709", grade="C",
                proof="转引 Bin 的 266–376 mm 区间，未见原始测量表"),
    "T05": dict(label="Study on the architectural design techniques of Yunnan Nalou Tusi Yamen", author="—",
                org="JAABE", year="2026", family="FAM-UNITS-EN2", role="独立", upstream="",
                url="https://www.tandfonline.com/doi/full/10.1080/13467581.2026.2678039", grade="A",
                proof="滇南样本 345.65 mm，说明云南营造尺不唯一"),
    "T06": dict(label="宾慧中｜滇西北剑川匠系世传营造口诀研究", author="宾慧中", org="规划问道转载", year="—",
                family="FAM-UNITS-JC", role="独立", upstream="",
                url="https://weixin.caupdcloud.com/archives/106466", grade="A", proof="证明剑川以尺施工，未给厘米值"),
    "T07": dict(label="汉族民俗（巍山彝族回族自治县人民政府）", author="—", org="巍山县人民政府", year="—",
                family="FAM-UNITS-WS", role="独立", upstream="",
                url="https://www.dlweishan.gov.cn/wsxrmzf/c103400/pc/content/1983765336422453248/content_1983765336422453248.html",
                grade="B", proof="记汉族用尺（1 尺杆＝1 市尺），非白族"),
    "T22": dict(label="『一地多尺』现象和用尺习俗（李浈、刘军瑞）", author="李浈、刘军瑞", org="澎湃转载",
                year="—", family="FAM-UNITS-METHOD", role="独立", upstream="",
                url="https://m.thepaper.cn/newsDetail_forward_17816207", grade="A", proof="给出量匠人尺的通行方法；云南样本未列"),
    "T24": dict(label="为什么腰围要按尺算？——度量衡（澎湃转载）", author="—", org="澎湃转载通俗考据",
                year="—", family="FAM-UNITS-CAIYI", role="独立", upstream="",
                url="https://m.sohu.com/a/408361999_120554400/", grade="C",
                proof="裁衣尺 35.5、量地尺 34.3，未引原书页码"),
    "T25": dict(label="《权度法》条文（经学术论文转引）", author="—", org="—", year="1915", family="FAM-UNITS-QD",
                role="独立（法条转引）", upstream="",
                url="https://m.book118.com/html/2014/1216/10678472.shtm", grade="B",
                proof="1 营造尺＝32 厘米的法源"),
    "T02": dict(label="民初北京政府划一度量衡的制度建设与实践（《近代史学刊》第19辑）", author="—",
                org="《近代史学刊》", year="—", family="FAM-UNITS-MG", role="独立（引档案）", upstream="",
                url="http://mg.lsxy.ruc.edu.cn/docs/2020-12/42ecad841893491cb13b95a26a5a90f6.pdf", grade="A",
                proof="脚注引《云南实业公报》1923 年第 12/13/14 期，记云南权度筹备法规与标准器制造"),
    # 孝布
    "T12": dict(label="剑川民间传统丧葬习俗探析（期刊网）", author="—", org="期刊网", year="—", family="FAM-MOURN-JC",
                role="独立", upstream="", url="https://qikanchina.com/thesis/view/4332918", grade="B",
                proof="记剑川本城孝布六尺/八尺，按佩戴者分档；未标尺制"),
    "T13": dict(label="马登习俗拾趣（豆丁）", author="—", org="—", year="2015-05-21", family="FAM-MOURN-MD",
                role="独立", upstream="", url="https://www.docin.com/touch_new/preview_new.do?id=4518086392",
                grade="C", proof="记马登孝布三尺五左右；与 T12 相差一倍以上，同县两说"),
    "S16": dict(label="马登习俗拾趣（彩礼用布）", author="—", org="—", year="2015-05-21", family="FAM-MOURN-MD",
                role="独立（T13 同文）", upstream="T13", url="https://www.docin.com/touch_new/preview_new.do?id=1234484569",
                grade="B", proof="与 T13 同题同镇，另记彩礼三尺六布"),
    "N01": dict(label="大理白族人生礼仪服饰初探（学术论文 PDF 转载）", author="—", org="—", year="—",
                family="FAM-MOURN-ZC", role="独立", upstream="",
                url="http://www.shturl.cc/e9446631b1bcdd26e2c5c1c97ed124511", grade="B",
                proof="周城田野记录：陪孝孝布男 117、女 150 厘米；唯一厘米制孝布"),
    "T26": dict(label="丧葬习俗（云南省图书馆数字支撑平台·农文网校）", author="—", org="云南省图书馆平台",
                year="—", family="FAM-MOURN-YN", role="独立", upstream="",
                url="http://ynscsp.cn/nd.jsp?fromColId=160&id=3479", grade="B", proof="白/红/黄三级色阶，图注仅『白族』无县籍"),
    "T27": dict(label="下关人的葬礼（美篇·观远）", author="观远", org="美篇", year="—", family="FAM-MOURN-XG",
                role="独立（在场自述）", upstream="", url="https://www.meipian.cn/55qtuns8", grade="B",
                proof="作者自述下关人并当过丧事总管；『提尸孝』以幅计"),
    "N03": dict(label="下关人的葬礼（measures 表引）", author="观远", org="美篇", year="—", family="FAM-MOURN-XG",
                role="独立（T27 别名）", upstream="T27", url="https://www.meipian.cn/55qtuns8", grade="B",
                proof="与 T27 同一 URL；MF03 的『两幅提尸孝』出自本文"),
    "T14": dict(label="明日之湖——北雁环洱海田野调查·仁里之探（大理融媒）", author="北雁", org="大理融媒",
                year="—", family="FAM-MOURN-RL", role="独立（在场）", upstream="",
                url="http://m.toutiao.com/group/6804030806642655756/", grade="B", proof="喜洲仁里白/红/黄分色"),
    "T15": dict(label="殡葬文化，白族丧葬（天堂纪念网）", author="—", org="天堂纪念网（源中华五千年）",
                year="—", family="FAM-MOURN-TT", role="独立（民俗门户综述）", upstream="",
                url="http://www.5201000.com/Mortuary/Detail?id=666", grade="C", proof="白＋红两色，无黄"),
    "T28": dict(label="云南鹤庆：大操大办的『枷锁』这样破除（云南网）", author="—", org="云南网",
                year="2019-06-05", family="FAM-MOURN-HQ", role="独立", upstream="",
                url="https://society.yunnan.cn/system/2019/06/05/030294673.shtml", grade="A",
                proof="『遍发孝布』但无长度；从简案例只戴小白花"),
    # 用布／套数／幅宽
    "S01": dict(label="【国家级非遗名录】白族扎染技艺（大理市文化馆）", author="—", org="大理市文化馆",
                year="2020-09-23", family="FAM-CLOTH-ZC", role="独立", upstream="",
                url="https://dali-szwhg.chaoxing.com/portal1/category/read?id=669&nid=73", grade="A",
                proof="周城土布幅宽 0.9 尺、2.4 丈一件做一套男装"),
    "N02": dict(label="白族扎染技艺（measures 表引）", author="—", org="大理市文化馆", year="—",
                family="FAM-CLOTH-ZC", role="独立（S01 别名）", upstream="S01",
                url="https://dali-szwhg.chaoxing.com/portal1/category/read?id=669&nid=73", grade="B",
                proof="与 S01 同一 URL"),
    "S14": dict(label="白族手工业（麻制品、毛制品）", author="—", org="云村寨（书摘）", year="2014-06-01",
                family="FAM-CLOTH-HAND", role="独立", upstream="",
                url="https://www.yuncunzhai.com/book/186260.jhtml", grade="B", proof="麻布/毛织幅宽约 8 寸；归因织机限制"),
    "S13": dict(label="新兴姑娘河西布（抖音百科）", author="—", org="抖音百科", year="2023-10-19",
                family="FAM-CLOTH-HEXI", role="独立（非白族）", upstream="",
                url="https://m.baike.com/wiki/%E6%96%B0%E5%85%B4%E5%A7%91%E5%A8%98%E6%B2%B3%E8%A5%BF%E5%B8%83/3904197",
                grade="C", proof="玉溪汉族土布，原文自带米制换算"),
    "T16": dict(label="新兴姑娘河西布（v2 表引）", author="—", org="抖音百科", year="—", family="FAM-CLOTH-HEXI",
                role="独立（S13 别名）", upstream="S13",
                url="https://m.baike.com/wiki/%E6%96%B0%E5%85%B4%E5%A7%91%E5%A8%98%E6%B2%B3%E8%A5%BF%E5%B8%83/3904197",
                grade="C", proof="与 S13 同一 URL"),
    "T17": dict(label="你可知官渡古老的『织布营』那六百年沧桑之演变（彩龙社区）", author="—", org="彩龙社区",
                year="—", family="FAM-CLOTH-GD", role="独立（汉族织户）", upstream="",
                url="http://www.clzg.cn/article/77688.html", grade="C", proof="土布整匹 2.4—2.8 丈，宽 1—1.23 尺"),
    "T18": dict(label="布票是中国人心中新时代的文化记忆（喜马拉雅）", author="—", org="喜马拉雅", year="—",
                family="FAM-TICKET-YN", role="独立（个人回忆）", upstream="",
                url="https://m.ximalaya.com/ask/a21393650", grade="C", proof="云南每人每年 1丈5尺7寸；未见票证原件"),
    "T19": dict(label="计划经济时代的穿衣往事（凤凰网，金雁）", author="金雁", org="凤凰网", year="—",
                family="FAM-TICKET-CN", role="独立（学者回忆）", upstream="",
                url="https://culture.ifeng.com/c/7x3Mc3WQeKu", grade="C", proof="全国口径 1丈2尺；被里被面 2丈4尺"),
    "T20": dict(label="甸南白族新娘服饰传统文化的保护传承（转载）", author="—", org="—", year="—",
                family="FAM-DN-T20", role="独立（传承人访谈转述）", upstream="",
                url="http://www.shturl.cc/c0e6d87ded6e7f7cccdf37c15808bced", grade="B",
                proof="传承人亲述：原 10 件上衣→简化成衬衣/长衣/坎肩三部分；只给件数与工时，无一处布量"),
    # 婚俗套数
    "N07": dict(label="乡土中国——白族婚礼（文汇报天下专版·转载）", author="—", org="文汇报", year="—",
                family="FAM-WED-WH", role="独立", upstream="", url="http://www.shturl.cc/cbeb309c85c2e23a58068308cb2ceed8",
                grade="B", proof="1968 年过礼：5 口人一年布票换一套灯芯绒女装"),
    "N08": dict(label="大理白族传统婚俗文化变迁研究（QQ阅读）", author="—", org="—", year="—", family="FAM-WED-STUDY",
                role="独立", upstream="", url="https://book.qq.com/book-read/25059260/10", grade="B",
                proof="过礼衣裳 4—6 套，逐件列明构件"),
    "N09": dict(label="央吉可（抖音百科·白族婚俗）", author="—", org="抖音百科", year="—", family="FAM-WED-BK",
                role="独立", upstream="", url="https://m.baike.com/wiki/%E5%A4%AE%E5%90%89%E5%8F%AF/21178735",
                grade="C", proof="送大礼服式 18 或 26 套"),
    "N10": dict(label="山地白族绣娘字勤飞（昆明信息港转春城晚报）", author="—", org="昆明信息港", year="2019-02-13",
                family="FAM-WED-YL", role="独立（口述）", upstream="",
                url="https://m.kunming.cn/news/c/2019-02-13/12576470.shtml", grade="B", proof="云龙关坪嫁妆 20 套"),
    # 褐源：甸北
    "S09": dict(label="试论云龙县白族妇女服饰的文化内涵（徐东海）", author="徐东海", org="—", year="2016-02-21",
                family="FAM-YL", role="独立", upstream="",
                url="https://www.docin.com/touch_new/preview_new.do?id=1463665759", grade="B",
                proof="云龙头巾 2.4 丈×1 尺、折叠 2 寸、须 2 尺、绸带 3 丈 6 尺"),
    "N14": dict(label="试论云龙县白族妇女服饰的文化内涵（measures 表引）", author="徐东海", org="—", year="—",
                family="FAM-YL", role="独立（S09 别名）", upstream="S09",
                url="https://www.docin.com/touch_new/preview_new.do?id=1463665759", grade="C", proof="与 S09 同一 URL"),
    "S-OBJ-DB-01": dict(label="调研基础资料汇编（人人文库，18 页）", author="—", org="学生调研汇编", year="2022",
                family="FAM-ODB", role="独立（二手汇编）", upstream="",
                url="https://m.renrendoc.com/paper/227637508.html", grade="C",
                proof="头巾 1尺2寸按 33.3 折算成 40 cm；换算值，非新测量"),
    "S-OBJ-DN-03": dict(label="调研基础资料汇编（人人文库，围腰带）", author="—", org="学生调研汇编", year="2022",
                family="FAM-ODB", role="独立（二手汇编）", upstream="",
                url="https://m.renrendoc.com/paper/227637508.html", grade="C", proof="红色飘带 30×4、尾 80；需实物复核"),
    "C07DOC": dict(label="调研基础资料汇编（鹤庆白族服饰问答，人人库）", author="—", org="人人库", year="—",
                family="FAM-ODB2", role="独立（二手汇编）", upstream="",
                url="https://m.renrendoc.com/paper/274627525.html", grade="D", proof="围腰『长比宽略长』无数字；OCR 严重"),
    # 藏品卡
    "S-OBJ-ZC-01": dict(label="云南省博物馆藏『白族女子套装』藏品卡（鸿蒙艺术云库）", author="—", org="云南省博物馆",
                year="—", family="FAM-YN-MUSEUM", role="独立（馆藏卡）", upstream="",
                url="https://www.hongmengyishu.com/portal/article/index/id/469751.html", grade="B",
                proof="头饰 44×15、上衣 88/117/55、褂 57/55、裤 25/98、围腰 57×46；原物未验，未给测量人/日期"),
    "S-OBJ-ZC-04": dict(label="辅仁大学中华服饰文化中心 CTCCC 藏品卡", author="—", org="辅仁大学 CTCCC",
                year="—", family="FAM-CTCCC", role="独立（馆藏卡）", upstream="",
                url="https://ctccctemp.fju.edu.tw/collection/", grade="B",
                proof="周城型上衣 87/107、背心 71.5/61、长衫 111.5/122.8、围腰 97.8/68.3、腰带 94.6/15.5；平铺实测"),
    "S-OBJ-ZC-03": dict(label="《滇之锦绣》画册摘录（围腰 80×55）", author="—", org="—", year="—",
                family="FAM-DIANJINXIU", role="独立（画册，支系未注）", upstream="",
                url="", grade="C", proof="支系未注明，页码待查"),
    # 物件尺寸 yaml 的源编号（与上面 S02/S03/DN-ROOT/DN-LUO 同族）
    "S-OBJ-DN-01": dict(label="【艺术大理】雍容大气的鹤庆甸南白族服饰（yaml 编号）", author="罗曼玉", org="文旅头条／网易",
                year="2022-05-28", family="FAM-DN", role="部分逐字＋取县页数值", upstream="DN-ROOT + S03",
                url="http://m.wenlvnews.com/p/680156.html", grade="B",
                proof="同 DN-LUO；yaml 把『帽檐 30 cm』挂在此文名下，但该文只写『帽口直径只有15厘米』——出处登记有误"),
    "S-OBJ-DN-02": dict(label="白族服饰（州政府页，yaml 编号）", author="—", org="大理白族自治州人民政府",
                year="2026-04-07", family="FAM-DN", role="逐字转录", upstream="DN-ROOT",
                url="https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html",
                grade="B", proof="同 S02"),
    "S-OBJ-DN-04": dict(label="『白族服饰精品展』对话策展人（下）精妙细节（yaml 编号）", author="段羽（云南省博物馆展览办）",
                org="知乎专栏", year="—", family="FAM-DN", role="待核（同族嫌疑）", upstream="DN-ROOT?",
                url="https://zhuanlan.zhihu.com/p/157866268", grade="B",
                proof="本次复核时平台阻断，未能读全文；帽花 7 厘米与四层结构与陈萍 2014 同数，暂不计独立"),
    "S-OBJ-DN-05": dict(label="陈萍《鹤庆甸南白族新娘服赏析》（yaml 编号）", author="陈萍（大理州博物馆）",
                org="大理州博物馆", year="2014", family="FAM-DN", role="祖本", upstream="",
                url="https://blog.sina.com.cn/s/blog_130cf963d0102v8zd.html", grade="B",
                proof="同 DN-ROOT"),
}

# SRC 中未登记、但源 CSV 里出现的 id，一律按“独立单源”处理并打标（脚本会断言清单）
# 已登记别名表：把这些 id 指向同一 SRC 记录
ALIAS = {
    "T08": "T08", "T09": "T09", "T10": "T10", "T11": "T11", "T21": "T21",
    "N02": "N02", "N04": "N04", "N05": "N05", "N06": "N06", "N14": "N14",
    "S16": "S16", "T16": "T16",
}

# ---------------------------------------------------------------- 层数表 / 件数
LAYERS = [
    dict(nid="L01", scope="鹤庆·甸南", part="层数", garment="盘盘帽帽体",
         value_text="平顶＋帽口两层连体；下层 60 道褶；两层间以篾环衬", value_num="2层/60褶", unit="层/道",
         tier="可数", src_ids=["S-OBJ-DN-01", "S-OBJ-DN-05"], family="FAM-DN",
         note="非遗文本与陈萍 2014 同句；帽檐 30 厘米只出现在州政府/豆丁版，文旅头条版无（见 README 更正）"),
    dict(nid="L02", scope="鹤庆·甸南", part="层数", garment="盘盘帽帽花",
         value_text="黄/红/绿亮片＋琉璃泡四层，径约 7 厘米", value_num="4层/7cm", unit="层/cm",
         tier="可数", src_ids=["S-OBJ-DN-05", "S-OBJ-DN-04"], family="FAM-DN",
         note="S-OBJ-DN-04（知乎）本次不可访问，未能独立复核"),
    dict(nid="L03", scope="鹤庆·甸南", part="层数", garment="绣花鞋鞋底",
         value_text="鞋底一般用三层牛皮制作", value_num="3层", unit="层", tier="可数",
         src_ids=["DN-ROOT", "S02", "S03"], family="FAM-DN", note="同一句在三版中逐字一致"),
    dict(nid="L04", scope="鹤庆·甸南", part="件数", garment="新娘上衣构件",
         value_text="原传统 10 件上衣，简化为衬衣、长衣、坎肩三部分", value_num="10件→3件", unit="件", tier="可数",
         src_ids=["T20"], family="FAM-DN-T20", note="传承人访谈转述；件数与层数不是同一口径"),
    dict(nid="L05", scope="鹤庆·甸南", part="层数", garment="整套新娘装",
         value_text="传统的甸南新娘装形制繁复，从里到外多达十层", value_num="10层", unit="层", tier="约数（多达）",
         src_ids=["S-OBJ-DN-01"], family="FAM-DN", note="祖本无此句，为 2022 新增表述；与 L04 的 3 部分不可相加"),
    dict(nid="L06", scope="鹤庆·甸南", part="层数", garment="袖套花边道数",
         value_text="4cm 一道＋0.6cm 五道＋1.5cm 一道＋0.4cm 四道＝11 道（县页作 3/0.4/1/0.4）", value_num="11道", unit="道",
         tier="可数", src_ids=["DN-ROOT", "S02", "S03", "S-OBJ-DN-01"], family="FAM-DN",
         note="2022 文直接写『11 道』，等于用县页数值合计祖本道数——两版被并成一句"),
]


# ---------------------------------------------------------------- 读取上游表
def ingest(src_root):
    base = os.path.join(src_root, "jinhua-lane-academic", "docs")
    rows = []

    def read(path):
        with open(path, encoding="utf-8-sig") as fh:
            return list(csv.DictReader(fh))

    # dimensions.csv（81）
    for r in read(os.path.join(base, "atlas-texts-r20-dimensions", "dimensions.csv")):
        rows.append(dict(nid=r["dim_id"], table="dimensions", scope=r["place"], part=r["part"],
                         garment=r["garment"], value_text=r["size_text"], value_num=r["size_num"],
                         unit=r["unit"], tier=r["tier"], src_id=r["source_id"], state="achieved",
                         note=r.get("note", "")))
    # dimensions-v2（45）
    v2 = os.path.join(base, "atlas-texts-r20-dimensions-v2")
    for r in read(os.path.join(v2, "exact-widths.csv")):
        rows.append(dict(nid=r["ex_id"], table="dimensions-v2/exact-widths", scope=r["place"],
                         part=r["part"], garment=r["garment"], value_text=r["size_text"],
                         value_num=r["size_num"], unit=r["unit"], tier=r["tier"], src_id=r["source_id"],
                         state="achieved", note=r.get("note", "")))
    for r in read(os.path.join(v2, "mourning-measures.csv")):
        rows.append(dict(nid=r["mo_id"], table="dimensions-v2/mourning-measures", scope=r["place"],
                         part="孝布", garment=r["item"], value_text=r["size_text"], value_num=r["size_text"],
                         unit=r["unit"], tier=r["size_tier"], src_id=r["source_id"], state="achieved",
                         note=r.get("note", "")))
    for r in read(os.path.join(v2, "fabric-new.csv")):
        rows.append(dict(nid=r["fab2_id"], table="dimensions-v2/fabric-new", scope=r["place"],
                         part="用布/幅宽", garment=r["material_or_garment"], value_text=r["size_text"],
                         value_num=r["size_text"], unit="尺/丈", tier="明确数值", src_id=r["source_id"],
                         state="achieved", note=r.get("note", "")))
    for r in read(os.path.join(v2, "conversion-audit.csv")):
        rows.append(dict(nid=r["cv_id"], table="dimensions-v2/conversion-audit", scope="换算口径",
                         part="尺制", garment=f"{r['from_unit']}→{r['to_unit']}", value_text=r["formula_verbatim"],
                         value_num=r["formula_verbatim"], unit="—", tier="口径条目", src_id=r["source_id"],
                         state="achieved", note=r.get("note", "")))
    for r in read(os.path.join(v2, "units-yunnan.csv")):
        rows.append(dict(nid=r["unit_id"], table="dimensions-v2/units-yunnan", scope=r["region"],
                         part="量制", garment=r["unit_name"], value_text=r["relation_cm"],
                         value_num=r["relation_cm"], unit="—", tier="口径条目", src_id=r["source_id"],
                         state="achieved", note=r.get("note", "")))
    # measures-field（23）
    mf = os.path.join(base, "atlas-texts-r20-measures-field")
    for r in read(os.path.join(mf, "apron-widths.csv")):
        rows.append(dict(nid=r["aw_id"], table="measures-field/apron-widths", scope=r["place"],
                         part="围腰", garment=r["garment"], value_text=r["size_text"],
                         value_num=f"长{r['length_cm']}/上{r['upper_width_cm']}/下{r['lower_width_cm']}/边{r['trim_width_cm']}",
                         unit="cm", tier="明确数值", src_id=r["source_id"], state="achieved", note=r.get("note", "")))
    for r in read(os.path.join(mf, "mourning-firsthand.csv")):
        rows.append(dict(nid=r["mf_id"], table="measures-field/mourning-firsthand", scope=r["place"],
                         part="孝布", garment=r["item"], value_text=r["size_text"], value_num=r["size_value"],
                         unit=r["unit"], tier=r["size_tier"], src_id=r["source_id"], state="achieved",
                         note=r.get("note", "")))
    for r in read(os.path.join(mf, "bridal-yardage.csv")):
        rows.append(dict(nid=r["by_id"], table="measures-field/bridal-yardage", scope=r["place"],
                         part="用布/套数", garment=r["target"], value_text=r["given"], value_num=r["given"],
                         unit=r["given_unit"], tier="件数/配额", src_id=r["source_id"], state="achieved",
                         note=r.get("note", "")))
    for r in read(os.path.join(mf, "candidates.csv")):
        rows.append(dict(nid=r["cnd_id"], table="measures-field/candidates", scope=r["place"],
                         part=r["group"], garment=r["topic"], value_text=r["size_text"], value_num=r["size_text"],
                         unit=r["unit"], tier="候选", src_id="CAND", state="candidate", note=r.get("note", "")))
    # 层数/件数
    for r in LAYERS:
        rows.append(dict(nid=r["nid"], table="layers", scope=r["scope"], part=r["part"],
                         garment=r["garment"], value_text=r["value_text"], value_num=r["value_num"],
                         unit=r["unit"], tier=r["tier"], src_id="+".join(r["src_ids"]), state="achieved",
                         note=r["note"]))
    return rows


def family_of(src_id):
    if src_id == "CAND":
        return "FAM-CAND"
    if src_id in ("—", ""):
        return "FAM-OWN"          # 本库自订规则条目（如 CV08 禁止倒推），无外部文献
    parts = src_id.split("+")
    fams = []
    for s in parts:
        meta = SRC.get(s)
        if not meta:
            raise KeyError(f"未登记源 id：{s}")
        fams.append(meta["family"])
    uniq = []
    for f in fams:
        if f not in uniq:
            uniq.append(f)
    return "+".join(uniq)


# ---------------------------------------------------------------- 同值组（逐组人工追链）
SAME = [
    dict(gid="SS-01", part="围腰（长）", value="72 cm",
         members=["D019", "AW01", "AW02"],
         extra="object-dimensions.yaml ODN-APRON-01",
         verdict="同源（同文派生）",
         proof="三行同出一句『围腰长而大，全长72厘米』；AW01/AW02 分别取自州页与县页，两页同出陈萍 2014",
         prior_claim="D019 note 曾写『与 D020、D021 同源异文』（已判同源）；AW02 note 称『主体三数完全一致』暗示互证",
         action="撤销互证计数；72 计 1 源"),
    dict(gid="SS-02", part="围腰（上口宽）", value="72 cm", members=["D020", "AW01", "AW02"],
         extra="ODN-APRON-01", verdict="同源（同文派生）", proof="同上句；数字与句子位置完全一致",
         prior_claim="—", action="计 1 源"),
    dict(gid="SS-03", part="围腰（下口宽）", value="96 cm", members=["D021", "AW01", "AW02"],
         extra="ODN-APRON-01", verdict="同源（同文派生）",
         proof="同上句；D021 note 称『鹤庆县政府页同记 96 厘米，两源一致』——实为同一祖本",
         prior_claim="D021 note：『两源一致』", action="撤销『一致』表述；计 1 源"),
    dict(gid="SS-04", part="围腰侧镶边宽", value="14 或 16 cm（两说）", members=["D022", "D023", "AW01", "AW02"],
         extra="", verdict="同源（同族内改数）",
         proof="祖本作『l4厘米直条绿色丝绸边』；县页改写为『16厘米绿色缎料边』（丝绸→缎料、各镶→直镶）。同一句的两个编辑版本，不是两次测量",
         prior_claim="D022/D023 记『冲突』，但未判同源；AW02 note 称『两稿并存』",
         action="14/16 均只 1 源；作图时标『镶边宽待定』"),
    dict(gid="SS-05", part="围腰把手（长）", value="35 cm", members=["D024", "D026"],
         extra="ODN-APRON-HANDLE-01", verdict="同源（同文派生）",
         proof="祖本『围腰把手为双层，长35厘米，宽3厘米』；县页只改宽不改长", prior_claim="—", action="1 源"),
    dict(gid="SS-06", part="围腰把手（宽）", value="3 或 3.5 cm", members=["D025", "D026"],
         extra="", verdict="同源（同族内改数）", proof="同一句宽 3→3.5", prior_claim="D025/D026 记『冲突』",
         action="两值各 1 源，不得相加"),
    dict(gid="SS-07", part="围腰带/飘带（长）", value="58 cm", members=["D027", "D029", "AW02"],
         extra="", verdict="同源（同文派生）",
         proof="祖本『围腰带长58厘米，宽3.5厘米』；县页改称『飘带』并改宽。换名不换数",
         prior_claim="D027 note：『两源数值一致、称名不同』", action="撤销『一致』；1 源"),
    dict(gid="SS-08", part="围腰带（宽）", value="3.5 或 3 cm", members=["D028", "D029"],
         extra="", verdict="同源（同族内改数）", proof="同上句", prior_claim="记『冲突』", action="各 1 源"),
    dict(gid="SS-09", part="方巾（边长）", value="43 cm", members=["D030"],
         extra="县页同段亦作 43，未单列", verdict="同源（同文派生）",
         proof="D030 note 称『县政府页同记 43 厘米』；两句同出祖本", prior_claim="D030 note", action="1 源"),
    dict(gid="SS-10", part="方巾绦须长", value="8—10 cm / 10 cm", members=["D031"],
         extra="县页作 10", verdict="同源（同族内改数）", proof="祖本 8－10，县页 10", prior_claim="D031 note",
         action="1 源"),
    dict(gid="SS-11", part="衣袖比衬衣短", value="15 cm", members=["D044"],
         extra="县页同作 15", verdict="同源（同文派生）", proof="祖本与县页均 15，句式相同",
         prior_claim="—", action="1 源；且这是差值，不是袖长"),
    dict(gid="SS-12", part="袖口宽", value="24 cm", members=["D045"], extra="县页同 24", verdict="同源（同文派生）",
         proof="同上", prior_claim="D045 note『县政府页同记 24 厘米』", action="1 源；24 是袖口周长/宽，非袖长"),
    dict(gid="SS-13", part="袖套（长×宽）", value="22×25 cm", members=["D046"], extra="罗曼玉 2022 同",
         verdict="同源（同文派生）", proof="三版同句", prior_claim="D046 note『县政府页同记』", action="1 源"),
    dict(gid="SS-14", part="袖口花边（首道）", value="4 或 3 cm", members=["D047", "D048"], extra="",
         verdict="同源（同族内改数）", proof="祖本 4，县页 3", prior_claim="记『冲突』", action="各 1 源"),
    dict(gid="SS-15", part="袖口花边（五道组）", value="0.6 或 0.4 cm", members=["D049", "D050"], extra="",
         verdict="同源（同族内改数）", proof="祖本 0.6，县页 0.4", prior_claim="记『冲突』", action="各 1 源"),
    dict(gid="SS-16", part="袖口花边（第三道）", value="1.5 或 1 cm", members=["D051", "D052"], extra="",
         verdict="同源（同族内改数）", proof="祖本 1.5，县页 1", prior_claim="记『冲突』", action="各 1 源"),
    dict(gid="SS-17", part="袖口花边（四道组）", value="0.4 cm×4", members=["D053"], extra="县页同",
         verdict="同源（同文派生）", proof="祖本与县页均 0.4×4", prior_claim="D053 note『一致』", action="1 源"),
    dict(gid="SS-18", part="袖口露出量", value="2—3 cm / 2 cm", members=["D054"], extra="罗曼玉 2022 作 2",
         verdict="同源（同族内改数）", proof="祖本 2－3，县页与 2022 文均 2", prior_claim="D054 note",
         action="1 源"),
    dict(gid="SS-19", part="坎肩肩窝", value="35 或 33 cm", members=["D055", "D056"], extra="罗曼玉 2022 作 33",
         verdict="同源（同族内改数）",
         proof="祖本『足有35厘米』，县页『足有33厘米』，罗曼玉文取 33；三处同一句、同一『足有』",
         prior_claim="R20-014 note：『两说不合并，并列保留（差 2cm 可能是量点不同）』——把同族改数当成量点差异",
         action="撤销『量点不同』推测；35/33 各 1 源，均为同族"),
    dict(gid="SS-20", part="裤脚束口位置", value="8—10 或 10 cm", members=["D066", "D067"], extra="",
         verdict="同源（同族内改数）", proof="祖本 8－10，县页 10", prior_claim="D067 note『口径差别』",
         action="1 源"),
    dict(gid="SS-21", part="舵盘帽（檐径/口径）", value="30 / 15 cm", members=["D017"],
         extra="ODN-HAT-01 记 30/15，但所注 S-OBJ-DN-01（文旅头条）文中只出现帽口 15", verdict="同源（出处登记有误）",
         proof="30 只见于州政府页与豆丁版；文旅头条 2022 只写『帽口直径只有15厘米』。ODN-HAT-01 把 30 挂到该文名下无据",
         prior_claim="2-form yaml ODN-HAT-01 source=S-OBJ-DN-01", action="更正出处为 S02/DN-ROOT；30 仍 1 源"),
    dict(gid="SS-22", part="银三须（条数/链长）", value="12 条×40 cm", members=["D074", "D075"],
         extra="ODN-SILVER-CHAIN-01", verdict="同源（同文派生）",
         proof="祖本『针筒银链长40厘米，它是由l2条银链排列组合』；县页改写成『各长40厘米的12条细银链并排组合的三须』；州页只留链长",
         prior_claim="D074/D075 分列两源，未判同源", action="12 条与 40 cm 均 1 源"),
    dict(gid="SS-23", part="银手镯（丝径/圈径）", value="1.5 / 0.2 / 0.1 cm", members=["D076", "D077"],
         extra="", verdict="同源（同文派生，州页脱 0.1）",
         proof="祖本『细丝(直径0.1厘米)…直径l.5厘米』；州页『（直径厘米）』缺数；民族文化资源库版保留 0.1",
         prior_claim="D077 note 已注意『中国民族文化资源库版作 0.1』", action="1 源"),
    dict(gid="SS-24", part="银饰重量（扭丝手镯）", value="半斤/八两；今 80 g", members=["D078", "D079"],
         extra="", verdict="同源（同文两时态）", proof="同一文两句话，『以前听说』与『现在一般』，非两次独立称量",
         prior_claim="—", action="1 源；且原文自身标注为转述"),
    dict(gid="SS-25", part="甸北方巾边长", value="1 尺 2 寸", members=["D001", "D002"],
         extra="ODN 40cm（换算）", verdict="同源（共同母题／象征公式）",
         proof="两文措辞不同、互不引用，但都把该数解释为象征（S07『象征着一年360天』口径在红头绳；S08『1尺2寸，表示一年有十二个月』）。同一象征公式，属口传常数，不是两次测量",
         prior_claim="D002 note：『与 D001 数值一致，两源独立』——本轮推翻『独立』",
         action="不计互证；判 1 源（若日后有实物测量可升）"),
    dict(gid="SS-26", part="甸北红头绳长", value="3 丈 6 尺 / 24 丈", members=["D003", "D004"],
         extra="", verdict="非同源，但互相矛盾", proof="两文各自成套，数值差近 7 倍；S07 记 3丈6尺（360天），S08 记二十四丈（24节气）",
         prior_claim="记『冲突，未作取舍』", action="两值均不可用；保留冲突"),
    dict(gid="SS-27", part="松桂/北衙包头黑布", value="2 丈 4 尺", members=["D005", "E05"],
         extra="", verdict="同源（同一文两条）", proof="D005 与 E05 同出 S07/T11（同一 URL）",
         prior_claim="E05 视为另一条证据", action="去重；1 源"),
    dict(gid="SS-28", part="鹤庆围腰边长（二尺四）", value="2 尺 4 寸", members=["D018", "E01"],
         extra="E02 衣尾同数", verdict="同源（同一文重复入账）",
         proof="D018 与 E01 同出 S08/T08（同一 URL）；E02 衣尾亦二尺四，属同段互证而非独立测量",
         prior_claim="E01 note：『与 D018 同源』（已判同源，但在 dimensions 表仍各计一条）",
         action="合并计 1 源；且原文带『左右』，只能落约数"),
    dict(gid="SS-29", part="大理喜洲四件藏品尺寸", value="111/50/31/92 等", members=["D034", "D035", "D036", "D037", "D038", "D039", "D040", "D041", "D042", "D043", "D068", "AW03"],
         extra="", verdict="同源（同一藏品卡页 4 件）",
         proof="12 条全部出自 S11/N06 同一页的四件藏品卡；同页不同件不等于不同源",
         prior_claim="AW03 note 称『除新娘装外唯一给围腰数值的一条』", action="按 1 个来源计；但四件为四件实物，可作量级区间"),
    dict(gid="SS-30", part="剑川孝布（六尺/八尺 与 三尺五）", value="6/8 尺；3.5 尺", members=["M01", "M02", "M03"],
         extra="", verdict="非同源，且互不印证", proof="T12（剑川本城）与 T13（马登）两文两地；数值相差一倍以上",
         prior_claim="M03 note 已写『不取平均、不择一』", action="两说各 1 源；同县不能互相校准"),
    dict(gid="SS-31", part="甸南上衣件数/层数", value="10 件→3 件；整套十层", members=["L04", "L05"],
         extra="", verdict="非同源，口径不同", proof="T20 是传承人访谈（件数），L05 是 2022 报道（层数），二者不能相加",
         prior_claim="—", action="分别计 1 源；层数 1 源"),
    dict(gid="SS-32", part="周城围腰/上衣（馆藏卡）", value="57×46、97.8×68.3、80×55", members=[],
         extra="S-OBJ-ZC-01 / S-OBJ-ZC-04 / S-OBJ-ZC-03", verdict="独立（不同机构、不同实物）",
         proof="省博卡、辅仁 CTCCC、画册三条互不引用，量的是三件不同实物",
         prior_claim="—", action="可计 2＋，但只能作量级区间，不能互证同一件"),
    dict(gid="SS-33", part="背被/背扇（三机构）", value="68×192、53×36、46×66", members=["D070", "D071", "D072"],
         extra="", verdict="独立（不同机构、不同实物、不同品类）",
         proof="中国美术馆背扇成品、云博背扇纸样、民大背被，三者品类不同，不可互证同一件",
         prior_claim="—", action="2＋，仅作量级；不可互证"),
]


# ---------------------------------------------------------------- 逐部件独立源数
INDEP = [
    dict(cid="IC01", part="头帕宽", scope="鹤庆·甸北 方头巾边长", claim="1 尺 2 寸（≈40 cm）",
         families="FAM-HQ-WIKI / FAM-HQ-ESSAY", n_family=2, tier="1",
         basis="S07、S08 两文互不引用、措辞不同，但都把该数解释为象征（12 个月 / 360 天），属同一象征公式；按『同一原始即同源』口径不计互证",
         note="若取得甸北方巾实物尺寸，可升 2＋"),
    dict(cid="IC02", part="头帕宽", scope="大理·周城 头饰", claim="44×15 cm", families="FAM-YN-MUSEUM",
         n_family=1, tier="1", basis="云南省博物馆藏品卡单条", note="原物未验"),
    dict(cid="IC03", part="头帕宽", scope="云龙 头巾", claim="宽 1 尺；长 2.4 丈；折叠后 2 寸；须 2 尺",
         families="FAM-YL", n_family=1, tier="1", basis="徐东海文单条", note="尺制未标，不能折厘米"),
    dict(cid="IC04", part="头帕宽", scope="剑川 老年黑头帕", claim="4 尺见方", families="FAM-S10", n_family=1,
         tier="1", basis="分型论文单条", note="尺制未标"),
    dict(cid="IC05", part="头帕宽", scope="大理州（标准化著录）", claim="20×50 cm", families="FAM-S25", n_family=1,
         tier="1", basis="《滇之锦绣》书介单条；原文『约为』", note="当代标准标本，非田野实测"),
    dict(cid="IC06", part="围腰长宽", scope="鹤庆·甸南 新娘围腰", claim="长 72 / 上口 72 / 下口 96 / 镶边 14 或 16",
         families="FAM-DN", n_family=1, tier="1",
         basis="州页、县页、罗曼玉文、陈萍文四份文本同一祖本；yaml ODN-APRON-01 亦同族", note="判据②在甸南只有这一条腿"),
    dict(cid="IC07", part="围腰长宽", scope="大理·沙坪（1950s 征集）", claim="围腰 74 / 摆宽 95 cm", families="FAM-S11",
         n_family=1, tier="1", basis="藏品卡单条（与喜洲三件同页）", note="四件同页，只算 1 源"),
    dict(cid="IC08", part="围腰长宽", scope="大理·周城型", claim="57×46；97.8×68.3；80×55", families="FAM-YN-MUSEUM / FAM-CTCCC / FAM-DIANJINXIU",
         n_family=3, tier="2＋", basis="省博卡、辅仁 CTCCC、画册三条独立；三件不同实物",
         note="只能作 46—98 cm 的量级区间，不可互证同一件"),
    dict(cid="IC09", part="袖长", scope="大理·喜洲", claim="袖长 31 cm（衣长 111）", families="FAM-S11", n_family=1,
         tier="1", basis="藏品卡单条", note="量法未说明"),
    dict(cid="IC10", part="袖长", scope="大理·下关", claim="袖通长 149 cm（衣长 95.5）", families="FAM-S11", n_family=1,
         tier="1", basis="同一页另一件；与 IC09 同源同页", note="袖长≠袖通长，不可相加、不可互推"),
    dict(cid="IC11", part="袖长", scope="鹤庆·甸南", claim="无绝对袖长：只给『比衬衣短 15』『袖口宽 24』『袖套 22×25』",
         families="FAM-DN", n_family=1, tier="0", basis="祖本全篇不给袖长；15 是两件衣服的差，不是袖长",
         note="判据②就袖长而言在甸南为 0，不能拿 15/24 顶替"),
    dict(cid="IC12", part="裤长裤脚", scope="大理（省博卡）", claim="裤 腰 25 / 长 98 cm", families="FAM-YN-MUSEUM",
         n_family=1, tier="1", basis="藏品卡单条", note="原物未验"),
    dict(cid="IC13", part="裤长裤脚", scope="鹤庆·甸南", claim="束口位置 8—10 / 10 cm", families="FAM-DN", n_family=1,
         tier="1", basis="祖本与县页同族", note="束口位置不是裤长；甸南裤长仍为 0"),
    dict(cid="IC14", part="孝布", scope="剑川·本城", claim="六尺 / 八尺（按佩戴者分档）", families="FAM-MOURN-JC",
         n_family=1, tier="1", basis="T12 单条", note="尺制未标，不能折厘米"),
    dict(cid="IC15", part="孝布", scope="剑川·马登", claim="三尺五左右", families="FAM-MOURN-MD", n_family=1,
         tier="1", basis="T13 单条", note="与本城差一倍以上，同县两说不能互相校准"),
    dict(cid="IC16", part="孝布", scope="大理·周城", claim="男 117 / 女约 150 cm", families="FAM-MOURN-ZC",
         n_family=1, tier="1", basis="N01 单条（唯一厘米制）", note="与剑川两说量级不同，不可互推"),
    dict(cid="IC17", part="银饰件数", scope="鹤庆·甸南 三须", claim="12 条×40 cm；十二生肖坠", families="FAM-DN",
         n_family=1, tier="1", basis="祖本、县页、州页、yaml 全部同族", note="件数只有一条腿"),
    dict(cid="IC18", part="银饰件数", scope="鹤庆·新华 扭丝手镯", claim="旧时半斤/八两；今约 80 g", families="FAM-S23",
         n_family=1, tier="1", basis="S23 单条，且原文自标『听说』", note="与甸南三须不是同一件，不可互证"),
    dict(cid="IC19", part="层数", scope="鹤庆·甸南", claim="帽 2 层/60 褶；帽花 4 层；鞋底 3 层；上衣 3 部分（原 10 件）；整套约 10 层",
         families="FAM-DN / FAM-DN-T20", n_family=1, tier="1",
         basis="四份文本同族；罗曼玉文帽段与陈萍逐字同。T20 另给件数（10→3），口径不同不能补层数",
         note="知乎策展人访谈（S-OBJ-DN-04）本次不可访问，若可访问需核其为独立观察还是同一非遗文本"),
    dict(cid="IC20", part="鞋通长", scope="大理·沙坪", claim="22 cm", families="FAM-S11", n_family=1, tier="1",
         basis="藏品卡单条", note="甸南只有『三层牛皮/船形』，无通长 → 甸南鞋通长 0"),
    dict(cid="IC21", part="上衣衣长/摆宽", scope="大理·喜洲、沙坪", claim="111；108/61", families="FAM-S11",
         n_family=1, tier="1", basis="同一页两件", note="—"),
    dict(cid="IC22", part="上衣衣长/摆宽", scope="大理·周城型", claim="87/107；71.5/61；111.5/122.8；88/117", families="FAM-CTCCC / FAM-YN-MUSEUM",
         n_family=2, tier="2＋", basis="辅仁 CTCCC 三件＋省博卡一件，互不引用", note="可互校量级（衣长 71—112），不可互证同一件"),
    dict(cid="IC23", part="背被", scope="三机构三件", claim="68×192；53×36；46×66", families="FAM-S04 / FAM-S05 / FAM-S06",
         n_family=3, tier="2＋", basis="中国美术馆、云南民族博物馆、中央民族大学三条独立",
         note="品类不同（成品/纸样/背被），只能作量级；192 是否含背带展开未说明"),
    dict(cid="IC24", part="袖套", scope="鹤庆·甸南", claim="22×25 cm；花边 11 道", families="FAM-DN", n_family=1,
         tier="1", basis="同族三版", note="—"),
]


# ---------------------------------------------------------------- 单源清单
SINGLE = [
    dict(sid="SG-01", part="围腰长", claim="72 cm", records="D019 / AW01 / AW02", family="FAM-DN",
         why="四份文本同一祖本（陈萍 2014）", use="可作甸南新娘围腰长度的参考值",
         forbid="不得写成『两源一致』；不得作为判据②定案依据"),
    dict(sid="SG-02", part="围腰上/下口", claim="72 / 96 cm", records="D020 / D021 / AW01 / AW02", family="FAM-DN",
         why="同上；『两源一致』实为同源", use="参考", forbid="不得计为互证"),
    dict(sid="SG-03", part="围腰侧镶边", claim="14 或 16 cm", records="D022 / D023 / AW01 / AW02", family="FAM-DN",
         why="同族内两个编辑版本，无第三方", use="标『待定』作图", forbid="不得取中值 15"),
    dict(sid="SG-04", part="袖（甸南）", claim="比衬衣短 15；袖口宽 24；袖套 22×25", records="D044 / D045 / D046", family="FAM-DN",
         why="全族同句；且 15 是差值不是袖长", use="只能作层次关系（长衣短于衬衣、袖套外露 2）",
         forbid="不得当袖长，不得与喜洲 31、下关 149 并列比较"),
    dict(sid="SG-05", part="方巾", claim="43 cm；绦须 8—10 / 10", records="D030 / D031", family="FAM-DN", why="同族",
         use="参考", forbid="不得计互证"),
    dict(sid="SG-06", part="飘带/围腰带", claim="58×3.5 或 58×3", records="D027 / D028 / D029", family="FAM-DN", why="同族改数",
         use="参考", forbid="不得两值并用算面积"),
    dict(sid="SG-07", part="坎肩肩窝", claim="35 或 33 cm", records="D055 / D056", family="FAM-DN",
         why="同族改数，非量点差异", use="参考", forbid="不得写『两说可能是量点不同』"),
    dict(sid="SG-08", part="帽（甸南）", claim="帽檐 30 / 帽口 15 / 60 褶", records="D017 / L01 / SS-21", family="FAM-DN",
         why="同族；yaml 出处登记有误（30 不在文旅头条文内）", use="参考", forbid="不得引 ODN-HAT-01 作独立源"),
    dict(sid="SG-09", part="鞋（甸南）", claim="三层牛皮、船形", records="D069 / L03", family="FAM-DN", why="同族",
         use="可作结构描述", forbid="不得当鞋长；鞋通长仍缺"),
    dict(sid="SG-10", part="银三须", claim="12 条×40 cm；镯 1.5/0.2/0.1", records="D074 / D075 / D076 / D077", family="FAM-DN",
         why="同族；州页脱 0.1 由资源库版补证", use="参考", forbid="不得与新华手镯 80 g 混为一件"),
    dict(sid="SG-11", part="裤脚束口", claim="8—10 / 10 cm", records="D066 / D067", family="FAM-DN", why="同族改数",
         use="参考", forbid="不得当裤长"),
    dict(sid="SG-12", part="头帕（甸北）", claim="1 尺 2 寸（≈40 cm）", records="D001 / D002", family="HQ 母题",
         why="两文独立但同为象征公式", use="可作甸北方巾边长的参考",
         forbid="不得写成『两源独立互证』（上一轮 D002 note 语）"),
    dict(sid="SG-13", part="头绳（甸北）", claim="3 丈 6 尺 / 24 丈", records="D003 / D004", family="HQ 两文",
         why="两文互相矛盾，无第三源", use="仅记录冲突", forbid="不得取任一值作图"),
    dict(sid="SG-14", part="头帕（剑川）", claim="4 尺见方", records="D011", family="FAM-S10", why="单文", use="参考",
         forbid="尺制未标，不得折厘米"),
    dict(sid="SG-15", part="头帕（云龙）", claim="2.4 丈×1 尺；折 2 寸；须 2 尺", records="D007 / D008 / D009", family="FAM-YL",
         why="单文（同一作者三句）", use="参考", forbid="不得折厘米后与甸北 40 cm 比较"),
    dict(sid="SG-16", part="孝布（剑川本城）", claim="六尺/八尺", records="M01 / M02", family="FAM-MOURN-JC",
         why="单文，且尺制 unknown", use="只能用来说『有分档』", forbid="不得折 200/213 厘米当定值"),
    dict(sid="SG-17", part="孝布（马登）", claim="三尺五左右", records="M03", family="FAM-MOURN-MD", why="单文", use="参考",
         forbid="不得与本城 6/8 尺平均"),
    dict(sid="SG-18", part="孝布（周城）", claim="117 / 150 cm", records="MF01", family="FAM-MOURN-ZC", why="单文（转载 PDF）",
         use="唯一厘米制孝布，可作量级", forbid="不得当全州通例"),
    dict(sid="SG-19", part="上衣/袖（喜洲沙坪）", claim="111/50/31/92；108/61/61.5/74/95/22", records="D034—D043、D068、AW03",
         family="FAM-S11", why="一页四件，来源为商业站转载，未注馆藏单位", use="作量级区间",
         forbid="不得注为『某馆实测』；袖长 31 与袖通长 149 不可加"),
    dict(sid="SG-20", part="层数（整套）", claim="约十层", records="L05", family="FAM-DN", why="2022 新增表述，祖本无", use="仅记录",
         forbid="不得与 T20『10 件上衣』混为一谈"),
]


def write_csv(path, fieldnames, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src-root", default=DEFAULT_SRC_ROOT)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    rows = ingest(a.src_root)
    # 断言：条数
    by_table = {}
    for r in rows:
        by_table[r["table"]] = by_table.get(r["table"], 0) + 1
    assert by_table["dimensions"] == 81, by_table
    assert sum(v for k, v in by_table.items() if k.startswith("dimensions-v2")) == 45, by_table
    assert sum(v for k, v in by_table.items() if k.startswith("measures-field")) == 23, by_table
    assert by_table["layers"] == 6, by_table

    # 谱系字段
    for r in rows:
        if r["src_id"] == "CAND":
            r["family"] = "FAM-CAND"
            r["src_label"] = "（候选条，来源见 note）"
            r["src_author"] = ""
            r["src_year"] = ""
            r["src_url"] = ""
            r["role"] = "候选"
        elif r["src_id"] in ("—", ""):
            r["family"] = "FAM-OWN"
            r["src_label"] = "本库规则（非外部文献）"
            r["src_author"] = "本项目"
            r["src_year"] = "—"
            r["src_url"] = ""
            r["role"] = "本库条目"
        else:
            r["family"] = family_of(r["src_id"])
            metas = [SRC[s] for s in r["src_id"].split("+")]
            r["src_label"] = " ｜ ".join(m["label"] for m in metas)
            r["src_author"] = "；".join(dict.fromkeys(m["author"] for m in metas))
            r["src_year"] = "；".join(dict.fromkeys(m["year"] for m in metas))
            r["src_url"] = metas[0]["url"]
            r["role"] = metas[0]["role"]

    # 同源组校验
    nids = {r["nid"] for r in rows}
    for g in SAME:
        for m in g["members"]:
            assert m in nids, (g["gid"], m)

    if a.check:
        print("check ok:", by_table)
        return

    # 1) numeric-inventory
    inv_fields = ["nid", "table", "state", "scope", "part", "garment", "value_text", "value_num", "unit",
                  "tier", "src_id", "src_label", "src_author", "src_year", "family", "role", "src_url", "note"]
    rows_sorted = sorted(rows, key=lambda r: (r["table"], r["nid"]))
    write_csv(os.path.join(HERE, "numeric-inventory.csv"), inv_fields, rows_sorted)

    # 2) provenance
    prov = []
    for sid, m in SRC.items():
        prov.append(dict(src_id=sid, text_family=m["family"], role=m["role"], label=m["label"],
                         author_or_editor=m["author"], issuing_org=m["org"], year=m["year"],
                         upstream=m["upstream"], derivation_evidence=m["proof"], url=m["url"],
                         evidence_grade=m["grade"],
                         verified_this_round="是" if sid in ("S02", "S03", "DN-ROOT", "MZYK", "DLTRAVEL",
                                                              "DN-LUO", "S07", "S08", "DN-DOCIN") else "否（沿用上游复核）"))
    write_csv(os.path.join(HERE, "provenance.csv"),
              ["src_id", "text_family", "role", "label", "author_or_editor", "issuing_org", "year",
               "upstream", "derivation_evidence", "url", "evidence_grade", "verified_this_round"], prov)

    # 3) same-source
    for g in SAME:
        g["n_members"] = len(g["members"]) if g["members"] != [""] else 0
    write_csv(os.path.join(HERE, "same-source.csv"),
              ["gid", "part", "value", "n_members", "members", "extra", "verdict", "proof", "prior_claim", "action"],
              [dict(g, members=" ".join(g["members"])) for g in SAME])

    # 4) independent-count
    write_csv(os.path.join(HERE, "independent-count.csv"),
              ["cid", "part", "scope", "claim", "families", "n_family", "tier", "basis", "note"], INDEP)

    # 5) single-source
    write_csv(os.path.join(HERE, "single-source.csv"),
              ["sid", "part", "claim", "records", "family", "why", "use", "forbid"], SINGLE)

    # 统计
    fams = {}
    for r in rows:
        fams.setdefault(r["family"], []).append(r["nid"])
    print("inventory rows:", len(rows), by_table)
    print("families:", len(fams))
    print("same-source groups:", len(SAME), "independent rows:", len(INDEP), "single rows:", len(SINGLE))
    two_plus = [i["cid"] for i in INDEP if i["tier"] == "2＋"]
    print("2+ rows:", two_plus)
    return rows, by_table, fams


if __name__ == "__main__":
    main()
