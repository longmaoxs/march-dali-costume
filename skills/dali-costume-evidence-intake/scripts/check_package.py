#!/usr/bin/env python3
"""支系完整包分类数量检查，最终验收使用 check_professional_gate.py。

用法: python check_package.py --records <目录> --branch <id> [--photos 101] [--professional]
"""
import argparse
from collections import Counter
from pathlib import Path

from check_image_audit import qualified_scope

from audit_metrics import package_failures, package_metrics

def package_check(records, ref_excluded, branch, level="field", min_photos=101, literature=36, oral=1, professional=False, emit=print):
    c = Counter()
    angles = Counter()
    legend = 0
    for record in records:
        kind = record.get("type")
        c[kind] += 1
        if kind == "photo":
            angles[record.get("angle") or "未标"] += 1
        if kind == "literature" and (record.get("genre") == "legend" or record.get("topic") == "传说"):
            legend += 1

    checks = {
        "照片": (c["photo"], c["photo"] >= min_photos, f">={min_photos}"),
        "文献": (c["literature"], c["literature"] >= literature, f">={literature}"),
        "器物": (c["object"], c["object"] >= 1 or level == "web", ">=1（田野级）"),
        "口述": (c["oral"], c["oral"] >= oral or level == "web", f">={oral}（田野级）"),
        "传说": (legend, legend >= 1, ">=1"),
        "反证": (c["negative"], True, "—"),
    }
    emit(f"branch {branch}: " + ", ".join(f"{k}={v[0]}" for k, v in checks.items()) + f", reference_excluded={ref_excluded}")
    emit("angles: " + (", ".join(f"{k}×{v}" for k, v in angles.most_common()) or "—"))
    metrics = package_metrics(records)
    emit(f"已核证据照片={c['photo']}，可公开使用={metrics['publishable']}")
    bad = [f"{key} {count}/{goal}" for key, (count, ok, goal) in checks.items() if not ok]
    if professional:
        emit("完整包分类数量 " + ("FAIL: " + "、".join(bad) if bad else "PASS"))
        emit(f"publishable={metrics['publishable']}/{c['photo']}")
        emit(f"literature records / independent = {metrics['records']} / {metrics['independent']}")
        if not metrics["publishable"]:
            emit("当前支系照片可发布 0 张，仅供内部研究")
        bad.extend(package_failures(metrics, max(36, literature), max(1, oral)))
        emit("专业字段 " + ("FAIL: " + "；".join(bad) if bad else "PASS"))
        return 1 if bad else 0
    if not bad:
        emit("完整包分类数量 PASS")
        return 0
    hint = "（已用反证记录缺口，但不算补齐）" if c["negative"] else ""
    emit("PARTIAL/FAIL: 缺 " + "、".join(bad) + hint)
    return 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--branch", required=True)
    ap.add_argument("--level", choices=["web", "field"], default="field")
    ap.add_argument("--photos", type=int, default=101)
    ap.add_argument("--literature", type=int, default=36)
    ap.add_argument("--oral", type=int, default=1)
    ap.add_argument("--professional", action="store_true", help="同时验收发布字段、独立文献、尺寸和口述授权")
    ap.add_argument("--audit", help="逐图审计 CSV。省略时无已核照片")
    a = ap.parse_args()

    if any(x in a.branch.lower() for x in ("comparison", "package")):
        ap.error("请使用真实支系 ID")
    if not Path(a.records).is_dir():
        ap.error("证据目录不存在")
    try:
        records, references, excluded, _ = qualified_scope(a.records, a.branch, a.audit)
    except (OSError, ValueError) as exc:
        ap.error(str(exc))
    print(f"未纳入配额的受检照片 {len(excluded)} 张")
    if not a.audit:
        print("未提供逐图审计，旧库照片仅作待核盘点")
    result = package_check(records, references, a.branch, a.level, a.photos, a.literature, a.oral, a.professional)
    if excluded or not a.audit:
        print("逐图审计 FAIL")
    return int(result != 0 or bool(excluded) or not a.audit)


if __name__ == "__main__":
    raise SystemExit(main())
