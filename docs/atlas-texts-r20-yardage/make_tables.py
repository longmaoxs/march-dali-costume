#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 用料（一套衣服要几尺布）—— 唯一数据源。

四个 CSV 全部由本脚本生成，可离线重算：

    python3 make_tables.py all          # 全部重算
    python3 make_tables.py yardage      # 单表重算
    python3 make_tables.py report       # 生成 verify/report.html

口径（写死在本文件里，不在文档里改）：
1. 原文数字逐字抄，原文没给的幅宽一律不折算，记 "幅宽未注、不折算"。
2. 平方市尺 = 长度(市尺) × 幅宽(市尺)；1 市尺 = 1/3 米 = 33.333 厘米。
3. 折算长度 = 平方市尺 / 目标幅宽。折算一律标 derivation="yes" 并写公式。
4. strict = 0、publishable = 0；只用 evidence_grade（A/B/C）。
"""

import csv
import html
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHI_CM = 100.0 / 3.0  # 1 市尺 = 33.333… 厘米

# 折算目标幅面（尺）。2.7 为基准幅，理由见 formula.md 第三节。
TARGETS = [
    (2.3, "2.3 尺幅（原文与方志均出现的最窄机织幅）"),
    (2.7, "2.7 尺幅（基准幅：原文出现频次最高）"),
    (3.0, "3.0 尺幅（市尺整幅，＝1 米）"),
]
BASE_WIDTH = 2.7

# ---------------------------------------------------------------- 来源台账
# grade：A=档案/方志/政府文件/州县政府页；B=正规媒体、学术论文；C=私人回忆、百科、自媒体
SOURCES = [
    dict(source_id="RS01", name="新兴姑娘河西布", author_publisher="抖音百科（转地方文史稿）",
         type="百科条目", year="2023（页面）", grade="C",
         url="https://m.baike.com/wiki/%E6%96%B0%E5%85%B4%E5%A7%91%E5%A8%98%E6%B2%B3%E8%A5%BF%E5%B8%83/3904197",
         locator_note="「织布机与纺织女」节",
         status="200 直取正文",
         used_for="云南河西布：一个布 2 丈 8 尺、幅宽 1 尺或 1 尺半、刚好够成人衣裤一套"),
    dict(source_id="RS02", name="裤子上的百分数", author_publisher="美篇（作者忆 1960 年代）",
         type="私人回忆", year="未标", grade="C", url="https://www.meipian.cn/5m02rqzz",
         locator_note="第 1 段", status="200 直取正文（同 R20 制作链 S44）",
         used_for="成人一套（上衣＋长裤、套裁）9—10 尺"),
    dict(source_id="RS03", name="“穿”越 40 年昆明人的衣橱“芳华”", author_publisher="云南网",
         type="省媒口述", year="2018-10-04", grade="B",
         url="https://yn.yunnan.cn/system/2018/10/04/030084365.shtml",
         locator_note="正文第 2 节（方先生口述）", status="200（同 R20 制作链 S11）",
         used_for="昆明：做一条裤子 3 尺布、一件衣服 4 尺布"),
    dict(source_id="RS04", name="换泥娃娃的又来了", author_publisher="衡水日报",
         type="地市党报副刊", year="2023-03-07", grade="C",
         url="https://m.hsrb.com.cn/detail/167817335044194.html", locator_note="正文中段",
         status="200 直取正文", used_for="「七尺裤子八尺袄」＝一套 15 尺，每人每年 15 尺布票"),
    dict(source_id="RS05", name="说说当年的供销政策", author_publisher="都市头条（德州·付王庄中心店回忆）",
         type="私人回忆", year="2024-05-14", grade="C",
         url="https://www.zdushi.com/news/show_3613721.html", locator_note="棉布段",
         status="200 直取正文", used_for="一丈六尺半＝七尺裤＋八尺袄＋一尺半鞋"),
    dict(source_id="RS06", name="【我和我的祖国】祖国七十话今昔", author_publisher="武汉大学新闻网",
         type="高校新闻网回忆", year="2019-09-29", grade="C",
         url="https://news.whu.edu.cn/info/1002/55111.htm", locator_note="「衣」节",
         status="200 直取正文", used_for="湖北每人每年 1 丈 4 尺布票，「刚好一套衣服」"),
    dict(source_id="RS07", name="“旧装”换“新颜”：上海旧衣改制的开展与节约实践的形成（1956—1966）",
         author_publisher="万维学术（学术论文转载）", type="学术论文", year="2022-09-22",
         grade="B", url="https://www.wanweixueshu.com/news/detail/18844",
         locator_note="（三）改旧技术的研究和推广 节", status="200 直取正文",
         used_for="1958 年上海骆法福新式裁剪：打破「七尺裤子八尺袄」，12 尺 4 寸做一套中等身材男制服"),
    dict(source_id="RS08", name="【解密档案】“回望河南‘票证经济’”系列之布票", author_publisher="大河网（河南省档案口径）",
         type="省媒档案报道", year="2018-04-10", grade="B",
         url="https://news.dahe.cn/2018/04-10/295047.html", locator_note="正文第 3—4 段",
         status="200 直取正文",
         used_for="北京每人每次 17 尺 3 寸「刚够成人做一套蓝布制服」；哈尔滨 24 尺一套棉衣；南方亚热带城镇 7 尺 4 寸；河南 1961 年 2.9 尺"),
    dict(source_id="RS09", name="过年那些事儿（三）", author_publisher="简书（作者忆 1970 年代）",
         type="私人回忆", year="2019-02-10", grade="C",
         url="https://www.jianshu.com/p/4a3ab03e86da", locator_note="「衣 装」节",
         status="200 直取正文（同 R20 制作链 S45）",
         used_for="身高 1.60 米少年：上衣 6.5 尺、裤 6.6 尺、合计 13.1 尺（4.37 米）；同文另给幅面 2.3 或 2.7 尺"),
    dict(source_id="RS10", name="剪花布 穿新衣 过年啦", author_publisher="嘉善报（浙江日报报业集团·嘉善版）",
         type="县报副刊", year="2021-02-01", grade="C",
         url="https://jsbs.jsxww.cn/h5/html5/2021-02/01/content_117375_12971122.htm",
         locator_note="第 3 段（布店对话）", status="200 直取正文",
         used_for="小孩做一身衣裳：双幅料子 6 尺够、单幅至少 8 尺；手上只有 6 尺 8 寸布票"),
    dict(source_id="RS11", name="上世纪七八十年代服装风潮：时髦莫过“的确良”", author_publisher="中国新闻网",
         type="中新社稿", year="2017-06-09", grade="B",
         url="https://www.chinanews.com.cn/cul/2017/06-09/8246307.shtml", locator_note="正文第 5 段",
         status="200 直取正文（同 R20 制作链 S12）",
         used_for="一件衬衫 7 尺 5 寸、一身棉衣 16 尺；1957 年北京定量 36→24 市尺；童装与五寸以下按实收票"),
    dict(source_id="RS12", name="涨见识！婴儿降生时的六尺布证你见过没？", author_publisher="新浪新闻",
         type="媒体转述档案实物", year="2018-10-13", grade="C",
         url="https://news.sina.cn/sh/2018-10-13/detail-ihmhafir2940719.d.html", locator_note="第 4—5 段",
         status="200 直取正文",
         used_for="70 年代初新生儿补助布票 6 尺；「6 尺布料一般仅能做一件上衣，如果是婴儿的话，一整套衣服加上袜子也是够的」"),
    dict(source_id="RS13", name="江西政报 1959 年第 1 号（总第 182 号）：江西省 1959 年度棉布统销实施方案",
         author_publisher="江西省人民委员会（省商业厅方案，批转件）", type="省级政府公报",
         year="1959", grade="A",
         url="http://jiangxi.gov.cn/jxsrmzf/jxzbn130/1818844298234245120/JEsxBaSu.pdf",
         locator_note="（8）折收布票部分", status="PDF 可下，正文逐字核",
         used_for="收票按幅宽分档：满 4 市尺以上每尺收 2 尺票；1.2—1.6 尺对折收；不足 1.2 尺三尺折一尺"),
    dict(source_id="RS14", name="镇江老布店怀旧", author_publisher="金山网（镇江日报）",
         type="地市党报副刊", year="2020-11-18", grade="C",
         url="https://www.jsw.com.cn/2020/1118/1590942.shtml", locator_note="第 3 段",
         status="200 直取正文",
         used_for="出厂布匹门幅：2.4 尺、2.7 尺、3.2 尺、双幅（常见门幅两倍）；每匹 10 丈"),
    dict(source_id="RS15", name="三明市志 卷二十四 商业·第三章 第二节 针纺织品", author_publisher="福建党史方志网（三明市志）",
         type="地方志", year="1990 年代修", grade="A",
         url="https://data.fjdsfzw.org.cn/upload/Annals/2011/%E4%B8%89%E6%98%8E%E5%B8%82%E5%BF%97/epub/ops/1610.htm",
         locator_note="棉布统购统销 表", status="200 直取正文",
         used_for="1969.1—1983 不分城乡每人年定量 14.5 市尺（县级方志口径）"),
    dict(source_id="RS16", name="为什么说布票是中国人心中新时代的文化记忆", author_publisher="喜马拉雅问答（UGC）",
         type="UGC", year="未标", grade="C", url="https://m.ximalaya.com/ask/a21393650",
         locator_note="正文第 2 段", status="200（同 R20 制作链 S13）",
         used_for="云南「不分大人小孩，每年每人一丈五尺七寸」（15.7 尺）"),
    dict(source_id="RS17", name="云南省第一个五年计划的编制与实施（省档案局公布档案之五）",
         author_publisher="云南网（省档案局）", type="档案公布", year="2021-07-17", grade="A",
         url="https://m.yunnan.cn/system/2021/07/17/031559419.shtml", locator_note="正文",
         status="200（同 R20 制作链 S05）",
         used_for="1952 年云南人均年消费棉布 10.11 市尺"),
    dict(source_id="RS18", name="甸南白族新娘装及其特点", author_publisher="鹤庆县人民政府",
         type="县政府文化页", year="2020-08-28", grade="A",
         url="https://www.heqing.gov.cn/hqxrmzf/c102552/pc/content/1982704327012225024/content_1982704327012225024.html",
         locator_note="上衣／围腰段", status="200 直取正文",
         used_for="新娘装部件尺寸（厘米）：围腰长 72、上口 72、下口 96、镶边 16；方巾边长 43；袖套 22×25——**无整件用布尺数**"),
    dict(source_id="RS19", name="中国青海省西宁市周辺農村における漢民族の喪服習俗",
         author_publisher="国学院大学『国学院雑誌』125-5", type="学术论文（日文）",
         year="2024", grade="B",
         url="https://k-rain.repo.nii.ac.jp/record/2000397/files/kokugakuinzasshi_125_05_005.pdf",
         locator_note="葬礼と喪服 节", status="PDF 可下，日文原文引",
         used_for="孝衣：横 140cm、纵 7 尺；孝帽：男 2.3 尺、女近亲 7 尺、女疏远 3.5 尺（幅 140cm）"),
    dict(source_id="RS20", name="一场乡村白事的变革", author_publisher="重庆市农业农村委员会（转载媒体报道）",
         type="政府网站转载", year="2022-11-08", grade="B",
         url="http://nyncw.cq.gov.cn/zwxx_161/ywxx/202211/t20221108_11273324.html", locator_note="第四步 吊唁",
         status="200 直取正文", used_for="白布通常 100 尺一卷，一场大葬礼用两三卷（孝布总用量，非「一套」）"),
    dict(source_id="RS21", name="库内既有记述：云龙黑布帕（docs/branches-report.md；原句待补 E-L010）",
         author_publisher="本项目库内台账", type="库内二次记述", year="2026-12", grade="C",
         url="docs/branches-report.md", locator_note="云龙黑布帕条",
         status="库内文件；E-L010 摘记标「原句待补」，故按 C 级待核处理",
         used_for="黑布帕长二丈四尺、宽一尺（1 尺幅在州内的实物级线索）"),
    dict(source_id="RS22", name="我们这代老知青与共和国同龄之见闻", author_publisher="美篇",
         type="私人回忆", year="2024-08-26", grade="C", url="https://www.meipian.cn/569g2050",
         locator_note="布票定量段", status="200 直取正文",
         used_for="大人每年 17.3 尺；按「七尺裤子八尺袄」算，每人每年只能添一身"),
    dict(source_id="RS23", name="天翻地覆六十年（孟凡生回忆录 97）人民生活水平的提高",
         author_publisher="美篇", type="私人回忆", year="2025-12-04", grade="C",
         url="https://www.meipian.cn/5iatniga", locator_note="第 1—2 段", status="200 直取正文",
         used_for="50 年代 16 尺 / 60 年代 20 尺 / 70 年代 26 尺；结婚、丧葬的嫁衣孝衣有补助布票"),
    dict(source_id="RS24", name="武汉票证：计划经济时期市民生活记忆 第四章 第一节 布票",
         author_publisher="武汉地方志数字方志馆", type="地方志", year="当代编纂", grade="A",
         url="http://szfzg.wuhan.gov.cn/book/dfz/bookread/id/1041/category_id/390920.html",
         locator_note="正文第 2 段", status="200 直取正文",
         used_for="1962 年武汉市第一商业局印多种特殊布票，主要用于新生婴儿补助和结婚补助"),
]

# ---------------------------------------------------------------- 原文栏
# width_given: yes = 原文给了幅宽；no = 幅宽未注（不折算）
# cut_mode: 套裁 / 分件 / 单件 / 未注
YARD = [
    dict(yard_id="LY20-01", outfit="成人衣裤一套（云南河西土布）", region="云南·通海（旧河西县）",
         period="民国—1950 年代", scope="整套", length_text="一个布＝长约二丈八尺（约 9.33 米）",
         len_min=28.0, len_max=28.0, width_text="幅宽 1 尺（约 0.33 米）或 1 尺半（0.5 米）",
         widths=[1.0, 1.5], width_given="yes", cut_mode="未注",
         quote="据河西老人说，一个布即为一匹布(或一件布)，一个河西布，长约二丈八尺(约9.33米)，幅宽1尺(约0.33米)或一尺半(0.5米)。一个布刚好够缝制成人衣裤一套。",
         source_id="RS01", locator="「织布机与纺织女」节", evidence_grade="C",
         note="三说里唯一同时给出长度与幅宽的一条；「刚好够一套」是原话，不是我的推算"),
    dict(yard_id="LY20-02", outfit="成人一套（上衣＋长裤）", region="非大理（作者家乡）",
         period="1960 年代", scope="整套", length_text="9 尺～10 尺（高胖 10 尺以上）",
         len_min=9.0, len_max=10.0, width_text="未注", widths=[], width_given="no",
         cut_mode="套裁",
         quote="而成人作一套衣服（上衣+长裤、套裁）需9尺~10尺布；高、胖的人需10尺以上。",
         source_id="RS02", locator="第 1 段", evidence_grade="C",
         note="明确写了「套裁」——两件排在一块布上，这是 9—10 尺能成立的前提"),
    dict(yard_id="LY20-03", outfit="上衣＋长裤（分作两件买布）", region="云南·昆明",
         period="1970 年代", scope="分件合计", length_text="裤 3 尺、衣 4 尺，合计 7 尺",
         len_min=7.0, len_max=7.0, width_text="未注", widths=[], width_given="no",
         cut_mode="分件",
         quote="通常做一条裤子要3尺布，一件衣服则要4尺布。",
         source_id="RS03", locator="正文第 2 节（方先生口述）", evidence_grade="B",
         note="省内唯一一条把上衣、裤子分开报数的原文；与 LY20-02 的 9—10 尺差 2—3 尺，原文均未给幅宽"),
    dict(yard_id="LY20-04", outfit="成人一套（上衣＋长裤）", region="河北（衡水）",
         period="计划经济时期", scope="整套", length_text="七尺裤子八尺袄＝15 尺",
         len_min=15.0, len_max=15.0, width_text="未注", widths=[], width_given="no",
         cut_mode="未注",
         quote="那时候穿衣买布要用布票，按照成人的尺寸丈量，做一身衣服所用布料大约是“七尺裤子八尺袄”，所以每人每年配发15尺布票。",
         source_id="RS04", locator="正文中段", evidence_grade="C",
         note="北方通行口径；同句把「一套 15 尺」与「每人每年 15 尺定量」直接挂钩"),
    dict(yard_id="LY20-05", outfit="成人一套＋一双鞋", region="山东（德州）",
         period="计划经济时期", scope="整套＋鞋", length_text="一丈六尺半＝七尺裤＋八尺袄＋一尺半鞋",
         len_min=16.5, len_max=16.5, width_text="未注", widths=[], width_given="no",
         cut_mode="分件",
         quote="棉布是凭布票购买，每人每年一丈六尺半布票，是根据成年人每人每年一身衣服核算的，七尺褲子八尺袄，余下的一尺半布可做一双鞋。",
         source_id="RS05", locator="棉布段", evidence_grade="C",
         note="原文「褲」字照录；这条说明「一套」的口径里常把鞋算进去，与 LY20-04 的 15 尺互校"),
    dict(yard_id="LY20-06", outfit="成人一套（按年度定量折算）", region="湖北",
         period="计划经济时期", scope="整套", length_text="1 丈 4 尺＝14 尺，「刚好一套衣服」",
         len_min=14.0, len_max=14.0, width_text="未注", widths=[], width_given="no",
         cut_mode="未注",
         quote="比如湖北大约是每人1年1丈4尺布票，刚好一套衣服，而下半年出生的小孩儿就只发七尺布票。",
         source_id="RS06", locator="「衣」节", evidence_grade="C",
         note="「刚好一套」是原文判断；与南方 7 尺 4 寸（RS08）对照，可见各省口径相差一倍"),
    dict(yard_id="LY20-07", outfit="男制服一套（省料裁剪）", region="上海",
         period="1958", scope="整套", length_text="12 尺 4 寸",
         len_min=12.4, len_max=12.4, width_text="未注", widths=[], width_given="no",
         cut_mode="紧密排料（原文）",
         quote="骆法福最先创造新式裁剪法，他打破了“七尺裤子八尺袄”的老规矩，只用12尺4寸布就做成一套中等身材的男制服。",
         source_id="RS07", locator="（三）改旧技术的研究和推广 节", evidence_grade="B",
         note="这条证明「尺数」随排料法变化：同一套衣服可从 15 尺压到 12.4 尺，与幅宽是两套独立变量"),
    dict(yard_id="LY20-08", outfit="成人一套蓝布制服", region="北京",
         period="1950s—60s", scope="整套", length_text="17 尺 3 寸",
         len_min=17.3, len_max=17.3, width_text="未注", widths=[], width_given="no",
         cut_mode="未注",
         quote="比如北京市每人每次发放１７尺３寸布票，刚够成人做一套蓝布制服。",
         source_id="RS08", locator="正文第 4 段", evidence_grade="B",
         note="三组数字里最高的一个「一套」；同一段还给出哈尔滨 24 尺一套棉衣、南方亚热带城镇 7 尺 4 寸"),
    dict(yard_id="LY20-09", outfit="棉衣一套（冬装）", region="哈尔滨",
         period="1950s—60s", scope="整套", length_text="24 尺",
         len_min=24.0, len_max=24.0, width_text="未注", widths=[], width_given="no",
         cut_mode="未注",
         quote="北方冬季漫长又严寒的哈尔滨市，每人每次２４尺布票，可做一套棉衣。",
         source_id="RS08", locator="正文第 4 段", evidence_grade="B",
         note="棉衣＝面＋里＋絮，与单衣不是一个口径；列此条是为了说明「套型」本身也在变"),
    dict(yard_id="LY20-10", outfit="少年一身（上衣＋裤）", region="北方（作者家乡）",
         period="1970 年代", scope="分件合计", length_text="上衣 6.5 尺＋裤 6.6 尺＝13.1 尺（4.37 米）",
         len_min=13.1, len_max=13.1, width_text="同文另段：多为 2.3 尺或 2.7 尺幅面",
         widths=[2.3, 2.7], width_given="yes", cut_mode="分件",
         quote="若用一个身高1.60米的少年来作参照，做一件上衣需要6.5尺（2.17米），裤子：6.6尺=2.2米的布，一套衣服总计：4.37米",
         source_id="RS09", locator="「衣 装」节", evidence_grade="C",
         note="幅宽与长度出自同一文的不同段落，属「同一作者口径」，不是同一条原文同时给两项——已在 width-conversion 标为同源推定"),
    dict(yard_id="LY20-11", outfit="小孩一身衣裳", region="浙江·嘉善",
         period="计划经济时期", scope="整套（童装）", length_text="双幅 6 尺够；单幅至少 8 尺",
         len_min=6.0, len_max=8.0, width_text="双幅 / 单幅（具体尺数未注）", widths=[],
         cut_mode="未注", width_given="ratio",
         quote="售货员将我一打量，说：“本来双幅的料子六尺就够了，可是过年了，剪布人多，双幅的没货了，单幅的至少八尺。”",
         source_id="RS10", locator="第 3 段（布店对话）", evidence_grade="C",
         note="**本目录最关键的一条对照**：同一件小衣服，双幅 6 尺、单幅 8 尺——柜台自己按幅宽换算，6:8 即幅宽比 4:3"),
    dict(yard_id="LY20-12", outfit="一件衬衫（单件）", region="北京",
         period="1957", scope="单件上衣", length_text="7 尺 5 寸",
         len_min=7.5, len_max=7.5, width_text="未注", widths=[], width_given="no",
         cut_mode="单件",
         quote="24市尺是什么概念？一件衬衫做下来要7尺5寸布、一身棉衣要16尺布……",
         source_id="RS11", locator="正文第 5 段", evidence_grade="B",
         note="单件上衣的尺数竟与昆明「一套 7 尺」相当——再次说明单看尺数无法判大小"),
    dict(yard_id="LY20-13", outfit="一身棉衣（冬装）", region="北京",
         period="1957", scope="整套", length_text="16 尺",
         len_min=16.0, len_max=16.0, width_text="未注", widths=[], width_given="no",
         cut_mode="未注",
         quote="一件衬衫做下来要7尺5寸布、一身棉衣要16尺布",
         source_id="RS11", locator="正文第 5 段", evidence_grade="B",
         note="与哈尔滨 24 尺（LY20-09）同属棉衣口径，差 8 尺，可能含絮片与里布幅差"),
    dict(yard_id="LY20-14", outfit="婴儿一整套（含袜）", region="全国（作者所在城市）",
         period="1970 年代初", scope="童装整套", length_text="6 尺",
         len_min=6.0, len_max=6.0, width_text="未注", widths=[], width_given="no",
         cut_mode="未注",
         quote="通常6尺布料一般仅能做一件上衣，如果是婴儿的话，一整套衣服加上袜子也是够的。",
         source_id="RS12", locator="第 5 段", evidence_grade="C",
         note="同段给「70 年代初第一、二胎补助布票 6 尺」；成人一件上衣＝婴儿全套，可作童装的量级锚"),
    dict(yard_id="LY20-15", outfit="黑布帕一件（头帕）", region="云南·云龙（库内记述）",
         period="20 世纪", scope="单件头帕", length_text="长二丈四尺", len_min=24.0, len_max=24.0,
         width_text="宽一尺", widths=[1.0], width_given="yes", cut_mode="单件",
         quote="头巾长二丈四尺、宽一尺，两端编网状纹、留二尺长须",
         source_id="RS21", locator="库内 docs/branches-report.md 云龙黑布帕条", evidence_grade="C",
         note="库内二次记述，E-L010 摘记仍标「原句待补」，故只作 1 尺幅在州内存在的线索，不作实物测量"),
    dict(yard_id="LY20-16", outfit="孝衣一件", region="青海·西宁（汉族，对照）",
         period="当代民族志", scope="单件孝衣", length_text="纵 7 尺",
         len_min=7.0, len_max=7.0, width_text="横 140cm（≈4.2 尺）", widths=[4.2], width_given="yes",
         cut_mode="单件（对折中缝）",
         quote="孝衣は横が140cm、縦が7尺の綿布を用意し、縦半分に折って前面の真ん中を裂いてつくる。",
         source_id="RS19", locator="葬礼と喪服 节", evidence_grade="B",
         note="日文原文；中文译：孝衣需横 140cm、纵 7 尺的棉布，对折后前中剪开。州外对照，非白族"),
    dict(yard_id="LY20-17", outfit="孝帽一顶（男性）", region="青海·西宁（汉族，对照）",
         period="当代民族志", scope="单件孝帽", length_text="2.3 尺",
         len_min=2.3, len_max=2.3, width_text="布幅 140cm（≈4.2 尺）", widths=[4.2], width_given="yes",
         cut_mode="单件",
         quote="男性の孝帽に使う布の長さはすべて2.3尺である。",
         source_id="RS19", locator="葬礼と喪服 节", evidence_grade="B",
         note="中文译：男性孝帽用布长度一律 2.3 尺"),
    dict(yard_id="LY20-18", outfit="孝帽一顶（女性近亲）", region="青海·西宁（汉族，对照）",
         period="当代民族志", scope="单件孝帽", length_text="7 尺",
         len_min=7.0, len_max=7.0, width_text="布幅 140cm（≈4.2 尺）", widths=[4.2], width_given="yes",
         cut_mode="单件",
         quote="死者の近親である女性の孝帽に使う布の長さは7尺、疎遠な女性の孝帽の布は3.5尺である。",
         source_id="RS19", locator="葬礼と喪服 节", evidence_grade="B",
         note="中文译：死者近亲女性孝帽用布 7 尺，疏远女性 3.5 尺"),
    dict(yard_id="LY20-19", outfit="孝帽一顶（女性疏远）", region="青海·西宁（汉族，对照）",
         period="当代民族志", scope="单件孝帽", length_text="3.5 尺",
         len_min=3.5, len_max=3.5, width_text="布幅 140cm（≈4.2 尺）", widths=[4.2], width_given="yes",
         cut_mode="单件",
         quote="死者の近親である女性の孝帽に使う布の長さは7尺、疎遠な女性の孝帽の布は3.5尺である。",
         source_id="RS19", locator="葬礼と喪服 节", evidence_grade="B",
         note="同句后段；孝服按亲疏分等，长度从 2.3 到 7 尺，本就不是「一套」的量"),
    dict(yard_id="LY20-20", outfit="一场葬礼的孝布总量", region="重庆（乡村）",
         period="2022 报道（回溯 2003 前后）", scope="非套型（总量）", length_text="白布 100 尺/卷，一场两三卷",
         len_min=200.0, len_max=300.0, width_text="未注", widths=[], width_given="no",
         cut_mode="—",
         quote="白布通常100尺一卷，一场声势浩大的葬礼有时要用两三卷白布。",
         source_id="RS20", locator="第四步 吊唁", evidence_grade="B",
         note="孝布是「按人扯几尺」而非按套裁；列此条以说明孝服无法用「一套几尺」建模"),
]

# 半可折算：单元比例推定（LY20-11 双幅 6 尺 / 单幅 8 尺）
RATIO_ROWS = [
    dict(conv_id="WC20-R01", yard_id="LY20-11", basis="双幅 6 尺 ≡ 单幅 8 尺（原文对照）",
         assume_width=2.7, derived_double_width=3.6,
         formula="设单幅＝2.7 尺（基准幅）→ 双幅＝2.7×8/6＝3.6 尺；面积 A＝6×3.6＝8×2.7＝21.6 平方市尺",
         area=21.6,
         note="只用原文的 6:8 比例与「单幅＝2.7 尺」这一假设；3.6 尺的双幅值是我推的，不是原文"),
]

# ---------------------------------------------------------------- 布票旁证
TICKETS = [
    dict(check_id="TC20-01", region="云南省", quota_chi=15.7, quota_text="每人每年一丈五尺七寸（不分大人小孩）",
         year="未标", source_id="RS16", grade="C",
         note="UGC 来源，未标年份与文件；仅作旁证"),
    dict(check_id="TC20-02", region="云南省", quota_chi=10.11, quota_text="1952 年人均年消费棉布 10.11 市尺（消费量，非定量）",
         year="1952", source_id="RS17", grade="A",
         note="购买力基线：不足一套（9—10 尺）刚好等于一年全部用布"),
    dict(check_id="TC20-03", region="北京市（城市口径）", quota_chi=24.0, quota_text="城市居民、大中学生全年定量 36→24 市尺",
         year="1957", source_id="RS11", grade="B", note="州外对照"),
    dict(check_id="TC20-04", region="北京市", quota_chi=17.3, quota_text="每人每次 17 尺 3 寸，「刚够成人做一套蓝布制服」",
         year="1950s—60s", source_id="RS08", grade="B", note="票额与「一套」原文直接对齐"),
    dict(check_id="TC20-05", region="哈尔滨市", quota_chi=24.0, quota_text="24 尺，可做一套棉衣",
         year="1950s—60s", source_id="RS08", grade="B",
         verdict="口径不同：24 尺是棉衣（面＋里＋絮），不与单衣 9—10 尺/套 对计",
         note="冬装口径"),
    dict(check_id="TC20-06", region="南方亚热带城镇", quota_chi=7.4, quota_text="每人每次 7 尺 4 寸",
         year="1950s—60s", source_id="RS08", grade="B",
         verdict="按 9—10 尺/套 判为不相容；但与昆明 7 尺/套 相容——南方「一套」的口径本身就更省，正是本目录要解释的现象",
         note="与昆明「裤 3＋衣 4＝7 尺」几乎重合（7.4 vs 7.0）"),
    dict(check_id="TC20-07", region="河南省", quota_chi=2.9, quota_text="不分城乡每人 2.9 市尺；职工与学生 3 市尺",
         year="1961-10", source_id="RS08", grade="B", note="困难时期下限，只够大裤衩"),
    dict(check_id="TC20-08", region="河北省", quota_chi=15.0, quota_text="每人每年 15 尺，按「七尺裤子八尺袄」核算",
         year="计划经济时期", source_id="RS04", grade="C", note="定量本身即按一套核"),
    dict(check_id="TC20-09", region="山东省（德州）", quota_chi=16.5, quota_text="每人每年一丈六尺半＝裤 7＋袄 8＋鞋 1.5",
         year="计划经济时期", source_id="RS05", grade="C", note="含鞋"),
    dict(check_id="TC20-10", region="福建省三明市", quota_chi=14.5, quota_text="不分城乡每人年定量 14.5 市尺",
         year="1969.1—1983", source_id="RS15", grade="A", note="唯一的方志级定量，且跨 14 年稳定"),
    dict(check_id="TC20-11", region="湖北省", quota_chi=14.0, quota_text="每人每年 1 丈 4 尺，「刚好一套衣服」",
         year="计划经济时期", source_id="RS06", grade="C", note="票额＝一套"),
    dict(check_id="TC20-12", region="全国（婴儿补助）", quota_chi=6.0, quota_text="70 年代初第一、二胎补助布票 6 尺",
         year="1970 年代", source_id="RS12", grade="C",
         verdict="不与成人一套对计；在童装口径内（婴儿整套 6 尺）恰好相容，1.0 套",
         note="与「婴儿整套 6 尺」同数，童装票源在此"),
    dict(check_id="TC20-13", region="武汉市（结婚补助）", quota_chi=None,
         quota_text="1962 年市第一商业局印多种特殊布票，主要用于新生婴儿补助和结婚补助",
         year="1962", source_id="RS24", grade="A", note="新娘装的票源制度旁证（未给尺数）"),
    dict(check_id="TC20-14", region="全国（折收规则）", quota_chi=None,
         quota_text="幅宽满 4 市尺以上每尺收 2 尺布票；1.2—1.6 尺对折收；不足 1.2 尺三尺折一尺",
         year="1959", source_id="RS13", grade="A",
         note="**制度层证据**：票按幅宽分档收，官方自己就把「尺数」与「幅宽」绑成一个量"),
    dict(check_id="TC20-15", region="全国（年代概数）", quota_chi=16.0,
         quota_text="50 年代每人 16 尺、60 年代 20 尺、70 年代 26 尺（作者记忆，河北）",
         year="1950s—70s", source_id="RS23", grade="C", note="量级参照，非档案"),
]


# ---------------------------------------------------------------- 折算
def fmt(x):
    if x is None:
        return ""
    return ("%.2f" % x).rstrip("0").rstrip(".") if isinstance(x, float) else str(x)


def build_yardage():
    cols = ["yard_id", "outfit", "region", "period", "scope", "length_text", "len_min_chi",
            "len_max_chi", "width_text", "widths_chi", "width_given", "cut_mode",
            "quote", "source_id", "locator", "evidence_grade", "note"]
    rows = []
    for r in YARD:
        rows.append([
            r["yard_id"], r["outfit"], r["region"], r["period"], r["scope"], r["length_text"],
            fmt(r["len_min"]), fmt(r["len_max"]), r["width_text"],
            "|".join(fmt(w) for w in r["widths"]), r["width_given"], r["cut_mode"],
            r["quote"], r["source_id"], r["locator"], r["evidence_grade"], r["note"],
        ])
    return cols, rows


def build_width_conversion():
    cols = ["conv_id", "yard_id", "basis", "length_chi", "width_chi", "area_sq_chi",
            "target_width_chi", "converted_length_chi", "derivation", "formula", "assumptions", "note"]
    rows, n = [], 0
    for r in YARD:
        if r["width_given"] == "yes":
            for w in r["widths"]:
                for L in {r["len_min"], r["len_max"]}:
                    n += 1
                    area = round(L * w, 2)
                    for tw, tlabel in TARGETS:
                        n += 1
                        cl = round(area / tw, 2)
                        rows.append([
                            "WC20-%03d" % n, r["yard_id"],
                            "%s × 幅宽 %s 尺" % (fmt(L), fmt(w)), fmt(L), fmt(w), fmt(area),
                            fmt(tw), fmt(cl), "yes",
                            "A = %s×%s = %s 平方市尺；L' = A ÷ %s = %s 尺" % (fmt(L), fmt(w), fmt(area), fmt(tw), fmt(cl)),
                            "原文幅宽 %s 尺、长度 %s 尺均照录；%s 只为换算基准" % (fmt(w), fmt(L), tlabel),
                            "" if tw != BASE_WIDTH else "基准幅结果",
                        ])
        elif r["width_given"] == "ratio":
            pass
        else:
            n += 1
            rows.append([
                "WC20-%03d" % n, r["yard_id"], "原文只给长度，未给幅宽", fmt(r["len_min"]),
                "", "", "", "", "no",
                "—", "—",
                "幅宽未注、不折算",
            ])
    # 比例推定行（LY20-11）
    for rr in RATIO_ROWS:
        n += 1
        rows.append([
            rr["conv_id"], rr["yard_id"], rr["basis"], "6 / 8", "—", fmt(rr["area"]),
            "2.7", "8", "yes", rr["formula"],
            "单幅=2.7 尺为假设（原文只说「单幅」，未给数）", rr["note"],
        ])
    # 未注幅宽的折算补充说明行（LY20-11 已在原文栏）
    return cols, rows


def build_by_outfit():
    cols = ["outfit_id", "outfit", "components", "source_rows", "original_range_chi",
            "converted_range_chi", "base_width_chi", "local_dali_rows", "status", "note"]
    rows = [
        ["BO20-01", "日常女装一套（上衣＋长裤）", "上衣、宽腰大裆长裤", "LY20-02 / LY20-03 / LY20-01",
         "7—10 尺", "9.3—12.2 尺（由 LY20-01 折算）", "2.3—3.0", "0",
         "有数但全是外地原文；大理本地 0",
         "LY20-01 的 28 平方市尺 → 3.0 尺幅 9.33 尺、2.7 尺幅 10.37 尺、2.3 尺幅 12.17 尺，落在 LY20-02 的 9—10 尺区间内。LY20-03 的 7 尺幅宽未注，不参与折算"],
        ["BO20-02", "新娘装全套（围腰＋头帕＋比甲）", "帽/围腰/方巾/上衣（衬衣＋长衣＋坎肩）/裤/扎脚带/绣花鞋",
         "LY20-* 无", "0", "0（折算亦不可行）", "—", "0",
         "零原文，零折算",
         "只有鹤庆甸南的部件厘米尺寸（RS18：围腰长 72、上口 72、下口 96；方巾 43；袖套 22×25），没有一件给出「用布几尺」，也没有裁片排料图；由厘米尺寸反推用布需假设排料与损耗率，不做"],
        ["BO20-03", "男装一套", "上衣＋长裤（含长衫/对襟两制）", "LY20-06 / LY20-07 / LY20-04 / LY20-05 / LY20-08",
         "12.4—17.3 尺", "0（折算不可行）", "—", "0",
         "原文有区间，折算全断在「幅宽未注」",
         "5 条原文全部未注幅宽，按口径一律不折。省料裁剪（12.4 尺）与宽幅老规矩（15—17.3 尺）的差，主要来自排料，不是幅宽"],
        ["BO20-04", "孝服一套", "孝衣、孝帽（按亲疏分等）", "LY20-16/17/18/19（青海汉族对照）；LY20-20（孝布总量）",
         "0（白族/云南）；旁证 2.3—7 尺/件", "10.9 尺（仅孝衣，折 2.7 尺幅）", "2.7", "0",
         "本地零原文；旁证可折算",
         "LY20-16 孝衣 7 尺×4.2 尺＝29.4 平方市尺 → 2.7 尺幅 10.89 尺。孝帽按亲疏 2.3/3.5/7 尺，本就不是「一套」。白族孝服一条没有"],
        ["BO20-05", "童装一套", "上衣＋裤（婴儿另含袜）", "LY20-14 / LY20-11",
         "6—8 尺", "8 尺（2.7 尺幅，21.6 平方市尺）", "2.7", "0",
         "有数（外地），折算带假设",
         "LY20-14 婴儿整套 6 尺、幅宽未注 → 不折算；LY20-11 双幅 6 尺≡单幅 8 尺，设单幅 2.7 尺则面积 21.6 平方市尺，回折 2.7 尺幅即 8 尺。白族童装 0 条"],
    ]
    return cols, rows


def build_ticket_crosscheck():
    cols = ["check_id", "region", "quota_chi", "quota_text", "year", "source_id", "grade",
            "suits_per_year_9chi", "suits_per_year_10chi", "compatible_with_9_10", "note"]
    rows = []
    for t in TICKETS:
        q = t["quota_chi"]
        if t.get("verdict"):
            rows.append([t["check_id"], t["region"], fmt(q) if q is not None else "", t["quota_text"],
                         t["year"], t["source_id"], t["grade"],
                         "%.2f" % (q / 9.0) if q else "", "%.2f" % (q / 10.0) if q else "",
                         t["verdict"], t["note"]])
            continue
        if q is None:
            s9 = s10 = "不可算（原文未给尺数）"
            verdict = "间接"
        else:
            s9 = "%.2f" % (q / 9.0)
            s10 = "%.2f" % (q / 10.0)
            lo = q / 10.0
            if lo >= 1.0:
                verdict = "相容：一年定量够 %s—%s 套" % (s10, s9)
            else:
                verdict = "不相容：一年定量不足一套（%s 套）" % s10
        rows.append([t["check_id"], t["region"], fmt(q) if q is not None else "", t["quota_text"],
                     t["year"], t["source_id"], t["grade"], s9, s10, verdict, t["note"]])
    return cols, rows


def build_sources():
    cols = ["source_id", "name", "author_publisher", "type", "year", "grade", "url",
            "locator_note", "status", "used_for"]
    rows = [[s["source_id"], s["name"], s["author_publisher"], s["type"], s["year"], s["grade"],
             s["url"], s["locator_note"], s["status"], s["used_for"]] for s in SOURCES]
    return cols, rows


# ---------------------------------------------------------------- 写出
def write_csv(name, cols, rows):
    path = os.path.join(HERE, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)
    print("%-24s %2d 列 × %3d 行" % (name, len(cols), len(rows)))
    return path


TABLES = {
    "sources": build_sources,
    "yardage": build_yardage,
    "width-conversion": build_width_conversion,
    "by-outfit": build_by_outfit,
    "ticket-crosscheck": build_ticket_crosscheck,
}


def check(cols, rows, ncol):
    assert len(cols) == ncol, (cols, ncol)
    for r in rows:
        assert len(r) == ncol, (len(r), ncol, r)
    return True


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what == "report":
        build_report()
        return
    names = list(TABLES) if what == "all" else [what]
    for n in names:
        cols, rows = TABLES[n]()
        check(cols, rows, len(cols))
        if n in ("yardage", "sources", "width-conversion", "by-outfit", "ticket-crosscheck"):
            write_csv(n + ".csv", cols, rows)
    if what in ("all", "report"):
        build_report()


# ---------------------------------------------------------------- 报告
CSS = """
:root{--ink:#1b1b1b;--mut:#6b6b6b;--line:#ddd;--bg:#faf9f6;--acc:#8a1c1c}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.65 -apple-system,"PingFang SC","Songti SC",serif}
.wrap{max-width:1180px;margin:0 auto;padding:32px 20px 64px}
h1{font-size:26px;line-height:1.3;margin:0 0 6px}
h2{font-size:19px;margin:36px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:16px;margin:22px 0 6px}
.sub{color:var(--mut);font-size:13px;margin:0 0 20px}
p{margin:8px 0}
table{border-collapse:collapse;width:100%;font-size:12.5px;background:#fff}
th,td{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}
th{background:#f1efe9;font-weight:600;white-space:nowrap}
td:first-child,th:first-child{white-space:nowrap}
td.num{text-align:right;font-variant-numeric:tabular-nums}
code{background:#f1efe9;padding:1px 4px;border-radius:3px;font-size:12px}
.scroll{overflow-x:auto}
.kpi{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 4px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:6px;padding:8px 12px;font-size:13px}
.kpi b{color:var(--acc);font-size:16px}
.q{color:#333}
@media (max-width:700px){
 .wrap{padding:20px 14px 48px}
 h1{font-size:21px}
 table{width:auto;min-width:100%}
 th,td{padding:5px 7px;min-width:72px}
 td.long{min-width:260px}
}
"""


def _table(cols, rows, numcols=()):
    out = ['<div class="scroll"><table><thead><tr>']
    out += ["<th>%s</th>" % html.escape(c) for c in cols]
    out.append("</tr></thead><tbody>")
    for r in rows:
        out.append("<tr>")
        for i, c in enumerate(r):
            parts = []
            if i in numcols:
                parts.append("num")
            if len(str(c)) > 60:
                parts.append("long")
            cls = (' class="%s"' % " ".join(parts)) if parts else ""
            out.append("<td%s>%s</td>" % (cls, html.escape(str(c))))
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def build_report():
    yc, yr = build_yardage()
    wc, wr = build_width_conversion()
    bc, br = build_by_outfit()
    tc, tr = build_ticket_crosscheck()
    sc, sr = build_sources()
    n_conv = sum(1 for r in wr if r[8] == "yes")
    n_skip = sum(1 for r in wr if r[8] == "no")
    h = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         '<title>R20 用料：一套衣服要几尺布</title><style>%s</style></head><body><div class="wrap">' % CSS]
    h.append("<h1>R20 用料：一套衣服要几尺布</h1>")
    h.append('<p class="sub">docs/atlas-texts-r20-yardage · 2026-12-26 · 只计净新 · strict=0 · publishable=0</p>')
    h.append('<div class="kpi"><div>原文 <b>%d</b> 条</div><div>折算 <b>%d</b> 条</div>'
             '<div>幅宽未注不折算 <b>%d</b> 条</div><div>来源 <b>%d</b> 条</div>'
             '<div>套型 <b>5</b> 个</div></div>' % (len(yr), n_conv, n_skip, len(sr)))
    h.append("<h2>一、一句话结论</h2><p>三组数字不打架：三组各自记的都是<strong>长度</strong>，而布料是按<strong>面积</strong>论的。"
             "28 尺 ×1 尺幅＝28 平方市尺，折成 2.7 尺幅是 10.37 尺、3.0 尺幅是 9.33 尺——正好落进「一套 9—10 尺」。"
             "另一头，28 尺 ×1.5 尺幅＝42 平方市尺，折 2.7 尺幅是 15.56 尺，恰好对上北方「七尺裤子八尺袄」的 15 尺。"
             "同一个「一个布」，按两种幅宽读，分别落在两套民间口径上。</p>")
    h.append("<h2>二、原文栏（逐条照录，含幅宽与是否套裁）</h2>")
    h.append(_table(yc, yr, numcols=(6, 7)))
    h.append("<h2>三、幅面折算表（derivation，推定不入原文栏）</h2>")
    h.append('<p class="sub">A＝长度×幅宽（平方市尺）；L′＝A÷目标幅宽。幅宽未注的一律记「幅宽未注、不折算」。</p>')
    h.append(_table(wc, wr, numcols=(3, 4, 5, 6, 7)))
    h.append("<h2>四、逐套型（原文区间 / 折算区间）</h2>")
    h.append(_table(bc, br))
    h.append("<h2>五、布票旁证</h2>")
    h.append(_table(tc, tr, numcols=(2, 7, 8)))
    h.append("<h2>六、来源台账</h2>")
    h.append(_table(sc, sr))
    h.append("</div></body></html>")
    path = os.path.join(HERE, "verify", "report.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join(h))
    print("verify/report.html 已生成（%d 表）" % 5)


if __name__ == "__main__":
    main()
