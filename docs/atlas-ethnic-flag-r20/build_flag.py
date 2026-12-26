#!/usr/bin/env python3
"""R20 族属打标回写 —— 一遍跑完所有表。

上游只读：
  ../atlas-texts-r8/docs/atlas-collection-r20-ethnic-audit/{ethnic-audit,questionable}.csv + images/
  ../atlas-texts-r8/docs/atlas-collection-r20-smvk/objects.csv
  ../docs/atlas-index-v5-coverage/{records-v5,coverage-v5}.csv

本脚本不写任何上游文件；覆盖矩阵、records-v5 一字不改，只在 side-table 里打标。
"""
import csv
import hashlib
import json
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))          # repo root (atlas-index-r2)
UP = os.path.join(ROOT, "..", "atlas-texts-r8", "docs", "atlas-collection-r20-ethnic-audit")
LANE_SMVK = os.path.join(ROOT, "..", "atlas-texts-r8", "docs", "atlas-collection-r20-smvk")
V5 = os.path.join(ROOT, "docs", "atlas-index-v5-coverage")

PREF_COUNTIES = ["大理市", "大理州（县级未落）", "鹤庆县", "剑川县", "洱源县", "宾川县",
                 "云龙县", "弥渡县", "巍山县", "祥云县", "漾濞县", "永平县", "兰坪县"]


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow([r.get(h, "") for h in header])


# ---------------------------------------------------------------- load
audit = read(os.path.join(UP, "ethnic-audit.csv"))
questionable = read(os.path.join(UP, "questionable.csv"))
audit_by_id = {r["audit_id"]: r for r in audit}
frames = [r for r in audit if r["image_file"]]
objects_no_image = [r for r in audit if not r["image_file"]]
smvk_lane = {r["collection_no"]: r for r in read(os.path.join(LANE_SMVK, "objects.csv"))}
records = read(os.path.join(V5, "records-v5.csv"))
rec_by_id = {r["record_id"]: r for r in records}
rec_by_sha = defaultdict(list)
for r in records:
    if r["sha256"]:
        rec_by_sha[r["sha256"]].append(r)
cov_cells = {}
for r in read(os.path.join(V5, "coverage-v5.csv")):
    cov_cells[(r["location_key"], r["occasion"], r["age_band"], r["angle"])] = r

sha_img = {}
for fn in sorted(os.listdir(os.path.join(UP, "images"))):
    if fn.lower().endswith((".jpg", ".jpeg", ".png")):
        with open(os.path.join(UP, "images", fn), "rb") as f:
            sha_img[fn] = hashlib.sha256(f.read()).hexdigest()

# ------------------------------------------------------- 帧 → 账面行
frame_rows = {}          # collection_no -> [record dict]
frame_dsc = {}           # collection_no -> dna note
for fr in frames:
    no = fr["collection_no"]
    cand = []
    if no in smvk_lane:
        rid = "r20-smvk:" + smvk_lane[no]["object_id"]
        if rid in rec_by_id:
            cand.append(rec_by_id[rid])
    cand += rec_by_sha.get(sha_img.get(fr["image_file"], ""), [])
    seen, uniq = set(), []
    for r in cand:
        if r["record_id"] in seen:
            continue
        seen.add(r["record_id"])
        uniq.append(r)
    frame_rows[no] = uniq
    frame_dsc[no] = {
        "matched": len(uniq),
        "counted": sum(1 for r in uniq if r["counted"] == "1"),
    }

# ------------------------------------------------------------ 标记表
FLAG_HDR = ["image_id", "collection_no", "audit_id", "object_name_zh", "dress_class",
            "verdict", "evidence_grade", "basis_rule",
            "quote_ethnic_card_original_sv", "quote_place_card_original",
            "quote_form_vs_bai", "quote_verdict_basis",
            "ledger_record_ids", "ledger_counted_rows", "ledger_counted_now",
            "ledger_county", "ledger_cell_keys", "action_on_ledger", "reason_short"]

ACTION = {
    "可判非白族": "撤下计入（ethnic_flag=non_bai，行不删）",
    "两属皆像": "保留计入（ethnic_flag=ambiguous；不得单独作白族证据）",
    "无法判": "保留计入（ethnic_flag=unknown；不得单独作白族证据）",
}


