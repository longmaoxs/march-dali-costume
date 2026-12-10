#!/usr/bin/env python3
"""批量补字段：从 CSV 给已有记录追加/更新字段（保留原文件与注释）。

CSV 表头：id,field1,field2,...；第一列必须是 id。
默认 dry-run，只打印将要改什么；加 --apply 才写，写前自动备份到 <dir>/.backup-<date>/。

用法:
  python annotate_fields.py --records <证据库>/literature --csv era-topic.csv --apply
"""
import argparse, csv, json, os, shutil, sys, time
import yaml

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--csv", required=True)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--marker", default="annotated")
    a = ap.parse_args()

    rows = list(csv.DictReader(open(a.csv, encoding="utf-8")))
    if not rows or "id" not in rows[0]:
        sys.exit("csv 需要 id 列")
    fields = [k for k in rows[0] if k != "id"]

    index = {}
    for root, dirs, names in os.walk(a.records):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("_dups", "_bad")]
        for n in names:
            if n.endswith((".yaml", ".yml")):
                index[os.path.splitext(n)[0]] = os.path.join(root, n)

    backup = os.path.join(a.records, f".backup-{time.strftime('%Y%m%d-%H%M%S')}")
    changed = 0
    for r in rows:
        rid = r["id"].strip()
        path = index.get(rid)
        if not path:
            print(f"[miss] {rid}", file=sys.stderr); continue
        rec = yaml.safe_load(open(path, encoding="utf-8")) or {}
        todo = {}
        for k in fields:
            v = r.get(k)
            if v in (None, ""):
                continue
            if v[:1] in "[{":
                try:
                    v = json.loads(v)
                except Exception:
                    pass
            if str(rec.get(k, "")) != str(v):
                todo[k] = v
        if not todo:
            continue
        if not a.apply:
            print(f"[dry] {rid}: " + ", ".join(f"{k}={v}" for k, v in todo.items()))
            continue
        os.makedirs(backup, exist_ok=True)
        shutil.copy2(path, os.path.join(backup, os.path.basename(path)))
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"\n# --- {a.marker} ---\n")
            for k, v in todo.items():
                f.write(f"{k}: {json.dumps(v, ensure_ascii=False)}\n")
        changed += 1
    print(f"{changed} records updated" + (f"; backup: {backup}" if a.apply and changed else ""))

if __name__ == "__main__":
    main()
