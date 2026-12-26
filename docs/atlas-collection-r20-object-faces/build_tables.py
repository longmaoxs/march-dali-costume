# -*- coding: utf-8 -*-
"""R20 对象面部专项：同一馆藏号下多视角藏品的逐视角判定表。

数据全部来自本轮（2026-12-26）实际抓取与逐图判读：
  - V&A Collections API  + framemark IIIF 原图，逐张目视判读角度
  - Världskulturmuseerna (SMVK) 新站 API + /api/blob 原图，逐张目视判读
  - 其余 12 家馆的可达性/字段结构实测记录

判定口径（写死在代码里，便于复核）：
  strict face = 可判读立面（人台/头模穿戴，或器物直立正对镜头）
                且相机轴与对象轴夹角 ∈ 0±10 / 90±10 / 180±10
  平铺、俯视、45°、局部细节 -> counts_as_face = 0
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

VAM = "https://collections.vam.ac.uk/item/%s/"
SMVK = "https://samlingar.varldskulturmuseet.se/object/%s"
VAM_IMG = "https://framemark.vam.ac.uk/collections/%s/full/1000,/0/default.jpg"
SMVK_IMG = "https://samlingar.varldskulturmuseet.se/api/blob?href=/blob/%s/named/blob"

# obj_id, holder, holder_cn, name, reg_no, ethnic, locality, era, page_url, grade, net_new
OBJECTS = [
    ("R20OF-001", "V&A", "英国维多利亚与艾尔伯特博物馆", "白族女子头饰（周城，未婚女子式）",
     "FE.148-2025", "Bai", "云南大理周城", "2000", VAM % "O1807536", "A", "yes"),
    ("R20OF-002", "V&A", "英国维多利亚与艾尔伯特博物馆", "白族女子头饰（已婚女子式）",
     "FE.149-2025", "Bai", "云南大理（页面只写 Yunnan）", "2020", VAM % "O1807537", "A", "yes"),
    ("R20OF-003", "V&A", "英国维多利亚与艾尔伯特博物馆", "白族女子头饰（已婚女子式，梅花纹）",
     "FE.150-2025", "Bai", "云南大理（页面只写 Yunnan）", "2015", VAM % "O1807538", "A", "yes"),
    ("R20OF-004", "V&A", "英国维多利亚与艾尔伯特博物馆", "白族老年妇女头饰（祖母式）",
     "FE.151:1, 2-2025", "Bai", "云南大理（页面只写 Yunnan）", "1980s", VAM % "O1807539", "A", "yes"),
    ("R20OF-005", "V&A", "英国维多利亚与艾尔伯特博物馆", "彝族男子节日套装（三件：无袖褂／长袖褂／内褂）",
     "FE.263:1 to 3-2018", "Yi", "云南（页面只写 Yunnan）", "1940-1960", VAM % "O1460569", "A", "yes"),
    ("R20OF-006", "SMVK", "瑞典世界文化博物馆（民族志博物馆）", "白族扎染布",
     "2012.02.0001", "Bai", "云南（页面只写 Yunnan）", "2012 入藏", SMVK % "2403125", "A", "yes"),
    ("R20OF-007", "SMVK", "瑞典世界文化博物馆（民族志博物馆）", "白族扎染布",
     "2012.02.0002", "Bai", "云南（页面只写 Yunnan）", "2012 入藏", SMVK % "2403126", "A", "yes"),
]

# obj_id, image_id, image_url, w, h, view_zh, band, angle, counts, note
VIEWS = [
    # FE.148-2025
    ("R20OF-001", "2026PP1191", VAM_IMG % "2026PP1191", 1000, 1305, "正面（白地十字绣＋亮片，蓝白流苏在上缘）", "正面", 0, 1,
     "直立正对镜头；页面原文 the front is hand-embroidered in white cross stitch，与图一致"),
    ("R20OF-001", "2026PP1190", VAM_IMG % "2026PP1190", 1000, 1305, "背面（红绿条纹衬里朝外，翻卷呈侧倾）", "背面", 180, 1,
     "页面原文 the reverse is covered with red and green striped cotton，与图一致；器物略侧倾，判 180±10"),
    ("R20OF-001", "2026PP1188", VAM_IMG % "2026PP1188", 1000, 1305, "侧前 3/4（自一端斜看，露衬里与厚度）", "无", 60, 0,
     "自判约 60°，不落 0/90/180 带"),
    ("R20OF-001", "2026PP1189", VAM_IMG % "2026PP1189", 1000, 1305, "侧后 3/4（自另一端斜看，可见馆藏签 FE.148-2025）", "无", 120, 0,
     "自判约 120°，不落带"),
    # FE.149-2025
    ("R20OF-002", "2026PP1195", VAM_IMG % "2026PP1195", 1000, 1330, "正面（彩色丝绣＋亮片缘，人台正面近景）", "正面", 0, 1,
     "人台正面平视；页面原文 the front is decorated with hand-embroidered floral motifs"),
    ("R20OF-002", "2026PP1193", VAM_IMG % "2026PP1193", 1000, 1330, "侧面（正侧 90°，人台左向）", "侧面", 90, 1,
     "人台正侧，鼻尖方向与镜头垂直"),
    ("R20OF-002", "2026PP1194", VAM_IMG % "2026PP1194", 1000, 1330, "背面（人台背视，见后脑与后缘）", "背面", 180, 1,
     "人台背视，编发与后颈可见"),
    ("R20OF-002", "2026PP1196", VAM_IMG % "2026PP1196", 1000, 1330, "背面近景（后缘系带与条纹衬里）", "背面", 180, 1,
     "同为 180 带，属背面重复视角，不计新增面"),
    ("R20OF-002", "2026PP1192", VAM_IMG % "2026PP1192", 1000, 1330, "侧前 45°（人台斜侧）", "无", 45, 0,
     "45°，按判据不计面"),
    ("R20OF-002", "2026PP7860", VAM_IMG % "2026PP7860", 1000, 1330, "顶部俯视近距（亮片缘与蓝流苏）", "无", 0, 0,
     "俯视近距，不计面"),
    # FE.150-2025
    ("R20OF-003", "2026PP1200", VAM_IMG % "2026PP1200", 1000, 1330, "正面（直立正对，梅花纹＋白色流苏缘）", "正面", 0, 1,
     "器物直立正对镜头，左右对称"),
    ("R20OF-003", "2026PP1199", VAM_IMG % "2026PP1199", 1000, 1330, "背面（另一面，见条纹衬里与馆藏签 FE.150-2025）", "背面", 180, 1,
     "与 1200 互为对置面，衬里与签条可见"),
    ("R20OF-003", "2026PP1197", VAM_IMG % "2026PP1197", 1000, 1330, "侧前 3/4（约 45°）", "无", 45, 0,
     "45°，不计面"),
    ("R20OF-003", "2026PP1198", VAM_IMG % "2026PP1198", 1000, 1330, "侧后 3/4（约 135°）", "无", 135, 0,
     "135°，不在带内"),
    # FE.151
    ("R20OF-004", "2026PP1204", VAM_IMG % "2026PP1204", 1000, 1330, "正面（靛蓝扎染巾面＋彩色亮片缘，人台正面近景）", "正面", 0, 1,
     "人台正面平视，页面原文 the front is covered with an indigo resist-dyed towel"),
    ("R20OF-004", "2026PP1202", VAM_IMG % "2026PP1202", 1000, 1330, "侧面（正侧 90°，人台右向）", "侧面", 90, 1,
     "人台正侧 90°，可见上下两层厚度"),
    ("R20OF-004", "2026PP1203", VAM_IMG % "2026PP1203", 1000, 1330, "背面（后脑与后缘，系带在后）", "背面", 180, 1,
     "人台背视"),
    ("R20OF-004", "2026PP1205", VAM_IMG % "2026PP1205", 1000, 1330, "背面近景（后缘亮片缘与条纹衬里）", "背面", 180, 1,
     "同为 180 带，背面重复视角"),
    ("R20OF-004", "2026PP1201", VAM_IMG % "2026PP1201", 1000, 1330, "侧前 45°", "无", 45, 0,
     "45°，不计面"),
    # FE.263 彝族套装
    ("R20OF-005", "2019LY9733", VAM_IMG % "2019LY9733", 1000, 1330, "平铺·无袖外褂正面（满绣团花）", "无", 0, 0,
     "平铺拍摄，按判据不计面"),
    ("R20OF-005", "2019LY9731", VAM_IMG % "2019LY9731", 1000, 750, "平铺·无袖外褂背面（靛蓝细褶素面）", "无", 180, 0,
     "平铺，不计面"),
    ("R20OF-005", "2019LY9734", VAM_IMG % "2019LY9734", 1000, 1330, "平铺·另一件无袖褂正面（团花）", "无", 0, 0,
     "平铺，不计面"),
    ("R20OF-005", "2019LY9736", VAM_IMG % "2019LY9736", 1000, 750, "平铺·长袖褂正面（门襟＋银扣）", "无", 0, 0,
     "平铺，不计面"),
    ("R20OF-005", "2019LY9732", VAM_IMG % "2019LY9732", 1000, 750, "平铺·长袖褂背面", "无", 180, 0,
     "平铺，不计面"),
    ("R20OF-005", "2019LY9735", VAM_IMG % "2019LY9735", 1000, 750, "平铺·内层长袖褂正面（素靛蓝，排扣）", "无", 0, 0,
     "平铺，不计面"),
    # SMVK 2012.02.0001
    ("R20OF-006", "2012.02.0001", SMVK_IMG % "2403435", 650, 800, "整幅平铺（团花＋边框）", "无", 0, 0,
     "织物平铺，无正/侧/背可言"),
    ("R20OF-006", "2012.02.0001_3", SMVK_IMG % "2403440", 1000, 667, "局部（团花放射纹放大）", "无", None, 0,
     "局部细节"),
    ("R20OF-006", "2012.02.0001_4", SMVK_IMG % "2403445", 533, 800, "局部（菱形开光放大）", "无", None, 0,
     "局部细节"),
    ("R20OF-006", "2012.02.0001_5", SMVK_IMG % "2403450", 533, 800, "局部（直边镶线放大）", "无", None, 0,
     "局部细节"),
    # SMVK 2012.02.0002
    ("R20OF-007", "2012.02.0002", SMVK_IMG % "2403455", 696, 800, "整幅平铺（列状圆点＋竖条）", "无", 0, 0,
     "织物平铺，无面可言"),
    ("R20OF-007", "2012.02.0002_3", SMVK_IMG % "2403460", 1000, 667, "局部（成列圆点与竖条）", "无", None, 0,
     "局部细节"),
    ("R20OF-007", "2012.02.0002_4", SMVK_IMG % "2403465", 533, 800, "局部（单枚圆点极致放大）", "无", None, 0,
     "局部细节"),
    ("R20OF-007", "2012.02.0002_5", SMVK_IMG % "2403470", 533, 800, "局部（竖条夹圆点）", "无", None, 0,
     "局部细节"),
    ("R20OF-007", "2012.02.0002_6", SMVK_IMG % "2403475", 533, 800, "局部（布边接缝）", "无", None, 0,
     "局部细节"),
]

# obj_id -> (n_images, faces_distinct, identity_note, dims_raw, dims_hits, dims_source, note)
CHECK = {
    "R20OF-001": (4, 2,
                  "同页四图共用馆藏号 FE.148-2025，页面 physicalDescription 明确 front / reverse 两面",
                  "Length 55 / Length 41 / Height 15 / Thickness 5 / Length 69", 5, "单源（V&A 藏品页）",
                  "无 90° 侧视；两面靠对置立面成立"),
    "R20OF-002": (6, 3,
                  "同页六图共用 FE.149-2025；1196 与 1194 同属背面带",
                  "Length 54 / Thickness 8 / Height 12 / Length 20", 4, "单源（V&A 藏品页）",
                  "正/侧/背齐，唯一一件三面完整的白族头饰"),
    "R20OF-003": (4, 2,
                  "同页四图共用 FE.150-2025；两图带馆藏签可对",
                  "Length 51 / Length 36 / Thickness 6 / Height 12 / Length 20", 5, "单源（V&A 藏品页）",
                  "无 90° 侧视，仅 45/135 斜角"),
    "R20OF-004": (6, 3,
                  "同页六图共用 FE.151:1, 2-2025",
                  "Length 56 / Length 37.5 / Height 14 / Thickness 5.5", 4, "单源（V&A 藏品页）",
                  "正/侧/背齐；1205 与 1203 同属背面带"),
    "R20OF-005": (6, 0,
                  "同页六图共用 FE.263:1 to 3-2018，但六图分属套装三件（页面未逐件编号），"
                  "故不能以「同一件」直接对读镜像——同一性锚定在套装号，不在单件",
                  "无（页面未给尺寸）", 0, "—",
                  "全为平铺；按判据 0 个严格面。三件×正背的组套关系需靠图内形制差异分辨"),
    "R20OF-006": (4, 0,
                  "同页四图共用 2012.02.0001",
                  "无（页面未给尺寸）", 0, "—",
                  "织物：整幅平铺＋3 局部，无面"),
    "R20OF-007": (5, 0,
                  "同页五图共用 2012.02.0002",
                  "无（页面未给尺寸）", 0, "—",
                  "织物：整幅平铺＋4 局部，无面"),
}

# 仅单图 / 多图但 0 面的「可锚不可用」清单
SINGLE = [
    ("云南省博物馆", "白族女子套装（头饰／上衣／褂／裤／围腰）", "无",
     "页面无馆藏号", "https://www.ynmuseum.org/html/ethnic/2020/2/25/dcc4ce33-6064-4efb-85e3-5835a2697ce8.html",
     1, "1 张整组陈列照＋逐件尺寸文字", "单图，只能定到「大理地区」，无号无背视", "SINGLE_IMAGE_NO_REG"),
    ("云南省博物馆", "白族绣花背被", "无",
     "页面无馆藏号", "https://www.ynmuseum.org/html/ethnic/2020/2/25/1ddd934f-5751-41ba-8718-768f24def7a5.html",
     1, "1 张整幅平铺图＋规格行", "单图且平铺，无正/侧/背", "SINGLE_IMAGE_NO_REG"),
    ("云南省博物馆", "白族绣花香包", "无",
     "页面无馆藏号", "https://www.ynmuseum.org/html/ethnic/2020/2/25/0b1aec05-0d02-4f64-8e3e-2e3572f417b2.html",
     1, "1 张器物图", "单图；小件本无三面", "SINGLE_IMAGE_NO_REG"),
    ("云南省博物馆", "白族扎染", "无",
     "页面无馆藏号", "https://www.ynmuseum.org/html/ethnic/2020/2/19/a6abf4fc-563d-48ce-b41a-22fa0766d49e.html",
     1, "1 张工艺说明配图", "单图，且为工艺演示照，非藏品正视", "SINGLE_IMAGE_NO_REG"),
    ("云南民族博物馆", "白族女服（大理中老年五件套）", "无",
     "页面无馆藏号", "https://www.ynnmuseum.cn/collection-1/show-43.html",
     1, "1 张五件套合影＋「云南大理 棉、丝绒质」", "单图合影，五件互叠，无法逐件判面", "SINGLE_IMAGE_NO_REG"),
    ("云南民族博物馆", "白族女服（兰坪勒墨人，麻、贝质）", "无",
     "页面无馆藏号", "https://www.ynnmuseum.cn/collection-1/show-44.html",
     1, "1 张九件合影＋产地质地", "单图合影，同上", "SINGLE_IMAGE_NO_REG"),
    ("V&A", "彝族男子节日套装 FE.263:1 to 3-2018", "FE.263:1 to 3-2018",
     "有号", "https://collections.vam.ac.uk/item/O1460569/",
     6, "6 图：三件各正背平铺", "多图但全为平铺，0 个严格面；且六图分属三件，单件同一性未逐件编号", "MULTIVIEW_NO_FACE"),
    ("SMVK", "白族扎染布 2012.02.0001", "2012.02.0001",
     "有号", "https://samlingar.varldskulturmuseet.se/object/2403125",
     4, "4 图：整幅平铺＋3 局部", "多图但为织物平铺，无面可言", "MULTIVIEW_NO_FACE"),
    ("SMVK", "白族扎染布 2012.02.0002", "2012.02.0002",
     "有号", "https://samlingar.varldskulturmuseet.se/object/2403126",
     5, "5 图：整幅平铺＋4 局部", "同上", "MULTIVIEW_NO_FACE"),
]

# holder, holder_en, site, reach, n_img_per_object, multiview, verdict, evidence, note
MUSEUMS = [
    ("英国维多利亚与艾尔伯特博物馆", "V&A", "collections.vam.ac.uk + api.vam.ac.uk",
     "ok", "4–6", "yes", "MULTIVIEW_YES",
     "API museumobject 返回 images[] 数组，逐张可下 IIIF 原图；FE.148/149/150/151/263 均有 4–6 张",
     "本轮唯一产出≥2 严格面的馆"),
    ("瑞典世界文化博物馆", "SMVK / Världskulturmuseerna", "samlingar.varldskulturmuseet.se",
     "ok", "1–9", "yes", "MULTIVIEW_YES",
     "新站 /api/object/{id} 返回 images[]；白族仅 2 件（2012.02.0001/0002），各 4/5 张，但全为平铺＋局部",
     "会多图，但白族对象是织物，无面；Lisu 130 件多图但征集地是缅甸 Kambaiti，超范围"),
    ("大英博物馆", "British Museum", "britishmuseum.org/collection",
     "blocked-403", "—", "unknown", "BLOCKED",
     "curl 与抓取工具均被合规/Cloudflare 拦截（403）", "未绕，记为不可核实"),
    ("大都会艺术博物馆", "The MET", "collectionapi.metmuseum.org",
     "ok", "0–19", "yes", "NO_OBJECT",
     "Open Access API v1.1 可用；q=Yunnan 21 条、q=Bai costume 12 条，逐条查 additionalImages："
     "无白族/云南民族服饰，只有大理国甲胄（2014.592，6 图）与彝族漆皮甲片（2001.632）",
     "有强的多视角机制，但本轮对象里没有服装"),
    ("布鲁克林博物馆", "Brooklyn Museum", "brooklynmuseum.org",
     "timeout", "—", "unknown", "UNREACHABLE", "连接超时（000）", "未绕"),
    ("里特贝格博物馆", "Museum Rietberg", "rietberg.ch",
     "ok", "—", "no", "NO_PUBLIC_DB",
     "官网仅机构页，未提供公开在线藏品库入口（collection.rietberg.ch 证书不匹配）",
     "其中国收藏以古玉/青铜为主，无白族服饰"),
    ("凯布朗利博物馆", "Musée du quai Branly", "collections.quaibranly.fr",
     "timeout", "—", "unknown", "UNREACHABLE", "连接超时（000）", "未绕"),
    ("荷兰世界博物馆（莱顿）", "Wereldmuseum Leiden", "collectie.wereldmuseum.nl",
     "ok", "1", "no", "NO_MULTIVIEW",
     "记录页 HTML 内 imageproxy 仅一个 filename，无画廊/无多图切换；Yunnan 64 条以照片为主",
     "结构上不提供多视角"),
    ("皮特河博物馆", "Pitt Rivers Museum", "prm.ox.ac.uk/collections-online",
     "ok", "—", "unknown", "NO_API",
     "在线藏品库为前端应用（#/search），未取得可编程检索接口，本轮未逐件核",
     "未绕；未验证到白族服饰"),
    ("云南省博物馆", "Yunnan Provincial Museum", "ynmuseum.org",
     "ok", "1", "no", "NO_MULTIVIEW",
     "白族 4 件逐页核：每页只有 1 张藏品图（其余为页眉/二维码素材）",
     "也无一页给馆藏号"),
    ("云南民族博物馆", "Yunnan Nationalities Museum", "ynnmuseum.cn",
     "ok", "1", "no", "NO_MULTIVIEW",
     "服饰类 show-43/44/45/46 逐页核：每页 1 张藏品图，另 3 张为全站共用模板图",
     "服饰页无尺寸栏、无馆藏号"),
    ("大理州博物馆", "Dali Prefecture Museum", "dlzbwg.com",
     "blocked-403", "—", "unknown", "BLOCKED", "官网 Cloudflare 403", "未绕；其藏品页结构未知"),
    ("贵州省博物馆／贵州省民族博物馆", "Guizhou Provincial Museum", "gzmzbwg.com",
     "dns-fail", "—", "unknown", "UNREACHABLE", "域名不可解析（上一轮为「维护中」）", "未绕"),
    ("广西民族博物馆", "Guangxi Museum of Nationalities", "gxmzbwg.com",
     "dns-fail", "—", "unknown", "UNREACHABLE", "域名不可解析；未检索到公开在线藏品库",
     "其藏品多以官微图说发布，非可检索库"),
]


def write_csv(name, header, rows):
    path = os.path.join(HERE, name)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return path


def main():
    obj_map = {o[0]: o for o in OBJECTS}

    faces_rows = []
    for (oid, img, url, w_, h_, view, band, ang, cnt, note) in VIEWS:
        o = obj_map[oid]
        faces_rows.append([oid, o[1], o[2], o[3], o[4], o[5], o[6], o[7], o[8],
                           img, url, w_, h_, view, band, "" if ang is None else ang,
                           cnt, note, o[9], o[10]])
    write_csv("object-faces.csv",
              ["obj_id", "holder", "holder_cn", "object_name_zh", "reg_no", "ethnic",
               "locality", "era", "page_url", "image_id", "image_url", "img_w", "img_h",
               "view_zh", "face_band", "angle_deg", "counts_as_face", "judge_note",
               "evidence_grade", "net_new"],
              faces_rows)

    check_rows = []
    for oid, holder, holder_cn, name, reg, eth, loc, era, url, grade, net in OBJECTS:
        n_img, faces, ident, dims_raw, dims_hits, dims_src, note = CHECK[oid]
        vs = [v for v in VIEWS if v[0] == oid]
        bands = []
        for v in vs:
            if v[8] == 1 and v[6] not in bands:
                bands.append(v[6])
        check_rows.append([oid, holder, holder_cn, reg, name, eth, loc, era,
                           n_img, len(vs), len(bands), "yes" if len(bands) >= 2 else "no",
                           " / ".join(bands) if bands else "无",
                           "yes" if "侧面" in bands else "no",
                           url,
                           " | ".join(v[1] for v in vs),
                           dims_raw, dims_hits, dims_src, grade, net, note])
    write_csv("faces-check.csv",
              ["obj_id", "holder", "holder_cn", "reg_no", "object_name_zh", "ethnic",
               "locality", "era", "n_images", "n_views_read", "faces_distinct",
               "strict_faces_ge2", "face_bands", "has_side_view", "page_url",
               "image_filenames", "dims_raw_cm", "dims_hits", "dims_source",
               "evidence_grade", "net_new", "note"],
              check_rows)

    write_csv("single-face.csv",
              ["holder", "object_name_zh", "reg_no", "reg_no_status", "page_url",
               "n_images", "what_page_gives", "why_insufficient", "code"],
              SINGLE)

    write_csv("no-multiview.csv",
              ["holder_cn", "holder_en", "site", "reach", "images_per_object",
               "supports_multiview", "verdict", "evidence", "note"],
              MUSEUMS)

    # stats
    n_views = len(VIEWS)
    n_face_views = sum(1 for v in VIEWS if v[8] == 1)
    n_ge2 = sum(1 for r in check_rows if r[11] == "yes")
    n_lt2 = len(check_rows) - n_ge2
    bands_total = sum(r[10] for r in check_rows)
    verdicts = {}
    for m in MUSEUMS:
        verdicts[m[6]] = verdicts.get(m[6], 0) + 1
    stats = {
        "objects_with_multiview": len(OBJECTS),
        "objects_bai": sum(1 for o in OBJECTS if o[5] == "Bai"),
        "objects_yi": sum(1 for o in OBJECTS if o[5] == "Yi"),
        "views_total": n_views,
        "views_counted_as_face": n_face_views,
        "distinct_strict_faces": bands_total,
        "objects_ge2_strict_faces": n_ge2,
        "objects_lt2_strict_faces": n_lt2,
        "dims_objects": sum(1 for o in OBJECTS if CHECK[o[0]][4] > 0),
        "dims_values": sum(CHECK[o[0]][4] for o in OBJECTS),
        "museum_verdicts": verdicts,
        "museums_audited": len(MUSEUMS),
        "single_face_rows": len(SINGLE),
        "net_new_objects": sum(1 for o in OBJECTS if o[10] == "yes"),
        "net_new_wearable": 5,
        "strict": 0,
        "publishable": 0,
        "as_of": "2026-12-26",
    }
    with open(os.path.join(HERE, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