def flag_rows(verdict):
    out = []
    for fr in frames:
        if fr["verdict"] != verdict:
            continue
        no = fr["collection_no"]
        rs = frame_rows[no]
        out.append({
            "image_id": fr["image_file"].rsplit(".", 1)[0],
            "collection_no": no,
            "audit_id": fr["audit_id"],
            "object_name_zh": fr["object_name_zh"],
            "dress_class": fr["dress_class"],
            "verdict": fr["verdict"],
            "evidence_grade": fr["evidence_grade"],
            "basis_rule": fr["verdict_basis"],
            "quote_ethnic_card_original_sv": fr["ethnic_card_original_sv"],
            "quote_place_card_original": fr["place_card_original"],
            "quote_form_vs_bai": fr["c3_form_vs_bai"],
            "quote_verdict_basis": fr["verdict_basis"],
            "ledger_record_ids": ";".join(r["record_id"] for r in rs),
            "ledger_counted_rows": ";".join(r["record_id"] for r in rs if r["counted"] == "1"),
            "ledger_counted_now": frame_dsc[no]["counted"],
            "ledger_county": ";".join(sorted({r["county"] for r in rs})),
            "ledger_cell_keys": ";".join(sorted({"%s ‖ %s ‖ %s ‖ %s" % (r["location_key"], r["occasion"],
                                                                  r["age_band"], r["angle"]) for r in rs})),
            "action_on_ledger": ACTION[verdict],
            "reason_short": fr["verdict_basis"] + ("；" + fr["note"] if fr["note"] else ""),
        })
    return out


flag_non_bai = flag_rows("可判非白族")
flag_ambiguous = flag_rows("两属皆像")
flag_unknown = flag_rows("无法判")
write_csv(os.path.join(HERE, "flag-non-bai.csv"), FLAG_HDR, flag_non_bai)
write_csv(os.path.join(HERE, "flag-ambiguous.csv"), FLAG_HDR, flag_ambiguous)
write_csv(os.path.join(HERE, "flag-unknown.csv"), FLAG_HDR, flag_unknown)

# ------------------------------------------- 无影像的 28 件（不占账，另表留档）
OBJ_HDR = ["audit_id", "collection_no", "object_name_zh", "dress_class", "verdict",
           "evidence_grade", "quote_ethnic_card_original_sv", "quote_place_card_original",
           "quote_form_vs_bai", "ledger_record_ids", "ledger_counted_now", "action_on_ledger"]
obj_rows = []
for o in objects_no_image:
    no = o["collection_no"]
    rs = frame_rows.get(no, [])
    obj_rows.append({
        "audit_id": o["audit_id"], "collection_no": no, "object_name_zh": o["object_name_zh"],
        "dress_class": o["dress_class"], "verdict": o["verdict"], "evidence_grade": o["evidence_grade"],
        "quote_ethnic_card_original_sv": o["ethnic_card_original_sv"],
        "quote_place_card_original": o["place_card_original"],
        "quote_form_vs_bai": o["c3_form_vs_bai"],
        "ledger_record_ids": ";".join(r["record_id"] for r in rs),
        "ledger_counted_now": sum(1 for r in rs if r["counted"] == "1"),
        "action_on_ledger": "无 ≥400px 影像，账面无行，本轮不占账",
    })
write_csv(os.path.join(HERE, "flag-objects-unbooked.csv"), OBJ_HDR, obj_rows)

# --------------------------------------------------- 账面打标回写 side-table
WB_HDR = ["ledger_record_id", "lane", "round", "county", "fallback_level", "placement_rule",
          "cell_key", "grade", "counted_now", "image_id", "audit_id", "ethnic_flag",
          "flag_verdict", "evidence_grade", "flag_basis", "flag_source", "counted_after", "action"]

FRAME_NO = {}
for fr in frames:
    FRAME_NO[fr["collection_no"]] = fr
sha_to_no = {sha_img[fr["image_file"]]: fr["collection_no"] for fr in frames}
smvk_rid_to_no = {}
for no, o in smvk_lane.items():
    smvk_rid_to_no["r20-smvk:" + o["object_id"]] = no

