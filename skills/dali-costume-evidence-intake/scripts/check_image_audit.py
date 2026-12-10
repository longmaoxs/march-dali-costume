#!/usr/bin/env python3
"""用同一逐图审计结果筛选配额证据并核验受检照片。"""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path

from audit_metrics import can_publish_photo, load_branch_records
from check_records import record_problems

PHOTO_CATEGORIES = {
    "person": {"人物-传统服饰"},
    "garment": {"只有成衣", "只有部件"},
    "part": {"只有部件", "只有成衣"},
}


def read_audit(path):
    rows, duplicates = {}, set()
    if path:
        with open(path, encoding="utf-8-sig", newline="") as handle:
            aliases = [("id", "ID", "照片ID"), ("category", "类别"),
                       ("angle", "视角"), ("issue", "问题")]
            reader = csv.DictReader(handle)
            if not all(set(names) & set(reader.fieldnames or []) for names in aliases):
                raise ValueError("审计 CSV 须包含 ID、类别、视角和问题列")
            for row in reader:
                rid, category, angle, issue = [
                    next((row[name].strip() for name in names if row.get(name)), "")
                    for names in aliases
                ]
                if not rid:
                    continue
                if rid in rows:
                    duplicates.add(rid)
                rows[rid] = (category, angle, issue)
    return rows, duplicates


def photo_issues(photo, row):
    if row is None:
        return ["未审计"], []
    category, angle, issue = row
    errors, warnings = record_problems(photo), []
    if str(photo.get("visual_check", "")).strip().lower() in {"pending", "unreviewed", "failed", "rejected"}:
        errors.append(f"记录视觉核验状态为 {photo['visual_check']}")
    subject = photo.get("subject_type") or "person"
    if category not in PHOTO_CATEGORIES.get(subject, ()):
        errors.append(f"类别不可用或不符（{category or '空'}）")
    if subject == "person" and photo.get("wear_state") != "worn":
        errors.append("人物记录须为实穿")
    if angle != photo.get("angle"):
        errors.append(f"视角未核实（记录 {photo.get('angle')} / 审计 {angle or '空'}）")
    issue_tags = {tag.strip() for tag in re.split(r"[、，,；;]", issue)}
    acceptable_issues = {"低清", "裁切", "遮挡"}
    if issue != "无" and not issue_tags <= acceptable_issues:
        errors.append(issue or "审计问题列为空")
    elif issue_tags & acceptable_issues:
        warnings.append(issue)
    if photo.get("duplicate_of"):
        errors.append(f"重复照片（{photo['duplicate_of']}）")
    return errors, warnings


def assess_images(photos, path=None):
    audit, duplicate_rows = read_audit(path)
    id_counts = Counter(photo.get("id") for photo in photos)
    qualified, excluded, warnings = [], [], []
    seen_hashes = {}
    for photo in sorted(photos, key=lambda item: str(item.get("id") or "")):
        rid = photo.get("id")
        problems, notes = photo_issues(photo, audit.get(rid))
        if id_counts[rid] > 1 or rid in duplicate_rows:
            problems.append("照片 ID 或审计行重复")
        digest = str(photo.get("sha256") or "").strip().lower()
        if digest and digest in seen_hashes:
            problems.append(f"SHA 重复（{seen_hashes[digest]}）")
        if problems:
            excluded.append((rid or "未标 ID", "、".join(problems)))
            continue
        if notes:
            warnings.append((rid, "、".join(notes)))
        qualified.append(photo)
        if digest:
            seen_hashes[digest] = rid
    return qualified, excluded, warnings


def qualified_scope(folder, branch, audit):
    records, references = load_branch_records(folder, branch)
    photos = [record for record in records if record["type"] == "photo"]
    qualified, excluded, warnings = assess_images(photos, audit)
    return [record for record in records if record["type"] != "photo"] + qualified, references, excluded, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", required=True)
    parser.add_argument("--audit", required=True)
    parser.add_argument("--branch", help="目标支系 ID")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    if not Path(args.records).is_dir():
        parser.error("证据目录不存在")
    photos, _ = load_branch_records(args.records, args.branch, photos_only=True)
    try:
        qualified, excluded, warnings = assess_images(photos, args.audit)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    lines = [
        "# 图片审计报告", "", f"- 受检照片：{len(photos)}",
        f"- 已核合格照片：{len(qualified)}",
        f"- 可公开使用：{sum(map(can_publish_photo, qualified))}",
        f"- 错误：{len(excluded)}", f"- 警告：{len(warnings)}", "",
    ]
    lines.extend(f"- 排除 {rid} · {why}" for rid, why in excluded)
    lines.extend(f"- 提醒 {rid} · {why}" for rid, why in warnings)
    lines += ["", "已核合格 ID：" + ("、".join(p["id"] for p in qualified) or "无")]
    report = "\n".join(lines) + "\n"
    if args.out:
        args.out.write_text(report, encoding="utf-8")
        print("\n".join(lines[:7]))
        print(args.out)
    else:
        print(report, end="")
    return int(args.strict and (not qualified or bool(excluded)))


if __name__ == "__main__":
    raise SystemExit(main())
