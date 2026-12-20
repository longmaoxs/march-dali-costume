"""Verify atlas rounds 3-4, merge them into the comparable fixed index, and build a local report.

Read-only inputs:
  * build/atlas-index-continuation (fixed index at 2bbfd4e/7c31ab4)
  * atlas-collection@d0790e5 (round 3, 322 images / 24 claimed research cells)
  * atlas-collection@c29304c (round 4, 92 images / 86 claimed research cells)
  * atlas-form-pilot@25f19b7 (Furen local form study, 10 items / 31 originals / 150 internal cells)

Safe text tables are written under docs/atlas-rounds-r3r4/. The single-file
report and display copies stay inside the Git-ignored build/ directory.
"""
import argparse
import base64
import csv
import io
import json
import re
import sys
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

import yaml
from PIL import Image, ImageOps

from build import (AXES, COUNTS, LOCAL, ALIASES, atomic, axis_values, count_material,
                   csv_file, dhash, ham, identify, json_file, matrix, queue_evidence)
from inputs import IMAGE_KINDS, digest, exchange, git, normalized, rows, text, url
from verify_continuation import ReportImages, figure, html_table, page_key, table

Image.MAX_IMAGE_PIXELS = None

BASELINE = "2bbfd4e"
BASELINE_HEAD = "7c31ab4"
BASELINE_TABLE_HASHES = {
    "observations": "85972ecdfdc094af5f7aeecf097ba514b7ba853663572d873e43bb125c02b88e",
    "evidence": "f5fc9fbfaa1633beeb3489ef1f52950e69d5f467d9d13ada29aa31f7ea295585",
    "matrix": "e6a92180fb4233a478acaa847ace940d3af153a3695fb71d57a10d0508ee2705",
}
DEFAULT_MAIN = Path("/Users/louis/project/march-dali-costume")
ROUNDS = (
    dict(round="round3", commit="d0790e5", dhash_commit="d0790e5d0348d26463cf20bee04b11c789f700eb",
         repo="atlas-collection", folder="atlas-collection-round3",
         cache="evidence/cache/atlas-collection-round3",
         report="report/atlas-collection-round3-report.html", expected_images=322,
         expected_cells=24),
    dict(round="round4", commit="c29304c", dhash_commit="c29304c1bf6f1825f46ae0aa14ca21f18e186e43",
         repo="atlas-collection", folder="atlas-collection-round4",
         cache="evidence/cache/atlas-collection-round4",
         report="report/atlas-collection-round4-report.html", expected_images=92,
         expected_cells=86),
)
FORM = dict(commit="25f19b7", dhash_commit="25f19b76524fc55389ee6a3eefc5d97f816cc12a",
            repo="atlas-form-pilot", folder="atlas-furen-form-r3",
            cache="build/atlas-furen-form-r3",
            evidence_tsv="docs/atlas-furen-form-r3/evidence.tsv")
VIEW_ALIASES = {"side-oblique": "斜侧", "front-oblique": "斜侧", "front-detail": "特写"}
KIND_MAPS = {
    "round3": {"museum-object": "exhibition", "documentary": "documentary",
               "craft": "craft", "festival": "festival-craft",
               "historical-photo": "documentary"},
    "round4": {"person": "photo", "documentary": "documentary", "object": "exhibition"},
}
ATTR_MAP = {"article-context": "caption", "original-caption": "caption"}
PARTS_FALLBACK = ["apron", "carried", "hair", "head", "legwear", "outer-robe",
                  "ritual", "sash", "shoes", "silver", "textile", "trousers",
                  "under-layer", "vest"]
CANONICAL_VALUES = {
    "gender": {"men", "women"},
    "age": {"幼童", "儿童", "少年", "青年", "中年", "老年"},
    "age_band": {"幼童", "儿童", "少女", "青年", "中年", "老年", "新娘"},
    "cohort": {"少年男", "少女", "婚礼新郎", "婚礼新娘", "婚后", "老年"},
    "marital_status": {"未婚", "婚后", "丧偶"},
    "role": {"新郎", "新娘"},
    "occasion": {"daily", "labor", "festival", "wedding", "mourning", "stage"},
    "view": {"正面", "斜侧", "严格侧面", "背面", "特写"},
    "parts": set(PARTS_FALLBACK),
    "era": None,
}
CANONICAL_NOTE = {
    ("occasion", "funeral"): "mourning（基线规范丧葬值）",
    ("occasion", "post-wedding"): "无规范occasion值；婚后宜用cohort/婚后或另记流程",
    ("occasion", "training"): "无规范occasion值；仅活动/教学语境",
    ("occasion", "exhibition"): "无规范occasion值；基线已有同类seen值",
    ("parts", "hat"): "head（头饰/头面部件按基线schema）",
    ("parts", "paper-offering"): "ritual（仪式性组件按基线schema；纸扎非穿戴）",
    ("age_band", "少年"): "age_band无少年档；cohort为少年男/少女",
    ("view", "群像"): "基线规范view仅5值；群像/景别为see值或另列",
    ("view", "中景"): "基线规范view仅5值；景别另列",
    ("view", "半身"): "基线规范view仅5值；复合视角原字段为正面半身/斜侧半身",
    ("view", "平铺"): "基线规范view仅5值；平铺为sees值",
    ("view", "侧面"): "基线规范view为严格侧面/斜侧；复合字段侧面半身",
    ("view", "近景"): "基线规范view仅5值；景别另列",
    ("view", "正面群像"): "基线规范view仅5值；复合视角整值",
}


def read_json(path):
    return json.loads(Path(path).read_text())


def load_baseline(directory, main_root):
    directory = directory.resolve()
    if not directory.is_dir():
        raise SystemExit(f"Missing fixed baseline {directory}; run build.py --continuation first")
    for name, expected in BASELINE_TABLE_HASHES.items():
        if digest((directory / f"{name}.csv").read_bytes()) != expected:
            raise ValueError(f"{name}.csv does not match the fixed {BASELINE} baseline")
    observations = table(directory, "observations")
    evidence = table(directory, "evidence")
    matrix_rows = table(directory, "matrix")
    coverage = table(directory, "coverage")
    run = read_json(directory / "run.json")
    expected = (1228, 1023, 948, 924, 752, 292, 526, 18, 0, 5429, 3110)
    actual = (len(observations), len(evidence), run["unique_assets"], run["independent_units"],
              run["independent_picture_keys"], run["counts"]["research"],
              run["counts"]["candidate"], run["counts"]["strict"],
              run["counts"]["publishable"], run["matrix_cells"], run["gap_cells"])
    if actual != expected:
        raise ValueError(f"Unexpected fixed baseline snapshot: {actual}")
    old_mat = {(r["branch"], r["axis"], r["value"]): r for r in matrix_rows}
    old_shas = defaultdict(set)
    old_dhash = defaultdict(set)
    old_pages = defaultdict(set)
    for row in observations + evidence:
        for sha in {row["sha256"], row["local_sha256"]} - {""}:
            old_shas[sha].add(row["record_id"])
        if row["source_url"]:
            old_pages[page_key(row["source_url"])].add(row["record_id"])
        if row["media_url"]:
            old_pages[page_key(row["media_url"])].add(row["record_id"])
    for row in observations:
        if re.fullmatch(r"[0-9a-f]{16}", row["dhash"] or ""):
            old_dhash[row["dhash"]].add(row["record_id"])
    thumbs = sorted((directory / "thumbs").glob("*.jpg"))
    thumb_hashes = []
    for path in thumbs:
        thumb_hashes.append((path.stem, dhash(path), dhash(path, 16)))
    old_urls = {url(row[k]) for row in observations for k in ("source_url", "media_url")
                if row[k] and url(row[k])}
    old_families = {row["source_family"] for row in observations if row["source_family"]}
    branches = {}
    for row in coverage:
        branches[row["branch"]] = dict(level=row["catalogue_level"],
                                       names={"zh": row["name"]})
    parts = None
    try:
        revisions = read_json(LOCAL / "docs/atlas-index-revisions.json")
        schema = yaml.safe_load(git(main_root, "show",
                                    f"{revisions['main']}:02-form/parts-schema.yaml"))["parts"]
        parts = list(schema)
        ALIASES["parts"] = {alias: part for part, definition in schema.items()
                            for alias in [definition.get("name_zh"), *definition.get("aliases", [])]
                            if alias}
    except Exception:
        parts = list(PARTS_FALLBACK)
    return dict(directory=directory, observations=observations, evidence=evidence,
                matrix_rows=matrix_rows, matrix=old_mat, coverage=coverage, run=run,
                old_shas=old_shas, old_dhash=old_dhash, old_pages=old_pages,
                thumb_hashes=thumb_hashes, old_urls=old_urls,
                old_families=old_families, branches=branches, parts=parts)


def join_reviews(evidence, review):
    included = [row for row in review if row["include"] == "yes"]
    def exact(cid, stem):
        c, s = cid.lower(), stem.lower()
        return c == s or c == "f-" + s or c.replace("m-", "m", 1) == s
    def number(value):
        found = re.findall(r"(\d+)", value)
        return int(found[-1]) if found else 0
    joined, used, exact_count = {}, set(), 0
    for row in evidence:
        stem = Path(row["local_path"]).stem
        choices = [item for item in included
                   if item["cid"] not in used and exact(item["cid"], stem)]
        if len(choices) == 1:
            joined[row["record_id"]] = choices[0]
            used.add(choices[0]["cid"])
            exact_count += 1
    fallback = 0
    remaining = [row for row in evidence if row["record_id"] not in joined]
    for family in sorted({row["family_id"] for row in remaining}):
        batch = [row for row in remaining if row["family_id"] == family]
        extras = [item for item in included
                  if item["family"] == family and item["cid"] not in used]
        batch.sort(key=lambda row: number(Path(row["local_path"]).stem))
        extras.sort(key=lambda item: number(item["cid"]))
        if len(batch) != len(extras):
            raise ValueError(f"Review join mismatch for {family}: {len(batch)} vs {len(extras)}")
        for row, item in zip(batch, extras):
            joined[row["record_id"]] = item
            used.add(item["cid"])
            fallback += 1
    if len(joined) != len(evidence) or len(used) != len(included):
        raise ValueError("Review join did not cover evidence/review exactly")
    return joined, exact_count, fallback