wb_rows = []
for rid, rec in rec_by_id.items():
    no = None
    if rid in smvk_rid_to_no:
        no = smvk_rid_to_no[rid]
    elif rec["sha256"] in sha_to_no:
        no = sha_to_no[rec["sha256"]]
    if not no or no not in FRAME_NO:
        continue
    fr = FRAME_NO[no]
    counted_after = "0" if (rec["counted"] == "1" and fr["verdict"] == "可判非白族") else rec["counted"]
    wb_rows.append({
        "ledger_record_id": rid, "lane": rec["lane"], "round": rec["round"], "county": rec["county"],
        "fallback_level": rec["fallback_level"], "placement_rule": rec["placement_rule"],
        "cell_key": "%s ‖ %s ‖ %s ‖ %s" % (rec["location_key"], rec["occasion"], rec["age_band"], rec["angle"]),
        "grade": rec["grade"], "counted_now": rec["counted"], "image_id": fr["image_file"].rsplit(".", 1)[0],
        "audit_id": fr["audit_id"],
        "ethnic_flag": {"可判非白族": "non_bai", "两属皆像": "ambiguous", "无法判": "unknown"}[fr["verdict"]],
        "flag_verdict": fr["verdict"], "evidence_grade": fr["evidence_grade"],
        "flag_basis": fr["verdict_basis"],
        "flag_source": "docs/atlas-ethnic-flag-r20/ %s" % fr["image_file"],
        "counted_after": counted_after,
        "action": ("撤下计入" if counted_after != rec["counted"] else
                   ("保留计入+打标" if rec["counted"] == "1" else "原本未计入，仅打标")),
    })
wb_rows.sort(key=lambda r: (r["lane"], r["ledger_record_id"]))
write_csv(os.path.join(HERE, "ledger-flag-writeback.csv"), WB_HDR, wb_rows)

# --------------------------------------------------------------- 真实账
counted = [r for r in records if r["counted"] == "1"]
before = {
    "records_total": len(records),
    "counted": len(counted),
    "museum_object": sum(1 for r in counted if r["kind"] == "museum-object"),
}
before["usable"] = before["counted"] - before["museum_object"]
before["in_pref"] = sum(1 for r in counted if r["county"] in PREF_COUNTIES)
before["in_pref_mo"] = sum(1 for r in counted if r["county"] in PREF_COUNTIES and r["kind"] == "museum-object")
before["in_pref_usable"] = before["in_pref"] - before["in_pref_mo"]

removed = [r for r in wb_rows if r["counted_now"] == "1" and r["counted_after"] == "0"]
after = {
    "counted": before["counted"] - len(removed),
    "museum_object": before["museum_object"] - sum(1 for r in removed if rec_by_id[r["ledger_record_id"]]["kind"] == "museum-object"),
}
after["usable"] = after["counted"] - after["museum_object"]
after["in_pref"] = before["in_pref"]
after["in_pref_mo"] = before["in_pref_mo"] - sum(1 for r in removed if rec_by_id[r["ledger_record_id"]]["county"] in PREF_COUNTIES)
after["in_pref_usable"] = after["in_pref"] - after["in_pref_mo"]

# 按县
cty_before = Counter(r["county"] for r in counted)
cty_after = Counter(r["county"] for r in counted)
for r in removed:
    cty_after[rec_by_id[r["ledger_record_id"]]["county"]] -= 1
cty_table = []
for c, n in cty_before.most_common():
    d = cty_after[c] - n
    cty_table.append({"county": c, "before": n, "after": cty_after[c], "delta": d,
                      "mo_before": sum(1 for r in counted if r["county"] == c and r["kind"] == "museum-object")})

# 矩阵格变化
cell_delta = defaultdict(lambda: {"removed": 0, "removed_b": 0, "removed_c": 0})
for r in removed:
    rec = rec_by_id[r["ledger_record_id"]]
    k = (rec["location_key"], rec["occasion"], rec["age_band"], rec["angle"])
    cell_delta[k]["removed"] += 1
    if rec["grade"] == "B":
        cell_delta[k]["removed_b"] += 1
    elif rec["grade"] == "C":
        cell_delta[k]["removed_c"] += 1
