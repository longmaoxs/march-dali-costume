#!/usr/bin/env python3
"""验收续跑的领取、记录和换批。门禁负责生成队列和重验。"""
import argparse
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
import shlex
import sys

from checkpoint import atomic_write, budget_fraction, load, locked, new_state, next_batch, save
from log_search import FIELDS
from check_records import record_problems
from search_saturation import ROUND_END, ROUTES, assess_saturation


METHODS = dict(zip(ROUTES, (
    "图片反查原发布页", "县政府或县融媒活动原稿", "州级媒体原稿和早期图注",
    "博物馆图录、展签及巡展图档", "县志原章、论文或地方书目",
    "公开视频及发布者原始说明", "地方社区旧帖追原出处", "馆藏编号、采集档案或机构目录",
)))
ORDERS = {
    "photo": (7, 3, 1, 2, 5, 0, 4, 6),
    "literature": (4, 7, 3, 1, 2, 6, 5, 0),
    "object": (7, 3, 4, 1, 2, 0, 5, 6),
    "oral": (1, 5, 7, 4, 6, 2, 3, 0),
}


def identity(record):
    digest = record.get("sha256")
    if digest:
        return "sha:" + str(digest).lower()
    source = record.get("source_family") or record.get("source")
    if not source:
        return None
    return json.dumps([record["type"], source, record.get("locator")], ensure_ascii=False, sort_keys=True)


def setup(args):
    path = args.continuation / "run-state.json"
    inputs = {key: str(Path(getattr(args, key)).resolve()) for key in
              ("records", "audit", "questions", "answers", "search_log", "report")
              if getattr(args, key)}
    frozen = args.questions.read_bytes()
    scope = dict(branch=args.branch, expect=args.expect, inputs=inputs,
                 plan_sha256=sha256(frozen).hexdigest())
    if path.exists():
        state = load(path)
        if state["continuation"]["scope"] != scope:
            raise ValueError("续跑目录的支系、验收目标、冻结计划或输入路径已经绑定")
        return state

    state = new_state(args.branch)
    prior = []
    if args.search_log:
        with args.search_log.open(encoding="utf-8-sig", newline="") as handle:
            prior = [row for row in csv.DictReader(handle) if row.get("branch") == args.branch]
    state["continuation"] = dict(scope=scope, frozen=frozen.decode(), prior_search=prior,
                                 round=1, attempts=[], checks=[], queue=[], active=None,
                                 baseline=[], known=[], known_sha=[])
    return state


def proposal(branch, gap, history, prior):
    need = gap["requirement"]
    order = [ROUTES[i] for i in ORDERS.get(need["type"], ORDERS["literature"])]
    if need["type"] == "repair":
        order = ["本地校验"]
    seen = {(row["route"], row["query"]) for row in prior if row.get("route") and row.get("query")}
    seen.update((row["route"], row["result"]["query"]) for row in history)
    seen.update((row["route"], row["query"]) for row in history)
    previous = [row for row in history if row["gap"]["key"] == gap["key"]]
    route = order[len(previous) % len(order)]
    where = gap.get("scope", {}).get("place_period", branch).split("；")[0]
    focus = need.get("view") or gap.get("scope", {}).get("component") or need["need"]
    terms = [where, focus, *[gap.get("scope", {}).get(key, "") for key in ("age_identity", "occasion")]]
    terms = " ".join(term for term in terms if term)
    source = METHODS.get(route, "门禁核验摘要及其输入记录")
    query = f"{terms} {source}"
    if (route, query) in seen:
        query = f"{query} {need['need']}"
    if (route, query) in seen:
        query = f"{query} {gap['question']}（检索变体 {len(history) + 1}，按新出处或时间段收窄）"
    alternatives = [{"route": other, "source": METHODS[other]} for other in order if other != route]
    return dict(gap=gap, route=route, source=source, query=query, alternatives=alternatives)