def load_round(cfg, workspaces, baseline):
    repo = workspaces / cfg["repo"]
    def committed(name, ext="csv"):
        raw = git(repo, "show", f"{cfg['commit']}:docs/{cfg['folder']}/{name}.{ext}")
        return rows(raw) if ext == "csv" else raw
    evidence = committed("evidence")
    image_delta = committed("image-delta")
    report_map = committed("report-image-map")
    review = committed("review")
    dedup = committed("dedup")
    matrix_delta = committed("matrix-delta")
    sources = committed("sources")
    literature = committed("literature")
    branch_scope = committed("branch-scope")
    search_log = committed("search-log")
    if not (len(evidence) == len(image_delta) == len(report_map) == cfg["expected_images"]):
        raise ValueError(f"{cfg['round']}: unexpected evidence/image-delta/map length")
    if not (len(matrix_delta) == cfg["expected_cells"]):
        raise ValueError(f"{cfg['round']}: unexpected matrix-delta length")
    review_by_rid, exact_count, fallback = join_reviews(evidence, review)
    cache = (repo / cfg["cache"]).resolve()
    originals = (cache / "originals").resolve()
    newmedia = (cache / "newmedia").resolve()
    allowed_originals = {originals, newmedia}
    report_path = cache / cfg["report"]
    embedded = ReportImages(report_path).images
    if len(embedded) != cfg["expected_images"]:
        raise ValueError(f"{cfg['round']}: unexpected report image count")
    embedded_hash_set = {digest(raw) for raw in embedded}
    if len(embedded_hash_set) != len(embedded):
        raise ValueError(f"{cfg['round']}: duplicate embedded image in report")
    map_by_rid = {row["record_id"]: row for row in report_map}
    if [row["record_id"] for row in report_map] != [row["record_id"] for row in evidence]:
        raise ValueError(f"{cfg['round']}: report-image-map order differs from evidence")
    if Counter(digest(raw) for raw in embedded) != Counter(
            row["embedded_sha256"] for row in report_map):
        raise ValueError(f"{cfg['round']}: report embedded image hashes differ from map")
    image_delta_by_rid = {row["record_id"]: row for row in image_delta}
    dedup_by_cid = {row["cid"]: row for row in dedup}
    ledger = []
    normalized_rows = []
    review_rows = {}
    delta_blank = {key: 0 for key in ("dhash", "width", "height")}
    for row in evidence:
        rid = row["record_id"]
        cid = review_by_rid[rid]["cid"]
        review_row = review_by_rid[rid]
        review_rows[rid] = review_row
        source_path = (repo / row["local_path"]).resolve()
        if (source_path.parent not in allowed_originals or not source_path.is_file()):
            raise ValueError(f"{cfg['round']}:{rid}: outside allowed original cache or missing")
        raw = source_path.read_bytes()
        sha = digest(raw)
        with Image.open(io.BytesIO(raw)) as image:
            image.load()
            width, height = image.size
        dh64 = dhash(io.BytesIO(raw))
        dh256 = dhash(io.BytesIO(raw), 16)
        expected_dhash = row.get("sha_dhash", "")
        delta = image_delta_by_rid[rid]
        for key in ("dhash", "width", "height"):
            if not delta.get(key):
                delta_blank[key] += 1
        map_row = map_by_rid[rid]
        if (sha != row["sha256"] or sha != delta["sha256"]
                or sha != map_row["original_sha256"]):
            raise ValueError(f"{cfg['round']}:{rid}: SHA-256 mismatch")
        if row.get("bytes") and int(row["bytes"]) != len(raw):
            raise ValueError(f"{cfg['round']}:{rid}: bytes mismatch")
        if row.get("pixel_size") and row["pixel_size"] != f"{width}×{height}":
            raise ValueError(f"{cfg['round']}:{rid}: pixel_size mismatch")
        if delta.get("bytes") and int(delta["bytes"]) != len(raw):
            raise ValueError(f"{cfg['round']}:{rid}: image-delta bytes mismatch")
        if delta.get("width") and (int(delta["width"]) != width or int(delta["height"]) != height):
            raise ValueError(f"{cfg['round']}:{rid}: image-delta dimensions mismatch")
        if expected_dhash and expected_dhash != dh64:
            raise ValueError(f"{cfg['round']}:{rid}: sha_dhash mismatch")
        if delta.get("dhash") and delta["dhash"] != dh64:
            raise ValueError(f"{cfg['round']}:{rid}: image-delta dhash mismatch")
        if (row["branch"] or "") != ("" if review_row["branch_attested"] == "未归支系"
                                     else review_row["branch_attested"]):
            raise ValueError(f"{cfg['round']}:{rid}: review branch_attested differs")
        dedup_row = dedup_by_cid.get(cid, {})
        if dedup_row and dedup_row.get("decision") != "new-research":
            raise ValueError(f"{cfg['round']}:{rid}: dedup decision is not new-research")
        old_exact = sorted(baseline["old_shas"].get(sha, ()))
        nearest_thumb = sorted(
            (min(ham(dh64, short) * 4, ham(dh256, long)), stem)
            for stem, short, long in baseline["thumb_hashes"])[:1]
        nearest_obs = min(
            ((ham(dh64, value), value, sorted(ids))
             for value, ids in baseline["old_dhash"].items()), default=(99, "", []))
        nearest_thumb = nearest_thumb[0] if nearest_thumb else (999, "")
        hint = nearest_thumb[0] <= 6 or nearest_obs[0] <= 6
        ledger.append(dict(
            round=cfg["round"], record_id=rid, cid=cid, family_id=row["family_id"],
            source_family=row["source_family"], source_url=row["source_url"],
            source_media_url=row["source_media_url"], local_path=row["local_path"],
            branch=row["branch"], review_branch_attested=review_row["branch_attested"],
            attribution_original=row["attribution"],
            attribution_comparable=ATTR_MAP.get(row["attribution"], row["attribution"]),
            kind_original=row["kind"], kind_comparable=KIND_MAPS[cfg["round"]].get(
                row["kind"], row["kind"]),
            view_original=row["view"],
            view_comparable=VIEW_ALIASES.get(row["view"], row["view"]),
            status=row["status"], strict_delta=int(row["strict_delta"]),
            publishable_delta=int(row["publishable_delta"]),
            net_new_research_frame=1,
            sha256_declared=row["sha256"], sha256_recomputed=sha,
            sha_match="yes", sha_dhash_declared=expected_dhash,
            dhash64_recomputed=dh64, dhash256_recomputed=dh256,
            dhash64_match=("yes" if expected_dhash == dh64 else
                           "filled (declared blank)" if not expected_dhash else "no"),
            image_delta_dhash=delta.get("dhash", ""),
            image_delta_dhash_status=("match" if delta.get("dhash") == dh64 else
                                      "declared_blank_filled" if not delta.get("dhash") else "mismatch"),
            width=width, height=height, bytes=len(raw),
            pixel_size_declared=row.get("pixel_size", ""),
            report_original_sha256=map_row["original_sha256"],
            report_embedded_sha256=map_row["embedded_sha256"],
            report_embed_present="yes" if map_row["embedded_sha256"] in embedded_hash_set else "no",
            old_exact_sha_match="|".join(old_exact),
            old_dhash64_nearest_distance=nearest_obs[0],
            old_nearest_dhash="|".join(nearest_obs[2]),
            old_dhash256_thumb_nearest_distance=nearest_thumb[0],
            old_nearest_thumb_sha=nearest_thumb[1],
            dhash_hint_le6="yes" if hint else "no",
            dedup_cid=cid, dedup_decision=dedup_row.get("decision", ""),
            prior_url=row.get("prior_url", ""), prior_hash=row.get("prior_hash", ""),
            prior_visual=row.get("prior_visual", ""),
            rights=row["rights"], person_or_object=row["person_or_object"],
            view=row["view"], parts=row["parts"], occasion=row["occasion"],
            caption=row["caption"], limits=row["limits"],
            age_attested=review_row.get("age_attested", ""),
            gender_attested=review_row.get("gender_attested", ""),
            marital_attested=review_row.get("marital_attested", ""),
        ))
        comparable = dict(row)
        comparable["attribution"] = ATTR_MAP.get(row["attribution"], row["attribution"])
        comparable["review_ref"] = (f"atlas-collection@{cfg['commit']}:"
                                    f"docs/{cfg['folder']}/review.csv#{cid}")
        comparable["media_url"] = row["source_media_url"]
        comparable["kind"] = KIND_MAPS[cfg["round"]].get(row["kind"], row["kind"])
        comparable["view"] = VIEW_ALIASES.get(row["view"], row["view"])
        record = normalized(
            exchange(comparable, baseline["branches"]),
            f"exchange:atlas-collection:docs/{cfg['folder']}/evidence.csv",
            f"docs/{cfg['folder']}/evidence.csv", scope="exchange")
        if (row["branch"] or "") and record["branch"] != row["branch"]:
            raise ValueError(f"{cfg['round']}:{rid}: comparable branch lost")
        record["asset_id"] = identify(record)
        record["local_sha256"] = sha
        record["view_id"] = record["asset_id"]
        record["_round"] = cfg["round"]
        record["_cid"] = cid
        record["_original_attribution"] = row["attribution"]
        record["_original_kind"] = row["kind"]
        normalized_rows.append(record)
    if len({row["sha256_recomputed"] for row in ledger}) != len(ledger):
        raise ValueError(f"{cfg['round']}: duplicate SHA-256 inside round")
    if len({row["dhash64_recomputed"] for row in ledger}) != len(ledger):
        raise ValueError(f"{cfg['round']}: duplicate dHash inside round")
    if any(row["sha256_recomputed"] != row["sha256_declared"] for row in ledger):
        raise ValueError(f"{cfg['round']}: declared SHA mismatch")
    if any(row["old_exact_sha_match"] for row in ledger):
        raise ValueError(f"{cfg['round']}: exact old-baseline SHA match")
    return dict(cfg=cfg, repo=repo, evidence=evidence, image_delta=image_delta,
                report_map=report_map, review=review, dedup=dedup,
                matrix_delta=matrix_delta, sources=sources, literature=literature,
                branch_scope=branch_scope, search_log=search_log,
                review_by_rid=review_by_rid, review_rows=review_rows,
                join_exact=exact_count, join_fallback=fallback,
                delta_blank=delta_blank, ledger=ledger,
                normalized=normalized_rows)


def verify_form(workspaces, round3):
    repo = workspaces / FORM["repo"]
    raw = git(repo, "show", f"{FORM['commit']}:docs/{FORM['folder']}/observations.json")
    data = json.loads(raw)
    tsv_text = git(repo, "show", f"{FORM['commit']}:{FORM['evidence_tsv']}").decode("utf-8-sig")
    tsv_rows = list(csv.DictReader(io.StringIO(tsv_text), delimiter="\t"))
    items = data["items"]
    cells = data["research_grid"]["cells"]
    counts = dict(items=len(items), images=sum(len(it["images"]) for it in items),
                  observations=sum(len(it["observations"]) for it in items),
                  boxes=sum(len(obs["boxes"]) for it in items for obs in it["observations"]),
                  cells=len(cells))
    if (counts["items"], counts["images"], counts["observations"], counts["boxes"],
            counts["cells"]) != (10, 31, 82, 280, 150):
        raise ValueError(f"Unexpected form study counts: {counts}")
    if len(tsv_rows) != 158 or len(tsv_rows[0]) != 22:
        raise ValueError("Unexpected form evidence.tsv shape")
    round3_by_id = {row["record_id"]: row for row in round3["evidence"]}
    expected_evidence = {row["record_id"]: row for row in round3["evidence"]}
    cache = (repo / FORM["cache"]).resolve()
    originals = (cache / "originals").resolve()
    form_originals = {}
    item_rows = []
    box_ok = 0
    structure_cells = sum(1 for cell in cells if cell["part"] != "画面边界")
    boundary_cells = sum(1 for cell in cells if cell["part"] == "画面边界")
    if (structure_cells, boundary_cells) != (132, 18):
        raise ValueError("Unexpected form structure/boundary cell split")
    for item in items:
        image_rows = []
        file_dims = {}
        for image in item["images"]:
            rid = image["record_id"]
            if rid not in expected_evidence:
                raise ValueError(f"Form image {rid} absent from round3 evidence")
            source = (originals / image["file"]).resolve()
            if not source.is_relative_to(originals) or not source.is_file():
                raise ValueError(f"Missing form original {image['file']}")
            blob = source.read_bytes()
            if digest(blob) != image["sha256"] or digest(blob) != expected_evidence[rid]["sha256"]:
                raise ValueError(f"Form original hash mismatch {image['file']}")
            with Image.open(io.BytesIO(blob)) as img:
                img.load()
                dims = img.size
            if dims != (image["width"], image["height"]) or len(blob) != image["bytes"]:
                raise ValueError(f"Form image metadata mismatch {image['file']}")
            file_dims[image["file"]] = dims
            form_originals[rid] = dict(file=image["file"], bytes=blob, sha256=digest(blob),
                                       width=dims[0], height=dims[1], item=item["id"],
                                       accession=item["accession"],
                                       view_label=image.get("view_label", ""),
                                       record_id=rid, limits=item["identity_note"])
            image_rows.append(image)
        for obs in item["observations"]:
            for box in obs["boxes"]:
                if box["file"] not in file_dims:
                    raise ValueError("Form box references unknown file")
                w, h = file_dims[box["file"]]
                x1, y1, x2, y2 = box["px"]
                if not (0 <= x1 <= x2 <= w and 0 <= y1 <= y2 <= h):
                    raise ValueError(f"Form box out of bounds: {item['id']} {box}")
                box_ok += 1
        missing_views = [key for key, value in item["view_coverage"].items()
                         if str(value).startswith("无")]
        item_rows.append(dict(
            form_id=item["id"], accession=item["accession"],
            short_label=item["short_label"], label=item["label"],
            group=item["group"], object_class=item["object_class"],
            card_type_name=item.get("card_type_name", ""),
            card_usage_text=item.get("card_usage_text", ""),
            branch_claim=item.get("branch_claim", ""),
            images=len(item["images"]), observations=len(item["observations"]),
            boxes=sum(len(obs["boxes"]) for obs in item["observations"]),
            cells=sum(1 for cell in cells if item["accession"] in cell["items"]),
            structure_cells=sum(1 for cell in cells if item["accession"] in cell["items"]
                                and cell["part"] != "画面边界"),
            boundary_cells=sum(1 for cell in cells if item["accession"] in cell["items"]
                               and cell["part"] == "画面边界"),
            views="|".join(img.get("view_label", "") for img in item["images"]),
            missing_view_keys="|".join(missing_views),
            missing_view_count=len(missing_views),
            unknowns=len(item["unknowns"]), min_evidence=len(item["min_evidence"]),
            prohibitions=len(item["prohibitions"]),
            related_old_study=item.get("related_old_study", ""),
            unknown_text=" || ".join(item["unknowns"]),
            min_evidence_text=" || ".join(item["min_evidence"]),
        ))
    if box_ok != 280:
        raise ValueError("Unexpected form box count")
    return dict(data=data, items=items, cells=cells, counts=counts,
                evidence_tsv_rows=len(tsv_rows), structure_cells=structure_cells,
                boundary_cells=boundary_cells, item_rows=item_rows,
                originals=form_originals, box_ok=box_ok,
                formal_delta=data["research_grid"]["formal_delta"])


