# -*- coding: utf-8 -*-
"""Build docs/atlas-branch-dossiers-v3 （甸南盘盘帽独立复核 + 九支系成熟度 v3）.

Reads (read-only):
  docs/atlas-branch-dossiers-v2/maturity.csv                    九支系 v2 状态（其余八支照抄）
  docs/atlas-form-terminology/field-spec.md                     ①面数 / ②可量 / ③同代文 的可执行口径
  docs/atlas-form-terminology/fixtures/FG-heqing-diannan-part-04-001.json  被复核的记录
  01-evidence/photos/E-P001.yaml E-P002.yaml E-P003.yaml        两帧的登记与角度
  01-evidence/packs/heqing-diannan-bride/pack.yaml              同件假设的来源（compatibility_note）
  01-evidence/literature/excerpts/E-L001.md E-L013.md           引文
  01-evidence/raw/S026/minwang-costume.txt                      30/15 的可定位文本
  docs/atlas-texts-r20-contemporary-parts/contemporary-parts.csv  ③ 的四要素判定
  docs/atlas-texts-r20-contemporary-parts/by-branch.csv          各支 ③ 汇总

Writes:
  docs/atlas-branch-dossiers-v3/{quadrant-checks.csv, maturity-v3.csv, report.html}
  build/atlas-branch-dossiers-v3/report.html（同内容；build/ 被 git 忽略）

Rules enforced here
  本轮不采集、不上网、不绘图；只做甸南一格的严格复核。
  strict / publishable 一律 0；只用 evidence_grade（A/B/C）。
  ready 三态只有 ready / partial / not-ready，且全库 ready 必须为 0。
  只写可回查的事实：每条判定都带 source_ref，指到仓库内的具体文件或已登记 URL。
"""
import csv
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = HERE
BUILD = os.path.join(ROOT, "build", "atlas-branch-dossiers-v3")

