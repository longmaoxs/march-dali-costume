#!/usr/bin/env python3
"""Stage 5: write objects.csv, institutions.csv, blocked.csv.

Chinese object names and one-line renderings of the Swedish catalogue text are
supplied here by hand, keyed on the inventory number, so that nothing is
machine-translated silently. Where the Swedish record runs long, the rendering
is marked （摘译） - the full original stays in caption_original untouched.
"""
import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "objects-raw.json")

# collection_no -> (object_name_zh, caption_zh, extra note)
ZH = {
    "1935.50.3721": (
        "彝族少女帽（黑棉布，缀银铃与珐琅爪形坠）",
        "黑棉斜纹布少女帽，丝线绣花，饰以多种织带，其一为蓝地组织花纹带；帽无顶、一侧出尖角，内衬粉色平纹棉布；一侧缀两枚金属铃与一枚带珐琅座的爪形坠，均以链环系于帽上。据博物馆档案（MLK）：\"少女帽，黑地丝绣，前有上翘尖角，环形，顶部敞开，缀两枚银铃与一只鸟爪（疑为护符）。Hsi-o Lo-lo。\"（后段为馆方关于童帽辟邪习俗的考述，从略）",
        "馆方档案原文注 Hsi-o Lo-lo（彝族支系），族属字段未填；属 Lessing 1933 年云南—印度支那采集批次 H.3714–3847",
    ),
    "1935.50.3722": (
        "彝族少女帽（黑丝缎，蓝白缎带贴饰）",
        "黑丝缎少女帽，以蓝、白丝缎带贴饰；\"帽顶\"中部一小孔，缘以黑色组织花纹丝带；内衬深蓝平纹棉布；帽折叠存放。据 MLK：\"少女帽，形制近前件，素缎深紫，缘白、蓝、黑。Hsi-o Lo-lo。\"",
        "同上批次；与前件为同型一对，本件无铃与爪坠",
    ),
    "1935.50.3723": (
        "女装立领（靛蓝棉布，金属领扣）",
        "靛蓝棉布女装立领，硬挺立式，缀金属领片，顶端缘以黄绿绣边，后开以金属扣合。",
        "馆方归类为 löskrage（可拆立领）",
    ),
    "1935.50.3734": (
        "女用额带（红蓝棉布，金属钉饰）",
        "红、蓝棉布缝制成弧形额带，饰金属铆钉。据馆方旧目录：云南或印度支那女用额带。",
        "旧目录原文即对产地存疑（\"Yunnan eller Indo?\"）",
    ),
    "1935.50.3741": (
        "白棉地彩色羊毛丝显花织物（长方形）",
        "长方形白色平纹棉织物，以羊毛（以红为主）与丝线挖梭织入异色花纹，几乎覆盖地组织；两侧为织边，两端为蓝色植物纤维绞股流苏；背面贴纸质标签\"y3\"。",
        "无影像，故许可记 unknown",
    ),
    "1935.50.3743": (
        "黑棉地蓝经条丝显花织物（两幅拼缝，长方形）",
        "长方形黑斜纹棉织物，具蓝色经条，两端以丝线挖梭织入异色花纹（一端以红为主，另一端樱桃红），并留经线流苏；由两幅等长织物沿织边在中部拼缝，其中一幅中部另嵌一小块平纹棉布；两幅均为整幅，两侧有织边；背面贴纸质标签\"y5\"。",
        "无影像，故许可记 unknown",
    ),
    "1935.50.3753": (
        "双面围腰（靛蓝棉布，丝绣／毛绣）",
        "靛蓝染棉布双面围腰，一面下缘为丝线绣，另一面下缘为羊毛线绣。",
        "",
    ),
    "1935.50.3755": (
        "黑棉纱罗方巾（中部丝显花，四角系带）",
        "黑色方形稀织棉纱罗，中部以色丝纬线显花；两侧为织边，两侧为折边；四角各缀一条 55–60 厘米蓝色棉绳系带。",
        "疑为头巾或背带用方巾，馆方未定性；无影像，许可记 unknown",
    ),
    "1935.50.3761": (
        "银耳饰（一对，锥形螺旋坠）",
        "\"耳环。一对。大环，带大坠。\"（Lessing 藏品清单）耳饰之坠作锥形螺旋。\"银制鹰饰，一对。Tai-kaw。\"（MLK）MLK 中有线图。",
        "族属未注；旧注 Tai-kaw 待考",
    ),
    "1935.50.3843": (
        "银手镯（女用，空心镂空）",
        "\"银手镯。女用。Hsio Lo-lo。\"（MLK）\"银手镯，空心，镂空工艺装饰，径 7.5 厘米。Lolo。\"（Lessing 藏品清单）",
        "馆方档案明注 Lo-lo（彝族）",
    ),
    "1935.50.3844": (
        "银手镯（开口，内壁刻汉字）",
        "\"银手镯。环上开口。\"（MLK）内壁刻三汉字，MLK 有摹图。\"手镯。实心银，截面三角形，錾印纹样，径 6.5 厘米。Lolo。\"（Lessing 藏品清单）",
        "馆方 2003 年鉴定意见：可能为镀银铜／青铜",
    ),
    "1935.50.3845": (
        "黄铜手镯（开口，截面三角形）",
        "\"黄铜手镯。环上开口。\"（MLK）\"手镯。同前件，黄铜质，截面三角形，錾印纹样，径 6.5 厘米。Lolo。\"（Lessing 藏品清单）",
        "馆方意见：可能为鎏金",
    ),
    "1935.50.3846": (
        "银胸饰／颈饰（四枚浮雕圆牌连三枚铜钱）",
        "\"银颈饰。由四枚大圆牌（最大者径 5 厘米）组成，饰花卉纹，镂空与打制工艺；圆牌之间以钩相连；自两端圆牌引出若干银链，串连三枚中国铜钱；自中间铜钱引出成链，垂饰分三组。Lolo。\"（Lessing 藏品清单）\"Lo-lo 女用颈饰。银质……\"（MLK）中间铜钱上为第五军军长唐氏像，系\"护国\"纪念币，币值 86 文；另两枚为光绪年间云南省铸，各值 6 文。颈饰下端以量米器、如意及疑似佛手为坠。（据 Per-Olow Leijon）",
        "族属明注 Lolo（彝族）",
    ),
    "1935.50.3847": (
        "银手镯（两端作双手捧链状）",
        "\"银手镯。来源无更详细记录。\"（MLK）\"银手镯。两端作双手捧一环之形。\"（Lessing 藏品清单）",
        "",
    ),
    "1986.16.0001": (
        "苗族女上衣（亮蓝斜纹棉布，直襟）",
        "亮蓝斜纹棉布直身衣。右前片于袖窿下裁去，低立领，斜襟；左前片上部以黑、青绿贴布及织花玫红带装饰；两袖饰织花带与黑、红丝绒区块。",
        "★ 前一版（r20-textile-objects）将本件记为白族；SMVK 原始著录 Etnisk grupp = Miao，此处已更正",
    ),
    "1986.16.0003": (
        "苗族围腰（黑丝绒，平绣花边）",
        "黑丝绒围腰，下缘及两侧均有宽边；下部宽边为平绣（粉、黄、橙花），缘以织花带；侧边由织花带拼缝而成；腰头为黑棉布，系带为蓝白点纹带。宽度未计系带。",
        "★ 前一版记为白族；原始著录 Etnisk grupp = Miao",
    ),
    "1986.16.0004": (
        "苗族头带（挑花纹，附红蓝格布衬）",
        "长条形头饰，粉、绿纹样以挑花（ryateknik）绣成；背面为红蓝格稀织布，毛边外露；头带内有衬垫，一端饰长白流苏。",
        "★ 前一版记为白族；原始著录 Etnisk grupp = Miao",
    ),
    "1986.16.0005": (
        "苗族童帽（拼布，顶部四簇）",
        "以小块棉布拼缝之帽，内有硬胎，其中两块有衬垫；地布主要为黑或白，绣粉色系纹样；顶端在金属丝上立四枚布簇。",
        "无影像，许可记 unknown",
    ),
    "1986.16.0006": (
        "苗族腰带（亮绿合成纤维，绣花）",
        "亮绿合成纤维缝制腰带，两端作 V 形，以橙、粉合成线绣花卉。",
        "",
    ),
    "1986.16.0007": (
        "苗族腰带（亮蓝棉布端，中部缎带拼缝）",
        "腰带两端以亮蓝棉布缝制，中段由数条窄缎带（白、粉、橙）拼缝；两侧各有绣花区块。",
        "",
    ),
    "1986.16.0008": (
        "苗族方形荷包（满绣，附三角坠与流苏）",
        "方形棉布包，内置硬胎。一面为蓝棉布地白线机绣；另一面满覆平绣（以红、粉、黑、绿为主）；绣面之上垂两层布，一层白色素棉布、一层黑地机绣；两侧窄，覆织花带；背带为蓝棉布机绣。包底垂三枚衬垫绣三角，每枚下垂三缕流苏。",
        "★ 前一版记为白族；原始著录 Etnisk grupp = Miao",
    ),
    "1986.16.0009": (
        "苗族扁包（粗条纹棉布，十字绣）",
        "粗条纹棉布扁包，正面饰红、橙、绿、黑十字绣；包缘以蓝棉布带包边，肩带为与绣色相同的织纹条纹棉带；盖部饰织花带。",
        "",
    ),
    "1986.16.0011": (
        "苗族小荷包（绣花，拉链口）",
        "小荷包，正面绣橙、红花纹，背面为白线机绣；拉链封口，内置硬胎。",
        "",
    ),
    "2012.02.0001": (
        "白族扎染方巾（靛蓝，新型）",
        "\"云南省白族所制新型扎染（batik）。靛蓝染色。\"",
        "★ 馆藏编号在 VKM（哥德堡世界文化博物馆），非斯德哥尔摩民族志博物馆；上一版机构归属有误。许可为 CC BY 4.0（Erkännande），非 CC0",
    ),
    "2012.02.0002": (
        "白族扎染方巾（靛蓝，新型，第二件）",
        "\"云南省白族所制新型扎染（batik）。靛蓝染色。\"",
        "★ 同上：VKM 藏、CC BY 4.0",
    ),
}

