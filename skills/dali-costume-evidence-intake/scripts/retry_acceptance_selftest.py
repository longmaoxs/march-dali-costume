"""复验金华原始失败输入及续跑终点，所有生成物写入临时目录。"""
import json
from hashlib import sha256
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from acceptance_selftest import cli, write_yaml
from check_questions import read_mapping


PACK = "01-evidence/packs/P-2026-1210-jianchuan-jinhua-bride-head"
BRANCH = "jianchuan-jinhua"


def pilot_file(path, output):
    output.write_bytes(subprocess.check_output(["git", "show", f"dd71f27:{path}"]))


def payload(query, number, **changes):
    return dict(query=f"{query} {number}", visited=[f"https://example.org/fixture/{number}"],
                outcome="searched", reason="试件无可用原件", lesson="试件提示转向独立档案",
                sha256=[], hits=0, pages=0, chars=0) | changes


def gate(root, run, expected=1, plan="questions.frozen.yaml", answers="answers.yaml", expect="technical"):
    return cli("check_professional_gate.py", "--records", root / "records",
               "--branch", BRANCH, "--audit", root / "image-audit.csv",
               "--questions", root / plan, "--answers", root / answers,
               "--search-log", root / "search-log.csv", "--expect", expect,
               "--continuation", root / run, expected=expected)


def read(root, run, name="handoff"):
    return json.loads((root / run / f"{name}.json").read_text())


def action(root, run, cmd, *args, expected=0):
    return cli("retry_acceptance.py", "--directory", root / run, cmd, *args, expected=expected)


def record(root, run, claimed, result):
    path = root / "result.json"
    path.write_text(json.dumps(result, ensure_ascii=False))
    action(root, run, "record", "--id", claimed["id"], "--result", path)
    action(root, run, "record", "--id", claimed["id"], "--result", path)


def one_question(root, qid, requirement):
    frozen = read_mapping(root / "questions.frozen.yaml")
    question = next(q for q in frozen["questions"] if q["id"] == qid)
    question["requirements"] = [item for item in question["requirements"] if item["id"] == requirement]
    frozen["questions"] = [question]
    path = root / "single.yaml"
    write_yaml(path, frozen)
    answer = next(a for a in read_mapping(root / "answers.yaml")["answers"] if a["id"] == qid)
    answer["checks"] = [item for item in answer["checks"] if item["id"] == requirement]
    write_yaml(root / "single-answers.yaml",
               dict(plan_sha256=sha256(path.read_bytes()).hexdigest(), answers=[answer]))
    return dict(plan="single.yaml", answers="single-answers.yaml")


