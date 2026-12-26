#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 V&A 白族头饰四件专项：生成 va-hats / faces-verify / dims / text-check 四张表 + stats.json。

数据来源：2026-12-26 现场抓取的四张 V&A 藏品页（O1807536 / O1807537 / O1807538 / O1807539），
页面文本已逐字转录于下方 RAW_* 常量，引号内为页面原文，未作改写。
图像角度为本轮逐帧目视判读结果，不是馆方字段。
本脚本不联网，可离线重跑：python3 build_tables.py
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ── 一、逐件著录（页面原文转录） ─────────────────────────────────────────────
OBJECTS = [
    {
        "obj_id": "R20VA-001",
        "reg_no": "FE.148-2025",
        "item_no": "O1807536",
        "page_url": "https://collections.vam.ac.uk/item/O1807536/",
        "title_raw": "Women's Headdress",
        "object_type_raw": "Women's Headdress",
        "ethnic_field_raw": "（无族属字段）",
        "ethnic_prose_raw": "worn by an unmarried Bai woman; The Bai are one of China's 55 officially recognised ethnic minority groups",
        "place_field_raw": "Yunnan",
        "place_field_grain": "省",
        "place_prose_raw": "Originating from Zhou Cheng village in Dali, Yunnan province",
        "place_prose_grain": "村（周城）",
        "brief_place_raw": "made by Piyong Duan, Dali City, Yunnan, China",
        "date_raw": "2000",
        "date_note": "(made)",
        "maker_raw": "Duan Piyong (maker)",
        "materials_raw": "Handwoven cotton, cross stitch embroidery, sequins, cotton threads",
        "materials_tags_raw": "Cotton (Textile) / Cotton Thread / Embroidered",
        "technique_raw": "cross stitch embroidery",
        "categories_raw": "Textiles / Embroidery / Hats and Headwear / Womenswear",
        "collection_raw": "East Asia Collection",
        "accession_year": "2025",
        "accession_year_basis": "登录号后缀 -2025；页面无 acquisition 字段，仅 Record created: August 4, 2025",
        "source_credit_raw": "（页面无 credit line / provenance / donor 字段）",
        "source_credit_status": "未著录",
        "parts_raw": "1 件（页面无 Parts 段）",
        "record_created": "2025-08-04",
        "n_images_page": 4,
        "form_zh": "未婚女子式（长白穗及上身）",
        "age_band": "未婚（young, unmarried woman）",
        "occasio_zh": "日常（everyday dress）",
        "branch_guess": "dali-zhoucheng",
        "branch_basis": "叙述层 Zhou Cheng village（字段层仅 Yunnan）",
        "branch_confidence": "medium（字段层只到省，村名出自叙述文字）",
    },
    {
        "obj_id": "R20VA-002",
        "reg_no": "FE.149-2025",
        "item_no": "O1807537",
        "page_url": "https://collections.vam.ac.uk/item/O1807537/",
        "title_raw": "Women's Headdress",
        "object_type_raw": "Women's Headdress",
        "ethnic_field_raw": "（无族属字段）",
        "ethnic_prose_raw": "worn by a married Bai woman; iconic feature of Bai dress",
        "place_field_raw": "Yunnan",
        "place_field_grain": "省",
        "place_prose_raw": "Originating from Zhou Cheng village in Dali, Yunnan province",
        "place_prose_grain": "村（周城）",
        "brief_place_raw": "made by Piyong Duan, Dali City, Yunnan, China",
        "date_raw": "2020",
        "date_note": "(made)",
        "maker_raw": "Duan Piyong (maker)",
        "materials_raw": "Handwoven cotton, embroidery in silk threads, sequins, glass beads",
        "materials_tags_raw": "Cotton (Textile) / Silk Thread / Glass-Beads / Embroidered",
        "technique_raw": "hand embroidery in coloured silks",
        "categories_raw": "Textiles / Embroidery / Hats and Headwear / Womenswear",
        "collection_raw": "East Asia Collection",
        "accession_year": "2025",
        "accession_year_basis": "登录号后缀 -2025；页面无 acquisition 字段，仅 Record created: August 4, 2025",
        "source_credit_raw": "（页面无 credit line / provenance / donor 字段）",
        "source_credit_status": "未著录",
        "parts_raw": "1 件（页面无 Parts 段）",
        "record_created": "2025-08-04",
        "n_images_page": 6,
        "form_zh": "已婚女子式·节庆盛装（彩丝绣＋银钉＋红黄蓝玻璃珠穗及肩）",
        "age_band": "已婚",
        "occasio_zh": "节庆/特殊场合（festivals and special occasions）",
        "branch_guess": "dali-zhoucheng",
        "branch_basis": "叙述层 Zhou Cheng village（字段层仅 Yunnan）",
        "branch_confidence": "medium（字段层只到省，村名出自叙述文字）",
    },
    {
        "obj_id": "R20VA-003",
        "reg_no": "FE.150-2025",
        "item_no": "O1807538",
        "page_url": "https://collections.vam.ac.uk/item/O1807538/",
        "title_raw": "Women's Headdress",
        "object_type_raw": "Women's Headdress",
        "ethnic_field_raw": "（无族属字段）",
        "ethnic_prose_raw": "worn by a married Bai woman; The Bai are one of China's 55 officially recognised ethnic minority groups",
        "place_field_raw": "Yunnan",
        "place_field_grain": "省",
        "place_prose_raw": "Originating from Zhou Cheng village in Dali, Yunnan province",
        "place_prose_grain": "村（周城）",
        "brief_place_raw": "made by Piyong Duan, Dali City, Yunnan, China",
        "date_raw": "2015",
        "date_note": "(made)",
        "maker_raw": "Duan Piyong (maker)",
        "materials_raw": "Handwoven cotton, cotton yarns, punch needle embroidery, sequins, glass beads",
        "materials_tags_raw": "Cotton (Textile) / Cotton Yarn / Glass-Beads / Sequins / Embroidered",
        "technique_raw": "punch needle embroidery",
        "categories_raw": "Textiles / Embroidery / Hats and Headwear / Womenswear",
        "collection_raw": "East Asia Collection",
        "accession_year": "2025",
        "accession_year_basis": "登录号后缀 -2025；页面无 acquisition 字段，仅 Record created: August 4, 2025",
        "source_credit_raw": "（页面无 credit line / provenance / donor 字段）",
        "source_credit_status": "未著录",
        "parts_raw": "1 件（页面无 Parts 段）",
        "record_created": "2025-08-04",
        "n_images_page": 4,
        "form_zh": "已婚女子式·日用（梅花纹戳绣＋白蓝玻璃珠穗）",
        "age_band": "已婚",
        "occasio_zh": "日常（everyday dress）",
        "branch_guess": "dali-zhoucheng",
        "branch_basis": "叙述层 Zhou Cheng village（字段层仅 Yunnan）",
        "branch_confidence": "medium（字段层只到省，村名出自叙述文字）",
    },
    {
        "obj_id": "R20VA-004",
        "reg_no": "FE.151:1, 2-2025",
        "item_no": "O1807539",
        "page_url": "https://collections.vam.ac.uk/item/O1807539/",
        "title_raw": "Women's headdress",
        "object_type_raw": "Women's headdress",
        "ethnic_field_raw": "（无族属字段）",
        "ethnic_prose_raw": "worn by a Bai grandmother; Made by a Bai woman",
        "place_field_raw": "Yunnan",
        "place_field_grain": "省",
        "place_prose_raw": "（无 Zhou Cheng 字样）",
        "place_prose_grain": "无村名",
        "brief_place_raw": "Dali City, Yunnan Province, China",
        "date_raw": "1980s",
        "date_note": "(made)",
        "maker_raw": "Unknown (maker) / Production: Made by a Bai woman.",
        "materials_raw": "Handwoven cotton, sequins, glass beads, cotton yarns, cotton towel, resist-dyed",
        "materials_tags_raw": "Cotton (Textile) / Cotton Yarn / Sequins / Resist-Dyed / Embroidered",
        "technique_raw": "resist-dyed (扎染) + punch needle embroidery",
        "categories_raw": "Textiles / Embroidery / Hats and Headwear / Womenswear",
        "collection_raw": "East Asia Collection",
        "accession_year": "2025",
        "accession_year_basis": "登录号后缀 -2025；页面无 acquisition 字段，仅 Record created: August 4, 2025",
        "source_credit_raw": "（页面无 credit line / provenance / donor 字段）",
        "source_credit_status": "未著录",
        "parts_raw": "This object consists of 2 parts. (Headdress / Headdress)",
        "record_created": "2025-08-04",
        "n_images_page": 6,
        "form_zh": "祖母式（无穗，发藏于内，靛蓝扎染毛巾裹弧）",
        "age_band": "老年（grandmother）",
        "occasio_zh": "（页面未著录场合）",
        "branch_guess": "unknown",
        "branch_basis": "页面只到 Dali City，无村名；不得借 FE.148 的周城",
        "branch_confidence": "low（只能落市，不能落支系）",
    },
]

