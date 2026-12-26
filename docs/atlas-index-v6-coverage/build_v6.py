#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""atlas-index-v6-coverage 构建脚本：按 r20 账面三栏口径重算覆盖矩阵。

原则
- v5 全目录只读：records-v5.csv / coverage-v5.csv / locations-v5.csv / gaps-priority-v5.csv
  / saturage.md / summary.json 一律不改；v5-closure 与 atlas-ledger-audit-r20 也只读。
- 原始 records 不改：records-v6.csv 是 records-v5 的派生表（逐行照抄 + 追加族属四列），
  行数、行序、record_id 与 v5 完全一致。
- 矩阵口径从 v5 的「counted=1」换成「counted_bai=1」：只有白族可用进矩阵，
  工艺参照与他族或未注一律不进。
- 落位、场合、年龄、视角四轴照 v5 不动；cell 宇宙（72,352 格）照 coverage-v5.csv 不动，
  所以 v5/v6 逐格可比。
- 净新只算真正新增的记录：本轮净新 0（无新图、无新地点）。
- strict 与 publishable 一律 0，只用 evidence_grade。
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                       # atlas-index-r2
OUT = HERE

V5 = ROOT / "docs" / "atlas-index-v5-coverage"
AUDIT = ROOT / "docs" / "atlas-ledger-audit-r20"
CLOSURE = ROOT / "docs" / "atlas-index-v5-closure"

# 三栏
BAI, REF, OTHER = "白族可用", "工艺参照", "他族或未注"
BUCKET_ORDER = [BAI, REF, OTHER]

LAYERS = [("village", "村"), ("town", "镇"), ("county", "县/州外"), ("site", "场合场地")]


def read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore",
                           lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def num(x, default=0) -> int:
    try:
        return int(float(str(x).strip() or default))
    except (TypeError, ValueError):
        return default


def cell_key(r: dict) -> tuple:
    return (r["location_key"], r["occasion"], r["age_band"], r["angle"])


# ------------------------------------------------------------------ 读取
def load() -> dict:
    records_all = read_csv(V5 / "records-v5.csv")
    counted = [r for r in records_all if r["counted"] == "1"]
    net = read_csv(AUDIT / "net-after.csv")
    cov5 = read_csv(V5 / "coverage-v5.csv")
    loc5 = read_csv(V5 / "locations-v5.csv")
    gaps5 = read_csv(V5 / "gaps-priority-v5.csv")
    closure = read_csv(CLOSURE / "closure-class.csv")
    audit_rows = {}
    for f in ("rb02-audit.csv", "rb04-audit.csv", "rb05-audit.csv", "rb06-audit.csv"):
        for r in read_csv(AUDIT / f):
            audit_rows.setdefault(r["record_id"], []).append((f.split("-")[0].upper(), r))
    audit_summary = json.loads((AUDIT / "summary.json").read_text(encoding="utf-8"))
    return dict(records_all=records_all, counted=counted, net=net, cov5=cov5,
                loc5=loc5, gaps5=gaps5, closure=closure, audit_rows=audit_rows,
                audit_summary=audit_summary)


def check_join(counted: list[dict], net: list[dict]) -> None:
    """net-after 是 records-v5 中 counted=1 的子集，且逐行同序。

    v5 有 11 个重复 record_id（R16-001..010 等，两条不同影像撞了同一个 ID），
    所以只能用「位置 + round + lane + 落位」四重对齐，不能按 record_id 建字典。
    """
    assert len(counted) == len(net), f"counted {len(counted)} != net {len(net)}"
    for i, (a, b) in enumerate(zip(counted, net)):
        assert a["record_id"] == b["record_id"], (i, a["record_id"], b["record_id"])
        assert a["round"] == b["round"] and a["lane"] == b["lane"], (i, "round/lane")
        assert (a["county"], a["town"], a["village"], a["fallback_level"]) == (
            b["county"], b["town"], b["village"], b["fallback_level"]), (i, "place")


