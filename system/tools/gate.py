#!/usr/bin/env python3
"""绘制闸门：G1（证据装箱）+ G1.5（实拍闸）

规范依据：00-standards/04-review.md、00-standards/12-photo-first.md
G1.5 是硬闸：同一支系、同一档次的多角度实拍不齐，一律 BLOCKED，禁止动笔。
"""
import sys, os, yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
pack_dir = sys.argv[1] if len(sys.argv) > 1 else None
if not pack_dir:
    sys.exit("用法: gate.py 01-evidence/packs/<name>")
pack_dir = pack_dir if os.path.isabs(pack_dir) else os.path.join(ROOT, pack_dir)
pack = yaml.safe_load(open(os.path.join(pack_dir, "pack.yaml"), encoding="utf-8"))
print(f"[G1] pack {pack['pack']}")

ok = True

# ---- G1：证据数量与来源独立性 ----
items = pack.get("evidence", [])
srcs, grades = set(), []
for it in items:
    for base in ("01-evidence/literature", "01-evidence/photos", "01-evidence/objects"):
        p = os.path.join(ROOT, base, it["id"] + ".yaml")
        if os.path.exists(p):
            d = yaml.safe_load(open(p, encoding="utf-8"))
            srcs.add(d.get("source"))
            grades.append(d.get("grade") or d.get("type"))
            break
    else:
        print(f"ERROR 证据 {it['id']} 文件不存在")
        sys.exit(1)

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

# ---- G1.5：实拍闸（12-photo-first） ----
print(f"[G1.5] 实拍闸 pack {pack['pack']}")
photos = pack.get("photos") or []
problems = []
if len(photos) < 3:
    problems.append(f"实拍 {len(photos)} 张，要求 ≥3（不得为同张裁切）")

angles, near_ok, ab_ok = set(), False, False
for ph in photos:
    pid = ph.get("id")
    path = os.path.join(ROOT, "01-evidence/photos", f"{pid}.yaml")
    if not os.path.exists(path):
        problems.append(f"{pid} 登记了但 01-evidence/photos/{pid}.yaml 不存在")
        continue
    d = yaml.safe_load(open(path, encoding="utf-8"))
    a = ph.get("angle") or d.get("angle")
    if not a:
        problems.append(f"{pid} 缺 angle（正/侧/背/俯）")
    else:
        angles.add(a)
    if not d.get("url"):
        problems.append(f"{pid} 缺 url，无法核对")
    if d.get("staged"):
        problems.append(f"{pid} 为摆拍/演出照，不能单独定形制")
    if ph.get("near") or d.get("near"):
        near_ok = True
    if (d.get("grade") or "") in ("A", "B"):
        ab_ok = True

def _norm_angle(a):
    a = a or ""
    return "背面" if "背" in a else ("正面" if "正" in a else ("侧面" if "侧" in a else a))
angles = {_norm_angle(a) for a in angles}
missing = [x for x in ("正面", "侧面", "背面") if x not in angles]
if missing:
    problems.append(f"缺角度 {'/'.join(missing)}（要求正面/侧面/背面三面齐全，见 00-standards/12、16）")
if len(photos) >= 3 and not near_ok:
    problems.append("无近景照（关键饰件/后部结构须 ≥1 张近景）")
if photos and not ab_ok:
    problems.append("无 A/B 级实拍（全为 C 级不得开画）")
if not photos:
    problems.append("photos 清单为空：文字描述不能替代实拍")

if problems:
    for pr in problems:
        print(f"FAIL  {pr}")
    print("[G1.5] BLOCKED  无实拍不得开画（00-standards/12-photo-first.md）")
    sys.exit(1)

print("[G1.5] PASS")

# ---- G1.6：比例闸（13-proportion-sheet） ----
pid = pack.get("proportions")
print(f"[G1.6] 比例闸 sheet={pid or '空'}")
p_problems = []
if not pid:
    p_problems.append("pack 未挂 proportions（无比例测绘不得动笔）")
else:
    path = os.path.join(ROOT, "02-form/proportions", f"{pid}.yaml")
    if not os.path.exists(path):
        p_problems.append(f"proportions/{pid}.yaml 不存在")
    else:
        d = yaml.safe_load(open(path, encoding="utf-8"))
        if not (d.get("unit") or {}).get("name"):
            p_problems.append("缺 unit 基准单位（H=头宽）")
        ms = d.get("measures") or []
        if len(ms) < 6:
            p_problems.append(f"measure 仅 {len(ms)} 条（要求 ≥6）")
        views = {(s.get("view") or "") for s in (d.get("sources") or [])}
        if len(views) < 2:
            p_problems.append(f"测绘仅用 {len(views)} 个角度（要求 ≥2）")
        dp = d.get("drawing_params") or {}
        for k in ("teeth_count", "pin_count"):
            if dp.get(k) in (None, ""):
                p_problems.append(f"drawing_params 缺 {k}（画法输入必须可核）")
        if d.get("status") not in ("measured", "verified"):
            p_problems.append(f"status={d.get('status')}（须 measured/verified）")

if p_problems:
    for pr in p_problems:
        print(f"FAIL  {pr}")
    print("[G1.6] BLOCKED  比例未测绘不得开画（00-standards/13-proportion-sheet.md）")
    sys.exit(1)

print("[G1.6] PASS")
sys.exit(0 if ok else 1)
