#!/usr/bin/env python3
"""Build the offline, single-file Furen round-3h form study page and evidence TSV.

Reads only local read-only inputs:
  docs/atlas-furen-form-r3h/observations.json          (safe text, tracked)
  ../atlas-collection @ d0790e5 (docs + cache)        (read-only reference)
  docs/atlas-furen-form-r3/r3b/r3c/r3d/r3e/r3f/r3g/observations.json (read-only, accession dedup check)

Writes:
  docs/atlas-furen-form-r3h/evidence.tsv               (safe text, tracked)
  build/atlas-furen-form-r3h/originals/*.jpg           (image-bearing, ignored)
  build/atlas-furen-form-r3h/crops/*.jpg               (image-bearing, ignored)
  build/atlas-furen-form-r3h/research-page.html        (image-bearing, ignored)
  build/atlas-furen-form-r3h/embedding-verification.txt (ignored, safe text)

No network. No other repository is written. No formal quota/index is modified.
"""
import base64
import csv
import hashlib
import io
import json
import math
import re
import shutil
import subprocess
from html import escape, unescape
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = HERE / "observations.json"
EVIDENCE = HERE / "evidence.tsv"

COLLECTION = ROOT.parent / "atlas-collection"
SOURCE_CACHE = COLLECTION / "evidence/cache/atlas-collection-round3"
SOURCE_ORIGINALS = SOURCE_CACHE / "originals"
SOURCE_PAGES = SOURCE_CACHE / "pages"

OUT = ROOT / "build/atlas-furen-form-r3h"
ORIGINALS = OUT / "originals"
CROPS = OUT / "crops"
REPORT = OUT / "research-page.html"
VERIFY_TXT = OUT / "embedding-verification.txt"

EXPECTED_COLLECTION_COMMIT = "d0790e5"
COLORS = ["c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9", "c10"]


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def plain_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="replace")
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"<[^>]+>", " ", raw)
    return " ".join(unescape(raw).split())


def run_git(repo: Path, *args: str) -> str:
    res = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"git -C {repo} {' '.join(args)} failed: {res.stderr.strip()}")
    return res.stdout


