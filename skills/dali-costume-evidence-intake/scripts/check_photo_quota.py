#!/usr/bin/env python3
"""照片配额验收：技术配额及可选专业配额。"""
import argparse
import sys
from collections import Counter

from audit_metrics import AGES, CORE_AGE_MIN, load_branch_records, photo_failures, photo_metrics

VIEWS = ["正面", "斜侧", "严格侧面", "背面", "特写"]
PARTS = {"head": "头饰", "vest": "领褂", "shirt": "上衣", "apron": "围腰", "trousers": "裤",
         "shoes": "鞋", "silver": "银饰", "ribbon": "飘带", "sash": "腰带", "coat": "外套",
         "textile": "织物", "outer-robe": "外袍"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--branch", required=True)
    ap.add_argument("--level", choices=["web", "field"], default="field")
    ap.add_argument("--min", type=int, default=101)
    ap.add_argument("--matrix", action="store_true", help="打印年龄×视角与部件覆盖矩阵")
    ap.add_argument("--professional", action="store_true", help="同时验收独立物件、年龄代表性和来源集中度")
    a = ap.parse_args()

    if any(x in a.branch.lower() for x in ("comparison", "package")):
        print(f"FAIL: '{a.branch}' 是整包/参照口径，不是真实支系；请用 branch id（如 eryuan-fengyu）")
        sys.exit(2)

    photos, ref_excluded = load_branch_records(a.records, a.branch, photos_only=True)
    metrics = photo_metrics(photos)
    independent_parts = metrics["independent_parts"]

    parts = Counter()
    sources = Counter(p.get("source") or "?" for p in photos)
    for p in photos:
        for x in (p.get("parts") or []):
            parts[x] += 1

    REQ_PARTS = ["head", "vest", "shirt", "apron", "trousers", "shoes", "silver", "sash", "ribbon"]
    person = [p for p in photos if (p.get("subject_type") or "person") == "person"]
    obj = [p for p in photos if p.get("subject_type") in ("garment", "part")]
    pviews = Counter(p.get("angle") or "未标" for p in person)
    pages = Counter(p.get("age_group") or "未标" for p in person)
    pparts = Counter()
    oparts = Counter()
    for p in person:
        for x in (p.get("parts") or []): pparts[x] += 1
    for p in obj:
        for x in (p.get("parts") or []): oparts[x] += 1
    oviews = Counter(p.get("angle") or "未标" for p in obj)
    checks = {
        "总数>=101": len(photos) >= 101,
        "人物>=71": len(person) >= 71,
        "成衣/部件>=30": len(obj) >= 30,
        "人物正面>=1": pviews.get("正面", 0) >= 1,
        "人物斜侧>=1": pviews.get("斜侧", 0) >= 1,
        "人物严格侧面>=1": pviews.get("严格侧面", 0) >= 1,
        "人物背面>=1": pviews.get("背面", 0) >= 1,
        "人物特写>=1": pviews.get("特写", 0) >= 1,
        "人物年龄7档各>=1": all(pages[age] >= 1 for age in AGES),
        "人物核心部件6类": all(pparts.get(x, 0) > 0 for x in ["head", "vest", "shirt", "apron", "trousers", "shoes"]),
        "人物穿着9类": all(pparts.get(x, 0) > 0 for x in ["head", "vest", "shirt", "apron", "trousers", "shoes", "silver", "sash", "ribbon"]),
        "成衣/部件9类齐全": all(oparts.get(x, 0) > 0 for x in REQ_PARTS),
        "成衣/部件正/斜/背>=1": oviews.get("正面", 0) >= 1 and oviews.get("斜侧", 0) >= 1 and oviews.get("背面", 0) >= 1,
        "单页<=12张": max(sources.values()) <= 12 if sources else False,
    }

    for row in metrics["core_ages"]:
        age = row["age"]
        checks[f"{age}实拍人物原照>={CORE_AGE_MIN}（差{row['shortfall']}张）"] = row["shortfall"] == 0
        for view, count in row["views"].items():
            checks[f"{age}{view}>=1"] = count >= 1

    print(f"branch {a.branch}: photos={len(photos)} (人物 {len(person)} / 成衣部件 {len(obj)}), reference_excluded={ref_excluded}")
    print(f"independent_object={len(metrics['independent'])}, derived_crop={len(metrics['crops'])}")
    print(f"独立鞋原图={independent_parts['shoes']}，独立腰带原图={independent_parts['sash']}")
    print("person views: " + ", ".join(f"{k}×{v}" for k, v in pviews.most_common()))
    print("person ages:  " + ", ".join(f"{k}×{v}" for k, v in pages.most_common()))
    print("object views: " + ", ".join(f"{k}×{v}" for k, v in oviews.most_common()))

    print("核心年龄技术配额：")
    for row in metrics["core_ages"]:
        counts = "，".join(f"{view} {n}" for view, n in row["views"].items())
        missing = "、".join(row["missing_views"]) or "无"
        print(f"  {row['age']}：{row['count']}/{CORE_AGE_MIN} 张，差 {row['shortfall']} 张；{counts}；缺视角：{missing}")

    if a.matrix:
        print("\n[覆盖矩阵] 年龄 × 视角")
        header = "年龄".ljust(8) + "".join(v.ljust(8) for v in VIEWS) + "合计"
        print(header)
        for age in AGES:
            row = [sum(1 for p in photos if (p.get("age_group") or "未标") == age and (p.get("angle") or "未标") == v) for v in VIEWS]
            if sum(row):
                print(age.ljust(8) + "".join(str(x).ljust(8) for x in row) + str(sum(row)))
        unk = [sum(1 for p in photos if (p.get("age_group") or "未标") == "未标" and (p.get("angle") or "未标") == v) for v in VIEWS]
        if sum(unk):
            print("未标".ljust(8) + "".join(str(x).ljust(8) for x in unk) + str(sum(unk)))
        print("\n[部件覆盖]")
        for k, label in PARTS.items():
            if parts.get(k):
                print(f"  {label}({k}): {parts[k]}")
        print("\n[来源分布]")
        for s, n in sources.most_common():
            print(f"  {s}: {n}")

    technical_bad = [k for k, ok in checks.items() if not ok]
    if a.professional:
        professional_bad = technical_bad[:]
        professional_bad.extend(photo_failures(metrics))
        print("technical " + ("FAIL: " + "; ".join(technical_bad) if technical_bad else "PASS"))
        print("professional " + ("FAIL: " + "; ".join(professional_bad) if professional_bad else "PASS"))
        sys.exit(0 if not professional_bad else 1)
    print("\nPASS" if not technical_bad else "\nFAIL: " + "; ".join(technical_bad))
    sys.exit(0 if not technical_bad else 1)


if __name__ == "__main__":
    main()