# ------------------------------------------------------------------ 主体
def build() -> dict:
    d = load()
    records_all, counted, net = d["records_all"], d["counted"], d["net"]
    check_join(counted, net)

    # --- 行级身份：row_uid（record_id 有重复，必须加位置序号）
    seen = collections.Counter()
    all_uids = []
    for r in records_all:
        seen[r["record_id"]] += 1
        all_uids.append(f"{r['record_id']}#{seen[r['record_id']]}")
    counted_seen = collections.Counter()
    counted_uids = []
    for r in counted:
        counted_seen[r["record_id"]] += 1
        counted_uids.append(f"{r['record_id']}#{counted_seen[r['record_id']]}")

    # --- 族属四列：counted 行走 net-after，未计入行走审计表（若有）
    net_by_idx = list(zip(counted, net, counted_uids))

    rec_v6 = []
    uid_to_net = {}
    for i, r in enumerate(records_all):
        uid = all_uids[i]
        row = dict(r, row_uid=uid)
        rec_v6.append(row)
    # 按 row_uid 回填 counted 行
    net_by_uid = {uid: (a, b) for a, b, uid in net_by_idx}
    for row in rec_v6:
        hit = net_by_uid.get(row["row_uid"])
        if hit:
            a, b = hit
            _bkt = b["bucket_after"]
            if b["counted_bai_after"] != "1" and _bkt.startswith(BAI):
                # 审计判白族、但因 dup_of/源账不计而未重复计入：列而不计
                _bkt = _bkt + "（列而不计）"
            row.update(dict(
                ethnic_tier=b["ethnic_tier"],
                ethnic_tier_label=b["ethnic_tier_label"],
                ethnic_basis=b["bucket_note"],
                audit_bucket=b["bucket_after"],
                ethnic_bucket=_bkt,
                counted_bai=b["counted_bai_after"],
                matrix_state=b["matrix_after"],
                readmitted_1947="yes" if (b["counted_bai_after"] == "1"
                                          and a["kind"] == "museum-object") else "no",
                audit_note="",
            ))
            uid_to_net[row["row_uid"]] = (a, b)
        else:
            # counted=0：族属判读取自审计表（若有），但不入账
            verdict = ""
            note = "v5 counted=0（重复项或源账标不计），本轮不计入、不新增净新"
            for batch, ar in d["audit_rows"].get(row["record_id"], []):
                if ar.get("counted_now") == "0":
                    verdict = ar.get("bucket", "")
                    dup = row.get("dup_of", "")
                    if dup:
                        note = f"审计判{verdict}，但为重复项（dup_of={dup}），不计入矩阵；若采信将加格"
                    break
            tier = ""
            for batch, ar in d["audit_rows"].get(row["record_id"], []):
                if ar.get("counted_now") == "0":
                    tier = ar.get("ethnic_tier", "")
                    break
            row.update(dict(
                ethnic_tier=tier, ethnic_tier_label="", ethnic_basis="",
                audit_bucket="", ethnic_bucket="不计入",
                counted_bai="0", matrix_state="不入格", readmitted_1947="no",
                audit_note=(f"审计逐行判为「{verdict}」，但该条 v5 counted=0，不进三栏；" + note)
                if verdict else note,
            ))

    # --- 单元格账
    cov5 = d["cov5"]
    cell5 = {cell_key(c): c for c in cov5}
    assert len(cell5) == len(cov5), "coverage-v5 有重复 cell 键"
    v6 = collections.Counter()
    v6_wo_readmit = collections.Counter()
    cell_recs = collections.defaultdict(lambda: collections.Counter())
    cell_rec_ids = collections.defaultdict(list)
    for uid, (a, b) in uid_to_net.items():
        k = cell_key(a)
        cell_recs[k][b["bucket_after"]] += 1
        if b["counted_bai_after"] == "1":
            cell_rec_ids[k].append(a["record_id"])
            if a["location_key"] == "未注|||":
                continue
            v6[k] += 1
            if a["kind"] != "museum-object":
                v6_wo_readmit[k] += 1
    # v5 逐格数（直接用 coverage-v5 的 net_new_count，已核与记录重算一致）
    v5_count = {k: num(c["net_new_count"]) for k, c in cell5.items()}
    assert sum(1 for v in v5_count.values() if v > 0) == 480, "v5 filled 应为 480"
    assert sum(v5_count.values()) == 1915, "v5 入格单元应为 1915"

    cov6 = []
    for k, c in cell5.items():
        n5, n6 = v5_count[k], v6.get(k, 0)
        assert n6 <= n5, f"v6 不得多于 v5: {k} {n5}->{n6}"
        if n5 and not n6:
            state = "归零"
        elif n6 and n6 < n5:
            state = "缩小"
        elif n5:
            state = "持平"
        else:
            state = "空"
        cov6.append(dict(
            county=c["county"], town=c["town"], village=c["village"], site=c["site"],
            location_key=c["location_key"], fallback_level=c["fallback_level"],
            out_of_prefecture=c["out_of_prefecture"], occasion=c["occasion"],
            age_band=c["age_band"], angle=c["angle"],
            net_new_count=n6, net_new_count_v5=n5, delta=n6 - n5,
            net_new_r20=c["net_new_r20"], net_new_r20_v5=c["net_new_r20"],
            grade_A=0, grade_B=0, grade_C=0, grade_D=0,
            rounds=c["rounds"],
            cell_state="filled" if n6 else "zero",
            cell_state_v5=c["cell_state"], state_change=state,
            bai_share=round(100 * n6 / n5, 1) if n5 else 0,
        ))
    # grade 列按 v6 口径重算
    grade_of = {k: collections.Counter() for k in cell5}
    for uid, (a, b) in uid_to_net.items():
        if b["counted_bai_after"] == "1" and a["location_key"] != "未注|||":
            grade_of[cell_key(a)][a["grade"] or "unrated"] += 1
    for c in cov6:
        g = grade_of[cell_key(c)]
        c["grade_A"], c["grade_B"] = g.get("A", 0), g.get("B", 0)
        c["grade_C"], c["grade_D"] = g.get("C", 0), g.get("D", 0)
    cov6.sort(key=lambda x: (x["county"], x["town"], x["village"], x["site"],
                             x["occasion"], x["age_band"], x["angle"]))

    # --- 分层统计
    def layer_stats(table):
        tot, fil = collections.Counter(), collections.Counter()
        for c in table:
            L = c["fallback_level"]
            tot[L] += 1
            if num(c.get("net_new_count")):
                fil[L] += 1
        return tot, fil

    tot6, fil6 = layer_stats(cov6)
    tot5, fil5 = layer_stats(cov5)
    # 县内 / 州外 拆开（v5 把两者并成「县/州外」一栏）
    split = collections.defaultdict(lambda: [0, 0, 0])   # den, filled_v5, filled_v6
    for c in cov6:
        L = c["fallback_level"]
        key = L
        if L == "county":
            key = "county_out" if c["out_of_prefecture"] == "yes" else "county_in"
        split[key][0] += 1
        if num(c["net_new_count_v5"]):
            split[key][1] += 1
        if num(c["net_new_count"]):
            split[key][2] += 1

    # --- 地点
    cov_by_loc = collections.defaultdict(list)
    for c in cov6:
        cov_by_loc[c["location_key"]].append(c)
    loc_rows = []
    for L in d["loc5"]:
        k = L["location_key"]
        cells = cov_by_loc.get(k, [])
        f5 = sum(1 for c in cells if num(c["net_new_count_v5"]))
        f6 = sum(1 for c in cells if num(c["net_new_count"]))
        g = collections.Counter()
        for c in cells:
            g["A"] += num(c["grade_A"]); g["B"] += num(c["grade_B"])
            g["C"] += num(c["grade_C"]); g["D"] += num(c["grade_D"])
        blocks5 = {(c["occasion"]) for c in cells if num(c["net_new_count_v5"])}
        blocks6 = {(c["occasion"]) for c in cells if num(c["net_new_count"])}
        loc_rows.append(dict(
            county=L["county"], town=L["town"], village=L["village"], site=L["site"],
            fallback_level=L["fallback_level"], location_key=k,
            out_of_prefecture=L["out_of_prefecture"],
            images_v5=sum(num(c["net_new_count_v5"]) for c in cells),
            images_v6=sum(num(c["net_new_count"]) for c in cells),
            images_bai=sum(num(c["net_new_count"]) for c in cells),
            cells_evidenced_v5=f5, cells_evidenced_v6=f6, cells_delta=f6 - f5,
            blocks_v5=len(blocks5), blocks_v6=len(blocks6),
            grade_A=g["A"], grade_B=g["B"], grade_C=g["C"], grade_D=g["D"],
            registered_in=L.get("registered_in", ""), zero_target=L.get("zero_target", ""),
        ))

    # --- 掉格明细
    dropped = []
    for c in cov6:
        if c["state_change"] not in ("归零", "缩小"):
            continue
        k = cell_key(c)
        cnt = cell_recs[k]
        ref_n, other_n = cnt.get(REF, 0), cnt.get(OTHER, 0)
        pulled = "工艺参照" if ref_n and not other_n else (
            "他族或未注" if other_n and not ref_n else "工艺参照＋他族或未注" if ref_n and other_n else "未注")
        kept = num(c["net_new_count"])
        dropped.append(dict(
            county=c["county"], town=c["town"], village=c["village"], site=c["site"],
            location_key=c["location_key"], fallback_level=c["fallback_level"],
            out_of_prefecture=c["out_of_prefecture"], occasion=c["occasion"],
            age_band=c["age_band"], angle=c["angle"],
            v5_count=num(c["net_new_count_v5"]), v6_count=kept,
            delta=kept - num(c["net_new_count_v5"]),
            state=c["state_change"], pulled_by=pulled,
            ref_n=ref_n, other_n=other_n, bai_lost=num(c["net_new_count_v5"]) - ref_n - other_n - kept,
            record_ids=";".join(cell_rec_ids[k][:12]),
            note=("该格全部记录被判进非白族栏，格归零" if c["state_change"] == "归零"
                  else f"该格 {ref_n} 条工艺参照 / {other_n} 条他族或未注被抽走，剩 {kept} 条白族可用"),
        ))
    dropped.sort(key=lambda x: (x["state"] != "归零", -abs(x["delta"]), x["county"], x["location_key"]))

    # --- 改判救回
    recovered = []
    hypoth = []
    readmit_keys = collections.defaultdict(list)
    for uid, (a, b) in uid_to_net.items():
        if b["counted_bai_after"] == "1" and a["kind"] == "museum-object":
            readmit_keys[cell_key(a)].append(a["record_id"])
    batch_of = {}
    for rid, items in d["audit_rows"].items():
        batch_of[rid] = sorted({b for b, _ in items})
    for c in cov6:
        k = cell_key(c)
        if num(c["net_new_count"]) == 0:
            continue
        n6 = num(c["net_new_count"])
        wo = v6_wo_readmit.get(k, 0)
        if wo < n6:
            rec_ids = readmit_keys.get(k, [])
            batches = collections.Counter()
            audited = 0
            for rid in rec_ids:
                bs = batch_of.get(rid)
                if bs:
                    audited += 1
                    for b in bs:
                        batches[b] += 1
                else:
                    batches["非四批复核（原有依据）"] += 1
            recovered.append(dict(
                county=c["county"], town=c["town"], village=c["village"], site=c["site"],
                location_key=c["location_key"], fallback_level=c["fallback_level"],
                occasion=c["occasion"], age_band=c["age_band"], angle=c["angle"],
                v5_count=num(c["net_new_count_v5"]), v6_count=n6,
                v6_without_readmit=wo,
                recovered_n=n6 - wo,
                rescue_type="完全救回（去掉改判件后归零）" if wo == 0 else "部分救回（改判件只补一部分）",
                batches=";".join(f"{b}:{n}" for b, n in sorted(batches.items())),
                readmit_source=("审计逐行判回" if audited and audited == len(rec_ids)
                                else "审计逐行判回＋1947 一刀切误排" if audited
                                else "1947 一刀切误排（原有明写/车道字段依据）"),
                record_ids=";".join(rec_ids),
                admitted="yes",
                note="1947 口径把全部馆藏器物一刀切掉；本格靠馆方明写白族的器物撑着",
            ))
    recovered.sort(key=lambda x: (x["rescue_type"].startswith("部分"), x["county"], x["location_key"]))
    # 审计判白族可用、但因重复未采信的（RB05 14 件）
    for rid, items in d["audit_rows"].items():
        for b, ar in items:
            if ar.get("counted_now") == "0" and ar.get("counted_after_bai") == "1":
                row = next((r for r in records_all if r["record_id"] == rid), None)
                if not row:
                    continue
                hypoth.append(dict(
                    county=row["county"], town=row["town"], village=row["village"],
                    site=row["site"], location_key=row["location_key"],
                    fallback_level=row["fallback_level"], occasion=row["occasion"],
                    age_band=row["age_band"], angle=row["angle"],
                    v5_count=0, v6_count=0, v6_without_readmit=0, recovered_n=0,
                    rescue_type="未采信（重复项）",
                    batches=b, record_ids=rid, admitted="no",
                    note=(f"审计判白族可用，但 v5 counted=0、dup_of={row['dup_of']}；"
                          f"同一张图已由 {row['dup_of']} 计过，采信即重复计数")
                         if row["dup_of"] else
                         ("审计判白族可用，但 v5 counted=0 且 dup_of 为空——源账标 net_new=no（计数口径不计），"
                          "本轮不推翻源账口径，列而不计"),
                ))
    recovered_all = recovered + hypoth

    # --- 三栏与入格
    bucket = collections.Counter()
    tier = collections.Counter()
    for uid, (a, b) in uid_to_net.items():
        bucket[b["bucket_after"]] += 1
        if b["bucket_after"].startswith(BAI):
            tier["明写" if b["bucket_after"] == BAI else "推定"] += 1
    assert sum(bucket.values()) == 2286
    bai_total = bucket[BAI] + bucket[BAI + "（推定）"]
    bai_matrix = sum(v6.values())
    bai_unattr = bai_total - bai_matrix

    # --- 县分布
    county = collections.defaultdict(collections.Counter)
    for uid, (a, b) in uid_to_net.items():
        county[a["county"]][b["bucket_after"]] += 1
        county[a["county"]]["all"] += 1

    # --- 场合分布
    occ = collections.defaultdict(collections.Counter)
    for uid, (a, b) in uid_to_net.items():
        occ[a["occasion"]]["v5"] += 1
        if b["counted_bai_after"] == "1":
            occ[a["occasion"]]["v6"] += 1

    # --- 缺口表
    gaps6 = build_gaps(d, v6, cov6)

    # --- 核心村饱和
    core = core_stats(d, cov6, loc_rows)

    # --- no_source 复核
    nosrc = nosource_stats(d, v6)

    res = dict(
        records_all=records_all, rec_v6=rec_v6, counted=counted, net=net,
        cov6=cov6, loc_rows=loc_rows, dropped=dropped,
        recovered=recovered, recovered_all=recovered_all,
        bucket=bucket, tier=tier, bai_total=bai_total, bai_matrix=bai_matrix,
        bai_unattr=bai_unattr, county=county, occ=occ,
        tot5=tot5, fil5=fil5, tot6=tot6, fil6=fil6, split=split,
        gaps6=gaps6, core=core, nosrc=nosrc,
        v5_count=v5_count, v6_count=dict(v6),
    )
    res["stats"] = stats(res)
    return res