# ---------------------------------------------------------------- 数据
# 逐项判定的等级口径：A=政府/馆藏/学术；B=媒体专题/传承人口述；C=转载/自媒体。
# verdict ∈ {通过, 不通过, 不可判, 单源}
QUADRANT = [
    # ---------------- 一 同件
    dict(check_id="ID-01", layer="同件", target="盘盘帽 DN-HAT-A（被指的「同一件」）",
         frame="F1=E-P002｜F2=E-P001", aspect="缝线／针脚",
         reported_claim="两帧为同一件",
         observed="两帧的帽体都是黑色绒面，表面无可辨针脚；F2 只在帽冠内缘见一圈编结带，F1 只在帽口内缘见一圈编结带，两者位置不同、放大后纹理不可对齐。两帧没有同一处线迹可作同一性证据。",
         method="目视（原图 4640×6960）",
         verdict="不可判", evidence_grade="B",
         source_ref="01-evidence/photos/E-P001.yaml;01-evidence/photos/E-P002.yaml",
         note="缺同一性证据不等于反证；本条只说明「线迹无法支持同件」。"),
    dict(check_id="ID-02", layer="同件", target="盘盘帽 DN-HAT-A", frame="F1｜F2",
         aspect="饰件位置（帽花）",
         reported_claim="两帧同一件，帽花位置一致",
         observed="F1 帽左缘有一朵大型珠绣花（红/粉/绿/黄亮片，约帽半径的 1/3），花心垂下一条串珠链；F2 从她的右侧看，只在帽远侧边缘露出一小片红色绣饰，形状被压成窄条。位置不矛盾（帽花在左，右侧看不到全貌），但 F2 只剩边沿，花形、珠色、链长都无法比对。",
         method="目视＋局部放大（F1 花饰约 900px 边长）",
         verdict="不可判", evidence_grade="B",
         source_ref="01-evidence/photos/E-P001.yaml;E-L001 摘录「帽花在左」",
         note="位置可能一致；形制不可比。此处不改判「矛盾」，只判「不足以判同件」。"),
    dict(check_id="ID-03", layer="同件", target="盘盘帽 DN-HAT-A", frame="F1｜F2",
         aspect="破损点／使用痕",
         reported_claim="（路内未记）",
         observed="两帧帽面均无可见破损、污渍或补丁；没有可交叉比对的使用痕。",
         method="目视",
         verdict="不可判", evidence_grade="B",
         source_ref="F1/F2 原图",
         note="无对照物。"),
    dict(check_id="ID-04", layer="同件", target="拍摄现场", frame="F1｜F2",
         aspect="背景细节",
         reported_claim="同一件（隐含同一场次）",
         observed="F1：夯土墙，墙面粗颗粒、无门无窗。F2：白灰墙，背后挂带红章的奖状镜框，右侧红纸对联（「……到新春喜气盈」）与红漆门、门贴福字。两处不是同一面墙，也不是同一机位的左右平移。",
         method="目视",
         verdict="不通过", evidence_grade="B",
         source_ref="F1=https://www.ccwb.cn/pic/202404/19/20240419172322X4SK6Q.jpg；F2=https://www.ccwb.cn/pic/202404/19/20240419172332NEC8DH.jpg",
         note="可判为不同场次；同场次不等于同一件，但不同场次直接切断了「一次拍摄、一顶帽」的默认假设。"),
    dict(check_id="ID-05", layer="同件", target="所配衣装", frame="F1｜F2",
         aspect="衣装四件（内袖／袖套／领口／纽扣）",
         reported_claim="同一件（同一套穿戴）",
         observed="F1：内袖粉地碎花印花布，外袖套为蓝缎绣金牡丹，领口白底＋红色滚边，前襟一大颗空心银圆扣。F2：内袖为孔雀蓝素缎，外套白色绣袖（黑白直条带＋密线绣孔雀／莲花），立领为黑色镶粉绿花边，领口银圆扣样式不同且无白领。四项全不同。",
         method="目视",
         verdict="不通过", evidence_grade="B",
         source_ref="F1/F2 原图；02-form/proportions/_sources/object-dimensions-2026-12-05.yaml（袖套 22×25 描述）",
         note="衣装不同不能直接否证「帽子同一件」，但同一顶帽若要换装，需另有同场证据；现无。"),
    dict(check_id="ID-06", layer="同件", target="头饰内侧", frame="F1｜F2",
         aspect="蓝色发带＋黑色编结带",
         reported_claim="同一件",
         observed="两帧都在帽沿下露出同色的细蓝发带，并在帽口内缘有一圈黑色编结带。这两项是同款工艺，不是个体特征：同村同批帽都可能如此。",
         method="目视",
         verdict="不可判", evidence_grade="B",
         source_ref="F1/F2 原图",
         note="同款通用件，只能支持「同支系同款式」，不能支持「同一件」。"),
    dict(check_id="ID-07", layer="同件", target="穿戴者", frame="F1｜F2",
         aspect="耳饰",
         reported_claim="（隐含同一人）",
         observed="两帧耳饰同为绿玉圆片＋金色花托＋金钩，形制一致；面部五官比例相近。可支持「可能同一人」，但耳饰属可复用道具，且两帧衣装不同、背景不同，不能据此闭环。",
         method="目视",
         verdict="不可判", evidence_grade="B",
         source_ref="F1/F2 原图",
         note="同人最高只能到「可能」；同件则未获任何一项支持。"),
    dict(check_id="ID-08", layer="同件", target="同件结论", frame="F1｜F2",
         aspect="合计",
         reported_claim="两帧同一件 DN-HAT-A",
         observed="7 项里：2 项判不通过（背景、衣装），5 项不可判，0 项支持同件。按任务口径「任何一项对不上即降级」——已有两项对不上。",
         method="汇总",
         verdict="降级", evidence_grade="B",
         source_ref="本表 ID-01…ID-07",
         note="降为「同人不同件」；且「同人」本身只有耳饰一项支持，实际是「同人未证、同件不成立」。"),

    # ---------------- 二 角度
    dict(check_id="AN-01", layer="角度", target="F1=E-P002（报称正面 8°）", frame="F1",
         aspect="耳位",
         reported_claim="正面 8°",
         observed="画面左侧（她的右耳）整只耳廓可见，且看到的是耳廓背面：耳轮外缘、对耳轮后沟、耳甲腔朝向画面深处。正面位时耳应几乎不可见或只余前缘一条。按耳廓背面可见量判，头部已转离镜头轴线约 25–40°。",
         method="目视＋局部放大（front_ear 截图）",
         verdict="不通过", evidence_grade="B",
         source_ref="01-evidence/photos/E-P002.yaml（angle: 正面）",
         note="这一项单独就足以否掉 0±10。"),
    dict(check_id="AN-02", layer="角度", target="F1", frame="F1",
         aspect="鼻尖与面中线",
         reported_claim="正面 8°",
         observed="鼻尖落在面部轮廓偏画右处，面中轴（眉间—鼻尖—唇珠）相对头轮廓中线右移；左右内眦到面中线的距离不等（画左眼内眦更靠近中线）。与 AN-01 同向，支持 20–35°。",
         method="目视",
         verdict="不通过", evidence_grade="B",
         source_ref="F1 原图",
         note="与耳位互证，方向一致（头向她的左转）。"),
    dict(check_id="AN-03", layer="角度", target="F1", frame="F1",
         aspect="帽檐消失点",
         reported_claim="用帽檐判正面 8°",
         observed="帽盘在画面里投影近圆（长短轴比约 0.9–1.0）。圆盘投影的椭圆只由「镜头轴与盘面法线的夹角」决定，与偏航无关；本帧镜头近于帽盘轴向（帽戴得靠后、后仰），所以帽檐椭圆读不出偏航，读出的只是俯仰与帽的倾角。",
         method="几何推理＋目视",
         verdict="不可判", evidence_grade="B",
         source_ref="F1 原图；00-standards/16-three-views.md（严格面定义）",
         note="方法性结论：本件不能以「帽檐消失点」作偏航依据，该依据在两帧均无效。"),
    dict(check_id="AN-04", layer="角度", target="F2=E-P001（报称严格侧面 88°）", frame="F2",
         aspect="耳位",
         reported_claim="严格侧面 88°",
         observed="只见一只（近侧）耳，耳廓正面完整：耳轮、对耳轮、耳屏、耳甲腔、耳垂全部正对镜头。对侧耳完全不可见。这是接近 90° 侧位的典型耳位，但仍允许 75–90° 的区间。",
         method="目视＋局部放大",
         verdict="通过", evidence_grade="B",
         source_ref="01-evidence/photos/E-P001.yaml（angle: 严格侧面）",
         note="耳位支持侧位，但精度只到 ±10°，给不出 88°。"),
    dict(check_id="AN-05", layer="角度", target="F2", frame="F2",
         aspect="鼻尖",
         reported_claim="严格侧面 88°",
         observed="鼻尖在轮廓线上独立外凸，鼻背、鼻小柱、人中、唇峰、颏部依次排在外轮廓上；对侧眼与对侧眉弓完全被鼻梁遮住。与 AN-04 一致，支持 80–90°。",
         method="目视",
         verdict="通过", evidence_grade="B",
         source_ref="F2 原图",
         note="下颌略收（俯仰约 15–20°），俯仰不影响偏航判定。"),
    dict(check_id="AN-06", layer="角度", target="F2", frame="F2",
         aspect="帽檐消失点",
         reported_claim="用帽檐判 88°",
         observed="帽盘侧视为一条厚带（近缘低、远缘高），由帽的后仰角度与镜头高度共同决定；同一顶帽在侧位与正位都能给出「带」或「圆」，故不能由帽檐形状读偏航。",
         method="几何推理＋目视",
         verdict="不可判", evidence_grade="B",
         source_ref="F2 原图",
         note="与 AN-03 同结论：帽檐对偏航无判别力。"),
    dict(check_id="AN-07", layer="角度", target="角度合计", frame="F1＋F2",
         aspect="合计",
         reported_claim="正面 8°＋严格侧面 88°，均在 ±10 内",
         observed="F1 判 25–40°，超出 0±10，不通过；F2 判 80–90°，落在 90±10 内但无法证到 88° 的精度，按「判不清写未达严格」记「容差内、精度不可证」。另：档案记录的正面角是 4°（fixture），不是 8°；且 fixture 把正面挂在 E-P001、侧面挂在 E-P002，与 pack 和照片卡（E-P001=侧面、E-P002=正面）正好相反。",
         method="汇总",
         verdict="不通过", evidence_grade="B",
         source_ref="docs/atlas-form-terminology/fixtures/FG-heqing-diannan-part-04-001.json;01-evidence/packs/heqing-diannan-bride/pack.yaml",
         note="两个独立问题：角度不达；记录自相矛盾（6°/8°/4° 三个数、两张照片的正面／侧面挂反）。"),

    # ---------------- 三 量
    dict(check_id="MS-01", layer="量", target="帽檐径 30／帽口 15／褶 60", frame="—",
         aspect="数值出处",
         reported_claim="可量参照 S02「帽檐径 30／帽口 15／褶 60」",
         observed="仓库内 S002 是春城晚报的实拍报道，通篇无任何尺寸，不可能产出这三个数。三数的最早可定位文本是陈萍《鹤庆甸南白族新娘服赏析》（2014，大理州博物馆）；大理州政府《白族服饰》页、中国民族文化资源库（S026）、大理旅游网均为同文或近文转录。鹤庆县政府页（S001/E-L013）只写 60 褶与 7cm 帽花，不写 30，也不写 15。",
         method="逐页核对（仓库原文＋在线复核 2026-12-26）",
         verdict="不通过", evidence_grade="A",
         source_ref="01-evidence/raw/S026/minwang-costume.txt;https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html;01-evidence/literature/excerpts/E-L013.md",
         note="「S02」这一引用号在库内不存在；S002 无尺寸。这叫出处错挂，不只是编号缩写。"),
    dict(check_id="MS-02", layer="量", target="帽檐径 30／帽口 15", frame="—",
         aspect="量的是帽还是人",
         reported_claim="可量比例参照",
         observed="原文为「帽檐直径为 30 厘米，帽口直径为 l5 厘米」，量点是帽体本身（檐径、口径），不是人体围度，也不是佩戴后的外廓。符合 field-spec 对帽类允许测点（帽檐径／帽口径）的规定。",
         method="原文比对",
         verdict="通过", evidence_grade="A",
         source_ref="同上",
         note="量帽不量人，这一项站得住。"),
    dict(check_id="MS-03", layer="量", target="单位", frame="—",
         aspect="厘米还是寸",
         reported_claim="30／15／60",
         observed="原文单位写作「厘米」；「l5」是拉丁字母 l 与数字 5 的混排（多处同形），按 15 读。不是「寸」，也没有「尺」的折算问题。",
         method="原文比对",
         verdict="通过", evidence_grade="A",
         source_ref="01-evidence/raw/S026/minwang-costume.txt",
         note="OCR 混排属转录风险，记在此处备查；不得据「l5」改成 1.5 或 45。"),
    dict(check_id="MS-04", layer="量", target="30／15／60", frame="—",
         aspect="第二个独立来源",
         reported_claim="（路内未申明单源／多源）",
         observed="30 只见于陈萍一文及其转录（州政府、资源库、旅游网、S026 皆为该文谱系）；15 另有 2022 年文旅头条对传承人杨文焕的采访（R20-S08）与 163 转载同说；60 褶在多处一致。按 00-standards「同一作者、同一篇稿件的多次转载不算两份独立证据」，30 为单源，15／60 至多两源。",
         method="来源谱系比对",
         verdict="单源", evidence_grade="B",
         source_ref="docs/atlas-texts-r20-contemporary-parts/contemporary-parts.csv（R20-010/R20-011）;00-standards/01-evidence.md（独立性）",
         note="判据②作为「可量参照」成立，但只能记「单源」，不得当作两处互证。"),
    dict(check_id="MS-05", layer="量", target="档案挂靠", frame="—",
         aspect="引文与出处是否对得上",
         reported_claim="scale_source_id=E-L013（即 S001 县政府页）",
         observed="E-L001 摘录写「帽口直径只有 15 厘米……」「帽檐径约三十厘米……帽花在左」，但 S001 现行原文没有这两句（只有 60 道褶、7cm 葵花饰）；「帽口直径只有 15 厘米……盘发髻、长衣针固定」实为 2022 年文旅头条／163 那一篇的句子。fixture 又把 scale_source_id 填成 E-L013，而 E-L013 与 E-L001 同属 S001，两处都没有 30。",
         method="逐句回查（2026-12-26 抓取 S001 原文）",
         verdict="不通过", evidence_grade="A",
         source_ref="https://www.heqing.gov.cn/hqxrmzf/c102552/pc/content/1982704327012225024/content_1982704327012225024.html;01-evidence/literature/excerpts/E-L001.md",
         note="引文不可核＋出处错挂。这条影响 ② 与 ③ 两条判据所引的原文，必须回改。"),
    dict(check_id="MS-06", layer="量", target="数值与照片的绑定", frame="—",
         aspect="30cm 是不是被拍那顶帽",
         reported_claim="同一件（DN-HAT-A）＋ 30／15／60",
         observed="30／15 来自文献里的一顶（或一套）帽，照片里的帽是哪一顶、是否 30cm，无任何测量记录相连；也没有同框尺、没有已知参照物。",
         method="比对",
         verdict="不可判", evidence_grade="B",
         source_ref="object-dimensions-2026-12-05.yaml（limits: 帽身厚度、褶间距、佩戴侧面未测）",
         note="这是「有数值」与「有图」之间缺的那一环，不是数值本身的错。"),

    # ---------------- 四 ③ 四要素
    dict(check_id="TX-01", layer="③", target="盘盘帽（甸南新娘）", frame="—",
         aspect="部位",
         reported_claim="逐部件文本齐",
         observed="点名到帽：平顶帽身／帽口／帽檐／帽墙／帽花／葵花饰。不是「服饰」「头饰」这类整体词。",
         method="原文比对",
         verdict="通过", evidence_grade="A",
         source_ref="R20-010（S07 鹤庆县政府）;R20-011（S08 文旅头条）",
         note=""),
    dict(check_id="TX-02", layer="③", target="盘盘帽", frame="—",
         aspect="材质",
         reported_claim="逐部件文本齐",
         observed="「黑色丝绒、金绒或灯芯绒做面料」「上下两层中间用蔑环作衬」「帽口边用两道黑辫子镶嵌」。有具体面料与硬料。",
         method="原文比对",
         verdict="通过", evidence_grade="A",
         source_ref="R20-010",
         note=""),
    dict(check_id="TX-03", layer="③", target="盘盘帽", frame="—",
         aspect="颜色",
         reported_claim="逐部件文本齐",
         observed="「黑色丝绒」——颜色直给；帽花另有黄/红/绿亮片与琉璃泡的分层记述。",
         method="原文比对",
         verdict="通过", evidence_grade="A",
         source_ref="R20-010；R20-011",
         note=""),
    dict(check_id="TX-04", layer="③", target="盘盘帽", frame="—",
         aspect="穿法",
         reported_claim="逐部件文本齐",
         observed="「必须在后脑勺紧束一发髻，将帽戴在其上，再用长衣针固定」；另有「帽口下另有一条士林兰布衬子」。有佩戴位置、固定手段、内衬层次。",
         method="原文比对",
         verdict="通过", evidence_grade="A",
         source_ref="R20-010",
         note=""),
    dict(check_id="TX-05", layer="③", target="盘盘帽", frame="—",
         aspect="是否逐部件（非类名清单）",
         reported_claim="逐部件",
         observed="全段只写帽一件，从形制、褶数、衬料、缘边、帽花、佩戴固定写到内衬，不是七个部件名排开的清单。",
         method="原文比对",
         verdict="通过", evidence_grade="A",
         source_ref="R20-010；R20-README §2（类名清单拒收口径）",
         note=""),
    dict(check_id="TX-06", layer="③", target="盘盘帽", frame="—",
         aspect="同代",
         reported_claim="同代",
         observed="文本 2020（县政府）与 2022（传承人口述），照片 2024；窗口重叠，属同代。",
         method="年份比对",
         verdict="通过", evidence_grade="A",
         source_ref="R20-010（year 2020）;R20-011（year 2022）;E-P001/E-P002（2024-04）",
         note=""),
    dict(check_id="TX-07", layer="③", target="盘盘帽", frame="—",
         aspect="四条独立性",
         reported_claim="逐部件文本齐",
         observed="R20-010（县政府页）与 R20-011（省级传承人杨文焕口述，媒体专题）为两条不同作者／不同通道的文本，60 褶与「帽花在左」两处一致。四要素在两条里都齐。",
         method="来源比对",
         verdict="通过", evidence_grade="A",
         source_ref="docs/atlas-texts-r20-contemporary-parts/by-branch.csv（diannan rows_4of4=12）",
         note="③ 成立与 ② 的单源是两件事：③ 说的是对帽子的文字描述，② 说的是可量数值。"),

    # ---------------- 五 结论
    dict(check_id="RS-01", layer="结论", target="ready 三判据", frame="—",
         aspect="①面≥2（同件）",
         reported_claim="① 成立（正面 8°＋严格侧面 88°，同一件）",
         observed="同件不成立（ID-08）；正面帧不达 0±10（AN-07）。两项独立地否掉①。",
         method="汇总",
         verdict="不通过", evidence_grade="B",
         source_ref="ID-08;AN-07",
         note=""),
    dict(check_id="RS-02", layer="结论", target="ready 三判据", frame="—",
         aspect="②可量比例参照",
         reported_claim="② 成立",
         observed="数值成立（量帽、厘米、显式数值），但单源（MS-04），且与照片无绑定（MS-06），档案出处错挂（MS-05）。按 field-spec 口径②判「过」，但只能记「单源」。",
         method="汇总",
         verdict="单源", evidence_grade="A",
         source_ref="MS-01…MS-06",
         note=""),
    dict(check_id="RS-03", layer="结论", target="ready 三判据", frame="—",
         aspect="③同代原文依据",
         reported_claim="③ 成立",
         observed="四要素齐、逐部件、同代、两条独立文本互证。③ 成立。",
         method="汇总",
         verdict="通过", evidence_grade="A",
         source_ref="TX-01…TX-07",
         note=""),
    dict(check_id="RS-04", layer="结论", target="甸南（剑川／鹤庆交界）", frame="—",
         aspect="三判据合判",
         reported_claim="ready 成立（全库第一个 ready 支系）",
         observed="①不成立、②单源、③成立 → 不满足「三条在同一格上齐」。判降回 partial，缺①。",
         method="汇总",
         verdict="降级", evidence_grade="B",
         source_ref="RS-01…RS-03",
         note="若甸南被降级，全库 ready 仍为 0。"),
]

