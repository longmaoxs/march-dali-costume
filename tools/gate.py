#!/usr/bin/env python3
"""绘制闸门：检查证据包是否够格动笔（standards/04-review.md G1）。"""
import sys, os, glob, yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pack_dir = sys.argv[1] if len(sys.argv) > 1 else None
if not pack_dir:
    sys.exit("用法: gate.py evidence/packs/<name>")
pack_dir = pack_dir if os.path.isabs(pack_dir) else os.path.join(ROOT, pack_dir)
pack = yaml.safe_load(open(os.path.join(pack_dir, "pack.yaml"), encoding="utf-8"))
print(f"[G1] pack {pack['pack']}")

# 证据数量与来源独立性
items = pack.get("evidence", [])
srcs, grades = set(), []
for it in items:
    for base in ("evidence/literature", "evidence/photos", "evidence/objects"):
        p = os.path.join(ROOT, base, it["id"] + ".yaml")
        if os.path.exists(p):
            d = yaml.safe_load(open(p, encoding="utf-8"))
            srcs.add(d.get("source"))
            grades.append(d.get("grade") or d.get("type"))
            break
    else:
        print(f"ERROR 证据 {it['id']} 文件不存在")
        sys.exit(1)

ok = True
if len(srcs) < 2:
    print(f"FAIL  独立来源仅 {len(srcs)} 份（要求 ≥2）")
    ok = False
if "A" not in grades:
    print("WARN  无 A 级证据，形制断言需降级标注")
if not os.path.exists(os.path.join(pack_dir, "claim-sheet.md")):
    print("FAIL  缺 claim-sheet.md（G2 未过）")
    ok = False
if not pack.get("verdict", {}).get("drawable"):
    print("FAIL  verdict.drawable = false")
    ok = False
print("[G1] " + ("PASS" if ok else "BLOCKED"))
sys.exit(0 if ok else 1)