def publish(directory, state):
    run = state["continuation"]
    scope = run["scope"]
    command = [sys.executable, str(Path(__file__).with_name("check_professional_gate.py").resolve()),
               "--branch", state["branch"], "--expect", scope["expect"]]
    for key, value in scope["inputs"].items():
        command += ["--" + key.replace("_", "-"), value]
    command += ["--continuation", str(directory), "--out", str(directory / "acceptance.md")]
    check = run["checks"][-1]
    latest = dict(number=len(run["checks"]), outcomes=check["outcomes"],
                  usable_delta_count=len(check["usable_delta"]))
    receipt = dict(branch=state["branch"], objective=scope["expect"], plan_sha256=scope["plan_sha256"],
                   status=run["status"], batch=state["batch"], round=run["round"],
                   budget=dict(pages=state["pages"], chars=state["chars"],
                               compact=budget_fraction(state) >= .6, handoff=budget_fraction(state) >= .8),
                   state=str(directory / "run-state.json"), recheck=shlex.join(command),
                   last_check=latest, active=run["active"], next=run["queue"][:1],
                   remaining=[gap["key"] for gap in run["remaining"]],
                   saturation=run["saturation"], lessons=summarize(run["attempts"]))
    cli = [sys.executable, str(Path(__file__).resolve()), "--directory", str(directory)]
    receipt["claim"] = shlex.join(cli + ["claim"])
    receipt["resume"] = shlex.join(cli + ["resume", "--batch", str(state["batch"])])
    atomic_write(directory / "handoff.json", json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")


def summarize(attempts):
    by_route = {}
    for row in attempts:
        stats = by_route.setdefault(row["route"], dict(attempts=0, blocked=0, unique_sha=0,
                                                      usable=0, latest_lesson=""))
        result = row["result"]
        stats["attempts"] += 1
        stats["blocked"] += result["outcome"] in ("blocked", "external")
        stats["unique_sha"] += len(result["unique_sha"])
        stats["usable"] += len(result.get("usable", []))
        stats["latest_lesson"] = result["lesson"]
    return by_route


def search_log(directory, state):
    run = state["continuation"]
    buffer = StringIO()
    writer = csv.DictWriter(buffer, fieldnames=FIELDS)
    writer.writeheader()
    for row in run["attempts"]:
        result = row["result"]
        if row["route"] == "本地校验":
            continue
        route = row["route"] if result["outcome"] == "searched" else "访问受阻"
        writer.writerow(dict(branch=state["branch"], route=route, query=result["query"],
                             hits=result["hits"], usable=len(result.get("usable", [])),
                             note=result["lesson"], round=row["search_round"],
                             new_sha=len(result["unique_sha"])))
        if row.get("close"):
            writer.writerow(dict(branch=state["branch"], route=ROUND_END, hits=0, usable=0,
                                 round=row["search_round"], new_sha=0))
    path = directory / "round-search.csv"
    atomic_write(path, buffer.getvalue())
    return assess_saturation(path, state["branch"])


def sync(args, state, records, gaps, outcomes, details, registered):
    run = state["continuation"]
    evidence = sorted({key for record in records if not record_problems(record) and (key := identity(record))})
    ids = {record["id"]: record["type"] for record in records if record.get("id")}
    if not run["checks"]:
        run["baseline"] = evidence
        run["known_sha"] = sorted({"sha:" + str(record["sha256"]).lower()
                                      for record in registered if record.get("sha256")})
    known = set(run["known"]) | set(run["baseline"])
    delta = sorted(set(evidence) - known)
    run["known"] = sorted(set(delta) | set(run["known"]))
    known_sha = set(run["known_sha"]) | {key for key in evidence if key.startswith("sha:")}
    run["known_sha"] = sorted(known_sha)
    state["records"].update(ids)
    check = dict(outcomes=outcomes, gaps=[gap["key"] for gap in gaps],
                 evidence=list(ids), usable_delta=delta, details=details,
                 record_sha256={record["id"]: sha256(json.dumps(record, default=str, sort_keys=True,
                                 ensure_ascii=False).encode()).hexdigest()
                                for record in registered if record.get("id")},
                 input_sha256={key: sha256(Path(value).read_bytes()).hexdigest()
                               for key, value in run["scope"]["inputs"].items() if key != "records"})
    attempts = run["attempts"]
    pending = attempts and "recheck" not in attempts[-1]["result"]
    if pending or not run["checks"] or any(check[key] != run["checks"][-1][key] for key in check if key != "usable_delta"):
        run["checks"].append(check)
    if pending:
        attempts[-1]["result"].update(recheck=len(run["checks"]), usable=delta)
    run["remaining"] = gaps
    external = {row["gap"]["key"] for row in attempts if row["result"]["outcome"] == "external"}
    open_gaps = [gap for gap in gaps if gap["key"] not in external]
    current = [row for row in attempts if row["round"] == run["round"]]
    tried = {row["gap"]["key"] for row in current}
    ready = [gap for gap in open_gaps if gap["key"] not in tried]
    if current and not ready and not run["active"]:
        searched = [row for row in current if row["route"] != "本地校验"]
        if searched:
            searched[-1]["close"] = True
        run["round"] += 1
        ready = open_gaps

    saturated, summary = search_log(args.continuation, state)
    # Require coverage of the remaining targets as well as the global route test.
    diverse = all(len({row["route"] for row in attempts if row["gap"]["key"] == gap["key"]
                       and row["result"]["outcome"] == "searched"}) >= 2 for gap in open_gaps)
    closed = [row["round"] for row in attempts if row.get("close")]
    current_keys = {gap["key"] for gap in open_gaps}
    recent_coverage = all(current_keys <= {
        row["gap"]["key"] for row in attempts if row["round"] == number
        and row["result"]["outcome"] == "searched"
    } for number in closed[-2:])
    saturated = saturated and diverse and recent_coverage
    run["saturation"] = dict(verified=saturated, detail=summary, diverse_remaining=diverse, recent_coverage=recent_coverage)
    if outcomes[args.expect]:
        run["status"] = "passed"
    elif not open_gaps:
        run["status"] = "external_block"
    elif saturated:
        run["status"] = "saturated"
    elif budget_fraction(state) >= .8:
        run["status"] = "handoff"
    else:
        run["status"] = "continue"
    run["queue"] = [proposal(state["branch"], gap, attempts, run["prior_search"]) for gap in ready
                    if not run["active"] or gap["key"] != run["active"]["gap"]["key"]]
    if run["status"] in ("passed", "external_block", "saturated"):
        run["queue"] = []
    save(args.continuation / "run-state.json", state)
    publish(args.continuation, state)
    return saturated, summary


def perform(args, parser, state):
    run = state["continuation"]
    active = run["active"]
    attempts = run["attempts"]
    needs_check = attempts and "recheck" not in attempts[-1]["result"]
    if args.action == "status":
        return
    result = None
    if args.action == "record":
        result = json.loads(args.result.read_text(encoding="utf-8"))
        if any(row["id"] == args.id and row["submitted"] == result for row in attempts):
            return
    if run["status"] in ("passed", "external_block", "saturated"):
        parser.error(f"已停止：{run['status']}")
    if args.action == "resume":
        if args.batch is not None and args.batch != state["batch"]:
            if args.batch < state["batch"]:
                return
            parser.error("续跑批次和收据不一致")
        next_batch(state)
        run["status"] = "recheck" if needs_check else "continue"
        if active:
            active["resumed_in"] = state["batch"]
        return
    if needs_check:
        parser.error("先执行交接收据中的 recheck")
    if args.action == "claim":
        if not active:
            if budget_fraction(state) >= .8:
                parser.error("批次预算到限，请在新线程 resume")
            if not run["queue"]:
                parser.error("没有待领取缺口，请先复验")
            action = run["queue"].pop(0)
            prior_rounds = sum(bool(row.get("close")) for row in attempts)
            run["active"] = dict(action, id=len(attempts) + 1, round=run["round"],
                                 search_round=prior_rounds + 1, batch=state["batch"], visits=[], pending_sources=[])
        print(json.dumps(run["active"], ensure_ascii=False))
        return

    if args.action in ("queue-source", "visit"):
        if args.id != (active or {}).get("id"):
            parser.error("来源必须对应当前领取 ID")
        if not args.url or not args.url.strip():
            parser.error("须提供 URL 或来源定位")
        if any(visit["url"] == args.url for visit in state["routes"]):
            return
        if args.action == "queue-source":
            if args.url not in active["pending_sources"]:
                active["pending_sources"].append(args.url)
            return
        if args.chars < 0:
            parser.error("visit 须提供非负字数")
        if budget_fraction(state) >= .8 or state["chars"] + args.chars > state["chars_cap"]:
            parser.error("批次预算已到限，请交接并在新线程 resume")
        visit = dict(route=active["route"], url=args.url, chars=args.chars, batch=state["batch"], attempt=args.id)
        active["visits"].append(visit)
        if args.url in active["pending_sources"]:
            active["pending_sources"].remove(args.url)
        state["routes"].append(visit)
        state["pages"] += 1
        state["chars"] += args.chars
        if budget_fraction(state) >= .8:
            run["status"] = "handoff"
        return

    if args.id != (active or {}).get("id"):
        parser.error("结果必须对应当前领取 ID")
    required = {"query", "visited", "outcome", "reason", "lesson", "sha256", "hits", "pages", "chars"}
    if not isinstance(result, dict) or not required.issubset(result):
        parser.error("结果 JSON 缺字段，请按验收续跑参考填写")
    for key in ("query", "lesson", "reason"):
        if not isinstance(result[key], str) or not result[key].strip():
            parser.error(f"{key} 须提供可复核内容")
    visited = result["visited"]
    if not isinstance(visited, list) or not visited or not all(isinstance(v, str) and v.strip() for v in visited):
        parser.error("visited 须提供实际查询入口、URL、书目定位或阻断凭据")
    if result["outcome"] not in ("searched", "blocked", "external", "repaired"):
        parser.error("无效 outcome")
    if (active["route"] == "本地校验") != (result["outcome"] == "repaired") and result["outcome"] != "external":
        parser.error("本地校验须填 repaired，公开检索须填 searched 或 blocked")
    for key in ("hits", "pages", "chars"):
        if type(result[key]) is not int or result[key] < 0:
            parser.error(f"{key} 须为非负整数")
    logged = {visit["url"] for visit in active["visits"]}
    if active["pending_sources"] and not set(active["pending_sources"]) <= set(visited):
        parser.error("须走完待访来源或在 visited 和 reason 中记录其实际排除依据")
    if logged and (result["pages"] or result["chars"] or not logged <= set(visited)):
        parser.error("已有 visit 记账时须汇总全部访问，pages 和 chars 填 0")
    if state["pages"] + result["pages"] > state["pages_cap"] or state["chars"] + result["chars"] > state["chars_cap"]:
        parser.error("超出批次预算，请续跑后按实际访问逐条记账")
    if not isinstance(result["sha256"], list) or any(not isinstance(v, str) or not re.fullmatch("[a-fA-F0-9]{64}", v) for v in result["sha256"]):
        parser.error("sha256 须为 64 位十六进制字符串列表")
    if any(row["route"] == active["route"] and row["result"]["query"] == result["query"]
           for row in attempts) or any(row.get("route") == active["route"] and row.get("query") == result["query"]
                                      for row in run["prior_search"]):
        parser.error("查询已记账，请记录实际采用的新查询或定位")
    known = set(run["known_sha"])
    sha = {"sha:" + value.lower() for value in result["sha256"]}
    run["known_sha"] = sorted(known | sha)
    attempts.append(dict(active, recorded_batch=state["batch"], submitted=result,
                         result=dict(result, unique_sha=sorted(sha - known))))
    state["pages"] += result["pages"]
    state["chars"] += result["chars"]
    state["routes"].extend(dict(route=active["route"], url=url, batch=state["batch"],
                                attempt=args.id) for url in visited if url not in logged)
    run["active"] = None
    run["status"] = "recheck"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("action", choices=("claim", "queue-source", "visit", "record", "resume", "status"))
    parser.add_argument("--id", type=int)
    parser.add_argument("--batch", type=int, help="交接收据中的原批次号")
    parser.add_argument("--result", type=Path)
    parser.add_argument("--url")
    parser.add_argument("--chars", type=int, default=600)
    args = parser.parse_args()
    if args.action in ("queue-source", "visit") and args.id is None:
        parser.error("来源操作须指定 --id")
    if args.action == "record" and (args.id is None or args.result is None):
        parser.error("record 须指定 --id 和 --result")
    directory = args.directory.resolve()
    path = directory / "run-state.json"
    try:
        with locked(path):
            state = load(path)
            perform(args, parser, state)
            if args.action != "status":
                save(path, state)
            publish(directory, state)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(directory / "handoff.json", file=sys.stderr)


if __name__ == "__main__":
    main()