def validate_baselines(study):
    notes = []
    # atlas-collection round-3 commit must be readable and contain the 322 source rows / 177 Furen items
    if not COLLECTION.exists():
        raise RuntimeError("atlas-collection sibling workspace not found")
    head_c = run_git(COLLECTION, "rev-parse", "HEAD").strip()
    notes.append(f"atlas-collection HEAD={head_c}")
    run_git(COLLECTION, "cat-file", "-e", f"{EXPECTED_COLLECTION_COMMIT}^{{commit}}")
    raw_ev = run_git(COLLECTION, "show", f"{EXPECTED_COLLECTION_COMMIT}:docs/atlas-collection-round3/evidence.csv")
    ev_rows = list(csv.DictReader(io.StringIO(raw_ev.lstrip("\ufeff"))))
    ev_by_key = {(r["item_no"], r["sha256"]): r for r in ev_rows if r.get("item_no")}
    raw_delta = run_git(COLLECTION, "show", f"{EXPECTED_COLLECTION_COMMIT}:docs/atlas-collection-round3/image-delta.csv")
    delta_rows = list(csv.DictReader(io.StringIO(raw_delta.lstrip("\ufeff"))))
    delta_sha = {r["sha256"] for r in delta_rows}
    raw_cards = run_git(COLLECTION, "show", f"{EXPECTED_COLLECTION_COMMIT}:docs/atlas-collection-round3/README.md")
    assert "322" in raw_cards and "177" in raw_cards, "round-3 README baseline check failed"
    furen_items = {r["item_no"] for r in ev_rows if r.get("source_family") == "FJU-FUREN"}
    assert len(furen_items) == 177, len(furen_items)
    # accession dedup against r3/r3b/r3c/r3d/r3e/r3f/r3g (read-only)
    studied = set()
    for suffix in ("r3", "r3b", "r3c", "r3d", "r3e", "r3f", "r3g"):
        old = json.loads((ROOT / f"docs/atlas-furen-form-{suffix}/observations.json").read_text(encoding="utf-8"))
        studied |= {it["accession"] for it in old["items"]}
    assert len(studied) == 125, len(studied)
    assert set(study["meta"]["selection_crosscheck"]["studied_accessions"]) == studied
    current = {it["accession"] for it in study["items"]}
    assert not (current & studied), sorted(current & studied)
    assert len(current) == len(study["items"])
    assert current <= furen_items, sorted(current - furen_items)
    remaining = furen_items - studied
    assert len(remaining) == 52, len(remaining)
    assert current == remaining, (sorted(remaining - current), sorted(current - remaining))
    assert set(study["meta"]["selection_crosscheck"]["remaining_after_study"]) == remaining
    notes.append(f"accession dedup: {len(studied)} studied r3/r3b/r3c/r3d/r3e/r3f/r3g avoided; {len(current)} selected = all remaining of {len(furen_items)} Furen items")

    n_images = 0
    for item in study["items"]:
        # card text versus snapshot
        snapshot = SOURCE_PAGES / f"f{item['accession']}.html"
        assert snapshot.exists(), f"missing snapshot {snapshot}"
        text = plain_text(snapshot)
        fields = item["card"]["fields"]
        for key, value in fields.items():
            if value:
                assert " ".join(value.split()) in text, (item["accession"], key, "card field mismatch")
        for key in item["card"]["blank_fields"]:
            assert fields[key] == "", (item["accession"], key, "expected blank")
        dims = item["card"]["dimensions"]
        for label, value in (("長", dims["length_cm"]), ("寬", dims["width_cm"]), ("高", dims["height_cm"])):
            assert re.search(rf"{label}\s*:\s*{re.escape(value)}\b", text), (
                item["accession"], label, "card dims mismatch")
        assert "單位：公分" in text
        assert item["card"]["page_url"] in text or item["accession"] in text
        # description quotes used by observations must be exact segments of card description
        desc = fields["藏品簡述"]
        for obs in item["observations"]:
            q = obs.get("card_text_quote", "")
            if q:
                for seg in q.split("…"):
                    seg = seg.strip()
                    if len(seg) >= 2:
                        assert seg in desc, (item["accession"], obs["key"], seg, "quote not in card desc")
        # images
        files_in_item = {im["file"] for im in item["images"]}
        for im in item["images"]:
            n_images += 1
            src = SOURCE_ORIGINALS / im["file"]
            assert src.exists(), f"missing source original {src}"
            raw = src.read_bytes()
            assert sha(raw) == im["sha256"], (im["file"], "sha mismatch vs observations")
            assert im["sha256"] in delta_sha, (im["file"], "sha not in d0790e5 image-delta")
            row = ev_by_key.get((item["accession"], im["sha256"]))
            assert row is not None, (item["accession"], im["sha256"], "missing in d0790e5 evidence.csv")
            assert row["local_path"].endswith(im["file"])
            assert row["strict_delta"] == "0" and row["publishable_delta"] == "0"
            with Image.open(io.BytesIO(raw)) as pil:
                pil.load()
                assert pil.size == (im["width"], im["height"]), (im["file"], "dims mismatch")
                assert pil.format == "JPEG"
            # local ignored copy
            dst = ORIGINALS / im["file"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists() or sha(dst.read_bytes()) != im["sha256"]:
                shutil.copy2(src, dst)
            assert sha(dst.read_bytes()) == im["sha256"]
        # boxes
        for obs in item["observations"]:
            assert obs["boxes"], (item["id"], obs["key"], "empty boxes")
            for b in obs["boxes"]:
                assert b["file"] in files_in_item, (item["id"], obs["key"], b["file"], "unknown file")
                meta = next(im for im in item["images"] if im["file"] == b["file"])
                x0, y0, x1, y1 = b["px"]
                assert 0 <= x0 < x1 <= meta["width"], (item["id"], obs["key"], b)
                assert 0 <= y0 < y1 <= meta["height"], (item["id"], obs["key"], b)
        notes.append(
            f"{item['id']} {item['accession']}: card text + {len(item['images'])} images + "
            f"{len(item['observations'])} observations/boxes verified")
    notes.insert(0, f"validated {len(study['items'])} items / {n_images} images")
    return notes


def crop_box(meta, box, pad=12):
    w, h = meta["width"], meta["height"]
    x0, y0, x1, y1 = box
    cx0, cy0 = max(0, x0 - pad), max(0, y0 - pad)
    cx1, cy1 = min(w, x1 + pad), min(h, y1 + pad)
    raw = (ORIGINALS / meta["file"]).read_bytes()
    with Image.open(io.BytesIO(raw)) as im:
        im = im.convert("RGB")
        crop = im.crop((cx0, cy0, cx1, cy1))
        long_side = max(crop.size)
        scale = 1.0
        if long_side > 480:
            scale = 480 / long_side
            crop = crop.resize((max(1, int(crop.width * scale)), max(1, int(crop.height * scale))), Image.LANCZOS)
        elif long_side < 320:
            scale = math.ceil(320 / long_side)
            crop = crop.resize((crop.width * scale, crop.height * scale), Image.LANCZOS)
        buf = io.BytesIO()
        crop.save(buf, format="JPEG", quality=80, optimize=True)
        return buf.getvalue(), scale, (cx0, cy0, cx1, cy1)


def build_crops(study):
    CROPS.mkdir(parents=True, exist_ok=True)
    for old in CROPS.glob("*.jpg"):
        old.unlink()
    crops = {}
    for item in study["items"]:
        meta_by_file = {im["file"]: im for im in item["images"]}
        for obs in item["observations"]:
            for idx, b in enumerate(obs["boxes"], start=1):
                meta = meta_by_file[b["file"]]
                raw, scale, crop_px = crop_box(meta, b["px"])
                name = f"{item['id']}-{obs['num']:02d}-{idx:02d}.jpg"
                (CROPS / name).write_bytes(raw)
                crops[(item["id"], obs["num"], idx)] = {
                    "name": name, "bytes": raw, "sha256": sha(raw),
                    "scale": scale, "crop_px": crop_px,
                    "source_file": b["file"], "source_view": b["view"], "box_px": b["px"],
                }
    return crops


def pct_style(meta, box):
    w, h = meta["width"], meta["height"]
    x0, y0, x1, y1 = box
    return (f"left:{x0 / w * 100:.2f}%;top:{y0 / h * 100:.2f}%;"
            f"width:{(x1 - x0) / w * 100:.2f}%;height:{(y1 - y0) / h * 100:.2f}%")


def data_uri(raw: bytes) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")


def clean(value) -> str:
    return " ".join(str(value).split())


def evidence_rows(study):
    rows = []

    meta = study["meta"]
    base = dict(item="ALL", accession="", object_class="", card_type_name="", card_usage_text="",
                branch_claim="", grid_group="", grid_part="", grid_views="", source_ref="",
                pixel_boxes="", observation="", color_pattern="", card_text_quote="",
                card_relation="", evidence_class="", limits="", followup="")

    def add(**kwargs):
        base_in = kwargs.pop("_base", base)
        merged = dict(base_in)
        merged.update(kwargs)
        rows.append({k: clean(v) for k, v in merged.items()})
    add(id="ALL-scope", kind="范围与边界", category="研究范围",
        source_ref=f"atlas-collection@{EXPECTED_COLLECTION_COMMIT}; docs/atlas-furen-form-r3,r3b,r3c,r3d,r3e,r3f,r3g (read-only)",
        locator="docs/atlas-furen-form-r3h/README.md",
        observation=" ".join([meta["scope_note"], meta["selection_note"], meta["quota_note"], meta["license_note"], meta["identity_note"]]),
        evidence_class="研究范围声明", limits="非正式图鉴；内部研究；不改配额；不上传不推送。", _base=base)
    add(id="ALL-rules", kind="度量口径", category="度量", source_ref="observations.json meta.measurement_rules",
        locator="00-standards/13-proportion-sheet.md",
        observation=" ".join(f"{r['label']}：{r['rule']}" for r in meta["measurement_rules"]),
        evidence_class="口径声明", limits="绝对尺寸估算项 0；像素—厘米换算项 0；年龄/婚况推断 0。", _base=base)
    add(id="ALL-prohibitions", kind="禁推项", category="边界",
        source_ref="任务边界 + 本批核验", locator="observations.json meta.global_prohibitions",
        observation=" ".join(meta["global_prohibitions"]),
        evidence_class="研究边界", limits="全局适用", _base=base)
    add(id="ALL-min-evidence", kind="最少补证", category="补证",
        source_ref="observations.json meta.global_min_evidence", locator="observations.json meta.global_min_evidence",
        observation=" ".join(meta["global_min_evidence"]),
        evidence_class="补证清单", limits="补证前仅标照片可见颜色、纹样与结构位置。", _base=base)
    add(id="ALL-selection", kind="登记号排重", category="只读校核",
        source_ref="docs/atlas-furen-form-r3/r3b/r3c/r3d/r3e/r3f/r3g/observations.json（只读）",
        locator="observations.json meta.selection_crosscheck",
        observation=meta["selection_crosscheck"]["note"],
        evidence_class="登记号排重记录（只读读取旧账 observations，未改旧账）",
        limits=f"已研究 {len(meta['selection_crosscheck']['studied_accessions'])} 个登记号全部避开；本轮 52 个登记号（全部剩余 52 件）未写入任何正式索引。", _base=base)
    add(id="ALL-review", kind="复核记录", category="复核", source_ref="build_report.py 自动断言 + 逐框裁切",
        locator="observations.json meta.review_checks",
        observation=" ".join(f"{c['id']}｜{c['check']}：{c['status']}—{c['detail']}" for c in meta["review_checks"]),
        evidence_class="逐项复核", limits="离线浏览器验收见 offline-qa.json。", _base=base)

    for item in study["items"]:
        dims = item["card"]["dimensions"]
        common = dict(item=item["id"], accession=item["accession"], object_class=item["object_class"],
                      card_type_name=item["card_type_name"], card_usage_text=item["card_usage_text"],
                      branch_claim=item["branch_claim"])
        add(id=f"{item['id']}-card", kind="馆卡著录", category="题名/类别/使用地/族群/使用时间",
            source_ref=f"FJU-FUREN {item['card']['page_url']}", locator=item["card"]["snapshot"],
            observation=("；".join(
                f"{k}：{v if v else '（空白）'}" for k, v in item["card"]["fields"].items())),
            card_text_quote=item["card"]["fields"]["藏品簡述"] or "（藏品簡述欄空白）",
            card_relation=item["card"]["text_note"] + " " + item["card"]["extra_note"],
            evidence_class="馆卡文字（馆方著录；非照片复核，不作支系或身份证明）",
            limits=item["identity_note"], followup=meta["global_min_evidence"][0], _base=common)
        add(id=f"{item['id']}-dimensions", kind="馆卡尺寸", category="度量",
            source_ref=f"FJU-FUREN {item['card']['page_url']}", locator=item["card"]["snapshot"],
            observation=f"馆卡著录原文：{dims['raw']}",
            card_text_quote=dims["raw"],
            card_relation="只照录馆卡尺寸；测点/测量状态未著录，未映射到像素、未换算、未估算实物尺寸。",
            evidence_class="馆卡尺寸（测点/测量状态未著录，未换算像素）",
            limits="绝对尺寸估算项 0；不得当作本图实测或人体/头围比例。",
            followup=meta["global_min_evidence"][1], _base=common)
        vc = item["view_coverage"]
        add(id=f"{item['id']}-views", kind="视角覆盖", category="正/侧/背/局部",
            source_ref="图廊文件名 + 逐图可见面核对", locator="observations.json view_coverage",
            observation=f"正面：{vc['front']} 侧面：{vc['side']} 背面：{vc['back']} 局部/细节：{vc['detail']}",
            evidence_class="视角覆盖与缺图登记", limits="缺图视角不补画、不推断；无视角代码者按可见面描述。",
            followup=item["min_evidence"][0], _base=common)
        for obs in item["observations"]:
            boxes = "; ".join(f"{b['file']} [{b['px'][0]},{b['px'][1]},{b['px'][2]},{b['px'][3]}] ({b['view']})"
                              for b in obs["boxes"])
            add(id=f"{item['id']}-{obs['num']:02d}", kind="原照可见", category=obs["category"],
                grid_group=obs["grid"]["group"], grid_part=obs["grid"]["part"],
                grid_views="/".join(obs["grid"]["views"]),
                source_ref="; ".join(sorted({b["file"] for b in obs["boxes"]})),
                locator="像素框 [x0,y0,x1,y1]：" + boxes,
                pixel_boxes=boxes,
                observation=obs["observation"],
                color_pattern=obs["color_pattern"],
                card_text_quote=obs["card_text_quote"],
                card_relation=obs["card_relation"],
                evidence_class=obs["evidence_class"],
                limits=obs["limits"], followup=obs["followup"], _base=common)
        add(id=f"{item['id']}-unknowns", kind="未知值", category="未知项",
            source_ref="本批核验", locator="observations.json unknowns",
            observation="；".join(item["unknowns"]),
            evidence_class="未知项登记", limits="未知项在补证前保持空白或标待证，不猜测。",
            followup=item["min_evidence"][0], _base=common)
        add(id=f"{item['id']}-min-evidence", kind="最少补证", category="补证",
            source_ref="本批核验", locator="observations.json min_evidence",
            observation="；".join(item["min_evidence"]),
            evidence_class="补证清单", limits="按最少必要项列出。", followup="", _base=common)
        add(id=f"{item['id']}-prohibitions", kind="禁推项", category="边界",
            source_ref="本批核验", locator="observations.json prohibitions",
            observation="；".join(item["prohibitions"]),
            evidence_class="绘图/描述禁推", limits="必须遵守。", followup="", _base=common)
        add(id=f"{item['id']}-review", kind="复核记录", category="逐项复核",
            source_ref="build_report.py 自动断言 + 人工叠图", locator="observations.json review_notes",
            observation="；".join(item["review_notes"]),
            evidence_class="逐项复核", limits="馆方底片是否镜像仍未知。", followup="", _base=common)
    return rows


EVIDENCE_COLUMNS = [
    "id", "item", "accession", "object_class", "card_type_name", "card_usage_text",
    "branch_claim", "kind", "category", "grid_group", "grid_part", "grid_views",
    "source_ref", "locator", "pixel_boxes", "observation", "color_pattern",
    "card_text_quote", "card_relation", "evidence_class", "limits", "followup",
]


def write_evidence(rows):
    with EVIDENCE.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=EVIDENCE_COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in EVIDENCE_COLUMNS})