def build_gaps(d: dict, v6: collections.Counter, cov6: list[dict]) -> list[dict]:
    """按 v6 可用口径重算缺口块的图量与分值（块集合由 v5 决定，不增不减）。"""
    counted, net = d["counted"], d["net"]
    bai = [(a, b) for a, b in zip(counted, net) if b["counted_bai_after"] == "1"]
    v_total = collections.Counter(a["location_key"] for a, b in bai)
    v_occ = collections.Counter((a["location_key"], a["occasion"]) for a, b in bai)
    v4_occ = collections.Counter((a["location_key"], a["occasion"]) for a, b in bai
                                 if not a["round"].startswith("R20"))
    clo = {(c["location_key"], c["occasion"]): c for c in d["closure"]}
    out = []
    for g in d["gaps5"]:
        k, o = g["location_key"], g["occasion"]
        tot = v_total.get(k, 0)
        thin = 10 if tot == 0 else (5 if tot <= 3 else 0)
        row = dict(g)
        row["village_images_total_v5"] = g["village_images_total"]
        row["village_images_total"] = tot
        row["thin_bonus_v5"] = g["thin_bonus"]
        row["thin_bonus"] = thin
        row["images_v4_v5"] = g["images_v4"]
        row["images_r20_v5"] = g["images_r20"]
        row["images_v4"] = v4_occ.get((k, o), 0)
        row["images_r20"] = v_occ.get((k, o), 0) - v4_occ.get((k, o), 0)
        row["has_bai_image"] = "yes" if v_occ.get((k, o), 0) else "no"
        if g["gap_state"] == "actionable":
            base = num(g["priority_score"])
            score = base - num(g["thin_bonus"]) + thin
            row["priority_score_v6"] = score
            row["priority_tier_v6"] = ("P1" if score >= 60 else "P2" if score >= 40
                                       else "P3" if score >= 20 else "P4")
            row["score_delta"] = score - base
            row["tier_change"] = ("不变" if row["priority_tier_v6"] == g["priority_tier"]
                                  else f"{g['priority_tier']}→{row['priority_tier_v6']}")
        else:
            row["priority_score_v6"] = ""
            row["priority_tier_v6"] = ""
            row["score_delta"] = ""
            row["tier_change"] = ""
        c = clo.get((k, o))
        row["closure_cls"] = c["cls"] if c else ""
        row["closure_reco"] = c["recommendation"] if c else ""
        row["closure_strength"] = c["basis_strength"] if c else ""
        if c:
            if c["recommendation"] == "关格":
                verdict = "关格（不变）"
            elif c["recommendation"] == "留观":
                verdict = "留观（不变）"
            else:
                verdict = "待核（不变）"
        else:
            verdict = "未进关格表"
        row["verdict_v6"] = verdict
        out.append(row)
    # 重排名次
    act = [r for r in out if r["gap_state"] == "actionable"]
    act.sort(key=lambda g: (-num(g["priority_score_v6"]), -int(g["core"] == "yes"),
                            -num(g["lit_count"]), num(g["village_images_total"]),
                            g["county"], g["village"], g["occasion"]))
    for i, g in enumerate(act, 1):
        g["priority_rank_v6"] = i
        old = num(g["priority_rank"])
        g["rank_change"] = i - old if old else ""
    for g in out:
        if g["gap_state"] != "actionable":
            g["priority_rank_v6"] = ""
            g["rank_change"] = ""
    return out