def canonical_info(axis, value):
    allowed = CANONICAL_VALUES.get(axis)
    ok = True if allowed is None else value in allowed
    note = "" if ok else CANONICAL_NOTE.get((axis, value), "非基线规范词表值；仅作为seen值进入矩阵")
    return ok, note


def classify_claim(claim, records, review_by_rid):
    axis, value = claim["axis"], claim["value"]
    rids = claim["records"].split("|")
    direct = [rid for rid in rids if value in axis_values(records[rid], axis)]
    if direct:
        return "direct_field", "证据字段直接支持（按基线别名/视图映射）", direct, \
            "计入确认研究格；仍为研究口径，不提升严格/可发布"
    rec = records[rids[0]]
    rv = review_by_rid.get(rids[0], {})
    age_text = rec.get("age", "") or rv.get("age_attested", "")
    role_text = rec.get("role", "") or ""
    limits = rec.get("limits", "") or ""
    if axis in ("age_band", "cohort"):
        if value == "儿童":
            if "儿童" in age_text:
                return "explicit_text_field", f"原文年龄字段明示“{age_text}”，但未结构化到age_band", [], \
                    "字段结构化后可保留研究格；暂不计字段确认格"
            if "孩子" in role_text or "儿童" in role_text:
                return "group_context_text", "仅正文/角色语境（孩子们/儿童展演），逐图未证个体年龄", [], \
                    "补逐图原注后再入格；当前仅作研究线索"
        if value == "老年" or (axis == "cohort" and value == "老年"):
            if any(token in age_text for token in ("老年", "七旬", "92岁", "88岁", "1930")):
                return "explicit_text_field", f"原文明示年龄/生年“{age_text}”，未结构化到age_band/cohort", [], \
                    "按原文结构化age_band/cohort=老年后保留研究格；暂不计字段确认格"
        if value == "少年":
            if "少男少女" in role_text or "群体" in role_text:
                return "group_context_text", "仅群体表述“少男少女”，review/limits注明逐图未注年龄与性别", [], \
                    "不成立逐图研究格；需逐人原注"
        if value == "幼童":
            if "5至7岁" in age_text:
                return "group_age_ambiguous", "仅群体年龄5至7岁且原文明示非逐人年龄，幼童/儿童档界未定", [], \
                    "补逐人年龄原注；当前不计"
    if axis == "gender":
        if any(token in role_text for token in ("少男少女", "新娘", "新郎", "男子", "妇女",
                                                "老人", "女孩", "小男孩", "村民", "团体", "群体",
                                                "阿婆", "儿童", "孩子", "绣娘", "舞者")):
            return "role_or_group_unattested", "性别字段为空，仅角色/群体叙述涉及性别，逐图未注", [], \
                "需逐图明示性别原注；不以角色或外观填格"
        return "unattested_or_inference", "性别字段为空且复核未注性别", [], "不计"
    if axis == "view":
        return "compound_view_not_split", \
            f"原字段view={rec.get('view', '')}为复合/景别表述；基线矩阵保留整值，未拆分“{value}”格", [], \
            "按基线整值入矩阵，或另立景别轴后重算；当前不拆格"
    if axis == "parts":
        return "parts_from_role_not_field", \
            f"原字段parts={rec.get('parts', '')}不含{value}；仅角色/描述提及", [], \
            "补部件字段依据或仅记专项观察，不入该格"
    if "未" in limits or "无逐图" in limits:
        return "unattested_inference", "证据字段与复核均未直接支持，且limits声明逐图未绑定", [], "不计"
    return "unattested_or_inference", "证据字段与复核均未直接支持", [], "不计"


def compute_matrix(baseline, all_rounds):
    branches, parts = baseline["branches"], baseline["parts"]
    _, recomputed, _ = matrix(branches, baseline["observations"], parts)
    recomputed_map = {(r["branch"], r["axis"], r["value"]): r for r in recomputed}
    if set(recomputed_map) != set(baseline["matrix"]):
        raise ValueError("Baseline matrix key set not reproduced from observations")
    for key, row in baseline["matrix"].items():
        new = recomputed_map[key]
        if any(int(row[f]) != int(new[f]) for f in COUNTS) or row["evidence_state"] != new["evidence_state"]:
            raise ValueError(f"Baseline matrix row not reproduced: {key}")
    normalized_rows = [rec for batch in all_rounds for rec in batch["normalized"]]
    combined = baseline["observations"] + normalized_rows
    _, updated, updated_gaps = matrix(branches, combined, parts)
    new_map = {(r["branch"], r["axis"], r["value"]): r for r in updated}
    old_map = baseline["matrix"]
    new_research = sorted(
        key for key, row in new_map.items()
        if int(row["research"]) > 0 and (key not in old_map or int(old_map[key]["research"]) == 0))
    changed = sorted(
        key for key in old_map.keys() | new_map.keys()
        if (key in old_map) != (key in new_map)
        or any(int(old_map.get(key, {}).get(f, 0)) != int(new_map.get(key, {}).get(f, 0))
               for f in COUNTS))
    cell_sources = defaultdict(list)
    for rec in normalized_rows:
        if not rec["branch"] or rec["branch"] not in branches:
            continue
        for axis in AXES:
            for value in axis_values(rec, axis):
                cell_sources[(rec["branch"], axis, value)].append(
                    f"{rec['_round']}:{rec['record_id']}")
    claims_by_cell = defaultdict(list)
    records_by_id = {row["record_id"]: row for row in normalized_rows}
    review_by_rid = {}
    for batch in all_rounds:
        review_by_rid.update(batch["review_by_rid"])
    claim_audit = []
    for batch in all_rounds:
        for claim in batch["matrix_delta"]:
            key = (claim["branch"], claim["axis"], claim["value"])
            rids = claim["records"].split("|")
            old_row = old_map.get(key)
            new_row = new_map.get(key)
            support, note, supported, action = classify_claim(claim, records_by_id, review_by_rid)
            canon, canon_note = canonical_info(claim["axis"], claim["value"])
            row = dict(
                round=batch["cfg"]["round"], branch=claim["branch"], axis=claim["axis"],
                value=claim["value"], canonical_axis_value="yes" if canon else "no",
                canonical_note=canon_note,
                baseline_key_exists="yes" if old_row else "no",
                baseline_state=old_row["evidence_state"] if old_row else "未证（键不在基线）",
                baseline_counts=";".join(f"{f}={old_row[f]}" for f in COUNTS) if old_row
                else "strict=0;candidate=0;research=0;publishable=0;counterevidence=0;excluded=0",
                claimed_records=claim["records"], claimed_record_count=len(rids),
                records_exist="yes" if all(rid in records_by_id for rid in rids) else "no",
                records_branch_match="yes" if all(
                    records_by_id[rid]["branch"] == claim["branch"] for rid in rids) else "no",
                direct_field_supported="yes" if support == "direct_field" else "no",
                supported_records="|".join(supported),
                support_category=support, evidence_note=note,
                recommended_action=action,
                updated_research_count=int(new_row["research"]) if new_row else 0,
                updated_strict_count=int(new_row["strict"]) if new_row else 0,
                counts_as_confirmed_new_research_cell="yes" if support == "direct_field" else "no",
            )
            claim_audit.append(row)
            claims_by_cell[key].append(f"{batch['cfg']['round']}:{support}")
            if old_row and (int(old_row["strict"]) or int(old_row["candidate"])
                            or int(old_row["research"]) or int(old_row["publishable"])
                            or int(old_row["counterevidence"]) or int(old_row["excluded"])):
                raise ValueError(f"Claim target not empty in baseline: {key}")
    return dict(combined=combined, normalized_rows=normalized_rows, updated=updated,
                updated_map=new_map, updated_gaps=updated_gaps, old_map=old_map,
                new_research=new_research, changed=changed, cell_sources=cell_sources,
                claims_by_cell=claims_by_cell, claim_audit=claim_audit,
                records_by_id=records_by_id)


def updated_coverage(baseline, all_rounds, matrix_result):
    combined = matrix_result["combined"]
    groups = defaultdict(list)
    for row in combined:
        groups[row["branch"]].append(row)
    rows_out = []
    for old in baseline["coverage"]:
        branch = old["branch"]
        subset = groups[branch]
        counts = count_material(subset)
        documented = len({row["source_family"] for row in subset
                          if row["source_family"] and row["status"] in {"strict", "research"}})
        if any(int(old[f]) != counts[f] for f in COUNTS):
            # baseline coverage includes counts by view_id; confirm baseline data itself
            baseline_counts = count_material([r for r in baseline["observations"]
                                              if r["branch"] == branch])
            if any(int(old[f]) != baseline_counts[f] for f in COUNTS):
                raise ValueError(f"Baseline coverage mismatch for {branch}")
        row = dict(old)
        for f in COUNTS:
            row[f] = counts[f]
        row["documented_families"] = documented
        row["queue_evidence"] = queue_evidence(counts)
        rows_out.append(row)
    return rows_out


def branch_update_rows(baseline, all_rounds, matrix_result, coverage_rows):
    old_cov = {row["branch"]: row for row in baseline["coverage"]}
    new_cov = {row["branch"]: row for row in coverage_rows}
    old_mat, new_mat = baseline["matrix"], matrix_result["updated_map"]
    old_research_cells = Counter(k[0] for k, v in old_mat.items() if int(v["research"]) > 0)
    new_research_cells = Counter(k[0] for k, v in new_mat.items() if int(v["research"]) > 0)
    new_cells = Counter(k[0] for k in matrix_result["new_research"])
    claims = matrix_result["claim_audit"]
    images = {cfg["round"]: Counter(row["branch"] for row in batch["evidence"])
              for cfg, batch in zip(ROUNDS, all_rounds)}
    branches = list(baseline["branches"])
    rows_out = []
    for branch in branches + [""]:
        if branch:
            old, new = old_cov[branch], new_cov[branch]
            name = new["name"]
            level = new["catalogue_level"]
            baseline_strict = int(old["strict"])
            baseline_research = int(old["research"])
            baseline_candidate = int(old["candidate"])
            baseline_publishable = int(old["publishable"])
            updated_research = int(new["research"])
            updated_strict = int(new["strict"])
            updated_candidate = int(new["candidate"])
            updated_publishable = int(new["publishable"])
            form_maturity = new["form_maturity"]
        else:
            subset = [row for row in matrix_result["combined"] if row["branch"] == ""]
            counts = count_material(subset)
            name, level = "（未归支系）", ""
            baseline_strict = baseline_research = baseline_candidate = baseline_publishable = 0
            updated_research = counts["research"]
            updated_strict = counts["strict"]
            updated_candidate = counts["candidate"]
            updated_publishable = counts["publishable"]
            form_maturity = "未入矩阵"
        branch_claims = [row for row in claims if row["branch"] == branch]
        rows_out.append(dict(
            branch=branch or "", name=name, catalogue_level=level,
            baseline_strict_records=baseline_strict,
            baseline_research_records=baseline_research,
            baseline_candidate_records=baseline_candidate,
            baseline_publishable_records=baseline_publishable,
            round3_images=images["round3"].get(branch, 0),
            round4_images=images["round4"].get(branch, 0),
            round3_research_claims=sum(1 for r in branch_claims if r["round"] == "round3"),
            round4_research_claims=sum(1 for r in branch_claims if r["round"] == "round4"),
            claims_total=len(branch_claims),
            claims_direct_supported=sum(1 for r in branch_claims
                                        if r["direct_field_supported"] == "yes"),
            claims_unsupported=sum(1 for r in branch_claims
                                   if r["direct_field_supported"] == "no"),
            claims_canonical=sum(1 for r in branch_claims
                                 if r["canonical_axis_value"] == "yes"),
            claims_noncanonical=sum(1 for r in branch_claims
                                    if r["canonical_axis_value"] == "no"),
            recomputed_new_research_cells=new_cells.get(branch, 0),
            baseline_research_cells=old_research_cells.get(branch, 0),
            updated_research_cells=new_research_cells.get(branch, 0),
            updated_research_records=updated_research,
            updated_candidate_records=updated_candidate,
            updated_strict_records=updated_strict,
            updated_publishable_records=updated_publishable,
            strict_delta=updated_strict - baseline_strict,
            publishable_delta=updated_publishable - baseline_publishable,
            form_maturity=form_maturity,
            note=("未归支系图像保留观察但不进入正式矩阵" if not branch else
                  "严格/可发布增量为0；研究格按可比基线字段重算")))
    return rows_out


