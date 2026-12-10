#!/usr/bin/env python3
"""运行支系问题、核心、完整包与专业门禁，并生成 Markdown 核验摘要。"""
import argparse
import csv
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

from audit_metrics import (
    AGES, CORE_AGE_MIN, OBJECT_CLASSES, package_failures, package_metrics,
    photo_failures, photo_metrics,
)
from checkpoint import atomic_write, locked
from retry_acceptance import setup, sync
from check_core_evidence import assess_core, core_summary, markdown_table as table
from check_image_audit import qualified_scope, load_branch_records
from check_package import package_check
from check_photo_quota import PARTS, quota_check
from check_questions import assess_questions
from search_saturation import assess_saturation


HERE = Path(__file__).resolve().parent


def run_check(script, *args):
    return subprocess.run(
        [sys.executable, str(HERE / script), *args],
        text=True, capture_output=True, check=False,
    )


def metadata_check(records):
    with TemporaryDirectory() as tmp:
        csv_path = Path(tmp) / "records.csv"
        metadata = run_check("check_records.py", records, "--csv", str(csv_path))
        if metadata.returncode:
            return False, "执行失败"
        with csv_path.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        problems = sum(bool(row["problems"]) for row in rows)
        warnings = sum(bool(row["warnings"]) for row in rows)
    return not problems, f"{problems} 条问题记录，{warnings} 条记录有警告"


def complete_checks(args, records, photos, refs, excluded, warnings, package, technical_ok):
    quota_lines, package_lines = [], []
    quota = quota_check(photos, refs, args.branch, emit=quota_lines.append)
    inventory = package_check(records, refs, args.branch, emit=package_lines.append)
    metadata, metadata_detail = metadata_check(args.records)
    independent = package["independent"]
    checks = [
        ("照片覆盖配额", quota == 0, quota_lines[-1].strip()),
        ("完整包类型与数量", inventory == 0, "；".join(package_lines)),
        ("独立文献来源", package["independent"] >= 36,
         f"{independent}/36，差 {max(0, 36 - independent)}"),
        ("记录字段", metadata, metadata_detail),
        ("严格逐图审计", bool(photos) and not excluded, f"合格 {len(photos)} 张，排除 {len(excluded)} 张，提醒 {len(warnings)} 张"),
    ]
    if args.questions or args.answers:
        checks.append(("冻结问题", technical_ok, "必答项全部已证" if technical_ok else "见逐项证据结论"))
    return checks


def status(passed):
    return "PASS" if passed else "FAIL"


