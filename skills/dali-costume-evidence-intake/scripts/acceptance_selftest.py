"""用可复现的支系样本验证验收入口。"""
import csv
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

import yaml

from log_search import FIELDS
from search_saturation import ROUND_END, ROUTES

HERE = Path(__file__).resolve().parent


def cli(script, *args, expected=0):
    result = subprocess.run([sys.executable, str(HERE / script), *map(str, args)], capture_output=True, text=True)
    assert result.returncode == expected, (script, result.returncode, result.stdout, result.stderr)
    return result.stdout + result.stderr


def write_yaml(path, data):
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def check_acceptance(tmp):
    root = Path(tmp)
    records = root / "acceptance-records"
    records.mkdir()
    branch = "sample-branch"
    audit = root / "audit.csv"
    front = {
        "type": "photo", "branch": branch, "subject_type": "person", "age_group": "新娘",
        "parts": ["head"], "angle": "正面", "wear_state": "worn", "title": "某村婚礼新娘",
        "source": "https://example.org/wedding", "grade": "B", "license": "public",
        "publishable": True, "portrait_rights": "consented", "sha256": "a" * 64,
    }
    photographs = {
        "E-P901": {},
        "E-P902": {"sha256": "b" * 64},                                 # 未审
        "E-P903": {"status": "candidate_only", "sha256": "c" * 64},      # 带审计行的候选
        "E-P904": {"sha256": "d" * 64},                                 # 重复场景
        "E-P905": {"sha256": "e" * 64},                                 # 审计失败
        "E-P906": {},                                                  # SHA 重复
        "E-P907": {"candidate_only": True, "sha256": "f" * 64},          # 旧候选布尔标签
        "E-P908": {"sha256": "1" * 64, "visual_check": "pending"},       # 待核
        "E-P909": {"sha256": "2" * 64},                                 # 视角冲突
        "E-P910": {"branch": "another-branch", "sha256": "3" * 64},      # 另一个支系
        "E-P911": {"reference_only": True, "sha256": "4" * 64},          # 同形参照
    }
    audit_rows = []
    for eid, values in photographs.items():
        write_yaml(records / f"{eid}.yaml", dict(front, id=eid) | values)
        if eid != "E-P902":
            audit_rows.append({
                "id": eid, "category": "人物-非传统服饰" if eid == "E-P905" else "人物-传统服饰",
                "angle": "背面" if eid == "E-P909" else "正面",
                "issue": "重复场景" if eid == "E-P904" else "无",
            })
    write_csv(audit, ("id", "category", "angle", "issue"), audit_rows)
    scope = ("--records", records, "--branch", branch)
    args = (*scope, "--audit", audit)
    image_check = cli("check_image_audit.py", *args, "--strict", expected=1)
    assert "已核合格照片：1" in image_check and "可公开使用：1" in image_check
    for eid in ("E-P902", "E-P904", "E-P905", "E-P906", "E-P908", "E-P909"):
        assert f"排除 {eid}" in image_check
    for eid in ("E-P903", "E-P907", "E-P910", "E-P911"):
        assert eid not in image_check
    for script in ("check_photo_quota.py", "check_package.py"):
        assert "已核证据照片=1，可公开使用=1" in cli(script, *args, expected=1)
        assert "已核证据照片=0，可公开使用=0" in cli(script, *scope, expected=1)

    draft, plan, answers = (root / name for name in ("draft.yaml", "frozen.yaml", "answers.yaml"))
    write_yaml(draft, {"branch": branch, "questions": []})
    cli("check_questions.py", "freeze", draft, plan, expected=2)
    shown = cli("check_professional_gate.py", *args, "--expect", "technical", expected=1)
    assert "技术 FAIL" in shown
    question = {
        "id": "Q1", "question": "婚礼新娘头饰前缘可见吗？", "required": True,
        "scope": {"place_period": "本村，2020 年代", "age_identity": "新娘", "occasion": "婚礼", "component": "头饰"},
        "requirements": [{"id": "front", "need": "前缘",
                          "type": "photo", "view": "正面", "age_group": "新娘", "part": "head"}],
    }
    write_yaml(draft, {"branch": branch, "questions": [question]})
    cli("check_questions.py", "freeze", draft, plan)
    cli("check_questions.py", "freeze", draft, plan, expected=2)
    check = {"id": "front", "met": True, "evidence": [{"id": "E-P901", "supports": "图注本村婚礼，图像上部可见头饰前缘。"}]}
    entry = {"plan_sha256": sha256(plan.read_bytes()).hexdigest(), "answers": [{"id": "Q1", "checks": [check]}]}
    write_yaml(answers, entry)
    command = (*args, "--questions", plan, "--answers", answers)
    shown = cli("check_professional_gate.py", *command, "--expect", "technical")
    assert "技术 PASS / 完整包 FAIL / 专业 FAIL" in shown and "已证" in shown
    cli("check_professional_gate.py", *command, "--expect", "complete", expected=1)

    write_yaml(answers, dict(entry, answers=[]))
    assert "结论须覆盖" in cli("check_professional_gate.py", *command, expected=2)
    write_yaml(answers, dict(entry, plan_sha256="wrong"))
    assert "SHA-256 不符" in cli("check_professional_gate.py", *command, expected=2)
    write_yaml(records / "E-L901.yaml", {
        "id": "E-L901", "type": "literature", "branch": branch, "title": "头饰记述",
        "source": "方志", "grade": "B", "license": "internal-only", "locator": "第 1 页",
        "excerpt": "E-L901.md", "dimension": "form_components",
    })
    check["evidence"][0]["id"] = "E-L901"
    write_yaml(answers, entry)
    assert "不符合冻结要求" in cli("check_professional_gate.py", *command, expected=2)

    check["evidence"][0]["id"] = "E-P904"
    write_yaml(answers, entry)
    assert "不属于合格支系证据" in cli("check_professional_gate.py", *command, expected=2)
    check["evidence"][0]["id"] = "E-P901"
    check.update(met=False, gap="前缘连接不可辨", offline="访问持有者，经同意补拍婚礼头饰")
    write_yaml(answers, entry)
    shown = cli("check_professional_gate.py", *command, "--expect", "technical", expected=1)
    assert "部分已证" in shown and "技术 FAIL" in shown
    check["evidence"] = []
    write_yaml(answers, entry)
    assert "未证" in cli("check_professional_gate.py", *command, "--expect", "technical", expected=1)

    log = root / "search.csv"
    base = {"branch": branch, "query": "样本婚礼头饰", "new_sha": 0, "usable": 0}
    openings = [dict(base, route=route, round=1) for route in ROUTES]
    end = dict(base, route=ROUND_END, round=1)
    following = dict(base, route="360", round=2, new_sha=1)
    following_end = dict(end, round=2)
    write_csv(log, FIELDS, [*openings, end, following, following_end])
    archive = (*command, "--search-log", log)
    assert "未证饱和" in cli("check_professional_gate.py", *archive, expected=1)
    following["new_sha"] = 0
    write_csv(log, FIELDS, [*openings, end, following])
    assert "未证饱和" in cli("check_professional_gate.py", *archive, expected=1)
    write_csv(log, FIELDS, [*openings[:-1], end, following, following_end])
    assert "7/8 条路线" in cli("check_professional_gate.py", *archive, expected=1)
    write_csv(log, FIELDS, [*openings, end, following, following_end])
    shown = cli("check_professional_gate.py", *archive, expected=1)
    assert "饱和后可交付有边界档案" in shown
    assert "技术 FAIL / 完整包 FAIL / 专业 FAIL" in shown and "访问持有者" in shown