cell_rows = []
for k, d in cell_delta.items():
    cell = cov_cells.get(k)
    if not cell:
        cell_rows.append({"cell": " ‖ ".join(k), "in_matrix": "no", "net_before": "", "net_after": "",
                          "state_before": "unattributed（不入矩阵）", "state_after": "同上", "zeroed": "no",
                          "removed": d["removed"]})
        continue
    nb = int(cell["net_new_count"])
    na = nb - d["removed"]
    cell_rows.append({
        "cell": " ‖ ".join(k), "in_matrix": "yes", "net_before": nb, "net_after": na,
        "grade_b_before": int(cell["grade_B"]), "grade_b_after": int(cell["grade_B"]) - d["removed_b"],
        "state_before": cell["cell_state"], "state_after": "zero" if na == 0 else cell["cell_state"],
        "zeroed": "yes" if na == 0 else "no", "removed": d["removed"]})
zeroed = sum(1 for c in cell_rows if c["zeroed"] == "yes")

frame_stat = {
    "frames": len(frames),
    "with_row": sum(1 for n, v in frame_dsc.items() if v["matched"]),
    "counted_frames": sum(1 for n, v in frame_dsc.items() if v["counted"]),
    "counted_rows": sum(v["counted"] for v in frame_dsc.values()),
    "no_row": sum(1 for n, v in frame_dsc.items() if not v["matched"]),
    "row_but_uncounted": sum(1 for n, v in frame_dsc.items() if v["matched"] and not v["counted"]),
}

# ------------------------------------------------------------ 反向风险表
REV_HDR = ["image_id", "audit_id", "object_name_zh", "current_verdict", "counted_now",
           "reverse_risk", "counter_type", "counter_quote", "counter_source", "argument", "recommendation"]

