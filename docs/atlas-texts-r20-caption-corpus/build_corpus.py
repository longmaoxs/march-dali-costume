#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建「全库图注语料库 · 判据③可判性」底账。

输入（全部只读，不改任何上游目录）：
  - 全库中带图注列的表：*/evidence.csv、*/image-ledger.csv、*/objects.csv、records*.csv、observations.csv
    （排除 build/、_work/、raw/ 等中间产物与大池；见 README「取了什么、没取什么」）
  - 37 部件表：atlas-form-pilot/docs/atlas-form-terminology/{parts,aliases}.csv
  - 地点账：atlas-index-r2/docs/atlas-index-v5-coverage/records-v5.csv、atlas-index-r2/data/branches.csv

输出（本目录）：caption-corpus.csv / elements.csv / qualified.csv / by-branch.csv /
              criterion3-matrix.csv / blacklist.csv / summary.json

口径：
  - 判据③ = 同代原文把「部位＋材质＋颜色＋穿法」逐部件写在图上。四要素全才算合格句。
  - 只有「部位」= 只给件名；只有「美丽／精湛」类词 = 泛述。两者都不合格。
  - 无地名（村／镇／县／族名）的图注不进③。
  - 净新只记文本条数；本目录不新增任何图幅，strict=0、publishable=0，只用 evidence_grade。
