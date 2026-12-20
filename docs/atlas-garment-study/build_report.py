"""Build the private, single-file garment-form study page and its evidence table.

Reads only local, already-archived inputs:
  docs/atlas-garment-study/observations.json
  docs/atlas-diannan-zhoucheng/image-delta.csv (baseline 63c5c8b)
  build/atlas-diannan-zhoucheng/originals/<record-id> (ignored directory)
  build/atlas-diannan-zhoucheng/pages/item-<accession>.html (ignored snapshots)
  ../atlas-evidence-index @ 7c31ab4 (read-only cross-check, when present)

Writes:
  docs/atlas-garment-study/evidence.tsv            (safe text, tracked)
  build/atlas-garment-study/research-page.html      (image-bearing, ignored)
  build/atlas-garment-study/crops/*.jpg             (image-bearing, ignored)
  build/atlas-garment-study/embedding-verification.txt (ignored)
"""

import base64
import csv
import hashlib
import io
import json
import math
import re
import subprocess
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = HERE / "observations.json"
EVIDENCE = HERE / "evidence.tsv"
ORIGINALS = ROOT / "build/atlas-diannan-zhoucheng/originals"
SNAPSHOTS = ROOT / "build/atlas-diannan-zhoucheng/pages"
DELTA_CSV = ROOT / "docs/atlas-diannan-zhoucheng/image-delta.csv"
OUT = ROOT / "build/atlas-garment-study"
CROPS = OUT / "crops"
REPORT = OUT / "research-page.html"
VERIFY_TXT = OUT / "embedding-verification.txt"

SIDEBAR = "atlas-evidence-index"
EXPECTED_ORIGINALS = 6
EXPECTED_CROPS = 36
COLORS = ["c1", "c2", "c3", "c4", "c5", "c6"]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def delta_rows():
    with DELTA_CSV.open(encoding="utf-8", newline="") as stream:
        return {row["id"]: row for row in csv.DictReader(stream)}


def plain_text(path):
    raw = path.read_text(encoding="utf-8", errors="replace")
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"<[^>]+>", " ", raw)
    return " ".join(unescape(raw).split())


def validate_sources(study, delta):
    """Check archived bytes, dimensions and card snapshots against the baseline."""
    checked = []
    for item in study["items"]:
        fmt = item["id"].replace("-", "")
        snapshot = ROOT / item["card"]["snapshot"]
        text = plain_text(snapshot)
        fields = item["card"]["fields"]
        assert fields["藏品簡述"] in text, (item["id"], "card description mismatch")
        for key in ("藏品類型", "中文名稱", "使用地理範圍", "族群",
                    "收藏者(單位)名稱", "收藏者(單位)國家"):
            assert " ".join(fields[key].split()) in text, (item["id"], key)
        dims = item["card"]["dimensions"]
        for label, value in (("長", dims["length_cm"]), ("寬", dims["width_cm"]),
                             ("高", dims["height_cm"])):
            assert re.search(rf"{label}\s*:\s*{re.escape(value)}\b", text), (
                item["id"], f"card {label} mismatch")
        assert "單位：公分" in text
        for key in ("使用時間", "材質", "技法"):
            assert fields[key] == "", (item["id"], key, "expected blank")
        for view in ("front", "back"):
            meta = item["images"][view]
            path = ORIGINALS / meta["record_id"]
            raw = path.read_bytes()
            assert sha(raw) == meta["sha256"], (item["id"], view, "byte mismatch")
            row = delta[meta["record_id"]]
            assert row["sha256"] == meta["sha256"], (item["id"], view, "delta sha mismatch")
            assert int(row["width"]) == meta["width"] and int(row["height"]) == meta["height"]
            with Image.open(io.BytesIO(raw)) as im:
                im.load()
                assert im.size == (meta["width"], meta["height"])
                assert im.format == "JPEG"
            checked.append(f"{meta['record_id']} sha256 + {meta['width']}x{meta['height']} + card")
    return checked