def report(args, photos, refs, checks, core, questions, saturation, excluded, warnings, photo, package):
    technical_ok, questions_ready, question_lines = questions
    saturated, search_detail = saturation
    core_ok = not core["failures"]
    complete_ok = core_ok and all(ok for _, ok, _ in checks)
    failures = photo_failures(photo) + package_failures(package)
    professional_ok = complete_ok and not failures
    headline = (
        f"核心 {status(core_ok)} / 技术 {status(technical_ok)} / "
        f"完整包 {status(complete_ok)} / 专业 {status(professional_ok)}"
    )
    if complete_ok:
        delivery = "完整包达标"
    elif saturated and questions_ready:
        delivery = "饱和后可交付有边界档案"
    elif technical_ok:
        delivery = "目标问题可交付"
    else:
        delivery = "批次核对，继续检索或交接"
    branch = args.branch
    audit_name = Path(args.audit).name if args.audit else "无"
    log_name = args.search_log.name if args.search_log else "无"
    if args.continuation:
        log_name = "round-search.csv"
    total = len(photos)
    publishable = package["publishable"]
    independent = len(photo["independent"])
    crops = len(photo["crops"])
    people = photo["persons"]
    top = sum(n for _, n in photo["top_domains"])
    max_page, max_count = photo["pages"].most_common(1)[0] if total else ("—", 0)

    lines = [
        f"# {branch} · 专业门禁实测", "",
        f"**{headline}**", "",
        f"交付状态 · **{delivery}**。", "",
        f"证据目录 `{Path(args.records).name}`，逐图审计 `{audit_name}`。", "",
        "## 1 支系与历史", "",
        "本页为门禁核验摘要。历史叙述与证据引文见支系正式报告。", "",
        "## 2 维度覆盖", "", "### 支系关键问题", "", *question_lines,
        "", "### 档案边界", "",
        f"- 检索{'已饱和' if saturated else '未证饱和'}。日志 `{log_name}`。{search_detail}",
        "- 已证、部分已证、未证与线下补证见问题表。待核素材和审计排除项见附录。",
        "- 形制与绘图按项目实拍、比例和出图规范另行验收。公开使用按逐张许可与适用权利复核。",
        "", "### 核心证据覆盖", "", *core_summary(core),
        "### 专业覆盖与权利", "",
        f"- 支系已核证据照片 {total} 张（人物 {people} 张，独立物件 {independent} 张，细节裁切 {crops} 张）。可公开使用 {publishable} 张。",
        f"- 同形参照及其他参照记录排除 {refs} 条。",
        f"- 文献 {package['records']} 条，器物 {package['objects']} 件，口述 {package['oral']} 条。",
        "", "### 版权与可发布性", "",
    ]
    permissions = package["permissions"]
    lines += table(("license", "照片 n", "可发布 n", "不可发布或未核 n"), [
        (label, permissions[(label, False)] + permissions[(label, True)],
         permissions[(label, True)], permissions[(label, False)])
        for label in sorted({label for label, _ in permissions})
    ])

    lines += [f"### 核心年龄完整包配额（各至少 {CORE_AGE_MIN} 张）", ""]
    lines += table(("年龄／婚礼身份", "n", "正面", "侧面", "背面", "数量缺口", "缺视角", "配额结果"), [
        (row["age"], row["count"], *row["views"].values(), row["shortfall"],
         "、".join(row["missing_views"]) or "—", status(not row["shortfall"] and not row["missing_views"]))
        for row in photo["core_ages"]
    ])
    lines.append("侧面合计斜侧与严格侧面。配额结果同时检查照片数量和三个视角。")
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
    lines += ["各件可登记多个部件，部件行用于覆盖核对。", ""]
    ages = photo["ages"]
    lines += ["### 完整包覆盖（人物七档各至少 1 张）", ""]
    lines += table(("年龄／婚礼身份", "人物照 n", "配额结果"), [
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
    lines += table(("完整包项目", "结果", "核验摘要"), [
        (name, status(ok), detail) for name, ok, detail in checks
    ])
    lines += ["### 待核与筛除照片", ""]
    lines += table(("照片 ID", "审计结果"), [
        (rid, "待核 · " + reason if reason == "未审计" else "筛除 · " + reason)
        for rid, reason in excluded
    ])
    if warnings:
        lines += ["### 合格照片复核提醒", ""] + [f"- {rid} · {reason}" for rid, reason in warnings]
    lines += ["### 专业缺口", ""]
    lines += [f"- {reason}。" for reason in failures]
    if professional_ok:
        lines.append("- 专业门禁各项达标。")
    if any(reason.startswith("来源集中") for reason in failures):
        lines.append("- 后续可补博物馆著录和有出处的田野独立记录。")
    outcomes = {"technical": technical_ok, "complete": complete_ok, "professional": professional_ok}
    return "\n".join(lines) + "\n", headline, delivery, outcomes[args.expect]


def evaluate(args, state=None):
    records, refs, excluded, warnings = qualified_scope(args.records, args.branch, args.audit)
    gaps = []
    questions = assess_questions(args.branch, records, args.questions, args.answers, gaps=gaps)
    core = assess_core(records, args.report.read_text(encoding="utf-8") if args.report else None)
    photos = [record for record in records if record["type"] == "photo"]
    photo = photo_metrics(photos)
    package = package_metrics(records)
    checks = complete_checks(args, records, photos, refs, excluded, warnings, package, questions[0])
    saturation = assess_saturation(args.search_log, args.branch)
    if state is not None:
        professional = photo_failures(photo) + package_failures(package)
        complete = not core["failures"] and all(ok for _, ok, _ in checks)
        outcomes = dict(core=not core["failures"], technical=questions[0], complete=complete,
                        professional=complete and not professional)
        details = dict(core=core["failures"], complete=[(name, detail) for name, ok, detail in checks if not ok],
                       professional=professional)
        if args.expect != "technical":
            for layer, failures in details.items():
                if layer == "professional" and args.expect != "professional":
                    continue
                for failure in failures:
                    name, detail = failure if isinstance(failure, tuple) else (failure.split("：")[0], failure)
                    if name == "冻结问题":
                        continue
                    repair = name == "记录字段" or detail in core["report_failures"] or name == "未知 dimension"
                    gap = dict(key=f"{layer}/{name}", question=name, detail=detail,
                               requirement=dict(need=detail, type="repair" if repair else "evidence"))
                    if any(item["key"] == gap["key"] for item in gaps):
                        next(item for item in gaps if item["key"] == gap["key"])["detail"] += "；" + detail
                    else:
                        gaps.append(gap)
        registered, _ = load_branch_records(args.records, args.branch, include_references=True)
        saturation = sync(args, state, records, gaps, outcomes, details, registered)
    content, headline, delivery, passed = report(
        args, photos, refs, checks, core, questions, saturation, excluded, warnings, photo, package,
    )
    if state is not None:
        run = state["continuation"]
        retry_status = run["status"]
        content += (f"\n## 验收续跑\n\n- 目标 `{args.expect}`，状态 `{retry_status}`。\n"
                    "- 复验命令、剩余缺口及经验见 `handoff.json`，尝试明细见 `run-state.json`。\n")
    return content, headline, delivery, passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", required=True, help="受检支系证据目录")
    parser.add_argument("--branch", required=True)
    parser.add_argument("--audit", type=Path, help="逐图视觉审计 CSV，省略时无已核照片")
    parser.add_argument("--questions", type=Path, help="开跑前冻结的问题 YAML")
    parser.add_argument("--answers", type=Path, help="逐项结论 YAML")
    parser.add_argument("--search-log", type=Path, help="核验检索饱和的逐轮 CSV")
    parser.add_argument("--expect", choices=("technical", "complete", "professional"), default="professional",
                        help="决定退出码的验收层，默认保持专业整体验收")
    parser.add_argument("--report", type=Path, help="同时核验正式报告 Markdown 的结构与引用")
    parser.add_argument("--out", type=Path, help="写 Markdown 核验摘要")
    parser.add_argument("--continuation", type=Path, help="自动续跑状态目录，须有冻结计划和逐项结论")
    args = parser.parse_args()

    if any(word in args.branch.lower() for word in ("comparison", "package")):
        parser.error("请使用真实支系 ID")
    inputs = [path for path in (args.audit, args.questions, args.answers, args.search_log, args.report) if path]
    if not Path(args.records).is_dir() or any(not path.is_file() for path in inputs):
        parser.error("证据目录或输入文件不存在")
    if args.out and (
        any(args.out.resolve() == path.resolve() for path in inputs)
        or Path(args.records).resolve() in args.out.resolve().parents
    ):
        parser.error("核验摘要请写在证据目录和输入文件之外")

    try:
        if args.continuation:
            if not args.questions or not args.answers:
                parser.error("续跑须传入 --questions 和 --answers")
            args.continuation = args.continuation.resolve()
            managed = {"run-state.json", "run-state.json.lock", "handoff.json", "round-search.csv"}
            if any(path.resolve() == args.continuation / "acceptance.md" for path in inputs):
                parser.error("acceptance.md 保留给续跑核验摘要")
            if (args.continuation.is_relative_to(Path(args.records).resolve())
                or any(path.resolve().parent == args.continuation and path.resolve().name in managed for path in inputs)
                or (args.out and args.out.resolve().parent == args.continuation and args.out.resolve().name in managed)):
                parser.error("续跑目录及其管理文件须与证据输入和核验摘要分开")
            args.continuation.mkdir(parents=True, exist_ok=True)
            with locked(args.continuation / "run-state.json"):
                content, headline, delivery, passed = evaluate(args, setup(args))
                atomic_write(args.continuation / "acceptance.md", content)
        else:
            content, headline, delivery, passed = evaluate(args)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        parser.error(str(exc))
    if args.out:
        if not args.continuation or args.out.resolve() != args.continuation / "acceptance.md":
            args.out.parent.mkdir(parents=True, exist_ok=True)
            atomic_write(args.out, content)
        print(headline)
        print(delivery)
        print(args.out)
    else:
        print(content, end="")
    if args.continuation:
        print(args.continuation / "handoff.json", file=sys.stderr)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
