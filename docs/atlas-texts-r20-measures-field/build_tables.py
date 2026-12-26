# -*- coding: utf-8 -*-
"""R20 实测专攻：孝布长宽 / 围腰宽 / 新娘装全套用料（第一手专轮）。

用法：
    python3 build_tables.py mourning   # mourning-firsthand.csv
    python3 build_tables.py apron      # apron-widths.csv
    python3 build_tables.py bridal     # bridal-yardage.csv
    python3 build_tables.py candidates # candidates.csv
    python3 build_tables.py all

口径：
  * 只计数值出自原文的记录；写成“一块白布”“长白布”的一律不进主表（进 candidates 或直接弃）。
  * 原文未写清裁衣尺／市尺 → chi_unit_evidence 一律 unknown，并在 note 写明 35.5 与 33.33 两种可能值的差，
    不选一个、不在表内折算。
  * strict=0、publishable=0，只用 evidence_grade。
  * 只计净新：上一路 atlas-texts-r20-dimensions-v2 已收的条目（M01／M02 剑川六尺八尺、M03 马登三尺五、
    E01 鹤庆“方方二尺四”、G01 河西一匹一套、G03 布票一丈五尺七寸、G06 甸南件数工时）不再计数，
    仅在 README 里作对照提及。
"""
import csv
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 来源登记
SRC = {
    "N01": ("大理白族人生礼仪服饰初探（学术论文 PDF 转载）",
            "http://www.shturl.cc/e9446631b1bcdd26e2c5c1c97ed124511",
            "B", "学术论文（含周城田野记录）；转载页，原刊未显示"),
    "N02": ("白族扎染技艺（大理市文化馆·国家级非遗名录页）",
            "https://dali-szwhg.chaoxing.com/portal1/category/read?id=669&nid=73",
            "B", "市级文化馆非遗专栏"),
    "N03": ("下关人的葬礼（美篇·观远）",
            "https://www.meipian.cn/55qtuns8",
            "B", "在场者自述（作者自述当过丧事总管）"),
    "N04": ("白族服饰（大理白族自治州人民政府）",
            "https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html",
            "A", "州政府网站"),
    "N05": ("甸南白族新娘装及其特点（鹤庆县人民政府）",
            "https://www.heqing.gov.cn/hqxrmzf/c102552/pc/content/1982704327012225024/content_1982704327012225024.html",
            "A", "县政府网站"),
    "N06": ("白族女装有哪些？白族女装分类（丽人服装网）",
            "http://m.ef43.com.cn/data/2016-04-12/220254.html",
            "C", "商业转载；正文为博物馆藏品卡体例（征集地＋年代＋各部位厘米）"),
    "N07": ("乡土中国——白族婚礼（文汇报天下专版·转载）",
            "http://www.shturl.cc/cbeb309c85c2e23a58068308cb2ceed8",
            "B", "报纸特写，含当事人回忆与在场记录"),
    "N08": ("大理白族传统婚俗文化变迁研究（QQ阅读·第一节）",
            "https://book.qq.com/book-read/25059260/10",
            "B", "学术专著章节"),
    "N09": ("央吉可（抖音百科·白族婚俗词条）",
            "https://m.baike.com/wiki/%E5%A4%AE%E5%90%89%E5%8F%AF/21178735",
            "C", "百科词条，未标文献"),
    "N10": ("山地白族绣娘字勤飞（昆明信息港转春城晚报）",
            "https://m.kunming.cn/news/c/2019-02-13/12576470.shtml",
            "B", "省级媒体人物报道，含家中嫁妆叙述"),
    "N12": ("社会文化变迁中的白族农民——大理周城村民段绍升个人生活史研究（PDF 转载）",
            "https://m.book118.com/html/2015/0520/17328178.shtm",
            "B", "学位论文个人生活史，含 1969—70 年代口述"),
    "N13": ("白依人的火草衣（新浪博客长文）",
            "https://blog.sina.cn/dpool/blog/s/blog_bd5471a10102xdks.html",
            "C", "民族志式长文，工艺工序记述完整"),
    "N14": ("试论云龙县白族妇女服饰的文化内涵（豆丁）",
            "https://www.docin.com/touch_new/preview_new.do?id=1463665759",
            "C", "期刊论文转载"),
    "N15": ("调研基础资料汇编（鹤庆白族服饰问答整理，人人库）",
            "https://m.renrendoc.com/paper/274627525.html",
            "D", "问答体调研底稿，OCR 错字多，仅可作线索"),
    "N16": ("大理地区白族女性服饰的类型（学术论文 PDF 转载）",
            "http://www.shturl.cc/cbde68449401298f323ac24ebeda68c2",
            "B", "学术论文（含洱源分型描述）"),
    "N17": ("白族礼俗杂记（豆丁）",
            "https://www.docin.com/touch_new/preview_new.do?id=713813864",
            "C", "民俗札记，述“开柬裁衣”"),
    "N18": ("宁乡县志·风俗志（识典古籍影印本）",
            "https://www.shidianguji.com/book/NLG312001078233/chapter/1ljpmk8abcw17",
            "B", "县志原文（湖南宁乡，非白族，仅作县志体例对照）"),
    "N19": ("洞庭湖垸区汉族儒家丧葬礼俗（中国仪式音乐网）",
            "https://zgysyyw.shcmusic.edu.cn/2026/0124/c455a60138/page.htm",
            "B", "学术论文，转引同治六年刻《宁乡县志》"),
    "N20": ("走进他留人丧葬习俗（云南省社会科学界联合会 PDF）",
            "https://ynskl.org.cn/upload/file/2021/06/04/1622767984002071744.pdf",
            "B", "省社科联专题 PDF；他留人为彝族支系，非白族"),
    "N21": ("中国茶叶大辞典·白族婚俗礼品（孔雀说转引）",
            "https://kongqueshuo.com/tea-baike/dic-tea-customs/7994.html",
            "C", "辞典条目转引"),
}

