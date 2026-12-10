#!/usr/bin/env python3
"""照片完整包配额及可选专业配额。"""
import argparse
from collections import Counter
from pathlib import Path

from check_image_audit import qualified_scope

from audit_metrics import AGES, CORE_AGE_MIN, can_publish_photo, photo_failures, photo_metrics

VIEWS = ["正面", "斜侧", "严格侧面", "背面", "特写"]
PARTS = {"head": "头饰", "vest": "领褂", "shirt": "上衣", "apron": "围腰", "trousers": "裤",
         "shoes": "鞋", "silver": "银饰", "ribbon": "飘带", "sash": "腰带", "coat": "外套",
         "textile": "织物", "outer-robe": "外袍"}


def quota_check(photos, ref_excluded, branch, minimum=101, matrix=False, professional=False, emit=print):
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
        f"总数>={minimum}（差 {max(0, minimum - len(photos))} 张）": len(photos) >= minimum,
        f"人物>=71（差 {max(0, 71 - len(person))} 张）": len(person) >= 71,
        f"成衣/部件>=30（差 {max(0, 30 - len(obj))} 张）": len(obj) >= 30,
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

    emit(f"branch {branch}: photos={len(photos)} (人物 {len(person)} / 成衣部件 {len(obj)}), reference_excluded={ref_excluded}")
    emit(f"已核证据照片={len(photos)}，可公开使用={sum(map(can_publish_photo, photos))}")
    emit(f"independent_object={len(metrics['independent'])}, derived_crop={len(metrics['crops'])}")
    emit(f"独立鞋原图={independent_parts['shoes']}，独立腰带原图={independent_parts['sash']}")
    emit("person views: " + ", ".join(f"{k}×{v}" for k, v in pviews.most_common()))
    emit("person ages:  " + ", ".join(f"{k}×{v}" for k, v in pages.most_common()))
    emit("object views: " + ", ".join(f"{k}×{v}" for k, v in oviews.most_common()))

    emit("核心年龄完整包配额：")
    for row in metrics["core_ages"]:
        counts = "，".join(f"{view} {n}" for view, n in row["views"].items())
        missing = "、".join(row["missing_views"]) or "无"
        emit(f"  {row['age']}：{row['count']}/{CORE_AGE_MIN} 张，差 {row['shortfall']} 张；{counts}；缺视角：{missing}")

    if matrix:
        emit("\n[覆盖矩阵] 年龄 × 视角")
        header = "年龄".ljust(8) + "".join(v.ljust(8) for v in VIEWS) + "合计"
        emit(header)
        for age in AGES:
            row = [sum(1 for p in photos if (p.get("age_group") or "未标") == age and (p.get("angle") or "未标") == v) for v in VIEWS]
            if sum(row):
                emit(age.ljust(8) + "".join(str(x).ljust(8) for x in row) + str(sum(row)))
        unk = [sum(1 for p in photos if (p.get("age_group") or "未标") == "未标" and (p.get("angle") or "未标") == v) for v in VIEWS]
        if sum(unk):
            emit("未标".ljust(8) + "".join(str(x).ljust(8) for x in unk) + str(sum(unk)))
        emit("\n[部件覆盖]")
        for k, label in PARTS.items():
            if parts.get(k):
                emit(f"  {label}({k}): {parts[k]}")
        emit("\n[来源分布]")
        for s, n in sources.most_common():
            emit(f"  {s}: {n}")

    coverage_gaps = [k for k, ok in checks.items() if not ok]
    if professional:
        professional_bad = coverage_gaps[:]
        professional_bad.extend(photo_failures(metrics))
        emit("完整包照片配额 " + ("FAIL: " + "; ".join(coverage_gaps) if coverage_gaps else "PASS"))
        emit("专业 " + ("FAIL: " + "; ".join(professional_bad) if professional_bad else "PASS"))
        return 0 if not professional_bad else 1
    emit("完整包照片配额 PASS" if not coverage_gaps else "完整包照片配额 FAIL: " + "；".join(coverage_gaps))
    return 0 if not coverage_gaps else 1


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--branch", required=True)
    ap.add_argument("--level", choices=["web", "field"], default="field")
    ap.add_argument("--min", type=int, default=101)
    ap.add_argument("--matrix", action="store_true", help="打印年龄×视角与部件覆盖矩阵")
    ap.add_argument("--professional", action="store_true", help="同时验收独立物件、年龄代表性和来源集中度")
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
    photos = [record for record in records if record["type"] == "photo"]
    result = quota_check(photos, references, a.branch, max(101, a.min), a.matrix, a.professional)
    if excluded or not a.audit:
        print("逐图审计 FAIL")
    return int(result != 0 or bool(excluded) or not a.audit)


if __name__ == "__main__":
    raise SystemExit(main())
