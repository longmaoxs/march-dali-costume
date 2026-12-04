#!/usr/bin/env python3
"""库内一致性校验：ID 唯一、必填字段、交叉引用。


用法： .venv-atlas/bin/python system/tools/validate.py
退出码 0 = 全通过；2 = 输入或运行错误。
"""
import sys, glob, os, json, re
import yaml
import evidence_matrix
import gate_checks

ROOT = os.path.abspath(os.environ.get(
    "ATLAS_ROOT",
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
))
errs, warns = [], []

# 套装目录内的辅助审计文件不是 outfit。它们没有 branch/occasion/layers 等
# 套装字段，不能被统一 schema 误判。
OUTFIT_AUX_FILENAMES = {"proportion-tasks.yaml", "drawing-contract.yaml"}
BRANCH_AUX_FILENAMES = {"_tree.yaml"}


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
branches = load_all("02-form/branches/*.yaml", exclude_names=BRANCH_AUX_FILENAMES)
comps = load_all("02-form/components/**/*.yaml")
outfits = load_all("02-form/outfits/**/*.yaml", exclude_names=OUTFIT_AUX_FILENAMES)
subjects = load_all("02-form/subjects/*.yaml")
bases = load_all("02-form/bases/*.yaml")
styles = load_all("02-form/styles/*.yaml")
origins = load_all("02-form/origins/*.yaml")
stories = load_all("02-form/stories/*.yaml")

for n, i in [("source", sources), ("evidence", evidence), ("branch", branches),
             ("component", comps), ("outfit", outfits), ("subject", subjects),
             ("base", bases), ("style", styles), ("origin", origins), ("story", stories)]:
    uniq(n, i)