def source_diff_rows(all_rounds, baseline):
    out = []
    for batch in all_rounds:
        cfg = batch["cfg"]
        evidence_families = {row["family_id"] for row in batch["evidence"]}
        for row in batch["sources"]:
            matches = re.search(r"https?://[^\s|;]+", row["source_urls"])
            norm = url(matches.group(0)) if matches else ""
            pk = page_key(norm) if norm else None
            known_page = sorted(baseline["old_pages"].get(pk, ())) if pk else []
            out.append(dict(
                round=cfg["round"], family_id=row["family_id"],
                family_name=row["family_name"], channel=row["channel"],
                source_url=row["source_urls"], date_or_access=row["date_or_access"],
                net_new_images=int(row["net_new_images"]),
                dedup_old_or_alias=int(row["dedup_old_or_alias"]),
                literature_rows=int(row["literature_rows"]),
                strict_delta=int(row["strict"]), publishable_delta=int(row["publishable"]),
                image_family_present="yes" if row["family_id"] in evidence_families else "no",
                image_family_new_vs_baseline=(
                    "yes" if row["family_id"] in evidence_families
                    and row["family_id"] not in baseline["old_families"] else "no"),
                page_new_vs_baseline="yes" if norm and norm not in baseline["old_urls"] else "no",
                baseline_page_hits="|".join(known_page),
                notes=row["notes"]))
    if sum(row["net_new_images"] for row in out if row["round"] == "round3") != 322:
        raise ValueError("Round3 source net_new_images sum mismatch")
    if sum(row["net_new_images"] for row in out if row["round"] == "round4") != 92:
        raise ValueError("Round4 source net_new_images sum mismatch")
    return out


def literature_diff_rows(all_rounds, baseline):
    out = []
    misaligned = 0
    for batch in all_rounds:
        cfg = batch["cfg"]
        for raw in batch["literature"]:
            row = dict(raw)
            shifted = (row.get("source_url") and not str(row["source_url"]).startswith("http")
                       and str(row.get("published_at", "")).startswith("http"))
            recovered = dict(row)
            issue = ""
            if shifted:
                misaligned += 1
                issue = ("CSV列错位：表头14列、每行13值；author起整体前移，"
                         "published_at列存URL，source_url列仅存版段标签")
                recovered = dict(
                    record_id=row["record_id"], source_id=row["source_id"],
                    family_id=row["source_id"], channel=row["family_id"],
                    title=row["author"], publisher=row["title"],
                    published_at=row["publisher"], source_url=row["published_at"],
                    locator=row["source_url"], quote=row["locator"],
                    branch_scope=row["quote"], era=row["branch_scope"],
                    notes=row["era"], verification=row["notes"])
            norm = url(recovered.get("source_url", ""))
            out.append(dict(
                round=cfg["round"], record_id=row["record_id"], source_id=row["source_id"],
                family_id=row["family_id"], author=row.get("author", ""),
                title=row.get("title", ""), publisher=row.get("publisher", ""),
                published_at=row.get("published_at", ""),
                source_url=row.get("source_url", ""), locator=row.get("locator", ""),
                quote=row.get("quote", ""), branch_scope=row.get("branch_scope", ""),
                era=row.get("era", ""), notes=row.get("notes", ""),
                verification=row.get("verification") or "",
                recovered_url=recovered.get("source_url", ""),
                recovered_title=recovered.get("title", ""),
                new_url_vs_baseline="yes" if norm and norm not in baseline["old_urls"] else "no",
                issue=issue))
    return out, misaligned


def gate_rows(all_rounds, form, baseline):
    family_rows = []
    family_next = {
        "FJU-FUREN": "补原征集卡/采集村/征集人与馆藏影像许可；同号补带尺标正侧背；不上传水印原图",
        "MAIYUAN-GAO": "补公开原件入口或展签与授权；公开预览仅260×185不作严格/发布",
        "DALI-GOV-COSTUME": "补逐图原图分辨率与图注原文；核“青山”行政归属",
        "BINCHUAN-JIZUSHAN": "补逐图题注及万莲/李泽芬个人与图绑定；保留7952×4472原件授权核验",
        "YUNLONG-DALI-2025": "补逐图题注与人物-图绑定、原图更清晰版本；核新娘装归属",
        "HEQING-DIANBEI-2026": "补群像逐人题注与授权；gif未取帧不入账",
        "SHAXI-TAIZI-2016": "补赵艳青原图授权与逐图题注；区分仪式扮相与日常童装",
        "LIFEWEEK-HISTORY-1903-1952": "核历史影像原刊、摄影者、页码与再分发权利；仅研究对照",
        "LANPING-LAMA-2026": "补逐图题注/人物与民族归属；活动语境不作传统形制",
        "BINCHUAN-FUNERAL-2026": "补逐图题注/人物身份与肖像同意；纸扎不穿戴",
        "ERYUAN-MEILIN-2025": "核松鹤村镇属、逐图队伍/支系题注与走秀肖像许可",
        "KAIPING-DIANNAN-2024": "核旧源剩余旧图不重计；补09/05逐图授权与展签",
        "KUNMING-ZIQINFEI-2019": "补逐图题注/字勤飞与图绑定及640px以上原图与授权",
        "XIANGYUN-YN-2021": "补逐图民族/人物原注；原文多民族且未归支系",
        "GUSHENG-CNAP-2019": "核古生村阿婆肖像同意与图注原文；补湾桥镇归属原注",
        "YUNLONG-YANGPI-2017": "补逐图题注/人物身份与羊皮衣内部固定细节；核授权",
        "DALIDAILY-YWH-2026": "补杨文焕及学员肖像同意与原图；核培训场景非新娘装",
        "XINHUA-YANGZHIXIONG-2026": "补杨芝雄肖像同意/原图；工作场景不代全套新娘装",
        "TENCENT-BRIDE-2026": "核图源/摄影师授权与文旅写真性质；逐图未注人物身份",
        "CLZG-DIANNAN-WEDDING-2021": "核作者“踏雪轻鸿”权利、逐图题注与新人肖像同意；社区帖非原始授权链",
        "YUNNAN-CHANGXIN-SCHOOL-2025": "儿童展演/再设计服饰非日常；补监护人肖像同意与设计说明授权",
        "DALIDAILY-WEISHAN-2026": "原文未注民族/支系；补图注与原图授权",
        "YNDAILY-SHUANGLANG-2026": "补王秉秀肖像同意与原图；核年龄报道年份差异",
        "YOUTH-XIANGYUN-2017": "原文仅少数民族服饰/女孩，未注民族年龄；补原注与监护人同意",
        "BINCHUAN-CUN-ALBUM-2026": "画册页为翻拍；需原摄影文件/正侧背全套与画册授权",
        "ERYUAN-DANCE-2025": "舞台表演服；补监护人肖像同意与服装来源授权",
        "YUNNAN-BAIZU-2023": "图注明确白族儿童服饰；补监护人同意与原图授权",
        "DALIRM-TEA-YOUTH-2022": "补逐图姓名/年龄/性别原注与肖像同意；群体表述不作身份证",
        "YUNNAN-XIZHOU-2026": "核杨美池肖像与原图授权；喜洲本村/周城村归属待原注",
        "DALIRM-XIANGLONG-2024": "儿童仪式角色；补监护人肖像同意与逐图姓名年龄",
        "SOHU-JIUHE-2022": "补李萍摄影署名授权与逐图题注；九河4图仅研究",
        "DALI-GOV-COSTUME": "补原图权利与团队注；360×240小图",
    }
    all_rows = []
    for batch in all_rounds:
        all_rows.extend((batch["cfg"]["round"], row) for row in batch["evidence"])
    branches_by_family = defaultdict(set)
    for rnd, row in all_rows:
        branches_by_family[(rnd, row["family_id"])].add(row["branch"] or "")
    for batch in all_rounds:
        cfg = batch["cfg"]
        by_family = defaultdict(list)
        for row in batch["evidence"]:
            by_family[row["family_id"]].append(row)
        for src in batch["sources"]:
            family = src["family_id"]
            group = by_family.get(family, [])
            person = sum(1 for r in group if r["person_or_object"] in {"person", "group"})
            obj = len(group) - person
            rights_values = sorted({r["rights"] for r in group})
            conditions = []
            if group:
                conditions.append("S1未建严格逐图审核/status=research")
                if any(not r["branch"] for r in group):
                    conditions.append("S2部分记录未归支系")
                conditions.append("S3原kind非photo")
                conditions.append("P1未见可分发许可")
                if person:
                    conditions.append("P2人物/群像缺肖像同意")
                conditions.append("P3publishable=no")
            family_rows.append(dict(
                round=cfg["round"], family_id=family, family_name=src["family_name"],
                channel=src["channel"], images=len(group),
                branches="|".join(sorted(b for b in branches_by_family[(cfg["round"], family)] if b)),
                unassigned_images=sum(1 for r in group if not r["branch"]),
                kind_counts="|".join(f"{k}:{v}" for k, v in sorted(Counter(r["kind"] for r in group).items())),
                person_or_group_images=person, object_or_part_images=obj,
                rights_summary=";".join(rights_values) if rights_values else "无净新画面",
                license_missing_images=len(group),
                portrait_missing_images=person,
                strict_missing_images=len(group),
                publishable_missing_images=len(group),
                strict_delta=0, publishable_delta=0,
                missing_condition_codes="|".join(conditions) if conditions else "无净新画面",
                next_action=family_next.get(family, "补逐图原注、身份与授权，按项目门禁另立流程")))
    zero_routes = [row for row in family_rows if row["images"] == 0]
    return family_rows, zero_routes


