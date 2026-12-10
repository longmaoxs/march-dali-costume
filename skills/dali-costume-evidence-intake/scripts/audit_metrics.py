"""支系配额与专业审核共用的只读统计。"""
import math
import os
import re
from collections import Counter
from urllib.parse import parse_qsl, urlencode, urlsplit

import yaml

from check_records import license_class


AGES = ["幼童", "儿童", "少女", "青年", "中年", "老年", "新娘"]
CORE_AGES = ["少女", "青年", "新娘", "中年", "老年"]
CORE_AGE_MIN = 10
CORE_AGE_ANGLES = {
    "正面": "正面", "斜侧": "侧面", "严格侧面": "侧面", "背面": "背面",
}
CORE_AGE_VIEWS = ("正面", "侧面", "背面")
NON_PERSON_ORIGINAL_TYPES = {"object", "detail", "board", "display-board", "exhibit-board", "展板", "展板图"}
OBJECT_TYPES = ("garment", "part")
OBJECT_CLASSES = ("vest", "apron", "shoes", "silver", "sash", "ribbon", "trousers")
DIMENSION_TEXT = re.compile(r"(?<![\d.−-])(\d+(?:\.\d+)?)\s*(?:mm|cm|m|毫米|厘米|米)(?![a-z])", re.I)


def load_branch_records(folder, branch=None, *, photos_only=False, include_references=False):
    records = []
    reference_excluded = 0
    for root, dirs, names in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in ("_dups", "_bad", "photo-candidates"))
        for name in sorted(names):
            if not name.endswith((".yaml", ".yml")):
                continue
            try:
                with open(os.path.join(root, name), encoding="utf-8") as handle:
                    record = yaml.safe_load(handle)
            except (OSError, UnicodeError, yaml.YAMLError):
                continue
            if not isinstance(record, dict) or not record.get("type") or (photos_only and record.get("type") != "photo"):
                continue
            scope = record.get("branches") or record.get("branch")
            branches = scope if isinstance(scope, list) else [scope]
            if branch is not None and branch not in branches:
                continue
            status = str(record.get("status") or "").strip().lower()
            if str(record.get("candidate_only")).strip().lower() == "true" or status in {
                "candidate_only", "candidate", "rejected", "failed", "duplicate", "superseded",
            }:
                continue
            if is_reference(record):
                reference_excluded += 1
                if not include_references:
                    continue
            records.append(record)
    return records, reference_excluded


def is_reference(record):
    return str(record.get("reference_only")).lower() == "true"


def page_key(source):
    if not source:
        return ""
    source = str(source).strip()
    try:
        parsed = urlsplit(source)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return source
        host = parsed.hostname.removeprefix("www.")
        port = parsed.port
    except ValueError:
        return source
    if port and (parsed.scheme, port) not in (("http", 80), ("https", 443)):
        host = f"{host}:{port}"
    params = [
        (key, value) for key, value in parse_qsl(parsed.query, keep_blank_values=True)
        if not key.lower().startswith("utm_") and key.lower() not in ("fbclid", "gclid")
    ]
    query = urlencode(sorted(params))
    return host + (parsed.path.rstrip("/") or "/") + (f"?{query}" if query else "")


def is_crop(photo):
    return bool(photo.get("derived_from") or photo.get("crop") or photo.get("independent_capture") is False)


def object_photos(photos):
    independent, crops = [], []
    for photo in photos:
        if photo.get("subject_type") in OBJECT_TYPES:
            (crops if is_crop(photo) else independent).append(photo)
    return independent, crops


def core_age_quota(photos):
    counts = {age: Counter() for age in CORE_AGES}
    for photo in photos:
        age = photo.get("age_group")
        if age not in counts or photo.get("subject_type") != "person":
            continue
        if is_reference(photo) or is_crop(photo) or str(photo.get("independent_capture")).lower() == "false":
            continue
        if str(photo.get("photo_type") or "").strip().lower() in NON_PERSON_ORIGINAL_TYPES:
            continue
        if photo.get("wear_state") in ("flat", "display", "mannequin"):
            continue
        counts[age][CORE_AGE_ANGLES.get(photo.get("angle"), "其他")] += 1

    rows = []
    for age, views in counts.items():
        n = sum(views.values())
        rows.append({
            "age": age,
            "count": n,
            "views": {view: views[view] for view in CORE_AGE_VIEWS},
            "shortfall": max(0, CORE_AGE_MIN - n),
            "missing_views": [view for view in CORE_AGE_VIEWS if not views[view]],
        })
    return rows


def photo_metrics(photos):
    persons = [p for p in photos if (p.get("subject_type") or "person") == "person"]
    independent, crops = object_photos(photos)
    ages = Counter(
        p.get("age_group") if p.get("age_group") in (*AGES, "混合") else "未标"
        for p in persons
    )
    domains = Counter()
    families = Counter()
    pages = Counter()
    for photo in photos:
        source = photo.get("source") or ""
        try:
            domain = (urlsplit(str(source)).hostname or "").removeprefix("www.")
        except ValueError:
            domain = ""
        domain = domain or "未识别域名"
        domains[domain] += 1
        families[photo.get("source_family") or domain] += 1
        pages[page_key(source) or "未识别页面"] += 1
    return {
        "persons": len(persons),
        "independent": independent,
        "crops": crops,
        "ages": ages,
        "core_ages": core_age_quota(photos),
        "independent_parts": Counter(part for p in independent for part in set(p.get("parts") or [])),
        "crop_parts": Counter(part for p in crops for part in set(p.get("parts") or [])),
        "domains": domains,
        "top_domains": [(domain, n) for domain, n in domains.most_common() if domain != "未识别域名"][:3],
        "families": families,
        "pages": pages,
    }


