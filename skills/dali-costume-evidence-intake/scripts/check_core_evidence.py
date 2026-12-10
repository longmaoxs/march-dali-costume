#!/usr/bin/env python3
"""核验支系核心维度、历史证据与 Markdown 报告的章节和引用。"""
import argparse
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from audit_metrics import page_key
from check_image_audit import qualified_scope


DIMENSIONS = {
    "branch_profile": "支系本体",
    "historical_origin": "历史渊源",
    "historical_change": "历史演变",
    "costume_production": "服饰来源与制作",
    "form_components": "形制与部件（照片、器物）",
    "customs_use": "礼俗与使用",
    "literature": "文献",
    "oral_legend": "口述与传说",
    "rights_sources": "权利与来源",
}
REQUIRED = tuple(DIMENSIONS)[:4]
TOPICS = {
    "branch_profile": {"支系概况", "支系本体", "地理背景", "支系地理", "聚落", "生计", "语言", "自称", "人口"},
    "historical_origin": {"历史渊源", "族源", "迁徙", "最早记载", "历史记载"},
    "historical_change": {"历史演变", "形制演变", "材质演变", "穿着演变", "服装生产变迁"},
    "costume_production": {
        "服饰来源", "工艺", "服装生产", "服装生产及旧时销售", "婚服工艺", "服饰经贸", "刺绣", "扎染", "展陈及工艺",
    },
    "form_components": {
        "形制", "形制与部件", "头饰", "头饰形制", "领褂", "上衣", "围腰", "裤", "鞋", "银饰", "腰带", "飘带", "婴儿服饰",
    },
    "customs_use": {"礼俗", "礼俗背景", "婚俗", "换头礼", "穿着场合", "着装活动背景", "婴儿服饰"},
}
TYPE_DIMENSIONS = {"literature": "literature", "oral": "oral_legend", "object": "form_components"}
PERIODS = {"清": (1644, 1911), "民国": (1912, 1949), "1950–1980": (1950, 1980),
           "1980–2010": (1980, 2010), "2010后": (2010, 9999)}
EVIDENCE_ID = re.compile(r"(?<![A-Za-z0-9_-])E-[LOP][0-9]+(?![A-Za-z0-9_-])")
HEADING = re.compile(r"^ {0,3}(#{1,6})\s+(.+?)\s*$")
SECTION = re.compile(r"^([123一二三])(?:[.．、:：]\s*|\s+)(支系与历史|维度覆盖|照片)(?:\s|$)")


def tags(value):
    return value if isinstance(value, list) else [value]


def record_dimensions(record):
    explicit = [tag for tag in tags(record.get("dimension")) if isinstance(tag, str) and tag.strip()]
    dimensions = {tag for tag in explicit if tag in DIMENSIONS}
    if not explicit:
        topics = {tag for tag in tags(record.get("topic")) if isinstance(tag, str)}
        dimensions.update(key for key, labels in TOPICS.items() if topics & labels)
    kind = record.get("type")
    if kind in TYPE_DIMENSIONS:
        dimensions.add(TYPE_DIMENSIONS[kind])
    if kind == "photo" and record.get("parts"):
        dimensions.add("form_components")
    if kind == "literature" and record.get("genre") == "legend":
        dimensions.add("oral_legend")
    if record.get("source") and record.get("license"):
        dimensions.add("rights_sources")
    return dimensions, sorted(set(explicit) - DIMENSIONS.keys())


def date_interval(value):
    label = str(value).strip()
    if label in PERIODS:
        return PERIODS[label]
    match = re.fullmatch(r"(\d{4})(?:年|[-/]\d{2}[-/]\d{2})?(?:\s*[–—至-]\s*(\d{4})年?)?", label)
    if match:
        start = int(match[1])
        end = int(match[2] or match[1])
        if 0 < start <= end:
            return start, end
    return None


def history_status(members):
    origin_anchors = [
        (record["id"], anchor)
        for record in members["historical_origin"] for anchor in anchors(record)
        if date_interval(anchor.get("when"))
    ]
    earliest = sorted({
        (record_id, str(anchor["when"]), str(anchor["locator"]))
        for record_id, anchor in origin_anchors
        if anchor.get("anchor_kind") == "earliest_available"
    })
    by_aspect = defaultdict(set)
    for record in members["historical_change"]:
        for anchor in anchors(record):
            if anchor.get("anchor_kind") == "earliest_available":
                continue
            period = date_interval(anchor.get("when"))
            aspect = str(anchor.get("aspect") or "").strip()
            if period and aspect:
                by_aspect[aspect].add(period)
    change = any(
        a[1] < b[0] or b[1] < a[0]
        for periods in by_aspect.values() for a, b in combinations(periods, 2)
    )
    return bool(origin_anchors), change, earliest