def test(root):
    (root / "records").mkdir()
    for name in ("image-audit.csv", "questions.frozen.yaml", "answers.yaml", "search-log.csv"):
        pilot_file(f"{PACK}/{name}", root / name)
    for category, eid in (("literature", "E-L007"), ("literature", "E-L061"),
                          ("photos", "E-P066"), ("photos", "E-P090"), ("negative", "N-018")):
        pilot_file(f"01-evidence/{category}/{eid}.yaml", root / "records" / f"{eid}.yaml")

    gate(root, "professional", expect="professional")
    whole = read(root, "professional", "run-state")["continuation"]
    assert len(whole["queue"]) > 7 and whole["queue"][0]["gap"]["key"] == "Q2/front"

    output = gate(root, "pilot")
    receipt = read(root, "pilot")
    assert "核心 FAIL / 技术 FAIL / 完整包 FAIL / 专业 FAIL" in output
    assert len(receipt["remaining"]) == 7 and receipt["status"] == "continue"
    assert not receipt["saturation"]["verified"]
    claimed = receipt["next"][0]
    action(root, "pilot", "claim")
    first = read(root, "pilot")["active"]
    assert first["gap"]["key"] == "Q2/front"
    assert first["route"] == claimed["route"]
    url = "https://example.org/fixture/checkpoint"
    action(root, "pilot", "visit", "--id", 1, "--url", url, "--chars", 120000)
    assert read(root, "pilot")["status"] == "handoff"
    later = url + "/next"
    action(root, "pilot", "queue-source", "--id", 1, "--url", later)
    action(root, "pilot", "resume", "--batch", 1)
    action(root, "pilot", "resume", "--batch", 1)
    receipt = read(root, "pilot")
    assert receipt["batch"] == 2 and receipt["budget"]["pages"] == receipt["budget"]["chars"] == 0
    assert receipt["active"]["id"] == 1 and receipt["active"]["visits"][0]["url"] == url
    assert receipt["active"]["pending_sources"] == [later]
    action(root, "pilot", "visit", "--id", 1, "--url", later)
    digest = read_mapping(root / "records/E-P090.yaml")["sha256"]
    record(root, "pilot", receipt["active"], payload("fixture", 1, visited=[url, later], sha256=[digest]))
    action(root, "pilot", "claim", expected=2)
    gate(root, "pilot")
    for number in range(2, 8):
        action(root, "pilot", "claim")
        claimed = read(root, "pilot")["active"]
        record(root, "pilot", claimed, payload(claimed["query"], number))
        gate(root, "pilot")
    receipt = read(root, "pilot")
    assert receipt["round"] == 2 and receipt["next"][0]["gap"]["key"] == "Q2/front"
    assert receipt["next"][0]["route"] != first["route"]
    assert receipt["lessons"][first["route"]]["unique_sha"] == 0
    assert receipt["lessons"][first["route"]]["latest_lesson"]
    assert len(read(root, "pilot", "run-state")["continuation"]["prior_search"]) == 10

    single = one_question(root, "Q3", "daily")
    gate(root, "blocked", **single)
    action(root, "blocked", "claim")
    blocked = read(root, "blocked")["active"]
    record(root, "blocked", blocked, payload("fixture access refused", 1, outcome="blocked"))
    gate(root, "blocked", **single)
    assert read(root, "blocked")["status"] == "continue"
    action(root, "blocked", "claim")
    external = read(root, "blocked")["active"]
    assert external["route"] != blocked["route"]
    record(root, "blocked", external, payload("fixture rights decision", 2, outcome="external",
           reason="合成档案权利决定 Qu-1 证实唯一原件封闭，对应档案未公开，也无可公开副本"))
    gate(root, "blocked", **single)
    receipt = read(root, "blocked")
    assert receipt["status"] == "external_block" and not receipt["last_check"]["outcomes"]["technical"]
    assert receipt["remaining"] == ["Q3/daily"] and receipt["next"] == []
    assert not receipt["saturation"]["verified"]

    gate(root, "saturation", **single)
    for number in range(1, 10):
        assert read(root, "saturation")["status"] == "continue"
        action(root, "saturation", "claim")
        claimed = read(root, "saturation")["active"]
        hashes = ["a" * 64] if number == 7 else []
        record(root, "saturation", claimed, payload(claimed["query"], number, sha256=hashes))
        gate(root, "saturation", **single)
    receipt = read(root, "saturation")
    assert receipt["status"] == "saturated" and receipt["saturation"]["verified"]
    assert receipt["remaining"] == ["Q3/daily"] and not receipt["last_check"]["outcomes"]["technical"]
    action(root, "saturation", "claim", expected=2)

    single = one_question(root, "Q1", "scope")
    path = root / single["answers"]
    proven = read_mapping(path)
    pending = read_mapping(path)
    pending["answers"][0]["checks"][0].update(met=False, evidence=[], gap="试件未登记", offline="核展讯")
    write_yaml(path, pending)
    gate(root, "success", **single)
    action(root, "success", "claim")
    claimed = read(root, "success")["active"]
    trial = read_mapping(root / "records/E-L007.yaml")
    trial.update(id="E-L999", source="https://example.org/source", source_family="fixture-family")
    write_yaml(root / "records/E-L999.yaml", trial)
    proven["answers"][0]["checks"][0]["evidence"][0]["id"] = "E-L999"
    write_yaml(path, proven)
    record(root, "success", claimed, payload(claimed["query"], 1))
    gate(root, "success", expected=0, **single)
    receipt = read(root, "success")
    assert receipt["status"] == "passed" and receipt["last_check"]["outcomes"]["technical"]
    assert not receipt["last_check"]["outcomes"]["complete"] and not receipt["remaining"]
    assert receipt["last_check"]["usable_delta_count"] == 1


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        test(Path(directory))
    print("PASS: 金华 7 个缺口、跨批恢复、零增量换路、外部阻断、八路饱和及目标达标")
