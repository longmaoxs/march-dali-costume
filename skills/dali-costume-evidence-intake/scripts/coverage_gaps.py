#!/usr/bin/env python3
"""对照支系全树与证据记录：每个支系有多少专属记录、多少只是县级覆盖、哪些完全空白。

用法:
  python coverage_gaps.py --tree <02-form/branches> --records <01-evidence> --out coverage.md
"""
import argparse, glob, os
from collections import Counter, defaultdict
import yaml

def load_tree(path):
    ids, zh, parent, alias = {}, {}, {}, {}
    files = [path] if os.path.isfile(path) else glob.glob(os.path.join(path, "*.yaml"))
    for f in files:
        if os.path.basename(f).startswith("_"):
            continue
        try:
            d = yaml.safe_load(open(f, encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(d, dict) or d.get("level") != "L3":
            continue
        n = d.get("names") or {}
        ids[d["id"]] = True
        zh[d["id"]] = n.get("zh") or d.get("zh") or ""
        parent[d["id"]] = d.get("parent")
        for al in (d.get("aliases") or []):
            alias[str(al)] = d["id"]
        alias[d["id"]] = d["id"]
    return ids, zh, parent, alias

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("--records", required=True)
    ap.add_argument("--out", default="coverage.md")
    a = ap.parse_args()

    ids, zh, parent, alias = load_tree(a.tree)
    children = defaultdict(list)
    for b, p in parent.items():
        children[p].append(b)

    DRESS = {"头饰", "上装", "下装", "银饰", "工艺", "礼俗", "传说"}
    direct, county, topics = Counter(), Counter(), defaultdict(Counter)
    dress = Counter()
    for root, dirs, names in os.walk(a.records):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("_dups", "_bad")]
        for n in names:
            if not n.endswith(".yaml"):
                continue
            try:
                r = yaml.safe_load(open(os.path.join(root, n), encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(r, dict) or r.get("type") not in ("literature", "oral", "object", "photo"):
                continue
            for b in (r.get("branches") or [r.get("branch")]):
                if not b or b == "multi":
                    continue
                b = alias.get(b, b)
                if b in ids:
                    direct[b] += 1; topics[b][r.get("topic", "unknown")] += 1
                    if r.get("type") == "photo" or r.get("topic") in DRESS:
                        dress[b] += 1
                elif b in children:
                    for cb in children[b]:
                        county[cb] += 1

    rows = sorted(ids, key=lambda b: (direct[b] + county[b], direct[b], b))
    blank = [b for b in rows if not direct[b] and not county[b]]
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("# 支系证据覆盖\n\n")
        f.write(f"- 支系总数：{len(ids)}\n")
        f.write(f"- 有专属记录：{sum(1 for b in ids if direct[b])}\n")
        f.write(f"- 其中有服饰类记录：{sum(1 for b in ids if dress[b])}\n")
        f.write(f"- 只有县级覆盖：{sum(1 for b in ids if county[b] and not direct[b])}\n")
        f.write(f"- 完全空白：{len(blank)}\n\n")
        f.write("| 支系 | 名称 | 专属记录 | 其中服饰类 | 县级覆盖 | 主题 |\n|---|---|---|---|---|---|\n")
        for b in rows:
            t = "、".join(f"{k}×{v}" for k, v in topics[b].most_common()) or "—"
            f.write(f"| {b} | {zh[b]} | {direct[b]} | {dress[b]} | {county[b]} | {t} |\n")
        f.write("\n## 完全空白\n\n")
        f.write("、".join(f"{zh[b]}({b})" for b in blank) + "\n")
    print(f"coverage -> {a.out}; direct {sum(1 for b in ids if direct[b])}/{len(ids)}, blank {len(blank)}")

if __name__ == "__main__":
    main()