def render_table(headers, body, cls=""):
    head = "".join(f"<th>{escape(str(h))}</th>" for h in headers)
    rows = "".join(
        "<tr>" + "".join(f"<td>{escape(str(cell))}</td>" for cell in row) + "</tr>"
        for row in body
    )
    return (f'<div class="table-wrap {cls}" tabindex="0" role="region" aria-label="数据表">'
            f'<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>')


def compute_stats(study, crops):
    items = study["items"]
    n_images = sum(len(i["images"]) for i in items)
    n_obs = sum(len(i["observations"]) for i in items)
    n_boxes = sum(len(o["boxes"]) for i in items for o in i["observations"])
    cells = set()
    for it in items:
        for o in it["observations"]:
            for v in o["grid"]["views"]:
                cells.add((o["grid"]["group"], o["grid"]["part"], v))
    groups = {}
    for it in items:
        g = groups.setdefault(it["group"], {"items": [], "images": 0, "obs": 0, "boxes": 0, "parts": set(), "views": set(), "cells": set()})
        g["items"].append(it)
        g["images"] += len(it["images"])
        g["obs"] += len(it["observations"])
        g["boxes"] += sum(len(o["boxes"]) for o in it["observations"])
        for o in it["observations"]:
            g["parts"].add(o["grid"]["part"])
            for v in o["grid"]["views"]:
                g["views"].add(v)
                g["cells"].add((o["grid"]["part"], v))
    return {
        "items": len(items), "images": n_images, "crops": len(crops), "embedded": n_images + len(crops),
        "observations": n_obs, "boxes": n_boxes, "grid_cells": len(cells),
        "groups": groups,
    }


