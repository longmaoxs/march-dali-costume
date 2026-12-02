#!/usr/bin/env python3
"""绘制闸门：G1（证据装箱）+ G1.5（实拍闸）+ G1.6（比例闸）

阈值全部来自 qc/rules/G1.yaml / G1.5.yaml / G1.6.yaml，脚本不写数字。
每次运行都会落盘一份记录到 qc/runs/<pack>/<时间戳>.json。

规范依据：00-standards/04-review.md、12-photo-first.md、13-proportion-sheet.md
"""
import sys, os, pathlib
import yaml
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
TIER_B = "--tier-b" in sys.argv
pack_dir = ARGS[0] if ARGS else None
if not pack_dir:
    sys.exit("用法: gate.py 01-evidence/packs/<name>")
pack_dir = pack_dir if os.path.isabs(pack_dir) else os.path.join(ROOT, pack_dir)
pack = yaml.safe_load(open(os.path.join(pack_dir, "pack.yaml"), encoding="utf-8"))
pack_name = os.path.basename(pack_dir)
results = []
fails_all = []


def finish(rule_id):
    status = "PASS" if not any(f for f in FAILS) else "BLOCKED"
    results.append({"rule": rule_id, "status": status, "fails": list(FAILS)})
    if status == "BLOCKED":
        fails_all.extend(FAILS)
    return status


# ---- G1：证据数量与来源独立性 ----
p = rules.params("G1")
print(f"[G1] pack {pack['pack']}  （阈值 qc/rules/G1.yaml）")
FAILS = []
items = pack.get("evidence", [])
srcs, grades = set(), []
for it in items:
    for base in p.get("source_dirs", ["01-evidence/literature", "01-evidence/photos", "01-evidence/objects"]):
        fp = os.path.join(ROOT, base, it["id"] + ".yaml")
        if os.path.exists(fp):
            d = yaml.safe_load(open(fp, encoding="utf-8"))
            srcs.add(d.get("source"))
            grades.append(d.get("grade") or d.get("type"))
            break
    else:
        print(f"ERROR 证据 {it['id']} 文件不存在")
        rules.record("packs", pack_name, [{"rule": "G1", "status": "BLOCKED",
                                            "fails": [f"证据 {it['id']} 文件不存在"]}],
                         inputs=[os.path.join(pack_dir, "pack.yaml")])
        sys.exit(1)

if len(srcs) < p["min_independent_sources"]:
    FAILS.append(f"独立来源仅 {len(srcs)} 份（要求 ≥{p['min_independent_sources']}）")
if p.get("require_grade_a") and "A" not in grades:
    FAILS.append("无 A 级证据（本规则要求至少 1 条 A 级）")
elif "A" not in grades:
    print("WARN  无 A 级证据，形制断言需降级标注")
if p.get("require_claim_sheet") and not os.path.exists(os.path.join(pack_dir, "claim-sheet.md")):
    FAILS.append("缺 claim-sheet.md（G2 未过）")
if p.get("require_drawable") and not (pack.get("verdict") or {}).get("drawable"):
    FAILS.append("verdict.drawable = false")
for f_ in FAILS:
    print(f"FAIL  {f_}")
print("[G1] " + (finish("G1")))

# ---- G1.5：实拍闸 ----
p = rules.params("G1.5")
print(f"[G1.5] 实拍闸 pack {pack['pack']}  （阈值 qc/rules/G1.5.yaml）")
FAILS = []
photos = pack.get("photos") or []
if len(photos) < p["min_photos"]:
    FAILS.append(f"实拍 {len(photos)} 张，要求 ≥{p['min_photos']}（不得为同张裁切）")

angles, near_ok, ab_ok = set(), False, False
for ph in photos:
    pid = ph.get("id")
    path = os.path.join(ROOT, "01-evidence/photos", f"{pid}.yaml")
    if not os.path.exists(path):
        FAILS.append(f"{pid} 登记了但 01-evidence/photos/{pid}.yaml 不存在")
        continue
    d = yaml.safe_load(open(path, encoding="utf-8"))
    a = ph.get("angle") or d.get("angle")
    if not a:
        FAILS.append(f"{pid} 缺 angle（正/侧/背/俯）")
    else:
        angles.add(a)
    if p.get("require_url") and not d.get("url"):
        FAILS.append(f"{pid} 缺 url，无法核对")
    if not p.get("allow_staged", False) and d.get("staged"):
        FAILS.append(f"{pid} 为摆拍/演出照，不能单独定形制")
    if ph.get("near") or d.get("near"):
        near_ok = True
    if (d.get("grade") or "") in p.get("allowed_grades", []):
        ab_ok = True


