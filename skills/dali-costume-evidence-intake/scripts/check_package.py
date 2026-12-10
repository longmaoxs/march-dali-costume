#!/usr/bin/env python3
"""支系完整包验收：照片 / 文献 / 器物 / 口述传说 / 反证 五件是否齐。

用法: python check_package.py --records <目录> --branch <id> [--photos 101] [--professional]
"""
import argparse
import sys
from collections import Counter

from audit_metrics import load_branch_records, package_failures, package_metrics

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--branch", required=True)
    ap.add_argument("--level", choices=["web", "field"], default="field")
    ap.add_argument("--photos", type=int, default=101)
    ap.add_argument("--literature", type=int, default=36)
    ap.add_argument("--oral", type=int, default=1)
    ap.add_argument("--professional", action="store_true", help="同时验收发布字段、独立文献、尺寸和口述授权")
    a = ap.parse_args()

    if any(x in a.branch.lower() for x in ("comparison", "package")):
        print(f"FAIL: '{a.branch}' 是整包/参照口径，不是真实支系；请用 branch id（如 eryuan-fengyu）")
        sys.exit(2)

    records, ref_excluded = load_branch_records(a.records, a.branch)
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
        "照片": (c["photo"], c["photo"] >= a.photos, f">={a.photos}"),
        "文献": (c["literature"], c["literature"] >= a.literature, f">={a.literature}"),
        "器物": (c["object"], c["object"] >= 1 or a.level == "web", ">=1（田野级）"),
        "口述": (c["oral"], c["oral"] >= a.oral or a.level == "web", f">={a.oral}（田野级）"),
        "传说": (legend, legend >= 1, ">=1"),
        "反证": (c["negative"], True, "—"),
    }
    print(f"branch {a.branch}: " + ", ".join(f"{k}={v[0]}" for k, v in checks.items()) + f", reference_excluded={ref_excluded}")
    print("angles: " + ", ".join(f"{k}×{v}" for k, v in angles.most_common()) or "angles: —")
    bad = [k for k, v in checks.items() if not v[1] and k != "反证"]
    if a.professional:
        metrics = package_metrics(records)
        print("technical " + ("FAIL: " + "、".join(bad) if bad else "PASS"))
        print(f"publishable={metrics['publishable']}/{c['photo']}")
        print(f"literature records / independent = {metrics['records']} / {metrics['independent']}")
        if not metrics["publishable"]:
            print("当前支系照片可发布 0 张，仅供内部研究")
        bad.extend(package_failures(metrics, max(36, a.literature), max(1, a.oral)))
        print("professional " + ("FAIL: " + "；".join(bad) if bad else "PASS"))
        sys.exit(1 if bad else 0)
    if not bad:
        print("PASS")
        sys.exit(0)
    hint = "（已用反证记录缺口，但不算补齐）" if c["negative"] else ""
    print("PARTIAL/FAIL: 缺 " + "、".join(bad) + hint)
    sys.exit(1)

if __name__ == "__main__":
    main()