# 九支系成熟度 v3：甸南复核，其余八支照抄 v2，不做任何改写。
BRANCHES = [
    dict(branch_id="yunlong", branch_cn="云龙（含长新关坪）", status_v2="partial", status_v3="partial",
         recheck_round="否（照抄 v2）", c1="否", c2="否", c3="是", c2_source_count="—", c2_unit="—",
         c3_items="—", missing="①面≥2；②可量", best_cell="头帕/领褂/长衣/长围腰（各 1/3）",
         lane_multiangle="未覆盖", lane_layers="未覆盖", lane_texts="未覆盖（R20 只做周城/喜洲/鹤庆/甸南）",
         why_v3="与 v2 同：无任何部件握两个严格面，亦无可用数值", next_action="补同件另一面＋一次带尺实量",
         status_source="docs/atlas-branch-dossiers-v2/maturity.csv"),
    dict(branch_id="diannan", branch_cn="甸南（剑川／鹤庆交界）", status_v2="partial", status_v3="partial",
         recheck_round="是（本轮严格复核）", c1="否", c2="单源", c3="是", c2_source_count="1", c2_unit="cm",
         c3_items="4/4", missing="①面≥2（同件正＋侧）",
         best_cell="盘盘帽（2/3→复核后仍 2/3）",
         lane_multiangle="路内报「三判据全绿」；本轮复核判 ① 不成立、② 单源、③ 成立",
         lane_layers="层数冲突未裁：四件衬衫／两件比甲 vs 三件长衫；C06（盘盘帽／土锅帽同名异物）已裁定、C07（格格装为套名）已裁定，均不卡 part-04",
         lane_texts="R20-010（县政府 2020）＋R20-011（传承人口述 2022），四要素齐，两条互证",
         why_v3="① 同件不成立（背景与衣装两项对不上）；正面帧 25–40°，不达 0±10。② 30cm 单源（陈萍 2014 谱系），且与照片无绑定。③ 成立。三判据未在同一格上齐。",
         next_action="补「同一顶帽」的正＋侧两帧（同场次、同衣装、最好同框有尺），或对某一顶帽补一次带尺实量并注明该帽的照片编号",
         status_source="本期 recheck-diannan.md 第 1–5 节"),
    dict(branch_id="zhoucheng", branch_cn="周城（大理）", status_v2="partial", status_v3="partial",
         recheck_round="否（照抄 v2）", c1="是", c2="是", c3="否", c2_source_count="1", c2_unit="cm",
         c3_items="部分（头帕／新娘冠 2 格）", missing="③同代原文（整支未齐）",
         best_cell="头帕/新娘冠（各 2/3 → R20 后③可打勾）",
         lane_multiangle="未覆盖", lane_layers="未覆盖", lane_texts="R20 4 条四要素齐；仅头帕与新娘冠可勾，围腰/腰带/裤/鞋缺面料词",
         why_v3="与 v2 同：③ 只部分成立，且 ② 的可量项无同件多面图配对",
         next_action="补围腰／腰带／裤／鞋的面料词（找传承人口述或非遗申报表）",
         status_source="docs/atlas-branch-dossiers-v2/maturity.csv；R20 by-branch.csv"),
    dict(branch_id="xizhou", branch_cn="喜洲（大理）", status_v2="not-ready", status_v3="not-ready",
         recheck_round="否（照抄 v2）", c1="否", c2="否", c3="否", c2_source_count="0", c2_unit="—",
         c3_items="0/4", missing="①面≥2；②可量；③同代原文", best_cell="—",
         lane_multiangle="未覆盖", lane_layers="未覆盖", lane_texts="R20 0 条独立合格（唯一点名喜洲的句子与周城共用）",
         why_v3="与 v2 同：三判据皆无", next_action="补同件另一面＋带尺实量＋喜洲独立逐部件文本",
         status_source="docs/atlas-branch-dossiers-v2/maturity.csv"),
    dict(branch_id="fengyu", branch_cn="凤羽（洱源）", status_v2="partial", status_v3="partial",
         recheck_round="否（照抄 v2）", c1="否", c2="否", c3="是", c2_source_count="—", c2_unit="—",
         c3_items="—", missing="①面≥2；②可量", best_cell="头帕（1/3）",
         lane_multiangle="未覆盖", lane_layers="未覆盖", lane_texts="未覆盖",
         why_v3="与 v2 同", next_action="补同件另一面＋一次带尺实量",
         status_source="docs/atlas-branch-dossiers-v2/maturity.csv"),
    dict(branch_id="dengchuan-yousuo", branch_cn="邓川右所（洱源）", status_v2="partial", status_v3="partial",
         recheck_round="否（照抄 v2）", c1="否", c2="否", c3="是", c2_source_count="—", c2_unit="—",
         c3_items="—", missing="①面≥2；②可量", best_cell="头帕（1/3）",
         lane_multiangle="未覆盖", lane_layers="未覆盖", lane_texts="未覆盖",
         why_v3="与 v2 同", next_action="补同件另一面＋一次带尺实量",
         status_source="docs/atlas-branch-dossiers-v2/maturity.csv"),
    dict(branch_id="heqing", branch_cn="鹤庆（松桂六合）", status_v2="partial", status_v3="partial",
         recheck_round="否（照抄 v2）", c1="否", c2="是", c3="否", c2_source_count="1", c2_unit="寸/尺",
         c3_items="部分（头饰格）", missing="①面≥2；③同代原文（整支）", best_cell="头帕（1/3 → R20 后③可打勾）",
         lane_multiangle="未覆盖", lane_layers="未覆盖", lane_texts="R20 5 条四要素齐（头巾/包头）；上衣三件套缺面料，绑腿缺颜色",
         why_v3="与 v2 同：③ 只头饰格成立，①仍无同件两面",
         next_action="补头饰同件另一面；上衣三件套补面料词",
         status_source="docs/atlas-branch-dossiers-v2/maturity.csv；R20 by-branch.csv"),
    dict(branch_id="lanping", branch_cn="兰坪（含拉玛／那马）", status_v2="not-ready", status_v3="not-ready",
         recheck_round="否（照抄 v2）", c1="否", c2="否", c3="否", c2_source_count="0", c2_unit="—",
         c3_items="0/4", missing="①面≥2；②可量；③同代原文", best_cell="—",
         lane_multiangle="未覆盖", lane_layers="未覆盖", lane_texts="未覆盖",
         why_v3="与 v2 同", next_action="补同件另一面＋带尺实量",
         status_source="docs/atlas-branch-dossiers-v2/maturity.csv"),
    dict(branch_id="jinhua", branch_cn="金华（剑川）", status_v2="not-ready", status_v3="not-ready",
         recheck_round="否（照抄 v2）", c1="否", c2="否", c3="否", c2_source_count="0", c2_unit="—",
         c3_items="0/4", missing="①面≥2；②可量；③同代原文", best_cell="—",
         lane_multiangle="未覆盖", lane_layers="未覆盖", lane_texts="未覆盖",
         why_v3="与 v2 同", next_action="补同件另一面＋带尺实量",
         status_source="docs/atlas-branch-dossiers-v2/maturity.csv"),
]