def validate_crosscheck(study):
    sibling = (ROOT.parent / SIDEBAR).resolve()
    note = "sibling repo not present; stored 7c31ab4 quotes used as read-only record"
    if not sibling.exists():
        return note
    res = subprocess.run(
        ["git", "-C", str(sibling), "show", "7c31ab4:docs/atlas-supplements/components.tsv"],
        capture_output=True, text=True)
    if res.returncode != 0:
        return "7c31ab4 components.tsv not readable; stored quotes used"
    text = res.stdout
    for item in study["items"]:
        cross = item["cross_check_7c31ab4"]
        for key in ("title", "trace", "limits", "next"):
            assert cross[key] in text, (item["id"], key, "7c31ab4 quote mismatch")
    rev = subprocess.run(["git", "-C", str(sibling), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    return f"7c31ab4 components.tsv quotes verified read-only; sibling HEAD={rev}"


def validate_geometry(study):
    checks = []
    side_rules = {
        "AF-120": {"placket": ("front", "left"), "sleeve_band": ("front", "right")},
        "AF-121": {"placket": ("front", "left"), "armhole": ("front", "right")},
        "AF-122": {"placket": ("front", "left"), "sleeve": ("front", "left")},
    }
    for item in study["items"]:
        front = item["images"]["front"]
        back = item["images"]["back"]
        fw, fh = front["width"], front["height"]
        bw, bh = back["width"], back["height"]
        assert len(item["rows"]) == 6
        for row in item["rows"]:
            for view, (w, h) in (("front", (fw, fh)), ("back", (bw, bh))):
                box = row[f"{view}_px"]
                assert isinstance(box, list) and len(box) == 4
                x0, y0, x1, y1 = box
                assert 0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h, (
                    item["id"], row["num"], view, box)
            if row["key"] in side_rules[item["id"]]:
                expected_front, expected = side_rules[item["id"]][row["key"]]
                for view, (w, _) in (("front", (fw, fh)), ("back", (bw, bh))):
                    x0, _, x1, _ = row[f"{view}_px"]
                    actual = "left" if (x0 + x1) / 2 < w / 2 else "right"
                    want = expected if view == expected_front else (
                        "right" if expected == "left" else "left")
                    assert actual == want, (
                        item["id"], row["key"], view, "side mismatch", actual, want)
        # silhouette row must match the measured proportion envelope
        sil = item["rows"][0]
        assert sil["front_px"] == item["proportions"][0]["bounds_px"]
        assert sil["back_px"] == item["proportions"][1]["bounds_px"]
        for prop, view, (w, h) in (
                (item["proportions"][0], "front", (fw, fh)),
                (item["proportions"][1], "back", (bw, bh))):
            x0, y0, x1, y1 = prop["bounds_px"]
            assert prop["view"] == view
            assert prop["span_px"] == [x1 - x0, y1 - y0]
            ratio = round((x1 - x0) / (y1 - y0), 2)
            assert abs(ratio - prop["ratio_w_over_h"]) <= 0.006, (item["id"], view, ratio)
        checks.append(f"{item['id']}: 6 row pairs, geometry/orientation/side checks passed")
    return checks


def crop_box(meta, box, pad=14):
    w, h = meta["width"], meta["height"]
    x0, y0, x1, y1 = box
    cx0, cy0 = max(0, x0 - pad), max(0, y0 - pad)
    cx1, cy1 = min(w, x1 + pad), min(h, y1 + pad)
    raw = (ORIGINALS / meta["record_id"]).read_bytes()
    with Image.open(io.BytesIO(raw)) as im:
        im = im.convert("RGB")
        crop = im.crop((cx0, cy0, cx1, cy1))
        long_side = max(crop.size)
        scale = 1
        if long_side < 480:
            scale = min(4, math.ceil(480 / long_side))
        if scale > 1:
            crop = crop.resize((crop.width * scale, crop.height * scale), Image.LANCZOS)
        buf = io.BytesIO()
        crop.save(buf, format="JPEG", quality=86, optimize=True)
        return buf.getvalue(), scale, (cx0, cy0, cx1, cy1)


def build_crops(study):
    CROPS.mkdir(parents=True, exist_ok=True)
    for old in CROPS.glob("*.jpg"):
        old.unlink()
    crops = {}
    for item in study["items"]:
        for row in item["rows"]:
            for view in ("front", "back"):
                meta = item["images"][view]
                raw, scale, crop_px = crop_box(meta, row[f"{view}_px"])
                name = f"{item['id']}-{row['num']:02d}-{view}.jpg"
                (CROPS / name).write_bytes(raw)
                crops[(item["id"], row["num"], view)] = {
                    "name": name, "bytes": raw, "sha256": sha(raw),
                    "scale": scale, "crop_px": crop_px,
                }
    assert len(crops) == EXPECTED_CROPS
    return crops


def pct_style(meta, box):
    w, h = meta["width"], meta["height"]
    x0, y0, x1, y1 = box
    return (f"left:{x0 / w * 100:.2f}%;top:{y0 / h * 100:.2f}%;"
            f"width:{(x1 - x0) / w * 100:.2f}%;height:{(y1 - y0) / h * 100:.2f}%")


def evidence_rows(study):
    rows = []
    meta = study["meta"]

    def add(**kwargs):
        clean = {key: " ".join(str(value).split()) for key, value in kwargs.items()}
        rows.append(clean)

    add(id="ALL-scope", item="ALL", accession="", garment_class="", kind="范围与边界",
        category="研究范围", source_ref="63c5c8b; 7c31ab4", locator="docs/atlas-garment-study/README.md",
        region_front_px="", region_back_px="",
        observation=meta["scope_note"] + " " + meta["quota_note"] + " " + meta["license_note"],
        card_text_quote="", evidence_class="研究范围声明", limits="非正式图鉴；内部研究；不改配额；不上传不推送。",
        followup="")
    add(id="ALL-rules", item="ALL", accession="", garment_class="", kind="度量口径",
        category="度量", source_ref="00-standards/13-proportion-sheet.md", locator="observations.json meta.measurement_rules",
        region_front_px="", region_back_px="",
        observation=" ".join(f"{r['label']}：{r['rule']}" for r in meta["measurement_rules"]),
        card_text_quote="", evidence_class="口径声明", limits="估算项 0；仅同图投影比例。", followup="")
    add(id="ALL-prohibitions", item="ALL", accession="", garment_class="", kind="绘图禁推项",
        category="边界", source_ref="任务边界与 7c31ab4 可画边界",
        locator="observations.json meta.global_prohibitions",
        region_front_px="", region_back_px="", observation=" ".join(meta["global_prohibitions"]),
        card_text_quote="", evidence_class="研究边界", limits="全局适用", followup="")
    add(id="ALL-min-evidence", item="ALL", accession="", garment_class="", kind="最少补证",
        category="补证", source_ref="7c31ab4 components.tsv next 列",
        locator="observations.json meta.global_min_evidence",
        region_front_px="", region_back_px="", observation=" ".join(meta["global_min_evidence"]),
        card_text_quote="", evidence_class="补证清单", limits="补证前仅画照片可见外缘与结构位置", followup="")
    add(id="ALL-review", item="ALL", accession="", garment_class="", kind="复核记录",
        category="复核", source_ref="build_report.py 自动断言 + 人工叠图",
        locator="observations.json meta.review_checks",
        region_front_px="", region_back_px="",
        observation=" ".join(f"{c['id']}｜{c['check']}：{c['status']}—{c['detail']}" for c in meta["review_checks"]),
        card_text_quote="", evidence_class="逐项复核", limits="离线浏览器验收见 offline-qa.json", followup="")

    for item in study["items"]:
        dims = item["card"]["dimensions"]
        cross = item["cross_check_7c31ab4"]
        add(id=f"{item['id']}-card", item=item["id"], accession=item["accession"],
            garment_class=item["garment_class"], kind="馆卡著录", category="题名/类别/使用地/族群/使用时间",
            source_ref=f"{item['source_id']} {item['card']['page_url']}",
            locator=item["card"]["snapshot"], region_front_px="", region_back_px="",
            observation=(f"中文名稱：{item['card']['fields']['中文名稱']}；藏品類型：{item['card']['fields']['藏品類型']}；"
                         f"使用地理範圍：{item['card']['fields']['使用地理範圍']}；族群：{item['card']['fields']['族群']}；"
                         f"使用時間：（空白）；收藏者：{item['card']['fields']['收藏者(單位)名稱']}；"
                         f"藏品簡述：{item['card']['fields']['藏品簡述']}"),
            card_text_quote=item["card"]["fields"]["藏品簡述"],
            evidence_class="馆卡文字（未由照片独立复核者均为文字著录）",
            limits=item["card"]["text_note"],
            followup=meta["global_min_evidence"][0])
        add(id=f"{item['id']}-dimensions", item=item["id"], accession=item["accession"],
            garment_class=item["garment_class"], kind="馆卡尺寸", category="度量",
            source_ref=f"{item['source_id']} {item['card']['page_url']}",
            locator=item["card"]["snapshot"], region_front_px="", region_back_px="",
            observation=f"館卡著錄：長 {dims['length_cm']} × 寬 {dims['width_cm']} × 高 {dims['height_cm']} 公分",
            card_text_quote=f"長: {dims['length_cm']} 寬: {dims['width_cm']} 高: {dims['height_cm']} (單位：公分)",
            evidence_class="馆卡尺寸（测点/测量状态未著录，未换算像素）",
            limits="不得当作本图实测或映射到像素；测点与平铺/展开状态未知。",
            followup="同号带清晰尺标与测点的同平面垂直俯拍；原征集卡。")
        sc = item["scale"]
        add(id=f"{item['id']}-scale", item=item["id"], accession=item["accession"],
            garment_class=item["garment_class"], kind="尺度与估算", category="度量",
            source_ref="原照核对", locator=f"{item['images']['front']['record_id']} / {item['images']['back']['record_id']}",
            region_front_px=([r["front_px"] for r in item["rows"] if r["key"] == "scale"] or [""])[0],
            region_back_px=([r["back_px"] for r in item["rows"] if r["key"] == "scale"] or [""])[0],
            observation=f"{sc['status']}；{sc['basis']} {sc['reason']}",
            card_text_quote="", evidence_class="原照可见/不可校准",
            limits="估算项 " + str(sc["estimate_count"]) + "；未知：" + "、".join(sc["unknowns"]),
            followup="尺标清晰且与衣件同平面并标测点后再评估是否估算。")
        for prop, view in zip(item["proportions"], ("front", "back")):
            x0, y0, x1, y1 = prop["bounds_px"]
            w, h = prop["span_px"]
            add(id=f"{item['id']}-prop-{view}", item=item["id"], accession=item["accession"],
                garment_class=item["garment_class"], kind="同平面比例", category="同图像素投影",
                source_ref=prop["record_id"], locator="原图像素坐标 [x0,y0,x1,y1]",
                region_front_px=prop["bounds_px"] if view == "front" else "",
                region_back_px=prop["bounds_px"] if view == "back" else "",
                observation=(f"轮廓包络 px [{x0},{y0},{x1},{y1}]；W={w} px，H={h} px，"
                             f"W/H={prop['ratio_w_over_h']:.2f}（{prop['error']}）；取点：{prop['endpoints']}"),
                card_text_quote="", evidence_class="同图平面可核投影比例（非实物尺寸，非纸样比例）",
                limits="仅同一张原照平面内可复核；误差按每条边 ±2 px 计；不跨照片比较，不换算厘米。",
                followup="如需实物比例，须先补同平面尺标与测点。")
        add(id=f"{item['id']}-crosscheck", item=item["id"], accession=item["accession"],
            garment_class=item["garment_class"], kind="跨库校核", category="只读校核记录",
            source_ref="atlas-evidence-index@7c31ab4",
            locator=f"{cross['file']} priority {cross['priority']}",
            region_front_px="", region_back_px="",
            observation=f"{cross['title']}｜{cross['trace']}｜下一项：{cross['next']}",
            card_text_quote=cross["limits"],
            evidence_class="只读同级索引 7c31ab4 校核记录（本轮未重采）",
            limits=cross["readme_boundary"], followup=cross["next"])
        for row in item["rows"]:
            add(id=f"{item['id']}-{row['num']:02d}", item=item["id"], accession=item["accession"],
                garment_class=item["garment_class"], kind="原照可见", category=row["category"],
                source_ref=f"{item['images']['front']['record_id']}（正）/ {item['images']['back']['record_id']}（背）",
                locator=f"框坐标：正 {row['front_px']} / 背 {row['back_px']}",
                region_front_px=row["front_px"], region_back_px=row["back_px"],
                observation=(f"正：{row['front_obs']} 背：{row['back_obs']} 对读：{row['compare']}"),
                card_text_quote=row["card_ref"],
                evidence_class="原照可见（平铺器物，非穿着；颜色/材质/层数等未见者依館卡文字）",
                limits=row["limit"], followup="")
        add(id=f"{item['id']}-diff", item=item["id"], accession=item["accession"],
            garment_class=item["garment_class"], kind="原照可见", category="正反差异",
            source_ref=f"{item['images']['front']['record_id']} vs {item['images']['back']['record_id']}",
            locator="见各条观察", region_front_px="", region_back_px="",
            observation=item["front_back_summary"], card_text_quote="",
            evidence_class="原照可见（按面逐项对比）",
            limits="差异的成因、层属与隐藏结构未证，不得由差异反推结构。", followup="")
        add(id=f"{item['id']}-unknowns", item=item["id"], accession=item["accession"],
            garment_class=item["garment_class"], kind="未知值", category="未知项",
            source_ref="本批核验", locator="observations.json unknowns",
            region_front_px="", region_back_px="",
            observation="；".join(item["unknowns"]), card_text_quote="",
            evidence_class="未知项登记", limits="未知项在补证前保持空白或标待证，不猜测。", followup="")
        add(id=f"{item['id']}-min-evidence", item=item["id"], accession=item["accession"],
            garment_class=item["garment_class"], kind="最少补证", category="补证",
            source_ref="本批核验 + 7c31ab4 next", locator="observations.json min_evidence",
            region_front_px="", region_back_px="",
            observation="；".join(item["min_evidence"]), card_text_quote="",
            evidence_class="补证清单", limits="按最少必要项列出。", followup="")
        add(id=f"{item['id']}-prohibitions", item=item["id"], accession=item["accession"],
            garment_class=item["garment_class"], kind="绘图禁推项", category="边界",
            source_ref="本批核验", locator="observations.json prohibitions",
            region_front_px="", region_back_px="",
            observation="；".join(item["prohibitions"]), card_text_quote="",
            evidence_class="绘图禁推", limits="绘图必须遵守。", followup="")
        add(id=f"{item['id']}-review", item=item["id"], accession=item["accession"],
            garment_class=item["garment_class"], kind="复核记录", category="正反对应/左右方向/标注位置",
            source_ref="build_report.py + 人工叠图", locator="observations.json review_notes",
            region_front_px="", region_back_px="",
            observation="；".join(item["review_notes"]), card_text_quote="",
            evidence_class="逐项复核", limits="馆方底片是否翻转仍未知。", followup="")
    return rows


def write_evidence(rows):
    columns = ["id", "item", "accession", "garment_class", "kind", "category",
               "source_ref", "locator", "region_front_px", "region_back_px",
               "observation", "card_text_quote", "evidence_class", "limits", "followup"]
    with EVIDENCE.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in columns})


