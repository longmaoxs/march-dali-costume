#!/usr/bin/env python3
"""开跑前冻结支系问题，交付时对照证据逐项核验。"""
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import yaml

from audit_metrics import CORE_AGE_ANGLES
from check_core_evidence import DIMENSIONS, markdown_table, record_dimensions
from check_records import record_problems

TYPES = {"photo", "literature", "object", "oral"}
VIEWS = set(CORE_AGE_ANGLES) | {"侧面", "特写"}
SCOPE = {"place_period": "地点和年代", "age_identity": "年龄或身份", "occasion": "场合", "component": "部件或套装"}


def text(value):
    return isinstance(value, str) and bool(value.strip())


def read_mapping(path):
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} 须为 YAML 映射")
    return data


def list_by_id(items, label):
    if not isinstance(items, list):
        raise ValueError(f"{label} 须为列表")
    mapped = {}
    for item in items:
        if not isinstance(item, dict) or not text(item.get("id")) or item["id"] in mapped:
            raise ValueError(f"{label} 须有非空且唯一的 ID")
        mapped[item["id"]] = item
    return mapped


def validate_plan(plan):
    branch = plan.get("branch")
    if not text(branch) or any(word in branch.lower() for word in ("comparison", "package")):
        raise ValueError("计划须指定真实支系 ID")
    questions = list_by_id(plan.get("questions"), "问题")
    if not any(item.get("required") is True for item in questions.values()):
        raise ValueError("计划至少须有一个必答问题")
    for qid, question in questions.items():
        scope = question.get("scope")
        if not text(question.get("question")) or type(question.get("required")) is not bool:
            raise ValueError(f"{qid} 须填写问题、范围及布尔型 required")
        if not isinstance(scope, dict) or set(scope) != SCOPE.keys() or not all(map(text, scope.values())):
            raise ValueError(f"{qid} 范围须填写地点和年代、年龄或身份、场合及部件或套装")
        requirements = list_by_id(question.get("requirements"), f"{qid} 证据要求")
        if not requirements:
            raise ValueError(f"{qid} 须至少有一项证据要求")
        for rid, req in requirements.items():
            if set(req) - {"id", "need", "type", "view", "dimension", "part", "age_group", "occasion"}:
                raise ValueError(f"{qid}/{rid} 含未知要求字段")
            if not text(req.get("need")) or not text(req.get("type")) or req["type"] not in TYPES:
                raise ValueError(f"{qid}/{rid} 须填写证据需要和有效类型")
            if "view" in req and (req["type"] != "photo" or not text(req["view"]) or req["view"] not in VIEWS):
                raise ValueError(f"{qid}/{rid} 视角只适用于照片，须使用规定视角")
            if "dimension" in req and (not text(req["dimension"]) or req["dimension"] not in DIMENSIONS):
                raise ValueError(f"{qid}/{rid} 的维度无效")
            if any(not text(req[key]) for key in ("part", "age_group", "occasion") if key in req):
                raise ValueError(f"{qid}/{rid} 的部件、年龄档或场合字段为空")
    return questions


def matches(record, need):
    if record["type"] != need["type"] or record_problems(record):
        return False
    if "dimension" in need and need["dimension"] not in record_dimensions(record)[0]:
        return False
    if any(record.get(key) != need[key] for key in ("age_group", "occasion") if key in need):
        return False
    parts = record.get("parts")
    if "part" in need and (not isinstance(parts, list) or need["part"] not in parts):
        return False
    view = need.get("view")
    angle = record.get("angle")
    return not view or (CORE_AGE_ANGLES.get(angle) == view if view == "侧面" else angle == view)


