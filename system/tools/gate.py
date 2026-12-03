#!/usr/bin/env python3
"""绘制闸门：G1（证据装箱）+ G1.5（实拍闸）+ G1.6（比例闸）。

退出码：0 = PASS，10 = 业务 BLOCKED，2 = 输入或运行错误。
阈值全部来自 qc/rules/*.yaml，脚本不写业务数字。
"""
import argparse
import os
import pathlib
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules  # noqa: E402
from gate_checks import (  # noqa: E402
    EXIT_BLOCKED,
    EXIT_INPUT,
    EXIT_PASS,
    GateInputError,
    check_g1_5,
    read_yaml,
    resolve_photo_refs,
)


ROOT = pathlib.Path(__file__).resolve().parents[2]


def check_g1(pack):
    p = rules.params("G1")
    items = pack.get("evidence")
    if not isinstance(items, list):
        raise GateInputError("pack.evidence 必须是 YAML 列表")

    srcs, grades, fails = set(), [], []
    for index, item in enumerate(items):
        if not isinstance(item, dict) or not item.get("id"):
            raise GateInputError(f"evidence[{index}] 必须是含 id 的 mapping")
        evidence_id = item["id"]
        source_dirs = p.get(
            "source_dirs",
            ["01-evidence/literature", "01-evidence/photos", "01-evidence/objects"],
        )
        for base in source_dirs:
            path = ROOT / base / f"{evidence_id}.yaml"
            if path.exists():
                record = read_yaml(path, f"证据 {evidence_id}")
                if record.get("source"):
                    srcs.add(record["source"])
                grades.append(record.get("grade") or record.get("type"))
                break
        else:
            raise GateInputError(f"证据 {evidence_id} 文件不存在")

    minimum = p.get("min_independent_sources")
    if not isinstance(minimum, int):
        raise GateInputError("qc/rules/G1.yaml 缺少有效的 min_independent_sources")
    if len(srcs) < minimum:
        fails.append(f"独立来源仅 {len(srcs)} 份（要求 ≥{minimum}）")
    if p.get("require_grade_a") and "A" not in grades:
        fails.append("无 A 级证据（本规则要求至少 1 条 A 级）")
    elif "A" not in grades:
        print("WARN  无 A 级证据，形制断言需降级标注")
    if p.get("require_claim_sheet") and not (pack["_dir"] / "claim-sheet.md").exists():
        fails.append("缺 claim-sheet.md（G2 未过）")
    if p.get("require_drawable") and not (pack.get("verdict") or {}).get("drawable"):
        fails.append("verdict.drawable = false")
    return fails


def check_g1_6(pack):
    p = rules.params("G1.6")
    fails = []
    proportion_id = pack.get("proportions")
    if not proportion_id:
        fails.append("pack 未挂 proportions（无比例测绘不得动笔）")
        return fails
    if not isinstance(proportion_id, str):
        raise GateInputError("pack.proportions 必须是字符串 ID")

    path = ROOT / "02-form/proportions" / f"{proportion_id}.yaml"
    if not path.exists():
        fails.append(f"proportions/{proportion_id}.yaml 不存在")
        return fails
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise GateInputError(f"02-form/proportions/{proportion_id}.yaml 顶层必须是 mapping")

    if p.get("require_unit") and not (data.get("unit") or {}).get("name"):
        fails.append("缺 unit 基准单位（H=头宽）")
    measures = data.get("measures") or []
    if not isinstance(measures, list):
        raise GateInputError(f"{proportion_id}.measures 必须是列表")
    minimum = p.get("min_measures")
    if not isinstance(minimum, int):
        raise GateInputError("qc/rules/G1.6.yaml 缺少有效的 min_measures")
    if len(measures) < minimum:
        fails.append(f"measure 仅 {len(measures)} 条（要求 ≥{minimum}）")
    sources = data.get("sources") or []
    if not isinstance(sources, list):
        raise GateInputError(f"{proportion_id}.sources 必须是列表")
    views = {(source.get("view") or "") for source in sources if isinstance(source, dict)}
    min_views = p.get("min_source_views")
    if not isinstance(min_views, int):
        raise GateInputError("qc/rules/G1.6.yaml 缺少有效的 min_source_views")
    if len(views) < min_views:
        fails.append(f"测绘仅用 {len(views)} 个角度（要求 ≥{min_views}）")
    drawing_params = data.get("drawing_params") or {}
    if not isinstance(drawing_params, dict):
        raise GateInputError(f"{proportion_id}.drawing_params 必须是 mapping")
    for key in p.get("required_drawing_params", []):
        if drawing_params.get(key) in (None, ""):
            fails.append(f"drawing_params 缺 {key}（画法输入必须可核）")
    allowed = p.get("allowed_status") or []
    if allowed and data.get("status") not in allowed:
        fails.append(f"status={data.get('status')}（须 {'/'.join(allowed)}）")
    return fails