def photo_failures(metrics):
    failures = []
    independent = len(metrics["independent"])
    if independent < 8:
        failures.append(f"独立物件 {independent} 张，要求 ≥8 张")
    classes = [part for part in OBJECT_CLASSES if metrics["independent_parts"][part]]
    if len(classes) < 5:
        failures.append(f"指定独立物件类别 {len(classes)}/7 类，要求 ≥5 类")
    for part, label in (("shoes", "鞋"), ("sash", "腰带")):
        if not metrics["independent_parts"][part]:
            failures.append(f"独立{label}原图 0 张，要求 ≥1 张")
    ages = metrics["ages"]
    thin = [f"{age} {ages[age]} 张" for age in AGES if ages[age] < 3]
    if thin:
        failures.append("薄年龄档（要求各 ≥3 张）：" + "、".join(thin))
    unknown = ages["混合"] + ages["未标"]
    total = metrics["persons"]
    if total and unknown * 5 > total:
        failures.append(f"混合与未标年龄 {unknown}/{total}（{unknown / total:.1%}），要求 ≤20%")

    counts = metrics["domains"]
    top3 = sum(n for _, n in metrics["top_domains"])
    maximum = max(metrics["pages"].values(), default=0)
    total_photos = sum(counts.values())
    if top3 * 10 > total_photos * 7:
        failures.append(f"来源集中：前三域名 {top3}/{total_photos}（{top3 / total_photos:.1%}），要求 ≤70%")
    if maximum > 12:
        failures.append(f"来源集中：单页最多 {maximum} 张，要求 ≤12 张")
    if counts["未识别域名"]:
        failures.append(f"{counts['未识别域名']} 张照片的来源域名未识别，无法完整核验来源集中度")
    return failures


def has_numeric_dimensions(value):
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return math.isfinite(value) and value > 0
    if isinstance(value, dict):
        return any(
            has_numeric_dimensions(item) for key, item in value.items()
            if str(key).lower() not in {"note", "备注", "source", "来源", "year", "date", "unit"}
        )
    if isinstance(value, list):
        return any(has_numeric_dimensions(item) for item in value)
    if isinstance(value, str):
        return not re.search(r"约|左右|估算|待测|approx", value, re.I) and any(
            float(match.group(1)) > 0
            for match in DIMENSION_TEXT.finditer(value)
        )
    return False


def can_publish_photo(photo):
    if photo.get("publishable") is not True or license_class(photo.get("license")) != "public":
        return False
    rights = photo.get("portrait_rights")
    if rights in ("public", "consented"):
        return True
    return (
        rights == "not-applicable" and photo.get("subject_type") in OBJECT_TYPES
        and not is_crop(photo)
    )


def package_metrics(records):
    photos = [r for r in records if r.get("type") == "photo"]
    literature = [r for r in records if r.get("type") == "literature"]
    independent = set()
    seen_pages = set()
    for record in sorted(literature, key=lambda r: (not bool(r.get("source_family")), str(r.get("id")))):
        source = page_key(record.get("original_source") or record.get("source"))
        if record.get("independent") is not True or not source or source in seen_pages:
            continue
        seen_pages.add(source)
        independent.add(record.get("source_family") or source)

    objects = [r for r in records if r.get("type") == "object"]
    without_holder = [str(r.get("id") or "未标 ID") for r in objects if not r.get("holder")]
    without_dimensions = [
        str(r.get("id") or "未标 ID") for r in objects
        if not (
            r.get("dimensions_verified") is True or has_numeric_dimensions(r.get("dimensions"))
        )
    ]
    oral = [r for r in records if r.get("type") == "oral"]
    without_consent = [str(r.get("id") or "未标 ID") for r in oral if r.get("consent") not in ("known", "authorized")]
    permissions = Counter()
    invalid_publishable = []
    for photo in photos:
        license_label = str(photo.get("license") or "未标")
        publishable = can_publish_photo(photo)
        if photo.get("publishable") is True and not publishable:
            invalid_publishable.append(str(photo.get("id") or "未标 ID"))
        permissions[(license_label, publishable)] += 1
    return {
        "permissions": permissions,
        "publishable": sum(n for (_, allowed), n in permissions.items() if allowed),
        "invalid_publishable": invalid_publishable,
        "records": len(literature),
        "independent": len(independent),
        "objects": len(objects),
        "without_holder": sorted(without_holder),
        "without_dimensions": sorted(without_dimensions),
        "oral": len(oral),
        "without_consent": sorted(without_consent),
    }


def package_failures(metrics, literature_min=36, oral_min=1):
    failures = []
    if metrics["independent"] < literature_min:
        status = "记录达标、独立来源不足" if metrics["records"] >= literature_min else "记录和独立来源不足"
        failures.append(
            f"文献{status}（records / independent = {metrics['records']} / "
            f"{metrics['independent']}，独立来源要求 ≥{literature_min}）"
        )
    if not metrics["objects"]:
        failures.append("缺少有持有者和核实尺寸的本支系器物")
    if metrics["without_holder"]:
        failures.append("器物缺持有者：" + "、".join(metrics["without_holder"]))
    if metrics["without_dimensions"]:
        failures.append("器物缺可核实尺寸：" + "、".join(metrics["without_dimensions"]))
    if metrics["oral"] - len(metrics["without_consent"]) < oral_min:
        failures.append(f"有明确公开授权的口述不足 {oral_min} 条")
    if metrics["without_consent"]:
        failures.append("口述公开授权未核实：" + "、".join(metrics["without_consent"]))
    if metrics["invalid_publishable"]:
        failures.append("照片 publishable 声明与许可或肖像权冲突：" + "、".join(sorted(metrics["invalid_publishable"])))
    return failures