CHI_UNK = ("unknown：原文未标尺制。同期并行清制裁衣尺 35.5 厘米与市尺 1／3 公尺 33.33 厘米，"
           "同一尺数按前者与按后者相差约 6%（如二尺四：85.2 厘米／80.0 厘米），"
           "本表不折算、不择一，只登记 unknown")
CHI_CM = "不适用：原文即以厘米给出，不涉及尺；反推为尺属倒推，本表不做"

# ---------------------------------------------------------------- 1 孝布第一手
MOURNING = [
    dict(
        mf_id="MF01", place="大理·周城", county="大理市",
        item="孝布·长度（陪孝者）",
        quote_verbatim="在大理周城地区，一般陪孝的人所用孝布长度是：男子117厘米左右，女子略长，约150厘米左右。",
        size_text="男子 117 厘米左右；女子约 150 厘米左右",
        size_value="117／150", unit="厘米", size_tier="约数",
        measure_kind="布件（长度）", who="陪孝者（分男女）",
        chi_unit_evidence=CHI_CM, firsthand="是",
        source_id="N01", locator="PDF“丧葬礼仪服饰”一节，检索锚点：'117厘米'",
        note=("全库第一条把孝布长度写成厘米的记录，也是目前唯一一条不靠尺、不靠“一匹”的白族孝布实长；"
              "原文给“左右”，按约数档。117／150 与上一路剑川“六尺（约 200 厘米）／八尺（约 267 厘米）”"
              "不是一个量级，两地说法并存，不可互推。"),
    ),
    dict(
        mf_id="MF02", place="大理·周城", county="大理市",
        item="孝布·幅宽（按整幅等分）",
        quote_verbatim="关于孝布的分配，一块白布，把宽度一分三就是男子孝布的宽度，一分二就是女子孝布……",
        size_text="整幅白布宽 ÷3（男）／÷2（女）",
        size_value="1/3 幅、1/2 幅", unit="份（幅宽等分）", size_tier="相对",
        measure_kind="布件（宽度分配）", who="陪孝者（男／女）",
        chi_unit_evidence=CHI_UNK, firsthand="是",
        source_id="N01", locator="同上节前一自然段，检索锚点：'一分三'",
        note=("唯一一条正面讲“孝布宽度怎么定”的原文，但基数——一整幅白布有多宽——原文没给，"
              "所以只能记“1/3 幅／1/2 幅”这一相对值。若与 N02 周城土布 0.9 尺、N14 云龙头巾宽 1 尺并置，"
              "可粗知整幅在 9 寸—1 尺之间，但三者不是同一条记录，不得相乘得绝对值。"),
    ),
    dict(
        mf_id="MF03", place="大理·下关", county="大理市",
        item="孝布·提尸孝（以“幅”计）",
        quote_verbatim="要用两幅孝布提着尸体放进棺材中，这两幅孝布就是“提尸孝”，是最“重”的孝，要给家中大的两个儿女戴。",
        size_text="两幅", size_value="2", unit="幅", size_tier="无尺寸",
        measure_kind="布件（幅数）", who="长子女二人",
        chi_unit_evidence=CHI_UNK, firsthand="部分",
        source_id="N03", locator="“装殓”段，检索锚点：'提尸孝'",
        note=("以“幅”而非“尺”计量，说明当地观念里孝布的单位可以是布幅数；幅宽、幅长均未给。"
              "与本表 MF02 正好互补：一条讲“幅怎么分”，一条讲“用几幅”。"),
    ),
    dict(
        mf_id="MF04", place="云龙（县）", county="云龙",
        item="孝衣·用料禁忌（麻布）",
        quote_verbatim="衣服在一般情况下不采用麻布作为服饰的原料，因为麻布是用来做孝衣，与死亡和离别有关，是一种不吉利的象征，特别是父母还健在的人更加忌讳使用这一种原料。",
        size_text="—", size_value="—", unit="无", size_tier="无尺寸",
        measure_kind="用料（非尺寸）", who="丧家与亲属",
        chi_unit_evidence=CHI_UNK, firsthand="部分",
        source_id="N14", locator="第 1 节“服饰配饰别具一格”末段，检索锚点：'麻布是用来做孝衣'",
        note=("云龙唯一一条正面谈孝衣用料的原文：孝衣专用麻布、日常服忌麻布。它解释了孝布为何是"
              "本色粗布（也就解释了为何幅窄），但通篇无一处长宽数字。"),
    ),
]