rev = [
    {"image_id": "1935.50.3843", "audit_id": "EA66", "object_name_zh": "银镯", "current_verdict": "可判非白族",
     "reverse_risk": "高", "counter_type": "形制",
     "counter_quote": "像：透雕+錾花的空心镯在鹤庆银匠谱系内也有；不像：白族镯以扭丝、素面、活口为多，透雕缠枝者近彝语支",
     "counter_source": "ethnic-audit.csv EA66 c3_form_vs_bai（上游原文）",
     "argument": "形制栏自己写了「像」一条：鹤庆银匠谱系内亦有透雕錾花空心镯。此件判非白族全靠卡注 Hsi-o Lo-lo 一条，形制不能独立支撑。",
     "recommendation": "保留打标，但同时记「形制半像」；若日后查到 Hsi-o Lo-lo 组村籍在滇西，需重判"},
    {"image_id": "1935.50.3844", "audit_id": "EA67", "object_name_zh": "银镯", "current_verdict": "可判非白族",
     "reverse_risk": "高", "counter_type": "形制+铭文",
     "counter_quote": "像：镂空镯白、彝皆有；不像：无扭丝、无活口。note: 铭文未识读",
     "counter_source": "ethnic-audit.csv EA67 c3_form_vs_bai / note（上游原文）",
     "argument": "上游自己记「镂空镯白、彝皆有」，且铭文未识读。若铭文为汉字姓氏或鹤庆银匠款，族属会翻。",
     "recommendation": "列为待识读；识读前按非白族打标、可用性按「未定」处理"},
    {"image_id": "1935.50.3731", "audit_id": "EA15", "object_name_zh": "耳坠", "current_verdict": "可判非白族",
     "reverse_risk": "高", "counter_type": "形制+地理",
     "counter_quote": "像：银圈+花丝球为滇西银匠通用做法（鹤庆银器亦然）；不像：白族耳坠多为灯笼形/银泡坠，非大圈。note: 器形跨族通用，村名为唯一定案依据",
     "counter_source": "ethnic-audit.csv EA15（上游原文）",
     "argument": "定案唯一依据是村名 Da-ming-an。器形本身跨族通用；若大明庵 1933 年有白族住户（元江确有白族），此件与同村其余 8 件要一起重判。",
     "recommendation": "保留打标；补村籍后整簇复核（3714–3734 中村名标 9 件）"},
    {"image_id": "1935.50.3757", "audit_id": "EA36", "object_name_zh": "头帕", "current_verdict": "可判非白族",
     "reverse_risk": "中", "counter_type": "工艺",
     "counter_quote": "像：防染成纹与白族扎染同法（周城扎染）；不像：白族扎染多蓝白大花，此件纹样细密、幅式不同。note: 工艺同法不等于族属",
     "counter_source": "ethnic-audit.csv EA36（上游原文）",
     "argument": "扎染是白族最强工艺标识之一，此件工艺同法。判非白族靠卡注 Tai Kaw；纹样细密确与周城蓝白大花不同。",
     "recommendation": "保留打标；形制理由记「工艺像、纹样不像」，不得单引此件作「白族不用扎染」的论据"},
    {"image_id": "1935.50.3721", "audit_id": "EA07", "object_name_zh": "少女帽", "current_verdict": "可判非白族",
     "reverse_risk": "中", "counter_type": "形制",
     "counter_quote": "像：有彩绣、银铃、滚边，这些部件白族少女帽也用；不像：开顶环状+尖尾的骨架，白族为包头式或鱼尾/虎头帽；垂爪护符在彝、苗、白诸族共见",
     "counter_source": "ethnic-audit.csv EA07（上游原文）",
     "argument": "彩绣+银铃+滚边三项都是白族少女帽部件；判非白族落在骨架上（开顶环状+尖尾）。骨架差异是可靠判据，但共用部件三比一，属高风险打标。",
     "recommendation": "保留打标；若后续做「白族少女帽部件表」，此件只能进参照列，不可进排除列"},
    {"image_id": "1935.50.3763", "audit_id": "EA42", "object_name_zh": "女裤", "current_verdict": "可判非白族",
     "reverse_risk": "中", "counter_type": "形制",
     "counter_quote": "不像：宽腿裤+裤脚镶边为傣/彝常见，白族女裤无此镶法",
     "counter_source": "ethnic-audit.csv EA42（上游原文）",
     "argument": "白族女裤并非全无镶边（鹤庆、剑川部分老年装裤脚有细镶）；该判据属「倾向」而非「排除」。定案仍靠卡注 Tai la／元江。",
     "recommendation": "保留打标；判据降级为「倾向不像」，不与 3718 同列作形制铁证"},
    {"image_id": "1935.50.3756", "audit_id": "EA35", "object_name_zh": "裙", "current_verdict": "可判非白族",
     "reverse_risk": "中", "counter_type": "形制",
     "counter_quote": "不像：白族女装以裤+围腰为主，裙装非其常服；多层缎带+菱格绣带的摆饰近彝/傣裙制",
     "counter_source": "ethnic-audit.csv EA35（上游原文）",
     "argument": "「裙非白族常服」对大理坝区成立，但兰坪、云龙山区白族有裙装记录；以坝区常态推全族，属以偏概全。",
     "recommendation": "保留打标；在形制表里注明「坝区口径」，不得用于否定山区白族裙装"},
    {"image_id": "1935.50.3734", "audit_id": "EA18", "object_name_zh": "额带", "current_verdict": "两属皆像",
     "reverse_risk": "中", "counter_type": "形制+地理",
     "counter_quote": "像：窄带箍额+正面密排银泡钉，与大理海东白族「窄帽帮箍额、排银尖齿与银泡钉」高度同法；不像：无尖齿、为独立额带",
     "counter_source": "ethnic-audit.csv EA18（上游原文）",
     "argument": "这是全批部件级最接近白族的一件，且已在计入。反向风险不是「判错」，而是被下一次采集当成白族证据直接引用。",
     "recommendation": "保留计入但锁死：引用时必须同时写「村名指向元江大明庵」"},
    {"image_id": "1935.50.3753", "audit_id": "EA33", "object_name_zh": "围腰", "current_verdict": "两属皆像",
     "reverse_risk": "中", "counter_type": "形制",
     "counter_quote": "像：上窄下宽深蓝围腰+下缘绣带，与白族围腰（鹤庆甸南扇形围腰）外形同法；不像：双面异工、色带为缎条贴缝",
     "counter_source": "ethnic-audit.csv EA33（上游原文）",
     "argument": "外形同法、工艺不同法。傣卡（Tai Kaw）与白族围腰在滇中确有共用外形，误引风险高于误判风险。",
     "recommendation": "保留计入但锁死：引用时必须同时写卡注 Tai Kaw"},
    {"image_id": "1935.50.3718", "audit_id": "EA04", "object_name_zh": "围腰", "current_verdict": "两属皆像",
     "reverse_risk": "低", "counter_type": "采集人自注",
     "counter_quote": "卡上自注「此类亦为汉人所戴」——该型在滇中为跨族共用；形制不能单独定族",
     "counter_source": "ethnic-audit.csv EA04 note；questionable.csv EA04",
     "argument": "采集人自己写明跨族共用，等于否掉了「形制定族」这条路。反过来也不能因此判白族。",
     "recommendation": "保留计入；任何引用必须带「采集人自注汉人也戴」一句"},
    {"image_id": "1935.50.3847", "audit_id": "EA70", "object_name_zh": "银镯", "current_verdict": "无法判",
     "reverse_risk": "低", "counter_type": "缺失",
     "counter_quote": "无：卡明言无来源信息。不像：无白族典型扭丝/活口结构，且同类「双手镯」在汉、彝均有",
     "counter_source": "ethnic-audit.csv EA70（上游原文）",
     "argument": "卡上无族名无村名，形制跨族通用——它既不能判非白族，也不能判白族，属纯未知。",
     "recommendation": "保留计入但标 unknown；不得计入「白族可用」的任何统计口径"},
    {"image_id": "（元江全县）", "audit_id": "—", "object_name_zh": "—", "current_verdict": "—", "counted_now": "—",
     "reverse_risk": "低（反证成立）", "counter_type": "地理/人口",
     "counter_quote": "全县共有哈尼族、彝族、傣族、白族、拉祜族、苗族等33个少数民族；哈尼族93837人，占44.61%，彝族45781人，占21.76%，傣族25546人，占12.14%",
     "counter_source": "元江县人民政府《元江县情概况》2026-04-23；《元江县第七次全国人口普查主要数据公报》2021-07-20",
     "argument": "元江确有白族（县情把白族列入民族名单），但历次公报的民族构成只单列哈尼、彝、傣三族，白族人口未到单列门槛；大明庵、元江坝在县城周边坝区，是哈尼/傣/彝分布带。因此「元江有白族散居」不足以把整批 70 件改判白族，只够把村名标 9 件挂起待村籍。",
     "recommendation": "不改判；把「元江白族散居」写成待核线索，不能写成归属依据"},
    {"image_id": "（全批 70 件）", "audit_id": "—", "object_name_zh": "—", "current_verdict": "—", "counted_now": "—",
     "reverse_risk": "低（反证成立）", "counter_type": "族称",
     "counter_quote": "70 件卡注族名共 6 类：Hsi-o Lo-lo、Tai la、Tai Kaw、Muong/annamitisk、Da-ming-an、无来源；全批 0 件出现 Min-chia／民家／Bai",
     "counter_source": "ethnic-audit.csv 全 70 行；handover.md 第 2 节",
     "argument": "若采集人把白族材料误记为彝语支，通常会留下「民家/Min-chia」这个他称；全批一次都没出现。缺这个标记比出现这个标记更有说服力。",
     "recommendation": "不改判；反向风险集中在首饰与银器（形制理由弱），不在服饰主体"},
]
write_csv(os.path.join(HERE, "reverse-check.csv"), REV_HDR, rev)

