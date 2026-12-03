#!/usr/bin/env python3
"""证据覆盖矩阵：按「支系 × 部件 × 场合 × 年龄 × 变体 × 视角 × 景别 × 穿着状态」算密度。

用法：
  python system/tools/matrix.py            # 打印 P1 六支矩阵 + 各轴覆盖
  python system/tools/matrix.py --csv      # 另写 data/matrix-cells.csv / data/matrix-axes.csv
  python system/tools/matrix.py --branch dali-zhoucheng
不判对错，只数格子。判「够不够」仍由 qc/ 的闸门记录负责。
"""
import sys, csv, yaml, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parents[2]
P1 = ["heqing-dianbei", "heqing-diannan", "dali-zhoucheng", "eryuan-fengyu",
      "jianchuan-sanhe", "yunlong-heibupa"]
PARTS = ["head", "hair", "shirt", "under-layer", "vest", "outer-robe", "apron",
         "sash", "ribbon", "trousers", "legwear", "shoes", "silver", "carried",
         "ritual", "textile", "bag", "shawl", "scarf", "cape"]
OCCASIONS = ["daily", "labor", "festival", "wedding", "funeral", "ritual", "stage"]
AGES = ["child", "girl", "young", "middle", "elder"]
VARIANTS = ["daily", "girl", "bride", "festival", "elder"]
ANGLES = ["正面", "斜侧", "侧面", "背面", "俯视", "斜前"]


def load_photos():
    out = []
    for f in sorted((ROOT / "01-evidence/photos").glob("E-P*.yaml")):
        d = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        if d.get("id"):
            out.append(d)
    return out


def norm_angle(a):
    a = a or "未标"
    for k in ("背面", "侧面", "正面", "俯视"):
        if k in a:
            return k
    if "斜" in a:
        return "斜侧"
    return "未标"


def main():
    args = sys.argv[1:]
    photos = load_photos()
    only = None
    if "--branch" in args:
        only = args[args.index("--branch") + 1]

    branches = collections.OrderedDict()
    for b in P1:
        branches[b] = {p: [] for p in PARTS}
    for ph in photos:
        b = ph.get("branch")
        if only and b != only:
            continue
        if b not in branches:
            continue
        for p in (ph.get("parts") or ["?"]):
            branches[b].setdefault(p, []).append(ph)

    # 1) 部件矩阵
    print("\n## 矩阵 · 支系 × 部件（格内为照片张数）\n")
    cols = [p for p in PARTS if any(branches[b].get(p) for b in branches)]
    print("| 支系 | " + " | ".join(cols) + " | 合计 |")
    print("|" + "---|" * (len(cols) + 2))
    for b, row in branches.items():
        cells = [str(len(row.get(p, []))) if row.get(p) else "·" for p in cols]
        print(f"| {b} | " + " | ".join(cells) + f" | {sum(len(v) for v in row.values())} |")

    # 2) 各轴覆盖
    def cover(key, values, norm=lambda x: x):
        cov = collections.OrderedDict()
        for v in values:
            hit = [ph for ph in photos if (only is None or ph.get("branch") == only)
                   and (norm(ph.get(key)) == v or (isinstance(ph.get(key), list) and v in ph.get(key)))]
            cov[v] = len(hit)
        return cov

    axes = collections.OrderedDict()
    axes["场合 occasion"] = cover("occasion", OCCASIONS)
    axes["年龄 age_group"] = cover("age_group", AGES)
    axes["变体 variants"] = cover("variants", VARIANTS)
    axes["视角 angle"] = cover("angle", ANGLES, norm_angle)
    axes["景别 distance"] = cover("distance", ["close", "medium", "half", "full"])
    axes["穿着状态 wear_state"] = cover("wear_state", ["worn", "object", "flat"])
    axes["性别 gender"] = {g: sum(1 for ph in photos
                                 if (only is None or ph.get("branch") == only) and ph.get("gender") == g)
                            for g in ("women", "men", "mixed")}
    axes["穿着状态 wear_state"] = cover("wear_state", ["worn", "object", "flat"])

    print("\n## 各轴分布（张数，一张可落多格）\n")
    for name, cov in axes.items():
        empt = [k for k, v in cov.items() if v == 0]
        print(f"- **{name}**：" + "，".join(f"{k}={v}" for k, v in cov.items()) +
              (f"　← 空：{'/'.join(map(str, empt))}" if empt else ""))

    if "--csv" in args:
        out = ROOT / "data/matrix-cells.csv"
        with out.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["branch", "part", "photos", "occasions", "ages", "angles", "wear_states"])
            for b, row in branches.items():
                for p, xs in row.items():
                    if not xs:
                        continue
                    w.writerow([b, p, len(xs),
                                ";".join(sorted({x.get("occasion") for x in xs if x.get("occasion")})),
                                ";".join(sorted({x.get("age_group") for x in xs if x.get("age_group")})),
                                ";".join(sorted({norm_angle(x.get("angle")) for x in xs})),
                                ";".join(sorted({x.get("wear_state") for x in xs if x.get("wear_state")}))])
        out2 = ROOT / "data/matrix-axes.csv"
        with out2.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["axis", "value", "photos"])
            for name, cov in axes.items():
                for k, v in cov.items():
                    w.writerow([name, k, v])
        print(f"\n写出 {out.relative_to(ROOT)} / {out2.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
