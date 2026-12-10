#!/usr/bin/env python3
"""运行支系核心、技术与专业门禁，并生成 Markdown 核验摘要。"""
import argparse
import csv
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from audit_metrics import (
    AGES, CORE_AGE_MIN, OBJECT_CLASSES, load_branch_records, package_failures, package_metrics,
    photo_failures, photo_metrics,
)
from check_core_evidence import assess_core, core_summary, markdown_table as table
from check_photo_quota import PARTS


HERE = Path(__file__).resolve().parent


def run_check(script, *args):
    return subprocess.run(
        [sys.executable, str(HERE / script), *args],
        text=True, capture_output=True, check=False,
    )


def technical_checks(records, branch, audit):
    scope = ("--records", records, "--branch", branch)
    quota = run_check("check_photo_quota.py", *scope)
    package = run_check("check_package.py", *scope)
    images = run_check("check_image_audit.py", *scope, "--audit", audit, "--strict")
    with TemporaryDirectory() as tmp:
        csv_path = Path(tmp) / "records.csv"
        metadata = run_check("check_records.py", records, "--csv", str(csv_path))
        problems = warnings = 0
        if metadata.returncode == 0:
            with csv_path.open(encoding="utf-8", newline="") as handle:
                for row in csv.DictReader(handle):
                    problems += bool(row["problems"])
                    warnings += bool(row["warnings"])
        if metadata.returncode or problems:
            record_detail = f"{problems} 条问题记录" if not metadata.returncode else "执行失败"
        else:
            record_detail = f"0 条问题记录，{warnings} 条记录有警告"

    audit_detail = re.search(r"错误：(\d+)\s*- 警告：(\d+)", images.stdout)
    image_detail = (
        f"{audit_detail[1]} 个错误，{audit_detail[2]} 个警告"
        if audit_detail else "无法读取审计结果"
    )
    return [
        ("check_photo_quota.py", quota.returncode == 0, quota.stdout.strip().splitlines()[-1:] or ["执行失败"]),
        ("check_package.py", package.returncode == 0, package.stdout.strip().splitlines()[-1:] or ["执行失败"]),
        ("check_records.py", metadata.returncode == 0 and not problems, [record_detail]),
        ("check_image_audit.py --strict", images.returncode == 0 and bool(audit_detail), [image_detail]),
    ]


def status(passed):
    return "PASS" if passed else "FAIL"