# ---------------------------------------------------------------- 2 围腰宽
APRON = [
    dict(
        aw_id="AW01", place="鹤庆·甸南（金墩等五村）", county="鹤庆",
        garment="甸南白族新娘装·围腰", part="围腰（全长／上口／下口／镶边）",
        quote_verbatim="系黑色围腰，围腰长而大，全长72厘米，上口宽72厘米，下口宽96厘米，左右两侧各镶宽l4厘米直条绿色丝绸边",
        size_text="长 72；上口宽 72；下口宽 96；两侧镶边各 14（厘米）",
        length_cm="72", upper_width_cm="72", lower_width_cm="96", trim_width_cm="14",
        unit="厘米", chi_unit_evidence=CHI_CM, firsthand="否",
        source_id="N04", locator="“鹤庆甸南新娘服”段，检索锚点：'下口宽96'",
        note=("全库唯一把围腰的上口宽、下口宽分开写清的白族条目，且是州级政府页。"
              "注意：它是新娘装的围腰，不是日常短围腰；不能据此推日常围腰宽度。"),
    ),
    dict(
        aw_id="AW02", place="鹤庆·甸南（金墩等五村）", county="鹤庆",
        garment="甸南白族新娘装·围腰", part="围腰（全长／上口／下口／镶边）",
        quote_verbatim="它以一块下宽上窄的扇形黑绸为面料，长72厘米，上口宽72厘米，下口宽96厘米，左右两侧直镶各宽16厘米绿色缎料边",
        size_text="长 72；上口宽 72；下口宽 96；两侧镶边各 16（厘米）",
        length_cm="72", upper_width_cm="72", lower_width_cm="96", trim_width_cm="16",
        unit="厘米", chi_unit_evidence=CHI_CM, firsthand="否",
        source_id="N05", locator="“围腰长且大”一段首句，检索锚点：'16厘米'",
        note=("与 AW01 同地同物，主体三数（72／72／96）完全一致，唯镶边宽 14 与 16 相差 2 厘米——"
              "州政府页与县政府页两稿并存。两值各自成条，不合并、不取中；做图时须标“镶边宽待定”。"),
    ),
    dict(
        aw_id="AW03", place="大理·江尾乡沙坪（今上关）", county="大理市",
        garment="白族女装（20 世纪 50 年代征集）", part="围腰（长／摆宽）",
        quote_verbatim="衣长108厘米，褂长61.5厘米，摆宽61厘米，围腰74厘米，摆宽95厘米，鞋通长22厘米。20世纪50年代大理江尾乡沙坪征集。",
        size_text="围腰 74；摆宽 95（厘米）",
        length_cm="74", upper_width_cm="", lower_width_cm="95", trim_width_cm="",
        unit="厘米", chi_unit_evidence=CHI_CM, firsthand="否",
        source_id="N06", locator="藏品卡第 3 条“白族女装”，检索锚点：'围腰74厘米'",
        note=("博物馆藏品卡体例（征集地＋年代＋各部位厘米），是除新娘装外唯一给围腰数值的一条；"
              "但“围腰74厘米”未点明是长还是宽，本表按语序读作“围腰长 74、摆宽 95”，语义仍待考——"
              "定位明确而读数待核，引用时须连带这句说明。"),
    ),
]