Q_HEAD = ["check_id", "layer", "target", "frame", "aspect", "reported_claim",
          "observed", "method", "verdict", "evidence_grade", "source_ref", "note"]
M_HEAD = ["branch_id", "branch_cn", "status_v2", "status_v3", "recheck_round",
          "c1", "c2", "c3", "c2_source_count", "c2_unit", "c3_items", "missing",
          "best_cell", "lane_multiangle", "lane_layers", "lane_texts",
          "why_v3", "next_action", "status_source"]
M_ALIAS = {}


def write_csv(path, head, rows, header=None):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header or head)
        for r in rows:
            w.writerow([r[k] for k in head])


def assertions(qrows, mrows):
    errs = []
    if len(mrows) != 9:
        errs.append("maturity 行数 %d != 9" % len(mrows))
    if len({r["branch_id"] for r in mrows}) != 9:
        errs.append("branch_id 有重复")
    if len({r["check_id"] for r in qrows}) != len(qrows):
        errs.append("check_id 有重复")
    if [r for r in mrows if r["status_v3"] == "ready"]:
        errs.append("出现 ready 行；本轮全库 ready 必须为 0")
    for r in qrows:
        if r["verdict"] not in ("通过", "不通过", "不可判", "单源", "降级"):
            errs.append("verdict 非法：%s" % r["check_id"])
        if r["evidence_grade"] not in ("A", "B", "C"):
            errs.append("evidence_grade 非法：%s" % r["check_id"])
    if [r for r in qrows if r["layer"] not in ("同件", "角度", "量", "③", "结论")]:
        errs.append("layer 非法")
    dn = [r for r in mrows if r["branch_id"] == "diannan"]
    if len(dn) != 1 or dn[0]["status_v3"] != "partial":
        errs.append("甸南必须一行且为 partial")
    if dn[0]["recheck_round"].startswith("否"):
        errs.append("甸南必须标记为本轮复核")
    others = [r for r in mrows if r["branch_id"] != "diannan"]
    if any(r["status_v3"] != r["status_v2"] for r in others):
        errs.append("非甸南支系的 v3 状态必须等于 v2")
    if sum(1 for r in mrows if r["status_v3"] == "partial") != 6:
        errs.append("partial 支数应为 6（甸南维持 partial，其余照抄 v2）")
    # 结论行必须写明全库 ready=0
    if not any("ready 仍为 0" in r["note"] for r in qrows):
        errs.append("缺少「全库 ready 仍为 0」的结论行")
    return errs