def core_stats(d: dict, cov6: list[dict], loc_rows: list[dict]) -> dict:
    import importlib.util
    V4 = ROOT / "docs" / "atlas-index-v4-coverage" / "build_report.py"
    spec = importlib.util.spec_from_file_location("v4build", V4)
    v4 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v4)
    core = set(v4.CORE_VILLAGES)
    rows = [r for r in loc_rows if r["fallback_level"] == "village" and r["village"] in core]
    cells = [c for c in cov6 if c["fallback_level"] == "village" and c["village"] in core]
    f5 = sum(1 for c in cells if num(c["net_new_count_v5"]))
    f6 = sum(1 for c in cells if num(c["net_new_count"]))
    empty6 = [r for r in rows if r["images_bai"] == 0]
    allv = [r for r in loc_rows if r["fallback_level"] == "village"]
    return dict(
        core_registered=len(rows), core_cells=len(cells),
        core_fill5=f5, core_fill6=f6,
        core_rate5=round(100 * f5 / len(cells), 2) if cells else 0,
        core_rate6=round(100 * f6 / len(cells), 2) if cells else 0,
        core_empty6=len(empty6), core_empty_names=[r["village"] for r in empty6],
        villages_total=len(allv),
        villages_empty6=len([r for r in allv if r["images_bai"] == 0]),
        villages_empty5=len([r for r in allv if r["images_v5"] == 0]),
        villages_face6=sum(1 for r in allv if r["images_bai"] > 0),
    )


