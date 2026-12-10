#!/usr/bin/env python3
"""生成一批证据的交付报告（四件套）：新增清单、分布、缺口变化、许可状态。

用法:
  python report_batch.py --manifest <...>/manifest.yaml --out report.md \
      --before matrix-before.csv --after matrix-after.csv
矩阵 csv 由 gap_matrix.py 生成。
"""
import argparse, csv, os
from collections import Counter
import yaml

def load_matrix(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    if not rows:
        return Counter()
    fields = list(rows[0].keys())
    dim = "angle" if "angle" in fields else "dim2"
    val = "worn_count" if "worn_count" in fields else "count"
    total = Counter()
    for r in rows:
        total[(r["branch"], r[dim])] += int(r.get(val, 0) or 0)
    return total

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", default="report.md")
    ap.add_argument("--before")
    ap.add_argument("--after")
    ap.add_argument("--next", help="下一批入口或 HANDOFF 路径")
    a = ap.parse_args()

    m = yaml.safe_load(open(a.manifest, encoding="utf-8"))
    items = m.get("candidates", []) or []
    lic = Counter(i.get("licence_status", "unknown") for i in items)

    lines = [f"# 入库批次报告 · {m.get('branch', '')}", ""]
    lines += [f"- 批次 {m.get('batch') or '未编号'} / 候选复核与交接",
              f"- 下一批入口：{a.next or '待登记查询队列或 HANDOFF 路径'}"]
    lines.append(f"- 候选数：{len(items)}")
    lines.append(f"- 许可：{dict(lic)}")
    lines.append(f"- 状态：candidate_only / publishable:false")
    lines.append("")
    lines.append("## 新增清单")
    lines.append("")
    lines.append("| # | id | 文件 | 查询 | 状态 |")
    lines.append("|---|---|---|---|---|")
    for i, it in enumerate(items, 1):
        lines.append(f"| {i} | {it.get('id','')} | {it.get('file','')} | {it.get('query','')} | candidate_only |")

    if a.before and a.after:
        b, af = load_matrix(a.before), load_matrix(a.after)
        keys = sorted(set(b) | set(af))
        lines += ["", "## 缺口变化（真人穿着）", "", "| 支系 | 视角 | 前 | 后 | 变化 |", "|---|---|---|---|---|"]
        for k in keys:
            d = af.get(k, 0) - b.get(k, 0)
            if d:
                lines.append(f"| {k[0]} | {k[1]} | {b.get(k,0)} | {af.get(k,0)} | {d:+d} |")

    lines += ["", "## 待办", "", "- [ ] 人工复核缩略图墙，逐张定留剔（理由码见 keep-drop.md）",
              "- [ ] 核许可：unknown 一律不可发布", "- [ ] 回填矩阵与 claims"]
    open(a.out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"report -> {a.out}")

if __name__ == "__main__":
    main()