CSS = """
:root{--ink:#1d1d1f;--muted:#6b6b70;--line:#d9d9de;--bg:#fbfbf9;--pass:#1c6b3a;--fail:#9a2b2b;--hold:#7a5b00;--down:#7b2d78}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:36px 24px 72px}
h1{font-size:27px;line-height:1.35;margin:0 0 6px}
h2{font-size:19px;margin:38px 0 10px;padding-top:14px;border-top:1px solid var(--line)}
h3{font-size:15px;margin:20px 0 8px}
.sub{color:var(--muted);font-size:13px;margin:0 0 20px}
.box{background:#fff;border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:14px 0}
.box.verdict{border-left:4px solid var(--fail)}
table{width:100%;border-collapse:collapse;background:#fff;font-size:13.5px;table-layout:fixed}
th,td{border:1px solid var(--line);padding:8px 9px;vertical-align:top;text-align:left;overflow-wrap:anywhere;word-break:break-word}
th{background:#f3f3ef;font-weight:600}
td.n{white-space:normal}
.v{font-weight:600;white-space:nowrap}
.v.pass{color:var(--pass)}.v.fail{color:var(--fail)}.v.hold{color:var(--hold)}.v.down{color:var(--down)}
.small{color:var(--muted);font-size:12.5px}
.kv{display:grid;grid-template-columns:120px 1fr;gap:6px 14px;margin:0}
.kv dt{color:var(--muted)}
.kv dd{margin:0}
@media (max-width:720px){
  .wrap{padding:20px 12px 48px}
  h1{font-size:21px}
  table{border:0;background:transparent;table-layout:auto}
  colgroup{display:none}
  thead{display:none}
  tbody tr{display:block;background:#fff;border:1px solid var(--line);border-radius:10px;margin:0 0 12px;padding:4px 2px}
  tbody td{display:block;border:0;border-bottom:1px dashed var(--line);padding:7px 10px}
  tbody tr td:last-child{border-bottom:0}
  tbody td::before{content:attr(data-l);display:block;color:var(--muted);font-size:11.5px;letter-spacing:.02em;margin-bottom:2px}
  tbody td.n{white-space:normal}
  .kv{grid-template-columns:1fr}
}
@media print{body{background:#fff}}
"""