def check_complete_package(tmp):
    records = Path(tmp) / "complete-records"
    records.mkdir()
    audit = Path(tmp) / "complete-audit.csv"
    branch = "complete-branch"
    parts = ["head", "vest", "shirt", "apron", "trousers", "shoes", "silver", "sash", "ribbon"]
    core_ages = ("少女", "青年", "新娘", "中年", "老年")
    ages = [age for age in core_ages for _ in range(10)] + ["幼童", "儿童", "青年"] * 7
    views = ("正面", "斜侧", "严格侧面", "背面", "特写")
    audit_rows = []
    for index, age in enumerate(ages + [None] * 30):
        pid = f"E-P{index + 1:03}"
        angle = views[index % len(views)]
        subject = "person" if age else "garment"
        record = {
            "id": pid, "type": "photo", "branch": branch, "title": "图",
            "source": f"https://example{index % 6}.org/page-{index // 6}", "grade": "B",
            "license": "internal-only", "subject_type": subject, "angle": angle,
            "parts": parts, "wear_state": "worn" if age else "flat",
        }
        if age:
            record["age_group"] = age
        write_yaml(records / f"{pid}.yaml", record)
        audit_rows.append({"id": pid, "angle": angle, "issue": "无",
                           "category": "人物-传统服饰" if age else "只有成衣"})
    write_csv(audit, ("id", "category", "angle", "issue"), audit_rows)

    for index in range(36):
        lid = f"E-L{index + 1:03}"
        year = 1940 + index
        record = {
            "id": lid, "type": "literature", "branch": branch, "title": "文献",
            "source": f"https://example.org/document-{index}", "grade": "B", "license": "internal-only",
            "excerpt": f"{lid}.md", "locator": "第 1 页", "independent": True,
            "dimension": ["branch_profile", "historical_origin", "historical_change", "costume_production"],
            "historical_anchors": [{"when": str(year), "locator": "第 1 页", "aspect": "material"}],
        }
        if not index:
            record["genre"] = "legend"
        write_yaml(records / f"{lid}.yaml", record)
    write_yaml(records / "E-M001.yaml", {
        "id": "E-M001", "type": "object", "branch": branch, "title": "器物", "source": "馆藏",
        "grade": "A", "license": "internal-only", "object_type": "衣", "holder": "馆方",
        "dimensions": {"length_cm": 50},
    })
    write_yaml(records / "E-O001.yaml", {
        "id": "E-O001", "type": "oral", "branch": branch, "title": "访谈", "source": "访谈录",
        "grade": "C", "license": "internal-only", "consent": "authorized",
        "place": "村", "speaker": "讲述者", "interviewed_at": "2026-12-06",
    })
    args = ("--records", records, "--branch", branch, "--audit", audit)
    shown = cli("check_professional_gate.py", *args)
    assert "核心 PASS / 技术 FAIL / 完整包 PASS / 专业 PASS" in shown
    assert "支系已核证据照片 101 张" in shown and "可公开使用 0 张" in shown

    last = records / "E-L036.yaml"
    last_record = yaml.safe_load(last.read_text(encoding="utf-8"))
    write_yaml(last, dict(last_record, independent=False))
    shown = cli("check_professional_gate.py", *args, "--expect", "complete", expected=1)
    assert "完整包 FAIL" in shown and "36 / 35" in shown
    write_yaml(last, last_record)

    # Replace a qualifying middle-aged image with an audited youth image. Total remains 101.
    middle_age = records / "E-P031.yaml"
    record = yaml.safe_load(middle_age.read_text(encoding="utf-8"))
    write_yaml(middle_age, dict(record, age_group="青年"))
    shown = cli("check_professional_gate.py", *args, "--expect", "complete", expected=1)
    assert "101 张" in shown and "中年实拍人物原照>=10（差1张）" in shown