# ── 二、逐帧复核（20 帧目视判读） ─────────────────────────────────────────────
# band: 正面/侧面/背面 = 落在 0/90/180 ±10 的带内；无 = 不在带内
FRAMES = [
    # FE.148-2025 —— 平置，未上人台；只有 表面/里面 两个可判立面
    ("2026PP1191", "R20VA-001", "正面（外表面）", 0, "正面", 1,
     "器物平置呈弧，装饰面（正面：白地十字绣花＋彩片缘）正对镜头，弓形左右近对称、两端穗长一致；"
     "页面 physical description「The front is hand-embroidered in white cross stitch forming floral motifs on a blue ground」与图相符", 0,
     "馆藏号同一；平置正拍，无俯仰"),
    ("2026PP1188", "R20VA-001", "侧前 3/4（约 60°）", 60, "无", 0,
     "弧体自左端斜看：可见端面厚度与红绿条纹衬里，正面彩片缘斜向后退；60° 不落 0/90/180 带", 0,
     "馆藏号同一；同批同布景"),
    ("2026PP1189", "R20VA-001", "侧后 3/4（约 120°）", 120, "无", 0,
     "自右端反向斜看：端面衬里与正面彩片缘交替可见；120° 不落带", 0,
     "馆藏号同一；同批同布景"),
    ("2026PP1190", "R20VA-001", "背面（内表面）", 180, "背面", 1,
     "内表面（红绿粉条纹棉布衬里）整体正对镜头，正面花绣不可见；页面「The reverse is covered with a handwoven red- and "
     "green-striped patterned cotton cloth」与图相符。与 1191 构成对置两面", 0,
     "馆藏号同一；平置翻面，无俯仰"),

    # FE.149-2025 —— 上人台，有真 90°
    ("2026PP1195", "R20VA-002", "正面（人台正视）", 0, "正面", 1,
     "人台头顶正对镜头，面部中线与画面中线重合、左右耳对称；帽体前脸彩绣完整无侧倾", 0,
     "馆藏号同一；人台直立，相机平视"),
    ("2026PP1192", "R20VA-002", "侧前 3/4（约 45°）", 45, "无", 0,
     "人台面部转向画面右、呈 3/4 侧；珠穗在侧面垂落。45° 不落带", 0,
     "馆藏号同一；人台直立"),
    ("2026PP1193", "R20VA-002", "侧面（正侧 90°）", 90, "侧面", 1,
     "人台呈正侧面：鼻尖、下颌线与视线均在画侧，面部轮廓成剪影，视轴与面部平面垂直；帽体前后缘同时入画，"
     "可见上下两层厚度", 0,
     "馆藏号同一；人台直立，相机平视"),
    ("2026PP1194", "R20VA-002", "背面（人台背视）", 180, "背面", 1,
     "人台后脑正对镜头，后颈与编辫入画，前脸与珠穗全不可见", 0,
     "馆藏号同一；人台直立"),
    ("2026PP1196", "R20VA-002", "背面偏俯视（看内腔）", 180, "背面", 0,
     "虽同属背向，但相机明显抬高俯看内腔（可见帽体上缘亮片缘与内壁条纹衬里、下颌被帽体挡住），"
     "俯角远超 ±10°，不作独立严格面；与 1194 同带，去重后不增面", -25,
     "馆藏号同一；俯角不可控"),
    ("2026PP7860", "R20VA-002", "器物单体·端向斜俯（无头模）", None, "无", 0,
     "撤去人台，自弧体一端斜俯看：内腔条纹衬里与外表面红橙花绣同时入画，视向沿弧轴，无法归入 0/90/180 任一立面", None,
     "馆藏号同一；单体补拍"),

    # FE.150-2025 —— 平置，未上人台
    ("2026PP1200", "R20VA-003", "正面（外表面）", 0, "正面", 1,
     "装饰面（红地梅花＋彩片缘）正对镜头，弧体左右对称、两端垂穗等长；白色绒边沿外凸缘", 0,
     "馆藏号同一；平置正拍"),
    ("2026PP1197", "R20VA-003", "侧前 3/4（约 45°）", 45, "无", 0,
     "自左端斜看，端面厚度与内腔条纹衬里可见，正面花绣斜向后退；45° 不落带", 0,
     "馆藏号同一；同批同布景"),
    ("2026PP1198", "R20VA-003", "侧后 3/4（约 135°）", 135, "无", 0,
     "自右端反向斜看，内腔衬里为主、正面花绣退至边缘；135° 不落带", 0,
     "馆藏号同一；同批同布景"),
    ("2026PP1199", "R20VA-003", "背面（内表面）", 180, "背面", 1,
     "内表面（条纹棉布衬里）整体正对镜头，正面梅花绣不可见；与 1200 构成对置两面", 0,
     "馆藏号同一；平置翻面"),

    # FE.151:1, 2-2025 —— 上人台，有真 90°
    ("2026PP1204", "R20VA-004", "正面（人台正视）", 0, "正面", 1,
     "人台正对镜头，面部中线居中，帽体前脸绣带完整、左右对称", 0,
     "馆藏号同一；人台直立，相机平视"),
    ("2026PP1201", "R20VA-004", "侧前 3/4（约 45°）", 45, "无", 0,
     "人台面部转向画面左，帽体侧面与顶面同时可见；45° 不落带", 0,
     "馆藏号同一；人台直立"),
    ("2026PP1202", "R20VA-004", "侧面（正侧 90°）", 90, "侧面", 1,
     "人台呈正侧面：面部成剪影、视线朝左，帽体前缘与后缘同时入画，可见上下两层厚度与外凸蓝穗", 0,
     "馆藏号同一；人台直立，相机平视"),
    ("2026PP1203", "R20VA-004", "背面（人台背视）", 180, "背面", 1,
     "人台后脑与后颈正对镜头，前脸不可见；帽体后缘绣带与内壁衬里入画", 0,
     "馆藏号同一；人台直立"),
    ("2026PP1205", "R20VA-004", "背面偏俯视（看内腔）", 180, "背面", 0,
     "同属背向，但相机抬高俯看内腔：内壁条纹衬里与顶部亮片缘占画面主体，后颈被压至画面下缘，俯角超 ±10°，"
     "不作独立严格面；与 1203 去重", -25,
     "馆藏号同一；俯角不可控"),
    ("2026PP7861", "R20VA-004", "器物单体·斜俯细节（绿绒面）", None, "无", 0,
     "撤去人台的单体补拍：绿绒地红花面＋彩片缘＋蓝穗，自斜上俯看，视向不落 0/90/180；"
     "本帧为前轮 object-faces 漏读帧，本轮首读，判 0 面", None,
     "馆藏号同一；单体补拍"),
]

