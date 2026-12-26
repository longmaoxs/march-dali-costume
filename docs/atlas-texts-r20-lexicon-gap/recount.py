#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""词表缺口复算：同一套图注、同一套判据，只换材质/颜色词表，看合格数怎么动。

做法（关键：不是另起一套流程，而是复用上游 build_corpus 的全部实现）
  1. 直接 import 上游 atlas-texts-r20-caption-corpus/build_corpus.py，
     用它的 discover_tables / load_parts / simp / norm_key / is_junk / gate 逻辑；
  2. 先跑一遍「基线词表」（= 上游 lexicons.py 原文，一字不改），
     逐条与上游 qualified.csv 比对 part/material/color/wear/tier/in_c3；
     只要有一条不一致就中止——基线不复现，后面的差值就不能信；
  3. 再跑一遍「修订词表」（只加泛称材质「布/呢」+ 公文/量词消歧，颜色补 3 个色名）；
  4. 两遍结果落 recount.csv（逐条 before/after），再派生 by-branch-delta.csv。

口径不变：判据③＝部位＋材质＋颜色＋穿法四项全；地名门槛不动；strict=0、publishable=0；
只用 evidence_grade；本脚本不采新句、不新增图幅，只改词表识别能力。
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WS = ROOT.parent
CORPUS = ROOT / "docs/atlas-texts-r20-caption-corpus"
sys.path.insert(0, str(CORPUS))
import build_corpus as bc            # noqa: E402  复用上游流程
import lexicons as lx                # noqa: E402

# ============================ 修订词表（唯一的改动面）============================

# 泛称材质：有实体所指的料类统称 → 算「材质已写到」
GENERIC_MATERIAL_ADD = {
    "布": ("布", "泛称-布/棉麻织品"),
    "布料": ("布", "泛称-布/棉麻织品"),
    "布匹": ("布", "泛称-布/棉麻织品"),
    "呢": ("呢", "泛称-呢/毛织品"),
    "呢子": ("呢", "泛称-呢/毛织品"),
    "呢料": ("呢", "泛称-呢/毛织品"),
}

# 「布」作量词／公文动词／地名族名用字时的排除串（先遮蔽再匹配）
# 依据：这些词里的「布」不指向某件衣裳的织品材料（逐条见 material-rule.md）
BU_KILL = [
    # 公文／抽象动词：与织品无关
    "发布", "公布", "颁布", "分布", "散布", "布满", "密布", "布置", "布局", "布展",
    "布景", "布告", "布防", "布施", "布设", "布点", "摆布", "布控", "布阵",
    # 地名／族名／馆名用字
    "布依", "布朗",
    # 工艺／行业名（布是对象，不是某件衣裳的料）
    "织布", "布扎", "布艺", "布票", "布谷", "瀑布", "南诏布衣", "布鞋店",
]

# 无实体所指的形容 → 永远不算材质（写进规则，也写进这里，防止后续误加）
MAT_NEVER = ["料子", "好料", "细料", "上料", "面料", "料", "布料子", "材料"]

# 颜色：补 3 个已核实出现在库内的色名（单字色本就在表内，不动）
COLOR_ADD = {"靛": "青", "藏蓝": "蓝", "卡其": "黄"}


def build_lexicons(patched: bool):
    mat = dict(lx.MATERIALS)
    col = dict(lx.COLORS)
    for w in bc.load_colors_extra():
        col.setdefault(w, "其他")
    col = {k: v for k, v in col.items() if len(k) >= 1}
    if patched:
        for k, v in GENERIC_MATERIAL_ADD.items():
            mat[k] = v
        for k, v in COLOR_ADD.items():
            col.setdefault(k, v)
    return mat, col


# ============================ 判读（镜像上游主循环）============================