def check_g1_5b(pack):
    p = rules.params("G1.5b")
    fails = []
    branches = [
        path.stem
        for path in (ROOT / "02-form/branches").glob("*.yaml")
        if not path.stem.startswith("_")
    ]
    pack_name = pack["_name"]
    branch = pack.get("branch") or next((b for b in branches if pack_name.endswith(b)), None)
    if not branch:
        return ["无法从 pack 判定支系：请在 pack.yaml 写 branch: <支系 id>"]

    def norm(angle):
        angle = angle or ""
        if "斜" in angle or "3/4" in angle or "四分之三" in angle:
            return "斜侧"
        if "背" in angle:
            return "背面"
        if "正" in angle:
            return "正面"
        if "侧" in angle:
            return "侧面"
        return angle or "未知"

    owned = []
    for path in (ROOT / "01-evidence/photos").glob("E-P*.yaml"):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise GateInputError(f"{path.relative_to(ROOT)} 顶层必须是 mapping")
        if data.get("branch") == branch:
            data["_angle"] = norm(data.get("angle"))
            owned.append(data)

    cropped = [
        data
        for data in owned
        if p.get("exclude_cropped") and "裁切" in str(data.get("note") or "")
    ]
    clean = [data for data in owned if data not in cropped]
    checks = (
        ("min_total", len(owned), "张", "实拍"),
        ("min_close", sum(data.get("distance") in ("close", "macro") for data in owned), "张", "局部/微距"),
        ("min_unworn", sum(data.get("wear_state") in ("flat", "inside_out") for data in owned), "张", "未穿戴平铺/翻里"),
    )
    for key, actual, unit, label in checks:
        required = p.get(key)
        if not isinstance(required, int):
            raise GateInputError(f"qc/rules/G1.5b.yaml 缺少有效的 {key}")
        if actual < required:
            fails.append(f"{label} {actual} {unit}，出书线要求 ≥{required}")

    angles = {data["_angle"] for data in clean}
    missing = [angle for angle in (p.get("required_angles") or []) if angle not in angles]
    if missing:
        fails.append(f"缺角度 {'/'.join(missing)}（裁切件不计）")

    occasions = {data.get("occasion") for data in owned if data.get("occasion")}
    ages = {data.get("age_group") for data in owned if data.get("age_group")}
    for key, values, label in (
        ("min_occasions", occasions, "场合"),
        ("min_age_groups", ages, "人群"),
    ):
        required = p.get(key)
        if not isinstance(required, int):
            raise GateInputError(f"qc/rules/G1.5b.yaml 缺少有效的 {key}")
        if len(values) < required:
            fails.append(f"{label}仅 {len(values)} 类（{'/'.join(sorted(values)) or '无'}），要求 ≥{required}")

    components = {
        child.name
        for child in (ROOT / "02-form/components").iterdir()
        if child.is_dir() and any(path.stem.endswith("-" + branch) for path in child.glob("*.yaml"))
    }
    parts = {part for data in owned for part in (data.get("parts") or [])}
    coverage = len(components & parts) / len(components) if components else 1.0
    min_coverage = p.get("min_part_coverage")
    if not isinstance(min_coverage, (int, float)):
        raise GateInputError("qc/rules/G1.5b.yaml 缺少有效的 min_part_coverage")
    if components and coverage < min_coverage:
        fails.append(
            f"部件实拍覆盖 {len(components & parts)}/{len(components)}"
            f"（{coverage:.0%}），要求 ≥{min_coverage:.0%}"
        )

    redistributable = sum(data.get("license_class") == "redistributable" for data in owned)
    field = sum(data.get("photo_type") == "field" for data in owned)
    for key, actual, label, note in (
        ("min_redistributable", redistributable, "可分发（版权干净、能进书）", ""),
        ("min_field", field, "田野实拍", "（网上转引不能替代三面同人实拍）"),
    ):
        required = p.get(key, 0)
        if not isinstance(required, int):
            raise GateInputError(f"qc/rules/G1.5b.yaml 缺少有效的 {key}")
        if actual < required:
            fails.append(f"{label}仅 {actual} 张，要求 ≥{required}{note}")
    return fails


