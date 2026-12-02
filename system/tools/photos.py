#!/usr/bin/env python3
"""实拍证据：生成索引（按部件 / 按变体）、查重、报缺格。

用法：
    python system/tools/photos.py            # 重生成索引 + 打印缺格
    python system/tools/photos.py --gaps     # 只打印缺格

产物（都写在 01-evidence/photos/ 下，不许手改）：
    _index-by-part.yaml      parts → branch → [E-Pxxx]
    _index-by-variant.yaml   variants → branch → [E-Pxxx]
"""
import pathlib
import sys
from collections import defaultdict

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
PH = ROOT / "01-evidence/photos"
ANGLES = ["正面", "侧面", "背面", "斜侧"]
ONLY_GAPS = "--gaps" in sys.argv


def norm_angle(a):
    a = a or ""
    if "斜" in a or "3/4" in a or "四分之三" in a:
        return "斜侧"
    if "背" in a: return "背面"
    if "正" in a: return "正面"
    if "侧" in a: return "侧面"
    return a or "未知"


recs = []
for f in sorted(PH.glob("E-P*.yaml")):
    d = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
    d["_file"] = f.name
    d["_angle"] = norm_angle(d.get("angle"))
    recs.append(d)

# ---------- 索引 ----------
by_part, by_variant = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list))
for d in recs:
    b = d.get("branch") or "未登记"
    for p in (d.get("parts") or ["未登记"]):
        by_part[p][b].append(d["id"])
    vs = d.get("variants") or ["_shared"]
    for v in vs:
        by_variant[v][b].append(d["id"])

if not ONLY_GAPS:
    (PH / "_index-by-part.yaml").write_text(
        yaml.safe_dump({"generated_by": "system/tools/photos.py",
                        "note": "按部件槽位聚合；_shared = 该支系全部变体通用",
                        "by_part": {k: dict(v) for k, v in sorted(by_part.items())}},
                       allow_unicode=True, sort_keys=False), encoding="utf-8")
    (PH / "_index-by-variant.yaml").write_text(
        yaml.safe_dump({"generated_by": "system/tools/photos.py",
                        "note": "变体 → 支系 → 证据；_shared 为跨变体通用证据",
                        "by_variant": {k: dict(v) for k, v in sorted(by_variant.items())}},
                       allow_unicode=True, sort_keys=False), encoding="utf-8")

# ---------- 查重（同图裁切不得冒充独立角度） ----------
def hamming(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1") if a and b else 99


dups = []
for i, a in enumerate(recs):
    for b in recs[i + 1:]:
        if a.get("phash") and b.get("phash") and hamming(a["phash"], b["phash"]) <= 6:
            dups.append(f"{a['id']} ≈ {b['id']}（phash 距离 {hamming(a['phash'], b['phash'])}）")

# ---------- 缺格 ----------
branches = [p.stem for p in (ROOT / "02-form/branches").glob("*.yaml") if not p.stem.startswith("_")]
comps = defaultdict(set)
for cdir in (ROOT / "02-form/components").iterdir():
    if cdir.is_dir():
        for f in cdir.glob("*.yaml"):
            comps[f.stem.split("-", 1)[-1]].add(cdir.name)

print(f"登记 {len(recs)} 条，覆盖 {len(set(d.get('branch') for d in recs))} 个支系")
if dups:
    print("\n疑似同图（应合并为一张，或标注为裁切）：")
    for d in dups:
        print("  -", d)

print("\n证据缺格（只列有实拍或已有构件的支系）：")
for b in branches:
    if b not in comps and not any(d.get("branch") == b for d in recs):
        continue
    own = [d for d in recs if d.get("branch") == b]
    if not own:
        print(f"  {b}: 无任何登记实拍 → G1.5 BLOCKED")
        continue
    ang = {d["_angle"] for d in own if not (d.get("note") and "裁切" in d["note"])}
    miss_a = [x for x in ANGLES if x not in ang]
    parts = {p for d in own for p in (d.get("parts") or [])}
    miss_p = [p for p in sorted(comps.get(b, set())) if p not in parts]
    states = {d.get("wear_state") for d in own}
    occ = {d.get("occasion") for d in own if d.get("occasion")}
    ages = {d.get("age_group") for d in own if d.get("age_group")}
    notes = []
    if miss_a: notes.append("缺角度 " + "/".join(miss_a))
    if miss_p: notes.append("部件无照 " + "/".join(miss_p))
    if "flat" not in states and "inside_out" not in states: notes.append("缺未穿戴平铺/翻里")
    if len(occ) < 2: notes.append(f"场合仅 {len(occ)} 类")
    if len(ages) < 2: notes.append("人群仅 1 类")
    print(f"  {b}: {len(own)} 张；" + ("；".join(notes) if notes else "结构组已齐"))