# ── 三、尺寸（页面 Dimensions 段逐行） ────────────────────────────────────────
DIMS = [
    ("R20VA-001", "FE.148-2025", "Outer curve length", "外弧长", 55, "", "55cm", "cm", "（approx.）"),
    ("R20VA-001", "FE.148-2025", "Inner curve length", "内弧长", 41, "", "41cm", "cm", ""),
    ("R20VA-001", "FE.148-2025", "Height", "高", 15, "", "15cm", "cm", ""),
    ("R20VA-001", "FE.148-2025", "Thickness", "厚", 5, "", "5cm", "cm", ""),
    ("R20VA-001", "FE.148-2025", "Fringe length", "穗长", 69, "", "69cm", "cm", ""),

    ("R20VA-002", "FE.149-2025", "Outer curve length", "外弧长", 54, "", "54cm", "cm", ""),
    ("R20VA-002", "FE.149-2025", "Thickness", "厚", 8, "", "8cm", "cm", ""),
    ("R20VA-002", "FE.149-2025", "Height", "高", 12, "", "12cm", "cm", ""),
    ("R20VA-002", "FE.149-2025", "Fringe length", "穗长", 20, "", "20cm", "cm", ""),

    ("R20VA-003", "FE.150-2025", "Outer curve length", "外弧长", 51, "", "51cm", "cm", ""),
    ("R20VA-003", "FE.150-2025", "Inner curve length", "内弧长", 36, "", "36cm", "cm", ""),
    ("R20VA-003", "FE.150-2025", "Thickness", "厚", 6, "", "6cm", "cm", ""),
    ("R20VA-003", "FE.150-2025", "Height", "高", 12, "", "12cm", "cm", ""),
    ("R20VA-003", "FE.150-2025", "Fringe length", "穗长", 20, "", "20cm", "cm", ""),

    ("R20VA-004", "FE.151:1, 2-2025", "Outer curve length", "外弧长", 56, "", "56cm", "cm", ""),
    ("R20VA-004", "FE.151:1, 2-2025", "Inner curve length", "内弧长", 37.5, "", "37.5cm", "cm", ""),
    ("R20VA-004", "FE.151:1, 2-2025", "Height", "高", 14, "", "14cm", "cm", ""),
    ("R20VA-004", "FE.151:1, 2-2025", "Thickness", "厚", 5.5, "", "5.5cm", "cm", ""),
]

