#!/usr/bin/env python3
"""检索日志：每跑一条检索路，记一行。用于判断“什么时候该收手”。

用法:
  python log_search.py --log search-log.csv --branch <支系> --route 站点定向 \
      --query "某站 头饰 背面" --hits 42 --usable 3 --note "3 张可用，2 张重复"
  python log_search.py --log search-log.csv --summary
"""
import argparse, csv, os, sys, time
from collections import defaultdict

FIELDS = ["date", "branch", "route", "query", "hits", "usable", "note"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default="search-log.csv")
    ap.add_argument("--branch", default="")
    ap.add_argument("--route", default="")
    ap.add_argument("--query", default="")
    ap.add_argument("--hits", type=int, default=0)
    ap.add_argument("--usable", type=int, default=0)
    ap.add_argument("--note", default="")
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()

    if a.summary:
        if not os.path.exists(a.log):
            sys.exit("no log yet")
        rows = list(csv.DictReader(open(a.log, encoding="utf-8")))
        by_route = defaultdict(lambda: [0, 0, 0])
        for r in rows:
            k = (r["branch"], r["route"])
            by_route[k][0] += 1; by_route[k][1] += int(r["hits"] or 0); by_route[k][2] += int(r["usable"] or 0)
        print(f"{'branch':<20}{'route':<14}{'rounds':>7}{'hits':>8}{'usable':>8}")
        for (b, rt), (n, h, u) in sorted(by_route.items()):
            print(f"{b:<20}{rt:<14}{n:>7}{h:>8}{u:>8}")
        print("\n连续两轮 usable=0 的组合应判饱和，停止该路。")
        return

    new = not os.path.exists(a.log)
    with open(a.log, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow({"date": time.strftime("%Y-%m-%d"), "branch": a.branch, "route": a.route,
                    "query": a.query, "hits": a.hits, "usable": a.usable, "note": a.note})
    print(f"logged -> {a.log}")

if __name__ == "__main__":
    main()