def anchors(record):
    if not record.get("source") or record.get("genre") == "legend" or record.get("type") in ("negative", "attribution"):
        return []
    result = []
    for entry in tags(record.get("historical_anchors")):
        if not isinstance(entry, dict):
            continue
        locator = str(entry.get("locator") or "").strip()
        if entry.get("anchor_kind") == "earliest_available" and record.get("type") != "literature":
            continue
        if locator and locator not in ("待核", "待补", "未知", "不详", "无", "—", "..."):
            result.append(entry)
    return result


def source_id(record, by_id):
    # 裁切继承原图出处。无原图记录时沿用已登记的来源。
    parent = by_id.get(record.get("derived_from")) or record
    if parent.get("type") == "literature" and parent.get("independent") is False:
        return ""
    source = page_key(parent.get("original_source") or parent.get("source"))
    return str(parent.get("source_family") or source) if source else ""


def check_report(markdown, records):
    sections = []
    chapter_depth = None
    fenced = None
    prose, historical_prose = [], []
    historical_depth = None
    historical_section_found = False
    for line in re.sub(r"<!--.*?-->", "", markdown, flags=re.S).splitlines():
        fence = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            marker, rest = fence.groups()
            if fenced is None:
                fenced = marker
            elif marker[0] == fenced[0] and len(marker) >= len(fenced) and not rest.strip():
                fenced = None
            continue
        if fenced:
            continue
        heading = HEADING.match(line)
        if heading:
            depth = len(heading[1])
            value = heading[2].strip().strip("#").strip()
            section = SECTION.match(value)
            if section:
                number = "一二三".find(section[1]) + 1 if section[1] in "一二三" else int(section[1])
                sections.append((number, section[2], depth))
                if number == 1 and section[2] == "支系与历史":
                    chapter_depth = depth
                    continue
            if historical_depth is not None and depth <= historical_depth:
                historical_depth = None
            if chapter_depth is not None:
                if depth <= chapter_depth:
                    chapter_depth = None
                elif re.match(r"(?:1[.．][24]\s*[.．、]?\s*)?(历史渊源|历史演变)", value):
                    historical_section_found = True
                    historical_depth = depth
        elif chapter_depth is not None:
            prose.append(line)
            if historical_depth is not None:
                historical_prose.append(line)

    failures = []
    expected = list(enumerate(("支系与历史", "维度覆盖", "照片"), 1))
    if [(number, title) for number, title, _ in sections] != expected or len({depth for _, _, depth in sections}) != 1:
        failures.append("报告主标题须按同一层级排列：1 支系与历史 → 2 维度覆盖 → 3 照片")
    by_id = {record.get("id") for record in records}
    cited = set(EVIDENCE_ID.findall("\n".join(prose)))
    history_cited = set(EVIDENCE_ID.findall("\n".join(historical_prose))) if historical_section_found else cited
    if not history_cited & by_id:
        failures.append("报告历史段缺可定位的本支系 E-L / E-O / E-P 引用")
    if cited - by_id:
        failures.append("报告第 1 段引用的 ID 不在本支系受检证据中：" + "、".join(sorted(cited - by_id)))
    return failures