def esc(x):
    return html.escape(str(x))


def vclass(v):
    return {"通过": "pass", "不通过": "fail", "单源": "hold", "不可判": "hold", "降级": "down"}.get(v, "")


def render(qrows, mrows):
    layers = ["同件", "角度", "量", "③", "结论"]
    parts = []
    parts.append("""<h1>甸南盘盘帽独立复核 · 九支系成熟度 v3</h1>
<p class="sub">docs/atlas-branch-dossiers-v3 · 2026-12-26 · 只复核甸南一格；其余八支照抄 v2，不改一字。strict／publishable 一律 0，只用 evidence_grade。</p>

<div class="box verdict">
<strong>结论：ready 不成立，降回 partial。</strong><br>
① 面数不成立——两帧不是同一件（背景、衣装两项对不上），且正面帧约 25–40°，不达 0±10；<br>
② 可量数值成立但<strong>单源</strong>（陈萍 2014 一文及其转录），且与照片里的那顶帽无绑定；<br>
③ 同代逐部件文本成立，四要素齐（部位／材质／颜色／穿法），两条独立文本互证。<br>
<strong>若甸南被降级，则全库 ready 仍为 0。</strong>
</div>
""")
    for L in layers:
        rows = [r for r in qrows if r["layer"] == L]
        if not rows:
            continue
        title = {"同件": "一 · 同件复核（两帧是不是同一件）",
                 "角度": "二 · 角度复核（8° / 88° 是否落在 ±10）",
                 "量": "三 · 可量复核（30／15／60 从哪来）",
                 "③": "四 · 判据③复核（部位＋材质＋颜色＋穿法）",
                 "结论": "五 · 结论"}[L]
        parts.append("<h2>%s</h2>" % esc(title))
        parts.append('<table><colgroup><col style="width:6%"><col style="width:18%"><col style="width:9%">'
                     '<col style="width:39%"><col style="width:10%"><col style="width:5%"><col style="width:13%">'
                     '</colgroup><thead><tr>' + "".join(
            "<th>%s</th>" % esc(h) for h in ["编号", "对象／方面", "报称", "实测／所见", "判定", "等级", "出处"]) +
            "</tr></thead><tbody>")
        for r in rows:
            parts.append(
                '<tr><td class="n" data-l="编号">%s</td>'
                '<td data-l="对象／方面"><b>%s</b><br><span class="small">%s</span></td>'
                '<td data-l="报称">%s</td>'
                '<td data-l="实测／所见">%s</td>'
                '<td class="n" data-l="判定"><span class="v %s">%s</span><br><span class="small">%s</span></td>'
                '<td class="n" data-l="等级">%s</td>'
                '<td data-l="出处"><span class="small">%s</span></td></tr>' % (
                    esc(r["check_id"]), esc(r["target"]), esc(r["frame"]), esc(r["reported_claim"]),
                    esc(r["observed"]), vclass(r["verdict"]), esc(r["verdict"]), esc(r["method"]),
                    esc(r["evidence_grade"]), esc(r["source_ref"])))
        parts.append("</tbody></table>")

    parts.append("<h2>六 · 九支系成熟度 v3</h2>")
    parts.append('<table><colgroup><col style="width:19%"><col style="width:7%"><col style="width:7%">'
                 '<col style="width:7%"><col style="width:7%"><col style="width:7%"><col style="width:21%">'
                 '<col style="width:25%"></colgroup><thead><tr>' + "".join("<th>%s</th>" % esc(h) for h in
                 ["支系", "v2", "v3", "①同件两面", "②可量", "③同代文", "缺哪条", "本轮"]) +
                 "</tr></thead><tbody>")
    for r in mrows:
        parts.append('<tr><td data-l="支系"><b>%s</b><br><span class="small">%s</span></td>'
                     '<td class="n" data-l="v2">%s</td><td class="n" data-l="v3"><b>%s</b></td>'
                     '<td class="n" data-l="①">%s</td><td class="n" data-l="②">%s</td>'
                     '<td class="n" data-l="③">%s</td><td data-l="缺哪条">%s</td>'
                     '<td data-l="本轮"><span class="small">%s</span></td></tr>' % (
                         esc(r["branch_cn"]), esc(r["branch_id"]), esc(r["status_v2"]),
                         esc(r["status_v3"]), esc(r["c1"]), esc(r["c2"]), esc(r["c3"]),
                         esc(r["missing"]), esc(r["recheck_round"])))
    parts.append("</tbody></table>")

    parts.append("""<h2>七 · 口径与边界</h2>
<div class="box"><dl class="kv">
<dt>ready 三判据</dt><dd>① 同件正／侧／背至少两面（严格 90°侧、0°正、180°背，各 ±10）② 可量比例参照（显式数值，不由像素反推）③ 同代逐部件原文（部位＋材质＋颜色＋穿法四要素齐）</dd>
<dt>本轮范围</dt><dd>只复核甸南盘盘帽一格；其余八支照抄 v2 状态，不改。</dd>
<dt>不做什么</dt><dd>不采集、不绘图、不联系机构、不登录、不绕墙；不做形制结论之外的任何推断。</dd>
<dt>strict／publishable</dt><dd>全 0。只使用 evidence_grade（A／B／C）。</dd>
<dt>净新</dt><dd>0 幅。本轮未登记任何新照片；复核所用两帧为已登记 E-P001／E-P002。</dd>
</dl></div>
<p class="small">数据源：quadrant-checks.csv（%d 条） · maturity-v3.csv（%d 条）。本页单文件、无外链、无图片。</p>
""" % (len(qrows), len(mrows)))
    return ("<!doctype html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>甸南盘盘帽复核 · 九支系成熟度 v3</title><style>%s</style></head>"
            "<body><div class=\"wrap\">%s</div></body></html>" % (CSS, "".join(parts)))