# ---------------------------------------------------------------- 3 新娘装全套用料
BRIDAL = [
    dict(
        by_id="BY01", place="大理·周城", county="大理市",
        target="男装一套（对照，非新娘装）",
        quote_verbatim="平面布，多用于制作衣裤，一般宽为0．9尺，2．4丈为一件，可做一套男装。",
        given="幅宽 0.9 尺；2.4 丈／件＝一套男装", given_unit="尺／丈",
        yardage_full_set="0（新娘装未得；此为男装对照）", status="对照",
        firsthand="部分", source_id="N02",
        locator="“周城村传统的染布业”段，检索锚点：'2．4丈为一件'",
        note=("全库第一条把“一套衣服”与“几丈布”直接对上的白族原文——但对象是男装，且布幅只有 0.9 尺，"
              "所以 2.4 丈并不等于 2.4 丈宽幅布。新娘装的套数用料不能由此换算："
              "件数不同（新娘装含帽、长衣、坎肩、围腰、裤、鞋、袜），幅宽来源也不同。"),
    ),
    dict(
        by_id="BY02", place="大理·滇西村（桥街）", county="大理市",
        target="灯芯绒女套装一套（1968 年过礼）",
        quote_verbatim="二舅娶亲“过礼”时送了当时少见的半头猪以及用5口人一年的购布指标买来的灯芯绒女套装。",
        given="5 人一年购布指标 ＝ 1 套灯芯绒女套装", given_unit="布票指标（人·年）",
        yardage_full_set="0（未得尺数）", status="未得",
        firsthand="是", source_id="N07",
        locator="“过礼时千万别忘带盐”一节，检索锚点：'5口人一年的购布指标'",
        note=("唯一把“一套女装”折成可数配额的记录。但指标不是尺：1968 年云南人均布票配额未见原文，"
              "不能拿上一路 G03 的 1 丈 5 尺 7 寸去乘 5 人——那是另一个年份、另一个口径，乘出来就是倒推。"),
    ),
    dict(
        by_id="BY03", place="大理（白族，周城／挖色等）", county="大理市",
        target="过礼衣裳 4—6 套（每套构件已列明）",
        quote_verbatim="一般是：猪脚1只或整只猪的1/4，衣裳4—6套（1套包括前襟短、后襟长的衣1件，裤1条，坎肩1件，围腰1块，包头布帕1条），白羊皮1领，喜被（行李）1套，针线钱60—80元",
        given="4—6 套 ×（衣1＋裤1＋坎肩1＋围腰1＋包头帕1）", given_unit="套／件",
        yardage_full_set="0（未得尺数）", status="未得",
        firsthand="否", source_id="N08",
        locator="“白族举办婚礼有四天……第一天的主要活动”段末，检索锚点：'衣裳4—6套'",
        note=("把“一套”拆成 5 个可数构件，是估算用料的前提，但每件用布仍无一处数字。"
              "注意这是“过礼送女方的衣裳”，不等于新娘当天穿的新娘装。"),
    ),
    dict(
        by_id="BY04", place="白族（综述）", county="大理（未标县）",
        target="送大礼的服式 18／26 套",
        quote_verbatim="送大礼要送物件，要各色服式十八套或二十六套，包括衣裳、裤子、坎肩、围裙、飘带、头巾、鞋袜……品色俱全，做到新娘婚后三年穿新。",
        given="18 套或 26 套", given_unit="套",
        yardage_full_set="0（未得尺数）", status="未得",
        firsthand="否", source_id="N09",
        locator="词条正文“送大礼”段，检索锚点：'十八套或二十六套'",
        note=("件数规模的最大值，与 N21（大礼服式 20 套）并列，说明“十几到二十几套”是通行量级；"
              "但两者都只数套数，不数布。"),
    ),
    dict(
        by_id="BY05", place="云龙·关坪", county="云龙",
        target="嫁妆 20 套服饰",
        quote_verbatim="嫁妆一般要20套服饰，放在箱子里，让人背着，队伍长长的很是壮观。",
        given="20 套", given_unit="套",
        yardage_full_set="0（未得尺数）", status="未得",
        firsthand="是", source_id="N10",
        locator="“关坪乡……嫁妆”段，检索锚点：'嫁妆一般要20套'",
        note=("云龙山区白族的套数口径，与坝区 BY04 同量级；受访者为省级传承人，属口述第一手，"
              "但通篇无布量。"),
    ),
]