def load_record(index, item_id):
    with open(index[item_id][0], encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


source_records = {item_id: load_record(sources, item_id) for item_id in sources}
evidence_records = {item_id: load_record(evidence, item_id) for item_id in evidence}
origin_records = {item_id: load_record(origins, item_id) for item_id in origins}
story_records = {item_id: load_record(stories, item_id) for item_id in stories}

REQ = {
    "source": ["kind", "title", "grade"],
    "branch": ["level", "names", "place", "status"],
    "component": ["type", "branch", "name", "gender", "claims"],
    "outfit": ["branch", "gender", "occasion", "lifecycle", "layers"],
    "subject": ["depicts", "evidence_pack", "status"],
    "base": ["subject", "style", "master", "status"],
    "style": ["name", "medium", "popular_era"],
    "origin": ["branch", "scope", "status", "claims", "actors", "transmission_paths",
               "sources", "evidence_ids", "open_questions"],
    "story": ["branch", "title", "story_type", "status", "variants", "evidence_ids",
              "historical_use", "supports_form", "limits", "open_questions"],
}
PATTERNS = {
    "source": "02-form/sources/**/*.yaml",
    "branch": "02-form/branches/**/*.yaml",
    "component": "02-form/components/**/*.yaml",
    "outfit": "02-form/outfits/**/*.yaml",
    "subject": "02-form/subjects/**/*.yaml",
    "base": "02-form/bases/**/*.yaml",
    "style": "02-form/styles/**/*.yaml",
    "origin": "02-form/origins/**/*.yaml",
    "story": "02-form/stories/**/*.yaml",
}
for kind, keys in REQ.items():
    paths = glob.glob(os.path.join(ROOT, PATTERNS[kind]), recursive=True)
    for p in paths:
        if kind == "outfit" and os.path.basename(p) in OUTFIT_AUX_FILENAMES:
            continue
        if kind == "branch" and os.path.basename(p) in BRANCH_AUX_FILENAMES:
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

# ---------- 历史渊源与故事：严格区分证据、口述与假设 ----------
ORIGIN_TYPES = {"documented", "attributed", "local_tradition", "hypothesis"}
CONFIDENCE = {"high", "medium", "low", "unresolved"}
STORY_USES = {"narrative_context", "origin_lead", "prohibited_as_history"}
MECHANISMS = {"direct_descent", "migration", "court_gift", "craft_diffusion",
              "local_adaptation", "media_reproduction", "modern_reconstruction",
              "ritual_continuity", "unknown", "other"}
ACTOR_TYPES = {"person", "community", "institution", "craft_group", "tradition_character"}
ACTOR_STATUSES = {"documented", "attributed", "legendary", "unresolved"}
origin_claims = {}


def check_evidence_refs(rel, field, refs):
    if not isinstance(refs, list) or not refs:
        errs.append(f"{rel}: {field} 必须是非空列表")
        return []
    out = []
    for ref in refs:
        if not isinstance(ref, str) or not ref.strip():
            errs.append(f"{rel}: {field} 只能包含非空证据 ID")
        elif ref not in evidence_records:
            errs.append(f"{rel}: {field} 引用的 {ref} 未登记")
        else:
            out.append(ref)
    return out


for item_id, data in sorted(origin_records.items()):
    rel = os.path.relpath(origins[item_id][0], ROOT)
    branch = data.get("branch")
    if branch not in branches:
        errs.append(f"{rel}: branch={branch} 不存在")
    if data.get("scope") not in {"whole_outfit", "component", "craft", "ritual"}:
        errs.append(f"{rel}: scope 非法")
    if data.get("status") not in {"verified", "partial", "unresolved"}:
        errs.append(f"{rel}: status 非法")
    record_evidence = set(check_evidence_refs(rel, "evidence_ids", data.get("evidence_ids")))
    source_refs = data.get("sources")
    if not isinstance(source_refs, list) or not source_refs:
        errs.append(f"{rel}: sources 必须是非空列表")
    else:
        for source_id in source_refs:
            if source_id not in sources:
                errs.append(f"{rel}: sources 引用的 {source_id} 未登记")

    actors = data.get("actors")
    actor_ids = set()
    if not isinstance(actors, list):
        errs.append(f"{rel}: actors 必须是列表")
        actors = []
    for index, actor in enumerate(actors):
        if not isinstance(actor, dict):
            errs.append(f"{rel}: actors[{index}] 必须是映射")
            continue
        actor_id = actor.get("id")
        if not isinstance(actor_id, str) or not re.fullmatch(r"A-[A-Z0-9-]+", actor_id):
            errs.append(f"{rel}: actors[{index}].id 非法")
        elif actor_id in actor_ids:
            errs.append(f"{rel}: actor ID 重复 {actor_id}")
        else:
            actor_ids.add(actor_id)
        for key in ("name", "actor_type", "status"):
            if not isinstance(actor.get(key), str) or not actor[key].strip():
                errs.append(f"{rel}: actors[{index}].{key} 不能为空")
        if actor.get("actor_type") not in ACTOR_TYPES:
            errs.append(f"{rel}: actors[{index}].actor_type 非法")
        if actor.get("status") not in ACTOR_STATUSES:
            errs.append(f"{rel}: actors[{index}].status 非法")
        actor_evidence = set(check_evidence_refs(
            f"{rel}: actors[{index}]", "evidence_ids", actor.get("evidence_ids")
        ))
        if actor_evidence - record_evidence:
            errs.append(f"{rel}: actors[{index}] 有证据未汇总到顶层 evidence_ids")
        if not isinstance(actor.get("limits"), str) or not actor["limits"].strip():
            errs.append(f"{rel}: actors[{index}].limits 不能为空")

    paths = data.get("transmission_paths")
    path_ids = set()
    if not isinstance(paths, list):
        errs.append(f"{rel}: transmission_paths 必须是列表")
        paths = []
    for index, path in enumerate(paths):
        if not isinstance(path, dict):
            errs.append(f"{rel}: transmission_paths[{index}] 必须是映射")
            continue
        path_id = path.get("id")
        if not isinstance(path_id, str) or not re.fullmatch(r"T-[A-Z0-9-]+", path_id):
            errs.append(f"{rel}: transmission_paths[{index}].id 非法")
        elif path_id in path_ids:
            errs.append(f"{rel}: transmission path ID 重复 {path_id}")
        else:
            path_ids.add(path_id)
        for key in ("from", "to", "mechanism"):
            if not isinstance(path.get(key), str) or not path[key].strip():
                errs.append(f"{rel}: transmission_paths[{index}].{key} 不能为空")
        if path.get("certainty") not in ORIGIN_TYPES:
            errs.append(f"{rel}: transmission_paths[{index}].certainty 非法")
        path_evidence = set(check_evidence_refs(
            f"{rel}: transmission_paths[{index}]", "evidence_ids", path.get("evidence_ids")
        ))
        if path_evidence - record_evidence:
            errs.append(f"{rel}: transmission_paths[{index}] 有证据未汇总到顶层 evidence_ids")
        if not isinstance(path.get("limits"), str) or not path["limits"].strip():
            errs.append(f"{rel}: transmission_paths[{index}].limits 不能为空")

    claims = data.get("claims")
    if not isinstance(claims, list) or not claims:
        errs.append(f"{rel}: claims 必须是非空列表")
        claims = []
    for index, claim in enumerate(claims):
        if not isinstance(claim, dict):
            errs.append(f"{rel}: claims[{index}] 必须是映射")
            continue
        claim_id = claim.get("id")
        if not isinstance(claim_id, str) or not re.fullmatch(r"O-[A-Z0-9-]+", claim_id):
            errs.append(f"{rel}: claims[{index}].id 非法")
        elif claim_id in origin_claims:
            errs.append(f"{rel}: origin claim ID 重复 {claim_id}（另见 {origin_claims[claim_id]}）")
        else:
            origin_claims[claim_id] = rel
        claim_type = claim.get("claim_type")
        for key in ("claim", "period"):
            if not isinstance(claim.get(key), str) or not claim[key].strip():
                errs.append(f"{rel}: claims[{index}].{key} 不能为空")
        if claim_type not in ORIGIN_TYPES:
            errs.append(f"{rel}: claims[{index}].claim_type 非法")
        if claim.get("transmission_mechanism") not in MECHANISMS:
            errs.append(f"{rel}: claims[{index}].transmission_mechanism 非法")
        if claim.get("confidence") not in CONFIDENCE:
            errs.append(f"{rel}: claims[{index}].confidence 非法")
        if claim.get("supports_form") is not False:
            errs.append(f"{rel}: claims[{index}].supports_form 必须为 false，历史渊源不得解锁服装结构")
        if not isinstance(claim.get("limits"), str) or not claim["limits"].strip():
            errs.append(f"{rel}: claims[{index}].limits 不能为空")
        if not isinstance(claim.get("open_questions"), list):
            errs.append(f"{rel}: claims[{index}].open_questions 必须是列表")
        claim_evidence = set(check_evidence_refs(
            f"{rel}: claims[{index}]", "evidence_ids", claim.get("evidence_ids")
        ))
        if claim_evidence - record_evidence:
            errs.append(f"{rel}: claims[{index}] 有证据未汇总到顶层 evidence_ids")
        claim_actor_ids = claim.get("actor_ids")
        if not isinstance(claim_actor_ids, list):
            errs.append(f"{rel}: claims[{index}].actor_ids 必须是列表")
        else:
            for actor_id in claim_actor_ids:
                if actor_id not in actor_ids:
                    errs.append(f"{rel}: claims[{index}] 引用未登记 actor {actor_id}")
        story_ids = claim.get("story_ids", [])
        if not isinstance(story_ids, list):
            errs.append(f"{rel}: claims[{index}].story_ids 必须是列表")
            story_ids = []
        for story_id in story_ids:
            if story_id not in story_records:
                errs.append(f"{rel}: claims[{index}] 引用未登记 story {story_id}")
        if claim_type == "documented" and (
            not isinstance(claim.get("documented_scope"), str) or not claim["documented_scope"].strip()
        ):
            errs.append(f"{rel}: claims[{index}] documented 主张必须填写 documented_scope")
        if claim_type == "attributed" and (
            not isinstance(claim.get("attributed_to"), str) or not claim["attributed_to"].strip()
        ):
            errs.append(f"{rel}: claims[{index}] attributed 主张必须填写 attributed_to")
        if claim_type == "local_tradition" and not story_ids:
            errs.append(f"{rel}: claims[{index}] local_tradition 主张必须关联 story_ids")
        if claim_type == "hypothesis" and not claim.get("open_questions"):
            errs.append(f"{rel}: claims[{index}] hypothesis 主张必须列出 open_questions")

for item_id, data in sorted(story_records.items()):
    rel = os.path.relpath(stories[item_id][0], ROOT)
    branch = data.get("branch")
    if branch not in branches:
        errs.append(f"{rel}: branch={branch} 不存在")
    if data.get("supports_form") is not False:
        errs.append(f"{rel}: supports_form 必须为 false，故事不得解锁服装结构")
    if data.get("historical_use") not in STORY_USES:
        errs.append(f"{rel}: historical_use 非法")
    if not isinstance(data.get("limits"), str) or not data["limits"].strip():
        errs.append(f"{rel}: limits 不能为空")
    story_evidence = set(check_evidence_refs(rel, "evidence_ids", data.get("evidence_ids")))
    variants = data.get("variants")
    if not isinstance(variants, list) or not variants:
        errs.append(f"{rel}: variants 必须是非空列表")
        variants = []
    for index, variant in enumerate(variants):
        if not isinstance(variant, dict):
            errs.append(f"{rel}: variants[{index}] 必须是映射")
            continue
        for key in ("label", "narrative", "narrator", "recorded_by"):
            if not isinstance(variant.get(key), str) or not variant[key].strip():
                errs.append(f"{rel}: variants[{index}].{key} 不能为空")
        variant_evidence = set(check_evidence_refs(
            f"{rel}: variants[{index}]", "evidence_ids", variant.get("evidence_ids")
        ))
        if variant_evidence - story_evidence:
            errs.append(f"{rel}: variants[{index}] 有证据未汇总到顶层 evidence_ids")
        if not isinstance(variant.get("limits"), str) or not variant["limits"].strip():
            errs.append(f"{rel}: variants[{index}].limits 不能为空")
    claim_refs = data.get("origin_claim_ids", [])
    if not isinstance(claim_refs, list):
        errs.append(f"{rel}: origin_claim_ids 必须是列表")
        claim_refs = []
    for claim_id in claim_refs:
        if claim_id not in origin_claims:
            errs.append(f"{rel}: origin_claim_ids 引用的 {claim_id} 未登记")
            continue
        owner_rel = origin_claims[claim_id]
        owner = origin_records.get(next((oid for oid, paths in origins.items()
                                        if os.path.relpath(paths[0], ROOT) == owner_rel), ""), {})
        if owner.get("branch") != branch:
            errs.append(f"{rel}: origin claim {claim_id} 属于其他支系")

# local_tradition 主张与故事必须双向可解析，不能只放一句“民间传说”。
for origin_id, data in origin_records.items():
    rel = os.path.relpath(origins[origin_id][0], ROOT)
    for claim in data.get("claims", []):
        if claim.get("claim_type") != "local_tradition":
            continue
        for story_id in claim.get("story_ids", []):
            story = story_records.get(story_id, {})
            if claim.get("id") not in story.get("origin_claim_ids", []):
                errs.append(f"{rel}: local_tradition {claim.get('id')} 与 {story_id}.origin_claim_ids 未双向回挂")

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

    if d.get("evidence_mode") in {"composite_verified", "partial_visible"}:
        try:
            contract_fails = gate_checks.validate_evidence_contract(d, root=ROOT)
        except gate_checks.GateInputError as exc:
            errs.append(f"{rel_pack}: {exc}")
        else:
            errs.extend(f"{rel_pack}: {message}" for message in contract_fails)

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
      f"components={len(comps)} outfits={len(outfits)} subjects={len(subjects)} bases={len(bases)} "
      f"origins={len(origins)} stories={len(stories)}")
for w in warns:
    print("WARN ", w)
for e in errs:
    print("ERROR", e)
sys.exit(2 if errs else 0)