def main():
    check_only = "--check" in sys.argv
    errs = assertions(QUADRANT, BRANCHES)
    if check_only:
        if errs:
            print("\n".join("FAIL " + e for e in errs))
            sys.exit(1)
        print("· quadrant=%d maturity=%d" % (len(QUADRANT), len(BRANCHES)))
        print("OK")
        return
    if errs:
        print("\n".join("FAIL " + e for e in errs))
        sys.exit(1)
    write_csv(os.path.join(OUT, "quadrant-checks.csv"), Q_HEAD, QUADRANT)
    write_csv(os.path.join(OUT, "maturity-v3.csv"), M_HEAD, BRANCHES,
              header=["branch_id", "branch_cn", "status_v2", "status_v3", "recheck_round",
                      "c1_faces_same_item", "c2_measurable", "c3_same_era_text",
                      "c2_source_count", "c2_unit", "c3_items_4of4", "missing_criteria",
                      "best_cell", "lane_multiangle", "lane_layers", "lane_texts",
                      "why_v3", "next_action", "status_source"])
    os.makedirs(BUILD, exist_ok=True)
    page = render(QUADRANT, BRANCHES)
    with open(os.path.join(BUILD, "report.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    with open(os.path.join(OUT, "report.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print("· quadrant=%d maturity=%d" % (len(QUADRANT), len(BRANCHES)))
    print("· wrote quadrant-checks.csv, maturity-v3.csv, report.html")
    print("OK")


if __name__ == "__main__":
    main()
