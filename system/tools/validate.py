#!/usr/bin/env python3
"""库内一致性校验：ID 唯一、必填字段、交叉引用。


用法： .venv-atlas/bin/python system/tools/validate.py
退出码 0 = 全通过；1 = 有 error。
"""
import sys, glob, os, json, re
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
errs, warns = [], []


def load_all(pattern):
    out = {}
    for p in glob.glob(os.path.join(ROOT, pattern), recursive=True):
        with open(p, encoding="utf-8") as f:
            try:
                d = yaml.safe_load(f)
            except Exception as e:
                errs.append(f"{p}: YAML 解析失败 {e}")
                continue
        if isinstance(d, dict) and "id" in d:
            out.setdefault(d["id"], []).append(p)
    return out


def uniq(name, idx):
    for k, paths in idx.items():
        if len(paths) > 1:
            errs.append(f"{name}: 重复 ID {k} -> {paths}")


sources = load_all("02-form/sources/*.yaml")
evidence = load_all("01-evidence/literature/*.yaml") | load_all("01-evidence/photos/*.yaml")
branches = load_all("02-form/branches/*.yaml")
comps = load_all("02-form/components/**/*.yaml")
outfits = load_all("02-form/outfits/**/*.yaml")
subjects = load_all("02-form/subjects/*.yaml")
bases = load_all("02-form/bases/*.yaml")
styles = load_all("02-form/styles/*.yaml")

for n, i in [("source", sources), ("evidence", evidence), ("branch", branches),
             ("component", comps), ("outfit", outfits), ("subject", subjects),
             ("base", bases), ("style", styles)]:
    uniq(n, i)

REQ = {
    "source": ["kind", "title", "grade"],
    "branch": ["level", "names", "place", "status"],
    "component": ["type", "branch", "name", "gender", "claims"],
    "outfit": ["branch", "gender", "occasion", "lifecycle", "layers"],
    "subject": ["depicts", "evidence_pack", "status"],
    "base": ["subject", "style", "master", "status"],
    "style": ["name", "medium", "popular_era"],
}
for kind, keys in REQ.items():
    idx = {"source": sources, "branch": branches, "component": comps, "outfit": outfits,
           "subject": subjects, "base": bases, "style": styles}[kind]
    for p in glob.glob(os.path.join(ROOT, f"02-form/{kind}s/**/*.yaml"), recursive=True) + \
             (glob.glob(os.path.join(ROOT, f"02-form/{kind}s/*.yaml")) if kind != "component" else []):
        with open(p, encoding="utf-8") as f:
            d = yaml.safe_load(f) or {}
        for k in keys:
            if k not in d:
                warns.append(f"{os.path.relpath(p, ROOT)}: 缺字段 {k}")

# 实拍登记：新九字段（缺则警告，缺 branch/parts 记 error）
for f in glob.glob(os.path.join(ROOT, "01-evidence/photos/E-P*.yaml")):
    d = yaml.safe_load(open(f, encoding="utf-8")) or {}
    for k in ("branch", "parts"):
        if not d.get(k):
            errs.append(f"{os.path.relpath(f, ROOT)}: 缺 {k}（实拍必须标明支系与可见部件）")
    for k in ("variants", "distance", "wear_state"):
        if k not in d:
            warns.append(f"{os.path.relpath(f, ROOT)}: 缺字段 {k}")
    if d.get("wear_state") == "worn":
        for k in ("occasion", "age_group"):
            if not d.get(k):
                warns.append(f"{os.path.relpath(f, ROOT)}: 穿着照缺 {k}")
    if d.get("storage") == "local" and not d.get("width_px"):
        warns.append(f"{os.path.relpath(f, ROOT)}: 缺 width_px（本地原图必须可判分辨率）")
    # 许可：出书线要机器可判，不能只写自由文本
    if d.get("license_class") not in ("redistributable", "internal-only"):
        warns.append(f"{os.path.relpath(f, ROOT)}: license_class 必须是 redistributable / internal-only")
    if d.get("photo_type") not in ("field", "museum", "archive", "web", "derived"):
        warns.append(f"{os.path.relpath(f, ROOT)}: photo_type 必须是 field/museum/archive/web/derived")
    if d.get("photo_type") in ("museum", "archive", "web") and not d.get("url"):
        errs.append(f"{os.path.relpath(f, ROOT)}: 非田野来源必须写 url（可回溯到原文件页）")

