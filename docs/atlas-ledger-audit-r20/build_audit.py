#!/usr/bin/env python3
"""R20 账面口径审计 · 构建脚本（只读上游，只写本目录）

输入（只读）：
  ../atlas-index-v5-coverage/records-v5.csv          v5 总账（2456 行，计入 2286）
  ../atlas-index-v2/image-ledger.csv                 逐帧证据台账（题注/馆卡/限制）
  ../atlas-texts-r20-caption-corpus/caption-corpus.csv  图注语料（族属字段）
  跨仓：atlas-texts-r8/docs/atlas-collection-r20-smvk/objects.csv      （RB02 馆方著录）
        atlas-texts-r8/docs/atlas-collection-r20-textile-objects/*.csv （RB05）
        atlas-overseas-r8/docs/atlas-overseas-r9/evidence.csv + r9b   （RB04）

输出（本目录）：
  rb06-audit.csv  rb02-audit.csv  rb04-audit.csv  rb05-audit.csv
  net-after.csv   summary.json    lane-scope.csv  matrix-delta.csv

纪律：不改任何生成物；只做逐行判定与重算。
"""
from __future__ import annotations

import collections
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SIB = os.path.abspath(os.path.join(REPO, ".."))

P_RECORDS = os.path.join(REPO, "docs", "atlas-index-v5-coverage", "records-v5.csv")
P_LEDGER = os.path.join(REPO, "docs", "atlas-index-v2", "image-ledger.csv")
P_CORPUS = os.path.join(REPO, "docs", "atlas-texts-r20-caption-corpus", "caption-corpus.csv")
P_SMVK = os.path.join(SIB, "atlas-texts-r8", "docs", "atlas-collection-r20-smvk", "objects.csv")
P_TEX_OBJ = os.path.join(SIB, "atlas-texts-r8", "docs", "atlas-collection-r20-textile-objects", "objects.csv")
P_TEX_EV = os.path.join(SIB, "atlas-texts-r8", "docs", "atlas-collection-r20-textile-objects", "evidence.csv")
P_R9_EV = os.path.join(SIB, "atlas-overseas-r8", "docs", "atlas-overseas-r9", "evidence.csv")
P_R9_REV = os.path.join(SIB, "atlas-overseas-r8", "docs", "atlas-overseas-r9b", "ethnic-review.csv")
P_R9_SUPP = os.path.join(SIB, "atlas-overseas-r8", "docs", "atlas-overseas-r9b",
                         "ethnic-review-supplement.csv")

DALI12 = {"大理市", "漾濞县", "祥云县", "宾川县", "弥渡县", "南涧县", "巍山县",
          "永平县", "云龙县", "洱源县", "剑川县", "鹤庆县"}

# ── 族属识别 ────────────────────────────────────────────────────────────────
# 族名要先剔掉“地名里的白族”与“否定句里的白族”，否则遍地假阳性。
# 先剔掉“不是族属依据的 白族”：
#   ① 地名里的（自治州/自治县/白族乡/白族村） ② 建筑与文化名词里的（门楼/民居/习俗…）
PLACE_PHRASES = ["大理白族自治州", "白族自治州", "白族自治县", "白族乡", "白族村",
                 "白族博物馆", "白族服饰博物馆", "白族文化", "白族民居", "白族服饰图鉴",
                 "白族门楼", "白族建筑", "白族传统习俗", "白族习俗", "白族节日",
                 "白族人口", "白族历史", "白族语言", "白族文字", "白族地区", "白族聚居"]
NEG_RE = re.compile(r"(非|不作|不算|不属于|不入|不能当|不据|不等于|不是|不得|不用)[^。；，]{0,10}白族")
BAI_TOKENS = ["白族", "民家", "白子", "拉玛人", "那马人", "那玛人", "勒墨人", "巴尼人"]
OTHER_TOKENS = ["苗族", "彝族", "傈僳", "纳西", "藏族", "傣族", "回族", "汉族", "佤族",
                "拉祜", "瑶族", "普米", "壮族", "怒族", "独龙", "蒙古族", "白依人"]


def _normalize(text: str) -> str:
    t = text or ""
    for p in PLACE_PHRASES:
        t = t.replace(p, "【地名】")
    t = NEG_RE.sub("【否】", t)
    return t