# ── 四、③ 文字四项核对（部位 / 材质 / 颜色 / 穿法） ───────────────────────────
TEXT_CHECK = [
    {
        "obj_id": "R20VA-001",
        "reg_no": "FE.148-2025",
        "part_yes": "1", "part_quote": "the upper edge / the top / The reverse",
        "part_note": "分前脸、上缘、顶部、内表面四处写",
        "mat_yes": "1", "mat_quote": "Handwoven cotton, cross stitch embroidery, sequins, cotton threads",
        "mat_note": "四项材质均具名",
        "color_yes": "1", "color_quote": "white cross stitch ... on a blue ground / coloured sequins / Blue and white fringes / red- and green-striped",
        "color_note": "底色、绣线、穗、衬里四层颜色都有",
        "wear_yes": "1", "wear_quote": "They are secured on top of the head with the wearer's long plaits and red woollen cord. The long white tassels hang down over the front of the upper body",
        "wear_note": "固着方式（发辫＋红毛线）与垂挂位置都写了",
        "text_verdict": "四项齐",
        "text_note": "四项齐，且是四件里唯一把「未婚」这一身份与穗长直接绑在一起的写法",
    },
    {
        "obj_id": "R20VA-002",
        "reg_no": "FE.149-2025",
        "part_yes": "1", "part_quote": "The front ... / the lower edge / the top / The reverse",
        "part_note": "前脸、下缘、顶部、内表面",
        "mat_yes": "1", "mat_quote": "Handwoven cotton, embroidery in silk threads, sequins, glass beads",
        "mat_note": "丝线、玻璃珠、亮片、棉布全具名",
        "color_yes": "1", "color_quote": "coloured silks / Red, yellow and blue glass beads / blue and white cotton fringes / red and green stripes",
        "color_note": "珠穗三色逐一列出",
        "wear_yes": "1", "wear_quote": "They are secured on top of the head with the wearer's long plaits or, as in this example, a false plait, and red woollen cord",
        "wear_note": "写明本件用假辫（false plait）——四件里唯一交代了替代方案",
        "text_verdict": "四项齐",
        "text_note": "四项齐，且穿法有本件特异性说明",
    },
    {
        "obj_id": "R20VA-003",
        "reg_no": "FE.150-2025",
        "part_yes": "1", "part_quote": "The front ... / the lower edge / the top / The reverse",
        "part_note": "前脸、下缘、顶部、内表面",
        "mat_yes": "1", "mat_quote": "Handwoven cotton, cotton yarns, punch needle embroidery, sequins, glass beads",
        "mat_note": "棉线＋戳绣＋亮片＋玻璃珠",
        "color_yes": "1", "color_quote": "white and blue glass beads / white cotton fringes / red and green stripes",
        "color_note": "颜色齐",
        "wear_yes": "0", "wear_quote": "Married women in Dali traditionally wear similar padded headdresses as part of their everyday dress",
        "wear_note": "只有「穿在什么场合」，没有固着方式（无发辫、无线绳、无别针）；按四项逐项打勾，穿法一项不成立",
        "text_verdict": "三项齐，穿法缺",
        "text_note": "缺穿法是四件里唯一的，不能靠 FE.148／149 的句子补",
    },
    {
        "obj_id": "R20VA-004",
        "reg_no": "FE.151:1, 2-2025",
        "part_yes": "1", "part_quote": "The front ... / the top / The reverse",
        "part_note": "前脸、顶部、内表面",
        "mat_yes": "1", "mat_quote": "Handwoven cotton, sequins, glass beads, cotton yarns, cotton towel, resist-dyed",
        "mat_note": "毛巾、扎染、绒（velvet，见 Brief description）均具名",
        "color_yes": "1", "color_quote": "indigo resist-dyed ... / coloured sequins / Blue and white cotton fringes / red and green stripes",
        "color_note": "靛蓝为主要色，逐一列出配饰色",
        "wear_yes": "1", "wear_quote": "Its most distinctive feature is that the hair is tucked inside rather than worn outside the headdress. ... and secured with a pin",
        "wear_note": "写了发藏于内＋别针固定，是本件唯一的结构性穿法",
        "text_verdict": "四项齐",
        "text_note": "四项齐；「发藏于内」是祖母式与另三件的判别性差异",
    },
]