def _norm_angle(a):
    a = a or ""
    return "背面" if "背" in a else ("正面" if "正" in a else ("侧面" if "侧" in a else a))


angles = {_norm_angle(a) for a in angles}
missing = [x for x in p.get("required_angles", []) if x not in angles]
if missing:
    FAILS.append(f"缺角度 {'/'.join(missing)}（要求{'/'.join(p.get('required_angles', []))}三面齐全，见 00-standards/12、16）")
if len(photos) >= p["min_photos"] and p.get("require_near") and not near_ok:
    FAILS.append("无近景照（关键饰件/后部结构须 ≥1 张近景）")
if photos and p.get("allowed_grades") and not ab_ok:
    FAILS.append(f"无 {'/'.join(p['allowed_grades'])} 级实拍（低级别照不得开画）")
if not photos:
    FAILS.append("photos 清单为空：文字描述不能替代实拍")

for f_ in FAILS:
    print(f"FAIL  {f_}")
if finish("G1.5") == "BLOCKED":
    print("[G1.5] BLOCKED  无实拍不得开画（00-standards/12-photo-first.md）")
    out = rules.record("packs", pack_name, results, inputs=[os.path.join(pack_dir, "pack.yaml")])
    print(f"记录已落盘：{os.path.relpath(out, ROOT)}")
    sys.exit(1)
print("[G1.5] PASS")

# ---- G1.6：比例闸 ----
p = rules.params("G1.6")
pid = pack.get("proportions")
print(f"[G1.6] 比例闸 sheet={pid or '空'}  （阈值 qc/rules/G1.6.yaml）")
FAILS = []
if not pid:
    FAILS.append("pack 未挂 proportions（无比例测绘不得动笔）")
else:
    path = os.path.join(ROOT, "02-form/proportions", f"{pid}.yaml")
    if not os.path.exists(path):
        FAILS.append(f"proportions/{pid}.yaml 不存在")
    else:
        d = yaml.safe_load(open(path, encoding="utf-8"))
        if p.get("require_unit") and not (d.get("unit") or {}).get("name"):
            FAILS.append("缺 unit 基准单位（H=头宽）")
        ms = d.get("measures") or []
        if len(ms) < p["min_measures"]:
            FAILS.append(f"measure 仅 {len(ms)} 条（要求 ≥{p['min_measures']}）")
        views = {(s.get("view") or "") for s in (d.get("sources") or [])}
        if len(views) < p["min_source_views"]:
            FAILS.append(f"测绘仅用 {len(views)} 个角度（要求 ≥{p['min_source_views']}）")
        dp = d.get("drawing_params") or {}
        for k in p.get("required_drawing_params", []):
            if dp.get(k) in (None, ""):
                FAILS.append(f"drawing_params 缺 {k}（画法输入必须可核）")
        if p.get("allowed_status") and d.get("status") not in p["allowed_status"]:
            FAILS.append(f"status={d.get('status')}（须 {'/'.join(p['allowed_status'])}）")

for f_ in FAILS:
    print(f"FAIL  {f_}")
if finish("G1.6") == "BLOCKED":
    print("[G1.6] BLOCKED  比例未测绘不得开画（00-standards/13-proportion-sheet.md）")
    out = rules.record("packs", pack_name, results, inputs=[os.path.join(pack_dir, "pack.yaml")])
    print(f"记录已落盘：{os.path.relpath(out, ROOT)}")
    sys.exit(1)
print("[G1.6] PASS")

