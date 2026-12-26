#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 v5 缺口账取「prior=0 且分值最高」的 60 个村格，生成 village-list.csv。

输入（只读，不复制、不改动）：
  /Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2/docs/atlas-index-v5-coverage/
    gaps-priority-v5.csv（2026-12-26 时点，HEAD 1f078ce）
    unreachable-gaps-v5.csv（已定向搜过且判 no_source 的格，用于证明 prior=0）

选取规则（写死，可复现）：
  1. gap_state=actionable 且 block_kind=village（村级块，非场地块）；
  2. 该 (county,town,village,occasion) 不在 unreachable-gaps-v5.csv 中——即此前从未定向搜过（prior=0）；
  3. 按 priority_score 降序、priority_rank 升序排，取前 60 行（分值区间 58→53，rank 4–63）。

产出 village-list.csv：每行一个村格，附县镇、场合、分值、档位、核心标记、既有图数、
结构性零覆盖组（若该格落在 structural-zeros.csv 的判据范围内则标注，供后续判词对照）。
"""
import csv, os, json

SRC = "/Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2/docs/atlas-index-v5-coverage"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "village-list.csv")

# structural-zeros.csv 的判据适用的场合（SZ-01 三月街 / SZ-02 绕三灵 在村级结构为零；
# SZ-03 赶街（无独立市集的村）/ SZ-04 日常（民宿旅拍村）/ SZ-06 图注不落村的场合块）
SZ_BY_OCCASION = {
    "三月街": "SZ-01",
    "绕三灵": "SZ-02",
    "赶街/集市": "SZ-03",
    "日常": "SZ-04",
}
SZ_06_OCCASIONS = {"栽秧会/开秧门"}


def main():
    gaps = list(csv.DictReader(open(os.path.join(SRC, "gaps-priority-v5.csv"), encoding="utf-8-sig")))
    unreach = list(csv.DictReader(open(os.path.join(SRC, "unreachable-gaps-v5.csv"), encoding="utf-8-sig")))
    searched = {(r["county"], r["town"], r["village"], r["occasion"]) for r in unreach}

    pool = [r for r in gaps if r["gap_state"] == "actionable" and r["block_kind"] == "village"]
    prior0 = [r for r in pool if (r["county"], r["town"], r["village"], r["occasion"]) not in searched]
    prior0.sort(key=lambda r: (-int(r["priority_score"]), int(r["priority_rank"])))
    print(f"actionable 村级块 {len(pool)}；prior=0 {len(prior0)}；取前 60")
    top = prior0[:60]

    # 村序号按首次出现顺序
    vid, cell_rows = {}, []
    for i, r in enumerate(top, 1):
        vk = (r["county"], r["town"], r["village"])
        if vk not in vid:
            vid[vk] = f"V{len(vid)+1:02d}"
        occ = r["occasion"]
        sz = SZ_BY_OCCASION.get(occ, "")
        if not sz and occ in SZ_06_OCCASIONS:
            sz = "SZ-06"
        cell_rows.append({
            "cell_id": f"{vid[vk]}-C{sum(1 for c in cell_rows if c['village_id']==vid[vk])+1}",
            "village_id": vid[vk],
            "county": r["county"],
            "town": r["town"],
            "village": r["village"],
            "occasion": occ,
            "priority_rank": r["priority_rank"],
            "priority_score": r["priority_score"],
            "priority_tier": r["priority_tier"],
            "core": r["core"],
            "core_reason": r["core_reason"],
            "branch_id": r["branch_id"],
            "village_images_total": r["village_images_total"],
            "images_v4": r["images_v4"],
            "images_r20": r["images_r20"],
            "zero_subcells": r["zero_subcells"],
            "prior_status": "prior=0（gaps-priority-v5.csv actionable 且不在 unreachable-gaps-v5.csv）",
            "sz_overlap": sz,
            "source_row_rank": r["priority_rank"],
        })

    cols = list(cell_rows[0].keys())
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(cell_rows)
    print("写出", OUT, len(cell_rows), "行；村数", len(vid))
    per = {}
    for c in cell_rows:
        per[c["village_id"]] = per.get(c["village_id"], 0) + 1
    print("每村格数", json.dumps(per, ensure_ascii=False))


if __name__ == "__main__":
    main()