"""
import csv
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]            # atlas-index-r2
WS = ROOT.parent                  # march-dali-costume（全部兄弟工作区）

sys.path.insert(0, str(HERE))
from lexicons import (BOILERPLATE_SEED, COLORS, EMBEDDED_MATERIAL, GENERIC_PARTS,
                      MATERIALS, NOISE_COMPOUNDS, PRECIOUS_CTX, TRAD2SIMP,
                      VAGUE_COLORS, WEAR_ACTION, WEAR_CLOSURE)

CAP_COLS = ["caption", "caption_original", "original_caption", "object_name"]
TABLE_NAME = re.compile(r"(^|/)(evidence|image-ledger|objects?|records[^/]*|observations)\.csv$")
SKIP_DIRS = ("/build/", "/_work/", "/raw/", "/node_modules/", "/.git/", "/offline-")
JUNK = {"缺", "无", "—", "——", "-", "n/a", "NA", "待补", "暂无", "图片", "unknown"}

PARTS_CSV = WS / "atlas-form-pilot/docs/atlas-form-terminology/parts.csv"
ALIAS_CSV = WS / "atlas-form-pilot/docs/atlas-form-terminology/aliases.csv"
RECORDS = ROOT / "docs/atlas-index-v5-coverage/records-v5.csv"
BRANCHES = ROOT / "data/branches.csv"

LEVEL_RANK = {"village": 1, "site": 2, "town": 3, "county": 4, "unattributed": 9}


# ---------------- 文本规整 ----------------
def simp(s: str) -> str:
    return "".join(TRAD2SIMP.get(ch, ch) for ch in s)


def norm_key(s: str) -> str:
    """去重键：全半角归一、去多余空白、去重复整句。"""
    t = unicodedata.normalize("NFKC", s)
    t = re.sub(r"\s+", " ", t).strip()
    # 「A A A」整段重复 → 保留一份
    for k in range(6, 1, -1):
        parts = t.split(" ")
        if len(parts) == k and len(set(parts)) == 1:
            t = parts[0]
            break
    else:
        for k in range(6, 1, -1):
            if len(t) % k == 0 and t[: len(t) // k] * k == t:
                t = t[: len(t) // k]
                break
    return t


def is_junk(s: str) -> bool:
    t = s.strip()
    if len(t) < 3:
        return True
    if t in JUNK:
        return True
    if re.fullmatch(r"[\d\.\s×xX*~\-–—+]+", t):
        return True
    if re.search(r"\.(jpg|jpeg|png|webp|tif|tiff|gif|bmp)$", t, re.I) and len(t) < 90:
        return True
    if re.fullmatch(r"[A-Za-z0-9_\-\.]{4,80}", t):
        return True
    if len(set(t)) <= 2 and len(t) <= 8:
        return True
    return False


def snippet(text: str, term: str, width: int = 26) -> str:
    i = text.find(term)
    if i < 0:
        return ""
    segs = re.split(r"[｜|;；。，,、·（）()\[\]【】「」]", text)
    for seg in segs:
        if term in seg:
            seg = seg.strip()
            return seg if len(seg) <= 60 else seg[:60] + "…"
    a, b = max(0, i - width), min(len(text), i + len(term) + width)
    return ("…" if a else "") + text[a:b] + ("…" if b < len(text) else "")


# ---------------- 词表装载 ----------------
def load_parts():
    rows = list(csv.DictReader(PARTS_CSV.open(encoding="utf-8-sig")))
    part = {r["part_id"]: {"name": r["standard_name"], "group": r["group"],
                           "cls": r["part_class"], "parent": r["parent_part"]} for r in rows}
    terms = {}  # term -> (part_id, generic)
    for r in rows:
        terms[r["standard_name"]] = (r["part_id"], False)
    for r in csv.DictReader(ALIAS_CSV.open(encoding="utf-8-sig")):
        t = (r["alias_text"] or "").strip()
        if len(t) >= 2:
            terms.setdefault(t, (r["part_id"], False))
    for t, (pid, g) in GENERIC_PARTS.items():
        terms.setdefault(t, (pid, g))
    for t in terms:
        terms[t] = (terms[t][0], terms[t][1], simp(t))
    # 长词优先
    ordered = sorted(terms.items(), key=lambda kv: -len(kv[0]))
    return part, ordered


def load_colors_extra():
    """从 37 部件表 colors 列补齐色名（既有色名表的直接来源）。"""
    extra = set()
    for r in csv.DictReader(PARTS_CSV.open(encoding="utf-8-sig")):
        for w in re.split(r"[、,，/；;]", r.get("colors", "") or ""):
            w = w.strip()
            if 2 <= len(w) <= 4 and w not in VAGUE_COLORS:
                extra.add(w)
    return extra


COUNTIES = {"dali": "大理市", "jianchuan": "剑川县", "heqing": "鹤庆县",
            "eryuan": "洱源县", "binchuan": "宾川县", "yunlong": "云龙县",
            "lanping": "兰坪县", "midu": "弥渡县", "weishan": "巍山县",
            "xiangyun": "祥云县", "yangbi": "漾濞县", "yongping": "永平县"}

CN_FIX = {"巍山": "巍山县", "大理州": "大理州（县级未落）", "大理": "大理市",
          "剑川": "剑川县", "鹤庆": "鹤庆县", "洱源": "洱源县", "宾川": "宾川县",
          "云龙": "云龙县", "弥渡": "弥渡县", "祥云": "祥云县", "漾濞": "漾濞县",
          "永平": "永平县", "兰坪": "兰坪县"}
NON_COUNTY = {"彝族", "白族", "汉族", "苗族", "藏族", "傣族"}


def norm_county(c):
    """县名归一：英文键→中文县名；族名/多值串不当县名。"""
    c = (c or "").strip()
    if not c:
        return "未注"
    low = c.lower()
    if low in COUNTIES:
        return COUNTIES[low]
    if c in CN_FIX:
        return CN_FIX[c]
    if c in NON_COUNTY or "、" in c or "，" in c:
        return "未注"
    if c.endswith(("县", "市", "州", "区")) or "州外" in c or "未落" in c or "未注" in c:
        return c
    return "未注"


def load_valid_branches():
    """合法支系 id：data/branches.csv 的 branch 列 + records-v5 的 branch_id。"""
    ok = set()
    for r in csv.DictReader(BRANCHES.open(encoding="utf-8-sig")):
        v = (r.get("branch") or "").strip()
        if v:
            ok.add(v)
    for r in csv.DictReader(RECORDS.open(encoding="utf-8-sig")):
        v = (r.get("branch_id") or "").strip()
        if v:
            ok.add(v)
    return ok


def load_gazetteer():
    gaz = set()
    for r in csv.DictReader(RECORDS.open(encoding="utf-8-sig")):
        for k in ("village", "town", "county", "site", "location_key"):
            v = (r.get(k) or "").strip()
            if not v or v in ("未注", "—", "n/a"):
                continue
            if "（" in v:
                v = v.split("（")[0]
            v = v.strip("｜| ")
            if 2 <= len(v) <= 8 and not v.startswith("州外"):
                gaz.add(v)
    for r in csv.DictReader(BRANCHES.open(encoding="utf-8-sig")):
        for k in ("place", "name"):
            v = (r.get(k) or "").strip()
            for piece in re.split(r"[·、/（）()]", v):
                piece = piece.strip()
                if 2 <= len(piece) <= 8:
                    gaz.add(piece)
    gaz |= {"大理", "剑川", "鹤庆", "洱源", "云龙", "宾川", "兰坪", "弥渡", "巍山",
            "祥云", "漾濞", "永平", "邓川", "右所", "凤羽", "周城", "喜洲", "挖色",
            "双廊", "上关", "沙溪", "金华", "甸南", "甸北", "三河", "九河", "萂村",
            "者么", "湾桥", "银桥", "太邑", "海东", "下关", "古城", "金墩", "板桥",
            "草海", "松桂", "六合", "西邑", "乔后", "西山", "炼铁", "长邑", "表村",
            "关坪", "长新", "白石", "检槽", "民建", "功果桥", "诺邓", "宝丰", "团结"}
    return {g for g in gaz if len(g) >= 2}


ETHNIC = ["白族", "白子", "白子白孙", "民家", "勒墨", "那马", "白依", "白人"]
OTHER_ETHNIC = ["苗族", "彝族", "藏族", "纳西族", "傈僳族", "回族", "壮族", "傣族",
                "哈尼族", "拉祜族", "佤族", "普米族", "怒族", "独龙族", "布朗族",
                "阿昌族", "蒙古族", "满族", "汉族", "瑶族", "布依族"]


# ---------------- 主流程 ----------------
def discover_tables():
    out = []
    for p in sorted(WS.rglob("*.csv")):
        sp = str(p)
        if any(s in sp for s in SKIP_DIRS):
            continue
        if not TABLE_NAME.search(sp):
            continue
        try:
            with p.open(encoding="utf-8-sig", newline="") as fh:
                rd = csv.DictReader(fh)
                hdr = [c.strip() for c in (rd.fieldnames or [])]
                rows = list(rd)
        except Exception:
            continue
        if not rows:
            continue
        low = {c.lower() for c in hdr}
        hits = [c for c in CAP_COLS if c in low]
        if not hits:
            continue
        out.append((p, hits, rows, hdr))
    return out


def row_place(r):
    g = {}
    for k, v in r.items():
        kk = (k or "").strip().lower()
        if kk in ("record_id", "recordid"):
            g["record_id"] = (v or "").strip()
    return g


def main():
    part, part_terms = load_parts()
    color_terms = dict(COLORS)
    for w in load_colors_extra():
        color_terms.setdefault(w, "其他")
    color_terms = {k: v for k, v in color_terms.items() if len(k) >= 1}
    mat_terms = dict(MATERIALS)
    gaz = load_gazetteer()
    valid_branch = load_valid_branches()
    noise = sorted(set(NOISE_COMPOUNDS), key=len, reverse=True)
    PLACEHOLDER_NEVER_USED = None

    # records-v5 索引
    rec_index = {}
    for r in csv.DictReader(RECORDS.open(encoding="utf-8-sig")):
        rec_index[r["record_id"]] = r

    tables = discover_tables()
    cap_rows = []  # 原始命中
    for path, hits, rows, hdr in tables:
        rel = str(path.relative_to(WS))
        lowhdr = {c.lower(): c for c in hdr}
        for i, r in enumerate(rows, start=2):
            text, col = "", ""
            for c in CAP_COLS:
                if c in lowhdr:
                    v = (r.get(lowhdr[c]) or "").strip()
                    if v:
                        text, col = v, c
                        break
            if not text:
                continue
            cap_rows.append({"rel": rel, "col": col, "line": i, "text": text, "row": r})

    # 归并去重
    groups = defaultdict(lambda: {"rows": [], "files": Counter(), "cols": Counter()})
    dropped_junk = 0
    for c in cap_rows:
        k = norm_key(c["text"])
        if is_junk(k):
            dropped_junk += 1
            continue
        g = groups[k]
        g["rows"].append(c)
        g["files"][c["rel"]] += 1
        g["cols"][c["col"]] += 1

    # 逐条抽取
    cap_recs, elem_recs = [], []
    for idx, (k, g) in enumerate(sorted(groups.items(), key=lambda kv: (-len(kv[1]["rows"]), kv[0])), start=1):
        cid = f"CP{idx:04d}"
        text = g["rows"][0]["text"].strip()
        s = simp(text)

        # 地点 / 支系（取全组里信息最全的一行）
        county = town = village = site = branch = ""
        rec_id = ""
        level = "unattributed"
        for c in g["rows"]:
            r = c["row"]
            rd = rec_index.get((r.get("record_id") or "").strip())
            for kk in ("county", "county_cn"):
                if not county and (r.get(kk) or "").strip():
                    county = r[kk].strip()
            for kk in ("town", "township"):
                if not town and (r.get(kk) or "").strip():
                    town = r[kk].strip()
            if not village and (r.get("village") or "").strip():
                village = r["village"].strip()
            if not site and (r.get("site") or "").strip():
                site = r["site"].strip()
            for kk in ("branch_id", "branch"):
                if not branch and (r.get(kk) or "").strip() in valid_branch:
                    branch = r[kk].strip()
            if not rec_id and (r.get("record_id") or "").strip():
                rec_id = r["record_id"].strip()
            if rd:
                county = county or (rd.get("county") or "").strip()
                town = town or (rd.get("town") or "").strip()
                village = village or (rd.get("village") or "").strip()
                site = site or (rd.get("site") or "").strip()
                branch = branch or (rd.get("branch_id") or "").strip()
                lv = (rd.get("fallback_level") or "").strip()
                if lv and LEVEL_RANK.get(lv, 9) < LEVEL_RANK.get(level, 9):
                    level = lv
        if level == "unattributed":
            if village:
                level = "village"
            elif site:
                level = "site"
            elif town:
                level = "town"
            elif county and county not in ("未注",):
                level = "county"

        # 地名 / 族名 在原文里
        place_hits = sorted({t for t in gaz if t in text}, key=lambda x: -len(x))[:4]
        eth_hits = [e for e in ETHNIC if e in text]
        place_in_cap = "yes" if place_hits else "no"
        eth_in_cap = "yes" if eth_hits else "no"
        other_eth = [e for e in OTHER_ETHNIC if e in text]
        if eth_hits and not other_eth:
            scope = "白族"
        elif eth_hits and other_eth:
            scope = "白族+他族并见"
        elif other_eth:
            scope = "非白族（" + other_eth[0] + "）"
        else:
            scope = "未标族属"
        gate = place_in_cap == "yes" or eth_in_cap == "yes" or level in ("village", "town", "site")
        gate_reason = ("原文有地名" if place_in_cap == "yes" else
                       "原文有族名" if eth_in_cap == "yes" else
                       f"账内落到{ {'village':'村','town':'镇','site':'到场'}.get(level,'') }" if gate else
                       ("仅县名/州名" if level == "county" else "无地名"))

        # ---- 先遮蔽族名/地名/专名，再做部位、材质、颜色、穿法匹配 ----
        base = s
        for w in noise:
            if w in base:
                base = base.replace(w, "□" * len(w))

        # 部位
        p_hits, p_ids, p_generic = [], [], 0
        masked = base
        for term, (pid, gen, tsim) in part_terms:
            if tsim and tsim in masked:
                p_hits.append(term)
                p_ids.append(pid)
                if gen:
                    p_generic = 1
                masked = masked.replace(tsim, "□" * len(tsim))
                elem_recs.append({"caption_id": cid, "element": "部位", "has_word": 1,
                                  "matched_terms": term, "canonical": f"{pid} {part.get(pid,{}).get('name','')}",
                                  "snippet": snippet(text, term)})
        if not p_hits:
            elem_recs.append({"caption_id": cid, "element": "部位", "has_word": 0,
                              "matched_terms": "", "canonical": "", "snippet": ""})

        # 材质（贵金属要上下文；件名里写明的材质另行补记）
        m_hits, m_names = [], []
        for term in sorted(mat_terms, key=len, reverse=True):
            if term not in masked:
                continue
            if term in PRECIOUS_CTX and not re.search(PRECIOUS_CTX[term], masked):
                continue
            m_hits.append(term)
            m_names.append(mat_terms[term][0])
            elem_recs.append({"caption_id": cid, "element": "材质", "has_word": 1,
                              "matched_terms": term, "canonical": mat_terms[term][1],
                              "snippet": snippet(text, term)})
        for term in p_hits:
            emb = EMBEDDED_MATERIAL.get(term)
            if emb and emb not in m_hits:
                m_hits.append(emb)
                m_names.append(mat_terms.get(emb, (emb, ""))[0])
                elem_recs.append({"caption_id": cid, "element": "材质", "has_word": 1,
                                  "matched_terms": emb, "canonical": "件名含材质",
                                  "snippet": snippet(text, term)})
        if not m_hits:
            elem_recs.append({"caption_id": cid, "element": "材质", "has_word": 0,
                              "matched_terms": "", "canonical": "", "snippet": ""})

        # 颜色
        c_hits, c_fam = [], []
        for term in sorted(color_terms, key=len, reverse=True):
            if term in masked:
                c_hits.append(term)
                c_fam.append(color_terms[term])
                elem_recs.append({"caption_id": cid, "element": "颜色", "has_word": 1,
                                  "matched_terms": term, "canonical": color_terms[term],
                                  "snippet": snippet(text, term)})
        if not c_hits:
            elem_recs.append({"caption_id": cid, "element": "颜色", "has_word": 0,
                              "matched_terms": "", "canonical": "", "snippet": ""})

        # 穿法（部位词已遮蔽，避免「围腰」「腰带」「挂巾」里的动词误命中）
        w_hits, w_clo = [], []
        for term in sorted(WEAR_ACTION, key=len, reverse=True):
            if term in masked:
                w_hits.append(term)
                elem_recs.append({"caption_id": cid, "element": "穿法", "has_word": 1,
                                  "matched_terms": term, "canonical": "动作",
                                  "snippet": snippet(text, term)})
        for term in sorted(WEAR_CLOSURE, key=len, reverse=True):
            if term in masked:
                w_clo.append(term)
                elem_recs.append({"caption_id": cid, "element": "穿法", "has_word": 1,
                                  "matched_terms": term, "canonical": "扣合",
                                  "snippet": snippet(text, term)})
        if not w_hits and not w_clo:
            elem_recs.append({"caption_id": cid, "element": "穿法", "has_word": 0,
                              "matched_terms": "", "canonical": "", "snippet": ""})

        P, M, C = bool(p_hits), bool(m_hits), bool(c_hits)
        W = bool(w_hits or w_clo)
        n = sum([P, M, C, W])
        if P and M and C and W:
            tier = "合格（四要素全）"
        elif P and M and C:
            tier = "半合格（部位+材质+颜色）"
        elif P and n >= 3:
            tier = "近合格（部位+另二项，缺一项）"
        else:
            tier = "不合格"

        # 图注来源性质：库内摘述 / 原文题注
        if re.search(r"报道段述|图源|原文无|据.{0,6}报道|摘述|本刊评论|无逐图", text):
            origin = "库内摘述或编者说明"
        else:
            origin = "原文题注"

        cap_recs.append({
            "caption_id": cid, "caption_text": text, "char_len": len(text),
            "dup_rows": len(g["rows"]), "source_n": len(g["files"]),
            "source_files": "|".join(f for f, _ in g["files"].most_common(3)),
            "source_cols": "|".join(c for c, _ in g["cols"].most_common()),
            "record_ids": "|".join(sorted({(c["row"].get("record_id") or "").strip()
                                           for c in g["rows"] if (c["row"].get("record_id") or "").strip()})[:3]),
            "branch_id": branch, "county": norm_county(county),
            "town": town,
            "village": village, "site": site, "ledger_level": level,
            "place_in_caption": place_in_cap, "place_tokens_in_caption": "|".join(place_hits),
            "ethnic_in_caption": eth_in_cap, "ethnic_scope": scope,
            "caption_origin": origin,
            "in_c3": "yes" if gate else "no", "gate_reason": gate_reason,
            "part_hit": int(P), "material_hit": int(M), "color_hit": int(C), "wear_hit": int(W),
            "parts_matched": "|".join(dict.fromkeys(p_ids)),
            "parts_terms": "|".join(dict.fromkeys(p_hits)),
            "part_generic": p_generic,
            "materials_matched": "|".join(dict.fromkeys(m_names)),
            "colors_matched": "|".join(dict.fromkeys(c_hits)),
            "color_families": "|".join(dict.fromkeys(c_fam)),
            "wear_actions": "|".join(dict.fromkeys(w_hits)),
            "wear_closures": "|".join(dict.fromkeys(w_clo)),
            "tier": tier,
            "strict": 0, "publishable": 0,
        })

    # ---------------- 落表 ----------------
    CC = ["caption_id", "caption_text", "char_len", "dup_rows", "source_n", "source_files",
          "source_cols", "record_ids", "branch_id", "county", "town", "village", "site",
          "ledger_level", "place_in_caption", "place_tokens_in_caption", "ethnic_in_caption",
          "ethnic_scope", "caption_origin", "in_c3", "gate_reason"]
    with (HERE / "caption-corpus.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CC, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in cap_recs:
            w.writerow(r)

    EC = ["caption_id", "element", "has_word", "matched_terms", "canonical", "snippet"]
    with (HERE / "elements.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=EC, lineterminator="\n")
        w.writeheader()
        w.writerows(elem_recs)

    QC = ["caption_id", "caption_text", "tier", "part_hit", "material_hit", "color_hit",
          "wear_hit", "parts_matched", "parts_terms", "part_generic", "materials_matched",
          "colors_matched", "color_families", "wear_actions", "wear_closures",
          "branch_id", "county", "ledger_level", "place_in_caption", "ethnic_scope",
          "caption_origin", "in_c3", "gate_reason"]
    with (HERE / "qualified.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=QC, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(cap_recs)

    # by-branch / matrix：只算进③的
    in3 = [r for r in cap_recs if r["in_c3"] == "yes"]
    def bkey(r):
        if r["branch_id"]:
            return r["branch_id"]
        if r["county"] and r["county"] != "未注":
            return "县·" + r["county"]
        return "未注"
    byb = defaultdict(list)
    for r in in3:
        byb[bkey(r)].append(r)

    rows_by = []
    for b, rs in sorted(byb.items(), key=lambda kv: -len(kv[1])):
        cnt = Counter(r["tier"] for r in rs)
        parts = Counter()
        for r in rs:
            if r["tier"] == "合格（四要素全）":
                for p in r["parts_matched"].split("|"):
                    if p:
                        parts[p] += 1
        rows_by.append({
            "branch_id": b,
            "unit_type": "支系" if not b.startswith(("县·", "未注")) else ("县" if b.startswith("县·") else "未注"),
            "county": Counter(r["county"] for r in rs).most_common(1)[0][0],
            "in_c3_captions": len(rs),
            "q4_all4": cnt.get("合格（四要素全）", 0),
            "q3_half": cnt.get("半合格（部位+材质+颜色）", 0),
            "q3_near": cnt.get("近合格（部位+另二项，缺一项）", 0),
            "fail": cnt.get("不合格", 0),
            "q4_rate": round(cnt.get("合格（四要素全）", 0) / len(rs), 4) if rs else 0,
            "parts_with_q4": "|".join(f"{p}({n})" for p, n in parts.most_common()),
            "parts_with_q4_n": len(parts),
        })
    with (HERE / "by-branch.csv").open("w", encoding="utf-8", newline="") as fh:
        cols = ["branch_id", "unit_type", "county", "in_c3_captions", "q4_all4", "q3_half",
                "q3_near", "fail", "q4_rate", "parts_with_q4", "parts_with_q4_n"]
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows_by)

    # ③可判性矩阵：支系 × 37 部件
    mat_rows = []
    for b, rs in sorted(byb.items(), key=lambda kv: -len(kv[1])):
        for pid in sorted(part):
            hitted = [r for r in rs if pid in r["parts_matched"].split("|")]
            if not hitted:
                mat_rows.append({"branch_id": b, "part_id": pid,
                                 "part_name": part[pid]["name"], "part_group": part[pid]["group"],
                                 "mentions": 0, "q4_all4": 0, "q3_half": 0, "q3_near": 0,
                                 "judgeable": "no", "note": "无图注提及"})
                continue
            q4 = sum(1 for r in hitted if r["tier"] == "合格（四要素全）")
            q3 = sum(1 for r in hitted if r["tier"] == "半合格（部位+材质+颜色）")
            qn = sum(1 for r in hitted if r["tier"] == "近合格（部位+另二项，缺一项）")
            mat_rows.append({"branch_id": b, "part_id": pid,
                             "part_name": part[pid]["name"], "part_group": part[pid]["group"],
                             "mentions": len(hitted), "q4_all4": q4, "q3_half": q3,
                             "q3_near": qn, "judgeable": "yes" if q4 else "no",
                             "note": "" if q4 else ("只有件名/半合格，不足四要素" if (q3 or qn) else "不足")})
    with (HERE / "criterion3-matrix.csv").open("w", encoding="utf-8", newline="") as fh:
        cols = ["branch_id", "part_id", "part_name", "part_group", "mentions",
                "q4_all4", "q3_half", "q3_near", "judgeable", "note"]
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(mat_rows)

    # ---------------- 泛述黑名单 ----------------
    texts = [r["caption_text"] for r in cap_recs]
    bl = []
    for ph in BOILERPLATE_SEED:
        hit = [r for r in cap_recs if ph in r["caption_text"]]
        if not hit:
            continue
        bl.append({"phrase": ph, "kind": "人工初表（套话）", "caption_count": len(hit),
                   "in_c3_count": sum(1 for r in hit if r["in_c3"] == "yes"),
                   "example_caption_id": hit[0]["caption_id"],
                   "example_text": hit[0]["caption_text"][:70],
                   "carries_element": "no", "verdict": "排除：不构成证据"})
    # 自动发现：4 字片段，出现在 >=4 条不同图注，且不含任何四要素词
    lex_terms = [t for t, _ in part_terms] + list(mat_terms) + list(color_terms) + WEAR_ACTION + WEAR_CLOSURE
    ngram = Counter()
    for r in cap_recs:
        s = simp(r["caption_text"])
        seen = set()
        for i in range(len(s) - 3):
            g4 = s[i:i + 4]
            if re.fullmatch(r"[\u4e00-\u9fa5]{4}", g4):
                seen.add(g4)
        for g4 in seen:
            ngram[g4] += 1
    cand = [(g, n) for g, n in ngram.items() if n >= 4
            and not any(t in g for t in lex_terms)]
    cand.sort(key=lambda x: -x[1])
    for g, n in cand[:40]:
        hit = [r for r in cap_recs if g in simp(r["caption_text"])]
        bl.append({"phrase": g, "kind": "自动发现（高频无信息片段）", "caption_count": n,
                   "in_c3_count": sum(1 for r in hit if r["in_c3"] == "yes"),
                   "example_caption_id": hit[0]["caption_id"],
                   "example_text": hit[0]["caption_text"][:70],
                   "carries_element": "no", "verdict": "排除：不构成证据"})
    bl.sort(key=lambda x: (x["kind"].startswith("自动"), -x["caption_count"]))
    with (HERE / "blacklist.csv").open("w", encoding="utf-8", newline="") as fh:
        cols = ["phrase", "kind", "caption_count", "in_c3_count", "carries_element",
                "verdict", "example_caption_id", "example_text"]
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(bl)

    # ---------------- summary ----------------
    tiers = Counter(r["tier"] for r in cap_recs)
    tiers3 = Counter(r["tier"] for r in in3)
    zero_parts = []
    for pid in sorted(part):
        if not any(pid in r["parts_matched"].split("|") and r["tier"] == "合格（四要素全）"
                   for r in in3):
            zero_parts.append(f"{pid} {part[pid]['name']}")
    summ = {
        "source_tables": len(tables),
        "source_caption_cells": len(cap_rows),
        "dropped_junk_cells": dropped_junk,
        "corpus_captions": len(cap_recs),
        "in_c3_captions": len(in3),
        "tier_all": dict(tiers),
        "tier_in_c3": dict(tiers3),
        "branches_in_c3": len(byb),
        "ethnic_scope_all": dict(Counter(r["ethnic_scope"] for r in cap_recs)),
        "ethnic_scope_in_c3": dict(Counter(r["ethnic_scope"] for r in in3)),
        "caption_origin_all": dict(Counter(r["caption_origin"] for r in cap_recs)),
        "q4_by_origin": dict(Counter(r["caption_origin"] for r in cap_recs if r["tier"] == "合格（四要素全）")),
        "county_in_c3": dict(Counter(r["county"] for r in in3).most_common()),
        "parts_mentioned_in_c3": len({p for r in in3 for p in r["parts_matched"].split("|") if p}),
        "branches_with_q4": sum(1 for r in rows_by if r["q4_all4"] > 0),
        "q4_total": tiers.get("合格（四要素全）", 0),
        "zero_q4_parts": zero_parts,
        "blacklist_phrases": len(bl),
        "elements_rows": len(elem_recs),
        "net_new_captions": len(cap_recs),
        "net_new_images": 0,
        "strict": 0, "publishable": 0,
        "source_files": [str(p.relative_to(WS)) for p, _, _, _ in tables],
    }
    (HERE / "summary.json").write_text(json.dumps(summ, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in summ.items() if k != "source_files"},
                     ensure_ascii=False, indent=2))
    print("tables:", len(tables))


if __name__ == "__main__":
    main()