def nosource_stats(d: dict, v6: collections.Counter) -> dict:
    import importlib.util
    spec = importlib.util.spec_from_file_location("v5b", V5 / "build_v5.py")
    v5b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v5b)
    bai_blocks = set()
    cnt_blocks = set()
    for a, b in zip(d["counted"], d["net"]):
        k = (a["county"], a["town"], a["village"], a["occasion"])
        if a["location_key"] != "未注|||":
            cnt_blocks.add(k)
        if b["counted_bai_after"] == "1":
            bai_blocks.add(k)
    rows = []
    for lane, rel, m in v5b.GAP_SOURCES:
        p = v5b.WS / rel
        if not p.exists():
            continue
        for r in v5b.read_csv(p):
            st = v5b.clean(r.get(m.get("status", ""), "")) if m.get("status") else ""
            place = v5b.clean(r.get(m.get("place", ""), "")) if m.get("place") else ""
            if place:
                head = v5b.re.split(r"[·•]", place)
                c, t, v, _ = v5b.parse_loc(head[0])
                ot = head[1] if len(head) > 1 else ""
            else:
                c = v5b.clean(r.get(m.get("county", ""), ""))
                t = v5b.clean(r.get(m.get("town", ""), ""))
                v = v5b.clean(r.get(m.get("village", ""), ""))
                v = "" if v in ("—", "未注", "-") else v
                ot = v5b.clean(r.get(m.get("occasion", ""), ""))
            o, _ = v5b.map_occasion(ot)
            rows.append(dict(lane=lane, status=st, loc=(c, t, v, o)))
    att = len(rows)
    status_filled = sum(1 for r in rows if r["status"] not in v5b.NO_SOURCE_STATES)
    still = sum(1 for r in rows
                if r["status"] not in v5b.NO_SOURCE_STATES and r["loc"] in bai_blocks)
    return dict(attempts=att, status_filled=status_filled,
                status_no_source=att - status_filled,
                filled_v6=still, no_source_v6=att - still,
                no_source_rate_v6=round(100 * (att - still) / att, 1),
                no_source_rate_v5=round(100 * (att - status_filled) / att, 1),
                by_lane=dict(collections.Counter(r["lane"] for r in rows)))


