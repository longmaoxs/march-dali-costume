#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 V&A 白族头饰四件 · 独立复核（recheck）四表生成。

用法：
    python3 build_tables.py matrix   # -> recheck-matrix.csv
    python3 build_tables.py frame    # -> frame-audit.csv
    python3 build_tables.py dims     # -> dims-audit.csv + second-source-log.csv
    python3 build_tables.py license  # -> license.csv
    python3 build_tables.py all

数据来源：2026-12-26 逐页重读四张 V&A 藏品页（O1807536/37/38/39）与其 IIIF manifest，
并逐帧打开 20 张 framemark 原图目视判读。**未采任何新图**，净新 0。
"""

import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

ITEMS = {
    "R20VA-001": ("FE.148-2025", "O1807536", "https://collections.vam.ac.uk/item/O1807536/"),
    "R20VA-002": ("FE.149-2025", "O1807537", "https://collections.vam.ac.uk/item/O1807537/"),
    "R20VA-003": ("FE.150-2025", "O1807538", "https://collections.vam.ac.uk/item/O1807538/"),
    "R20VA-004": ("FE.151:1, 2-2025", "O1807539", "https://collections.vam.ac.uk/item/O1807539/"),
}

# ---------------------------------------------------------------- recheck-matrix
# verdict 三态：支持 / 推翻 / 不可判
MATRIX = [
    # ---- ① 同件（4 件共同起点的三个分问）
    ("R20VA-001", "①", "同号作为『归属同一登录号』的证据",
     "同号即铁证，同一性不再是待证事项",
     "20 帧的 image_id 全部落在各自 item 页的图片集内，四页 ID 集合互不交集（实测无跨号）；这是记录级归属，属馆方编目链条，A 级",
     "支持", "方向一致，但『铁证』二字过度：记录级归属证明的是『编目为此件』，不是『物理同一』",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),
    ("R20VA-002", "①", "同号作为归属证据",
     "同号即铁证",
     "6 帧全在本页；人台为同一具黑漆头模、同一粉色发带、同一布景，跨帧布景连续性可作旁证",
     "支持", "同上；本件另有布景连续性旁证，弱于『铁证』但强于仅同号",
     "https://collections.vam.ac.uk/item/O1807537/", "A"),
    ("R20VA-003", "①", "同号作为归属证据",
     "同号即铁证",
     "4 帧全在本页；平置同布景，两面互为镜像（穗在右／穗在左）",
     "支持", "同上",
     "https://collections.vam.ac.uk/item/O1807538/", "A"),
    ("R20VA-004", "①", "同号作为归属证据",
     "同号即铁证",
     "6 帧全在本页；但本件页面明写 consists of 2 parts，登录号为 FE.151:1, 2 两件合号",
     "不可判", "同号在这一件上只到『同一登录号下的两个部件』，不能替代『同一件器物』判据；7861 的面料与其馀五帧不同（见 frame-audit）",
     "https://collections.vam.ac.uk/item/O1807539/", "A"),

    ("R20VA-001", "①", "同号是否足以免证『同一物理器物』",
     "同一性在本轮不再是待证事项（全库第一次）",
     "同号＋两帧镜像一致，够作稳定判据；但『免证』不成立：编目归属不能排除错挂，也不能分辨部件。另 148/150/149 同作坊、同面料家族，『另一件同款』在逻辑上未被排除",
     "推翻", "『免证』是把结论当前提；正确写法是『记录级归属成立，物理同一靠同号＋镜像一致旁证，判据①可用但不叫铁证』",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),

    ("R20VA-001", "①", "内表面与外表面互为对置面＝不可能是两件",
     "一面花绣一面条纹衬里，这种两面构造不可能来自两件不同器物",
     "1191 外绣＋1190 反向面，穗位镜像一致，确是同一件的正反；但『不可能来自两件』无鉴别力：148/149/150 同作坊、同为『正面绣＋背面红绿条纹棉布』，两件同款各拍一面同样成立",
     "推翻", "论证形式是循环：从『两面构造属同一件』推出『所以是同一件』。可作为一致性旁证，不能作为同一性证明",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),
    ("R20VA-003", "①", "内表面与外表面互为对置面＝不可能是两件",
     "同 148",
     "1200 正面梅花＋1199 反向面，穗位镜像一致；同理无鉴别力",
     "推翻", "同 148；且本件正反两面均无跨件唯一标识（无编号签、无破损点）",
     "https://collections.vam.ac.uk/item/O1807538/", "A"),

    ("R20VA-001", "①", "0/90/180 严格面数",
     "2 面（正 0／背 180），可进 ready（限两面）",
     "1191≈0（±8）实打实；1190≈180 但机身略俯，且宽面质材与著录『reverse 为红绿条纹棉布』不完全吻合，仍可读作反向面。计 2 面成立",
     "支持", "面数一致；但『1190＝reverse』这一格的图像证据本身弱，须在 v 表记不确定",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),
    ("R20VA-002", "①", "0/90/180 严格面数",
     "3 面（0／90／180）",
     "1195≈0、1193＝正侧 90（人台剪影，头部侧廓成立）、1194≈180（略俯 10-15°）",
     "支持", "三面成立；1194 的俯角使 180 略软，但在带内",
     "https://collections.vam.ac.uk/item/O1807537/", "A"),
    ("R20VA-003", "①", "0/90/180 严格面数",
     "2 面（正 0／背 180）",
     "1200≈0、1199≈180；1197/1198 为端向斜视，不落带",
     "支持", "一致",
     "https://collections.vam.ac.uk/item/O1807538/", "A"),
    ("R20VA-004", "①", "0/90/180 严格面数",
     "3 面（0／90／180）",
     "1204≈0（略俯）、1202＝正侧 90、1203≈180（略俯 10°）；三帧都是裹毛巾＋扎染的那一件，部件归属单一",
     "支持", "面数成立；但只是 :1/:2 中『戴在头模上的那一件』的三面，另一部件（7861 绿绒面）无面",
     "https://collections.vam.ac.uk/item/O1807539/", "A"),

    ("R20VA-001", "①", "平置件给不出 90° 的原因",
     "平置只能给外表面/内表面两面，结构上永远没有 90°",
     "平置与 90° 无因果关系：器物平放时绕竖轴转 90° 即可拍侧立面，看清厚度与弓高；本组缺 90° 是这次拍摄没拍，不是器物结构不允许",
     "推翻", "伪几何断言。正确写法：『本组平置拍摄未提供 90° 帧』——缺项属拍摄，不属结构",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),
    ("R20VA-003", "①", "平置件给不出 90° 的原因",
     "同 148（『结构上永远没有 90°』）",
     "同 148",
     "推翻", "同上。另 150 的端向斜视帧（1197/1198）已能看到端面厚度，说明侧向并非不可能，只是没给正侧",
     "https://collections.vam.ac.uk/item/O1807538/", "A"),

    ("ALL", "①", "『±10°』这一精度的可验证性",
     "逐帧判 0／90／180 是否达 ±10",
     "20 帧无同框参照尺、无角度基准、无人台转台刻度，镜头畸变未校正；角度只能给目视估计（±12~15°），可判『落在哪个带』，不可判『是否 ±10』",
     "推翻", "『±10 达标』这种度量级结论本轮不可得；改为 band 判定＋不确定度。带名判定本身可用（支持），精度断言不成立",
     "—", "A"),

    # ---- ② 尺寸
    ("R20VA-001", "②", "18 个量的数值与单位逐条可复",
     "18 个量、cm、来自 Dimensions 字段",
     "逐条重抄 18 个量，数值与单位全部复现；148 五量、149 四量、150 五量、151 四量",
     "支持", "数值层面零差错",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),
    ("R20VA-001", "②", "approx. 限定词的归属",
     "外弧长 55 标 approx.",
     "页面原文把 (approx.) 挂在 Thickness: 5cm 这一条之后，Outer curve length: 55cm 无标注",
     "推翻", "挂错位置：软的是『厚度 5cm』，硬的是『外弧长 55cm』。此错正好把最需谨慎的厚度当成硬数、把可作比尺的弧长当成约数",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),
    ("R20VA-002", "②", "approx. 限定词的归属",
     "无（页面未标 approx.）",
     "149 四条均无 (approx.)",
     "支持", "一致",
     "https://collections.vam.ac.uk/item/O1807537/", "A"),
    ("R20VA-003", "②", "approx. 限定词的归属",
     "无",
     "150 五条均无 (approx.)",
     "支持", "一致",
     "https://collections.vam.ac.uk/item/O1807538/", "A"),
    ("R20VA-004", "②", "approx. 限定词的归属",
     "无",
     "151 四条均无 (approx.)；页面亦无 Fringe length 一条",
     "支持", "一致",
     "https://collections.vam.ac.uk/item/O1807539/", "A"),

    ("R20VA-001", "②", "第二独立源",
     "全部单源（V&A 藏品页）",
     "检索制作者（Duan Piyong／段批用）、V&A 2025 入藏与 Dimensions 展相关报道、云南／大理同批入藏报道、聚合站镜像；未获第二源",
     "支持", "确为单源。聚合站镜像属同源，不计第二源",
     "second-source-log.csv", "A"),
    ("R20VA-002", "②", "第二独立源", "全部单源", "同上", "支持", "同上", "second-source-log.csv", "A"),
    ("R20VA-003", "②", "第二独立源", "全部单源", "同上", "支持", "同上", "second-source-log.csv", "A"),
    ("R20VA-004", "②", "第二独立源", "全部单源", "同上", "支持", "同上", "second-source-log.csv", "A"),

    ("ALL", "②", "『单源算过』这条门槛",
     "单源馆藏著录算『过』，但不到 strict",
     "『单源是否足以让②过』是口径选择，不是材料事实；本轮材料只能证明『有一个自洽的单源』",
     "不可判", "复核不给终裁：交用户拍板。复核方只能写『②在材料上为单源自洽，够不够由口径决定』",
     "—", "A"),
    ("ALL", "②", "量的定义与测量法",
     "外弧长／内弧长／高／厚／穗长",
     "四页均未著录量法（贴面量／弦长／含穗根否）、亦未说明厚度的取点。Outer/Inner curve length 非标准术语，无定义句",
     "不可判", "数值可抄，作为比尺用之前须先接受这五个量的定义；改画/缩放引用时属推断，须标 inferred",
     "—", "A"),

    # ---- ③ 四项（16 格）
    ("R20VA-001", "③", "部位", "✓ 前脸／上缘／顶部／内表面",
     "原文给 front / upper edge / top / reverse 四个表面区，属装饰区位与正反两面，无一处写到结构部位（冠体、侧翼、内腔、穗根、系带）",
     "支持", "通过但偏弱：区位写得清，结构部件一个没写。判『部位』成立须在表里注明仅为表面区位",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),
    ("R20VA-001", "③", "材质", "✓ 手织棉、十字绣、亮片、棉线",
     "Materials and techniques 四项具名，物理描述另给条纹衬里为手织棉",
     "支持", "一致",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),
    ("R20VA-001", "③", "颜色", "✓ 白绣／蓝地／彩片／蓝白穗／红绿条纹",
     "正文直给『white cross stitch…on a blue ground』『coloured sequins』『Blue and white fringes』『red- and green-striped』，主体底色与绣线色都有",
     "支持", "一致，是四件里颜色写得最全的一件",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),
    ("R20VA-001", "③", "穿法", "✓ 发辫＋红毛线固定",
     "『secured on top of the head with the wearer's long plaits and red woollen cord』——固着位置＋固着物＋固着方式俱全",
     "支持", "一致",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),

    ("R20VA-002", "③", "部位", "✓ 前脸／下缘／顶部／内表面",
     "front / lower edge / top / reverse；summary 另写『Both the front and back feature elaborate embroidery』，正背两面都点到",
     "支持", "偏弱程度同 148，但多一句『正面与背面皆有绣』",
     "https://collections.vam.ac.uk/item/O1807537/", "A"),
    ("R20VA-002", "③", "材质", "✓ 手织棉、丝线绣、亮片、玻璃珠",
     "四项具名；summary 另提 silver studs（银钉），未进 Materials 字段",
     "支持", "一致；银钉只见于叙述行，引用时须注明层级",
     "https://collections.vam.ac.uk/item/O1807537/", "A"),
    ("R20VA-002", "③", "颜色", "✓ 彩丝／红黄蓝珠／蓝白穗／红绿条纹",
     "『coloured silks』『Red, yellow and blue glass beads』『blue and white cotton fringes』『red and green stripes』",
     "支持", "一致",
     "https://collections.vam.ac.uk/item/O1807537/", "A"),
    ("R20VA-002", "③", "穿法", "✓ 假辫＋红毛线",
     "『secured on top of the head with the wearer's long plaits or, as in this example, a false plait, and red woollen cord』——本件特异性（假辫）也交代了",
     "支持", "一致",
     "https://collections.vam.ac.uk/item/O1807537/", "A"),

    ("R20VA-003", "③", "部位", "✓ 前脸／下缘／顶部／内表面",
     "front / lower edge / top / reverse 四处齐",
     "支持", "同 148/149 偏弱",
     "https://collections.vam.ac.uk/item/O1807538/", "A"),
    ("R20VA-003", "③", "材质", "✓ 手织棉、棉线、戳绣、亮片、玻璃珠",
     "Materials 五项具名",
     "支持", "一致",
     "https://collections.vam.ac.uk/item/O1807538/", "A"),
    ("R20VA-003", "③", "颜色", "✓ 白蓝珠／白穗／红绿条纹（判 1）",
     "正面主体（戳绣梅花）颜色全篇未著录：只说 stylised plum blossoms worked in cotton yarn。页面给出的颜色只有珠穗（white and blue）、穗（white）、衬里（red and green stripes）——全是配饰与衬里，非主体色",
     "推翻", "把配饰色当主体色打勾。按『颜色须给到主体色』的口径，150 的颜色项不成立 → ③ 从 3/4 降为 2/4",
     "https://collections.vam.ac.uk/item/O1807538/", "A"),
    ("R20VA-003", "③", "穿法", "✗ 缺（判 0）",
     "全篇只有『Married women in Dali traditionally wear similar padded headdresses as part of their everyday dress』，讲场合；无发辫、无线绳、无别针、无固定位置。逐句核全文确认无第二处",
     "支持", "同意缺；且确认不能从别处句子补——本页没有可补的句子",
     "https://collections.vam.ac.uk/item/O1807538/", "A"),

    ("R20VA-004", "③", "部位", "✓ 前脸／顶部／内表面",
     "front / top / reverse 三处；无 lower edge（本件无珠穗缘）",
     "支持", "一致",
     "https://collections.vam.ac.uk/item/O1807539/", "A"),
    ("R20VA-004", "③", "材质", "✓ 毛巾、扎染、亮片、玻璃珠、棉线、绒",
     "Materials 六项；velvet 只在 Brief description 出现，未进 Materials 字段",
     "支持", "绒的层级须注明（叙述行，非字段）",
     "https://collections.vam.ac.uk/item/O1807539/", "A"),
    ("R20VA-004", "③", "颜色", "✓ 靛蓝扎染／彩片／蓝白穗／红绿条纹",
     "『indigo resist-dyed towel』为主体色，另有彩色亮片、蓝白穗、红绿条纹",
     "支持", "一致，主体色明确",
     "https://collections.vam.ac.uk/item/O1807539/", "A"),
    ("R20VA-004", "③", "穿法", "✓ 发藏于内＋别针固定",
     "『the hair is tucked inside rather than worn outside the headdress』＋『secured with a pin』。但别针固定在何处（巾与冠之间／冠与发之间）未写",
     "支持", "方向对、程度偏弱：有固着手段，无固着对象",
     "https://collections.vam.ac.uk/item/O1807539/", "A"),

    # ---- ④ 许可（逐件）
    ("R20VA-001", "④", "图片许可类型", "页面明确商业化需 contact Licensing；非商业可用",
     "manifest license 指向 V&A 网站条款（非 CC）；attribution『©Victoria and Albert Museum, London』；下载条款：非商业研究/私学、教学、非商业出版（≤A5、印数≤4000）、非商业在线（≤768px、≤5 年）",
     "支持", "同意『非商业可用』，但须写死：V&A 自有条款，非 CC，无 CC BY",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),
    ("R20VA-001", "④", "再分发", "（上游未判）",
     "条款只允许『非商业研究/教学使用』『内文使用』『≤768px 在线』；高分辨率原图再分发、开放数据式分发均未授权",
     "推翻", "上游把④整条留空即等于默认可分发。按 01-evidence，应记 license_class=internal-only",
     "https://www.vam.ac.uk/info/va-websites-terms-conditions", "A"),
    ("R20VA-001", "④", "能否作图鉴出版素材", "（上游未判，publishable 保持 0）",
     "图鉴属出版：印刷限 A5、印数≤4000、单次单版、仅内文；整页图版通常超 A5，且图鉴发行量/渠道不可控 → 需走 commercial terms 逐图授权。当前无任何书面许可",
     "推翻", "结论只能是『许可状态＝未获书面许可／internal-only』，不得写成可出版；更不得把 publishable 置 1",
     "https://www.vam.ac.uk/info/va-websites-terms-conditions", "A"),

    ("R20VA-002", "④", "图片许可类型", "同上", "同上（本页 manifest/T&C 同源）", "支持", "同 148", "https://collections.vam.ac.uk/item/O1807537/", "A"),
    ("R20VA-002", "④", "再分发", "（未判）", "同上", "推翻", "同 148", "https://www.vam.ac.uk/info/va-websites-terms-conditions", "A"),
    ("R20VA-002", "④", "能否作图鉴出版素材", "（未判）", "同上", "推翻", "同 148", "https://www.vam.ac.uk/info/va-websites-terms-conditions", "A"),

    ("R20VA-003", "④", "图片许可类型", "同上", "同上", "支持", "同 148", "https://collections.vam.ac.uk/item/O1807538/", "A"),
    ("R20VA-003", "④", "再分发", "（未判）", "同上", "推翻", "同 148", "https://www.vam.ac.uk/info/va-websites-terms-conditions", "A"),
    ("R20VA-003", "④", "能否作图鉴出版素材", "（未判）", "同上", "推翻", "同 148", "https://www.vam.ac.uk/info/va-websites-terms-conditions", "A"),

    ("R20VA-004", "④", "图片许可类型", "同上", "同上", "支持", "同 148", "https://collections.vam.ac.uk/item/O1807539/", "A"),
    ("R20VA-004", "④", "再分发", "（未判）", "同上", "推翻", "同 148", "https://www.vam.ac.uk/info/va-websites-terms-conditions", "A"),
    ("R20VA-004", "④", "能否作图鉴出版素材", "（未判）", "同上", "推翻", "同 148", "https://www.vam.ac.uk/info/va-websites-terms-conditions", "A"),

    # ---- ⑤ 支系归属（单判，不跟上一路）
    ("R20VA-001", "⑤", "村名是否出现在著录字段内",
     "村名只出现在叙述段（未判其字段属性）",
     "「Zhou Cheng」在本页出现 2 次，全部在 </table> 之后的 <div class=\"object-page__summary\"> 策展叙述块内；Place of origin 字段是受控词条（id_place=x29911=Yunnan）。半结构化的 Brief description 写的是 Dali City，不是村",
     "推翻", "「字段层到省、村名在叙述段」只说对一半：Brief 字段到市，村名连 Brief 都不进。三层必须分开记：字段=Yunnan／Brief=Dali City／叙述=Zhou Cheng",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),
    ("R20VA-002", "⑤", "村名是否出现在著录字段内",
     "同 148",
     "同 148：2 次均在 summary 块；Place 字段=x29911（Yunnan）；Brief=Dali City",
     "推翻", "同上",
     "https://collections.vam.ac.uk/item/O1807537/", "A"),
    ("R20VA-003", "⑤", "村名是否出现在著录字段内",
     "同 148",
     "同 148：2 次均在 summary 块；Place 字段=x29911（Yunnan）；Brief=Dali City",
     "推翻", "同上",
     "https://collections.vam.ac.uk/item/O1807538/", "A"),
    ("R20VA-004", "⑤", "村名是否出现在著录字段内",
     "151 无村名，只到 Dali City",
     "全页「Zhou Cheng」0 次；Place 字段=x29911（Yunnan）；Brief=Dali City",
     "推翻", "前半句（无村名）成立，但『只能落市』的理由要改：不只叙述段没写，Brief 字段也只到市",
     "https://collections.vam.ac.uk/item/O1807539/", "A"),

    ("R20VA-001", "⑤", "叙述段村名能否把器物升到支系级",
     "据叙述段判 dali-zhoucheng，置信 medium",
     "叙述段是馆方原文（A 级），按本库『村籍须有原文依据才落村』可得：可落周城。但只能记『叙述层·medium』，与字段级村籍不同权；升级仍缺征集地、采集人、作坊地址",
     "支持", "方向对，但须写死证据层级为『叙述层』，并注明这不是字段级村籍",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),
    ("R20VA-002", "⑤", "叙述段村名能否升支系级", "同 148",
     "同 148（同句式）", "支持", "同上", "https://collections.vam.ac.uk/item/O1807537/", "A"),
    ("R20VA-003", "⑤", "叙述段村名能否升支系级", "同 148",
     "同 148（同句式）", "支持", "同上", "https://collections.vam.ac.uk/item/O1807538/", "A"),
    ("R20VA-004", "⑤", "叙述段村名能否升支系级",
     "151 记 unknown，只能落市",
     "叙述段无村名、Brief 只到 Dali City；大理市不能反推周城",
     "推翻", "『unknown + 落市』的结论本身对，但理由要改：不是『叙述段没写』，而是三层（字段/ Brief /叙述）全都止于市",
     "https://collections.vam.ac.uk/item/O1807539/", "A"),

    ("ALL", "⑤", "三件的周城村名是否互为独立证据",
     "三件各记 medium，等于三次互证",
     "148/149/150 的村名出自同一句式（Originating from Zhou Cheng village in Dali, Yunnan province, this…），措辞与结构一致，属同一策展叙述模板的复用；按 01-evidence 独立性原则，共享同一表述来源者合并计 1 份",
     "推翻", "三件只提供 1 份村籍证据，不是 3 份。这直接影响支系判定的置信度算法：不能按『三件独立互证』加权",
     "https://collections.vam.ac.uk/item/O1807536/", "A"),

    # ---- ⑥ 151 帧数复查
    ("R20VA-004", "⑥", "151 的帧数",
     "前轮 5 帧，本轮补 7861 实为 6 帧",
     "自数：1201/1202/1203/1204/1205/7861 共 6 个唯一 ID，与页面 images 计数一致",
     "支持", "6 帧确认；但『补读』的定性要改（见 ⑥-2/⑥-3）",
     "https://collections.vam.ac.uk/item/O1807539/", "A"),
    ("R20VA-004", "⑥", "补读 7861 是否改变 ① 面数",
     "判 0 面，故面数不变（仍 3）",
     "7861 是斜俯单体帧，视向不落 0/90/180 任一立面；补读后计面仍为 3（1204=0／1202=90／1203=180）",
     "支持", "面数结论不变。但『0 面』只说明它不增面，不等于它不重要——它可能是唯一能看到内层主体的一帧",
     "https://collections.vam.ac.uk/item/O1807539/", "A"),
    ("R20VA-004", "⑥", "7861 的属性（哪一层／哪个部件）",
     "『撤去人台的单体补拍』，即同一件的另一角度",
     "两种解释并存且页面无法裁定：① Brief description 写 main body decorated by punch needle embroidery, sequins, velvet，绿绒面正合『被毛巾包住的主体』，则 7861 是内层；② Parts 段列两个均名 Headdress 的部件，则 7861 可能是 :2。两种读法下它都不是 0/90/180 面",
     "不可判", "上游把面料差异漏了；本轮也不能定死。需馆方部件级著录或征集档案",
     "https://collections.vam.ac.uk/item/O1807539/", "A"),

    ("ALL", "④", "文本（藏品页描述）可否引用",
     "（上游只写『非商业研究/教学可用』）",
     "V&A 网站条款第 2 节：V&A 拥有版权的文本，非商业用途可免费使用，须作充分署名；商业化（含展览图录、展示、广告、书籍封面）须走商业条款",
     "支持", "方向一致，但须补两件：署名义务、以及书籍封面/整页图版属商业条款",
     "https://www.vam.ac.uk/info/va-websites-terms-conditions", "A"),
]

# ---------------------------------------------------------------- frame-audit
FRAMES = [
    # frame_id, obj, subject, my_angle, unc, band, counts, up_angle, up_counts, band_agree, count_agree, note
    ("2026PP1191", "R20VA-001", "正面（外表面，花绣面）", 0, 8, "正面", 1, 0, 1, "同", "同",
     "弓形左右对称、外绣面正对镜头、穗在画面右；判 0 成立"),
    ("2026PP1190", "R20VA-001", "反向面（条纹衬里侧）", 180, 15, "背面", 1, 180, 1, "同", "同",
     "穗移至画面左，与 1191 镜像，判反向面；但主宽面呈粉红花缎、条纹衬里只见于内腔，与著录『reverse 覆红绿条纹棉布』不完全吻合 → 该帧为 reverse 的把握只到『中等』"),
    ("2026PP1188", "R20VA-001", "端向斜视·自左端入腔", 60, 15, "无", 0, 60, 0, "同", "同",
     "可见端面厚度、内腔条纹衬里与正面彩片缘斜退；不落带"),
    ("2026PP1189", "R20VA-001", "端向斜视·自右端入腔", 120, 15, "无", 0, 120, 0, "同", "同",
     "同 1188 反向；两者互为一对斜视，不可当第三面"),

    ("2026PP1195", "R20VA-002", "正面（人台正对）", 0, 8, "正面", 1, 0, 1, "同", "同",
     "面部中线居中、双耳对称、前脸彩绣完整"),
    ("2026PP1193", "R20VA-002", "正侧面", 90, 8, "侧面", 1, 90, 1, "同", "同",
     "人台侧廓成剪影、视线朝右、前后缘同时入画、见两层厚度；90 成立"),
    ("2026PP1194", "R20VA-002", "背面", 180, 12, "背面", 1, 180, 1, "同", "同",
     "后脑正对镜头、编辫入画、前脸不可见；相机略高于视平线（约 10-15° 俯），仍在带内但接近边缘"),
    ("2026PP1192", "R20VA-002", "侧前 3/4", 45, 12, "无", 0, 45, 0, "同", "同",
     "面部转向、珠穗侧垂；不落带"),
    ("2026PP1196", "R20VA-002", "背面偏俯视（看内腔）", 180, 15, "背面", 0, 180, 0, "同", "同",
     "俯角明显（可见内腔条纹衬里与顶部亮片缘、下颌被冠体遮住），估 20-30°；不作物性严格面；若只当角度，它是背带但俯角越界"),
    ("2026PP7860", "R20VA-002", "单体·端向斜俯（无头模）", None, 20, "无", 0, None, 0, "同", "同",
     "撤人台的单体补拍：玫红绣面＋银钉列＋蓝穗，与 1193/1195 同款特征一致；视向沿弧轴，不落带"),

    ("2026PP1200", "R20VA-003", "正面（外表面，梅花戳绣）", 0, 8, "正面", 1, 0, 1, "同", "同",
     "弧体左右对称、两端垂穗等长、白色绒边沿外凸缘；0 成立"),
    ("2026PP1199", "R20VA-003", "反向面（内表面）", 180, 12, "背面", 1, 180, 1, "同", "同",
     "内腔条纹衬里正对镜头、正面梅花绣退为背面可见的边缘；与 1200 镜像（穗左/穗右）"),
    ("2026PP1197", "R20VA-003", "端向斜视·自左端", 45, 15, "无", 0, 45, 0, "同", "同",
     "可见端面厚度与内腔衬里；不落带"),
    ("2026PP1198", "R20VA-003", "端向斜视·自右端", 135, 15, "无", 0, 135, 0, "同", "同",
     "内腔为主、正面退至边缘；不落带"),

    ("2026PP1204", "R20VA-004", "正面（人台正对）", 0, 10, "正面", 1, 0, 1, "同", "同",
     "面部中线居中、前脸亮片花带完整；相机略俯（可见冠顶绒面），约 10°"),
    ("2026PP1202", "R20VA-004", "正侧面", 90, 8, "侧面", 1, 90, 1, "同", "同",
     "人台侧廓成剪影、视线朝左、前后缘同时入画、见上下两层与外凸穗；90 成立"),
    ("2026PP1203", "R20VA-004", "背面", 180, 10, "背面", 1, 180, 1, "同", "同",
     "后脑正对、前脸不可见、可见冠体后缘；略俯约 10°"),
    ("2026PP1201", "R20VA-004", "侧前 3/4", 45, 12, "无", 0, 45, 0, "同", "同",
     "面部转向画面左、侧面与顶面同见；不落带"),
    ("2026PP1205", "R20VA-004", "背面近景（略仰拍）", 180, 15, "背面", 0, 180, 0, "同", "同",
     "与 1203 同带且同向；近距裁切、俯角约 10-15°，**不是**『远超 ±10°』。降级理由应写『同带去重』而非『俯角越界』"),
    ("2026PP7861", "R20VA-004", "单体·绿绒面斜俯", None, 20, "无", 0, None, 0, "同", "同",
     "绿绒地红花面＋银钉列＋蓝穗，与 1201-1205 的藏青扎染毛巾面不同。两种解释并存：① Brief description 的 main body（velvet）＝被毛巾包住的内层，则此帧是内层；② Parts 段两个部件均名 Headdress，则可能属 :2。页面无法裁定 → 不计面、归属不可判"),
]

# ---------------------------------------------------------------- dims-audit
# dim_id, obj, label_raw, value_raw, qualifier_raw, qualifier_attached_to(原文), upstream_value, upstream_qualifier, upstream_attached_to, match, note
DIMS = [
    ("D-148-1", "R20VA-001", "Outer curve length", "55cm", "", "—", "55", "（approx.）", "外弧长（错）", "qualifier 推翻",
     "原文该条无 approx.；upstream 把 approx. 挂到这里，须改回厚度"),
    ("D-148-2", "R20VA-001", "Inner curve length", "41cm", "", "—", "41", "", "", "一致", ""),
    ("D-148-3", "R20VA-001", "Height", "15cm", "", "—", "15", "", "", "一致", ""),
    ("D-148-4", "R20VA-001", "Thickness", "5cm", "(approx.)", "厚度 5cm 本条之后（同 li 内）", "5", "", "—", "qualifier 推翻",
     "approx. 实挂此处；厚度是唯一带约数的量，引用时须标约"),
    ("D-148-5", "R20VA-001", "Fringe length", "69cm", "", "—", "69", "", "", "一致", ""),
    ("D-149-1", "R20VA-002", "Outer curve length", "54cm", "", "—", "54", "", "", "一致", ""),
    ("D-149-2", "R20VA-002", "Thickness", "8cm", "", "—", "8", "", "", "一致", "四件最厚"),
    ("D-149-3", "R20VA-002", "Height", "12cm", "", "—", "12", "", "", "一致", ""),
    ("D-149-4", "R20VA-002", "Fringe length", "20cm", "", "—", "20", "", "", "一致", ""),
    ("D-150-1", "R20VA-003", "Outer curve length", "51cm", "", "—", "51", "", "", "一致", "四件最短"),
    ("D-150-2", "R20VA-003", "Inner curve length", "36cm", "", "—", "36", "", "", "一致", ""),
    ("D-150-3", "R20VA-003", "Thickness", "6cm", "", "—", "6", "", "", "一致", ""),
    ("D-150-4", "R20VA-003", "Height", "12cm", "", "—", "12", "", "", "一致", ""),
    ("D-150-5", "R20VA-003", "Fringe length", "20cm", "", "—", "20", "", "", "一致", ""),
    ("D-151-1", "R20VA-004", "Outer curve length", "56cm", "", "—", "56", "", "", "一致", "四件最长"),
    ("D-151-2", "R20VA-004", "Inner curve length", "37.5cm", "", "—", "37.5", "", "", "一致", ""),
    ("D-151-3", "R20VA-004", "Height", "14cm", "", "—", "14", "", "", "一致", ""),
    ("D-151-4", "R20VA-004", "Thickness", "5.5cm", "", "—", "5.5", "", "", "一致", ""),
]

# ---------------------------------------------------------------- second source
SS = [
    ("SS-01", "制作者本人／作坊（Duan Piyong / 段批用）",
     "通用检索（中英双语）", "\"Piyong Duan\" / \"段批用\" 周城 白族 头饰", "无命中：检索无返回", "否",
     "制作者名仅见于 V&A 著录，网页无可核身份页、无工作室资料"),
    ("SS-02", "V&A 2025 年度入藏公报／新闻稿",
     "机构公开页与媒体报道", "V&A 2025 acquisitions report / Dimensions 展报道", "命中 6 篇（chinaculture、CGTN、China Daily、wwconemedia 等）",
     "否", "全部讲 Dimensions 展的当代工艺（陶瓷/玻璃/纤维），**未提白族头饰**，无尺寸"),
    ("SS-03", "展览图录／论文引用这四件",
     "学术与图录检索", "V&A Bai headdress FE.148-2025 等登录号", "无命中", "否",
     "登录号在公开网页零命中；图录是否有纸本收录，本轮无法证伪，记『未获』"),
    ("SS-04", "云南／大理方面对同批入藏的报道",
     "地方媒体与政府页", "周城 白族 头饰 V&A 入藏 / 大理 白族服饰 博物馆 收藏", "命中大理州政府《白族服饰》、云南网周城专题等",
     "否", "均为形制与文化描述，无一件给出这四件的尺寸；周城头饰量值的公开报道本轮未获"),
    ("SS-05", "聚合站镜像（Europeana / Google Arts 等）",
     "聚合检索", "V&A O1807536 镜像", "未见独立镜像", "否",
     "即便有镜像，数据源自 V&A 同一记录，按 01-evidence『共享同一原始来源合并计 1 份』，不计第二源"),
    ("SS-06", "V&A 画像 API／JSON 记录",
     "同机构另一出口", "collections.vam.ac.uk item JSON", "可得，字段与页面同源", "否",
     "同源，不计第二源；仅可作字段一致性交叉校验"),
    ("SS-07", "馆内量测表／Condition report",
     "馆方未公开", "—", "未公开、不可得", "否", "需书面申请，本轮不联系机构"),
]

# ---------------------------------------------------------------- license
LICENSE = [
    ("L-148", "R20VA-001",
     "https://iiif.vam.ac.uk/collections/O1807536/manifest.json",
     "https://www.vam.ac.uk/info/va-websites-terms-conditions",
     "©Victoria and Albert Museum, London",
     "By downloading this image you agree that you will not use it commercially… Non-commercial research and private study / Teaching and instruction / Non-commercial publishing (up to A5-size, and in print runs of up to 4000 copies) / Non-commercial online use, up to 768 pixels, and for up to 5 years",
     "V&A Owned Content… may be used free of charge for non-commercial purposes… a sufficient acknowledgment must be made",
     "none（非 CC，无 CC BY/CC0）",
     "不允许：条款无再分发授权；高分辨率原图外传、开放数据式分发均未授权",
     "非商业学术印刷限 A5、印数≤4000、单次单版、仅内文；封面/整页图版属商业条款",
     "否：需 V&A Licensing 逐图书面授权；当前无任何书面许可",
     "internal-only", "A"),
    ("L-149", "R20VA-002",
     "https://iiif.vam.ac.uk/collections/O1807537/manifest.json",
     "https://www.vam.ac.uk/info/va-websites-terms-conditions",
     "©Victoria and Albert Museum, London",
     "同上（四页下载条款文字一致）",
     "同上",
     "none（非 CC）",
     "不允许",
     "非商业学术印刷限 A5／≤4000 册／单次单版／仅内文",
     "否：需逐图书面授权",
     "internal-only", "A"),
    ("L-150", "R20VA-003",
     "https://iiif.vam.ac.uk/collections/O1807538/manifest.json",
     "https://www.vam.ac.uk/info/va-websites-terms-conditions",
     "©Victoria and Albert Museum, London",
     "同上",
     "同上",
     "none（非 CC）",
     "不允许",
     "非商业学术印刷限 A5／≤4000 册／单次单版／仅内文",
     "否：需逐图书面授权",
     "internal-only", "A"),
    ("L-151", "R20VA-004",
     "https://iiif.vam.ac.uk/collections/O1807539/manifest.json",
     "https://www.vam.ac.uk/info/va-websites-terms-conditions",
     "©Victoria and Albert Museum, London",
     "同上",
     "同上",
     "none（非 CC）",
     "不允许",
     "非商业学术印刷限 A5／≤4000 册／单次单版／仅内文",
     "否：需逐图书面授权",
     "internal-only", "A"),
]


def write_csv(name, header, rows):
    path = os.path.join(HERE, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"wrote {name}: {len(rows)} rows")


def do_matrix():
    rows = []
    for i, (obj, crit, sub, up, mine, verdict, delta, src, grade) in enumerate(MATRIX, 1):
        reg = ITEMS.get(obj, ("—", "—", "—"))[0]
        rows.append([f"RC-{i:03d}", obj, reg, crit, sub, up, mine, verdict, delta, src, grade])
    write_csv("recheck-matrix.csv",
              ["row_id", "obj_id", "reg_no", "criterion", "sub_item", "upstream_claim",
               "recheck_read", "verdict", "delta_note", "source_ref", "evidence_grade"], rows)
    # 断言
    vs = [r[7] for r in rows]
    assert set(vs) <= {"支持", "推翻", "不可判"}, vs
    print("  verdicts:", {v: vs.count(v) for v in ("支持", "推翻", "不可判")})


def do_frame():
    rows = []
    for (fid, obj, subj, ang, unc, band, cnt, uang, ucnt, ba, ca, note) in FRAMES:
        reg, item, _ = ITEMS[obj]
        rows.append([fid, obj, reg, item, "yes",
                     "该 image_id 出现在本 item 页图片集与本页 manifest 内；四页 ID 集合互不交集（实测）",
                     subj, "" if ang is None else ang, unc, band, cnt,
                     "" if uang is None else uang, ucnt, ba, ca, note])
    write_csv("frame-audit.csv",
              ["frame_id", "obj_id", "reg_no", "item_no", "belongs_to_this_page",
               "belong_verify_method", "subject_zh", "my_angle_deg_est", "angle_unc_deg",
               "my_band", "my_counts_as_face", "upstream_angle_deg_est", "upstream_counts_as_face",
               "band_agree", "count_agree", "note"], rows)
    ids = [r[0] for r in rows]
    assert len(ids) == 20 and len(set(ids)) == 20
    per = {}
    for r in rows:
        per[r[1]] = per.get(r[1], 0) + r[10]
    print("  faces per item:", per)
    assert per == {"R20VA-001": 2, "R20VA-002": 3, "R20VA-003": 2, "R20VA-004": 3}, per


def do_dims():
    rows = []
    for (did, obj, label, val, qual, attached, uval, uqual, uatt, match, note) in DIMS:
        reg, item, url = ITEMS[obj]
        v = val.replace("cm", "")
        rows.append([did, obj, reg, label, val, v, "cm", qual, attached,
                     uval, uqual, uatt, match,
                     url, "单源（V&A 藏品页；第二源见 second-source-log.csv）", "A", note])
    write_csv("dims-audit.csv",
              ["dim_id", "obj_id", "reg_no", "label_raw", "value_raw", "value_num",
               "unit_as_printed", "qualifier_raw", "qualifier_attached_to_in_page",
               "upstream_value", "upstream_qualifier", "upstream_qualifier_attached_to",
               "match", "source_url", "multi_source", "evidence_grade", "note"], rows)
    assert len(rows) == 18, len(rows)
    assert sum(1 for r in rows if r[7]) == 1, "approx. 只应出现一次（148 厚度）"
    print("  approx rows:", [r[0] for r in rows if r[7]])

    srows = []
    for (sid, target, channel, query, result, counts, note) in SS:
        srows.append([sid, target, channel, query, result, counts, note])
    write_csv("second-source-log.csv",
              ["try_id", "target", "channel", "query_or_url", "result", "counts_as_second_source", "note"], srows)
    assert all(r[5] == "否" for r in srows)


def do_license():
    rows = []
    for (lid, obj, man, terms, cr, dl, txt, cc, redist, printpub, plate, cls, grade) in LICENSE:
        reg, item, url = ITEMS[obj]
        rows.append([lid, obj, reg, url, man, terms, cr, dl, txt, cc, redist, printpub, plate, cls, grade])
    write_csv("license.csv",
              ["license_id", "obj_id", "reg_no", "item_url", "manifest_url", "terms_url",
               "copyright_line", "image_download_terms_quote", "text_reuse_quote",
               "cc_license", "redistribution", "print_publishing", "atlas_plate_use",
               "license_class", "evidence_grade"], rows)
    assert all(r[13] == "internal-only" for r in rows)


BRANCH = [
    # item, 字段层(受控词), Brief 层, 叙述层, 村名位置, 支系三态, conf, 还差什么
    ("R20VA-001", "Yunnan（受控词 id_place=x29911）", "Dali City, Yunnan, China",
     "Originating from Zhou Cheng village in Dali, Yunnan province…",
     "summary 叙述块（</table> 之后，非任何著录字段）；全页 2 次",
     "可落周城（叙述层）", "medium",
     "征集地/采集人、捐赠来源、制作者作坊地址（页面仅 Dali City）、地方志或田野互证"),
    ("R20VA-002", "Yunnan（受控词 id_place=x29911）", "Dali City, Yunnan, China",
     "Originating from Zhou Cheng village in Dali, Yunnan province…",
     "summary 叙述块；全页 2 次",
     "可落周城（叙述层）", "medium",
     "同上；本件另缺村籍的第二表述（如工坊名）"),
    ("R20VA-003", "Yunnan（受控词 id_place=x29911）", "Dali City, Yunnan, China",
     "Originating from Zhou Cheng village in Dali, Yunnan province…",
     "summary 叙述块；全页 2 次",
     "可落周城（叙述层）", "medium",
     "同上"),
    ("R20VA-004", "Yunnan（受控词 id_place=x29911）", "Dali City, Yunnan Province, China",
     "（无村名，全页 Zhou Cheng 0 次）",
     "无",
     "只能落大理市", "low",
     "任何层级的村名；不得用 148/149/150 的周城反推"),
]


def do_branch():
    rows = []
    for i, (obj, field, brief, prose, where, state, conf, missing) in enumerate(BRANCH, 1):
        reg, item, url = ITEMS[obj]
        rows.append([f"BR-{i:02d}", obj, reg, field, "no（字段层无村名）", brief, prose, where,
                     "no", state, conf, "叙述段为馆方原文（A 级），可作村籍原文依据；但属叙述层，非字段级",
                     missing, url, "A"])
    write_csv("branch-origin.csv",
              ["row_id", "obj_id", "reg_no", "place_field_raw", "village_in_field",
               "brief_desc_place", "place_prose_raw", "village_mention_container",
               "village_in_brief", "branch_state", "branch_conf", "branch_basis",
               "missing_for_branch_grade", "source_url", "evidence_grade"], rows)
    st = [r[9] for r in rows]
    assert st[:3] == ["可落周城（叙述层）"] * 3 and st[3] == "只能落大理市", st


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("matrix", "all"):
        do_matrix()
    if what in ("frame", "all"):
        do_frame()
    if what in ("dims", "all"):
        do_dims()
    if what in ("license", "all"):
        do_license()
    if what in ("branch", "all"):
        do_branch()
