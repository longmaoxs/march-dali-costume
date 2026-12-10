#!/usr/bin/env python3
"""Cross-check a vision audit CSV against photo records, strictly.

Audit CSV columns: id,category,angle,issue
  category: 人物-传统服饰 | 人物-非传统服饰 | 只有成衣 | 只有部件 |
            图标或食物或风景 | 看不清
  issue:    无 | 重复场景 | 低清 | 遮挡 | 裁切 | 无关内容 | ...

Exit 1 with --strict when an error is found. Warnings do not fail.

Usage:
  python scripts/check_image_audit.py --records 01-evidence --audit audit.csv
  python scripts/check_image_audit.py --records 01-evidence --audit audit.csv \
      --out image-audit-report.md --strict
"""
from __future__ import annotations

import argparse
import csv
import glob
import os
import sys

import yaml

from audit_metrics import load_branch_records

BAD_CATEGORIES = ("图标", "食物", "风景", "看不清", "无关")
NON_TRAD = ("非传统", "现代装", "便装")


def norm(s: str) -> str:
    return (s or "").strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--audit", required=True)
    ap.add_argument("--branch", help="仅核验本支系计数照片")
    ap.add_argument("--out", default=None)
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    audit = {}
    duplicate_ids = set()
    with open(args.audit, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        for row in rd:
            rid = norm(row.get("id") or row.get("ID") or row.get("照片ID"))
            if not rid:
                continue
            if rid in audit:
                duplicate_ids.add(rid)
            audit[rid] = {
                "category": norm(row.get("category") or row.get("类别")),
                "angle": norm(row.get("angle") or row.get("视角")),
                "issue": norm(row.get("issue") or row.get("问题")),
            }

    if args.branch:
        photos, _ = load_branch_records(args.records, args.branch, photos_only=True)
        records = {d.get("id"): d for d in photos}
    else:
        records = {}
        paths = sorted(glob.glob(os.path.join(args.records, "photos", "**", "*.yaml"), recursive=True))
        for path in paths:
            with open(path, encoding="utf-8") as handle:
                d = yaml.safe_load(handle)
            if isinstance(d, dict) and d.get("type") == "photo":
                records[d.get("id")] = d

    errors = [(rid, "重复审计 ID", "同一照片须有唯一审计行") for rid in sorted(duplicate_ids & records.keys())]
    warnings, rows = [], []
    for rid, d in records.items():
        a = audit.get(rid)
        subject = d.get("subject_type") or "person"
        if not a:
            errors.append((rid, "未审计", "audit CSV 缺这一行"))
            continue
        cat, iss = a["category"], a["issue"]
        if any(k in cat for k in BAD_CATEGORIES):
            errors.append((rid, "类别不可用", cat or "空"))
        elif subject == "person":
            if any(k in cat for k in NON_TRAD):
                errors.append((rid, "人物但非传统服饰", cat))
            elif "人物" not in cat:
                errors.append((rid, "人物记录但审计不是人物", cat))
        elif subject == "garment":
            if "人物" in cat:
                errors.append((rid, "成衣记录但画面有人物", cat))
            elif "成衣" not in cat and "部件" not in cat:
                errors.append((rid, "成衣记录类别不符", cat))
        elif subject == "part":
            if "人物" in cat:
                errors.append((rid, "部件记录但画面有人物", cat))
            elif "部件" not in cat and "成衣" not in cat:
                errors.append((rid, "部件记录类别不符", cat))
        if "重复" in iss:
            errors.append((rid, "重复场景", iss))
        elif any(k in iss for k in ("低清", "裁切", "遮挡")):
            warnings.append((rid, "画质/构图", iss))
        if a["angle"] and d.get("angle") and a["angle"] not in ("无法判断",) and a["angle"] != d.get("angle"):
            warnings.append((rid, "视角标注不一致", f"record={d.get('angle')} audit={a['angle']}"))
        rows.append((rid, subject, cat, d.get("angle", ""), a["angle"], iss))

    lines = ["# 图片审计报告", ""]
    lines.append(f"- 记录数：{len(records)}")
    lines.append(f"- 已审计：{len(audit)}")
    lines.append(f"- 错误：{len(errors)}")
    lines.append(f"- 警告：{len(warnings)}")
    lines.append("")
    if errors:
        lines += ["## 错误（必须处理）", "", "| id | 问题 | 详情 |", "|---|---|---|"]
        lines += [f"| {r} | {m} | {html_escape(x)} |" for r, m, x in errors]
        lines.append("")
    if warnings:
        lines += ["## 警告（复核）", "", "| id | 问题 | 详情 |", "|---|---|---|"]
        lines += [f"| {r} | {m} | {html_escape(x)} |" for r, m, x in warnings]
        lines.append("")
    lines += ["## 逐张对照", "", "| id | 记录类型 | 审计类别 | 记录视角 | 审计视角 | 问题 |",
              "|---|---|---|---|---|---|"]
    lines += [f"| {r} | {s} | {c} | {ra} | {aa} | {html_escape(i)} |" for r, s, c, ra, aa, i in rows]
    report = "\n".join(lines) + "\n"
    if args.out:
        open(args.out, "w", encoding="utf-8").write(report)
    print(report[:6000])
    return 1 if (args.strict and errors) else 0


def html_escape(s: str) -> str:
    return (s or "").replace("|", "\\|").replace("\n", " ")


if __name__ == "__main__":
    raise SystemExit(main())
