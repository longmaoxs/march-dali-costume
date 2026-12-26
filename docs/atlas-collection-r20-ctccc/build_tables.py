#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 R20-CTCCC 各表。数据源：snapshot/cards-bai-209.json（2026-12-26 直读 ctccc.tc.fju.edu.tw 209 张白族馆卡）。
口径：只计净新；strict=0、publishable=0；只用 evidence_grade（A/B/C，D 仅旁证不入评级）。
量法未说明一律写 unknown，不代填。
"""
import csv, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(HERE, "snapshot", "cards-bai-209.json")
BASE = "https://ctccc.tc.fju.edu.tw/index.php?ch=view&no={}&fm=tcdm02"

rows = json.load(open(SNAP, encoding="utf-8"))
by_no = {r["no"]: r for r in rows}


def style_of(desc):
    hits = re.findall(r"(周城型|沙坪型|白族型|大理城|大理型)", desc or "")
    return "、".join(dict.fromkeys(hits)) or "未标"


def motif_of(name, desc):
    toks = re.findall(r"[\u4e00-\u9fa5]{2,6}?[紋文]", name or "")
    for w in ["花鳥", "花草", "蝴蝶", "蝶", "牡丹", "梅花", "石榴", "虎頭", "盤形", "回紋", "幾何", "龍", "雲頭", "卷草"]:
        if w in (name or "") or w in (desc or ""):
            toks.append(w)
    out = []
    for t in toks:
        if t not in out:
            out.append(t)
    return "、".join(out) if out else "未注"


def geo_level(g):
    if not g:
        return "未刊"
    parts = [p.strip() for p in g.split("/")]
    if len(parts) <= 3:
        return "省"
    return "州（" + parts[-1] + "）"


def leaf(t):
    return (t or "").split(" / ")[-1].strip()


# ---- 纵向/横向语义的逐件判定（仅限本轮逐张看过平铺照的 4 件 + 通用 unknown）----
AXIS = {
    "0011270000": dict(
        len_sem="幅宽（横向，最宽处）", width_sem="垂高（纵向，腰头下沿至下摆）", height_sem="厚度未量",
        axis_ev="平铺照比例反推：图测 w/h=1.349 ≠ 97.8/68.3=1.432；若 長 取纵向则图测应为 0.694，方向相反",
        conf="B", part="围腰幅宽 / 围腰垂高",
        note="卡片只给『長／寬』，未说明量法；本条判定为：長＝围腰横向最宽，寬＝垂高。与上游 IC08 记作『围腰长 97.8』的读法相反"),
    "0011240000": dict(
        len_sem="衣长（纵向，后领中至下摆）", width_sem="身宽（横向，袖窿下平量）", height_sem="厚度未量",
        axis_ev="平铺照比例反推：图测 w/h=0.832 ≈ 61.0/71.5=0.853，长轴为纵向",
        conf="B", part="背心衣长 / 背心摆宽",
        note="背心无袖，寬只能是身宽（摆宽/胸宽），不是通袖长"),
    "0011260000": dict(
        len_sem="衣长（纵向，后领中至下摆）", width_sem="通袖长（横向，两袖端平量）", height_sem="厚度未量",
        axis_ev="平铺照比例反推：图测 w/h=1.050 ≈ 122.8/111.5=1.101，横向为袖端跨度",
        conf="B", part="上衣衣长 / 通袖长",
        note="122.8 是通袖长而非摆宽：图中下摆横向量约 585/899 画面宽，折算摆宽粗估 ≈80（C，仅量级）"),
    "0061250000": dict(
        len_sem="衣长（纵向，前襟中线至下摆）", width_sem="通袖长（横向，两袖端含反折袖口）", height_sem="厚度未量",
        axis_ev="平铺照 Direction 一致（横向含袖口织带），但拍摄带俯角，比例不严格：图测 w/h=1.000 vs 107/87=1.230",
        conf="C", part="上衣衣长 / 通袖长",
        note="该件前短后长（简述原文），衣长取前片或后片未说明；107 不是摆宽（图中下摆横向量约 455/575，折算摆宽粗估 ≈85，C）"),
}

# ---------------- ctccc-objects.csv ----------------
obj_fields = ["obj_no", "name", "type_path", "type_leaf", "ethnic", "geo_raw", "geo_level",
              "era", "material", "technique", "len_cm", "width_cm", "height_cm",
              "style_note", "motif", "desc_flag", "desc_full", "img_n", "page_url", "grade", "note"]
with open(os.path.join(HERE, "ctccc-objects.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=obj_fields)
    w.writeheader()
    for r in rows:
        st = style_of(r["desc"])
        w.writerow({
            "obj_no": r["no"], "name": r["name"], "type_path": r["type"], "type_leaf": leaf(r["type"]),
            "ethnic": r["ethnic"], "geo_raw": r["geo"], "geo_level": geo_level(r["geo"]),
            "era": "未刊", "material": "未刊", "technique": "未刊",
            "len_cm": r["len"], "width_cm": r["width"], "height_cm": r["height"],
            "style_note": st, "motif": motif_of(r["name"], r["desc"]),
            "desc_flag": "有简述" if r["desc"] else "无简述（仅名称+尺寸）",
            "desc_full": (r["desc"] or "").replace("\n", " "),
            "img_n": len(r["imgs"]), "page_url": BASE.format(r["no"]),
            "grade": "A", "note": "",
        })

# ---------------- dims.csv ----------------
dims_fields = ["obj_no", "name", "type_leaf", "len_cm", "width_cm", "height_cm",
               "len_semantics", "width_semantics", "height_semantics", "axis_evidence",
               "method_stated", "axis_confidence", "part_map", "grade", "zero_field_note", "note"]
GARMENT = {"上衣", "背心", "圍腰", "圍裙", "鞋", "帽", "頭巾", "腰飾", "袖套"}


def ZERO_NOTE(r):
    z = [lab for k, lab in (("len", "長"), ("width", "寬"), ("height", "高")) if float(r[k] or 0) == 0.0]
    return ("0.0 记为「未量／不适用」，不是零尺寸：" + "、".join(z)) if z else ""
with open(os.path.join(HERE, "dims.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=dims_fields)
    w.writeheader()
    for r in rows:
        lf = leaf(r["type"])
        if lf not in GARMENT:
            continue
        ax = AXIS.get(r["no"])
        if ax:
            w.writerow({
                "obj_no": r["no"], "name": r["name"], "type_leaf": lf,
                "len_cm": r["len"], "width_cm": r["width"], "height_cm": r["height"],
                "len_semantics": ax["len_sem"], "width_semantics": ax["width_sem"],
                "height_semantics": ax["height_sem"], "axis_evidence": ax["axis_ev"],
                "method_stated": "unknown（馆卡只列『長／寬／高（單位：公分）』，无量法说明、无测量人、无日期）",
                "axis_confidence": ax["conf"], "part_map": ax["part"], "grade": "A（数值）/ " + ax["conf"] + "（语义）",
                "zero_field_note": ZERO_NOTE(r), "note": ax["note"],
            })
        else:
            w.writerow({
                "obj_no": r["no"], "name": r["name"], "type_leaf": lf,
                "len_cm": r["len"], "width_cm": r["width"], "height_cm": r["height"],
                "len_semantics": "unknown", "width_semantics": "unknown", "height_semantics": "unknown",
                "axis_evidence": "未逐张看平铺照，不推定轴向",
                "method_stated": "unknown", "axis_confidence": "unknown", "part_map": "unknown",
                "grade": "A（数值）", "zero_field_note": ZERO_NOTE(r), "note": "数值可用，语义不可用：不得据此认作衣长／通袖长／摆宽",
            })

# ---------------- vs-diannan.csv ----------------
dn_fields = ["part_diannan", "diannan_value", "diannan_family", "ctccc_hits", "ctccc_best_candidate",
             "ctccc_value", "ctccc_style", "comparability", "verdict", "note"]
DN = [
    ["新娘上衣（衣长/袖）", "无绝对数值；只给『比衬衣短 15』『袖口宽 24』", "FAM-DN / FAM-DN-R", "0", "—", "—", "—",
     "不可比", "无同类件", "全库 209 件白族藏品地理只到州；描述层 0 处出现甸南／剑川／鹤庆"],
    ["新娘围腰（长 72／上口 72／下口 96／镶边 14 或 16）", "长 72、上口 72、下口 96", "FAM-DN（四文本同一祖本）", "0", "—", "—", "—",
     "不可比", "无同类件", "CTCCC 围腰共 7 件，全部为周城型／沙坪型／白族型；无一件著录仙鹤庆或甸南"],
    ["盘盘帽（帽 2 层／60 褶）", "层数 2、褶 60（不给尺寸）", "FAM-DN / FAM-DN-T20", "0", "50 件帽均为附銀童帽／虎頭帽", "長 43.3—63.0、高 12.6—22.1", "未标（名称无型名）",
     "不可比", "无同类件", "CTCCC 帽类 50 件全为童帽（絮银帽饰），无成年妇女头帕／盘帽；甸南盘盘帽在 CTCCC 无对应"],
    ["船形鞋（三层牛皮／船形，无通长）", "仅形制描述，无通长", "FAM-DN", "5", "0011011000 翹頭平繡花草紋鞋", "25.6×10.0×9.0", "沙坪型",
     "只可作量级", "不可互证同一件", "CTCCC 鞋 5 件通长 22.0—25.6，均为翘头绣鞋（沙坪型／大理型），形制与甸南船形鞋不同类，只能作『鞋通长量级 22—26』的参考"],
    ["袖套 22×25（花边 11 道）", "22×25", "FAM-DN", "0（白族 0）", "0044971000 彩布鑲緄衣袖套（苗族，从江）", "24.2×19.7", "贵州苗族",
     "不可比", "无同类件", "CTCCC 全库『袖套』仅 3 件，均为苗族（黎平／从江／未注），非白族；不可用于甸南"],
    ["三须银饰（12 条×40 cm）", "12 条、每条约 40 cm", "FAM-DN（四文本同族）", "4 件胸飾", "0011190000 針線筒胸飾 等", "41.0×2.1", "沙坪型",
     "不可比", "无同类件", "CTCCC 胸饰 4 件为针线筒／银链小件，无三须；不构成第二源"],
    ["裤长／束口", "束口位置 8—10 / 10 cm，无裤长", "FAM-DN", "0", "—", "—", "—", "不可比", "无同类件", "CTCCC 白族藏品无裤类"],
    ["层数（整套约 10 层）", "帽 2／帽花 4／鞋底 3／上衣 3 部分", "FAM-DN / FAM-DN-T20", "0", "—", "—", "—", "不可比", "无同类件",
     "CTCCC 馆卡不记层数，无『技法』字段内容（209 件全空），层数不可由本库取得"],
]
with open(os.path.join(HERE, "vs-diannan.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(dn_fields)
    w.writerows(DN)

# ---------------- new-independent.csv ----------------
ni_fields = ["cid", "part", "scope", "families_before", "n_before", "tier_before",
             "ctccc_contribution", "new_independent_sources", "n_after", "tier_after", "change", "note"]
NI = [
    ["IC08", "围腰长宽", "大理·周城型", "FAM-YN-MUSEUM / FAM-CTCCC / FAM-DIANJINXIU", "3", "2＋",
     "已计入（非新增）：本轮核实 0011270000 = 97.8×68.3，数字与卡片逐字相符", "0", "3", "2＋", "不变",
     "数值不变，但量法 unknown：97.8 经平铺照反推为『幅宽（横向）』、68.3 为『垂高』；上游『围腰长 97.8／宽 68.3』的读法与照片方向相反。区间仍只能作量级（46—98 cm）"],
    ["IC22", "上衣衣长/摆宽", "大理·周城型", "FAM-CTCCC / FAM-YN-MUSEUM", "2", "2＋",
     "已计入（非新增）：本轮核实三件数字（87.0×107.0／71.5×61.0／111.5×122.8）", "0", "2", "2＋（仅衣长）", "口径收窄",
     "『摆宽』一栏不成立：CTCCC 只给長／寬，无摆宽字段；平铺照显示有袖者的寬是通袖长（122.8、107），无袖背心的寬是身宽（61）。摆宽仅剩省博 55 与沙坪 61 两侧，且均非本库所得"],
    ["IC06", "围腰长宽", "鹤庆·甸南 新娘围腰", "FAM-DN（四文本同一祖本）", "1", "1",
     "0：全库无甸南件", "0", "1", "1", "不变", "甸南未获第二独立源；判据②在甸南仍只有一条腿"],
    ["IC11", "袖长", "鹤庆·甸南", "FAM-DN", "1", "0", "0：无甸南件；白族袖套 0 件", "0", "1", "0", "不变", "袖套仅 3 件苗族，不可援引"],
    ["IC20", "鞋通长", "大理·沙坪", "FAM-S11", "1", "1", "5 件白族鞋（22.0—25.6），型名沙坪/大理型，与沙坪卡不同批", "0", "1", "1", "不变",
     "CTCCC 5 件鞋可作为『白族翘头绣鞋通长 22—26』的同库旁证，但同一机构内不同件，不能升 2＋"],
    ["IC24", "袖套", "鹤庆·甸南", "FAM-DN（同族三版）", "1", "1", "0：白族袖套 0 件", "0", "1", "1", "不变", "不可援引苗族袖套"],
    ["IC05", "头帕宽", "大理州（标准化著录）", "FAM-S25（《滇之锦绣》）", "1", "1", "0：CTCCC 无白族头帕尺寸条文，只有 6 件头帕实物（49.0—57.4×31.4—38.0）", "0", "1", "1", "不变",
     "6 件头帕为实物尺寸，不是《滇之锦绣》那条『20×50 约为』，不能互校；且同库同批不构成新源"],
    ["—", "新增独立源合计", "全库", "—", "0", "—", "0 个", "0", "0", "—", "无",
     "CTCCC 不是新源：v0.2 判据表已以 FAM-CTCCC 计入（S-OBJ-ZC-04）。本轮把它的边界量清楚了（无年代／无材质／无量法／无村籍），不是新增一条腿，而是给已有那条腿标了刻度"],
]
with open(os.path.join(HERE, "new-independent.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(ni_fields)
    w.writerows(NI)

print("wrote ctccc-objects.csv / dims.csv / vs-diannan.csv / new-independent.csv")
print("objects:", len(rows))