def stats(res: dict) -> dict:
    cov6 = res["cov6"]
    tot, fil = res["tot6"], res["fil6"]
    fill = {L: [fil.get(L, 0), tot.get(L, 0),
                round(100 * fil.get(L, 0) / tot.get(L, 0), 2) if tot.get(L) else 0]
            for L, _ in LAYERS}
    fill5 = {L: [res["fil5"].get(L, 0), res["tot5"].get(L, 0),
                 round(100 * res["fil5"].get(L, 0) / res["tot5"].get(L, 0), 2) if res["tot5"].get(L) else 0]
             for L, _ in LAYERS}
    split = {k: [v[0], v[1], round(100 * v[1] / v[0], 2) if v[0] else 0,
                 v[2], round(100 * v[2] / v[0], 2) if v[0] else 0]
             for k, v in res["split"].items()}
    b = res["bucket"]
    zeroed = [c for c in cov6 if c["state_change"] == "归零"]
    shrunk = [c for c in cov6 if c["state_change"] == "缩小"]
    gaps = res["gaps6"]
    act = [g for g in gaps if g["gap_state"] == "actionable"]
    tier = collections.Counter(g["priority_tier_v6"] for g in act)
    reco = collections.Counter(g["verdict_v6"] for g in gaps)
    return dict(
        built_from=dict(
            records_v5="docs/atlas-index-v5-coverage/records-v5.csv",
            coverage_v5="docs/atlas-index-v5-coverage/coverage-v5.csv",
            locations_v5="docs/atlas-index-v5-coverage/locations-v5.csv",
            gaps_v5="docs/atlas-index-v5-coverage/gaps-priority-v5.csv",
            net_after="docs/atlas-ledger-audit-r20/net-after.csv",
            audit=["rb02-audit.csv", "rb04-audit.csv", "rb05-audit.csv", "rb06-audit.csv"],
            closure="docs/atlas-index-v5-closure/closure-class.csv",
        ),
        records_total=len(res["rec_v6"]),
        records_counted=sum(1 for r in res["rec_v6"] if r["counted"] == "1"),
        records_not_counted=sum(1 for r in res["rec_v6"] if r["counted"] != "1"),
        net_new=0,
        bucket=dict(b),
        bucket_bai=b["白族可用"] + b["白族可用（推定）"],
        bai_written=b["白族可用"], bai_inferred=b["白族可用（推定）"],
        bai_total=res["bai_total"], bai_matrix=res["bai_matrix"],
        bai_unattributed=res["bai_unattr"],
        v5_headline_bai=1947, v5_counted=2286, v5_museum=339,
        cells_total=len(cov6), cells_evidence=sum(1 for c in cov6 if num(c["net_new_count"])),
        cells_evidence_v5=sum(1 for c in cov6 if num(c["net_new_count_v5"])),
        units_in_matrix=sum(num(c["net_new_count"]) for c in cov6),
        units_in_matrix_v5=sum(num(c["net_new_count_v5"]) for c in cov6),
        cells_zeroed=len(zeroed), cells_shrunk=len(shrunk),
        cells_zeroed_county=sum(1 for c in zeroed if c["fallback_level"] == "county"),
        cells_zeroed_town=sum(1 for c in zeroed if c["fallback_level"] == "town"),
        cells_zeroed_village=sum(1 for c in zeroed if c["fallback_level"] == "village"),
        cells_shrunk_county=sum(1 for c in shrunk if c["fallback_level"] == "county"),
        cells_shrunk_town=sum(1 for c in shrunk if c["fallback_level"] == "town"),
        cells_shrunk_village=sum(1 for c in shrunk if c["fallback_level"] == "village"),
        cells_shrunk_site=sum(1 for c in shrunk if c["fallback_level"] == "site"),
        locations=len(res["loc_rows"]),
        fill=fill, fill_v5=fill5, split=split,
        recovered_cells=len([c for c in res["recovered"]]),
        recovered_full=len([c for c in res["recovered"] if c["rescue_type"].startswith("完全")]),
        recovered_partial=len([c for c in res["recovered"] if c["rescue_type"].startswith("部分")]),
        recovered_records=sum(c["recovered_n"] for c in res["recovered"]),
        recovered_records_audited=sum(
            c["recovered_n"] for c in res["recovered"]
            if c["readmit_source"].startswith("审计逐行判回")),
        recovered_records_blanket=sum(
            c["recovered_n"] for c in res["recovered"]
            if c["readmit_source"].startswith("1947")),
        not_admitted_records=len([c for c in res["recovered_all"] if c["admitted"] == "no"]),
        gap_rows=len(gaps), gap_actionable=len(act),
        gap_unreachable=len(gaps) - len(act),
        gap_new_blocks=len([g for g in gaps if g.get("has_bai_image") == "no"
                            and num(g.get("images_v4_v5")) + num(g.get("images_r20_v5")) > 0]),
        gap_tier=dict(tier),
        gap_score_changed=len([g for g in act if num(g["score_delta"]) != 0]),
        gap_rank_changed=len([g for g in act if g["rank_change"] not in ("", 0)]),
        gap_tier_changed=len([g for g in act if g["tier_change"] not in ("不变", "")]),
        gap_verdict=dict(reco),
        closure_rows=len(gaps),
        core=res["core"], nosource=res["nosrc"],
        county={k: dict(v) for k, v in sorted(res["county"].items(),
                                              key=lambda kv: -kv[1]["all"])},
        occasion={k: dict(v) for k, v in sorted(res["occ"].items(),
                                               key=lambda kv: -kv[1]["v5"])},
        duplicate_record_ids=sum(1 for k, n in collections.Counter(
            r["record_id"] for r in res["rec_v6"]).items() if n > 1),
        duplicate_record_rows=sum(n for n in collections.Counter(
            r["record_id"] for r in res["rec_v6"]).values() if n > 1),
        shrunk_by_level=dict(collections.Counter(c["fallback_level"] for c in cov6
                                                 if c["state_change"] == "缩小")),
        zeroed_by_level=dict(collections.Counter(c["fallback_level"] for c in cov6
                                                 if c["state_change"] == "归零")),
        villages_with_bai=sum(1 for r in res["loc_rows"]
                              if r["fallback_level"] == "village" and num(r["images_bai"]) > 0),
        counties_with_bai=sum(1 for k, v in res["county"].items()
                              if k != "未注" and v.get("白族可用", 0) + v.get("白族可用（推定）", 0) > 0),
        counties_zero_bai=[k for k, v in res["county"].items()
                           if k != "未注" and v.get("白族可用", 0) + v.get("白族可用（推定）", 0) == 0],
        avg_images_per_filled_cell=round(sum(num(c["net_new_count"]) for c in cov6)
                                         / max(1, sum(1 for c in cov6 if num(c["net_new_count"]))), 2),
        avg_images_per_filled_cell_v5=round(sum(num(c["net_new_count_v5"]) for c in cov6)
                                            / max(1, sum(1 for c in cov6 if num(c["net_new_count_v5"]))), 2),
    )