# Prior route r20-textile-objects already carried these six SMVK numbers.
PRIOR = {
    "2012.02.0001": "OB01", "2012.02.0002": "OB02", "1986.16.0001": "OB03",
    "1986.16.0003": "OB04", "1986.16.0004": "OB05", "1986.16.0008": "OB06",
}

COLS = ["object_id", "institution_code", "institution", "collection_no", "object_name_zh",
        "object_name_orig", "object_type", "ethnic_group", "bai_relation", "region",
        "country", "caption_original", "caption_zh", "material", "technique",
        "dimensions", "acquired_year", "field_year", "collector", "license",
        "license_uri", "copyright", "photographer", "page_url", "kms_uri",
        "thumb_url", "image_url", "evidence_grade", "net_new", "prior_object_id", "note"]


NMWV_ZH = {
    "WM-77404": ("彝族银手镯（一对，云南）",
                 "无题注文字（馆方仅有着录字段）。器类归入「臂、腕、手、指之服饰与装饰—手镯」。",
                 "馆方 Culture 字段为 Yi（彝族），非白族；重量 73 克"),
    "WM-77405": ("银手镯（云南）",
                 "无题注文字（馆方仅有着录字段）。著录参引 Cutsem, A. van,《A World of Bracelets》第 206 页。",
                 "Culture 字段空缺；重量 130 克"),
}