def gate_checklist(all_rounds, form, baseline, matrix_result):
    raw = [row for batch in all_rounds for row in batch["evidence"]]
    r3 = [row for row in all_rounds[0]["evidence"]]
    r4 = [row for row in all_rounds[1]["evidence"]]
    def missing_count(rows_, field, wanted):
        return sum(1 for row in rows_ if row["person_or_object"] in wanted and not row.get(field, ""))
    person_group = {"person", "group"}
    rows_pg3 = [r for r in r3 if r["person_or_object"] in person_group]
    rows_pg4 = [r for r in r4 if r["person_or_object"] in person_group]
    rights = Counter(row["rights"] for row in raw)
    kinds3 = Counter(row["kind"] for row in r3)
    kinds4 = Counter(row["kind"] for row in r4)
    no_branch3 = sum(not r["branch"] for r in r3)
    no_branch4 = sum(not r["branch"] for r in r4)
    back3 = sum("背面" in (r["view"] or "") for r in r3)
    back4 = sum("背面" in (r["view"] or "") for r in r4)
    examples = lambda rows_: "|".join(r["record_id"] for r in rows_[:3])
    checklist = [
        dict(gate="strict", code="S1", condition="独立照片逐图审核、status=strict与admission=strict-audited",
             rule_or_requirement="交换表严格需有效支系依据+kind=photo+review_ref+admission=strict-audited+URL/哈希",
             baseline_state="严格18（仅金华试点）；可发布0",
             round3_affected=322, round3_total=322, round4_affected=92, round4_total=92,
             form_r3_affected=31, total_affected=445,
             records_examples="全部414轮3/4图与31件辅仁形制原照均未建独立严格审核",
             next_action="按金华试点逐图审核流程另立严格准入批次；研究复核不能直接升格",
             evidence_source="build/atlas-index-continuation coverage/matrix; rounds evidence.status/review_ref"),
        dict(gate="strict", code="S2", condition="可追溯支系归属（branch+有效attribution+quote/review_ref）",
             rule_or_requirement="branch须为目录有效ID，attribution为verified/caption/field/catalogue之一，且有引文或复核位置",
             baseline_state="35支系均有研究线索；仅金华有严格记录",
             round3_affected=no_branch3, round3_total=322, round4_affected=no_branch4, round4_total=92,
             form_r3_affected=31, total_affected=no_branch3 + no_branch4 + 31,
             records_examples="轮3未归支系232/322；轮4未归支系10/92；辅仁10件branch_claim全空",
             next_action="补采集村/支系原文或馆卡采集记录；未归支系记录保持空支系不上矩阵",
             evidence_source="rounds evidence.branch/review.branch_attested; form observations branch_claim"),
        dict(gate="strict", code="S3", condition="片种与独立曝光确认（kind=photo/独立拍摄，不把馆藏卡/翻拍当严格照）",
             rule_or_requirement="严格交换记录须kind=photo；馆藏器物、文献页、翻拍、社区图记按研究/候选另记",
             baseline_state="基线严格18均来自金华试点独立实拍",
             round3_affected=322, round3_total=322, round4_affected=92, round4_total=92, form_r3_affected=31,
             total_affected=445,
             records_examples=("轮3原kind=" + "|".join(f"{k}:{v}" for k, v in sorted(kinds3.items()))
                               + "；轮4原kind=" + "|".join(f"{k}:{v}" for k, v in sorted(kinds4.items()))
                               + "；辅仁31件为馆藏图廊器物照"),
             next_action="仅把可核独立实拍/可授权人物照另立严格审查；馆藏卡与翻拍保持研究口径",
             evidence_source="rounds evidence.kind; form observations card/image fields"),
        dict(gate="strict", code="S4", condition="逐图人物身份/年龄/性别/婚况原注与同人同套证据链",
             rule_or_requirement="同一条只凭明示证据入身份/年龄/婚姻格；不由外观或群像推个人",
             baseline_state="基线已有部分人物研究格；金华严格人物13/71",
             round3_affected=len(rows_pg3), round3_total=len(rows_pg3),
             round4_affected=len(rows_pg4), round4_total=len(rows_pg4), form_r3_affected=0,
             total_affected=len(rows_pg3) + len(rows_pg4),
             records_examples=(f"轮3人物/群像{len(rows_pg3)}图（无age={missing_count(r3,'age',person_group)}、"
                               f"无gender={missing_count(r3,'gender',person_group)}、"
                               f"无marital={missing_count(r3,'marital_status',person_group)}），"
                               f"轮4人物{len(rows_pg4)}图（无age={missing_count(r4,'age',person_group)}、"
                               f"无gender={missing_count(r4,'gender',person_group)}、"
                               f"无marital={missing_count(r4,'marital_status',person_group)}）"),
             next_action="逐图补姓名/年龄/性别/婚况与同人同套正侧背原注；禁止以馆卡用途词或群体叙述代个人身份",
             evidence_source="rounds evidence/review列与README审核边界"),
        dict(gate="strict", code="S5", condition="同人同套正/侧/背与多角度成套覆盖",
             rule_or_requirement="严格准入需同人同套可见多视角；老年、少年男、少女、婚礼双方、婚后等仍缺成套",
             baseline_state="基线缺同人同套侧背；L3多数支系0严格",
             round3_affected=322, round3_total=322, round4_affected=92,
             round4_total=92, form_r3_affected=31,
             total_affected=322 + 92 + 31,
             records_examples=(f"含背面view：轮3 {back3}图、轮4 {back4}图；辅仁仅少量正反平铺/多角度童帽，"
                               "《萂村》画册页仅同人同套正背2视为翻拍"),
             next_action="优先玄金花/王秉秀/杨芝雄等同人正侧背、彩龙甸南婚礼全流程、银桥茶厂少男少女逐图身份",
             evidence_source="rounds evidence.view; round4 README; form view_coverage"),
        dict(gate="strict", code="S6", condition="项目实拍配额与专业/技术门禁（101总张、71人物、30成衣/部件、实拍比例）",
             rule_or_requirement="沿用项目固定配额与原实拍比例；不因研究图增加而放宽",
             baseline_state="18/101照片（人物13/71、成衣部件5/30）；技术和专业配额FAIL；可发布0",
             round3_affected=322, round3_total=322, round4_affected=92, round4_total=92, form_r3_affected=31,
             total_affected=445,
             records_examples="严格净增0；技术/专业配额与完整包仍未达标",
             next_action="保留门禁；补人物背面与特写、年龄组覆盖、独立腰带、非鞋类部件及授权",
             evidence_source="docs/atlas-evidence-index.md; build/atlas-index-continuation jinhua-gates.txt"),
        dict(gate="strict", code="S7", condition="局部形制研究对象正式入索引前置（10件馆藏器物）",
             rule_or_requirement="形制研究仅内部观察索引；正式矩阵/支系/规格需另开流程",
             baseline_state="形制试点仅AF-120/121/122旧账；本轮10件未动旧账",
             round3_affected=31, round3_total=31, round4_affected=0, round4_total=0, form_r3_affected=31,
             total_affected=31,
             records_examples="辅仁10登记号/31原照/150内部研究格，branch_claim=0，正式矩阵增量0",
             next_action="补原征集卡、采集村、带尺标正背与授权后另走正式准入",
             evidence_source="atlas-form-pilot@25f19b7 docs/atlas-furen-form-r3/observations.json"),
        dict(gate="publishable", code="P1", condition="影像再分发许可（rights=public/redistributable）",
             rule_or_requirement="发布资格需经复核的权利结论；填rights=public/redistributable",
             baseline_state="基线可发布0；金华18张严格亦缺授权",
             round3_affected=322, round3_total=322, round4_affected=92, round4_total=92, form_r3_affected=31,
             total_affected=445,
             records_examples="轮3/4全部rights=internal-only；辅仁馆藏页未见可分发影像许可",
             next_action="逐图取得公开/可再分发书面或页面明示许可；未获许可不上传、不推送",
             evidence_source="rounds evidence.rights; form README/馆卡说明"),
        dict(gate="publishable", code="P2", condition="人物肖像同意/人格权清理",
             rule_or_requirement="人物照需同意或公开授权；器物照不适用肖像但仍需影像许可",
             baseline_state="基线可发布0；金华人物照同样缺同意",
             round3_affected=len(rows_pg3), round3_total=len(rows_pg3),
             round4_affected=len(rows_pg4), round4_total=len(rows_pg4), form_r3_affected=0,
             total_affected=len(rows_pg3) + len(rows_pg4),
             records_examples="轮3人物/群像31图、轮4人物88图均标‘人物照无肖像同意’或未核；器物/局部295图不适用肖像",
             next_action="取得肖像同意或改为不识别个人/仅器物图；儿童需监护人同意",
             evidence_source="rounds evidence.rights/limits; round README"),
        dict(gate="publishable", code="P3", condition="publishable=yes及权利复核引用review_ref",
             rule_or_requirement="发布资格需要经复核的权利与肖像结论，填publishable=yes和审核引用",
             baseline_state="基线发布0/18严格",
             round3_affected=322, round3_total=322, round4_affected=92, round4_total=92, form_r3_affected=31,
             total_affected=445,
             records_examples="轮3/4 evidence.publishable_delta全0；本脚本未创建任何发布审核记录",
             next_action="待权利/肖像/审核链齐备后另建发布审核表并复核",
             evidence_source="rounds evidence strict_delta/publishable_delta; baseline run.json"),
        dict(gate="publishable", code="P4", condition="第三方内容链与高清原件授权（水印/预览/社区帖/翻拍/历史扫描/媒体供图）",
             rule_or_requirement="馆藏预览、社区帖、画册页翻拍、历史扫描、媒体/通讯员供图均需核原始权利链",
             baseline_state="基线可发布0；来源链未核",
             round3_affected=322, round3_total=322, round4_affected=92, round4_total=92, form_r3_affected=31,
             total_affected=445,
             records_examples=("轮3辅仁254图/脉源26图水印或260×185预览；轮4社区帖8图/画册翻拍5图/"
                               "腾讯专题11图等；历史扫描6图；辅仁形制31图带水印"),
             next_action="按来源族逐项核授权链与原件；公开页不视为再分发许可",
             evidence_source="rounds sources/limits; form README"),
        dict(gate="publishable", code="P5", condition="基线金华18严格照片与完整包发布门禁",
             rule_or_requirement="严格照18张可发布仍0；完整包/授权/肖像缺口未解",
             baseline_state="可发布0/18；完整包未达标",
             round3_affected=0, round3_total=322, round4_affected=0, round4_total=92, form_r3_affected=0,
             total_affected=18,
             records_examples="金华18张严格人物/部件照仍缺授权与肖像结论",
             next_action="先补金华已严格18张授权与肖像；再走发布审核",
             evidence_source="docs/atlas-evidence-index.md; build/atlas-index-continuation coverage"),
    ]
    return checklist


