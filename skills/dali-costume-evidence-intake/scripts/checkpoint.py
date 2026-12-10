#!/usr/bin/env python3
"""主动压缩与断点续跑：把进度落到磁盘，下一线程只读摘要，不重放旧历史。

子命令:
  init     --state run-state.json --branch <id> [--pages 40] [--chars 150000]
  page     --state run-state.json --route <name> [--url U] [--hits 0] [--usable 0] [--chars 600]
  record   --state run-state.json --id E-P090 --type photo
  status   --state run-state.json
  handoff  --state run-state.json --out HANDOFF.md
  resume   --state run-state.json

设计目标：单轮上下文只装“计数 + 下一批 URL”，不装整页正文。
到 60% 预算提示压缩，到 80% 强制停止并写 handoff；已爆过的线程永不复用。
"""
import argparse
from contextlib import contextmanager
from fcntl import flock, LOCK_EX
import json
import os
import sys
import time
from pathlib import Path
from tempfile import NamedTemporaryFile

FIELDS = ("branch", "pages_cap", "chars_cap", "pages", "chars", "records", "routes", "gaps", "queue", "started")


def load(p):
    if not os.path.exists(p):
        sys.exit(f"状态文件不存在：{p}（先 init）")
    return json.load(open(p, encoding="utf-8"))


@contextmanager
def locked(path):
    with open(str(path) + ".lock", "a") as lock:
        flock(lock, LOCK_EX)
        yield


def atomic_write(path, content):
    path = Path(path)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
    try:
        temp.write_text(content, encoding="utf-8")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def save(p, d):
    d["updated"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    atomic_write(p, json.dumps(d, ensure_ascii=False, indent=1) + "\n")


def new_state(branch, pages=40, chars=150000):
    state = {k: ([] if k in ("routes", "gaps", "queue") else ({} if k == "records" else 0)) for k in FIELDS}
    state.update(branch=branch, pages_cap=pages, chars_cap=chars, batch=1)
    state["started"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    return state


def next_batch(state):
    state.update(batch=state.get("batch", 1) + 1, pages=0, chars=0)


def budget_fraction(state):
    return max(state["pages"] / state["pages_cap"], state["chars"] / state["chars_cap"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["init", "page", "record", "status", "handoff", "resume"])
    ap.add_argument("--state", default="run-state.json")
    ap.add_argument("--branch", default="")
    ap.add_argument("--pages", type=int, default=40)
    ap.add_argument("--chars", type=int, default=150000)
    ap.add_argument("--route", default="")
    ap.add_argument("--url", default="")
    ap.add_argument("--hits", type=int, default=0)
    ap.add_argument("--usable", type=int, default=0)
    ap.add_argument("--chars-in", type=int, default=0)
    ap.add_argument("--id", default="")
    ap.add_argument("--type", default="")
    ap.add_argument("--gap", default="")
    ap.add_argument("--out", default="HANDOFF.md")
    a = ap.parse_args()

    if a.cmd == "init":
        if a.pages <= 0 or a.chars <= 0:
            ap.error("预算须为正数")
        d = new_state(a.branch, a.pages, a.chars)
        save(a.state, d)
        print(f"init {a.state}: branch={a.branch} pages=0/{a.pages} chars=0/{a.chars}")
        return

    d = load(a.state)
    if "continuation" in d:
        ap.error("请用 retry_acceptance.py 操作验收续跑状态")

    if a.cmd == "page":
        d["pages"] += 1
        used = a.chars_in or 600
        d["chars"] += used
        d["routes"].append({"route": a.route, "url": a.url, "hits": a.hits, "usable": a.usable, "chars": used})
        save(a.state, d)
        pct = 100 * d["pages"] / d["pages_cap"] if d["pages_cap"] else 0
        print(f"page {d['pages']}/{d['pages_cap']} ({pct:.0f}%) chars={d['chars']}/{d['chars_cap']} route={a.route} usable={a.usable}")
        if d["pages"] >= d["pages_cap"]:
            print("STOP: 页数到顶，立刻写 handoff 并停，不许继续抓。")
        elif pct >= 80:
            print("COMPACT NOW: 已到 80% 页预算，停止检索，写 handoff，换新线程。")
        elif pct >= 60:
            print("WARN: 已到 60% 页预算，先把进度写入 handoff，再决定是否继续。")
        return

    if a.cmd == "record":
        d["records"][a.id] = a.type
        save(a.state, d)
        print(f"record {a.id} ({a.type}); total={len(d['records'])}")
        return

    if a.cmd == "status":
        pct = 100 * d["pages"] / d["pages_cap"] if d["pages_cap"] else 0
        cpc = 100 * d["chars"] / d["chars_cap"] if d["chars_cap"] else 0
        print(f"branch={d['branch']} pages={d['pages']}/{d['pages_cap']} ({pct:.0f}%) chars={d['chars']}/{d['chars_cap']} ({cpc:.0f}%) records={len(d['records'])}")
        print("by type: " + ", ".join(f"{t}={sum(1 for v in d['records'].values() if v == t)}" for t in sorted(set(d['records'].values()))) if d["records"] else "by type: —")
        if d["gaps"]:
            print("gaps: " + "; ".join(d["gaps"]))
        if pct >= 80 or cpc >= 80:
            print("STOP: 预算已到 80%，写 handoff，换新线程。")
        elif pct >= 60 or cpc >= 60:
            print("COMPACT NOW: 预算已到 60%，先写 handoff。")
        return

    if a.cmd == "handoff":
        pct = 100 * d["pages"] / d["pages_cap"] if d["pages_cap"] else 0
        lines = [
            f"# HANDOFF · {d['branch']}",
            "",
            f"- 进度：{d['pages']}/{d['pages_cap']} 页（{pct:.0f}%），{d['chars']}/{d['chars_cap']} 字",
            f"- 记录：{len(d['records'])} 条（" + ", ".join(f"{k}={v}" for k, v in sorted(d["records"].items())) + "）",
            "- 已跑路线：",
        ]
        for r in d["routes"][-12:]:
            lines.append(f"  - {r['route']} | {r['url'][:80]} | hits={r['hits']} usable={r['usable']}")
        lines += ["- 缺口："] + ([f"  - {g}" for g in d["gaps"]] or ["  - 暂无"])
        lines += ["- 下一批队列："] + ([f"  - {u}" for u in d["queue"]] or ["  - 待定"])
        lines += ["", "> 新线程只读本文件 + 状态文件；不要重读旧页面、不要重放旧对话。"]
        open(a.out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
        print(f"handoff -> {a.out} ({os.path.getsize(a.out)} bytes)")
        return

    if a.cmd == "resume":
        next_batch(d)
        save(a.state, d)
        pct = 100 * d["pages"] / d["pages_cap"] if d["pages_cap"] else 0
        print(f"resume {d['branch']}: pages={d['pages']}/{d['pages_cap']} ({pct:.0f}%) records={len(d['records'])}")
        print("next: " + ("; ".join(d["queue"][:5]) if d["queue"] else "看 HANDOFF.md"))
        return


if __name__ == "__main__":
    main()
