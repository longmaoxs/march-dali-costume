#!/usr/bin/env python3
"""只读扫描实拍证据，输出三支系的覆盖矩阵与 G1.5b 缺口。

矩阵不会宣称某一支系已经完成。它只给出各轴计数、G1.5b 缺口和数据完整性诊断；
正式业务判定仍由 gate.py 产出，并保持 0=PASS / 10=BLOCKED / 2=输入或运行错误。
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path

import yaml


DEFAULT_BRANCHES = ("heqing-dianbei", "heqing-diannan", "dali-zhoucheng")
PHOTO_ID = re.compile(r"E-P\d{3,}")

REQUIRED_PHOTO_FIELDS = (
    "id",
    "type",
    "branch",
    "parts",
    "variants",
    "distance",
    "wear_state",
    "angle",
    "grade",
    "license",
    "license_class",
    "photo_type",
    "url",
    "observed_at",
    "staged",
    "use_for",
    "storage",
    "occlusion",
)
LIST_PHOTO_FIELDS = ("parts", "variants", "use_for")
LICENSE_CLASSES = ("redistributable", "internal-only")
PHOTO_TYPES = ("field", "museum", "archive", "web", "derived")
AGES = ("child", "girl", "young", "middle", "elder", "mixed")
OCCASIONS = ("daily", "labor", "wedding", "funeral", "festival", "ritual", "stage", "unworn")
ANGLES = ("正面", "斜侧", "侧面", "背面", "俯视", "斜前", "未知")
WEAR_STATES = ("worn", "flat", "inside_out", "object", "detail_only", "未知")

NUMERIC_PARAMS = (
    "min_total",
    "min_close",
    "min_unworn",
    "min_occasions",
    "min_age_groups",
    "min_redistributable",
    "min_field",
)


class EvidenceMatrixError(ValueError):
    """规则或输入结构损坏，矩阵不能继续计算。"""


def _read_yaml(path):
    try:
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise EvidenceMatrixError(f"{path}: YAML 读取失败：{exc}") from exc
    if not isinstance(data, dict):
        raise EvidenceMatrixError(f"{path}: 顶层必须是 mapping")
    return data


def load_g1_5b(root):
    path = Path(root) / "qc/rules/G1.5b.yaml"
    if not path.exists():
        raise EvidenceMatrixError(f"{path}: 规则文件不存在")
    rule = _read_yaml(path)
    params = rule.get("params")
    if not isinstance(params, dict):
        raise EvidenceMatrixError(f"{path}: params 必须是 mapping")
    for key in NUMERIC_PARAMS:
        if not isinstance(params.get(key), int):
            raise EvidenceMatrixError(f"{path}: params.{key} 必须是整数")
    for key in ("required_angles", "unworn_states", "close_states"):
        if not isinstance(params.get(key), list):
            raise EvidenceMatrixError(f"{path}: params.{key} 必须是列表")
    if not isinstance(params.get("min_part_coverage"), (int, float)):
        raise EvidenceMatrixError(f"{path}: params.min_part_coverage 必须是数字")
    return params


def normalize_angle(value):
    angle = value or ""
    if "斜" in angle or "3/4" in angle or "四分之三" in angle:
        return "斜侧"
    if "背" in angle:
        return "背面"
    if "正" in angle:
        return "正面"
    if "侧" in angle:
        return "侧面"
    if "俯" in angle:
        return "俯视"
    return angle or "未知"


def _diag(code, message, **fields):
    item = {"code": code, "message": message}
    item.update(fields)
    return item


def sort_diagnostics(items):
    return sorted(
        items,
        key=lambda item: (
            item.get("code", ""),
            item.get("photo", ""),
            item.get("pack", ""),
            item.get("field", ""),
            item.get("message", ""),
        ),
    )


def validate_photo_data(data, path, root):
    """返回单张实拍的结构与许可诊断；空列表表示通过照片登记 schema。"""
    root = Path(root)
    path = Path(path)
    rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path)
    raw_id = data.get("id")
    photo_id = raw_id if isinstance(raw_id, str) and raw_id else path.stem
    errors = []

    for field in REQUIRED_PHOTO_FIELDS:
        if field not in data or data.get(field) in (None, ""):
            errors.append(
                _diag(
                    "missing_required_field",
                    f"{rel}: 缺必填字段 {field}",
                    photo=photo_id,
                    path=rel,
                    field=field,
                )
            )

    if data.get("type") != "photo":
        errors.append(_diag("invalid_photo_type_value", f"{rel}: type 必须是 photo", photo=photo_id, path=rel))
    if not isinstance(data.get("branch"), str) or not data.get("branch").strip():
        errors.append(_diag("invalid_branch", f"{rel}: branch 必须是非空字符串", photo=photo_id, path=rel))
    if not isinstance(raw_id, str) or not PHOTO_ID.fullmatch(raw_id):
        errors.append(_diag("invalid_photo_id", f"{rel}: id 非法（应形如 E-P001）", photo=photo_id, path=rel))
    elif raw_id != path.stem:
        errors.append(
            _diag(
                "photo_id_filename_mismatch",
                f"{rel}: id={raw_id} 与文件名 {path.stem} 不一致",
                photo=photo_id,
                path=rel,
            )
        )

    for field in LIST_PHOTO_FIELDS:
        if field in data and not isinstance(data.get(field), list):
            errors.append(_diag("invalid_field_type", f"{rel}: {field} 必须是列表", photo=photo_id, path=rel, field=field))
        elif isinstance(data.get(field), list) and any(
            not isinstance(value, str) or not value.strip() for value in data[field]
        ):
            errors.append(
                _diag(
                    "invalid_field_value",
                    f"{rel}: {field} 只能包含非空字符串",
                    photo=photo_id,
                    path=rel,
                    field=field,
                )
            )
    if isinstance(data.get("parts"), list) and not data["parts"]:
        errors.append(_diag("empty_required_list", f"{rel}: parts 不能为空", photo=photo_id, path=rel, field="parts"))
    if not isinstance(data.get("staged"), bool):
        errors.append(_diag("invalid_field_type", f"{rel}: staged 必须是布尔值", photo=photo_id, path=rel, field="staged"))
    if not isinstance(data.get("occlusion"), (int, float)) or isinstance(data.get("occlusion"), bool):
        errors.append(
            _diag(
                "invalid_field_type",
                f"{rel}: occlusion 必须是 0–1 的数字",
                photo=photo_id,
                path=rel,
                field="occlusion",
            )
        )
    elif not 0 <= data["occlusion"] <= 1:
        errors.append(
            _diag(
                "invalid_field_value",
                f"{rel}: occlusion 必须在 0–1 之间",
                photo=photo_id,
                path=rel,
                field="occlusion",
            )
        )
    if data.get("storage") not in ("local", "external"):
        errors.append(
            _diag(
                "invalid_field_value",
                f"{rel}: storage 必须是 local / external",
                photo=photo_id,
                path=rel,
                field="storage",
            )
        )
    if data.get("grade") not in ("A", "B", "C"):
        errors.append(
            _diag(
                "invalid_field_value",
                f"{rel}: grade 必须是 A / B / C",
                photo=photo_id,
                path=rel,
                field="grade",
            )
        )

    license_class = data.get("license_class")
    if license_class not in LICENSE_CLASSES:
        errors.append(
            _diag(
                "invalid_license_class",
                f"{rel}: license_class 必须是 {' / '.join(LICENSE_CLASSES)}",
                photo=photo_id,
                path=rel,
                field="license_class",
            )
        )
    photo_type = data.get("photo_type")
    if photo_type not in PHOTO_TYPES:
        errors.append(
            _diag(
                "invalid_photo_type",
                f"{rel}: photo_type 必须是 {' / '.join(PHOTO_TYPES)}",
                photo=photo_id,
                path=rel,
                field="photo_type",
            )
        )

    if data.get("wear_state") == "worn":
        for field in ("occasion", "age_group"):
            if data.get(field) in (None, ""):
                errors.append(
                    _diag(
                        "missing_conditional_field",
                        f"{rel}: 穿着照缺必填字段 {field}",
                        photo=photo_id,
                        path=rel,
                        field=field,
                    )
                )
    if data.get("storage") == "local" and (
        not isinstance(data.get("width_px"), int)
        or isinstance(data.get("width_px"), bool)
        or data["width_px"] <= 0
    ):
        errors.append(
            _diag(
                "missing_conditional_field",
                f"{rel}: 本地原图缺有效 width_px",
                photo=photo_id,
                path=rel,
                field="width_px",
            )
        )
    if photo_type == "field" and not data.get("consent_id"):
        errors.append(
            _diag(
                "missing_conditional_field",
                f"{rel}: 田野实拍缺 consent_id",
                photo=photo_id,
                path=rel,
                field="consent_id",
            )
        )
    if photo_type in ("museum", "archive", "web") and not data.get("url"):
        errors.append(_diag("missing_url", f"{rel}: 非田野来源必须写 url", photo=photo_id, path=rel))
    return errors


def scan_photos(root):
    root = Path(root)
    records = []
    errors = []
    for path in sorted((root / "01-evidence/photos").glob("E-P*.yaml")):
        try:
            data = _read_yaml(path)
        except EvidenceMatrixError as exc:
            errors.append(_diag("invalid_yaml", str(exc), path=path.name))
            continue
        raw_id = data.get("id")
        photo_id = raw_id if isinstance(raw_id, str) and raw_id else path.stem
        records.append({"id": photo_id, "path": path, "data": data})
        errors.extend(validate_photo_data(data, path, root))
    return records, errors


def duplicate_phash_diagnostics(records):
    groups = {}
    for record in records:
        phash = record["data"].get("phash")
        if isinstance(phash, str) and phash.strip():
            groups.setdefault(phash.strip(), []).append(record)
    errors = []
    for phash, items in sorted(groups.items()):
        if len(items) < 2:
            continue
        photos = sorted(item["id"] for item in items)
        branches = sorted({item["data"].get("branch") for item in items if item["data"].get("branch")})
        errors.append(
            _diag(
                "duplicate_phash",
                f"重复 phash {phash}: {', '.join(photos)}",
                phash=phash,
                photos=photos,
                branches=branches,
            )
        )
    return errors


def declared_components(root):
    root = Path(root)
    result = {}
    for path in sorted((root / "02-form/components").glob("**/*.yaml")):
        try:
            data = _read_yaml(path)
        except EvidenceMatrixError:
            continue
        branch = data.get("branch")
        part = data.get("type") or path.parent.name
        if branch and part:
            result.setdefault(branch, set()).add(str(part))
    return {branch: sorted(parts) for branch, parts in result.items()}


def pack_photo_refs(root):
    root = Path(root)
    refs = []
    for pack_path in sorted((root / "01-evidence/packs").glob("*/pack.yaml")):
        try:
            data = _read_yaml(pack_path)
        except EvidenceMatrixError:
            continue
        branch = data.get("branch")
        pack = pack_path.parent.name
        for field in ("photos", "photo_refs"):
            entries = data.get(field)
            if entries is None:
                continue
            if not isinstance(entries, list):
                continue
            for entry in entries:
                if isinstance(entry, str):
                    photo_id = entry
                elif isinstance(entry, dict):
                    photo_id = entry.get("id")
                else:
                    photo_id = None
                if isinstance(photo_id, str):
                    refs.append({"pack": pack, "branch": branch, "field": field, "photo": photo_id})
    return refs


def unknown_photo_diagnostics(root, records):
    known = {record["id"] for record in records}
    errors = []
    for ref in pack_photo_refs(root):
        if ref["photo"] not in known:
            errors.append(
                _diag(
                    "unknown_photo_ref",
                    f"{ref['pack']}: {ref['field']} 引用了未登记照片 {ref['photo']}",
                    pack=ref["pack"],
                    branch=ref["branch"] or "",
                    photo=ref["photo"],
                    field=ref["field"],
                )
            )
    return errors


def _axis_counts(photos, key, order, normalize=lambda value: value):
    values = list(order)
    counts = {value: 0 for value in values if value != "未知"}
    unknown = 0
    for record in photos:
        raw = record["data"].get(key)
        if isinstance(raw, list):
            items = []
            for item in raw:
                if item not in items:
                    items.append(item)
        else:
            items = [raw]
        for item in items:
            value = normalize(item) if isinstance(item, str) and item else "未知"
            if value in (None, ""):
                value = "未知"
            if value == "未知":
                unknown += 1
            else:
                counts[value] = counts.get(value, 0) + 1
    if "未知" in values or unknown:
        counts["未知"] = unknown
    return dict(sorted(counts.items()))


def _gap(actual, required):
    return max(0, required - actual)


def analyze_branch(branch, records, components, params):
    owned = sorted(
        (record for record in records if record["data"].get("branch") == branch),
        key=lambda record: record["id"],
    )
    excluded = [
        record
        for record in owned
        if params.get("exclude_cropped") and "裁切" in str(record["data"].get("note") or "")
    ]
    clean = [record for record in owned if record not in excluded]

    close_states = set(params["close_states"])
    unworn_states = set(params["unworn_states"])
    required_angles = list(params["required_angles"])
    angle_counts = _axis_counts(clean, "angle", ANGLES, normalize_angle)
    present_angles = [angle for angle in required_angles if angle_counts.get(angle, 0)]
    missing_angles = [angle for angle in required_angles if angle not in present_angles]

    occasions = {
        record["data"].get("occasion")
        for record in owned
        if isinstance(record["data"].get("occasion"), str) and record["data"]["occasion"].strip()
    }
    ages = {
        record["data"].get("age_group")
        for record in owned
        if isinstance(record["data"].get("age_group"), str) and record["data"]["age_group"].strip()
    }
    redistributable = sum(
        record["data"].get("license_class") == "redistributable" for record in owned
    )
    field = sum(record["data"].get("photo_type") == "field" for record in owned)

    counts = {
        "total": len(owned),
        "close": sum(record["data"].get("distance") in close_states for record in owned),
        "unworn": sum(record["data"].get("wear_state") in unworn_states for record in owned),
        "occasions": len(occasions),
        "age_groups": len(ages),
        "redistributable": redistributable,
        "field": field,
    }
    gaps = {
        "total": _gap(counts["total"], params["min_total"]),
        "close": _gap(counts["close"], params["min_close"]),
        "unworn": _gap(counts["unworn"], params["min_unworn"]),
        "occasions": _gap(counts["occasions"], params["min_occasions"]),
        "age_groups": _gap(counts["age_groups"], params["min_age_groups"]),
        "redistributable": _gap(counts["redistributable"], params["min_redistributable"]),
        "field": _gap(counts["field"], params["min_field"]),
        "angles": len(missing_angles),
    }

    declared = sorted(components.get(branch, []))
    observed = sorted(
        {
            part
            for record in owned
            for part in (
                record["data"].get("parts")
                if isinstance(record["data"].get("parts"), list)
                else []
            )
            if isinstance(part, str) and part.strip()
        }
    )
    all_parts = sorted(set(declared) | set(observed))
    covered = [part for part in declared if part in observed]
    missing_parts = [part for part in declared if part not in observed]
    required_parts = math.ceil(len(declared) * params["min_part_coverage"])
    part_gap = max(0, required_parts - len(covered))
    gaps["parts"] = part_gap

    angle_by_part = {}
    for part in all_parts:
        angle_by_part[part] = {angle: 0 for angle in required_angles}
        angle_by_part[part]["其它"] = 0
        for record in clean:
            photo_parts = record["data"].get("parts")
            if not isinstance(photo_parts, list) or part not in photo_parts:
                continue
            angle = normalize_angle(record["data"].get("angle"))
            if angle in required_angles:
                angle_by_part[part][angle] += 1
            else:
                angle_by_part[part]["其它"] += 1

    axes = {
        "parts": _axis_counts(owned, "parts", all_parts),
        "variants": _axis_counts(owned, "variants", ()),
        "age_group": _axis_counts(owned, "age_group", AGES),
        "occasion": _axis_counts(owned, "occasion", OCCASIONS),
        "angle": angle_counts,
        "wear_state": _axis_counts(owned, "wear_state", WEAR_STATES),
        "license_class": _axis_counts(owned, "license_class", LICENSE_CLASSES),
        "photo_type": _axis_counts(owned, "photo_type", PHOTO_TYPES),
    }

    return {
        "photos": len(owned),
        "photo_ids": [record["id"] for record in owned],
        "excluded_cropped": sorted(record["id"] for record in excluded),
        "axes": axes,
        "angle": {
            "required": required_angles,
            "present": present_angles,
            "missing": missing_angles,
            "counts": {angle: angle_counts.get(angle, 0) for angle in required_angles},
            "eligible_photos": len(clean),
        },
        "part_coverage": {
            "declared": declared,
            "observed": observed,
            "covered": covered,
            "missing": missing_parts,
            "covered_count": len(covered),
            "declared_count": len(declared),
            "required_count": required_parts,
            "coverage_ratio": round(len(covered) / len(declared), 3) if declared else 1.0,
            "angle_by_part": angle_by_part,
        },
        "g1_5b": {
            "required": {
                "total": params["min_total"],
                "angles": required_angles,
                "close": params["min_close"],
                "unworn": params["min_unworn"],
                "occasions": params["min_occasions"],
                "age_groups": params["min_age_groups"],
                "parts": required_parts,
                "redistributable": params["min_redistributable"],
                "field": params["min_field"],
            },
            "counts": counts,
            "gaps": gaps,
        },
    }


def build_matrix(root, branches=None):
    root = Path(root).resolve()
    params = load_g1_5b(root)
    records, errors = scan_photos(root)
    errors.extend(duplicate_phash_diagnostics(records))
    errors.extend(unknown_photo_diagnostics(root, records))
    components = declared_components(root)
    selected = list(branches or DEFAULT_BRANCHES)
    return {
        "branches": {
            branch: analyze_branch(branch, records, components, params) for branch in selected
        },
        "diagnostics": {"errors": sort_diagnostics(errors)},
    }


def diagnostic_text(item):
    code = item.get("code")
    if code == "duplicate_phash":
        return f"{code}: {', '.join(item.get('photos', []))}"
    if code == "unknown_photo_ref":
        return f"{code}: {item.get('pack')} -> {item.get('photo')}"
    return f"{code}: {item.get('message', '')}"


def print_human(matrix):
    for branch, data in sorted(matrix["branches"].items()):
        coverage = data["g1_5b"]
        gaps = coverage["gaps"]
        parts = data["part_coverage"]
        print(f"[{branch}] photos={data['photos']}")
        print(
            "  G1.5b  counts: "
            f"total={coverage['counts']['total']} close={coverage['counts']['close']} "
            f"unworn={coverage['counts']['unworn']} occasions={coverage['counts']['occasions']} "
            f"age_groups={coverage['counts']['age_groups']} "
            f"redistributable={coverage['counts']['redistributable']} "
            f"field={coverage['counts']['field']}"
        )
        print(
            "  G1.5b  gaps:   "
            f"total={gaps['total']} close={gaps['close']} unworn={gaps['unworn']} "
            f"occasions={gaps['occasions']} age_groups={gaps['age_groups']} "
            f"redistributable={gaps['redistributable']} field={gaps['field']} "
            f"angles={gaps['angles']} parts={gaps['parts']}"
        )
        print(
            f"  angles present={','.join(data['angle']['present']) or '-'} "
            f"missing={','.join(data['angle']['missing']) or '-'}"
        )
        print(
            f"  parts covered={parts['covered_count']}/{parts['declared_count']} "
            f"required={parts['required_count']} missing={','.join(parts['missing']) or '-'}"
        )
        for key in ("parts", "variants", "age_group", "occasion", "angle", "wear_state", "license_class", "photo_type"):
            values = " ".join(f"{name}={count}" for name, count in data["axes"][key].items())
            print(f"  axis {key}: {values or '-'}")
    errors = matrix["diagnostics"]["errors"]
    for item in errors:
        print(f"ERROR {diagnostic_text(item)}")
    if errors:
        print(f"diagnostics: {len(errors)} error(s)")


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="输出稳定排序的 JSON")
    parser.add_argument("--branch", action="append", help="只扫描指定支系，可重复")
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parents[2]),
        help="仓库根目录（默认当前仓库，测试可指向临时 fixture）",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        matrix = build_matrix(args.root, args.branch or DEFAULT_BRANCHES)
    except EvidenceMatrixError as exc:
        print(f"ERROR 输入错误：{exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"ERROR 运行错误：{exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(matrix, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print_human(matrix)
    if matrix["diagnostics"]["errors"]:
        return 2
    has_gaps = any(
        any(gap for gap in branch["g1_5b"]["gaps"].values())
        for branch in matrix["branches"].values()
    )
    return 10 if has_gaps else 0


if __name__ == "__main__":
    raise SystemExit(main())