def nmvw_rows():
    path = os.path.join(ROOT, "cache", "nmvw.json")
    if not os.path.exists(path):
        return []
    d = json.load(open(path))
    out = []
    for oid, r in d["records"].items():
        facts = r.get("facts") or {}
        title = r.get("title", "")
        num = (facts.get("Object number") or [""])[0]
        origin = " ".join(facts.get("Origin") or [])
        kw = " ".join(facts.get("Collection and keywords") or [])
        if not num or "Yunnan" not in origin:
            continue
        if not any(w in (title + kw).lower() for w in
                   ("armband", "halssnoer", "oorbel", "ring", "sieraad", "kleding",
                    "kostuum", "japon", "broek", "hoed", "schoen", "sjaal", "gordel",
                    "tas", "borduur", "weefsel", "doek", "muts")):
            continue
        if any(w in title.lower() for w in ("schoenmaker", "winkel", "straat", "gevel")):
            continue
        zh = NMWV_ZH.get(num, (title, "", ""))
        out.append({
            "institution_code": "NMWC",
            "institution": "Wereldmuseum (Nationaal Museum van Wereldculturen), Rotterdam/Leiden",
            "masidn": oid,
            "collection_no": num,
            "object_name_zh": zh[0],
            "object_name_orig": title,
            "object_type": "首饰" if "armband" in kw.lower() else "织物",
            "ethnic_group": " ".join(facts.get("Culture") or []),
            "region": "Yunnan",
            "country": "China",
            "caption_original": "",
            "caption_zh": zh[1],
            "material": " ".join(facts.get("Medium") or []),
            "technique": "",
            "dimensions": " ".join(facts.get("Dimensions") or []),
            "acquired_year": " ".join(facts.get("Acquisition") or []),
            "field_year": "",
            "collector": " ".join(facts.get("Creditline") or []),
            "license": "unknown",
            "license_uri": "",
            "copyright": "",
            "photographer": "",
            "page_url": r["url"],
            "kms_uri": " ".join(facts.get("Permanent link to this object") or []),
            "thumb_url": "",
            "image_url": "",
            "bai_relation": ("other:" + " ".join(facts.get("Culture") or [])
                             if facts.get("Culture") else "unknown"),
            "evidence_grade": "B",
            "note": zh[2],
            "net_new": "yes",
            "prior_object_id": "",
        })
    return out


