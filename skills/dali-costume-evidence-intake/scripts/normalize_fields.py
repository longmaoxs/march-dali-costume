#!/usr/bin/env python3
"""把 angle / age_group 归一到受控词表；写前备份，保留 *_raw。

用法: python normalize_fields.py --records <证据库> [--apply]
"""
import argparse, glob, os, shutil, sys, time
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
VOCAB = yaml.safe_load(open(os.path.join(HERE, "..", "assets", "vocab.yaml"), encoding="utf-8"))

def build(field):
    m = {}
    for canon, variants in VOCAB[field].items():
        for v in variants:
            m[str(v)] = canon
    return m

ANGLE = build("angle"); AGE = build("age_group")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    files = []
    for root, dirs, names in os.walk(a.records):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("_dups", "_bad")]
        files += [os.path.join(root, n) for n in names if n.endswith(".yaml")]
    backup = os.path.join(a.records, f".backup-norm-{time.strftime('%Y%m%d-%H%M%S')}")
    changed = 0
    for p in files:
        try:
            d = yaml.safe_load(open(p, encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(d, dict) or d.get("type") != "photo":
            continue
        updates = {}
        for field, table in (("angle", ANGLE), ("age_group", AGE)):
            v = d.get(field)
            if v is None:
                continue
            canon = table.get(str(v))
            if canon and canon != v:
                updates[field] = canon
                updates[f"{field}_raw"] = v
        if not updates:
            continue
        changed += 1
        if not a.apply:
            print(f"[dry] {os.path.basename(p)}: {updates}")
            continue
        os.makedirs(backup, exist_ok=True)
        shutil.copy2(p, os.path.join(backup, os.path.basename(p)))
        d.update(updates)
        yaml.safe_dump(d, open(p, "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)
    print(f"{changed} photo records normalized" + (f"; backup {backup}" if a.apply and changed else ""))

if __name__ == "__main__":
    main()