def assess_core(records, report_text=None):
    members = {key: [] for key in DIMENSIONS}
    by_id = {record.get("id"): record for record in records if record.get("id")}
    bad_tags = []
    for record in by_id.values():
        dimensions, unknown = record_dimensions(record)
        for dimension in dimensions:
            members[dimension].append(record)
        if unknown:
            bad_tags.append(f"{record['id']}（{'、'.join(unknown)}）")

    origin, change, earliest = history_status(members)
    gaps = {
        "branch_profile": "缺可定位的支系概况（地理、族群、聚落、生计等）",
        "historical_origin": "无可靠年代。缺带出处的最早可考记载或历史渊源时间锚点",
        "historical_change": "缺同一方面两个可区分时期的可定位对照证据",
        "costume_production": "缺可定位的布料、家庭裁缝、作坊、婚服订制或商贸制作证据",
    }
    sources = {key: {source for record in items if (source := source_id(record, by_id))}
               for key, items in members.items()}
    history = {"historical_origin": origin, "historical_change": change}
    missing = [key for key, items in members.items() if not items]
    insufficient = [
        key for key in REQUIRED
        if not (history[key] if key in history else any(record.get("source") for record in members[key]))
    ]
    rows = []
    for key, items in members.items():
        grades = Counter(str(record.get("grade") or "未标") for record in items)
        exemplars = sorted(record["id"] for record in items)[:4]
        rows.append((
            DIMENSIONS[key], "缺失" if not items else "证据薄" if key in insufficient else "有记录",
            len(items), len(sources[key]), "、".join(f"{grade} {n}" for grade, n in sorted(grades.items())) or "—",
            "、".join(exemplars) or "—", gaps[key] if key in insufficient else "尚未覆盖" if key in missing else "—",
        ))
    report_failures = check_report(report_text, records) if report_text is not None else []
    failures = [f"{DIMENSIONS[key]}：{gaps[key]}" for key in insufficient] + report_failures
    if bad_tags:
        failures.append("未知 dimension：" + "、".join(sorted(bad_tags)))
    return {"rows": rows, "failures": failures, "missing": missing, "earliest_available": earliest,
            "report_checked": report_text is not None,
            "report_failures": report_failures}


def markdown_table(headers, rows):
    def line(values):
        cells = (str(v).replace("|", "\\|").replace("\n", " ") for v in values)
        return "| " + " | ".join(cells) + " |"
    return [line(headers), line(["---"] * len(headers)), *(line(row) for row in rows), ""]


def core_summary(core):
    lines = markdown_table(("维度", "覆盖", "记录 n", "独立来源 n", "证据等级 n", "例证 ID", "缺口"), core["rows"])
    lines.append("- 缺失维度：" + ("、".join(DIMENSIONS[key] for key in core["missing"]) or "无") + "。")
    if core["report_checked"]:
        lines.append("- 报告结构与引用：" + ("FAIL" if core["report_failures"] else "PASS") + "。")
    else:
        lines.append("- 报告结构与引用未核验。")
    for record_id, when, locator in core["earliest_available"]:
        lines.append(
            f"- {record_id}（{when}，{locator}）登记为 `earliest_available`。"
            "这是当前证据包中现存最早可核文献记录，不能据此判定族源、服饰起始年代或传承年限。"
        )
    lines.extend(f"- {failure}。" for failure in core["failures"])
    lines += [
        "", "一条记录可进入多个维度。来源按来源家族或原出处归并，文献中明确标为非独立的条目仅计记录；"
        "各行来源数不可相加。表内例证是索引，历史结论还须对照正文、原件和定位。", "",
    ]
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path, required=True)
    parser.add_argument("--branch", required=True)
    parser.add_argument("--audit", type=Path, help="逐图审计 CSV。省略时照片不参与核心验收")
    parser.add_argument("--report", type=Path, help="核验正式报告的 Markdown")
    parser.add_argument("--out", type=Path, help="写门禁核验 Markdown")
    args = parser.parse_args()
    if any(word in args.branch.lower() for word in ("comparison", "package")):
        parser.error("请使用真实支系 ID")
    if not args.records.is_dir() or (args.report and not args.report.is_file()):
        parser.error("证据目录或报告不存在")
    if args.out and (
        args.records.resolve() in args.out.resolve().parents
        or (args.report and args.out.resolve() == args.report.resolve())
        or (args.audit and args.out.resolve() == args.audit.resolve())
    ):
        parser.error("核验摘要请写在输入目录与报告之外")

    try:
        records, excluded, pending_photos, _ = qualified_scope(args.records, args.branch, args.audit)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    core = assess_core(records, args.report.read_text(encoding="utf-8") if args.report else None)
    status = "FAIL" if core["failures"] else "PASS"
    content = "\n".join([
        f"# {args.branch} · 核心证据门禁", "", f"**核心 {status}**", "",
        f"证据目录 `{args.records.name}`。本支系记录 {len(records)} 条，排除参照 {excluded} 条。",
        f"逐图审计筛除 {len(pending_photos)} 张未核或不合格照片。",
        *([f"受检报告 `{args.report.name}`。"] if args.report else []), "",
        "## 九个核心维度", "", *core_summary(core),
    ])
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(content, encoding="utf-8")
        print(f"core {status}")
        print(args.out)
    else:
        print(content, end="")
    return 1 if core["failures"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
