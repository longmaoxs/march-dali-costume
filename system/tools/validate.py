#!/usr/bin/env python3
"""库内一致性校验：ID 唯一、必填字段、交叉引用。


用法： .venv-atlas/bin/python system/tools/validate.py
退出码 0 = 全通过；2 = 输入或运行错误。
"""
import sys, glob, os, json, re
import yaml
import evidence_matrix

ROOT = os.path.abspath(os.environ.get(
    "ATLAS_ROOT",
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
))
errs, warns = [], []

# 套装目录内的辅助审计文件不是 outfit。它们没有 branch/occasion/layers 等
# 套装字段，不能被统一 schema 误判。
OUTFIT_AUX_FILENAMES = {"proportion-tasks.yaml", "drawing-contract.yaml"}


def load_all(pattern, exclude_names=()):
    out = {}
    for p in glob.glob(os.path.join(ROOT, pattern), recursive=True):
        if os.path.basename(p) in exclude_names:
            continue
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
outfits = load_all("02-form/outfits/**/*.yaml", exclude_names=OUTFIT_AUX_FILENAMES)
subjects = load_all("02-form/subjects/*.yaml")
bases = load_all("02-form/bases/*.yaml")
styles = load_all("02-form/styles/*.yaml")

for n, i in [("source", sources), ("evidence", evidence), ("branch", branches),
             ("component", comps), ("outfit", outfits), ("subject", subjects),
             ("base", bases), ("style", styles)]:
    uniq(n, i)


def load_record(index, item_id):
    with open(index[item_id][0], encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


source_records = {item_id: load_record(sources, item_id) for item_id in sources}
evidence_records = {item_id: load_record(evidence, item_id) for item_id in evidence}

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
    paths = glob.glob(os.path.join(ROOT, f"02-form/{kind}s/**/*.yaml"), recursive=True) + \
             (glob.glob(os.path.join(ROOT, f"02-form/{kind}s/*.yaml")) if kind != "component" else [])
    for p in paths:
        if kind == "outfit" and os.path.basename(p) in OUTFIT_AUX_FILENAMES:
            continue
        with open(p, encoding="utf-8") as f:
            d = yaml.safe_load(f) or {}
        for k in keys:
            if k not in d:
                errs.append(f"{os.path.relpath(p, ROOT)}: 缺必填字段 {k}")

# 来源登记必须与证据卡双向可解析。`source.evidence` 允许列同一论断的
# 旁证来源（例如媒体复核政府页），但证据卡的主 `source` 必须回挂其自身。
for item_id, data in sorted(source_records.items()):
    rel = os.path.relpath(sources[item_id][0], ROOT)
    refs = data.get("evidence", [])
    if not isinstance(refs, list):
        errs.append(f"{rel}: evidence 必须是列表")
        continue
    for ref in refs:
        if not isinstance(ref, str) or not ref.strip():
            errs.append(f"{rel}: evidence 只能包含非空证据 ID")
        elif ref not in evidence_records:
            errs.append(f"{rel}: evidence 引用的 {ref} 未登记")
        elif evidence_records[ref].get("source") != item_id:
            warns.append(f"{rel}: {ref} 是旁证，主来源为 {evidence_records[ref].get('source')}")
    if data.get("composite") and data.get("grade") == "A":
        errs.append(f"{rel}: composite=true 的来源不得标 A 级")
    if data.get("url") == "unresolved" and data.get("grade") == "A":
        errs.append(f"{rel}: url=unresolved 的来源不得标 A 级")

for item_id, data in sorted(evidence_records.items()):
    rel = os.path.relpath(evidence[item_id][0], ROOT)
    if data.get("type") == "literature":
        if not isinstance(data.get("locator"), str) or not data.get("locator").strip():
            errs.append(f"{rel}: 文献缺有效 locator")
        excerpt = data.get("excerpt")
        if not isinstance(excerpt, str) or not excerpt.strip():
            errs.append(f"{rel}: 文献缺有效 excerpt")
        elif not os.path.exists(os.path.join(ROOT, "01-evidence/literature", excerpt)):
            errs.append(f"{rel}: excerpt 文件不存在 -> {excerpt}")

    source_id = data.get("source")
    if not isinstance(source_id, str) or not source_id.strip():
        errs.append(f"{rel}: 缺有效 source")
        continue
    source = source_records.get(source_id)
    if source is None:
        errs.append(f"{rel}: source={source_id} 未登记")
        continue
    source_refs = source.get("evidence")
    if not isinstance(source_refs, list):
        errs.append(f"{os.path.relpath(sources[source_id][0], ROOT)}: evidence 必须是列表")
    elif item_id not in source_refs:
        errs.append(f"{rel}: 未回挂到来源卡 {source_id}.evidence")

# 实拍登记：schema、条件必填与 phash 重复都是输入错误，不能降级成 WARN。
photo_records, photo_errors = evidence_matrix.scan_photos(ROOT)
photo_errors.extend(evidence_matrix.duplicate_phash_diagnostics(photo_records))
for item in evidence_matrix.sort_diagnostics(photo_errors):
    errs.append(item["message"])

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
    source_refs = d.get("sources", [])
    if not isinstance(source_refs, list):
        errs.append(f"{paths[0]}: sources 必须是列表")
    else:
        for source_id in source_refs:
            if source_id not in sources:
                errs.append(f"{paths[0]}: sources 引用的 {source_id} 未登记")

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
sys.exit(2 if errs else 0)