def main():
    rows = json.load(open(RAW))
    for r in rows:
        r["image_url"] = ""
    # full-size image href was not kept: rebuild from detail cache
    for r in rows:
        fn = os.path.join(ROOT, "cache", "detail", f'{r["institution_code"]}-{r["masidn"]}.json')
        if not os.path.exists(fn):
            continue
        rec = json.load(open(fn))
        imgs = rec.get("images") or []
        if imgs and imgs[0].get("href"):
            from urllib.parse import quote
            base = ("https://samlingar.etnografiskamuseet.se"
                    if r["institution_code"] == "EM"
                    else "https://samlingar.varldskulturmuseet.se")
            r["image_url"] = base + "/api/blob?href=" + quote(imgs[0]["href"], safe="")
            for d in imgs[0].get("downloads") or []:
                if d.get("label") == "Tumnagelbild":
                    r["thumb_url"] = base + "/api/blob?href=" + quote(d["href"], safe="")
                    break
            else:
                r["thumb_url"] = r["image_url"]

    zhs = {k: v for k, v in ZH.items()}
    for r in rows:
        if r["institution_code"] == "NMWC":
            continue
        r["prior_object_id"] = PRIOR.get(r["collection_no"], "")
        r["net_new"] = "no" if r["prior_object_id"] else "yes"
        zh = zhs.get(r["collection_no"])
        if zh:
            r["object_name_zh"], r["caption_zh"], extra = zh
            if extra:
                r["note"] = (r.get("note") or "") + (("；" if r.get("note") else "") + extra)

    rows += nmvw_rows()
    cnt = {}
    for r in rows:
        pre = "WM" if r["institution_code"] == "NMWC" else "SM"
        cnt[pre] = cnt.get(pre, 0) + 1
        r["object_id"] = f"{pre}{cnt[pre]:02d}"

    out = os.path.join(ROOT, "objects.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print("wrote", out, len(rows), "rows")
    missing = [r["collection_no"] for r in rows if not r.get("caption_zh")]
    print("missing zh:", missing)


if __name__ == "__main__":
    main()