def render_item(item, crops):
    ident = item["id"]
    meta_by_file = {im["file"]: im for im in item["images"]}
    chips = "".join(
        f'<button type="button" class="ann-chip {COLORS[(o["num"] - 1) % len(COLORS)]} active" '
        f'data-item="{escape(ident)}" data-ann="{o["num"]}" aria-pressed="true">'
        f'<span class="swatch"></span>{o["num"]} {escape(o["category"])}</button>'
        for o in item["observations"]
    )
    # image stages: boxes grouped by file
    boxes_by_file = {im["file"]: [] for im in item["images"]}
    for o in item["observations"]:
        for b in o["boxes"]:
            boxes_by_file[b["file"]].append((o, b))
    panels = []
    for im in item["images"]:
        raw = (ORIGINALS / im["file"]).read_bytes()
        boxes_html = "".join(
            f'<div class="ann-box {COLORS[(o["num"] - 1) % len(COLORS)]}" data-item="{escape(ident)}" '
            f'data-ann="{o["num"]}" style="{pct_style(meta_by_file[im["file"]], b["px"])}" '
            f'title="{o["num"]} {escape(o["category"])} · px {b["px"]}">'
            f'<span class="ann-num">{o["num"]}</span></div>'
            for o, b in boxes_by_file[im["file"]]
        )
        panels.append(f"""<figure class="view-panel">
<div class="stage-wrap"><div class="img-stage" data-file="{escape(im['file'])}">
<img id="{escape(ident)}-{escape(im['file'].replace('.jpg', ''))}" src="{data_uri(raw)}" alt="{escape(ident)} {escape(im['view_label'])} 原照 {escape(im['file'])}" width="{im['width']}" height="{im['height']}">
{boxes_html}
</div></div>
<figcaption><b>{escape(im['view_label'])}</b> · <code>{escape(im['file'])}</code> · {im['width']}×{im['height']} px · <code>{im['sha256'][:12]}…</code><span>{escape(im['view_basis'])}</span><span>{escape(im['media_filename'])}</span></figcaption>
</figure>""")

    obs_html = []
    for o in item["observations"]:
        color = COLORS[(o["num"] - 1) % len(COLORS)]
        zooms = []
        for idx, b in enumerate(o["boxes"], start=1):
            c = crops[(ident, o["num"], idx)]
            zooms.append(f"""<figure class="zoom">
<img id="{escape(ident)}-{o['num']:02d}-{idx:02d}-zoom" src="{data_uri(c['bytes'])}" alt="{escape(ident)} {escape(o['category'])} 局部放大 {idx}">
<figcaption>{escape(b['view'])} · px [{b['px'][0]},{b['px'][1]},{b['px'][2]},{b['px'][3]}] · {c['scale']:.2f}×</figcaption>
</figure>""")
        card_quote_html = (f"<div><dt>馆卡原文（另列）</dt><dd>{escape(o['card_text_quote'])}</dd></div>"
                           if o["card_text_quote"] else "")
        obs_html.append(f"""<article class="obs-row" data-item="{escape(ident)}" data-ann="{o['num']}">
<header class="obs-head"><span class="obs-num {color}">{o['num']}</span>
<h4>{escape(o['category'])}</h4>
<span class="tag">照片可见</span>
<span class="tag grid-tag">{escape(o['grid']['group'])} / {escape(o['grid']['part'])} / {escape('/'.join(o['grid']['views']))}</span></header>
<div class="zoom-grid">{''.join(zooms)}</div>
<dl class="obs-text">
<div><dt>原照可见</dt><dd>{escape(o['observation'])}</dd></div>
<div><dt>可见颜色/纹样</dt><dd>{escape(o['color_pattern']) or '（未记录）'}</dd></div>
<div><dt>馆卡文字对照</dt><dd>{escape(o['card_relation']) or '（无）'}</dd></div>
{card_quote_html}
<div><dt>证据类别</dt><dd>{escape(o['evidence_class'])}</dd></div>
<div><dt>边界 / 禁推</dt><dd>{escape(o['limits'])}</dd></div>
{f'<div><dt>补证</dt><dd>{escape(o["followup"])}</dd></div>' if o['followup'] else ''}
</dl>
</article>""")

    fields_rows = "".join(
        f"<tr><th>{escape(k)}</th><td>{escape(v) if v else '（空白）'}</td></tr>"
        for k, v in item["card"]["fields"].items()
    )
    dims = item["card"]["dimensions"]
    vc = item["view_coverage"]
    view_rows = "".join(
        f"<tr><th>{escape(k)}</th><td>{escape(v)}</td></tr>"
        for k, v in (("正面", vc["front"]), ("侧面", vc["side"]), ("背面", vc["back"]), ("局部/细节", vc["detail"]))
    )
    badges = []
    if item["card_type_name"]:
        badges.append(f'<span class="badge card-badge">馆卡型名（非支系证明）：{escape(item["card_type_name"])}</span>')
    if item["card_usage_text"]:
        badges.append(f'<span class="badge card-badge">馆卡用途文字（非身份证明）：{escape(item["card_usage_text"])}</span>')
    badges.append('<span class="badge safe-badge">支系归属：未归（馆卡型名不作证明）</span>')
    return f"""<section class="item" id="{escape(ident)}" data-item="{escape(ident)}">
<header class="item-head">
<p class="eyebrow">{escape(ident)} · 登錄編號 {escape(item['accession'])}</p>
<h3>{escape(item['label'])}</h3>
<p class="badges">{''.join(badges)}</p>
<p class="identity-note">{escape(item['identity_note'])}</p>
<p class="related-note">{escape(item.get('related_old_study', ''))}</p>
</header>
<div class="item-tools">
<button type="button" class="mini" data-action="all-on">全部显示</button>
<button type="button" class="mini" data-action="all-off">全部隐藏</button>
<p class="tool-hint">编号按钮可逐条切换像素框与观察行；全部框均编号并落在原图内。</p>
</div>
<div class="chip-row" role="group" aria-label="{escape(ident)} 观察编号">{chips}</div>
<section class="card-block">
<h4>馆卡文字（馆方著录，另列；非照片复核，不作支系或身份证明）</h4>
<div class="table-wrap"><table class="card-table"><tbody>{fields_rows}
<tr><th>尺寸（原文）</th><td>{escape(item['card']['dimensions']['raw'])}</td></tr>
<tr><th>館藏頁 URL（仅文字）</th><td><code>{escape(item['card']['page_url'])}</code></td></tr>
<tr><th>本地快照（只读来源）</th><td><code>{escape(item['card']['snapshot'])}</code></td></tr>
<tr><th>馆卡说明</th><td>{escape(item['card']['text_note'])} {escape(item['card']['extra_note'])}</td></tr>
</tbody></table></div>
</section>
<section class="views-block">
<h4>逐件视角覆盖</h4>
<div class="table-wrap"><table class="view-coverage"><tbody>{view_rows}</tbody></table></div>
</section>
<section class="stages-block">
<h4>原照与像素框（{len(item['images'])} 图 / {sum(len(o['boxes']) for o in item['observations'])} 个框）</h4>
<div class="stages">{''.join(panels)}</div>
</section>
<section class="obs-block">
<h4>逐项观察（照片可见与馆卡文字分列）</h4>
{''.join(obs_html)}
</section>
</section>"""