def judge(text, part_terms, part, mat_terms, color_terms, noise, patched, kill_log):
    s = bc.simp(text)
    base = s
    for w in noise:
        if w in base:
            base = base.replace(w, "□" * len(w))
    if patched:
        for w in BU_KILL:
            if w in base:
                kill_log.append(w)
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

    # 材质
    m_hits, m_names = [], []
    for term in sorted(mat_terms, key=len, reverse=True):
        if term not in masked:
            continue
        if term in lx.PRECIOUS_CTX and not re.search(lx.PRECIOUS_CTX[term], masked):
            continue
        m_hits.append(term)
        m_names.append(mat_terms[term][0])
    for term in p_hits:
        emb = lx.EMBEDDED_MATERIAL.get(term)
        if emb and emb not in m_hits:
            m_hits.append(emb)
            m_names.append(mat_terms.get(emb, (emb, ""))[0])

    # 颜色
    c_hits, c_fam = [], []
    for term in sorted(color_terms, key=len, reverse=True):
        if term in masked:
            c_hits.append(term)
            c_fam.append(color_terms[term])

    # 穿法
    w_hits, w_clo = [], []
    for term in sorted(lx.WEAR_ACTION, key=len, reverse=True):
        if term in masked:
            w_hits.append(term)
    for term in sorted(lx.WEAR_CLOSURE, key=len, reverse=True):
        if term in masked:
            w_clo.append(term)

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
    return {"P": int(P), "M": int(M), "C": int(C), "W": int(W), "tier": tier,
            "parts": "|".join(dict.fromkeys(p_ids)),
            "parts_terms": "|".join(dict.fromkeys(p_hits)),
            "mat_terms": "|".join(dict.fromkeys(m_hits)),
            "mats": "|".join(dict.fromkeys(m_names)),
            "colors": "|".join(dict.fromkeys(c_hits)),
            "wear": "|".join(dict.fromkeys(w_hits + w_clo))}