def build_evidence_priorities(all_rounds, branch_rows, baseline, matrix_result):
    branch_map = {row["branch"]: row for row in branch_rows}
    def stat(branch):
        row = branch_map.get(branch, {})
        return (f"基线研究{row.get('baseline_research_records', 0)}/"
                f"候选{row.get('baseline_candidate_records', 0)}/严格{row.get('baseline_strict_records', 0)}；"
                f"本轮轮3+轮4图{row.get('round3_images', 0)}+{row.get('round4_images', 0)}；"
                f"确认新格{row.get('claims_direct_supported', 0)}/申报{row.get('claims_total', 0)}")
    specs = [
        ("A", "空白支系补证", "凤羽支系公开页与凤凰帽原刊", "eryuan-fengyu",
         "轮3/4净新均0；基线研究19/严格0；轮3 seq19云南网china.com超时、轮4 seq31再次超时；轮3 seq7洱源县政府3图全为旧库同字节",
         "公开镜像/其他公开刊载重查《大理独具特色的凤羽白族服饰》与凤凰帽原刊；只在无登录公开页取新帧，补逐图题注与授权",
         "研究格/严格准入"),
        ("B", "身份与同人同套补证", "彩龙社区甸南真实婚礼全流程（婚礼双方/婚后回门新妇装）", "heqing-diannan",
         "轮4 CLZG-DIANNAN-WEDDING-2021 净新8图；正文述婚礼日姑娘装/第三日新妇装回门；逐图无题注、作者网名授权未证；新增研究格7",
         "找原作者公开补充说明或原帖逐图题注，核新人姓名/年龄/婚况/摄影者权利；另取同人正/侧/背与回门新妇装成套",
         "研究格/严格准入/可发布"),
        ("B", "身份与同人同套补证", "玄金花《萂村》画册页原摄影与同人同套正/侧/背", "binchuan",
         "轮4《萂村》画册5图含玄金花（女/白族/1930年8月生/约95–96岁/州级非遗传承人）；现为画册翻拍非原始文件",
         "找原摄影文件及同人同套正/侧/背，核画册刊印信息与授权；年龄按原文只作研究",
         "研究格/严格准入/可发布"),
        ("A", "空白支系补证", "邓川/右所支系（洱源）", "eryuan-dengchuan",
         "轮3/4净新均0；基线研究9/严格0；轮4梅林走秀稿正文述邓川/右所色彩明丽但松鹤村非邓川且逐图无队伍注",
         "查邓川/右所公开政府志/非遗页与梅林走秀各队逐图题注；补本支系可定位新图",
         "研究格"),
        ("B", "身份与同人同套补证", "王秉秀（双廊）同人同套正/侧/背与原刊图", "dali-shangguan",
         "轮4 2图含王秉秀（2026原文92岁/白族；2021原文88岁/18岁嫁到双廊）；2021人民日报配图404；仅作画/群像",
         "找2021/2026原刊图与同人同套正面/侧面/背面；核年龄年份差与肖像授权；18岁婚况只沿原文",
         "研究格/严格准入/可发布"),
        ("A", "空白支系补证", "鹤庆六合/中江（待考）", "heqing-liuhe",
         "轮3/4净新均0；基线研究仅1/严格0；轮4 seq33仅得王文铭《鹤庆白族服饰》检索摘要（2005）",
         "查王文铭原刊《大理文化》2005(1)公开馆藏/方志与六合/松桂服饰公开页；只在公开页取可核新图",
         "研究格"),
        ("B", "身份与同人同套补证", "杨芝雄（甸南）全套新娘装与同人侧背", "heqing-diannan",
         "轮4 XINHUA-YANGZHIXIONG-2026 2图：工作室/绣鞋面工作场景；原文明示年过七旬、甸南新娘装传承人；权威原照角度仅斜侧半身",
         "取非工作场景全套新娘装展示及同人正/侧/背原注；核摄影者与肖像同意",
         "研究格/严格准入/可发布"),
        ("A", "空白支系补证", "保山阿石寨支系", "baoshan-ashizhai",
         "轮3/4净新均0；基线研究1/严格0；轮4已得瓦窑“幸福的一家”1图但未注民族且非阿石寨实地；政府文献述7米长白/黑布包头",
         "找阿石寨实地公开报道/馆藏与7米包头实物图；补原注与采集地；瓦窑图仅地域语境",
         "研究格"),
        ("A", "空白支系补证", "喜洲本村与芸作银绣坊归属", "dali-xizhou",
         "轮3/4本支系净新0；基线研究1/严格0；轮4芸作银绣坊2图按正文归周城档，喜洲本村仍待考",
         "核杨美池“喜洲小院/喜洲镇周城村”原文与芸作地址，补喜洲本村可定位图；保持周城/喜洲分记",
         "研究格"),
        ("C", "逐图原注与原图补证", "银桥茶厂少男少女8图逐人身份与龙下登仪式儿童3图", "dali-yinqiao",
         "轮4 DALIRM-TEA-YOUTH-2022 8图仅群体“白族少男少女”，逐图未注姓名/年龄/性别；DALIRM-XIANGLONG-2024 3图仅仪式角色",
         "补逐图姓名/年龄/性别原注或原报道作者说明；未证前不作少年男/少女身份格；补监护人肖像同意",
         "研究格/严格准入/可发布"),
        ("A", "空白支系补证", "云龙黑布帕（山地）", "yunlong-heibupa",
         "轮3/4净新均0；基线研究3/严格0；轮4 seq33仅见无图页/摘要",
         "查云龙县黑布帕山地白族公开图志、博物馆与政府页；记录止点与换路",
         "研究格"),
        ("A", "空白支系补证", "大理海东支系", "dali-haidong",
         "轮3/4净新均0；基线研究2/严格0；轮3州政府图注“大理海东挖色服饰”归挖色未归海东",
         "核“海东”与挖色行政/支系边界；查海东公开页可定位新图",
         "研究格"),
        ("A", "空白支系补证", "剑川三河支系", "jianchuan-sanhe",
         "轮3/4净新均0；基线研究6/严格0；轮3州政府剑川群舞1图与旧库三河兔耳帽群舞同图异字节",
         "查三河兔耳帽/服饰公开高清新帧与逐图原注；不重计旧同画面",
         "研究格"),
        ("C", "逐图原注与原图补证", "云龙关坪字勤飞9图逐图题注与高清原图 / 宾川鸡足山逐图题注", "yunlong-guanping",
         "轮4昆明信息港9图仅640px且无逐图题注；轮3宾川鸡足山11图保留7952×4472大幅原图但无逐图题注",
         "补逐图题注与人物-图绑定；求公开高清/原图入口；授权前仅研究",
         "研究格/严格准入/可发布"),
        ("A", "空白支系补证", "洱源腊坪 / 西山乔后", "eryuan-laping",
         "轮3/4净新均0；基线腊坪研究1、西山乔后2/严格0；无公开新线索",
         "与凤羽/邓川同批查洱源县政府与非遗公开页，按支系逐村记录止点",
         "研究格"),
        ("A", "空白支系补证", "弥渡支系", "midu",
         "轮3/4净新0；基线研究2/严格0；轮3缓存midu 2016稿为足球赛/非遗集市综述未取服饰图",
         "复查弥渡公开非遗/文化馆服饰专稿；不引用未读正文",
         "研究格"),
        ("A", "空白支系补证", "祥云支系", "xiangyun",
         "轮3/4净新0；基线研究1/严格0；轮4祥云4培训+1庙会图均未归支系（原文多民族/少数民族服饰）",
         "查祥云禾甸/米甸白族本支公开馆藏/非遗页；培训/庙会图仅留地域语境",
         "研究格"),
        ("A", "空白支系补证", "漾濞支系", "yangbi",
         "轮3/4净新0；基线研究1/严格0；无公开净新线索",
         "查漾濞县政府/文化馆公开服饰页；按零增支系低优先记录止点",
         "研究格"),
        ("C", "逐图原注与原图补证", "辅仁10件馆藏原征集卡/带尺标正背/无水印原图与脉源公开原件", "dali-yunnan",
         "轮3辅仁254图带水印、采集地/征集人/日期/授权未刊；脉源26图仅260×185预览；形制10件31原照同样缺尺标与征集卡",
         "先争取公开馆藏卡字段/高清公开图；在取得权利前不外传；把博物馆采集地与原件授权列为严格/形制前置",
         "局部形制研究/严格准入/可发布"),
        ("C", "逐图原注与原图补证", "云南网2022赛装/2021王秉秀/凤羽页死链与超时重找公开转载", "dali-yunnan",
         "轮4 seq17/18图URL 404；seq31凤羽页超时；轮3 seq19云南网转中华网超时；2021/2022正文只作文献",
         "用其他公开无登录媒体转载/政府页找原图；找不到不绕TLS/不引未读正文",
         "研究格"),
    ]
    out = []
    for index, (category_code, category, target, branch, why, action, impact) in enumerate(specs, 1):
        row = branch_map.get(branch, {})
        out.append(dict(
            rank=index, category_code=category_code, category=category, target=target,
            branch=branch, branch_name=row.get("name", ""),
            computed_metrics=stat(branch) if branch else "跨支系/来源链",
            why_now=why, next_action=action, gate_impact=impact,
            source_refs="rounds README/search-log/literature; baseline coverage/matrix"))
    return out


def build_form_ranking(form):
    rank_rows = []
    for row in form["item_rows"]:
        unknown = row["unknown_text"]
        score = 0
        reasons = []
        score += row["missing_view_count"] * 2
        if row["missing_view_count"]:
            reasons.append(f"缺视角{row['missing_view_count']}类({row['missing_view_keys']})")
        if row["images"] == 1:
            score += 3
            reasons.append("仅1张原照")
        score += row["unknowns"]
        risk = 0
        if "层属" in unknown or "白色区" in unknown:
            risk += 3
            reasons.append("白色区层属/连接关系关键未知")
        if "支架" in unknown or "魚形" in unknown:
            risk += 2
            reasons.append("支架遮挡/题名特征未证")
        if "不能独立读清" in unknown:
            risk += 2
            reasons.append("馆卡文字(壽/蝶)图像未能读清")
        elif "『壽』" in unknown:
            risk += 1
            reasons.append("『壽』字牌/开口等铭文与内部结构未证")
        if "盘扣" in unknown:
            risk += 1
            reasons.append("盘扣总数/逐对形态未清")
        if "内底" in unknown or "正背垂直" in row["min_evidence_text"]:
            risk += 1
            reasons.append("缺正背垂直/帽口内底照")
        score += risk
        if row["card_type_name"] == "周城型":
            score += 2
            reasons.append("周城型唯一新增盛装围腰登记号")
        if row["group"] == "多角度童帽（馆卡题名）":
            score += 0
        rank_rows.append(dict(row=row, score=score, reasons=reasons))
    rank_rows.sort(key=lambda item: (-item["score"], item["row"]["form_id"]))
    out = []
    for index, item in enumerate(rank_rows, 1):
        row = item["row"]
        out.append(dict(
            form_rank=index, form_id=row["form_id"], accession=row["accession"],
            short_label=row["short_label"], group=row["group"],
            card_type_name=row["card_type_name"], card_usage_text=row["card_usage_text"],
            images=row["images"], cells=row["cells"],
            structure_cells=row["structure_cells"],
            boundary_cells=row["boundary_cells"],
            missing_view_count=row["missing_view_count"],
            missing_view_keys=row["missing_view_keys"],
            unknowns=row["unknowns"], min_evidence=row["min_evidence"],
            priority_score=item["score"], ranking_reason="；".join(item["reasons"]),
            next_action=row["min_evidence_text"]))
    return out


def render_report(out, summary, ledger_rows, baseline_delta, source_rows, lit_rows,
                  branch_rows, claim_audit, gate_checklist, gate_family, priorities,
                  form_rows, form_rank, form):
    figures, image_map = [], []
    def display_jpeg(raw):
        with Image.open(io.BytesIO(raw)) as img:
            img.load()
            display = ImageOps.exif_transpose(img).convert("RGB")
            display.thumbnail((480, 480), Image.Resampling.LANCZOS)
            buffer = io.BytesIO()
            display.save(buffer, format="JPEG", quality=75, optimize=True)
            return buffer.getvalue(), display.size
    for row in ledger_rows:
        repo = LOCAL.parent / "atlas-collection"
        raw = (repo / row["local_path"]).read_bytes()
        display, px = display_jpeg(raw)
        embedded = digest(display)
        caption = "｜".join(str(row[key]) for key in (
            "round", "record_id", "cid", "family_id", "branch", "caption",
            "limits", "dhash64_recomputed", "net_new_research_frame") if row.get(key) not in ("", None))
        figures.append(figure(display, f"{row['round']} · {row['record_id']}", caption))
        image_map.append(dict(
            figure_index=len(image_map) + 1, round=row["round"],
            record_id=row["record_id"], cid=row["cid"], family_id=row["family_id"],
            original_sha256=row["sha256_recomputed"], embedded_sha256=embedded,
            display_px=f"{px[0]}×{px[1]}", local_path=row["local_path"], caption=row["caption"]))
    for row in form["item_rows"]:
        for rid, original in form["originals"].items():
            if original["item"] != row["form_id"]:
                continue
            display, px = display_jpeg(original["bytes"])
            embedded = digest(display)
            caption = "｜".join(str(item) for item in (
                "form-r3", row["form_id"], row["accession"], original["file"],
                original["view_label"], original["sha256"], row["card_usage_text"],
                row["group"]) if item)
            figures.append(figure(display, f"form-r3 · {row['form_id']} · {original['file']}", caption))
            image_map.append(dict(
                figure_index=len(image_map) + 1, round="form-r3",
                record_id=original["record_id"], cid=row["form_id"],
                family_id="FJU-FUREN", original_sha256=original["sha256"],
                embedded_sha256=embedded, display_px=f"{px[0]}×{px[1]}",
                local_path=f"{FORM['repo']}/{FORM['cache']}/originals/{original['file']}",
                caption=f"{row['form_id']} {row['short_label']} {original['file']}"))
    expected_images = len(ledger_rows) + len(form["originals"])
    if len(figures) != expected_images or len(image_map) != expected_images:
        raise ValueError("Report image count mismatch")
    for row in [*ledger_rows]:
        pass
    if len(ledger_rows) != 414 or len(form["originals"]) != 31:
        raise ValueError("Unexpected report image total")
    html = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>白族服饰图谱 · 第三四轮增量并入与形制研究复核</title><style>