# ------------------------------------------------------------ 风险批次表
RISK_HDR = ["risk_id", "batch", "path_or_lane", "institution_or_source", "rows", "counted_now",
            "label_basis", "risk_type", "risk_level", "risk_note", "need_review", "suggested_action"]


def lane_stat(lane):
    rs = [r for r in records if r["lane"] == lane]
    return rs, len(rs), sum(1 for r in rs if r["counted"] == "1")


sm_rows, sm_n, sm_c = lane_stat("r20-smvk")
sm_les = [r for r in records if r["lane"] == "r20-smvk" and r["record_id"].split(":")[1] in
          {"SM01", "SM02", "SM03", "SM04", "SM05", "SM06", "SM07", "SM08", "SM09", "SM10", "SM11", "SM12", "SM13", "SM14"}]
mb_rows = [r for r in records if r["lane"] == "r20-smvk" and r["record_id"].split(":")[1] in
           {"SM15", "SM16", "SM17", "SM18", "SM19", "SM20", "SM21", "SM22", "SM23"}]
les26 = [r for r in records if "Lessing" in r["kind"]]
tk33 = [r for r in records if "待核" in r["kind"]]
tex_rows, tex_n, tex_c = lane_stat("r20-textile-objects")
guizhou, gz_n, gz_c = lane_stat("r20-guizhou-bai")
sangzhi, sz_n, sz_c = lane_stat("r20-sangzhi-bai")
lanping, lp_n, lp_c = lane_stat("r20-lanping-nujiang")
mo_un = [r for r in records if r["kind"] == "museum-object" and r["county"] in ("未注", "大理州（县级未落）")]

