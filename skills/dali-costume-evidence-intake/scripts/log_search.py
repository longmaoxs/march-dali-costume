#!/usr/bin/env python3
"""检索日志：每跑一条检索路，记一行。用于判断“什么时候该收手”。

用法:
  python log_search.py --log search-log.csv --branch <支系> --route 站点定向 \
      --query "某站 头饰 背面" --hits 42 --usable 3 --note "3 张可用，2 张重复"
  python log_search.py --log search-log.csv --summary
"""
import argparse, csv, os, sys, time
from collections import defaultdict
from pathlib import Path

from search_saturation import ROUND_END, assess_saturation

LEGACY_FIELDS = ["date", "branch", "route", "query", "hits", "usable", "note"]
FIELDS = LEGACY_FIELDS + ["round", "new_sha"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default="search-log.csv")
    ap.add_argument("--branch", default="")
    ap.add_argument("--route", default="")
    ap.add_argument("--query", default="")
    ap.add_argument("--hits", type=int, default=0)
    ap.add_argument("--usable", type=int, default=0)
    ap.add_argument("--round", type=int, help="本支系检索轮次，从 1 开始")
    ap.add_argument("--new-sha", type=int, help="本行相对已有证据新增的唯一 SHA 数")
    ap.add_argument("--close-round", action="store_true", help="标记本轮检索已完成")
    ap.add_argument("--note", default="")
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()

    if a.summary:
        if not os.path.exists(a.log):
            sys.exit("no log yet")
        rows = list(csv.DictReader(open(a.log, encoding="utf-8")))
        by_route = defaultdict(lambda: [0, 0, 0])
        for r in rows:
            if r["route"] == ROUND_END:
                continue
            k = (r["branch"], r["route"])
            by_route[k][0] += 1; by_route[k][1] += int(r["hits"] or 0); by_route[k][2] += int(r["usable"] or 0)
        print(f"{'branch':<20}{'route':<14}{'rounds':>7}{'hits':>8}{'usable':>8}")
        for (b, rt), (n, h, u) in sorted(by_route.items()):
            print(f"{b:<20}{rt:<14}{n:>7}{h:>8}{u:>8}")
        for branch in sorted({r["branch"] for r in rows}):
            saturated, detail = assess_saturation(Path(a.log), branch)
            print(f"{branch}: {'已饱和' if saturated else '未证饱和'} · {detail}")
        return

    new = not os.path.exists(a.log)
    if a.close_round:
        if a.query or a.route or a.hits or a.usable or a.new_sha:
            ap.error("结束轮次时只填支系和轮次")
        a.route, a.new_sha = ROUND_END, 0
    if a.round is not None or a.new_sha is not None or a.close_round:
        if not a.branch or not a.round or a.round < 1 or a.new_sha is None or min(a.new_sha, a.usable, a.hits) < 0:
            ap.error("逐轮日志须填支系、正整数轮次和非负新增 SHA")
        if not a.close_round and (not a.route or not a.query or a.route == ROUND_END):
            ap.error("检索行须填路线和查询")
    fields = FIELDS
    if not new:
        with open(a.log, encoding="utf-8-sig", newline="") as f:
            fields = next(csv.reader(f), [])
        if fields not in (FIELDS, LEGACY_FIELDS):
            ap.error("日志表头不符合检索模板")
        if fields == LEGACY_FIELDS and a.round is not None:
            ap.error("旧日志继续用于盘点，逐轮检索请另建日志")
    with open(a.log, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow({"date": time.strftime("%Y-%m-%d"), "branch": a.branch, "route": a.route,
                    "query": a.query, "hits": a.hits, "usable": a.usable, "note": a.note,
                    "round": a.round, "new_sha": a.new_sha})
    print(f"logged -> {a.log}")

if __name__ == "__main__":
    main()