def render_table(headers, body, cls=""):
    head = "".join(f"<th>{escape(str(h))}</th>" for h in headers)
    rows = "".join(
        "<tr>" + "".join(f"<td>{escape(str(cell))}</td>" for cell in row) + "</tr>"
        for row in body
    )
    return (f'<div class="table-wrap {cls}" tabindex="0" role="region" aria-label="数据表">'
            f'<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>')


def data_uri(raw):
    return "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")


def render_item(item, crops):
    ident = item["id"]
    front = item["images"]["front"]
    back = item["images"]["back"]
    dims = item["card"]["dimensions"]
    chips = "".join(
        f'<button type="button" class="ann-chip {COLORS[row["num"] - 1]} active" '
        f'data-item="{escape(ident)}" data-ann="{row["num"]}" aria-pressed="true">'
        f'<span class="swatch"></span>{row["num"]} {escape(row["category"])}</button>'
        for row in item["rows"]
    )
    panels = []
    for view, meta, label in (("front", front, "正面"), ("back", back, "背面")):
        boxes = "".join(
            f'<div class="ann-box {COLORS[row["num"] - 1]}" data-item="{escape(ident)}" '
            f'data-ann="{row["num"]}" style="{pct_style(meta, row[f"{view}_px"])}" '
            f'title="{row["num"]} {escape(row["category"])}">'
            f'<span class="ann-num">{row["num"]}</span></div>'
            for row in item["rows"]
        )
        raw = (ORIGINALS / meta["record_id"]).read_bytes()
        panels.append(f"""<figure class="view-panel">
<div class="stage-wrap"><div class="img-stage">
<img id="{escape(ident)}-{view}" src="{data_uri(raw)}" alt="{escape(ident)} {escape(label)}原照 {escape(meta['record_id'])}"
 width="{meta['width']}" height="{meta['height']}">
{boxes}
</div></div>
<figcaption><b>{escape(label)}</b> · <code>{escape(meta['record_id'])}</code> · {escape(meta['gallery_position'])} · {meta['width']}×{meta['height']} px · <code>{meta['sha256'][:12]}…</code><span>{escape(meta['role_note'])}</span></figcaption>
</figure>""")
    rows_html = []
    for row in item["rows"]:
        num = row["num"]
        crop_front = crops[(ident, num, "front")]
        crop_back = crops[(ident, num, "back")]
        fx0, fy0, fx1, fy1 = row["front_px"]
        bx0, by0, bx1, by1 = row["back_px"]
        rows_html.append(f"""<article class="obs-row" data-item="{escape(ident)}" data-ann="{num}">
<header class="obs-head"><span class="obs-num {COLORS[num - 1]}">{num}</span>
<h4>{escape(row['category'])}</h4>
<span class="tag">照片可见</span></header>
<div class="zoom-pair">
<figure class="zoom"><img id="{escape(ident)}-{num:02d}-zoom-front" src="{data_uri(crop_front['bytes'])}" alt="{escape(ident)} {escape(row['category'])} 正面局部放大"><figcaption>正 · 原图 px [{fx0}–{fx1}, {fy0}–{fy1}] · {crop_front['scale']}×</figcaption></figure>
<figure class="zoom"><img id="{escape(ident)}-{num:02d}-zoom-back" src="{data_uri(crop_back['bytes'])}" alt="{escape(ident)} {escape(row['category'])} 背面局部放大"><figcaption>背 · 原图 px [{bx0}–{bx1}, {by0}–{by1}] · {crop_back['scale']}×</figcaption></figure>
</div>
<dl class="obs-text">
<div><dt>正面观察</dt><dd>{escape(row['front_obs'])}</dd></div>
<div><dt>背面观察</dt><dd>{escape(row['back_obs'])}</dd></div>
<div><dt>正反对读</dt><dd>{escape(row['compare'])}</dd></div>
<div><dt>馆卡文字</dt><dd>{escape(row['card_ref'])}</dd></div>
<div><dt>边界 / 禁推</dt><dd>{escape(row['limit'])}</dd></div>
</dl>
</article>""")
    fields_rows = "".join(
        f"<tr><th>{escape(k)}</th><td>{escape(v) if v else '（空白）'}</td></tr>"
        for k, v in item["card"]["fields"].items()
    )
    prop_rows = []
    for prop, label in zip(item["proportions"], ("正面", "背面")):
        x0, y0, x1, y1 = prop["bounds_px"]
        w, h = prop["span_px"]
        prop_rows.append([
            label, prop["record_id"], f"[{x0}, {y0}, {x1}, {y1}]",
            f"{w} × {h}", f"{prop['ratio_w_over_h']:.2f}", prop["error"], prop["endpoints"],
        ])
    cross = item["cross_check_7c31ab4"]
    return f"""<article class="item" id="{escape(ident)}" data-item="{escape(ident)}">
<header class="item-head">
<p class="eyebrow">{escape(ident)} · 登錄號 {escape(item['accession'])} · 來源 {escape(item['source_id'])} · 館卡類別 {escape(item['garment_class'])}</p>
<h3>{escape(item['heading'])}</h3>
<p class="summary">{escape(item['summary'])}</p>
<div class="chips"><span>館卡尺寸 {dims['length_cm']} × {dims['width_cm']} × {dims['height_cm']} cm（文字著錄）</span>
<span>{'同框尺/色卡：不可校準，未估算' if item['scale']['has_scale_bar'] else '無同框尺標，未估算'}</span>
<span>絕對尺寸估算項：0</span><span>6 對編號定位 · 12 張局部放大</span></div>
<p class="note"><b>左右方向：</b>{escape(item['orientation_note'])}</p>
</header>
<section class="viewer" aria-label="{escape(ident)} 正反照与编号标注">
<div class="viewer-bar"><h4>正反照並排 · 可切換編號定位標註</h4>
<div class="btn-row"><button type="button" class="mini" data-action="all-on" data-item="{escape(ident)}">全部顯示</button>
<button type="button" class="mini" data-action="all-off" data-item="{escape(ident)}">全部隱藏</button></div></div>
<div class="ann-chips" role="group" aria-label="切換編號標註">{chips}</div>
<div class="view-pair">{''.join(panels)}</div>
<p class="hint">點擊編號按鈕可分別切換該條觀察在正面／背面原圖上的定位框；編號 1–6 與下方觀察明細及局部放大對讀一一對應。框以原圖像素座標換算為百分比定位。</p>
</section>
<section class="obs-section" aria-label="{escape(ident)} 逐条观察与局部放大">
<h4>逐條觀察 · 局部放大對讀</h4>
<div class="obs-list">{''.join(rows_html)}</div>
</section>
<div class="item-grid">
<section class="panel"><h4>正反差異摘要</h4><p>{escape(item['front_back_summary'])}</p></section>
<section class="panel wide"><h4>度量口徑：館卡尺寸 / 同平面可核比例 / 未知值</h4>
<p><b>館卡尺寸（文字著錄，非本圖實測）：</b>長 {dims['length_cm']} × 寬 {dims['width_cm']} × 高 {dims['height_cm']} {dims['unit']}。測點、測量狀態與平鋪/展開條件未著錄，未映射到像素。</p>
{render_table(['面', '原照', '輪廓包絡 px [x0,y0,x1,y1]', 'W × H px', 'W/H', '誤差', '取點說明'], prop_rows)}
<p class="note"><b>尺度狀態：</b>{escape(item['scale']['status'])}。{escape(item['scale']['basis'])} {escape(item['scale']['reason'])}</p>
<p class="note"><b>本輪估算項：</b>{item['scale']['estimate_count']}（只有尺標清晰且與衣件同平面才估算；本件未達門檻）。</p>
<p class="note"><b>未知值：</b>{escape('；'.join(item['unknowns']))}</p>
</section>
<section class="panel"><h4>原卡文字與出處（逐字照錄）</h4>
<div class="table-wrap"><table class="kv"><tbody>{fields_rows}</tbody></table></div>
<p class="src">來源頁（純文字，非連結）：<code>{escape(item['card']['page_url'])}</code><br>
本地快照（忽略目錄，只讀）：<code>{escape(item['card']['snapshot'])}</code><br>
影像檔：<code>{escape(front['filename'])}</code> / <code>{escape(back['filename'])}</code>；來源登記 {escape(item['source_id'])}；讀自基線 63c5c8b 歸檔；本輪未重採。</p>
</section>
<section class="panel"><h4>只讀同級索引 7c31ab4 校核記錄</h4>
<p><b>{escape(cross['title'])}</b>（<code>atlas-evidence-index@{escape(cross['commit'][:7])}</code> · <code>{escape(cross['file'])}</code> priority {escape(cross['priority'])}）</p>
<dl class="quote"><div><dt>核對要點</dt><dd>{escape(cross['trace'])}</dd></div>
<div><dt>校核限制</dt><dd>{escape(cross['limits'])}</dd></div>
<div><dt>後續補證</dt><dd>{escape(cross['next'])}</dd></div>
<div><dt>可畫邊界</dt><dd>{escape(cross['readme_boundary'])}</dd></div></dl>
</section>
<section class="panel"><h4>最少補證</h4><ol>{''.join(f'<li>{escape(x)}</li>' for x in item['min_evidence'])}</ol></section>
<section class="panel warn"><h4>繪圖禁推項</h4><ul>{''.join(f'<li>{escape(x)}</li>' for x in item['prohibitions'])}</ul></section>
<section class="panel"><h4>本件複核記錄（正反對應 / 左右方向 / 標註位置）</h4><ul>{''.join(f'<li>{escape(x)}</li>' for x in item['review_notes'])}</ul></section>
</div>
</article>"""