def build_html(study, evidence_rows_list, crops, stats, validation_notes):
    meta = study["meta"]
    # summary tables
    item_summary = []
    for it in study["items"]:
        item_summary.append([
            it["id"], it["accession"], it["object_class"], it["card_type_name"] or "（无）",
            it["card_usage_text"] or "（无）", len(it["images"]), len(it["observations"]),
            sum(len(o["boxes"]) for o in it["observations"]),
            it["card_type_name"] and "仅馆卡文字，不作支系证明" or "仅馆卡题名，不作身份证明",
        ])
    group_rows = []
    for g, d in stats["groups"].items():
        group_rows.append([
            g, "、".join(it["accession"] for it in d["items"]), len(d["items"]), d["images"],
            d["obs"], d["boxes"], len(d["parts"]), len(d["views"]), len(d["cells"]),
        ])
    grid_rows = []
    seen = {}
    for it in study["items"]:
        for o in it["observations"]:
            for v in o["grid"]["views"]:
                key = (o["grid"]["group"], o["grid"]["part"], v)
                seen.setdefault(key, {"items": [], "obs": 0, "boxes": 0})
                if it["accession"] not in seen[key]["items"]:
                    seen[key]["items"].append(it["accession"])
                seen[key]["obs"] += 1
                seen[key]["boxes"] += len(o["boxes"])
    for (g, p, v), d in seen.items():
        grid_rows.append([g, p, v, "、".join(d["items"]), d["obs"], d["boxes"]])
    grid_table = render_table(["研究组", "部件", "视角", "涉及登记号", "观察条数", "像素框数"], grid_rows)
    group_table = render_table(["研究组", "登记号", "件数", "原图", "观察条", "像素框", "部件类", "视角类", "格数（部件×视角）"], group_rows)
    item_table = render_table(["编号", "登錄編號", "器类", "馆卡型名", "馆卡用途文字", "原图", "观察", "像素框", "支系/身份口径"], item_summary)

    # evidence table (show all rows)
    ev_table_rows = [[r.get(k, "") for k in ("id", "item", "kind", "category", "grid_group", "grid_part",
                                              "grid_views", "observation", "card_text_quote", "evidence_class", "limits")]
                     for r in evidence_rows_list]
    evidence_table = render_table(["id", "item", "类型", "类别", "研究组", "部件", "视角",
                                   "观察/著录", "馆卡原文（另列）", "证据类别", "边界"], ev_table_rows,
                                  cls="evidence-table")

    boundaries = "".join(f"<li>{escape(x)}</li>" for x in meta["global_prohibitions"])
    rules = "".join(f"<li><b>{escape(r['label'])}：</b>{escape(r['rule'])}</li>" for r in meta["measurement_rules"])
    min_ev = "".join(f"<li>{escape(x)}</li>" for x in meta["global_min_evidence"])
    checks = "".join(
        f"<li><b>{escape(c['id'])}｜{escape(c['check'])}：</b>{escape(c['status'])}—{escape(c['detail'])}</li>"
        for c in meta["review_checks"])
    val_items = "".join(f"<li>{escape(x)}</li>" for x in validation_notes)

    css = """
:root{--bg:#f5f2ec;--card:#fff;--ink:#1e2430;--muted:#5a6373;--line:#d8d2c6;--accent:#6d3b2e;--safe:#1f5c3a;--warn:#8a4b1c}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,"PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif}
header.page,main{max-width:1280px;margin:0 auto;padding:18px}
header.page{background:#2a2520;color:#fff;max-width:none;padding:24px max(18px,calc((100vw - 1244px)/2))}
header.page h1{margin:0 0 8px;font-size:26px;line-height:1.3}
header.page p{margin:4px 0;color:#e7ddd0;font-size:13px}
.meta-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:10px;margin-top:12px}
.meta-grid>*{min-width:0}
.meta-box{background:#fff;border:1px solid var(--line);border-radius:8px;padding:12px 14px;min-width:0;max-width:100%}
.meta-box h2{font-size:17px;margin:0 0 8px;color:var(--accent)}
.meta-box p,.meta-box li{font-size:13px}
.meta-box ul{margin:6px 0 0;padding-left:20px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin:12px 0}
.stat{background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px}
.stat b{display:block;font-size:22px;color:var(--accent)}
.stat span{font-size:12px;color:var(--muted)}
.table-wrap{overflow-x:auto;width:100%;max-width:100%;min-width:0;border:1px solid var(--line);border-radius:6px;background:#fff}
code{word-break:break-all}
.eyebrow,.identity-note,.related-note,.badges,.grid-tag,.obs-text dd,
.meta-box p,.meta-box li,.view-panel figcaption,.card-table td,.obs-text dt{overflow-wrap:anywhere;word-break:break-word}
table{border-collapse:collapse;width:100%;font-size:12.5px}
th,td{border-bottom:1px solid #ebe6dc;border-right:1px solid #f0ebe2;padding:6px 8px;text-align:left;vertical-align:top}
th{background:#fbf8f2;font-weight:600;white-space:nowrap}
.card-block{background:#fbf6ea;border:1px solid #e2d4b7;border-radius:8px;padding:12px;margin:12px 0}
.card-block h4{margin:0 0 8px;color:#6d3b2e;font-size:15px}
.card-table th{width:170px;color:#5b4a36}
.item{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;margin:20px 0;box-shadow:0 1px 2px rgba(0,0,0,.04);min-width:0;max-width:100%}
.item-head h3{margin:2px 0 8px;font-size:20px;line-height:1.35}
.eyebrow{margin:0;color:var(--accent);font-size:12px;font-weight:700;letter-spacing:.03em}
.badges{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
.badge{display:inline-block;border-radius:999px;padding:3px 10px;font-size:12px;border:1px solid}
.card-badge{background:#fbf6ea;border-color:#d8c7a8;color:#5b4630}
.safe-badge{background:#eef6f0;border-color:#b9d7c3;color:var(--safe)}
.identity-note,.related-note{font-size:13px;color:var(--muted);margin:6px 0}
.related-note{border-left:3px solid #d8c7a8;padding-left:8px}
.item-tools{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:10px 0}
.mini{border:1px solid var(--line);background:#fff;border-radius:6px;padding:5px 10px;cursor:pointer;font-size:12px}
.mini:hover{background:#f3eee4}
.tool-hint{font-size:12px;color:var(--muted);margin:0}
.chip-row{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px}
.ann-chip{display:inline-flex;align-items:center;gap:5px;border:1px solid var(--line);background:#fff;border-radius:999px;padding:4px 10px;cursor:pointer;font-size:12px}
.ann-chip .swatch{width:10px;height:10px;border-radius:50%;display:inline-block;background:#bbb}
.ann-chip.active{box-shadow:0 0 0 2px rgba(109,59,46,.25);font-weight:600}
.ann-chip:not(.active){opacity:.45}
.ann-chip.c1 .swatch,.obs-num.c1,.ann-box.c1{border-color:#d62728}
.ann-chip.c1 .swatch,.obs-num.c1{background:#d62728}
.ann-chip.c2 .swatch,.obs-num.c2{background:#1a8f3c}.ann-box.c2{border-color:#1a8f3c}
.ann-chip.c3 .swatch,.obs-num.c3{background:#1f5fbf}.ann-box.c3{border-color:#1f5fbf}
.ann-chip.c4 .swatch,.obs-num.c4{background:#d97706}.ann-box.c4{border-color:#d97706}
.ann-chip.c5 .swatch,.obs-num.c5{background:#7e22ce}.ann-box.c5{border-color:#7e22ce}
.ann-chip.c6 .swatch,.obs-num.c6{background:#0e8a8a}.ann-box.c6{border-color:#0e8a8a}
.ann-chip.c7 .swatch,.obs-num.c7{background:#c0266b}.ann-box.c7{border-color:#c0266b}
.ann-chip.c8 .swatch,.obs-num.c8{background:#6b7280}.ann-box.c8{border-color:#6b7280}
.ann-chip.c9 .swatch,.obs-num.c9{background:#4d7c0f}.ann-box.c9{border-color:#4d7c0f}
.ann-chip.c10 .swatch,.obs-num.c10{background:#0f766e}.ann-box.c10{border-color:#0f766e}
.stages{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px}
.view-panel{margin:0;border:1px solid var(--line);border-radius:8px;padding:8px;background:#fff;min-width:0;max-width:100%}
.stage-wrap{width:100%;max-width:100%;overflow:hidden;background:#eef0f2;border-radius:4px}
.img-stage{position:relative;display:inline-block;max-width:100%;line-height:0}
.img-stage img{display:block;max-width:100%;height:auto}
.ann-box{position:absolute;border:3px solid #d62728;background:rgba(214,39,40,.08);pointer-events:none;box-sizing:border-box}
.ann-box.off{display:none}
.ann-num{position:absolute;left:-2px;top:-2px;background:#111;color:#fff;font-size:11px;line-height:16px;padding:0 4px;border-radius:0 0 4px 0}
.view-panel figcaption{font-size:11.5px;color:var(--muted);margin-top:6px;line-height:1.45}
.view-panel figcaption span{display:block}
.views-block,.stages-block,.obs-block{margin-top:14px}
.views-block h4,.stages-block h4,.obs-block h4{margin:0 0 8px;font-size:15px}
.view-coverage th{width:110px}
.obs-row{border:1px solid var(--line);border-radius:8px;padding:10px;margin:10px 0;background:#fff;min-width:0;max-width:100%}
.obs-row.dim{opacity:.35}
.obs-head{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.obs-head h4{margin:0;font-size:15px}
.obs-num{display:inline-flex;align-items:center;justify-content:center;min-width:24px;height:24px;border-radius:50%;color:#fff;font-size:12px;font-weight:700;border:2px solid transparent}
.tag{font-size:11px;border:1px solid var(--line);border-radius:999px;padding:2px 8px;color:var(--muted);background:#faf8f4}
.grid-tag{background:#f3f7f4;color:#315c42}
.zoom-grid{display:flex;flex-wrap:wrap;gap:10px;margin:10px 0}
.zoom{margin:0;max-width:min(100%,420px)}
.zoom img{display:block;max-width:100%;height:auto;border:1px solid var(--line);border-radius:4px;background:#fff}
.zoom figcaption{font-size:11px;color:var(--muted);margin-top:3px}
.obs-text{margin:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:6px 16px}
.obs-text>div{border-top:1px dashed #e7e1d6;padding-top:6px;min-width:0}
.obs-text dt{font-size:11.5px;color:var(--accent);font-weight:700}
.obs-text dd{margin:2px 0 0;font-size:13px}
details.evidence-details{margin-top:16px}
details.evidence-details summary{cursor:pointer;font-weight:700;padding:8px 0}
footer{font-size:12px;color:var(--muted);padding:18px;text-align:center}
@media (max-width:640px){header.page h1{font-size:20px}.item{padding:12px}.obs-text{grid-template-columns:1fr}.stages{grid-template-columns:1fr}.chip-row{gap:4px}.ann-chip{font-size:11px;padding:3px 8px}}
"""

    js = """
(function(){
  function itemRoot(el){return el.closest('.item');}
  function setObs(root,itemId,num,on){
    root.querySelectorAll('.ann-box[data-item="'+itemId+'"][data-ann="'+num+'"]').forEach(function(b){b.classList.toggle('off',!on);});
    root.querySelectorAll('.obs-row[data-item="'+itemId+'"][data-ann="'+num+'"]').forEach(function(r){r.classList.toggle('dim',!on);});
    root.querySelectorAll('.ann-chip[data-item="'+itemId+'"][data-ann="'+num+'"]').forEach(function(c){c.classList.toggle('active',on);c.setAttribute('aria-pressed',on?'true':'false');});
  }
  document.addEventListener('click',function(ev){
    var chip=ev.target.closest('.ann-chip');
    if(chip){var root=itemRoot(chip);setObs(root,chip.dataset.item,chip.dataset.ann,chip.getAttribute('aria-pressed')!=='true');return;}
    var btn=ev.target.closest('.mini');
    if(btn){var root=itemRoot(btn);var itemId=root.dataset.item;var on=btn.dataset.action==='all-on';
      root.querySelectorAll('.ann-box[data-item="'+itemId+'"]').forEach(function(b){b.classList.toggle('off',!on);});
      root.querySelectorAll('.obs-row[data-item="'+itemId+'"]').forEach(function(r){r.classList.toggle('dim',!on);});
      root.querySelectorAll('.ann-chip[data-item="'+itemId+'"]').forEach(function(c){c.classList.toggle('active',on);c.setAttribute('aria-pressed',on?'true':'false');});
    }
  });
})();
"""

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(meta['title'])}</title>
<style>{css}</style>
</head>
<body>
<header class="page">
<h1>{escape(meta['title'])}</h1>
<p>{escape(meta['status'])} · {escape(meta['date'])} · 只读基线 atlas-collection@{escape(EXPECTED_COLLECTION_COMMIT)} + docs/atlas-furen-form-r3,r3b,r3c,r3d,r3e,r3f,r3g · 本页单文件离线嵌图（含图，留在 Git 忽略目录）</p>
<p>{escape(meta['quota_note'])}</p>
<p>{escape(meta['license_note'])}</p>
</header>
<main>
<section class="meta-grid">
<div class="meta-box"><h2>口径与边界</h2><ul><li>{escape(meta['identity_note'])}</li><li>{escape(meta['selection_note'])}</li>{rules}</ul></div>
<div class="meta-box"><h2>禁推项</h2><ul>{boundaries}</ul></div>
<div class="meta-box"><h2>最少补证</h2><ul>{min_ev}</ul></div>
<div class="meta-box"><h2>登记号排重与复核</h2><p>{escape(meta['selection_crosscheck']['note'])}</p><ul>{checks}</ul></div>
</section>
<section class="stats">
<div class="stat"><b>{stats['items']}</b><span>登记号/件</span></div>
<div class="stat"><b>{stats['images']}</b><span>原图（全内嵌）</span></div>
<div class="stat"><b>{stats['crops']}</b><span>局部放大裁切</span></div>
<div class="stat"><b>{stats['embedded']}</b><span>内嵌图片总数</span></div>
<div class="stat"><b>{stats['observations']}</b><span>逐项观察行</span></div>
<div class="stat"><b>{stats['boxes']}</b><span>像素框</span></div>
<div class="stat"><b>{stats['grid_cells']}</b><span>研究格（组×部件×视角）</span></div>
<div class="stat"><b>0</b><span>绝对尺寸估算 / 厘米换算</span></div>
<div class="stat"><b>+0</b><span>严格准入 / 可发布 / 支系归属</span></div>
</section>
<section class="meta-box"><h2>研究格总览（内部观察索引，不改正式矩阵）</h2>
<p>研究格只用于本页内部索引（研究组 × 部件 × 视角 去重）；正式索引矩阵、证据配额与支系归属均未改。逐格明细见下方“研究格明细”。</p>
{group_table}
</section>
<section class="meta-box"><h2>逐件清单</h2>{item_table}</section>
<section class="meta-box"><h2>研究格明细（{len(grid_rows)} 格）</h2>{grid_table}</section>
{''.join(render_item(it, crops) for it in study['items'])}
<details class="evidence-details">
<summary>依据表（与 docs/atlas-furen-form-r3h/evidence.tsv 同源；{len(evidence_rows_list)} 行）</summary>
{evidence_table}
</details>
<section class="meta-box"><h2>自动校验记录（build_report.py）</h2><ul>{val_items}</ul></section>
</main>
<footer>内部形制研究页 · 含图文件仅留本地 Git 忽略目录 · 不推送、不上传、不改正式配额 · 图片仅内部研究</footer>
<script>{js}</script>
</body>
</html>
"""
    REPORT.write_text(html, encoding="utf-8")
    return html


def write_validation(study, crops, stats, notes, html):
    lines = []
    lines.append("Furen round-3h form study embedding + source verification")
    lines.append(f"date={study['meta']['date']}")
    lines.append(f"items={stats['items']} originals={stats['images']} crops={stats['crops']} embedded={stats['embedded']}")
    lines.append(f"observations={stats['observations']} boxes={stats['boxes']} grid_cells={stats['grid_cells']}")
    lines.append(f"report={REPORT.relative_to(ROOT)} bytes={len(html.encode('utf-8'))} sha256={sha(html.encode('utf-8'))}")
    lines.append(f"evidence={EVIDENCE.relative_to(ROOT)} rows={len(evidence_rows(study))} sha256={sha(EVIDENCE.read_bytes())}")
    lines.append("")
    lines.append("== validation ==")
    lines.extend(notes)
    lines.append("")
    lines.append("== originals ==")
    for item in study["items"]:
        for im in item["images"]:
            raw = (ORIGINALS / im["file"]).read_bytes()
            lines.append(f"{im['file']}\tsha256={sha(raw)}\tsize={im['width']}x{im['height']}\tbytes={len(raw)}\tview={im['view_label']}")
    lines.append("")
    lines.append("== crops ==")
    for (ident, num, idx), c in sorted(crops.items()):
        lines.append(f"{c['name']}\t{ident}-{num:02d}\t{idx}\t{c['source_file']}\t{c['source_view']}\tpx={c['box_px']}\tsha256={c['sha256']}\tbytes={len(c['bytes'])}")
    lines.append("")
    lines.append("== HTML data URI re-decode check ==")
    html_text = REPORT.read_text(encoding="utf-8")
    uris = re.findall(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)", html_text)
    lines.append(f"data_uri_count={len(uris)} expected={stats['embedded']}")
    assert len(uris) == stats["embedded"], (len(uris), stats["embedded"])
    decoded = 0
    for u in uris:
        raw = base64.b64decode(u)
        with Image.open(io.BytesIO(raw)) as im:
            im.load()
            assert im.format == "JPEG"
        decoded += 1
    lines.append(f"data_uri_decoded={decoded}/{len(uris)}")
    assert decoded == stats["embedded"]
    ext_href = re.findall(r'href\s*=\s*"(?!#)[^"]*"', html_text)
    ext_src = re.findall(r'src\s*=\s*"(?!data:)[^"]*"', html_text)
    ext_http = re.findall(r'https?://[^\s"<>]+', html_text)
    # external URLs may only appear as plain text in card source URL fields; no href/src may reference them
    lines.append(f"external_href={len(ext_href)} external_src={len(ext_src)} plain_text_urls={len(ext_http)}")
    assert not ext_href and not ext_src, (ext_href[:3], ext_src[:3])
    VERIFY_TXT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    study = json.loads(DATA.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    ORIGINALS.mkdir(parents=True, exist_ok=True)
    validation_notes = validate_baselines(study)
    crops = build_crops(study)
    ev_rows = evidence_rows(study)
    write_evidence(ev_rows)
    stats = compute_stats(study, crops)
    rg = study.get("research_grid")
    assert rg is not None, "observations.json missing research_grid"
    assert rg["counts"] == {"items": stats["items"], "images": stats["images"],
                            "observations": stats["observations"], "boxes": stats["boxes"],
                            "cells": stats["grid_cells"]}, (rg["counts"], stats)
    assert len(rg["cells"]) == stats["grid_cells"]
    assert rg["formal_delta"] == {"strict_admission": 0, "publishable": 0, "formal_matrix_cells": 0,
                                  "branch_attributions": 0, "absolute_size_estimates": 0,
                                  "age_marital_inferences": 0}
    html = build_html(study, ev_rows, crops, stats, validation_notes)
    write_validation(study, crops, stats, validation_notes, html)
    print(f"items={stats['items']} originals={stats['images']} crops={stats['crops']} "
          f"observations={stats['observations']} boxes={stats['boxes']} grid_cells={stats['grid_cells']}")
    print(f"wrote {REPORT.relative_to(ROOT)} ({REPORT.stat().st_size} bytes)")
    print(f"wrote {EVIDENCE.relative_to(ROOT)} ({len(ev_rows)} rows, {EVIDENCE.stat().st_size} bytes)")
    print(f"wrote {VERIFY_TXT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