def report(branch, photos, refs, technical, photo, package, core, records_name, audit_name):
    technical_ok = all(passed for _, passed, _ in technical)
    failures = photo_failures(photo) + package_failures(package)
    professional_ok = technical_ok and not failures
    total = len(photos)
    publishable = package["publishable"]
    independent = len(photo["independent"])
    crops = len(photo["crops"])
    people = photo["persons"]
    top = sum(n for _, n in photo["top_domains"])
    max_page, max_count = photo["pages"].most_common(1)[0] if total else ("—", 0)

    lines = [
        f"# {branch} · 专业门禁实测", "",
        f"**核心 {status(not core['failures'])} / 技术 {status(technical_ok)} / 专业 {status(professional_ok)}**", "",
        f"证据目录 `{records_name}`，逐图审计 `{audit_name}`。", "",
        "## 1 支系与历史", "",
        "本页为门禁核验摘要。历史叙述与证据引文见支系正式报告。", "",
        "## 2 维度覆盖", "", "### 核心证据覆盖", "", *core_summary(core),
        "### 专业覆盖与权利", "",
        f"- 支系专属照片 {total} 张（人物 {people} 张，独立物件 {independent} 张，细节裁切 {crops} 张）。",
        f"- 同形参照及其他参照记录排除 {refs} 条。",
        f"- 文献 {package['records']} 条，器物 {package['objects']} 件，口述 {package['oral']} 条。",
        f"- 照片 `publishable` 为 **{publishable}/{total}** 张。"
        + ("当前支系照片仅供内部研究。" if not publishable else "公开范围及商业用途按逐张许可核对。"),
        "", "### 版权与可发布性", "",
    ]
    permissions = package["permissions"]
    lines += table(("license", "照片 n", "可发布 n", "不可发布或未核 n"), [
        (label, permissions[(label, False)] + permissions[(label, True)],
         permissions[(label, True)], permissions[(label, False)])
        for label in sorted({label for label, _ in permissions})
    ])

    lines += [f"### 核心年龄技术配额（各至少 {CORE_AGE_MIN} 张）", ""]
    lines += table(("年龄／婚礼身份", "n", "正面", "侧面", "背面", "数量缺口", "缺视角", "技术结果"), [
        (row["age"], row["count"], *row["views"].values(), row["shortfall"],
         "、".join(row["missing_views"]) or "—", status(not row["shortfall"] and not row["missing_views"]))
        for row in photo["core_ages"]
    ])
    lines.append("侧面合计斜侧与严格侧面。技术结果同时检查照片数量和三个视角。")
    lines.append("")

    lines += [
        "### 文献证据", "",
        f"- 文献记录 / 独立来源（`records / independent`）为 **{package['records']} / {package['independent']}**。",
        "", "## 3 照片", "",
        "### 独立物件与细节裁切", "",
    ]
    lines += table(("部件", "独立物件 n", "细节裁切 n", "指定七类"), [
        (label, photo["independent_parts"][key], photo["crop_parts"][key], "是" if key in OBJECT_CLASSES else "—")
        for key, label in PARTS.items()
        if key in OBJECT_CLASSES or photo["independent_parts"][key] or photo["crop_parts"][key]
    ])
    ages = photo["ages"]
    lines += ["各件可登记多个部件，部件行用于覆盖核对。", ""]
    ages = photo["ages"]
    lines += ["### 技术覆盖（人物七档各至少 1 张）", ""]
    lines += table(("年龄／婚礼身份", "人物照 n", "技术覆盖"), [
        (age, ages[age], status(ages[age] >= 1)) for age in AGES
    ])
    lines += ["### 专业覆盖（鞋、腰带独立原图）", ""]
    lines += table(("部件", "独立原图 n", "专业覆盖"), [
        (PARTS[key], photo["independent_parts"][key], status(photo["independent_parts"][key] >= 1))
        for key in ("shoes", "sash")
    ])
    lines += ["### 专业代表性（人物七档各至少 3 张）", ""]
    lines += table(("年龄／婚礼身份", "人物照 n", "专业代表性"), [
        (age, ages[age], "PASS" if ages[age] >= 3 else "FAIL（薄）" if ages[age] else "FAIL")
        for age in AGES
    ])
    unknown = ages["混合"] + ages["未标"]
    lines += [f"混合 {ages['混合']} 张、未标 {ages['未标']} 张，合计占 {unknown}/{people}" + (f"（{unknown / people:.1%}）。" if people else "（无人物样本）。"), "", "### 来源家族", ""]
    lines += table(("来源家族", "照片 n", "占比"), [
        (name, n, f"{n / total:.1%}") for name, n in photo["families"].most_common()
    ])
    lines += [
        f"- 前三来源域名（{', '.join(name for name, _ in photo['top_domains'])}）占 {top}/{total}"
        + (f"（{top / total:.1%}）。" if total else "。"),
        f"- 单页最多 {max_count} 张（`{max_page}`）。", "",
        "## 附录 验收记录与专业缺口", "",
    ]
    lines += table(("脚本", "结果", "核验摘要"), [
        (f"`{name}`", status(ok), " ".join(details)) for name, ok, details in technical
    ])

    lines += ["### 专业缺口", ""]
    lines += [f"- {reason}。" for reason in failures]
    if not technical_ok:
        lines.append("- 技术验收失败项见上表。")
    if professional_ok:
        lines.append("- 专业门禁各项达标。")
    if any(reason.startswith("来源集中") for reason in failures):
        lines.append("- 后续可补博物馆著录和有出处的田野独立记录。")
    return "\n".join(lines) + "\n", professional_ok


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", required=True, help="受检支系证据目录")
    parser.add_argument("--branch", required=True)
    parser.add_argument("--audit", required=True, help="逐图视觉审计 CSV")
    parser.add_argument("--report", type=Path, help="同时核验正式报告 Markdown 的结构与引用")
    parser.add_argument("--out", type=Path, help="写 Markdown 核验摘要")
    args = parser.parse_args()

    if any(word in args.branch.lower() for word in ("comparison", "package")):
        parser.error("请使用真实支系 ID")
    if not Path(args.records).is_dir() or not Path(args.audit).is_file():
        parser.error("证据目录或审计 CSV 不存在")
    if args.report and not args.report.is_file():
        parser.error("待核验的正式报告不存在")
    if args.out and (
        args.out.resolve() == Path(args.audit).resolve()
        or (args.report and args.out.resolve() == args.report.resolve())
        or Path(args.records).resolve() in args.out.resolve().parents
    ):
        parser.error("核验摘要请写在证据目录、审计 CSV 及正式报告之外")

    records, refs = load_branch_records(args.records, args.branch)
    photos = [record for record in records if record.get("type") == "photo"]
    core = assess_core(records, args.report.read_text(encoding="utf-8") if args.report else None)
    technical = technical_checks(args.records, args.branch, args.audit)
    content, passed = report(
        args.branch, photos, refs, technical, photo_metrics(photos), package_metrics(records), core,
        Path(args.records).name, Path(args.audit).name,
    )
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(content, encoding="utf-8")
        print(f"核心 {status(not core['failures'])} / 技术 {status(all(ok for _, ok, _ in technical))} / 专业 {status(passed)}")
        print(args.out)
    else:
        print(content, end="")
    return 0 if passed and not core["failures"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