CSS = r"""
:root{color-scheme:light;--bg:#f3f0e8;--panel:#fffdf8;--ink:#232622;--muted:#5c625a;--line:#cfc9b9;
--c1:#e23d3d;--c2:#17914b;--c3:#2f63d9;--c4:#cf7a12;--c5:#8c3fc0;--c6:#0d8a99}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 system-ui,-apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif;overflow-wrap:anywhere}
.wrap{max-width:1280px;margin:0 auto;padding:clamp(12px,2.2vw,28px)}
.hero{background:#1f2a24;color:#f7f4ea;padding:clamp(18px,3vw,38px) 0 22px}
.hero .wrap{padding-bottom:0}
.eyebrow{margin:0 0 6px;font-size:.82rem;letter-spacing:.04em;text-transform:uppercase;color:#b9c7b4}
.hero .eyebrow{color:#b9c7b4}
h1{font-size:clamp(1.55rem,3vw,2.35rem);line-height:1.2;margin:0 0 12px}
h2{font-size:clamp(1.25rem,2.2vw,1.7rem);line-height:1.25;margin:34px 0 12px;padding-bottom:6px;border-bottom:2px solid var(--line)}
h3{font-size:clamp(1.15rem,2vw,1.5rem);line-height:1.25;margin:0 0 10px}
h4{font-size:1.06rem;line-height:1.3;margin:0 0 8px}
p{margin:0 0 10px}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.86em;background:#ece8dc;padding:.08em .3em;border-radius:4px;word-break:break-all}
.hero code{background:#334239;color:#f7f4ea}
.lede{font-size:1.04rem;max-width:70em;color:#e5e8df}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.chips span{background:#e9e4d5;border:1px solid var(--line);border-radius:999px;padding:4px 11px;font-size:.84rem}
.hero .chips span{background:#2e3d34;border-color:#46584c;color:#e8ede4}
nav.toc{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:14px;padding-top:12px;border-top:1px solid #46584c}
nav.toc a{color:#f1d9a8;text-decoration:none;font-size:.92rem}
nav.toc a:hover,nav.toc a:focus{text-decoration:underline}
section.block{margin-bottom:8px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin:0 0 12px}
.panel.warn{border-left:5px solid #c23d2c;background:#fff8f4}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));gap:12px}
.item{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:clamp(12px,1.8vw,22px);margin:22px 0;box-shadow:0 1px 0 rgba(0,0,0,.03)}
.item-head .summary{color:#333a33}
.item-head .note{font-size:.92rem;background:#f4f0e4;padding:8px 10px;border-radius:8px}
.note{color:var(--muted);font-size:.92rem}
.viewer{border:1px solid var(--line);border-radius:10px;padding:12px;margin:14px 0;background:#faf7ef}
.viewer-bar{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px}
.viewer-bar h4{margin:0}
.btn-row{display:flex;gap:6px;flex-wrap:wrap}
button{font:inherit;cursor:pointer}
.mini{border:1px solid #9e9786;background:#fff;border-radius:7px;padding:4px 10px;font-size:.84rem}
.mini:hover,.mini:focus{background:#eee8da}
.ann-chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 10px}
.ann-chip{display:inline-flex;align-items:center;gap:6px;border:2px solid var(--chip,var(--line));background:#fff;color:#2b2f2a;border-radius:999px;padding:3px 10px 3px 7px;font-size:.84rem;opacity:1;transition:opacity .12s}
.ann-chip .swatch{width:11px;height:11px;border-radius:50%;background:var(--chip,var(--line));display:inline-block;box-shadow:0 0 0 1px #fff,0 0 0 2px rgba(0,0,0,.18)}
.ann-chip:not(.active){opacity:.42;background:#f0ede4}
.ann-chip.active{box-shadow:0 1px 3px rgba(0,0,0,.16)}
.c1{--chip:var(--c1)}.c2{--chip:var(--c2)}.c3{--chip:var(--c3)}.c4{--chip:var(--c4)}.c5{--chip:var(--c5)}.c6{--chip:var(--c6)}
.view-pair{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:start}
.view-panel{margin:0;min-width:0}
.stage-wrap{background:#e9e5da;border:1px solid #bdb6a5;border-radius:6px;overflow:hidden}
.img-stage{position:relative;line-height:0}
.img-stage>img{display:block;width:100%;height:auto}
.ann-box{position:absolute;border:2.5px solid var(--chip);box-sizing:border-box;background:color-mix(in srgb,var(--chip) 9%,transparent);box-shadow:0 0 0 1px #fff,inset 0 0 0 1px rgba(0,0,0,.28);pointer-events:none;transition:opacity .12s}
.ann-box.off{display:none}
.ann-num{position:absolute;left:0;top:0;transform:translate(-1px,-1px);background:var(--chip);color:#fff;font-size:11px;font-weight:700;line-height:1.35;padding:1px 5px;border-radius:0 0 5px 0;text-shadow:0 1px 1px rgba(0,0,0,.4)}
.view-panel figcaption{font-size:.8rem;color:var(--muted);margin-top:5px;overflow-wrap:anywhere}
.view-panel figcaption span{display:block;margin-top:2px}
.hint{font-size:.82rem;color:var(--muted);margin:8px 0 0}
.obs-section{margin:16px 0}
.obs-list{display:grid;gap:12px}
.obs-row{border:1px solid var(--line);border-radius:10px;padding:12px;background:#fffefa;transition:opacity .12s}
.obs-row.dim{opacity:.48}
.obs-head{display:flex;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:8px}
.obs-head h4{margin:0}
.obs-num{display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:50%;background:var(--chip);color:#fff;font-weight:700;font-size:.88rem;box-shadow:0 0 0 2px #fff,0 0 0 3px rgba(0,0,0,.18)}
.tag{font-size:.78rem;border:1px solid #b9b2a0;border-radius:999px;padding:1px 8px;color:#4d534b;background:#f6f2e7}
.zoom-pair{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px}
.zoom{margin:0;min-width:0}
.zoom img{display:block;width:100%;max-height:290px;object-fit:contain;background:#e9e5da;border:1px solid #c6bfae;border-radius:6px}
.zoom figcaption{font-size:.78rem;color:var(--muted);margin-top:3px}
.obs-text{margin:0;display:grid;gap:6px}
.obs-text>div{display:grid;grid-template-columns:6.5em 1fr;gap:8px;align-items:start}
.obs-text dt{font-weight:700;font-size:.82rem;color:#4d534b;padding-top:2px}
.obs-text dd{margin:0}
.quote{margin:0;display:grid;gap:6px}
.quote>div{display:grid;grid-template-columns:6.5em 1fr;gap:8px}
.quote dt{font-weight:700;font-size:.82rem;color:#4d534b}
.quote dd{margin:0}
.item-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:12px;margin-top:14px}
.item-grid .panel{margin:0}
.item-grid .panel.wide{grid-column:1/-1}
.item-grid .table-wrap table{min-width:640px}
.item-grid .table-wrap td:nth-child(-n+6),.item-grid .table-wrap th{white-space:nowrap}
.table-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:8px;background:#fff;max-width:100%}
table{border-collapse:collapse;width:100%;font-size:.86rem}
th,td{padding:7px 9px;text-align:left;vertical-align:top;border-bottom:1px solid #e4ded0}
thead th{background:#eee9dc;position:sticky;top:0}
tbody tr:last-child td{border-bottom:none}
table.kv th{width:9.5em;background:#f4f0e4;font-weight:700}
.evidence-table table{min-width:1180px}
.evidence-table td:nth-child(-n+6),.evidence-table th:nth-child(-n+6){white-space:nowrap}
.evidence-table td:nth-child(7){min-width:320px}
.evidence-table td:nth-child(8),.evidence-table td:nth-child(9){min-width:220px}
ol,ul{margin:0;padding-left:1.35em}
li{margin:0 0 5px}
footer{border-top:1px solid var(--line);margin-top:28px;padding:16px 0 34px;color:var(--muted);font-size:.84rem}
@media(max-width:760px){
  .obs-text>div,.quote>div{grid-template-columns:1fr;gap:1px}
  .zoom img{max-height:220px}
  .view-pair,.zoom-pair{gap:7px}
  .panel{padding:11px 11px}
  .item{padding:11px 9px}
  .obs-row{padding:9px}
  .obs-num{width:24px;height:24px}
  table{font-size:.8rem}
  table.kv th{width:7.5em}
}
@media(max-width:390px){
  .wrap{padding-left:9px;padding-right:9px}
  .view-pair{gap:5px}
  .ann-num{font-size:10px;padding:0 4px}
  .view-panel figcaption{font-size:.72rem}
  .zoom figcaption{font-size:.72rem}
}
"""