# ---------------------------------------------------------------- 4 candidates
CAND = [
    dict(cnd_id="C01", group="孝布·县志体例", place="湖南·宁乡",
         topic="县志里的孝布尺码（非白族）",
         quote_verbatim="凡亲属有服者，给以白布，齐衰，谓之孝衫；无服者给以袒免，白布长四五尺曰拖头，二三尺曰小帛。凡吊客从人，皆发小帛。",
         size_text="拖头 长四五尺；小帛 二三尺", unit="尺",
         why_candidate="这是“县志里写孝布尺寸”的完整样本：有尺数、有分档、有发放对象。但它属湖南宁乡，不是白族；"
                       "大理各县志尚未找到同体裁的对应段落，故只能当体例参照入 candidates。",
         source_title=SRC["N18"][0], url=SRC["N18"][1], evidence_grade="B",
         locator="《宁乡县志》卷二十四·风俗志·丧事；同段另见 N19 转引“同治六年刻《宁乡县志》”",
         note="同治六年（1867）刻本。尺制未标，unknown。"),
    dict(cnd_id="C02", group="孝布·计量单位", place="云南·永胜六德（他留人，彝族支系）",
         topic="以“筒”计孝布：一筒麻布约 15 丈",
         quote_verbatim="他留人戴重孝，表现为女性在腰后系一筒或两筒麻布（一筒麻布约为15丈）。",
         size_text="一筒 ≈ 15 丈；重孝 1—2 筒", unit="丈／筒",
         why_candidate="云南境内唯一给出“一筒布＝多少丈”的孝布原文，量级远超其他所有记录，说明“孝布多长”在不同族群根本不是同一件事。"
                       "他留人属彝族支系，不入白族主表。",
         source_title=SRC["N20"][0], url=SRC["N20"][1], evidence_grade="B",
         locator="（一）丧葬礼仪·戴孝段，检索锚点：'一筒麻布约为15丈'；同页另有'挂长30米的麻布'",
         note="15 丈若按市尺合 50 米，与同页“挂长 30 米的麻布”属不同用途（腰间系 vs 竿上挂），不可混算。"),
    dict(cnd_id="C03", group="幅宽证据", place="鹤庆·六合（白依人，彝族支系）",
         topic="火草布幅宽仅四五寸；孝布称“目旺铺”",
         quote_verbatim="白依人的火草布宽幅都只有四五寸宽。……第二种叫“目旺铺”，是孝布，用来缝制孝服。",
         size_text="幅宽 四—五寸", unit="寸",
         why_candidate="把“孝布为什么窄”讲得最实的一条：织机筘宽决定幅宽，火草布只有四五寸。"
                       "白依人非白族，故不入主表；但它直接解释了 MF02“一整幅白布”的物理上限。",
         source_title=SRC["N13"][0], url=SRC["N13"][1], evidence_grade="C",
         locator="“纺织”与“火草布的种类”两节，检索锚点：'四五寸宽'、'目旺铺'",
         note="同文另记孝衣“匹亚波”后背缝一块五六寸见方黑布，可作小尺寸参照。"),
    dict(cnd_id="C04", group="幅宽证据", place="云龙（县）",
         topic="云龙白族妇女头巾：长 2.4 丈、宽 1 尺",
         quote_verbatim="头巾长2.4丈、宽1尺，两端编制成3至5个网状结构图案和留2尺左右的长须，使用时将折叠成2寸宽。",
         size_text="长 2.4 丈；宽 1 尺", unit="丈／尺",
         why_candidate="云龙本地布的幅宽直接写成“宽1尺”，是全库最接近“白布幅宽”的县域数值；但它记的是头巾不是孝布，"
                       "且非孝服语境，故不入孝布主表，列为可升级的幅宽证据。",
         source_title=SRC["N14"][0], url=SRC["N14"][1], evidence_grade="C",
         locator="第 1 节“包头”段，检索锚点：'头巾长2.4丈'",
         note="尺制 unknown（35.5 / 33.33 两说）；2.4 丈若为裁衣尺合 85.2 厘米、市尺合 80 厘米，均不足缠头一周有余，"
              "原文“折叠成 2 寸宽”提示这是折叠后的宽度，不是幅宽的全部，读数仍待核。"),
    dict(cnd_id="C05", group="幅宽证据", place="大理·周城",
         topic="扎染坯布（土布）幅宽 0.9 尺",
         quote_verbatim="平面布，多用于制作衣裤，一般宽为0．9尺，2．4丈为一件，可做一套男装。",
         size_text="幅宽 0.9 尺", unit="尺",
         why_candidate="周城土布的幅宽原文，是 MF02“一整幅白布”最贴近的基数；但本条已被 BY01 用作用布量证据，"
                       "幅宽本体不再在孝布表重复计一条，另立候选备查。",
         source_title=SRC["N02"][0], url=SRC["N02"][1], evidence_grade="B",
         locator="“周城村传统的染布业”段，检索锚点：'宽为0．9尺'",
         note="0.9 尺＝31.95 厘米（裁衣尺）或 30.0 厘米（市尺）；原文未标尺制。"),
    dict(cnd_id="C06", group="布票异说", place="大理·周城",
         topic="口述：每人衣服布票只有四尺",
         quote_verbatim="当时那个年代，每人的衣服布票只有四尺，只能够缝缝补补，能有几个做新衣裳？",
         size_text="每人 4 尺", unit="尺",
         why_candidate="与上一路 G03（云南每人每年 1 丈 5 尺 7 寸）差近四倍，属同一制度的不同年份／不同口径，"
                       "两者无法判定谁对，故不作主表数据，只登记冲突本身。",
         source_title=SRC["N12"][0], url=SRC["N12"][1], evidence_grade="B",
         locator="段绍升口述（约 1969—1970 年承包副业段），检索锚点：'布票只有四尺'",
         note="受访者口述，非档案；若引用须写明“口述异说”，不可替换 G03。"),
    dict(cnd_id="C07", group="围腰·比例描述", place="鹤庆",
         topic="围腰“长比宽略长”、衣尾二尺四",
         quote_verbatim="围腰上边及左右两边为直线，下边是一道缓和的弧线，长比宽略长，差不多长及膝下。",
         size_text="长比宽略长（无数字）", unit="—",
         why_candidate="鹤庆围腰唯一讲形状比例的原文，但一个数字都没有；同时它提示上一路 E01“方方二尺四左右”可能指衣尾（E02 同为二尺四），"
                       "围腰与衣尾的归属存疑——这条歧义必须在做图前解决。",
         source_title=SRC["N15"][0], url=SRC["N15"][1], evidence_grade="D",
         locator="“围腰的组成及其价值”问答段，检索锚点：'长比宽略长'",
         note="同页 OCR 严重错字（如“围腰”写作“围腰/围腰”夹杂乱码），引用须回原图核对。"),
    dict(cnd_id="C08", group="围腰·腰带", place="剑川·三河",
         topic="少女腰系两米长蓝布带（腰带，非围腰宽）",
         quote_verbatim="腰系黑色围腰，围腰下摆用蓝色镶边，围腰两边用淡蓝色的布料作装饰，在腰上系两条扁矛形挑花飘带，一条为蓝色，另一条为黑色，腰前系蓝色挑花的飘带，腰后系黑色挑花的飘带，最后在腰上系两米长的蓝色布带一条",
         size_text="腰带长 2 米", unit="米",
         why_candidate="剑川是四个目标县之一，这是剑川围腰体系里唯一带数值的一条——但数值属于腰带长度，不是围腰宽度；"
                       "围腰本体在剑川仍为 0。",
         source_title=SRC["N04"][0], url=SRC["N04"][1], evidence_grade="A",
         locator="“剑川三河白族少女服”段，检索锚点：'两米长的蓝色布带'",
         note="州政府页原文用“米”而非尺，说明该段已现代化改写；不可反推尺制。"),
    dict(cnd_id="C09", group="围腰·无色无数", place="洱源（邓川／凤羽／牛街）",
         topic="洱源各地围腰只有颜色与场合，无一处尺寸",
         quote_verbatim="邓川中年女性系白色或青色镶边围腰；洱源地区中年女性系染青、蓝色围腰；老年女性则系蓝色或青色围腰。",
         size_text="—", unit="无",
         why_candidate="洱源是四个目标县之一，逐条查过服饰分型论文后，围腰只有色别与年龄对应，长宽一概没有；"
                       "登记此条以证明“洱源为零”是检索结果，不是漏查。",
         source_title=SRC["N16"][0], url=SRC["N16"][1], evidence_grade="B",
         locator="1.2 洱源型·1.2.2 中老年服饰，检索锚点：'镶边围腰'",
         note="同文记洱源少女“系白色、绿灯芯绒或红筒绒围腰”，亦无尺寸。"),
    dict(cnd_id="C10", group="新娘装·件数", place="白族（综述）",
         topic="小礼六色布、大礼各式衣服 20 套",
         quote_verbatim="小礼包括茶、烟、酒、糖，以及红、蓝、黑、紫、青、艳蓝等六色布，六色金银首饰。大礼包括茶等水礼及各式衣服20套，还有嫁妆钱。",
         size_text="小礼 六色布；大礼 20 套", unit="套／色",
         why_candidate="“六色布”是唯一提到“布”的彩礼项，但仍只数颜色不数量；与 BY04 的 18／26 套并列，"
                       "可见套数口径在 18—26 之间浮动，无一例给尺数。",
         source_title=SRC["N21"][0], url=SRC["N21"][1], evidence_grade="C",
         locator="“白族婚俗礼品”条目，检索锚点：'六色布'",
         note="辞典转引页，未见原书页码；“六色布”每色几尺几寸无载。"),
    dict(cnd_id="C11", group="新娘装·工序", place="大理（白族）",
         topic="开柬裁衣：请裁缝到家裁嫁妆布",
         quote_verbatim="这一天，同时请一两位裁剪师傅到家，把买来的各种布料裁剪给新娘缝制嫁妆及全家人的衣服。",
         size_text="—", unit="无",
         why_candidate="说明“用料”在民间是一门实操知识，由裁缝按人量布，从不落成文字——这解释了为什么"
                       "志书、民族志里查不到“一套新娘装几丈布”：它本来就不写下来。",
         source_title=SRC["N17"][0], url=SRC["N17"][1], evidence_grade="C",
         locator="“择定结婚的帖子”段后，检索锚点：'开柬裁衣'",
         note="此条对“为何为 0”的解释价值大于数据价值，写进 README 结论时须标明是推断。"),
]