# ---- G1.5b：出书线（证据矩阵） ----
if TIER_B:
    p = rules.params("G1.5b")
    print(f"[G1.5b] 出书线  （阈值 qc/rules/G1.5b.yaml）")
    FAILS = []
    branches = [f.stem for f in (pathlib.Path(ROOT) / "02-form/branches").glob("*.yaml") if not f.stem.startswith("_")]
    branch = pack.get("branch") or next((b for b in branches if pack_name.endswith(b)), None)
    if not branch:
        FAILS.append("无法从 pack 判定支系：请在 pack.yaml 写 branch: <支系 id>")
    else:
        def norm(a):
            a = a or ""
            if "斜" in a or "3/4" in a or "四分之三" in a: return "斜侧"
            if "背" in a: return "背面"
            if "正" in a: return "正面"
            if "侧" in a: return "侧面"
            return a or "未知"

        own = []
        for f in (pathlib.Path(ROOT) / "01-evidence/photos").glob("E-P*.yaml"):
            d = yaml.safe_load(open(f, encoding="utf-8"))
            if d.get("branch") == branch:
                d["_angle"] = norm(d.get("angle"))
                own.append(d)
        cropped = [d for d in own if p.get("exclude_cropped") and "裁切" in (d.get("note") or "")]
        clean = [d for d in own if d not in cropped]
        if len(own) < p["min_total"]:
            FAILS.append(f"实拍 {len(own)} 张，出书线要求 ≥{p['min_total']}")
        angles = {d["_angle"] for d in clean}
        miss = [x for x in p["required_angles"] if x not in angles]
        if miss:
            FAILS.append(f"缺角度 {'/'.join(miss)}（裁切件不计）")
        close = sum(1 for d in own if d.get("distance") in ("close", "macro"))
        if close < p["min_close"]:
            FAILS.append(f"局部/微距仅 {close} 张，要求 ≥{p['min_close']}")
        unworn = sum(1 for d in own if d.get("wear_state") in ("flat", "inside_out"))
        if unworn < p["min_unworn"]:
            FAILS.append(f"未穿戴平铺/翻里仅 {unworn} 张，要求 ≥{p['min_unworn']}")
        occ = {d.get("occasion") for d in own if d.get("occasion")}
        if len(occ) < p["min_occasions"]:
            FAILS.append(f"场合仅 {len(occ)} 类（{'/'.join(sorted(occ)) or '无'}），要求 ≥{p['min_occasions']}")
        ages = {d.get("age_group") for d in own if d.get("age_group")}
        if len(ages) < p["min_age_groups"]:
            FAILS.append(f"人群仅 {len(ages)} 类（{'/'.join(sorted(ages)) or '无'}），要求 ≥{p['min_age_groups']}")
        comps = {c.name for c in (pathlib.Path(ROOT) / "02-form/components").iterdir() if c.is_dir()
                 and any(f.stem.endswith("-" + branch) for f in c.glob("*.yaml"))}
        parts = {x for d in own for x in (d.get("parts") or [])}
        ratio = (len(comps & parts) / len(comps)) if comps else 1.0
        if comps and ratio < p["min_part_coverage"]:
            FAILS.append(f"部件实拍覆盖 {len(comps & parts)}/{len(comps)}（{ratio:.0%}），要求 ≥{p['min_part_coverage']:.0%}")
        redist = sum(1 for d in own if d.get("license_class") == "redistributable")
        if redist < p.get("min_redistributable", 0):
            FAILS.append(f"可分发（版权干净、能进书）仅 {redist} 张，要求 ≥{p['min_redistributable']}")
        field = sum(1 for d in own if d.get("photo_type") == "field")
        if field < p.get("min_field", 0):
            FAILS.append(f"田野实拍仅 {field} 张，要求 ≥{p['min_field']}（网上转引不能替代三面同人实拍）")
    for f_ in FAILS:
        print(f"FAIL  {f_}")
    if finish("G1.5b") == "BLOCKED":
        print("[G1.5b] BLOCKED  只够发小红书，不进书稿（docs/PLAN-evidence-expansion.md）")
        out = rules.record("packs", pack_name, results, inputs=[os.path.join(pack_dir, "pack.yaml")])
        print(f"记录已落盘：{os.path.relpath(out, ROOT)}")
        sys.exit(1)
    print("[G1.5b] PASS")

out = rules.record("packs", pack_name, results, inputs=[os.path.join(pack_dir, "pack.yaml")])
print(f"记录已落盘：{os.path.relpath(out, ROOT)}")
sys.exit(0)