# ── 五、ready 候选判定（①②③ 逐条） ──────────────────────────────────────────
READY = [
    ("R20VA-001", "FE.148-2025", "①过", "②过（单源）", "③过（4/4）", "yes",
     "缺 90° 侧立面，只可做正/背两面研究图；②仅单源"),
    ("R20VA-002", "FE.149-2025", "①过", "②过（单源）", "③过（4/4）", "yes",
     "正/侧/背三面齐，四件里最强；②缺内弧长一项"),
    ("R20VA-003", "FE.150-2025", "①过", "②过（单源）", "③不过（3/4，缺穿法）", "no",
     "缺③，不进 ready；补穿法只能等馆方或文献，不得借 148／149 的句子"),
    ("R20VA-004", "FE.151:1, 2-2025", "①过", "②过（单源）", "③过（4/4）", "yes（附条件）",
     "支系只到市级（Dali City），不得归周城；可作老年档/州域通用对照"),
]


def w(name, header, rows):
    path = os.path.join(HERE, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f)
        cw.writerow(header)
        cw.writerows(rows)
    print("wrote", name, len(rows), "rows")


def main():
    # 1) va-hats.csv：一件一行，著录全字段
    hdr = ["obj_id", "reg_no", "item_no", "page_url", "title_raw", "object_type_raw",
           "ethnic_field_raw", "ethnic_prose_raw", "place_field_raw", "place_field_grain",
           "place_prose_raw", "place_prose_grain", "brief_place_raw", "date_raw", "date_note",
           "maker_raw", "materials_raw", "materials_tags_raw", "technique_raw", "categories_raw",
           "collection_raw", "accession_year", "accession_year_basis",
           "source_credit_raw", "source_credit_status", "parts_raw", "record_created",
           "n_images_page", "form_zh", "age_band", "occasio_zh",
           "branch_guess", "branch_basis", "branch_confidence", "evidence_grade", "net_new"]
    rows = []
    for o in OBJECTS:
        rows.append([o[k] for k in hdr[:-2]] + ["A", "0（已由 r20-object-faces 轮计入）"])
    w("va-hats.csv", hdr, rows)

    # 2) faces-verify.csv：一帧一行
    hdr = ["image_id", "obj_id", "image_url", "native_w", "native_h", "px_ok_400",
           "view_zh", "angle_deg_est", "angle_band", "counts_as_face", "criterion",
           "pitch_deg_est", "same_object_basis", "evidence_grade"]
    rows = []
    for fid, oid, view, ang, band, cnt, crit, pitch, basis in FRAMES:
        rows.append([fid, oid,
                     f"https://framemark.vam.ac.uk/collections/{fid}/full/1875,/0/default.jpg",
                     NATIVE[fid][0], NATIVE[fid][1], "yes",
                     view, "" if ang is None else ang, band, cnt, crit,
                     "" if pitch is None else pitch, basis, "A"])
    w("faces-verify.csv", hdr, rows)

    # 3) dims.csv：一个量一行
    hdr = ["obj_id", "reg_no", "label_raw", "part_cn", "value_cm", "value2_cm",
           "dims_raw", "unit_stated", "qualifier_raw", "source_url", "source_channel",
           "multi_source", "evidence_grade", "gate_basis2"]
    url = {o["obj_id"]: o["page_url"] for o in OBJECTS}
    rows = []
    for oid, reg, lab, part, v, v2, raw, unit, q in DIMS:
        rows.append([oid, reg, lab, part, v, v2, raw, unit, q, url[oid],
                     "馆方藏品页 Dimensions 字段", "单源（V&A 藏品页，无第二来源）", "A",
                     "过（单源）" if not q else "过（单源，页面标 approx.）"])
    w("dims.csv", hdr, rows)

    # 4) text-check.csv：一件一行，四项打勾
    hdr = ["obj_id", "reg_no", "part_yes", "part_quote", "part_note",
           "mat_yes", "mat_quote", "mat_note",
           "color_yes", "color_quote", "color_note",
           "wear_yes", "wear_quote", "wear_note",
           "n_of_4", "text_verdict", "text_note"]
    rows = []
    for t in TEXT_CHECK:
        n = sum(int(t[k]) for k in ("part_yes", "mat_yes", "color_yes", "wear_yes"))
        rows.append([t["obj_id"], t["reg_no"],
                     t["part_yes"], t["part_quote"], t["part_note"],
                     t["mat_yes"], t["mat_quote"], t["mat_note"],
                     t["color_yes"], t["color_quote"], t["color_note"],
                     t["wear_yes"], t["wear_quote"], t["wear_note"],
                     n, t["text_verdict"], t["text_note"]])
    w("text-check.csv", hdr, rows)

    # 5) stats.json
    strict = {o["obj_id"]: 0 for o in OBJECTS}
    for fid, oid, view, ang, band, cnt, *_ in FRAMES:
        if cnt:
            strict[oid] += 1
    stats = {
        "objects": len(OBJECTS),
        "objects_net_new": 0,
        "objects_already_counted_in": "docs/atlas-collection-r20-object-faces",
        "frames_read": len(FRAMES),
        "frames_net_new": 1,
        "frames_net_new_ids": ["2026PP7861"],
        "frames_counts_as_face": sum(1 for f in FRAMES if f[5]),
        "strict_faces_by_object": strict,
        "objects_with_3_faces": [k for k, v in strict.items() if v == 3],
        "objects_with_2_faces": [k for k, v in strict.items() if v == 2],
        "objects_with_side_90": ["R20VA-002", "R20VA-004"],
        "objects_with_dims": 4,
        "dim_rows": len(DIMS),
        "dim_multi_source": 0,
        "text_4of4": sum(1 for t in TEXT_CHECK if t["text_verdict"] == "四项齐"),
        "text_fail": [t["reg_no"] for t in TEXT_CHECK if t["text_verdict"] != "四项齐"],
        "ready_candidates": [r[1] for r in READY if r[5].startswith("yes")],
        "ready_blocked": [r[1] for r in READY if r[5] == "no"],
        "branch_resolved": {"dali-zhoucheng": ["FE.148-2025", "FE.149-2025", "FE.150-2025"],
                            "unknown": ["FE.151:1, 2-2025"]},
        "place_field_grain": "四件一律只到 Yunnan（省）",
        "place_prose_grain": {"FE.148-2025": "周城村", "FE.149-2025": "周城村",
                              "FE.150-2025": "周城村", "FE.151:1, 2-2025": "大理市（无村名）"},
        "source_credit_recorded": 0,
        "strict": 0,
        "publishable": 0,
    }
    with open(os.path.join(HERE, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print("wrote stats.json")


NATIVE = {
    "2026PP1188": (1875, 2500), "2026PP1189": (1875, 2500), "2026PP1190": (1875, 2500),
    "2026PP1191": (1875, 2500), "2026PP1192": (1875, 2500), "2026PP1193": (1875, 2500),
    "2026PP1194": (1875, 2500), "2026PP1195": (1876, 2500), "2026PP1196": (1875, 2500),
    "2026PP7860": (1873, 2500), "2026PP1197": (1875, 2500), "2026PP1198": (1823, 2500),
    "2026PP1199": (1875, 2500), "2026PP1200": (1875, 2500), "2026PP1201": (1874, 2500),
    "2026PP1202": (1875, 2500), "2026PP1203": (1875, 2500), "2026PP1204": (1875, 2500),
    "2026PP1205": (1875, 2500), "2026PP7861": (1875, 2500),
}

if __name__ == "__main__":
    main()