FIELDS = {
    "mourning": ("mourning-firsthand.csv", "mf_id", [
        "mf_id", "place", "county", "item", "quote_verbatim", "size_text", "size_value",
        "unit", "size_tier", "measure_kind", "who", "chi_unit_evidence", "firsthand",
        "source_id", "source_title", "url", "evidence_grade", "record_type", "locator", "note",
        "strict", "publishable"]),
    "apron": ("apron-widths.csv", "aw_id", [
        "aw_id", "place", "county", "garment", "part", "quote_verbatim", "size_text",
        "length_cm", "upper_width_cm", "lower_width_cm", "trim_width_cm", "unit",
        "chi_unit_evidence", "firsthand", "source_id", "source_title", "url",
        "evidence_grade", "locator", "note", "strict", "publishable"]),
    "bridal": ("bridal-yardage.csv", "by_id", [
        "by_id", "place", "county", "target", "quote_verbatim", "given", "given_unit",
        "yardage_full_set", "status", "firsthand", "source_id", "source_title", "url",
        "evidence_grade", "locator", "note", "strict", "publishable"]),
    "candidates": ("candidates.csv", "cnd_id", [
        "cnd_id", "group", "place", "topic", "quote_verbatim", "size_text", "unit",
        "why_candidate", "source_title", "url", "evidence_grade", "locator", "note"]),
}

ROWS = {"mourning": MOURNING, "apron": APRON, "bridal": BRIDAL, "candidates": CAND}


def write(kind):
    fn, key, cols = FIELDS[kind]
    rows = ROWS[kind]
    with open(os.path.join(D, fn), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            out = dict(r)
            if "source_id" in r:
                src = SRC[r["source_id"]]
                out["source_title"] = src[0]
                out["url"] = src[1]
                # 来源自带 grade 只作参考，条目可另标
                out.setdefault("evidence_grade", src[2])
                out["record_type"] = out.get("record_type", src[3])
            if kind != "candidates":
                out["strict"] = 0
                out["publishable"] = 0
            w.writerow({k: out.get(k, "") for k in cols})
    print(fn, len(rows))


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    if arg == "all":
        for k in FIELDS:
            write(k)
    else:
        write(arg)
