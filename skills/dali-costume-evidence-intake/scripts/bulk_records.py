#!/usr/bin/env python3
"""从 CSV 批量新建文献/器物记录（自动编号、写 excerpt、dry-run）。

CSV 表头：
  type,title,source,grade,license,branches,era,topic,locator,excerpt_text,note[,id]
  branches 用分号分隔；excerpt_text 会写成 excerpts/<id>.md

用法:
  python bulk_records.py --records <证据库> --csv batch.csv [--apply]
"""
import argparse, csv, os, re, sys, time
import yaml

PREFIX = {"literature": "E-L", "object": "E-M", "oral": "E-O"}

def next_id(base, t):
    pre = PREFIX[t]
    pat = re.compile(rf"^{pre}(\d{{3}})$")
    nums = []
    for root, dirs, names in os.walk(base):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for n in names:
            m = pat.match(os.path.splitext(n)[0])
            if m:
                nums.append(int(m.group(1)))
    return (max(nums) + 1) if nums else 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--csv", required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    rows = list(csv.DictReader(open(a.csv, encoding="utf-8")))
    counters = {t: next_id(a.records, t) for t in PREFIX}
    stamp = time.strftime('%Y%m%d-%H%M%S')
    backup = os.path.join(a.records, f".backup-bulk-{stamp}")
    made = 0
    for r in rows:
        t = (r.get("type") or "").strip()
        if t not in PREFIX:
            print(f"[skip] bad type: {t}", file=sys.stderr); continue
        rid = (r.get("id") or "").strip()
        if not rid:
            rid = f"{PREFIX[t]}{counters[t]:03d}"; counters[t] += 1
        folder = {"literature": "literature", "object": "objects", "oral": "oral"}[t]
        outdir = os.path.join(a.records, folder)
        path = os.path.join(outdir, f"{rid}.yaml")
        branches = [b for b in (r.get("branches") or "").replace("；", ";").split(";") if b.strip()]
        rec = dict(id=rid, type=t, branch=(branches[0] if branches else ""), branches=branches or None,
                   title=r.get("title", ""), source=r.get("source", ""), grade=r.get("grade", ""),
                   license=r.get("license", "reference-only"), observed_at=time.strftime("%Y-%m-%d"),
                   era=r.get("era", ""), topic=r.get("topic", ""), status="provisional",
                   review="pending", recorded_by=r.get("recorded_by", "mausbot"),
                   note=r.get("note", ""))
        if t == "literature":
            rec["locator"] = r.get("locator", "")
            rec["excerpt"] = f"excerpts/{rid}.md"
        if t == "object":
            rec["object_type"] = r.get("object_type", "")
            rec["holder"] = r.get("holder", "")
            rec["dimensions"] = {}
        if not a.apply:
            print(f"[dry] {rid} {rec['title'][:40]}")
            continue
        os.makedirs(outdir, exist_ok=True)
        yaml.safe_dump(rec, open(path, "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)
        if t == "literature" and r.get("excerpt_text"):
            exdir = os.path.join(a.records, "excerpts"); os.makedirs(exdir, exist_ok=True)
            open(os.path.join(exdir, f"{rid}.md"), "w", encoding="utf-8").write(r["excerpt_text"])
        made += 1
    print(f"{made} records created" + (f"; backup dir {backup}" if a.apply and made else ""))

if __name__ == "__main__":
    main()