# 证据包实拍引用：只允许字符串 ID 或含 id 的 mapping，且必须能落到登记文件。
for pack_file in glob.glob(os.path.join(ROOT, "01-evidence/packs/*/pack.yaml")):
    d = yaml.safe_load(open(pack_file, encoding="utf-8")) or {}
    for field in ("photos", "photo_refs"):
        if field not in d:
            continue
        refs = d.get(field)
        rel_pack = os.path.relpath(pack_file, ROOT)
        if not isinstance(refs, list):
            errs.append(f"{rel_pack}: {field} 必须是列表")
            continue
        seen = set()
        for index, ref in enumerate(refs):
            if isinstance(ref, str):
                photo_id = ref
            elif isinstance(ref, dict):
                photo_id = ref.get("id")
            else:
                photo_id = None
            if not isinstance(photo_id, str) or not re.fullmatch(r"E-P\d{3,}", photo_id):
                errs.append(f"{rel_pack}: {field}[{index}] id 非法（应形如 E-P001）")
                continue
            if photo_id in seen:
                errs.append(f"{rel_pack}: {field} 重复引用 {photo_id}")
            seen.add(photo_id)
            if not os.path.exists(os.path.join(ROOT, "01-evidence/photos", f"{photo_id}.yaml")):
                errs.append(f"{rel_pack}: {field}[{index}] 引用的 {photo_id} 未登记")

# 交叉引用
for cid, paths in comps.items():
    d = yaml.safe_load(open(paths[0], encoding="utf-8"))
    if d.get("branch") not in branches:
        errs.append(f"{paths[0]}: branch {d.get('branch')} 不存在")
    for i, cl in enumerate(d.get("claims", [])):
        if cl.get("src") not in evidence and cl.get("src") not in sources:
            errs.append(f"{paths[0]}: claims[{i}].src={cl.get('src')} 未登记")
        if cl.get("conf") not in ("recorded", "inferred", "unrecorded"):
            errs.append(f"{paths[0]}: claims[{i}].conf 非法")

for oid, paths in outfits.items():
    d = yaml.safe_load(open(paths[0], encoding="utf-8"))
    if d.get("branch") not in branches:
        errs.append(f"{paths[0]}: branch {d.get('branch')} 不存在")
    ns = [l["n"] for l in d.get("layers", [])]
    if ns != sorted(ns):
        errs.append(f"{paths[0]}: layers 层序 n 未按序")
    if len(set(ns)) != len(ns):
        errs.append(f"{paths[0]}: layers 层序 n 重复")

for sid, paths in subjects.items():
    d = yaml.safe_load(open(paths[0], encoding="utf-8"))
    if d["depicts"].get("branch") not in branches:
        errs.append(f"{paths[0]}: depicts.branch 不存在")
    if d["depicts"].get("outfit") not in outfits:
        errs.append(f"{paths[0]}: depicts.outfit 不存在")

for bid, paths in bases.items():
    d = yaml.safe_load(open(paths[0], encoding="utf-8"))
    if d.get("subject") not in subjects:
        errs.append(f"{paths[0]}: subject 不存在")
    if d.get("style") not in styles:
        errs.append(f"{paths[0]}: style 不存在")
    if d["master"].get("size") != "2160x2880":
        errs.append(f"{paths[0]}: master.size 必须 2160x2880")

# ---------- README 图片引用 ----------
readme = os.path.join(ROOT, "README.md")
if os.path.exists(readme):
    txt = open(readme, encoding="utf-8").read()
    for m in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", txt):
        if m.startswith("http"): continue
        if not os.path.exists(os.path.join(ROOT, m)):
            errs.append(f"README.md: 图片不存在 -> {m}")

# ---------- figures & assets ----------
figs = {}
for p in glob.glob(os.path.join(ROOT, "04-package/registry/*.yaml")):
    d = yaml.safe_load(open(p, encoding="utf-8")) or {}
    figs[d.get("id")] = (p, d)
for fid, (p, d) in figs.items():
    rel = os.path.relpath(p, ROOT)
    for k in ("kind", "ai_assisted", "license", "alt_zh", "alt_en"):
        if k not in d:
            errs.append(f"{rel}: 缺字段 {k}")
    if d.get("base") and d.get("legacy_asset"):
        errs.append(f"{rel}: base 与 legacy_asset 只能取一")
    for key in ("legacy_asset",):
        if d.get(key) and not os.path.exists(os.path.join(ROOT, d[key])):
            errs.append(f"{rel}: {key} 文件不存在 -> {d[key]}")
    if d.get("subject") and d["subject"] not in subjects:
        errs.append(f"{rel}: subject {d['subject']} 不存在")
    if d.get("status") == "legacy" and not d.get("needs_rebase"):
        warns.append(f"{rel}: legacy 图未标 needs_rebase")

# 所有 data 中出现的 assets/ 路径必须存在
import re
for p in glob.glob(os.path.join(ROOT, "data/**/*.yaml"), recursive=True):
    txt = open(p, encoding="utf-8").read()
    for m in re.findall(r"assets/[A-Za-z0-9_./\-]+\.(?:png|jpg|svg|json)", txt):
        if not os.path.exists(os.path.join(ROOT, m)):
            warns.append(f"{os.path.relpath(p, ROOT)}: 引用素材不存在 -> {m}")

print(f"figures={len(figs)}")

print(f"checked: sources={len(sources)} evidence={len(evidence)} branches={len(branches)} "
      f"components={len(comps)} outfits={len(outfits)} subjects={len(subjects)} bases={len(bases)}")
for w in warns:
    print("WARN ", w)
for e in errs:
    print("ERROR", e)
sys.exit(1 if errs else 0)