# ------------------------------------------------------------------ 差异表
def diff_rows(res: dict) -> list[dict]:
    s = res["stats"]
    f5, f6 = s["fill_v5"], s["fill"]
    sp = s["split"]
    rows = []

    def add(item, v5, v6, reason, note=""):
        delta = ""
        if isinstance(v5, (int, float)) and isinstance(v6, (int, float)):
            delta = round(v6 - v5, 2)
        rows.append(dict(item=item, v5=v5, v6=v6, delta=delta, reason=reason, note=note))

    add("records 总数", 2456, s["records_total"],
        "口径不动记录，只改身份：一行没加、一行没删")
    add("counted=1（进总账）", 2286, s["records_counted"],
        "计入口径不动；v6 把 count 拆成「进总账」与「进矩阵」两件事")
    add("白族可用（进矩阵口径）", 1947, s["bai_total"],
        "1947 是「计入 2286 − 全部器物 339」的一刀切；v6 逐行判族属后正反两侧同时修："
        "他族 292 与工艺参照 354 出列，明写白族的器物 46 件回列",
        "1947 是 v5 对外引用的口径数；矩阵实际用的是 2286")
    add("工艺参照", 0, s["bucket"]["工艺参照"], "v5 无此栏，属新增身份；不进矩阵")
    add("他族或未注", 0, s["bucket"]["他族或未注"], "v5 无此栏，属新增身份；不进矩阵")
    add("入格单元（进矩阵的记录数）", s["units_in_matrix_v5"], s["units_in_matrix"],
        "被抽走 700 条非白族记录；其中 54 条原本是某些格的全部证据，故整格归零")
    add("有证据格（filled）", s["cells_evidence_v5"], s["cells_evidence"],
        "54 格归零，45 格缩小但仍非零，格数净减 54")
    add("总格（分母）", s["cells_total"], s["cells_total"],
        "cell 宇宙照 coverage-v5 不动，故 v5/v6 逐格可比")
    add("地点数", s["locations"], s["locations"], "无新增地点；净新 0")
    for L, label in LAYERS:
        add(f"{label} 填充率（%）", f5[L][2], f6[L][2],
            "分子按白族可用重算，分母不变",
            f"{f6[L][0]}/{f6[L][1]}（v5 {f5[L][0]}/{f5[L][1]}）")
    add("县内格填充率（%）", sp["county_in"][2], sp["county_in"][4],
        "县级格最依赖馆藏器物，抽走器物后掉得最狠",
        f"{sp['county_in'][3]}/{sp['county_in'][0]}（v5 {sp['county_in'][1]}/{sp['county_in'][0]}）")
    add("州外格填充率（%）", sp["county_out"][2], sp["county_out"][4],
        "海外馆藏与州外支系桶同样只落县/片区级",
        f"{sp['county_out'][3]}/{sp['county_out'][0]}（v5 {sp['county_out'][1]}/{sp['county_out'][0]}）")
    add("归零格", 0, s["cells_zeroed"], "县级 53 + 镇级 1；村/场地零归零")
    add("缩小格", 0, s["cells_shrunk"], "器物被抽走后仍剩白族可用记录的格")
    add("未归属（未注）记录（不进矩阵）", 371, 371,
        "未注记录不进矩阵，两版一致；其中白族可用 54 条仍无法落格")
    add("每格平均幅数", s["avg_images_per_filled_cell_v5"], s["avg_images_per_filled_cell"],
        "格少了但每格也更薄：非白族图不再充数")
    add("定向搜索 no_source 率（%）", s["nosource"]["no_source_rate_v5"],
        s["nosource"]["no_source_rate_v6"],
        "207 格定向格里，v5 填上 38 格；按 v6 口径只有 15 格的图仍算白族可用，"
        "另 23 格填上的是馆藏器物/器物照，退回 no_source")
    add("净新", 0, 0, "本轮只判账重算，不采集；记录一条未增")
    return rows


# ------------------------------------------------------------------ 写盘
REC_FIELDS = [
    "row_uid", "round", "record_id", "lane", "locality_raw", "v3_location_key",
    "county", "town", "village", "site", "location_key", "fallback_level",
    "placement_rule", "basis", "placement_note", "occasion", "occasion_raw",
    "age_band", "age_raw", "angle", "angle_raw", "grade", "grade_source",
    "counted", "structural_months_ok",
    "sha256", "image_key", "dhash", "asset_state", "dedup_basis", "dup_of",
    "branch_id", "kind",
    "ethnic_tier", "ethnic_tier_label", "ethnic_basis", "ethnic_bucket",
    "counted_bai", "matrix_state", "readmitted_1947", "audit_bucket", "audit_note",
]


