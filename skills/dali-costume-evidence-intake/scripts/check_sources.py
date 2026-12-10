#!/usr/bin/env python3
"""检查来源入口是否还活着（HTTP 状态），输出失效清单。

用法: python check_sources.py --csv sources.csv [--out dead.csv]
CSV 表头：id,name,url,type,note
"""
import argparse, csv, sys, urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/126 Safari/537.36"

def status(url, timeout=12):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA}, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status
    except Exception as e:
        return getattr(e, "code", 0) or str(e)[:40]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", default="dead-sources.csv")
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.csv, encoding="utf-8")))
    dead = []
    for r in rows:
        s = status(r["url"])
        if isinstance(s, int) and 200 <= s < 400:
            state = "OK"
        elif s in (403, 429):
            state = "BLOCKED"      # 反爬，不等于失效
        elif s in (404, 410):
            state = "MISSING"      # 路径失效，换入口
        else:
            state = "ERROR"
        print(f"{state:7} {s} {r['id']} {r['name']}")
        if state in ("MISSING", "ERROR"):
            dead.append(r)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys() if rows else ["id"])
        w.writeheader(); w.writerows(dead)
    print(f"{len(dead)}/{len(rows)} missing/error -> {a.out}（BLOCKED 需人工复核，不计失效）")

if __name__ == "__main__":
    main()