*{box-sizing:border-box}
body{max-width:1180px;margin:0 auto;padding:1rem;background:#f8f4ea;color:#232d26;font:16px/1.6 system-ui,sans-serif}
h1,h2{line-height:1.2}h1{font-size:clamp(26px,5vw,44px)}
section{margin:2.2rem 0}.scroll{overflow-x:auto;max-width:100%}
table{width:100%;border-collapse:collapse;font-size:.82rem}
th,td{padding:.45rem;vertical-align:top;text-align:left;border-bottom:1px solid #c6bfae;overflow-wrap:anywhere}
th{background:#dfe8db}td{min-width:3.5rem}
nav{display:flex;flex-wrap:wrap;gap:6px 14px}a{color:#285c53}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:1rem}
figure{margin:0;padding:.55rem;background:#fff;min-width:0;overflow-wrap:anywhere}
img{display:block;width:100%;height:auto;max-height:420px;object-fit:contain}
figcaption{font-size:.78rem;overflow-wrap:anywhere}figcaption p{margin:.3rem 0}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:.6rem;margin:1rem 0}
.kpi div{padding:.7rem;background:#fff;border-left:4px solid #799185}
code{overflow-wrap:anywhere}
</style><body>"""
    html += "<h1>白族服饰图谱 · 第三/四轮增量并入与形制研究复核</h1>"
    html += ("<p>基线固定索引 2bbfd4e/7c31ab4 · 第三轮 atlas-collection@d0790e5（322图/申报24研究格） · "
             "第四轮 atlas-collection@c29304c（92图/申报86研究格） · 辅仁第三轮形制 atlas-form-pilot@25f19b7"
             "（10件/31原照/150内部研究格）。全部图片仅内部研究，严格净增0、可发布净增0；不推送、不联系机构。</p>")
    html += ("<p><nav><a href='#summary'>摘要</a><a href='#baseline'>基线差异</a>"
             "<a href='#matrix'>支系矩阵</a><a href='#claims'>申报格审计</a>"
             "<a href='#gates'>严格/可发布缺项</a><a href='#priorities'>补证排序</a>"
             "<a href='#form'>形制研究排序</a><a href='#gallery'>图版</a></nav></p>")
    def metrics_table(pairs):
        return html_table(["口径", "基线", "第三轮", "第四轮", "并入后/合计"], pairs)
    html += "<section id='summary'><h2>一 · 摘要（多口径分离）</h2>"
    html += metrics_table([
        ("观测记录（基线+两轮图像研究）", "1,228", "+322", "+92", "1,642"),
        ("素材—支系关联", "1,023", "+322", "+92", "1,437"),
        ("去重素材键", "948", "+322", "+92", "1,362"),
        ("同画面复核后索引单位", "924", "+414", "—", "1,338"),
        ("独立画面索引键（按可比kind映射）", "752", "+322", "+92", "1,166"),
        ("研究记录（按素材）", "292", "+322", "+92", "706"),
        ("候选记录", "526", "0", "0", "526"),
        ("严格记录", "18", "0", "0", "18"),
        ("可发布记录", "0", "0", "0", "0"),
        ("矩阵格", "5,429", "+", "+", "5,730（+301键；新研究格383）"),
        ("补缺队列", "3,110", "0", "0", "3,110"),
        ("逐图重算SHA-256/64位dHash唯一", "—", "322 / 322", "92 / 92", "414 / 414（内部重复0）"),
        ("旧基线同SHA命中", "—", "0", "0", "0"),
        ("申报新增研究格", "—", "24", "86", "110（字段直接支持86，待审计24）"),
    ])
    html += ("<p>结论：两轮 414 张原件 SHA-256/64-bit与256-bit dHash 逐图重算一致，未命中旧库同SHA或同dHash；"
             "严格与可发布净增均为0。轮3全部24格字段直接支持；轮4申报86格中63格字段直接支持、23格需结构化或不应拆格，"
             "且32个申报格使用非基线规范词表值。辅仁形制150内部研究格不写入正式矩阵。</p>")
    html += "</section>"
    html += "<section id='baseline'><h2>二 · 与旧基线差异</h2><div class='scroll'>"
    html += html_table(list(baseline_delta[0].keys()),
                       ([row[k] for k in baseline_delta[0]] for row in baseline_delta))
    html += "</div><h3>来源族差异（节选：含净新或文献路线）</h3><div class='scroll'>"
    src_cols = ["round", "family_id", "family_name", "net_new_images", "dedup_old_or_alias",
                "literature_rows", "image_family_new_vs_baseline", "page_new_vs_baseline", "notes"]
    html += html_table(src_cols, ([row[k] for k in src_cols] for row in source_rows))
    html += "</div></section>"
    html += "<section id='matrix'><h2>三 · 各支系矩阵更新</h2><div class='scroll'>"
    branch_cols = ["branch", "name", "catalogue_level", "round3_images", "round4_images",
                   "claims_total", "claims_direct_supported", "claims_unsupported",
                   "claims_noncanonical", "recomputed_new_research_cells",
                   "baseline_research_cells", "updated_research_cells",
                   "updated_research_records", "updated_strict_records",
                   "updated_publishable_records"]
    html += html_table(branch_cols, ([row[k] for k in branch_cols] for row in branch_rows))
    html += "</div><p>矩阵格记录含全部轴展开（含未知/不适用与seen值），故新增研究格383包括86个确认申报格与297个展开格；"
    html += "申报格基线均为未证/键不存在。非规范词表申报格（32）不会自动填入规范对应格（如funeral≠mourning、hat≠head）。</p></section>"
    html += "<section id='claims'><h2>四 · 两轮申报研究格逐项审计（110）</h2><div class='scroll'>"
    claim_cols = ["round", "branch", "axis", "value", "canonical_axis_value",
                  "baseline_state", "direct_field_supported", "support_category",
                  "evidence_note", "recommended_action", "updated_research_count"]
    html += html_table(claim_cols, ([row[k] for k in claim_cols] for row in claim_audit))
    html += "</div></section>"
    html += "<section id='gates'><h2>五 · 严格准入与可发布仍缺条件（逐项）</h2><div class='scroll'>"
    gate_cols = ["gate", "code", "condition", "rule_or_requirement", "baseline_state",
                 "round3_affected", "round4_affected", "form_r3_affected",
                 "records_examples", "next_action"]
    html += html_table(gate_cols, ([row[k] for k in gate_cols] for row in gate_checklist))
    html += "</div><h3>按来源族缺项</h3><div class='scroll'>"
    fam_cols = ["round", "family_id", "images", "person_or_group_images", "object_or_part_images",
                "license_missing_images", "portrait_missing_images", "strict_missing_images",
                "publishable_missing_images", "missing_condition_codes", "next_action"]
    html += html_table(fam_cols, ([row[k] for k in fam_cols] for row in gate_family))
    html += "</div></section>"
    html += "<section id='priorities'><h2>六 · 下一批最有价值补证排序</h2><div class='scroll'>"
    pr_cols = ["rank", "category", "target", "branch", "computed_metrics", "why_now",
               "next_action", "gate_impact"]
    html += html_table(pr_cols, ([row[k] for k in pr_cols] for row in priorities))
    html += "</div></section>"
    html += "<section id='form'><h2>七 · 局部形制研究（辅仁10件）与下一批排序</h2><div class='scroll'>"
    fr_cols = ["form_rank", "form_id", "accession", "short_label", "images", "cells",
               "structure_cells", "boundary_cells", "unknowns", "priority_score",
               "ranking_reason", "next_action"]
    html += html_table(fr_cols, ([row[k] for k in fr_cols] for row in form_rank))
    html += "</div><p>辅仁形制内部研究格150（结构132+边界18）、观察82、像素框280、原照31；"
    html += "正式矩阵格+0、支系归属+0、严格+0、可发布+0；馆卡型名/用途文字只作著录，不作支系或身份证明。</p></section>"
    html += "<section id='gallery'><h2>八 · 逐图核验图版（414轮次图+31形制原照，全部本地内嵌）</h2>"
    html += "<div class='grid'>" + "".join(figures) + "</div></section></body></html>"
    atomic(out / "report.html", html.encode())
    written = ReportImages(out / "report.html").images
    if len(written) != expected_images:
        raise ValueError("Written report lost images")
    if [digest(raw) for raw in written] != [row["embedded_sha256"] for row in image_map]:
        raise ValueError("Written report embedded image hash/order mismatch")
    return image_map, expected_images


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=LOCAL / "build/atlas-index-continuation")
    parser.add_argument("--workspaces", type=Path, default=LOCAL.parent)
    parser.add_argument("--main", type=Path, default=DEFAULT_MAIN)
    parser.add_argument("--docs", type=Path, default=LOCAL / "docs/atlas-rounds-r3r4")
    parser.add_argument("--out", type=Path, default=LOCAL / "build/atlas-rounds-r3r4")
    args = parser.parse_args()
    out = args.out.resolve()
    if not out.is_relative_to((LOCAL / "build").resolve()):
        parser.error("--out must be inside the ignored build directory")
    docs = args.docs.resolve()
    if not docs.is_relative_to(LOCAL):
        parser.error("--docs must be inside the workspace")
    out.mkdir(parents=True, exist_ok=True)
    docs.mkdir(parents=True, exist_ok=True)
    baseline = load_baseline(args.baseline, args.main)
    batches = [load_round(cfg, args.workspaces, baseline) for cfg in ROUNDS]
    form = verify_form(args.workspaces, batches[0])
    matrix_result = compute_matrix(baseline, batches)
    coverage_rows = updated_coverage(baseline, batches, matrix_result)
    branch_rows = branch_update_rows(baseline, batches, matrix_result, coverage_rows)
    ledger_rows = [row for batch in batches for row in batch["ledger"]]
    # Baseline delta table
    combined = matrix_result["combined"]
    combined_counts = count_material(combined)
    baseline_counts = count_material(baseline["observations"])
    for f, value in baseline_counts.items():
        if value != baseline["run"]["counts"][f]:
            raise ValueError(f"Baseline count reproduction failed for {f}")
    def set_count(rows_, key):
        return len({row[key] for row in rows_ if row.get(key)})
    old_assoc = {(row["asset_id"], row["branch"]) for row in baseline["observations"]}
    new_assoc = {(row["asset_id"], row["branch"]) for row in combined}
    old_assets = {row["asset_id"] for row in baseline["observations"]}
    new_assets = {row["asset_id"] for row in combined}
    old_units = {row["view_id"] for row in baseline["observations"]}
    new_units = {row["view_id"] for row in combined}
    old_pics = {row["view_id"] for row in baseline["observations"]
                if row["kind"] in IMAGE_KINDS}
    new_pics = {row["view_id"] for row in combined if row["kind"] in IMAGE_KINDS}
    old_research_cells = sum(1 for row in baseline["matrix"].values() if int(row["research"]) > 0)
    new_research_cells = sum(1 for row in matrix_result["updated_map"].values()
                             if int(row["research"]) > 0)
    old_strict_cells = sum(1 for row in baseline["matrix"].values() if int(row["strict"]) > 0)
    new_strict_cells = sum(1 for row in matrix_result["updated_map"].values()
                           if int(row["strict"]) > 0)
    old_publish_cells = sum(1 for row in baseline["matrix"].values() if int(row["publishable"]) > 0)
    new_publish_cells = sum(1 for row in matrix_result["updated_map"].values()
                            if int(row["publishable"]) > 0)
    baseline_delta = [
        dict(metric="observations", baseline=1228, round3_delta=322, round4_delta=92,
             combined=len(combined), note="基线观察记录+两轮图像研究记录（文献台账另列）"),
        dict(metric="associations(asset_id,branch)", baseline=len(old_assoc),
             round3_delta=322, round4_delta=92, combined=len(new_assoc),
             note="每个新素材键一条关联；空支系保留"),
        dict(metric="unique_assets", baseline=len(old_assets), round3_delta=322,
             round4_delta=92, combined=len(new_assets), note="SHA-256唯一；旧库同SHA命中0"),
        dict(metric="independent_units(view_id)", baseline=len(old_units),
             round3_delta=414, round4_delta=0, combined=len(new_units),
             note="两轮无同画面合并；414新asset各自独立"),
        dict(metric="independent_picture_keys", baseline=len(old_pics),
             round3_delta=322, round4_delta=92, combined=len(new_pics),
             note="按基线kind映射纳入IMAGE_KINDS；原kind见台账"),
        dict(metric="research_records", baseline=292, round3_delta=322, round4_delta=92,
             combined=combined_counts["research"], note="按素材去重口径"),
        dict(metric="candidate_records", baseline=526, round3_delta=0, round4_delta=0,
             combined=combined_counts["candidate"], note="未增候选"),
        dict(metric="strict_records", baseline=18, round3_delta=0, round4_delta=0,
             combined=combined_counts["strict"], note="仍仅金华18"),
        dict(metric="publishable_records", baseline=0, round3_delta=0, round4_delta=0,
             combined=combined_counts["publishable"], note="可发布0"),
        dict(metric="counterevidence_records", baseline=17, round3_delta=0, round4_delta=0,
             combined=combined_counts["counterevidence"], note="未变"),
        dict(metric="excluded_records", baseline=71, round3_delta=0, round4_delta=0,
             combined=combined_counts["excluded"], note="未变"),
        dict(metric="matrix_cells", baseline=5429,
             round3_delta="—", round4_delta="—", combined=len(matrix_result["updated_map"]),
             note=f"键数+{len(matrix_result['updated_map']) - 5429}；研究>0格{old_research_cells}→{new_research_cells}"),
        dict(metric="new_research_cells", baseline=0, round3_delta="—", round4_delta="—",
             combined=len(matrix_result["new_research"]),
             note="基线研究=0或键不存在→更新后研究>0（含86确认申报格+297展开格）"),
        dict(metric="strict_cells", baseline=old_strict_cells, round3_delta=0, round4_delta=0,
             combined=new_strict_cells, note="严格格不变"),
        dict(metric="publishable_cells", baseline=old_publish_cells, round3_delta=0, round4_delta=0,
             combined=new_publish_cells, note="可发布格不变"),
        dict(metric="gap_cells", baseline=3110, round3_delta=0, round4_delta=0,
             combined=len(matrix_result["updated_gaps"]), note="补缺队列不变"),
        dict(metric="source_families_with_images", baseline=len(baseline["old_families"]),
             round3_delta=9, round4_delta=23,
             combined=len(baseline["old_families"] | {row["source_family"] for row in ledger_rows}),
             note="轮3/4图像来源族全部为基线新家族"),
        dict(metric="literature_rows_reported", baseline=sum(1 for r in baseline["observations"]
                                                             if r["kind"] == "literature"),
             round3_delta=15, round4_delta=30,
             combined=sum(1 for r in baseline["observations"] if r["kind"] == "literature") + 45,
             note="文献台账另列；轮4 literature.csv存在列错位，未并入矩阵"),
        dict(metric="form_internal_research_cells", baseline=0, round3_delta=0, round4_delta=0,
             combined=0, note="形制内部格150只记在形制目录，正式矩阵+0"),
    ]
    source_rows = source_diff_rows(batches, baseline)
    lit_rows, lit_misaligned = literature_diff_rows(batches, baseline)
    gate_items = gate_checklist(batches, form, baseline, matrix_result)
    gate_family, zero_routes = gate_rows(batches, form, baseline)
    # Branch gate rows for safe text
    gate_branch = []
    ledger_branch_counts = Counter(row["branch"] or "" for row in ledger_rows)
    for row in branch_rows:
        branch = row["branch"]
        gate_branch.append(dict(
            branch=branch or "（未归支系）", catalogue_level=row["catalogue_level"],
            baseline_strict=row["baseline_strict_records"],
            updated_strict=row["updated_strict_records"],
            updated_research_records=row["updated_research_records"],
            updated_candidate_records=row["updated_candidate_records"],
            updated_publishable_records=row["updated_publishable_records"],
            round3_images=row["round3_images"], round4_images=row["round4_images"],
            strict_delta=row["strict_delta"], publishable_delta=row["publishable_delta"],
            missing_strict_codes="S1|S2|S3|S4|S5|S6" if branch else "S2未归支系；不入正式矩阵",
            missing_publishable_codes="P1|P2|P3|P4",
            note=row["note"]))
    priorities = build_evidence_priorities(batches, branch_rows, baseline, matrix_result)
    form_rank = build_form_ranking(form)
    # Summary
    claim_counts = Counter(row["support_category"] for row in matrix_result["claim_audit"])
    claim_round_support = Counter((row["round"], row["support_category"])
                                  for row in matrix_result["claim_audit"])
    claim_canonical = Counter(row["canonical_axis_value"] for row in matrix_result["claim_audit"])
    old_shape = {key: value for key, value in baseline["run"].items()
                 if key in ("records", "associations", "unique_assets", "independent_units",
                            "independent_picture_keys", "counts", "matrix_cells", "gap_cells")}
    summary = dict(
        baseline=BASELINE, baseline_head=BASELINE_HEAD,
        revisions=dict(round3=ROUNDS[0]["dhash_commit"], round4=ROUNDS[1]["dhash_commit"],
                       form_r3=FORM["dhash_commit"]),
        image_ledger=dict(round3=322, round4=92, total=414,
                          unique_sha=len({r["sha256_recomputed"] for r in ledger_rows}),
                          unique_dhash64=len({r["dhash64_recomputed"] for r in ledger_rows}),
                          old_exact_sha_hits=sum(bool(r["old_exact_sha_match"]) for r in ledger_rows),
                          dhash_hint_le6=sum(r["dhash_hint_le6"] == "yes" for r in ledger_rows),
                          round3_image_delta_blank=batches[0]["delta_blank"],
                          round4_image_delta_blank=batches[1]["delta_blank"],
                          round3_review_join_fallback=batches[0]["join_fallback"],
                          round4_review_join_fallback=batches[1]["join_fallback"],
                          report_embedded_match=dict(round3=322, round4=92)),
        baseline_shape_before=old_shape,
        baseline_shape_after=dict(records=len(combined), associations=len(new_assoc),
                                  unique_assets=len(new_assets), independent_units=len(new_units),
                                  independent_picture_keys=len(new_pics),
                                  counts=combined_counts,
                                  matrix_cells=len(matrix_result["updated_map"]),
                                  gap_cells=len(matrix_result["updated_gaps"])),
        matrix=dict(new_research_cells=len(matrix_result["new_research"]),
                    matrix_key_delta=len(matrix_result["updated_map"]) - 5429,
                    changed_cells=len(matrix_result["changed"]),
                    research_cells_before=old_research_cells,
                    research_cells_after=new_research_cells,
                    strict_cells_before=old_strict_cells, strict_cells_after=new_strict_cells,
                    publishable_cells_before=old_publish_cells,
                    publishable_cells_after=new_publish_cells,
                    new_research_by_axis=dict(Counter(key[1] for key in matrix_result["new_research"])),
                    claims=dict(total=len(matrix_result["claim_audit"]),
                                round3=24, round4=86,
                                baseline_empty_verified=len(matrix_result["claim_audit"]),
                                direct_field_supported=claim_counts["direct_field"],
                                not_direct=len(matrix_result["claim_audit"]) - claim_counts["direct_field"],
                                by_round_direct={
                                    "round3": claim_round_support[("round3", "direct_field")],
                                    "round4": claim_round_support[("round4", "direct_field")]},
                                support_categories=dict(claim_counts),
                                canonical=claim_canonical["yes"],
                                noncanonical=claim_canonical["no"]),
                    claims_with_updated_research=sum(
                        1 for row in matrix_result["claim_audit"]
                        if row["updated_research_count"] > 0)),
        literature=dict(rows=len(lit_rows), round3=15, round4=30,
                        round4_misaligned_columns=lit_misaligned,
                        new_url_vs_baseline=sum(row["new_url_vs_baseline"] == "yes"
                                                for row in lit_rows)),
        sources=dict(rows=len(source_rows), round3=16, round4=29,
                     with_net_new=sum(row["net_new_images"] > 0 for row in source_rows),
                     zero_image_routes=len(zero_routes)),
        form_r3=dict(items=10, originals=31, observations=82, boxes=280,
                     internal_cells=150, structure_cells=132, boundary_cells=18,
                     evidence_tsv_rows=158, boxes_checked=form["box_ok"],
                     formal_delta=form["formal_delta"],
                     branch_claims_nonempty=sum(bool(row["branch_claim"])
                                                for row in form["item_rows"])),
        gates=dict(strict_delta=0, publishable_delta=0,
                   baseline_strict=18, baseline_publishable=0,
                   updated_strict=combined_counts["strict"],
                   updated_publishable=combined_counts["publishable"],
                   strict_checklist_rows=sum(r["gate"] == "strict" for r in gate_items),
                   publishable_checklist_rows=sum(r["gate"] == "publishable"
                                                  for r in gate_items)),
        top_evidence_priorities=[dict(rank=r["rank"], target=r["target"], branch=r["branch"])
                                 for r in priorities[:10]],
        top_form_priorities=[dict(rank=r["form_rank"], accession=r["accession"],
                                  short_label=r["short_label"], score=r["priority_score"])
                             for r in form_rank[:5]],
    )
    # Write safe tables
    ledger_fields = list(ledger_rows[0].keys())
    csv_file(docs / "image-ledger.csv", ledger_fields, ledger_rows)
    csv_file(docs / "baseline-delta.csv", list(baseline_delta[0].keys()), baseline_delta)
    csv_file(docs / "source-diff.csv", list(source_rows[0].keys()), source_rows)
    csv_file(docs / "literature-diff.csv", list(lit_rows[0].keys()), lit_rows)
    csv_file(docs / "branch-matrix-update.csv", list(branch_rows[0].keys()), branch_rows)
    claim_fields = list(matrix_result["claim_audit"][0].keys())
    csv_file(docs / "matrix-claims-audit.csv", claim_fields, matrix_result["claim_audit"])
    delta_fields = ["branch", "axis", "value", "baseline_key_exists", "baseline_state",
                    "updated_state", "baseline_strict", "baseline_candidate", "baseline_research",
                    "baseline_publishable", "baseline_counterevidence", "baseline_excluded",
                    "updated_strict", "updated_candidate", "updated_research",
                    "updated_publishable", "updated_counterevidence", "updated_excluded",
                    "research_delta", "strict_delta", "publishable_delta", "new_key",
                    "new_research_cell", "claimed_by_rounds", "source_round_records"]
    delta_rows = []
    new_research_set = set(matrix_result["new_research"])
    for key in matrix_result["changed"]:
        old = matrix_result["old_map"].get(key)
        new = matrix_result["updated_map"].get(key)
        delta_rows.append(dict(
            branch=key[0], axis=key[1], value=key[2],
            baseline_key_exists="yes" if old else "no",
            baseline_state=old["evidence_state"] if old else "未证（键不在基线）",
            updated_state=new["evidence_state"] if new else "",
            **{f"baseline_{f}": int(old[f]) if old else 0 for f in COUNTS},
            **{f"updated_{f}": int(new[f]) if new else 0 for f in COUNTS},
            research_delta=(int(new["research"]) if new else 0) - (int(old["research"]) if old else 0),
            strict_delta=(int(new["strict"]) if new else 0) - (int(old["strict"]) if old else 0),
            publishable_delta=(int(new["publishable"]) if new else 0) - (int(old["publishable"]) if old else 0),
            new_key="yes" if old is None else "no",
            new_research_cell="yes" if key in new_research_set else "no",
            claimed_by_rounds="|".join(sorted(matrix_result["claims_by_cell"].get(key, []))),
            source_round_records="|".join(sorted(matrix_result["cell_sources"].get(key, [])))))
    csv_file(docs / "matrix-updated-delta.csv", delta_fields, delta_rows)
    csv_file(docs / "gate-checklist.csv", list(gate_items[0].keys()), gate_items)
    csv_file(docs / "gate-by-family.csv", list(gate_family[0].keys()), gate_family)
    csv_file(docs / "gate-by-branch.csv", list(gate_branch[0].keys()), gate_branch)
    form_fields = ["form_id", "accession", "short_label", "label", "group", "object_class",
                   "card_type_name", "card_usage_text", "branch_claim", "images", "observations",
                   "boxes", "cells", "structure_cells", "boundary_cells", "views",
                   "missing_view_keys", "missing_view_count", "unknowns", "min_evidence",
                   "prohibitions", "related_old_study"]
    csv_file(docs / "form-research-summary.csv", form_fields, form["item_rows"])
    csv_file(docs / "next-evidence-priorities.csv", list(priorities[0].keys()), priorities)
    csv_file(docs / "next-form-research.csv", list(form_rank[0].keys()), form_rank)
    image_map, expected_images = render_report(
        out, summary, ledger_rows, baseline_delta, source_rows, lit_rows, branch_rows,
        matrix_result["claim_audit"], gate_items, gate_family, priorities,
        form["item_rows"], form_rank, form)
    csv_file(docs / "report-image-map.csv", list(image_map[0].keys()), image_map)
    summary["report"] = dict(path="build/atlas-rounds-r3r4/report.html",
                             embedded_images=expected_images,
                             ledger_images=len(ledger_rows), form_images=len(form["originals"]))
    json_file(docs / "summary.json", summary)
    # Build manifest with hashes of generated safe text and report
    manifest = {}
    for path in sorted(docs.glob("*")):
        if path.is_file() and path.name != "README.md" and path.name != "offline-qa.json":
            manifest[path.name] = digest(path.read_bytes())
    manifest["report.html"] = digest((out / "report.html").read_bytes())
    json_file(out / "manifest.json", manifest)
    print(json.dumps({k: summary[k] for k in (
        "image_ledger", "matrix", "literature", "sources", "form_r3", "gates")},
        ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
