#!/usr/bin/env python3
"""扫证据记录 → 缺口矩阵。照片按 支系×年龄×视角；文献/器物/口述按各自两维。

用法:
  python gap_matrix.py --records <证据库/01-evidence> --out-csv m.csv --out-md gaps.md
  python gap_matrix.py --records ... --mode literature
  python gap_matrix.py --records ... --mode object --branch <支系>
"""
import argparse, csv, os, sys
from collections import Counter, defaultdict
import yaml

AGE_MAP = {"young": "青年", "bride": "新娘", "middle": "中年", "middle_aged": "中年",
           "old": "老年", "elderly": "老年", "child": "儿童", "kid": "儿童",
           "infant": "幼童", "teen": "少女", "teenager": "少女", "girl": "少女"}
ANGLE_MAP = {"正面": "正面", "front": "正面", "斜侧": "斜侧", "three_quarter": "斜侧",
             "严格侧面": "严格侧面", "侧面": "严格侧面", "side": "严格侧面",
             "背面": "背面", "back": "背面", "特写": "特写", "detail": "特写"}
VIEWS = ["正面", "斜侧", "严格侧面", "背面", "特写"]

MODES = {
    "photo":      ("type", "age_group", "angle", "worn"),
    "literature": ("type", "era", "topic", "all"),
    "object":     ("type", "object_type", "measured", "all"),
    "oral":       ("type", "speaker_role", "topic", "all"),
}

def norm(mode, rec):
    if mode == "photo":
        return AGE_MAP.get(str(rec.get("age_group", "")), str(rec.get("age_group", "unknown"))), \
               ANGLE_MAP.get(str(rec.get("angle", "")), str(rec.get("angle", "unknown")))
    if mode == "literature":
        return str(rec.get("era", "") or "unknown"), str(rec.get("topic", "") or "unknown")
    if mode == "object":
        m = rec.get("measured_by") or rec.get("dimensions")
        return str(rec.get("object_type", "") or "unknown"), ("已测绘" if m else "未测绘")
    return str(rec.get("speaker_role", "") or "unknown"), str(rec.get("topic", "") or "unknown")

def load(records, mode):
    rows, types, grades, licenses = [], Counter(), Counter(), Counter()
    for root, dirs, names in os.walk(records):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("_dups", "_bad")]
        for n in names:
            if not n.endswith((".yaml", ".yml")):
                continue
            try:
                r = yaml.safe_load(open(os.path.join(root, n), encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(r, dict) or "type" not in r:
                continue
            types[r["type"]] += 1
            grades[str(r.get("grade", ""))] += 1
            licenses[str(r.get("license", ""))] += 1
            if r["type"] != mode:
                continue
            d1, d2 = norm(mode, r)
            bs = r.get("branches") or [r.get("branch") or "unknown"]
            if isinstance(bs, str):
                bs = [bs]
            for b in bs:
                rows.append({"branch": b, "d1": d1, "d2": d2,
                             "worn": str(r.get("wear_state", ""))})
    return rows, types, grades, licenses

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--mode", default="photo", choices=list(MODES))
    ap.add_argument("--branch", action="append", default=[])
    ap.add_argument("--out-csv", default="matrix.csv")
    ap.add_argument("--out-md", default="gaps.md")
    a = ap.parse_args()

    rows, types, grades, licenses = load(a.records, a.mode)
    if a.branch:
        rows = [r for r in rows if r["branch"] in a.branch]
    if a.mode == "photo":
        rows = [r for r in rows if r["worn"] in ("worn", "穿着", "")]

    counts = Counter((r["branch"], r["d1"], r["d2"]) for r in rows)
    branches = sorted({r["branch"] for r in rows}) or ["unknown"]
    d1s = sorted({r["d1"] for r in rows}) or ["unknown"]
    d2s = VIEWS if a.mode == "photo" else (sorted({r["d2"] for r in rows}) or ["unknown"])

    with open(a.out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if a.mode == "photo":
            w.writerow(["branch", "age_group", "angle", "worn_count"])
            for b in branches:
                for d1 in d1s:
                    for d2 in d2s:
                        w.writerow([b, d1, d2, counts.get((b, d1, d2), 0)])
        else:
            w.writerow(["branch", "dim1", "dim2", "count"])
            for b in branches:
                for d1 in d1s:
                    for d2 in d2s:
                        w.writerow([b, d1, d2, counts.get((b, d1, d2), 0)])

    gaps = [(b, d1, d2) for b in branches for d1 in d1s for d2 in d2s if counts.get((b, d1, d2), 0) == 0]
    with open(a.out_md, "w", encoding="utf-8") as f:
        f.write(f"# 缺口矩阵（{a.mode}）\n\n")
        f.write(f"- 展开行数：{len(rows)}（多支记录按支展开）\n- 全部类型：{dict(types)}\n- 评级：{dict(grades)}\n- 许可：{dict(licenses)}\n\n")
        f.write("## 覆盖\n\n| 支系 | " + " | ".join(d2s) + " |\n|---|" + "---|" * len(d2s) + "\n")
        for b in branches:
            cells = [str(sum(counts.get((b, d1, d2), 0) for d1 in d1s)) for d2 in d2s]
            f.write(f"| {b} | " + " | ".join(cells) + " |\n")
        f.write(f"\n## 空单元格：{len(gaps)} 个\n\n")
        by_b = defaultdict(list)
        for b, d1, d2 in gaps:
            by_b[b].append(f"{d1}-{d2}")
        for b, items in by_b.items():
            f.write(f"- **{b}**：" + "、".join(items) + "\n")
    print(f"[{a.mode}] matrix -> {a.out_csv}; gaps -> {a.out_md}; zero cells: {len(gaps)}")

if __name__ == "__main__":
    main()