def write_all(res: dict) -> None:
    s = res["stats"]

    # records-v6：v5 字段 + 族属四列（v5 若有 structural_months_ok 列则保留）
    have = set(res["rec_v6"][0].keys())
    fields = [f for f in REC_FIELDS if f in have] + [f for f in sorted(have) if f not in REC_FIELDS]
    write_csv(OUT / "records-v6.csv", res["rec_v6"], fields)

    write_csv(OUT / "coverage-v6.csv", res["cov6"], [
        "county", "town", "village", "site", "location_key", "fallback_level",
        "out_of_prefecture", "occasion", "age_band", "angle",
        "net_new_count", "net_new_count_v5", "delta", "net_new_r20", "net_new_r20_v5",
        "grade_A", "grade_B", "grade_C", "grade_D", "rounds",
        "cell_state", "cell_state_v5", "state_change", "bai_share",
    ])

    write_csv(OUT / "locations-v6.csv", res["loc_rows"], [
        "county", "town", "village", "site", "fallback_level", "location_key",
        "out_of_prefecture", "images_v5", "images_v6", "images_bai",
        "cells_evidenced_v5", "cells_evidenced_v6", "cells_delta",
        "blocks_v5", "blocks_v6", "grade_A", "grade_B", "grade_C", "grade_D",
        "registered_in", "zero_target",
    ])

    write_csv(OUT / "dropped-cells.csv", res["dropped"], [
        "county", "town", "village", "site", "location_key", "fallback_level",
        "out_of_prefecture", "occasion", "age_band", "angle",
        "v5_count", "v6_count", "delta", "state", "pulled_by",
        "ref_n", "other_n", "bai_lost", "record_ids", "note",
    ])

    write_csv(OUT / "recovered-cells.csv", res["recovered_all"], [
        "county", "town", "village", "site", "location_key", "fallback_level",
        "occasion", "age_band", "angle", "v5_count", "v6_count", "v6_without_readmit",
        "recovered_n", "rescue_type", "readmit_source", "batches", "record_ids",
        "admitted", "note",
    ])

    write_csv(OUT / "v5-v6-diff.csv", diff_rows(res), ["item", "v5", "v6", "delta", "reason", "note"])

    gap_fields = ["priority_rank", "gap_state", "unreach_category", "county", "town", "village",
                  "site", "location_key", "fallback_level", "occasion",
                  "priority_score", "priority_tier", "core", "core_reason", "branch_id",
                  "lit_count", "thin_bonus", "village_images_total",
                  "images_v4", "images_r20", "v4_priority_rank", "zero_subcells",
                  "priority_rank_v6", "priority_score_v6", "priority_tier_v6",
                  "rank_change", "score_delta", "tier_change",
                  "village_images_total_v5", "thin_bonus_v5", "images_v4_v5", "images_r20_v5",
                  "has_bai_image", "closure_cls", "closure_reco", "closure_strength", "verdict_v6"]
    write_csv(OUT / "gaps-priority-v6.csv", res["gaps6"],
              gap_fields + [f for f in res["gaps6"][0].keys() if f not in gap_fields])
    (OUT / "stats-v6.json").write_text(
        json.dumps(s, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ 断言
def run_checks(res: dict) -> list[str]:
    s = res["stats"]
    errs = []

    def eq(label, got, want):
        if got != want:
            errs.append(f"{label}: {got} != {want}")

    eq("有证据格 v5", s["cells_evidence_v5"], 480)
    eq("有证据格 v6", s["cells_evidence"], 426)
    eq("入格单元 v5", s["units_in_matrix_v5"], 1915)
    eq("入格单元 v6", s["units_in_matrix"], 1586)
    eq("白族可用", s["bai_total"], 1640)
    eq("归零格", s["cells_zeroed"], 54)
    eq("缩小格", s["cells_shrunk"], 45)
    eq("三栏合计", sum(s["bucket"].values()), 2286)
    # records-v6 的 ethnic_bucket 列求和必须等于三栏（列即可核）
    bc = collections.Counter(r["ethnic_bucket"] for r in res["rec_v6"])
    eq("records-v6 白族可用(明写)", bc.get(BAI, 0), 761)
    eq("records-v6 白族可用(推定)", bc.get(BAI + "（推定）", 0), 879)
    eq("records-v6 工艺参照", bc.get(REF, 0), 354)
    eq("records-v6 他族或未注", bc.get(OTHER, 0), 292)
    eq("records-v6 不计入", bc.get("不计入", 0), 170)
    eq("工艺参照", s["bucket"]["工艺参照"], 354)
    eq("他族或未注", s["bucket"]["他族或未注"], 292)
    eq("总记录", s["records_total"], 2456)
    eq("不进矩阵", s["records_counted"] - s["units_in_matrix"], 700)
    eq("缺口块数", s["gap_rows"], 766)
    keys6 = {(g["location_key"], g["occasion"]) for g in res["gaps6"]}
    keys5 = {(g["location_key"], g["occasion"]) for g in read_csv(V5 / "gaps-priority-v5.csv")}
    if keys6 != keys5:
        errs.append(f"缺口块集合变动：v6 多 {len(keys6 - keys5)} 块、少 {len(keys5 - keys6)} 块")
    if s["cells_zeroed"] + s["cells_shrunk"] != len(res["dropped"]):
        errs.append("掉格表行数与归零+缩小不一致")
    if abs(s["bai_total"] - s["bai_matrix"] - s["bai_unattributed"]) > 0:
        errs.append("白族可用 = 入格 + 未归属 不成立")
    if any(num(c["net_new_count"]) > num(c["net_new_count_v5"]) for c in res["cov6"]):
        errs.append("存在某一格 v6 > v5")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只断言，不写盘")
    args = ap.parse_args()
    res = build()
    errs = run_checks(res)
    if args.check:
        if errs:
            print("FAIL")
            for e in errs:
                print(" -", e)
            return 1
        print("PASS 全部断言")
        return 0
    write_all(res)
    if errs:
        print("WARN 断言未过")
        for e in errs:
            print(" -", e)
        return 1
    print("written:", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