def assess_questions(branch, records, plan_path, results_path, *, gaps=None):
    if plan_path is None or results_path is None:
        return False, False, ["- 缺少冻结问题计划或逐项结论。"]
    frozen = plan_path.read_bytes()
    plan = yaml.safe_load(frozen)
    if not isinstance(plan, dict) or plan.get("branch") != branch or not text(plan.get("frozen_at")):
        raise ValueError("冻结计划须与受检支系一致，并通过 freeze 命令生成")
    questions = validate_plan(plan)
    digest = sha256(frozen).hexdigest()
    results = read_mapping(results_path)
    if results.get("plan_sha256") != digest:
        raise ValueError("逐项结论与冻结计划 SHA-256 不符")
    answers = list_by_id(results.get("answers"), "结论")
    if answers.keys() != questions.keys():
        raise ValueError("结论须覆盖且仅覆盖全部冻结问题")
    ids = Counter(record.get("id") for record in records)
    index = {record["id"]: record for record in records if record.get("id") and ids[record["id"]] == 1}
    passed, rows, details = True, [], []
    for qid, question in questions.items():
        answer = answers[qid]
        checks = list_by_id(answer.get("checks"), f"{qid} 逐项结论")
        needs = list_by_id(question["requirements"], f"{qid} 证据要求")
        if checks.keys() != needs.keys():
            raise ValueError(f"{qid} 结论须覆盖且仅覆盖全部冻结要求")
        covered = 0
        for nid, need in needs.items():
            check = checks[nid]
            citations = list_by_id(check.get("evidence"), f"{qid}/{nid} 证据")
            for eid, citation in citations.items():
                if eid not in index or not matches(index[eid], need):
                    raise ValueError(f"{qid}/{nid} 的 {eid} 不属于合格支系证据或不符合冻结要求")
                if not text(citation.get("supports")):
                    raise ValueError(f"{qid}/{nid}/{eid} 缺实际支持范围及定位")
            met = check.get("met")
            if type(met) is not bool or (met and not citations):
                raise ValueError(f"{qid}/{nid} 须填布尔型 met，满足项须引用合格证据")
            if not met and not all(text(check.get(key)) for key in ("gap", "offline")):
                raise ValueError(f"{qid}/{nid} 未满足项须列缺口及线下补证")
            if gaps is not None and question["required"] and not met:
                gaps.append(dict(key=f"{qid}/{nid}", question=question["question"],
                                 scope=question["scope"], requirement=need,
                                 detail=check["gap"], offline=check["offline"]))
            covered += met
            filters = "、".join(f"{key}={need[key]}" for key in ("age_group", "occasion", "part") if key in need)
            details.append((
                f"{qid}/{nid}", need["need"], need["type"], need.get("dimension", "—"), need.get("view", "—"), filters or "—",
                "满足" if met else "部分" if citations else "未证",
                "；".join(f"{eid} · {entry['supports']}" for eid, entry in citations.items()) or "—",
                check.get("gap") or "—", check.get("offline") or "—",
            ))
        proven = covered == len(needs)
        has_support = any(check["evidence"] for check in checks.values())
        passed &= proven or not question["required"]
        scope = "；".join(f"{label} {question['scope'][key]}" for key, label in SCOPE.items())
        rows.append((qid, question["question"], scope, "是" if question["required"] else "否",
                     "已证" if proven else "部分已证" if has_support else "未证"))
    lines = [f"- 冻结时间 `{plan['frozen_at']}`，计划 SHA-256 `{digest}`。", ""]
    lines += markdown_table(("ID", "问题", "范围", "必答", "结论"), rows)
    lines += markdown_table(("要求 ID", "所需证据", "类型", "维度", "视角", "记录字段", "结论", "证据 ID 与实际支持范围", "缺口", "线下补证"), details)
    return passed, True, lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    freeze = sub.add_parser("freeze", help="校验计划并创建冻结副本")
    freeze.add_argument("draft", type=Path)
    freeze.add_argument("frozen", type=Path)
    args = parser.parse_args()
    try:
        plan = read_mapping(args.draft)
        validate_plan(plan)
        plan["frozen_at"] = datetime.now(timezone.utc).isoformat()
        data = yaml.safe_dump(plan, allow_unicode=True, sort_keys=False).encode()
        with args.frozen.open("xb") as handle:
            handle.write(data)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        parser.error(str(exc))
    print(f"{args.frozen} SHA-256 {sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