def main():
    part, part_terms = bc.load_parts()
    noise = sorted(set(lx.NOISE_COMPOUNDS), key=len, reverse=True)
    gaz = bc.load_gazetteer()
    valid_branch = bc.load_valid_branches()
    rec_index = {}
    for r in csv.DictReader(bc.RECORDS.open(encoding="utf-8-sig")):
        rec_index[r["record_id"]] = r
    tables = bc.discover_tables()

    # ---- 归并去重（与上游一致）----
    cap_rows = []
    for path, hits, rows, hdr in tables:
        rel = str(path.relative_to(WS))
        lowhdr = {c.lower(): c for c in hdr}
        for i, r in enumerate(rows, start=2):
            text, col = "", ""
            for c in bc.CAP_COLS:
                if c in lowhdr:
                    v = (r.get(lowhdr[c]) or "").strip()
                    if v:
                        text, col = v, c
                        break
            if text:
                cap_rows.append({"rel": rel, "col": col, "line": i, "text": text, "row": r})

    groups = defaultdict(lambda: {"rows": [], "files": Counter()})
    for c in cap_rows:
        k = bc.norm_key(c["text"])
        if bc.is_junk(k):
            continue
        g = groups[k]
        g["rows"].append(c)
        g["files"][c["rel"]] += 1

    mat_b, col_b = build_lexicons(False)
    mat_p, col_p = build_lexicons(True)

    out = []
    tier_b_all, tier_p_all = Counter(), Counter()
    for idx, (k, g) in enumerate(sorted(groups.items(),
                                        key=lambda kv: (-len(kv[1]["rows"]), kv[0])), start=1):
        cid = f"CP{idx:04d}"
        text = g["rows"][0]["text"].strip()

        # 地点 / 支系（镜像上游）
        county = town = village = site = branch = ""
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
            if rd:
                county = county or (rd.get("county") or "").strip()
                town = town or (rd.get("town") or "").strip()
                village = village or (rd.get("village") or "").strip()
                site = site or (rd.get("site") or "").strip()
                branch = branch or (rd.get("branch_id") or "").strip()
                lv = (rd.get("fallback_level") or "").strip()
                if lv and bc.LEVEL_RANK.get(lv, 9) < bc.LEVEL_RANK.get(level, 9):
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

        place_hits = sorted({t for t in gaz if t in text}, key=lambda x: -len(x))[:4]
        eth_hits = [e for e in bc.ETHNIC if e in text]
        other_eth = [e for e in bc.OTHER_ETHNIC if e in text]
        gate = (place_hits or eth_hits) or level in ("village", "town", "site")

        kill = []
        b = judge(text, part_terms, part, mat_b, col_b, noise, False, kill)
        p = judge(text, part_terms, part, mat_p, col_p, noise, True, kill)

        tier_b_all[b["tier"]] += 1
        tier_p_all[p["tier"]] += 1
        out.append({
            "caption_id": cid, "caption_text": text, "char_len": len(text),
            "source_files": "|".join(f for f, _ in g["files"].most_common(3)),
            "dup_rows": len(g["rows"]),
            "branch_id": branch, "county": bc.norm_county(county), "town": town,
            "village": village, "ledger_level": level,
            "in_c3": "yes" if gate else "no",
            "before_p": b["P"], "before_m": b["M"], "before_c": b["C"], "before_w": b["W"],
            "before_tier": b["tier"],
            "before_parts": b["parts"], "before_parts_terms": b["parts_terms"], "before_mat_terms": b["mat_terms"],
            "before_colors": b["colors"], "before_wear": b["wear"],
            "after_p": p["P"], "after_m": p["M"], "after_c": p["C"], "after_w": p["W"],
            "after_tier": p["tier"],
            "after_parts": p["parts"], "after_parts_terms": p["parts_terms"], "after_mat_terms": p["mat_terms"],
            "after_colors": p["colors"], "after_wear": p["wear"],
            "delta_tier": f"{b['tier']}→{p['tier']}" if b["tier"] != p["tier"] else "",
            "kill_hit": "|".join(sorted(set(kill))) if kill else "",
            "strict": 0, "publishable": 0,
        })

    # ---- 基线复现校验：逐条比上游 qualified.csv ----
    up = {r["caption_id"]: r for r in
          csv.DictReader((CORPUS / "qualified.csv").open(encoding="utf-8"))}
    fail = []
    if len(out) != len(up):
        fail.append(f"条数 {len(out)} != 上游 {len(up)}")
    for r in out:
        u = up.get(r["caption_id"])
        if not u:
            fail.append(f"{r['caption_id']} 上游不存在")
            continue
        if u["caption_text"].strip() != r["caption_text"].strip():
            fail.append(f"{r['caption_id']} 文本不一致")
        for f_ in ("part_hit", "material_hit", "color_hit", "wear_hit"):
            m = {"part_hit": "before_p", "material_hit": "before_m",
                 "color_hit": "before_c", "wear_hit": "before_w"}[f_]
            if str(r[m]) != u[f_]:
                fail.append(f"{r['caption_id']} {f_}: {r[m]} != {u[f_]}")
        if r["before_tier"] != u["tier"]:
            fail.append(f"{r['caption_id']} tier: {r['before_tier']} != {u['tier']}")
        if r["in_c3"] != u["in_c3"]:
            fail.append(f"{r['caption_id']} in_c3 不一致")

    # 颜色栏核对：单字色在表内、非色用法不入
    print("基线复现：", "PASS" if not fail else "FAIL", "|", len(out), "条")
    if fail:
        for f in fail[:20]:
            print("  !", f)
        raise SystemExit(1)

    cols = ["caption_id", "caption_text", "char_len", "source_files", "dup_rows",
            "branch_id", "county", "town", "village", "ledger_level", "in_c3",
            "before_p", "before_m", "before_c", "before_w", "before_tier",
            "before_parts", "before_parts_terms", "before_mat_terms", "before_colors", "before_wear",
            "after_p", "after_m", "after_c", "after_w", "after_tier",
            "after_parts", "after_parts_terms", "after_mat_terms", "after_colors", "after_wear",
            "delta_tier", "kill_hit", "strict", "publishable"]
    with (HERE / "recount.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(out)

    # ---- by-branch-delta ----
    in3b = [r for r in out if r["in_c3"] == "yes"]
    def bkey(r):
        if r["branch_id"]:
            return r["branch_id"]
        if r["county"] and r["county"] != "未注":
            return "县·" + r["county"]
        return "未注"
    bucket = defaultdict(list)
    for r in out:
        bucket[bkey(r)].append(r)
    rows = []
    for b, rs in sorted(bucket.items(), key=lambda kv: -len(kv[1])):
        rs3 = [r for r in rs if r["in_c3"] == "yes"]
        qb = sum(1 for r in rs if r["before_tier"] == "合格（四要素全）")
        qp = sum(1 for r in rs if r["after_tier"] == "合格（四要素全）")
        hb = sum(1 for r in rs if r["before_tier"] == "半合格（部位+材质+颜色）")
        hp = sum(1 for r in rs if r["after_tier"] == "半合格（部位+材质+颜色）")
        nb_ = sum(1 for r in rs if r["before_tier"].startswith("近合格"))
        np_ = sum(1 for r in rs if r["after_tier"].startswith("近合格"))
        new_q = [r for r in rs if r["after_tier"] == "合格（四要素全）"
                 and r["before_tier"] != "合格（四要素全）"]
        lost_q = [r for r in rs if r["before_tier"] == "合格（四要素全）"
                  and r["after_tier"] != "合格（四要素全）"]
        rows.append({
            "branch_id": b,
            "unit_type": "支系" if not b.startswith(("县·", "未注")) else ("县" if b.startswith("县·") else "未注"),
            "county": Counter(r["county"] for r in rs).most_common(1)[0][0],
            "captions": len(rs), "captions_in_c3": len(rs3),
            "q4_before": qb, "q4_after": qp, "q4_delta": qp - qb,
            "half_before": hb, "half_after": hp, "half_delta": hp - hb,
            "near_before": nb_, "near_after": np_, "near_delta": np_ - nb_,
            "new_q4_ids": "|".join(r["caption_id"] for r in new_q),
            "lost_q4_ids": "|".join(r["caption_id"] for r in lost_q),
            "zero_to_qualified": "yes" if (qb == 0 and qp > 0) else "no",
        })
    rows.sort(key=lambda r: (-r["q4_delta"], -r["q4_after"], -r["captions"]))
    cols2 = ["branch_id", "unit_type", "county", "captions", "captions_in_c3",
             "q4_before", "q4_after", "q4_delta", "half_before", "half_after", "half_delta",
             "near_before", "near_after", "near_delta", "new_q4_ids", "lost_q4_ids",
             "zero_to_qualified"]
    with (HERE / "by-branch-delta.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols2, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    # ---- 汇总 ----
    def cnt(rows_, key, val):
        return sum(1 for r in rows_ if r[key] == val)
    in3a = [r for r in out if r["in_c3"] == "yes"]
    new_q = [r for r in out if r["after_tier"] == "合格（四要素全）"
             and r["before_tier"] != "合格（四要素全）"]
    lost_q = [r for r in out if r["before_tier"] == "合格（四要素全）"
              and r["after_tier"] != "合格（四要素全）"]
    bu_caught = [r for r in out if "布" in r["after_mat_terms"].split("|")
                 and "布" not in r["before_mat_terms"].split("|")]
    summ = {
        "corpus_captions": len(out),
        "baseline_reproduced": True,
        "tier_before": dict(tier_b_all),
        "tier_after": dict(tier_p_all),
        "q4_before": tier_b_all.get("合格（四要素全）", 0),
        "q4_after": tier_p_all.get("合格（四要素全）", 0),
        "q4_delta": tier_p_all.get("合格（四要素全）", 0) - tier_b_all.get("合格（四要素全）", 0),
        "half_before": tier_b_all.get("半合格（部位+材质+颜色）", 0),
        "half_after": tier_p_all.get("半合格（部位+材质+颜色）", 0),
        "near_before": tier_b_all.get("近合格（部位+另二项，缺一项）", 0),
        "near_after": tier_p_all.get("近合格（部位+另二项，缺一项）", 0),
        "fail_before": tier_b_all.get("不合格", 0),
        "fail_after": tier_p_all.get("不合格", 0),
        "q4_in_c3_before": sum(1 for r in in3b if r["before_tier"] == "合格（四要素全）"),
        "q4_in_c3_after": sum(1 for r in in3a if r["after_tier"] == "合格（四要素全）"),
        "new_qualified_ids": [r["caption_id"] for r in new_q],
        "lost_qualified_ids": [r["caption_id"] for r in lost_q],
        "new_half_ids": [r["caption_id"] for r in out
                         if r["after_tier"] == "半合格（部位+材质+颜色）"
                         and r["before_tier"] != "半合格（部位+材质+颜色）"],
        "material_word_newly_caught": len(bu_caught),
        "branches_in_c3": len({bkey(r) for r in in3a}),
        "branches_zero_to_qualified": sum(1 for r in rows if r["zero_to_qualified"] == "yes"),
        "branches_with_q4_before": sum(1 for r in rows if r["q4_before"] > 0),
        "branches_with_q4_after": sum(1 for r in rows if r["q4_after"] > 0),
        "strict": 0, "publishable": 0, "net_new_images": 0,
    }
    # 「布」用字审计：总出现 / 被语义排除 / 计为材质
    bu_tot = bu_kill = bu_acc = 0
    kill_by_word = Counter()
    for r in out:
        t = bc.simp(r["caption_text"])
        bu_tot += t.count("布")
        m = t
        for w in noise:
            m = m.replace(w, "□" * len(w))
        for w in BU_KILL:
            n = m.count(w)
            if n:
                kill_by_word[w] += n
                bu_kill += n
                m = m.replace(w, "□" * len(w))
        bu_acc += m.count("布")
    summ["bu_occurrences_total"] = bu_tot
    summ["bu_occurrences_excluded"] = bu_kill
    summ["bu_occurrences_as_material"] = bu_acc
    summ["bu_excluded_by_word"] = dict(kill_by_word.most_common())
    summ["captions_with_bu_material"] = sum(
        1 for r in out if "布" in r["after_mat_terms"].split("|"))
    summ["captions_with_bu_material_before"] = sum(
        1 for r in out if "布" in r["before_mat_terms"].split("|"))
    # 与上一轮（near-miss 补句）对账：那条补句不在词表口径内，须单列
    nm = json.loads((ROOT / "docs/atlas-texts-r20-near-miss/summary.json")
                    .read_text(encoding="utf-8"))
    assert nm["patched_ids"] == ["CP0053"], nm["patched_ids"]
    assert nm["q4_after"] == tier_b_all.get("合格（四要素全）", 0) + 1, nm["q4_after"]
    summ["near_miss_patch"] = {"ids": nm["patched_ids"], "q4_after_patch": nm["q4_after"],
                               "note": "CP0053 是抄录截短修复（补句），不属词表口径"}
    summ["q4_live_before"] = nm["q4_after"]
    def parts_cov(tier_key, parts_key):
        s_ = set()
        for r in out:
            if r[tier_key] == "合格（四要素全）":
                for p_ in r[parts_key].split("|"):
                    if p_:
                        s_.add(p_)
        return s_
    cov_b = parts_cov("before_tier", "after_parts")
    cov_a = parts_cov("after_tier", "after_parts")
    summ["parts_with_q4_before"] = len(cov_b)
    summ["parts_with_q4_after"] = len(cov_a)
    summ["parts_newly_covered"] = sorted(cov_a - cov_b)
    summ["zero_parts_before_n"] = len(part) - len(cov_b)
    summ["zero_parts_after_n"] = len(part) - len(cov_a)
    summ["pos_drift_note"] = "before/after 的部件 id 取同一次判读（after_parts），只随四要素齐否变档"

    summ["q4_live_after"] = nm["q4_after"] + summ["q4_delta"]
    (HERE / "summary.json").write_text(
        json.dumps(summ, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summ, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