def ethnic_tokens(text: str):
    t = _normalize(text)
    bai = (any(k in t for k in BAI_TOKENS) or "Baifolket" in t
           or re.search(r"\bBai\b", t) is not None)
    others = [k for k in OTHER_TOKENS if k in t]
    return bai, others


def load_rows(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ── 派生 grade 复算（用于解释“为什么是 D”） ─────────────────────────────────
def derive_grade(r):
    fb = r["fallback_level"]
    has_local = bool(r["locality_raw"].strip())
    has_branch = r["branch_id"] not in ("", "unattributed", "overseas-museum", "historical-plate")
    has_occ = r["occasion"] != "未注"
    v = fb == "village"
    vd = v and has_local
    t = fb == "town" and bool(r["town"])
    if vd and has_branch and has_occ:
        return "A"
    if (vd and (has_branch or has_occ)) or (v and has_branch and has_occ):
        return "B"
    if ((t or fb == "county") and (has_branch or has_occ)) or (v and (has_branch or has_occ)):
        return "C"
    return "D"


def grade_reason(r):
    fb = r["fallback_level"]
    has_branch = r["branch_id"] not in ("", "unattributed", "overseas-museum", "historical-plate")
    has_occ = r["occasion"] != "未注"
    if fb == "unattributed":
        return "无落位（fallback=unattributed）、无支系、场合未注 → 派生规则只能落 D"
    if fb == "county":
        if not has_branch and not has_occ:
            return "只落县、无支系、场合未注 → 派生规则 D"
        return "只落县，有支系/场合其一 → 派生规则 C"
    if fb == "town":
        return "落镇，有支系/场合其一 → 派生规则 C"
    if fb == "village":
        return "落村，缺支系或场合 → 派生规则 B"
    return "—"


# ── 载入 ────────────────────────────────────────────────────────────────────
def load_all():
    records = load_rows(P_RECORDS)
    ledger = {x["record_id"]: x for x in load_rows(P_LEDGER)}
    corpus = collections.defaultdict(list)
    for c in load_rows(P_CORPUS):
        for rid in c["record_ids"].split("|"):
            if rid:
                corpus[rid].append(c)
    return records, ledger, corpus


def row_text(r, ledger, corpus, lane_text=None):
    x = ledger.get(r["record_id"], {})
    own = " ".join([x.get("caption", ""), x.get("limits", ""), x.get("notes", "")])
    corp = " ".join(c["caption_text"] for c in corpus.get(r["record_id"], []))
    if lane_text:
        corp = corp + " " + lane_text.get(r["record_id"].split(":", 1)[-1], "")
    return own, corp


TEXT_COLS_HINT = ("quote", "caption", "caption_orig", "caption_zh", "title", "subject",
                  "object_name", "object_name_zh", "caption_basis", "limits", "note",
                  "grade_note", "identity_basis", "identity_basis_note", "evidence_quote",
                  "detail_review", "screen_note", "text_ref", "style_basis", "place_basis")


def build_lane_text():
    """把每条 lane 自己表里的原文（引用/图注/题名）接进来。

    总账 records-v5 的 caption 列对 r20 车道几乎是空的，族属依据其实留在各车道表里。
    不接这一步，r20 车道会被整片误判成“族属未注”。
    """
    inv_path = os.path.join(REPO, "docs", "atlas-index-v5-coverage", "inventory-r20.csv")
    idx = {}
    for x in load_rows(inv_path):
        path = x["path"]
        table = x["main_table"]
        if not table or table == "*" or "*" in table:
            continue
        base = path if os.path.isabs(path) else os.path.join(SIB, path)
        fp = os.path.join(base, table)
        if not os.path.exists(fp):
            continue
        try:
            rows = load_rows(fp)
        except Exception:
            continue
        if not rows:
            continue
        cols = [c for c in rows[0].keys() if c.lower() in TEXT_COLS_HINT]
        idcols = [c for c in rows[0].keys() if "id" in c.lower()]
        for row in rows:
            texts = [row[c] for c in cols if row.get(c)]
            if not texts:
                continue
            blob = " ".join(texts)[:1500]
            for c in idcols:
                v = (row.get(c) or "").strip()
                if v and len(v) < 60:
                    idx.setdefault(v, blob)
    return idx


def build_lane_ethnic():
    """车道表里若有族属字段（ethnicity / ethnic_group），直接采信为族属依据。

    这是最硬的一类依据：馆方自己的族属栏，比题注文字更可靠。
    本轮只有 r20-silver 与 r20-smvk 两处有道字段——正好就是漏得最狠的两处。
    """
    inv_path = os.path.join(REPO, "docs", "atlas-index-v5-coverage", "inventory-r20.csv")
    idx = {}
    for x in load_rows(inv_path):
        path, table = x["path"], x["main_table"]
        if not table or "*" in table:
            continue
        fp = os.path.join(SIB, path, table)
        if not os.path.exists(fp):
            continue
        try:
            rows = load_rows(fp)
        except Exception:
            continue
        if not rows:
            continue
        eth_cols = [c for c in rows[0].keys()
                    if any(k in c.lower() for k in ("ethnic", "族属"))]
        if not eth_cols:
            continue
        idcols = [c for c in rows[0].keys() if c.lower() in ("ev_id", "object_id", "record_id")]
        for row in rows:
            val = " / ".join(row[c] for c in eth_cols if row.get(c)).strip()
            if not val or val in ("未注", "未标", "unknown"):
                continue
            for c in idcols:
                v = (row.get(c) or "").strip()
                if v:
                    idx.setdefault(v, val)
    return idx


def lane_index_text(record_id, lane_text):
    return lane_text.get(record_id.split(":", 1)[-1], "")


# ── 车道口径（lane-level scope，来自各车道 README 原文，逐条可核） ──────────
# 用途：行级无族名时，判断这条车道本身是不是“只采白族”的采集线。
BAI_LANES = {
    "r20-accessories": ("bai", "卷十四只收白族“除衣之外的那套东西”；同页声明族属只在原文明确时记录"),
    "r20-benzhu-procession": ("bai", "白族本主出巡仪仗器物与队伍角色"),
    "r20-dali-lakeside": ("bai", "大理洱海沿线白族服饰采集轮"),
    "r20-urban-dali": ("bai", "城市大理：白族服饰的日常、表演与商业"),
    "r20-lanping-nujiang": ("bai-branch", "兰坪拉玛／那马／勒墨白族支系专项（支系归并依据待补，见 RB08）"),
    "r20-jianchuan-gaps": ("bai", "剑川白族服饰缺口补齐轮"),
    "r20-male-craft": ("bai", "大理州白族男性劳作·技艺·渔牧服饰证据采集"),
    "r20-same-scene": ("bai", "白族服饰同场次分角色采集"),
    "r20-staged": ("bai", "展演／赛事类白族服饰样本"),
    "r20-guizhou-bai": ("bai-flyland", "贵州白族服饰采集（州外飞地，族称来自迁出地叙述）"),
    "r20-sangzhi-bai": ("bai-flyland", "桑植白族服饰采集（州外飞地，已与大理形制分离二百余年）"),
    "r20-eryuan-gaps": ("bai", "洱源白族服饰缺口补齐轮"),
    "r20-multi-face": ("bai", "白族头面多面采集"),
    "r20-film-stills": ("bai", "白族／大理主题影像的动作与层次"),
    "r20-heqing-benzhu": ("bai", "鹤庆本主出巡采集"),
    "r20-silver": ("bai", "白族银饰与佩饰形制谱系"),
    "r20-torch": ("bai", "大理白族服饰火把节场景采集"),
    "r20-child-deep": ("bai", "白族童帽与背被深挖"),
    "r20-mourning": ("bai", "白族丧服专项；鹤庆白依人（彝族支系）全部不入册"),
    "r20-mourning-roles": ("bai", "白族丧服角色专项"),
    "r20-bridal-headdress": ("bai", "白族新娘头面专项"),
    "r20-diannan-bride": ("bai", "鹤庆甸南新娘装专项"),
    "r20-textile-objects": ("bai", "白族实物与织物细节（含跨族对照件，见 RB02/RB05 覆写）"),
    "r20-smvk": ("not-bai", "SMVK 云南泛标批次：族属为 Miao 或未注，非白族采集线"),
}


# ── 逐行判定 ────────────────────────────────────────────────────────────────
OBJECTISH_KINDS = {
    "museum-object", "object", "object-detail", "craft", "craft-object",
    "器物-童帽", "器物-童帽（穿戴）", "器物-背被", "器物-童帽（群像）",
    "器物-童帽（礼服帽）", "器物-童鞋（人物＋器物）", "银饰", "costume-object",
}
CRAFT_RE = re.compile(r"(绣|扎染|染|织|银|剪|工艺)")


def classify(r, ledger, corpus, overrides, lane_text=None, lane_eth=None):
    """返回 dict(tier, tier_label, basis, bucket)。"""
    rid = r["record_id"]
    if rid in overrides:
        return dict(overrides[rid])

    eth_field = (lane_eth or {}).get(rid.split(":", 1)[-1])
    if eth_field:
        if any(k in eth_field for k in BAI_TOKENS):
            return dict(tier="N1f", tier_label="车道族属字段明写白族",
                        basis=f"车道表 eth 字段：{eth_field}", bucket="白族可用")
        return dict(tier="N3f", tier_label="车道族属字段明写他族",
                    basis=f"车道表 eth 字段：{eth_field}", bucket="他族或未注")

    own, corp = row_text(r, ledger, corpus, lane_text)
    # 原文直接判“非白族”的，按他族处置，不再走工艺参照
    distrust = bool(re.search(r"旧推断|不据此|待核|存疑|未核实|未证实", own))
    if re.search(r"非白族|不属白族|非白族确认", own + " " + corp):
        return dict(tier="N3", tier_label="原文判非白族",
                    basis="限制栏/复核原文写明“非白族确认”", bucket="他族或未注")
    bai_own, other_own = ethnic_tokens(own)
    if distrust and bai_own and not other_own:
        bai_own = False  # 上游自认“旧推断/不据此”，不作族属依据
    bai_corp, other_corp = ethnic_tokens(corp)
    bai = bai_own or bai_corp
    others = other_own or other_corp

    if bai and others:
        return dict(tier="N1x", tier_label="族名并见（白族＋他族）",
                    basis=("行级题注/馆卡并见族名：" + "、".join(sorted(set(others))[:3])), bucket="白族可用")
    if bai:
        return dict(tier="N1", tier_label="族属明写（行级）",
                    basis="行级题注/馆卡/语料明写白族", bucket="白族可用")
    if others:
        return dict(tier="N3", tier_label="族属明写他族",
                    basis="行级题注/馆卡明写：" + "、".join(sorted(set(others))[:3]), bucket="他族或未注")

    fb = r["fallback_level"]
    if fb in ("village", "town", "site"):
        return dict(tier="P", tier_label="族属未注·地名推定",
                    basis=f"无族名；落位到 {fb}（{r['county']}）", bucket="白族可用（推定）")
    obj_like = (r["kind"] in OBJECTISH_KINDS or bool(CRAFT_RE.search(r["kind"] or ""))
                or bool(CRAFT_RE.search(own + " " + corp)))
    if fb == "county" and obj_like:
        return dict(tier="U2", tier_label="族属未注·实物/工艺著录可核",
                    basis=f"无族名；落位未到村镇（{r['county']}），但有实物/工艺著录",
                    bucket="工艺参照")
    if fb == "county":
        scope = BAI_LANES.get(r["lane"])
        if scope and scope[0].startswith("bai"):
            return dict(tier="L", tier_label="族属未注·车道口径推定",
                        basis=f"无族名；车道口径：{scope[1]}", bucket="白族可用（推定）")
        return dict(tier="U1", tier_label="族属未注·仅到县",
                    basis=f"无族名；仅落位到县（{r['county']}）", bucket="他族或未注")

    txt = own + " " + corp
    if r["kind"] in OBJECTISH_KINDS or CRAFT_RE.search(r["kind"] or "") or CRAFT_RE.search(txt):
        return dict(tier="U2", tier_label="族属未注·实物/工艺著录可核",
                    basis="无族名、无落位；但有馆藏/工艺著录（材质·型名·尺寸或工艺动作）", bucket="工艺参照")
    return dict(tier="U0", tier_label="族属未注·无著录",
                basis="无族名、无落位、无实物著录", bucket="他族或未注")


ACTION = {"白族可用": "继续计入（白族可用）",
          "白族可用（推定）": "继续计入（白族可用·推定，须标推定）",
          "工艺参照": "降为参考不计入",
          "他族或未注": "从白族可用剔除"}


def main():
    records, ledger, corpus = load_all()
    lane_text = build_lane_text()
    lane_eth = build_lane_ethnic()
    counted = [r for r in records if r["counted"] == "1"]

    # ── 显式覆写：来自馆方/上游著录的硬依据 ────────────────────────────────
    overrides = {}
    # RB02：1986.16 苗族 9 件（馆方 Etnisk grupp = Miao）
    for x in load_rows(P_SMVK):
        if "1986.16" in x["collection_no"]:
            overrides[f"r20-smvk:{x['object_id']}"] = dict(
                tier="N3-ov", tier_label="馆方著录明写他族（Miao）",
                basis=f"SMVK 原始著录 Etnisk grupp = {x['ethnic_group']}（{x['collection_no']}）",
                bucket="他族或未注")
    # RB04：r9b 族属复核（Commons 原题注直指白族）
    for path in (P_R9_REV, P_R9_SUPP):
        if not os.path.exists(path):
            continue
        for x in load_rows(path):
            after = (x.get("is_bai_after") or "").strip()
            if after == "是":
                overrides[x["record_id"]] = dict(
                    tier="N1-ov", tier_label="原题注直指白族",
                    basis=f"r9b 复核：{x.get('evidence_quote', '')[:60]}", bucket="白族可用")
            elif after in ("否", "不是"):
                overrides[x["record_id"]] = dict(
                    tier="N3-ov", tier_label="原题注明写他族/非白族",
                    basis=f"r9b 复核：{x.get('verdict', '')}", bucket="他族或未注")
    # RB05：实物织物（天人/省博/民博）题注原文
    tex_ev = {x["ev_id"]: x for x in load_rows(P_TEX_EV)}
    tex_obj = {x["object_id"]: x for x in load_rows(P_TEX_OBJ)}
    for ev_id, ev in tex_ev.items():
        rid = f"r20-textile-objects:{ev_id}"
        # 只用「馆方题注」字段，不用本项目的 subject（那是我方命名，不是族属依据）
        txt = " ".join([
            tex_obj.get(ev["object_id"], {}).get("caption_original", ""),
            tex_obj.get(ev["object_id"], {}).get("note", ""),
            tex_obj.get(ev["object_id"], {}).get("date_place", ""),
        ])
        bai, others = ethnic_tokens(txt)
        if "Miao" in txt or "苗族" in txt:
            overrides[rid] = dict(tier="N3-ov", tier_label="馆方著录明写他族（Miao）",
                                  basis="物件为 SMVK 1986.16 苗族器物（见 r20-smvk）", bucket="他族或未注")
        elif bai:
            overrides[rid] = dict(tier="N1-ov", tier_label="馆方题注明写白族",
                                  basis=f"题注原文：{txt[:70]}", bucket="白族可用")
        else:
            overrides[rid] = dict(tier="U2-ov", tier_label="仅工艺现场/工序，无族名",
                                  basis=f"题名与原文均无族名：{ev.get('subject', '')[:40]}", bucket="工艺参照")

    # ── 全库逐行判定 ────────────────────────────────────────────────────────
    verdicts = {}
    for r in records:
        verdicts[r["record_id"]] = classify(r, ledger, corpus, overrides, lane_text, lane_eth)

    # ── 汇总 ───────────────────────────────────────────────────────────────
    def bucket_of(r):
        return verdicts[r["record_id"]]["bucket"]

    BEFORE = len(counted)
    OLD_BAI = sum(1 for r in counted if r["kind"] != "museum-object")
    NEW_BAI = sum(1 for r in counted if bucket_of(r).startswith("白族可用"))
    NEW_BAI_STRICT = sum(1 for r in counted if bucket_of(r) == "白族可用")
    NEW_REF = sum(1 for r in counted if bucket_of(r) == "工艺参照")
    NEW_OTHER = sum(1 for r in counted if bucket_of(r) == "他族或未注")
    assert NEW_BAI + NEW_REF + NEW_OTHER == BEFORE

    # ── 覆盖矩阵（格 = location_key × occasion × age_band × angle；只算 placed） ──
    OCCASIONS, AGES, ANGLES = None, None, None
    cov_path = os.path.join(REPO, "docs", "atlas-index-v5-coverage", "coverage-v5.csv")
    cov_rows = load_rows(cov_path)
    OCCASIONS = list(dict.fromkeys(x["occasion"] for x in cov_rows))
    AGES = list(dict.fromkeys(x["age_band"] for x in cov_rows))
    ANGLES = list(dict.fromkeys(x["angle"] for x in cov_rows))

    def cell_key(r):
        return (r["location_key"], r["occasion"], r["age_band"], r["angle"])

    before_cells = collections.Counter()
    after_cells = collections.Counter()
    for r in counted:
        if r["fallback_level"] == "unattributed":
            continue
        k = cell_key(r)
        before_cells[k] += 1
        if bucket_of(r).startswith("白族可用"):
            after_cells[k] += 1
    cells_before = len(before_cells)
    cells_after = len(after_cells)
    zeroed = [k for k in before_cells if after_cells.get(k, 0) == 0]
    shrunk = [k for k in before_cells if 0 < after_cells.get(k, 0) < before_cells[k]]

    # 覆盖矩阵文件里的“格”口径复核
    filled_file = sum(1 for x in cov_rows if x["cell_state"] == "filled")
    assert filled_file == cells_before, (filled_file, cells_before)

    delta_rows = []
    for k in sorted(before_cells, key=lambda k: (-(before_cells[k] - after_cells.get(k, 0)), k)):
        b, a = before_cells[k], after_cells.get(k, 0)
        if a == b:
            continue
        loc, occ, age, ang = k
        delta_rows.append(dict(location_key=loc, occasion=occ, age_band=age, angle=ang,
                               before=b, after=a, delta=a - b,
                               state="归零" if a == 0 else "减少"))

    # ── 分县 ────────────────────────────────────────────────────────────────
    by_county = collections.defaultdict(lambda: dict(before=0, bai=0, ref=0, other=0))
    for r in counted:
        d = by_county[r["county"]]
        d["before"] += 1
        b = bucket_of(r)
        d["bai"] += b.startswith("白族可用")
        d["ref"] += b == "工艺参照"
        d["other"] += b == "他族或未注"

    # ── 四个批次的逐行判定 ───────────────────────────────────────────────────
    def row_audit_record(r, extra=None):
        v = verdicts[r["record_id"]]
        out = dict(
            record_id=r["record_id"], lane=r["lane"], kind=r["kind"], grade=r["grade"],
            grade_check=derive_grade(r), grade_why=grade_reason(r),
            county=r["county"], town=r["town"], village=r["village"],
            fallback_level=r["fallback_level"], placement_rule=r["placement_rule"],
            basis=r["basis"], placement_note=r["placement_note"],
            counted_now=r["counted"], counted_after_bai=1 if v["bucket"].startswith("白族可用") else 0,
            ethnic_tier=v["tier"], ethnic_tier_label=v["tier_label"], ethnic_basis=v["basis"],
            bucket=v["bucket"], action=ACTION[v["bucket"]],
            matrix_now="入格" if r["fallback_level"] != "unattributed" else "不入格（未注）",
            matrix_after="入格" if (r["fallback_level"] != "unattributed" and v["bucket"].startswith("白族可用")) else "不入格",
        )
        if extra:
            out.update(extra)
        return out

    # RB06
    rb06 = [r for r in records if r["kind"] == "museum-object"
            and r["county"] in ("未注", "大理州（县级未落）")]
    rb06_ids = {r["record_id"] for r in rb06}
    rb06_extra = [r for r in records if r["record_id"].startswith("AC3-") and r["record_id"] not in rb06_ids]
    rb06_rows = []
    for r in rb06_extra + rb06:
        x = ledger.get(r["record_id"], {})
        own, _ = row_text(r, ledger, corpus)
        rb06_rows.append(row_audit_record(r, dict(
            in_rb06_batch="no" if r["record_id"] in {x2["record_id"] for x2 in rb06_extra} else "yes",
            source_family=x.get("source_family", ""),
            attribution=x.get("attribution_original", ""),
            caption=(x.get("caption") or "")[:90],
            limits=(x.get("limits") or "")[:120],
            rights=x.get("rights", ""),
        )))
    rb06_rows.sort(key=lambda d: (d["in_rb06_batch"] != "yes", d["source_family"], d["record_id"]))

    # RB02
    rb02_rows = []
    for x in load_rows(P_SMVK):
        if "1986.16" not in x["collection_no"]:
            continue
        rid = f"r20-smvk:{x['object_id']}"
        r = next((z for z in records if z["record_id"] == rid), None)
        if r is None:
            continue
        rb02_rows.append(row_audit_record(r, dict(
            collection_no=x["collection_no"], object_name=x["object_name_zh"],
            inst_ethnic_group=x["ethnic_group"], bai_relation=x["bai_relation"],
            inst_caption=(x.get("caption_original") or "")[:80],
            prior_object_id=x.get("prior_object_id", ""),
            prior_note=x.get("note", ""), page_url=x.get("page_url", ""))))

    # RB04
    r9ev = {x["record_id"]: x for x in load_rows(P_R9_EV)}
    r9rev = {}
    for path in (P_R9_REV, P_R9_SUPP):
        if os.path.exists(path):
            for x in load_rows(path):
                r9rev[x["record_id"]] = x
    rb04 = [r for r in records if "待核" in (r["kind"] or "")]
    rb04_rows = []
    for r in sorted(rb04, key=lambda z: z["record_id"]):
        ev = r9ev.get(r["record_id"], {})
        rev = r9rev.get(r["record_id"], {})
        rb04_rows.append(row_audit_record(r, dict(
            institution=ev.get("institution", ""), title_orig=ev.get("title_orig", ""),
            caption_orig=(rev.get("caption_orig") or "")[:100],
            review_verdict=rev.get("verdict", ""), review_conf=rev.get("confidence", ""),
            evidence_quote=(rev.get("evidence_quote") or "")[:80],
            evidence_url=rev.get("evidence_url", ""), license=ev.get("license", ""))))

    # RB05
    tex_rows = [r for r in records if r["lane"] == "r20-textile-objects"]
    rb05_rows = []
    for r in sorted(tex_rows, key=lambda z: z["record_id"]):
        ev_id = r["record_id"].split(":")[-1]
        ev = tex_ev.get(ev_id, {})
        ob = tex_obj.get(ev.get("object_id", ""), {})
        rb05_rows.append(row_audit_record(r, dict(
            ev_id=ev_id, institution=ob.get("institution", "") or ev.get("institution", ""),
            collection_no=ob.get("collection_no", ""), subject=ev.get("subject", ""),
            caption_original=(ob.get("caption_original") or "")[:80],
            theme=ev.get("theme_name", ""), license=ev.get("license_class", ""))))

    # ── 落盘 ────────────────────────────────────────────────────────────────
    def write_csv(name, rows, fields=None):
        if not rows:
            return
        fields = fields or list(rows[0].keys())
        path = os.path.join(HERE, name)
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
            w.writeheader()
            for row in rows:
                w.writerow({k: row.get(k, "") for k in fields})

    write_csv("rb06-audit.csv", rb06_rows)
    write_csv("rb02-audit.csv", rb02_rows)
    write_csv("rb04-audit.csv", rb04_rows)
    write_csv("rb05-audit.csv", rb05_rows)

    net = []
    for r in counted:
        v = verdicts[r["record_id"]]
        net.append(dict(
            record_id=r["record_id"], round=r["round"], lane=r["lane"], kind=r["kind"],
            grade=r["grade"], county=r["county"], town=r["town"], village=r["village"],
            fallback_level=r["fallback_level"], branch_id=r["branch_id"],
            counted_before=1,
            ethnic_tier=v["tier"], ethnic_tier_label=v["tier_label"],
            bucket_after=v["bucket"],
            counted_bai_after=1 if v["bucket"].startswith("白族可用") else 0,
            bucket_note=v["basis"],
            matrix_before="入格" if r["fallback_level"] != "unattributed" else "不入格",
            matrix_after=("入格" if (r["fallback_level"] != "unattributed"
                                     and v["bucket"].startswith("白族可用")) else "不入格"),
        ))
    write_csv("net-after.csv", net)
    write_csv("matrix-delta.csv", delta_rows)

    # 车道口径表
    lane_stats = collections.defaultdict(lambda: dict(total=0, n1=0, bai=0, ref=0, other=0))
    for r in counted:
        d = lane_stats[r["lane"]]
        v = verdicts[r["record_id"]]
        d["total"] += 1
        d["n1"] += v["tier"].startswith("N1")
        b = v["bucket"]
        d["bai"] += b.startswith("白族可用")
        d["ref"] += b == "工艺参照"
        d["other"] += b == "他族或未注"
    lane_rows = [dict(lane=k, counted=v["total"], row_level_bai=v["n1"],
                      bai_after=v["bai"], ref_after=v["ref"], other_after=v["other"],
                      bai_share_pct=round(100 * v["bai"] / max(1, v["total"]), 1))
                 for k, v in sorted(lane_stats.items(), key=lambda kv: -kv[1]["total"])]
    write_csv("lane-scope.csv", lane_rows)

    # 分县表
    county_rows = [dict(county=k, counted_before=v["before"], bai_after=v["bai"],
                        ref_after=v["ref"], other_after=v["other"],
                        delta_bai=v["bai"] - v["before"])
                   for k, v in sorted(by_county.items(), key=lambda kv: -kv[1]["before"])]
    write_csv("county-after.csv", county_rows)

    # ── RB06 三种处理口径的对照（整批口径 vs 逐行） ──────────────────────
    batch_ids = {r["record_id"] for r in rb06}

    def evaluate(forced_bucket=None):
        bai = 0
        cells = set()
        for r in counted:
            b = forced_bucket if (forced_bucket and r["record_id"] in batch_ids) else verdicts[r["record_id"]]["bucket"]
            if not b.startswith("白族可用"):
                continue
            bai += 1
            if r["fallback_level"] != "unattributed":
                cells.add((r["location_key"], r["occasion"], r["age_band"], r["angle"]))
        return dict(bai=bai, cells=len(cells))

    rb06_options = {
        "A_整批继续计入": evaluate("白族可用"),
        "B_整批降为工艺参照": evaluate("工艺参照"),
        "C_整批剔除": evaluate("他族或未注"),
        "D_逐行（本轮建议）": evaluate(None),
    }

    summary = dict(
        rb06_options=rb06_options,
        ledger=dict(
            records_total=len(records), counted=len(counted),
            old_bai_available=OLD_BAI, old_definition="计入 − kind=museum-object",
            new_bai_available=NEW_BAI, new_bai_strict_n1=NEW_BAI_STRICT,
            new_ref=NEW_REF, new_other=NEW_OTHER,
            delta_bai=NEW_BAI - OLD_BAI, delta_bai_strict=NEW_BAI_STRICT - OLD_BAI,
            bai_available_no_longer=OLD_BAI - NEW_BAI,
        ),
        tiers=dict(collections.Counter(v["tier"] for v in verdicts.values())),
        buckets=dict(collections.Counter(v["bucket"] for v in verdicts.values())),
        matrix=dict(cells_before=cells_before, cells_after=cells_after,
                    cells_zeroed=len(zeroed), cells_shrunk=len(shrunk),
                    zeroed=[list(k) for k in zeroed],
                    units_before=sum(before_cells.values()),
                    units_after=sum(after_cells.values())),
        batches=dict(
            rb06=dict(rows_batch=len(rb06), rows_total_ac3=len(rb06) + len(rb06_extra),
                      by_bucket=dict(collections.Counter(x["bucket"] for x in rb06_rows if x["in_rb06_batch"] == "yes")),
                      by_action=dict(collections.Counter(x["action"] for x in rb06_rows if x["in_rb06_batch"] == "yes")),
                      by_family=dict(collections.Counter(x["source_family"] for x in rb06_rows if x["in_rb06_batch"] == "yes")),
                      by_grade=dict(collections.Counter(x["grade"] for x in rb06_rows if x["in_rb06_batch"] == "yes")),
                      outside_batch=dict(collections.Counter(x["bucket"] for x in rb06_rows if x["in_rb06_batch"] == "no"))),
            rb02=dict(rows=len(rb02_rows), counted=sum(1 for x in rb02_rows if x["counted_now"] == "1"),
                      by_bucket=dict(collections.Counter(x["bucket"] for x in rb02_rows))),
            rb04=dict(rows=len(rb04_rows), counted=sum(1 for x in rb04_rows if x["counted_now"] == "1"),
                      kept=sum(1 for x in rb04_rows if x["counted_now"] == "1" and x["bucket"].startswith("白族可用")),
                      by_bucket=dict(collections.Counter(x["bucket"] for x in rb04_rows))),
            rb05=dict(rows=len(rb05_rows), counted=sum(1 for x in rb05_rows if x["counted_now"] == "1"),
                      by_bucket=dict(collections.Counter(x["bucket"] for x in rb05_rows))),
        ),
    )
    with open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print(json.dumps(summary, ensure_ascii=False, indent=2)[:4000])


if __name__ == "__main__":
    main()