JS = r"""
(function(){
  function apply(itemEl, ann, on){
    itemEl.querySelectorAll('.ann-box[data-ann="'+ann+'"]').forEach(function(box){
      box.classList.toggle('off', !on);
    });
    itemEl.querySelectorAll('.ann-chip[data-ann="'+ann+'"]').forEach(function(chip){
      chip.classList.toggle('active', on);
      chip.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    itemEl.querySelectorAll('.obs-row[data-ann="'+ann+'"]').forEach(function(row){
      row.classList.toggle('dim', !on);
    });
  }
  document.querySelectorAll('.item').forEach(function(itemEl){
    itemEl.querySelectorAll('.ann-chip').forEach(function(chip){
      chip.addEventListener('click', function(){
        var on = !chip.classList.contains('active');
        apply(itemEl, chip.getAttribute('data-ann'), on);
      });
    });
    itemEl.querySelectorAll('.mini').forEach(function(btn){
      btn.addEventListener('click', function(){
        var on = btn.getAttribute('data-action') === 'all-on';
        itemEl.querySelectorAll('.ann-chip').forEach(function(chip){
          apply(itemEl, chip.getAttribute('data-ann'), on);
        });
      });
    });
  });
})();
"""


def build_html(study, crops, evidence):
    meta = study["meta"]
    items_html = "".join(render_item(item, crops) for item in study["items"])
    review_rows = [[c["check"], c["status"], c["detail"]] for c in meta["review_checks"]]
    rules_cards = "".join(
        f'<div class="panel"><h3>{escape(r["label"])}</h3><p>{escape(r["rule"])}</p></div>'
        for r in meta["measurement_rules"]
    )
    ev_headers = ["id", "item", "kind", "category", "正面框 px", "背面框 px",
                  "观察 / 论断", "馆卡文字 / 校核引文", "边界 / 禁推", "补证"]
    ev_body = [[r["id"], r["item"], r["kind"], r["category"], r["region_front_px"],
                r["region_back_px"], r["observation"], r["card_text_quote"],
                r["limits"], r["followup"]] for r in evidence]
    items_summary = render_table(
        ["件号", "登錄號", "衣類", "館卡尺寸（文字）", "同框尺標", "估算項", "編號觀察"],
        [[i["id"], i["accession"], i["garment_class"],
          f"{i['card']['dimensions']['length_cm']} × {i['card']['dimensions']['width_cm']} × {i['card']['dimensions']['height_cm']} cm",
          "有，但不可校準" if i["scale"]["has_scale_bar"] else "無",
          str(i["scale"]["estimate_count"]), f"{len(i['rows'])} 對（12 張放大）"]
         for i in study["items"]])
    props_rows = []
    for item in study["items"]:
        for prop, label in zip(item["proportions"], ("正", "背")):
            x0, y0, x1, y1 = prop["bounds_px"]
            w, h = prop["span_px"]
            props_rows.append([item["id"], label, prop["record_id"],
                               f"[{x0}, {y0}, {x1}, {y1}]", f"{w} × {h}",
                               f"{prop['ratio_w_over_h']:.2f}", prop["error"]])
    html = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>{escape(meta['title'])}（内部研究 · 非正式图鉴）</title>