def result(rule_id, fails):
    return {"rule": rule_id, "status": "BLOCKED" if fails else "PASS", "fails": list(fails)}


def print_result(item):
    rule_id = item["rule"]
    if item["status"] == "PASS":
        print(f"[{rule_id}] PASS")
        return
    for failure in item["fails"]:
        print(f"FAIL  {failure}")
    messages = {
        "G1": "证据不足或尚不可绘制",
        "G1.5": "无多角度实拍不得开画（00-standards/12-photo-first.md）",
        "G1.6": "比例未测绘不得开画（00-standards/13-proportion-sheet.md）",
        "G1.5b": "只够发小红书，不进书稿（docs/PLAN-evidence-expansion.md）",
    }
    print(f"[{rule_id}] BLOCKED  {messages.get(rule_id, '')}".rstrip())


def print_record(out):
    if out is None:
        print("记录未落盘（测试模式：NO_RECORD=1）")
    else:
        print(f"记录已落盘：{pathlib.Path(out).relative_to(ROOT)}")


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", help="01-evidence/packs/<name>")
    parser.add_argument("--tier-b", action="store_true", help="追加 G1.5b 出书线")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    pack_path = pathlib.Path(args.pack)
    if not pack_path.is_absolute():
        pack_path = ROOT / pack_path
    pack_path = pack_path.resolve()
    pack = read_yaml(pack_path / "pack.yaml", "pack.yaml")
    pack["_dir"] = pack_path
    pack["_name"] = pack_path.name
    if not isinstance(pack.get("pack"), str) or not pack["pack"]:
        raise GateInputError("pack.yaml 缺 pack 名称")

    checks = [
        ("G1", check_g1, "证据数量与来源独立性"),
        ("G1.5", lambda data: check_g1_5(resolve_photo_refs(data)), "实拍闸"),
        ("G1.6", check_g1_6, "比例闸"),
    ]
    if args.tier_b:
        checks.append(("G1.5b", check_g1_5b, "出书线"))

    results = []
    for rule_id, checker, title in checks:
        print(f"[{rule_id}] {title} pack {pack['pack']}")
        item = result(rule_id, checker(pack))
        print_result(item)
        results.append(item)

    out = rules.record("packs", pack_path.name, results, inputs=[pack_path / "pack.yaml"])
    print_record(out)
    return EXIT_BLOCKED if any(item["status"] == "BLOCKED" for item in results) else EXIT_PASS


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except GateInputError as exc:
        print(f"ERROR 输入错误：{exc}", file=sys.stderr)
        raise SystemExit(EXIT_INPUT)
    except Exception as exc:
        if os.environ.get("GATE_DEBUG"):
            raise
        print(f"ERROR 运行错误：{exc}", file=sys.stderr)
        raise SystemExit(EXIT_INPUT)