risk = [
    {"risk_id": "RB01", "batch": "SMVK-EM · Lessing 1933 云南/印支批次 1935.50.3714–3847（衣饰）",
     "path_or_lane": "atlas-texts-r8/docs/atlas-collection-r20-ethnic-audit → 账面 r20-smvk / v4-base overseas-r9",
     "institution_or_source": "Statens museer för världskultur（SMVK-EM）公开藏品库",
     "rows": len(sm_les), "counted_now": sum(1 for r in sm_les if r["counted"] == "1"),
     "label_basis": "现代记录族属字段为空；族名只见于采集人手写目录卡（Hsi-o Lo-lo／Tai la／Tai Kaw／Da-ming-an）",
     "risk_type": "海外馆「云南」泛标 + 旧称当族名", "risk_level": "高",
     "risk_note": "本轮对象。42 帧中 13 帧已计入；卡注族名 0 件白族，地名在元江不在大理。",
     "need_review": "已完成（本轮打标）", "suggested_action": "按 ledger-flag-writeback.csv 撤下 9 行；余 4 行保留打标"},
    {"risk_id": "RB02", "batch": "SMVK-EM · 1986.16.0001–0011（苗族 9 件中已计入 5 件）",
     "path_or_lane": "r20-smvk（SM15–SM23）",
     "institution_or_source": "SMVK-EM 公开藏品库",
     "rows": len(mb_rows), "counted_now": sum(1 for r in mb_rows if r["counted"] == "1"),
     "label_basis": "馆方族属字段明写 Miao（苗族）",
     "risk_type": "明确他族却计入白族总账", "risk_level": "高",
     "risk_note": "族属已明写苗族，账面仍计为白族可用（kind 统一记 museum-object，族属信息在 lane 表里，账面看不见）。这不是打标能解决的，是口径漏洞。",
     "need_review": "必须复核", "suggested_action": "把这 5 行 kind 改记「苗族（非白族）」，或从白族可用口径剔除"},
    {"risk_id": "RB03", "batch": "SMVK 旧序列 R9-S-*（Lessing 云南序列，族属未标）",
     "path_or_lane": "v4-base / overseas-r9",
     "institution_or_source": "SMVK-EM 公开藏品库",
     "rows": len(les26), "counted_now": sum(1 for r in les26 if r["counted"] == "1"),
     "label_basis": "kind 已固定写「族属未标（Lessing 云南序列）」",
     "risk_type": "海外馆「云南」泛标", "risk_level": "中",
     "risk_note": "全部 grade D、counted=0，未污染计数；但一旦有人按「海外云南」批处理，会一次性进账 26 行。",
     "need_review": "建议复核（低成本）", "suggested_action": "保持 counted=0；如需入账，先按本规则跑一轮族属打标"},
    {"risk_id": "RB04", "batch": "云南民族博物馆（昆明）著录 32 件 + Wikimedia 1 件（馆藏标签待核）",
     "path_or_lane": "v4-base / overseas-r9",
     "institution_or_source": "云南民族博物馆公开著录",
     "rows": len(tk33), "counted_now": sum(1 for r in tk33 if r["counted"] == "1"),
     "label_basis": "国内馆「民族」泛标：著录只写「民族服饰」，不写族名",
     "risk_type": "国内馆「民族」泛标", "risk_level": "高",
     "risk_note": "kind 已自认「待核」，却有 2 行已计入（counted=1）。国内馆这类条目最常见的错法就是把多族混装写成「民族」。",
     "need_review": "必须复核", "suggested_action": "先核这 2 行是否白族；其余 31 行维持 counted=0"},
    {"risk_id": "RB05", "batch": "扎染/刺绣实物（馆藏州外）30 件",
     "path_or_lane": "r20-textile-objects（EV01–EV30）",
     "institution_or_source": "馆藏实物，A14/B5/C11",
     "rows": tex_n, "counted_now": tex_c,
     "label_basis": "以「扎染/刺绣工艺」立类，族属未逐件写",
     "risk_type": "工艺代替族属（扎染即白族）", "risk_level": "高",
     "risk_note": "扎染在滇西多族通行，本轮 3757 头帕就是「工艺同法、族属他族」的实例。以工艺标签入账，等于把工艺当族属。",
     "need_review": "必须复核", "suggested_action": "逐件补族名/村名；无者降为工艺参照，不计白族可用"},
    {"risk_id": "RB06", "batch": "馆藏器物 AC3-*（族属未注、落位未注/县级未落）",
     "path_or_lane": "v4-base / round3（museum-object）",
     "institution_or_source": "多馆合集（州内为主）",
     "rows": len(mo_un), "counted_now": sum(1 for r in mo_un if r["counted"] == "1"),
     "label_basis": "kind=museum-object，族属与落位双未注",
     "risk_type": "器物泛标：族属+落位双未注", "risk_level": "高",
     "risk_note": "占全库计入 2286 的约 1/10，grade 多为 D。它们不进矩阵（未注不入格），但进了「计入」总数，是账面虚高的最大一块，比本批 42 帧大一个量级。",
     "need_review": "必须复核（优先级最高）", "suggested_action": "单列一轮：族属/落位双未注器物是否继续计入总账"},
    {"risk_id": "RB07", "batch": "贵州白族 12 幅 / 桑植县白族 29 幅（州外飞地）",
     "path_or_lane": "r20-guizhou-bai、r20-sangzhi-bai",
     "institution_or_source": "公开报道与地方文旅页",
     "rows": gz_n + sz_n, "counted_now": gz_c + sz_c,
     "label_basis": "题注写「白族」，但族称来自迁出地叙述",
     "risk_type": "州外飞地「白族」泛标", "risk_level": "中",
     "risk_note": "族属大概率无误，风险在「同名不同形」：桑植白族服饰已与大理形制分离 200 余年，若并入大理形制矩阵会拉偏。",
     "need_review": "建议复核（形制用不用，不是族属对不对）", "suggested_action": "保留计入；形制讨论单列「州外飞地」层，不与大理坝区并表"},
    {"risk_id": "RB08", "batch": "兰坪/怒江拉玛人（那玛人）27 项",
     "path_or_lane": "r20-lanping-nujiang",
     "institution_or_source": "兰坪融媒与地方公开报道",
     "rows": lp_n, "counted_now": lp_c,
     "label_basis": "拉玛人按白族支系处理",
     "risk_type": "支系归并泛标", "risk_level": "中",
     "risk_note": "拉玛人是否计入白族，学界与地方口径不一致；账面直接按白族支系计入，缺一条明确的归并依据。",
     "need_review": "建议复核", "suggested_action": "补一条支系归并依据（文献或地方志原文），否则单列「支系待定」"},
]
write_csv(os.path.join(HERE, "risk-batches.csv"), RISK_HDR, risk)

# ---------------------------------------------------------------- 汇总 json
summary = {"before": before, "after": after, "removed_rows": len(removed), "zeroed_cells": zeroed,
           "frames": frame_stat, "flag_counts": {"non_bai": len(flag_non_bai), "ambiguous": len(flag_ambiguous),
                                                 "unknown": len(flag_unknown), "unbooked_objects": len(obj_rows)},
           "counties": cty_table, "cells": cell_rows}
with open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)

print(json.dumps({k: v for k, v in summary.items() if k not in ("counties", "cells")}, ensure_ascii=False, indent=2))
print("\nREMOVED ROWS:")
for r in removed:
    print(" ", r["ledger_record_id"], r["county"], r["grade"], r["image_id"], r["flag_verdict"])
print("\nCELLS:")
for c in cell_rows:
    print(" ", c)
print("\nCOUNTY DELTA:")
for c in cty_table:
    if c["delta"]:
        print(" ", c)