<style>{CSS}</style>
</head>
<body>
<header class="hero"><div class="wrap">
<p class="eyebrow">内部形制研究 · 非正式圖鑑 · 僅本地 · 2026-12-20</p>
<h1>{escape(meta['title'])}</h1>
<p class="lede">只讀核驗基線 63c5c8b 的輔仁館卡 AF-120／AF-121／AF-122 與三件正背原照 006125、001124、001126；只讀同級索引 7c31ab4 校核記錄，不重採。提供給繪圖者的可核查內部研究頁：正反並排、可切換編號定位標註、局部放大對讀、原卡文字出處、度量口徑、最少補證與繪圖禁推項。</p>
<div class="chips"><span>3 件館藏</span><span>6 張原照</span><span>18 對編號標註</span><span>36 張局部放大</span><span>42 張內嵌圖</span><span>絕對尺寸估算 0</span><span>嚴格准入／可發布 +0</span><span>不改正式配額</span></div>
<nav class="toc" aria-label="目錄"><a href="#scope">範圍與口徑</a><a href="#review">逐項複核</a><a href="#AF-120">AF-120</a><a href="#AF-121">AF-121</a><a href="#AF-122">AF-122</a><a href="#evidence">依據表</a><a href="#gaps">最少補證與禁推</a><a href="#audit">構建與離線驗收</a></nav>
</div></header>
<main class="wrap">
<section id="scope" class="block">
<h2>1. 研究範圍、基線與度量口徑</h2>
<div class="panel"><h3>本頁是什麼、不是什麼</h3>
<p>{escape(meta['status'])}。{escape(meta['scope_note'])}</p>
<p><b>配額與權限：</b>{escape(meta['quota_note'])} {escape(meta['license_note'])}</p>
<p><b>基線：</b>本區 <code>{escape(meta['baseline_local_commit'])}</code>（{escape(meta['baseline_local_record'])}）；同級索引 <code>{escape(meta['baseline_index_commit'])}</code>（{escape(meta['baseline_index_path'])} · {escape(meta['baseline_index_record'])}，只讀）。原照與本地快照均在忽略目錄：<code>{escape(meta['originals_dir'])}</code>、<code>{escape(meta['snapshot_dir'])}</code>。</p>
</div>
<div class="grid2">{rules_cards}</div>
<div class="panel warn"><h3>全局繪圖禁推項（先讀）</h3><ul>{''.join(f'<li>{escape(x)}</li>' for x in meta['global_prohibitions'])}</ul></div>
</section>
<section id="review" class="block">
<h2>2. 逐項複核記錄（正反對應 · 左右方向 · 標註位置）</h2>
{render_table(['複核項', '結果', '依據與說明'], review_rows)}
<div class="item-grid">
<div class="panel"><h3>三件一覽</h3>{items_summary}</div>
<div class="panel"><h3>同平面可核比例總表</h3>
<p class="note">僅同圖像素投影包絡比（W/H），每邊取點誤差 ±2 px；不跨圖比較、不換算厘米。</p>
{render_table(['件', '面', '原照', '包絡 px [x0,y0,x1,y1]', 'W × H px', 'W/H', '誤差'], props_rows)}</div>
</div>
</section>
<section id="items" class="block">
<h2>3. 逐件研究（正反照並排 · 編號定位 · 局部放大 · 原卡出處）</h2>
{items_html}
</section>
<section id="evidence" class="block">
<h2>4. 依據表（evidence.tsv 全表）</h2>
<p class="note">機器可讀依據表：<code>docs/atlas-garment-study/evidence.tsv</code>（TSV，UTF-8）。以下為同一內容的離線表；橫向可捲動。</p>
<div class="evidence-table">{render_table(ev_headers, ev_body)}</div>
</section>
<section id="gaps" class="block">
<h2>5. 最少補證與繪圖禁推項（匯總）</h2>
<div class="grid2">
<div class="panel"><h3>最少補證（全局，按優先級）</h3><ol>{''.join(f'<li>{escape(x)}</li>' for x in meta['global_min_evidence'])}</ol></div>
<div class="panel warn"><h3>繪圖禁推項（全局）</h3><ul>{''.join(f'<li>{escape(x)}</li>' for x in meta['global_prohibitions'])}</ul></div>
</div>
</section>
<section id="audit" class="block">
<h2>6. 構建、內嵌與離線驗收</h2>
<div class="panel">
<p>本頁由 <code>python3 docs/atlas-garment-study/build_report.py</code> 生成：自動核對 6 張原照 SHA-256 與 63c5c8b 的 image-delta.csv、逐字核對本地館卡快照、核對 7c31ab4 只讀校核引文、檢查 18 對標註框落在原圖內且左右方向配對正確，並把 6 張原照與 36 張局部放大（共 42 張 JPEG）以 data URI 內嵌本單文件頁。所有含圖文件留在 Git 忽略目錄 <code>build/atlas-garment-study/</code>。</p>
<p>離線雙視口驗收：<code>verify_offline.js</code> 將頁面複製到空目錄，禁用緩存並模擬斷網，在 1280 與 390 像素視口核對 42/42 圖像可解碼、外鏈與外部資源請求為 0、無橫向溢出、編號標註可切換；結果寫入 <code>build/atlas-garment-study/offline-qa.json</code> 與 <code>docs/atlas-garment-study/README.md</code>。</p>
<p class="note">本頁無外鏈、無外部資源、無上傳或推送；未生成正式圖，未改正式配額。</p>
</div>
</section>
</main>
<footer class="wrap">
<p>輔仁館藏 AF-120／AF-121／AF-122 局部形制研究（內部）· 只讀基線 63c5c8b 與同級索引 7c31ab4 · 單文件離線頁（42 張內嵌 JPEG）· 圖片再分發許可未核，僅供內部研究。</p>
</footer>
<script>{JS}</script>
</body>
</html>'''
    return html


class AuditParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = {}
        self.hrefs = []
        self.bad_tags = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "img":
            img_id = attrs.get("id")
            assert img_id and img_id not in self.images, f"missing/duplicate img id: {img_id}"
            assert attrs.get("alt"), f"missing alt: {img_id}"
            src = attrs.get("src", "")
            assert src.startswith("data:image/jpeg;base64,"), img_id
            raw = base64.b64decode(src.split(",", 1)[1], validate=True)
            with Image.open(io.BytesIO(raw)) as im:
                im.load()
            self.images[img_id] = sha(raw)
        if "href" in attrs:
            self.hrefs.append(attrs["href"])
        if tag in {"link", "iframe", "video", "audio", "source", "object", "embed"}:
            self.bad_tags.append(tag)
        if tag == "script" and "src" in attrs:
            self.bad_tags.append("script-src")


def verify_html(study, crops):
    text = REPORT.read_text(encoding="utf-8")
    parser = AuditParser()
    parser.feed(text)
    assert not parser.bad_tags, parser.bad_tags
    assert all(href.startswith("#") for href in parser.hrefs), parser.hrefs
    assert len(parser.images) == EXPECTED_ORIGINALS + EXPECTED_CROPS, len(parser.images)
    for item in study["items"]:
        ident = item["id"]
        for view in ("front", "back"):
            meta = item["images"][view]
            assert parser.images[f"{ident}-{view}"] == meta["sha256"]
        for row in item["rows"]:
            for view in ("front", "back"):
                key = f"{ident}-{row['num']:02d}-zoom-{view}"
                assert parser.images[key] == crops[(ident, row["num"], view)]["sha256"], key
    return parser.images


def main():
    study = json.loads(DATA.read_text(encoding="utf-8"))
    delta = delta_rows()
    source_checks = validate_sources(study, delta)
    crosscheck_note = validate_crosscheck(study)
    geometry_checks = validate_geometry(study)
    OUT.mkdir(parents=True, exist_ok=True)
    crops = build_crops(study)
    rows = evidence_rows(study)
    write_evidence(rows)
    html = build_html(study, crops, rows)
    REPORT.write_text(html, encoding="utf-8")
    images = verify_html(study, crops)
    lines = [
        f"embedded images: {len(images)} / {EXPECTED_ORIGINALS + EXPECTED_CROPS} decoded (JPEG)",
        f"originals: {EXPECTED_ORIGINALS} / {EXPECTED_ORIGINALS} SHA-256 matched to 63c5c8b image-delta.csv",
        f"zoom crops: {EXPECTED_CROPS} / {EXPECTED_CROPS} SHA-256 matched to embedded data URIs",
        f"evidence rows: {len(rows)}; TSV SHA-256 {sha(EVIDENCE.read_bytes())}",
        f"report SHA-256 {sha(REPORT.read_bytes())}",
        f"report bytes {REPORT.stat().st_size}",
        "baseline checks: " + "; ".join(source_checks[:2]) + " ... (6 images checked)",
        "cross-check: " + crosscheck_note,
        "geometry: " + "; ".join(geometry_checks),
        "orientation/annotation assertions: 18/18 boxes inside image bounds; paired-side rules passed",
        "scale: 0 estimates; only same-photo pixel projection ratios recorded",
        "links: internal anchors only; external links/resources 0; script inline only",
    ]
    VERIFY_TXT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"evidence rows: {len(rows)}")
    print(f"embedded images: {len(images)}")
    print(f"report: {REPORT} ({REPORT.stat().st_size} bytes)")
    print(f"evidence: {EVIDENCE}")
    print(crosscheck_note)


if __name__ == "__main__":
    main()
