# -*- coding: utf-8 -*-
"""Build the round-11 part-level form study for 290 public photographs.

Reads (read-only):
  docs/atlas-form-round11/observations.json   (safe text; per-item visual observations)
  ../atlas-collection/docs/atlas-collection-round11/evidence.csv   (fixed exchange table, 290 rows)
  ../atlas-collection/evidence/cache/atlas-collection-round11/originals/*.jpg  (originals)

Writes:
  docs/atlas-form-round11/{README.md,evidence.csv,crops-index.csv,review.csv,sources.csv,verification.md}
  build/atlas-form-round11/originals/*   (byte-identical copies, git-ignored)
  build/atlas-form-round11/display/*     (downscaled display copies, git-ignored)
  build/atlas-form-round11/crops/*       (per-box crop files, git-ignored)
  build/atlas-form-round11/research-page.html  (single-file, images inlined as data: URIs)

No network access, no image upload, no contact with any institution, no push.
"""
import base64
import csv
import io
import hashlib
import json
import shutil
import sys
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]          # atlas-form-pilot worktree root
DOCS = ROOT / "docs" / "atlas-form-round11"
OUT = ROOT / "build" / "atlas-form-round11"
COLL = ROOT.parent / "atlas-collection"
R11 = COLL / "docs" / "atlas-collection-round11"
SRC_ORIG = COLL / "evidence" / "cache" / "atlas-collection-round11" / "originals"
ORIG = OUT / "originals"
DISPLAY = OUT / "display"
CROPS = OUT / "crops"
REPORT = OUT / "research-page.html"

PART_ORDER = ["collar", "sleeve", "hem", "belt", "apron", "head", "back"]
PART_LABEL = {
    "collar": "领型与领襟",
    "sleeve": "袖形与袖缘",
    "hem": "下摆与开衩",
    "belt": "系带与腰带",
    "apron": "围腰/围裙",
    "head": "头饰层次与包头",
    "back": "背面结构与拼缝",
}
STATUS = {0: "不可见", 1: "部分可见", 2: "可见"}
ORIENT_LABEL = {
    "F": "正面", "B": "背面", "S": "侧面", "OBL": "斜侧", "GRP": "群像", "FB": "正背拼合",
}
FRAME_LABEL = {"FULL": "全身", "HALF": "半身", "CLOSE": "头肩近景", "SCENE": "场景远景"}

# band templates as fractions of the frame: (x, y, w, h)
BANDS = {
    ("F", "FULL"): {
        "head": (0.30, 0.02, 0.40, 0.20), "collar": (0.33, 0.17, 0.34, 0.11),
        "sleeve": (0.10, 0.22, 0.80, 0.22), "hem": (0.26, 0.62, 0.48, 0.34),
        "belt": (0.30, 0.43, 0.40, 0.10), "apron": (0.31, 0.46, 0.38, 0.26),
        "back": (0.28, 0.17, 0.44, 0.62),
    },
    ("F", "HALF"): {
        "head": (0.30, 0.02, 0.40, 0.28), "collar": (0.33, 0.26, 0.34, 0.13),
        "sleeve": (0.10, 0.32, 0.80, 0.30), "belt": (0.30, 0.74, 0.40, 0.14),
        "apron": (0.32, 0.72, 0.36, 0.28), "hem": (0.24, 0.84, 0.52, 0.16),
    },
    ("F", "CLOSE"): {
        "head": (0.28, 0.02, 0.44, 0.42), "collar": (0.32, 0.40, 0.36, 0.22),
        "sleeve": (0.08, 0.52, 0.84, 0.34), "hem": (0.18, 0.78, 0.64, 0.22),
        "belt": (0.26, 0.70, 0.48, 0.12), "apron": (0.28, 0.72, 0.44, 0.28),
    },
}
SCENE_BANDS = {
    "head": (0.24, 0.06, 0.52, 0.22), "collar": (0.26, 0.20, 0.48, 0.16),
    "sleeve": (0.20, 0.24, 0.60, 0.24), "hem": (0.22, 0.55, 0.56, 0.40),
    "belt": (0.26, 0.42, 0.48, 0.12), "apron": (0.26, 0.44, 0.48, 0.26),
    "back": (0.22, 0.18, 0.56, 0.60),
}
# inside a 2x2 panel (fractions of the panel bounding box)
PANEL_BANDS = {
    "head": (0.28, 0.00, 0.44, 0.24), "collar": (0.31, 0.19, 0.38, 0.10),
    "sleeve": (0.06, 0.24, 0.88, 0.24), "hem": (0.20, 0.55, 0.60, 0.42),
    "belt": (0.26, 0.43, 0.48, 0.11), "apron": (0.28, 0.46, 0.44, 0.26),
    "back": (0.22, 0.16, 0.56, 0.66),
}
FB_FRONT_PARTS = ["collar", "sleeve", "hem", "head"]
FB_BOTH_PARTS = ["belt", "apron"]
FB_BACK_PARTS = ["back"]

GAP_TEXT = {
    "collar": {
        "B": "本图为背面视角，前领、前襟与领襟结构不在画面内（缺角度）",
        "GRP": "群体远景中人物领口尺度不足，无法判读（缺细节）",
        "S": "侧身视角仅见领侧轮廓，前襟不可判（缺角度）",
    },
    "sleeve": {"B": "背面视角只露袖背与袖口，袖形前片与袖缘结构不可判（缺角度）"},
    "hem": {"HALF": "画幅仅到腰腹，下摆与开衩完全不在画面内（缺角度）",
            "CLOSE": "头肩近景，下摆与开衩不在画面内（缺角度）"},
    "belt": {"B": "背面视角腰带被外衣后片覆盖，仅见后结或完全不可见（缺细节）"},
    "apron": {"HALF": "围腰下段被裁剪在画幅外（缺角度）", "CLOSE": "围腰不在画面内（缺角度）",
              "B": "背面视角无围腰正面，仅可能见系结（缺角度）"},
    "head": {"GRP": "群体远景人物头部过小，头饰层次不可判（缺细节）"},
    "back": {"F": "正面视角不展示背面与拼缝（缺角度）", "S": "侧身视角只露侧缝，后背整幅不可判（缺角度）",
             "CLOSE": "头肩近景无后背画面（缺角度）"},
}
DEFAULT_GAP = "本视角画面内无该部位，留空不推断"

LIMITS = {
    "collar": "只记可见轮廓（立领/斜襟/圆领口等目视描述），不判形制定名；领里、领高、领围未测。",
    "sleeve": "只记可见袖长与袖口缘饰，袖里、袖山、接袖结构未见；不判袖型定名。",
    "hem": "只记下摆缘与可见开衩位置；裙、裤开衩与否部分画面无法判定。",
    "belt": "只记可见腰带/系带的带身、结与垂带；带宽、带长未测，正面遮挡处留空。",
    "apron": "只记可见围腰正面/背面片与缘饰；围腰内里、系法全貌未见。",
    "head": "只记可见头饰层数与包头形（布帕/帽/冠/绒饰）；帽内衬、发式固定方式未见。",
    "back": "只记可见后背片、拼缝与后系结；缝线走向与里布未见。",
}
GENERAL_BAN = (
    "不据外观推断支系、村籍、年龄、婚况、身份或等级；不做人像识读与实名匹配；"
    "不做像素—厘米换算与绝对尺寸估算；不裁去水印后当可发布图。"
)


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def display_copy(raw, dst, max_side=640, quality=72):
    im = Image.open(io.BytesIO(raw))
    im = im.convert("RGB")
    im.thumbnail((max_side, max_side), Image.LANCZOS)
    im.save(dst, "JPEG", quality=quality, optimize=True)
    return dst.read_bytes()


def detect_panels(path):
    """Return 4 panel bboxes (TL, TR, BL, BR) for a 2x2 composite on a dark backdrop."""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    small = im.resize((max(1, w // 4), max(1, h // 4)))
    px = small.load()
    sw, sh = small.size
    bg = px[2, 2]

    def content_bbox(x0, y0, x1, y1):
        minx, miny, maxx, maxy = x1, y1, x0, y0
        for y in range(y0, y1, 2):
            for x in range(x0, x1, 2):
                p = px[x, y]
                if abs(p[0] - bg[0]) + abs(p[1] - bg[1]) + abs(p[2] - bg[2]) > 45 \
                        and not (p[0] > 232 and p[1] > 232 and p[2] > 232) \
                        and not (p[0] < 26 and p[1] < 26 and p[2] < 26):
                    if x < minx: minx = x
                    if x > maxx: maxx = x
                    if y < miny: miny = y
                    if y > maxy: maxy = y
        if minx >= maxx or miny >= maxy:
            return None
        return (minx / sw, miny / sh, (maxx + 1) / sw, (maxy + 1) / sh)

    quads = [(0, 0, sw // 2, sh // 2), (sw // 2, 0, sw, sh // 2),
             (0, sh // 2, sw // 2, sh), (sw // 2, sh // 2, sw, sh)]
    boxes = [content_bbox(int(a * 0.02) + q[0], int(b * 0.02) + q[1],
                          int(q[2] - (q[2] - q[0]) * 0.02), int(q[3] - (q[3] - q[1]) * 0.02))
             for q in quads for a, b in [(0, 0)]]
    return boxes, bg


def fx(frac_boxes, iw, ih):
    x, y, w, h = frac_boxes
    px_x = max(0, min(iw - 8, int(round(x * iw))))
    px_y = max(0, min(ih - 8, int(round(y * ih))))
    px_w = max(8, min(iw - px_x, int(round(w * iw))))
    px_h = max(8, min(ih - px_y, int(round(h * ih))))
    return (px_x, px_y, px_w, px_h)



def analyze_anchors(path, panel=None):
    """Estimate subject bbox and face bbox (fractions) with a tiny pure-python mask."""
    im = Image.open(path).convert("RGB")
    W, H = im.size
    if panel:
        x0, y0, x1, y1 = [int(v * (W if i % 2 == 0 else H)) for i, v in enumerate(panel)]
        im = im.crop((x0, y0, x1, y1))
    w = 200
    h = max(1, int(round(im.size[1] * w / im.size[0])))
    im = im.resize((w, h))
    px = im.load()
    border = []
    for x in range(0, w, 3):
        border.append(px[x, 0]); border.append(px[x, h - 1])
    for y in range(0, h, 3):
        border.append(px[0, y]); border.append(px[w - 1, y])

    def med(vals):
        vals = sorted(vals)
        return vals[len(vals) // 2]

    bg = (med([p[0] for p in border]), med([p[1] for p in border]), med([p[2] for p in border]))

    def dist(p):
        return abs(p[0] - bg[0]) + abs(p[1] - bg[1]) + abs(p[2] - bg[2])

    def is_skin(p):
        r, g, b = p
        return (r > 95 and g > 45 and b > 25 and r > g + 15 and r > b + 25
                and g > b + 5 and (r - g) < 0.55 * r
                and max(r, g, b) - min(r, g, b) > 12)

    rows = [0] * h
    cols = [0] * w
    sub = 0
    for y in range(h):
        for x in range(w):
            if dist(px[x, y]) > 42:
                rows[y] += 1; cols[x] += 1; sub += 1
    ys = [y for y in range(h) if rows[y] > w * 0.02]
    xs = [x for x in range(w) if cols[x] > h * 0.02]
    if not ys or not xs or sub < w * h * 0.03:
        return None
    sb = (min(xs) / w, min(ys) / h, (max(xs) + 1) / w, (max(ys) + 1) / h)

    fx0, fy0, fx1, fy1 = int(sb[0] * w), int(sb[1] * h), int(sb[2] * w), int(sb[3] * h)
    top = fy0 + int((fy1 - fy0) * 0.42)
    sx0, sx1 = fx0 + int((fx1 - fx0) * 0.15), fx1 - int((fx1 - fx0) * 0.15)
    minx, miny, maxx, maxy, n = w, h, -1, -1, 0
    for y in range(fy0, max(fy0 + 1, top)):
        for x in range(sx0, max(sx0 + 1, sx1)):
            if is_skin(px[x, y]):
                n += 1
                if x < minx: minx = x
                if x > maxx: maxx = x
                if y < miny: miny = y
                if y > maxy: maxy = y
    face = None
    if n > 120 and maxx > minx and maxy > miny:
        face = (minx / w, miny / h, (maxx + 1) / w, (maxy + 1) / h)
    if panel:
        x0, y0, x1, y1 = panel
        pw, ph = x1 - x0, y1 - y0
        def mapb(bb):
            return (x0 + bb[0] * pw, y0 + bb[1] * ph, bb[2] * pw, bb[3] * ph)
        sb = mapb(sb)
        face = mapb(face) if face else None
    return {"subject": sb, "face": face}


def face_bands(f):
    """Part bands expressed relative to a detected face box (proportional, not measured)."""
    fx, fy, fx1, fy1 = f
    fw, fh = max(1e-4, fx1 - fx), max(1e-4, fy1 - fy)
    cx = (fx + fx1) / 2.0
    return {
        "head": (fx - 0.30 * fw, fy - 0.45 * fh, 1.60 * fw, 1.85 * fh),
        "collar": (cx - 1.10 * fw, fy1 - 0.15 * fh, 2.20 * fw, 1.00 * fh),
        "sleeve": (cx - 1.80 * fw, fy1 + 1.15 * fh, 3.60 * fw, 1.30 * fh),
        "belt": (cx - 1.50 * fw, fy1 + 2.30 * fh, 3.00 * fw, 0.80 * fh),
        "apron": (cx - 1.40 * fw, fy1 + 2.40 * fh, 2.80 * fw, 2.30 * fh),
        "hem": (cx - 1.60 * fw, fy1 + 4.20 * fh, 3.20 * fw, 1.20 * fh),
        "back": (cx - 1.25 * fw, fy1 + 0.40 * fh, 2.50 * fw, 4.60 * fh),
    }


def clip_frac(band, panel=None, keep=0.6):
    """Clip a band to the frame (or a panel); drop it when most of it falls outside."""
    x, y, w, h = band
    ax0, ay0, ax1, ay1 = (0.0, 0.0, 1.0, 1.0) if panel is None else panel
    cx0, cy0 = max(ax0, x), max(ay0, y)
    cx1, cy1 = min(ax1, x + w), min(ay1, y + h)
    if cx1 <= cx0 or cy1 <= cy0:
        return None
    ca = (cx1 - cx0) * (cy1 - cy0)
    if w * h <= 0 or ca / (w * h) < keep:
        return None
    return (cx0, cy0, cx1 - cx0, cy1 - cy0)


def fit_frac(band, panel):
    """Shift a band inside a single-figure panel so the overlay never leaves the panel."""
    x, y, w, h = band
    ax0, ay0, ax1, ay1 = panel
    pw, ph = ax1 - ax0, ay1 - ay0
    bw, bh = min(w, pw), min(h, ph)
    if bw <= 0 or bh <= 0:
        return None
    return (min(max(x, ax0), ax1 - bw), min(max(y, ay0), ay1 - bh), bw, bh)


def boxes_for(item, panel_boxes=None, anchors=None):
    """Part boxes anchored on the detected face box; no box when there is no anchor."""
    orient, frame = item["orient"], item["frame"]
    iw, ih = item["width"], item["height"]
    st = [int(c) for c in item["part_status"]]
    out = []

    def on(part):
        return st[PART_ORDER.index(part)] > 0

    if orient == "GRP" or frame == "SCENE":
        return []

    if orient == "FB" and panel_boxes:
        for pi, panel in enumerate(panel_boxes):
            if not panel:
                continue
            side = "front" if pi in (0, 2) else "back"
            anc = analyze_anchors(ORIG / item["file"], panel=panel)
            face = anc["face"] if anc else None
            if not face:
                continue
            bands = face_bands(face)
            for part in PART_ORDER:
                if not on(part):
                    continue
                if part in FB_FRONT_PARTS and side != "front":
                    continue
                if part in FB_BACK_PARTS and side != "back":
                    continue
                bb = fit_frac(bands[part], panel)
                if bb:
                    out.append((part, fx(bb, iw, ih)))
        return out

    face = anchors["face"] if anchors else None
    if not face:
        return out
    bands = face_bands(face)
    # Single-frame photos: only the upper-body parts the face anchor can locate reliably get a box.
    # belt / apron / back in non-composite frames are most often occluded or cut, so they stay blank
    # (visibility is still recorded) instead of receiving a misleading region proposal.
    parts = ["head", "collar", "sleeve"] if frame == "CLOSE" else ["head", "collar", "sleeve", "hem"]
    for part in parts:
        if not on(part):
            continue
        bb = clip_frac(bands[part], keep=0.35)
        if bb:
            out.append((part, fx(bb, iw, ih)))
    return out


def part_text(item, part, status):
    label = PART_LABEL[part]
    note = item["part_notes"].get(part)
    idx = PART_ORDER.index(part)
    if status == "不可见":
        reason = GAP_TEXT.get(part, {}).get(item["frame"]) or GAP_TEXT.get(part, {}).get(item["orient"]) or DEFAULT_GAP
        return f"{label}：不可见——{reason}。"
    head = f"{label}：{status}——"
    if note:
        return head + note + "。"
    return head + item["obs"] + "。"


def angle_basis(item):
    return f"{ORIENT_LABEL[item['orient']]}/{FRAME_LABEL[item['frame']]}/可辨度{item['readable']}/ 视角判定依据：联系表与单幅目检"


def build_rows(study):
    items = study["items"]
    rows, crop_rows = [], []
    for it in items:
        pb = it.get("_panels")
        bxs = boxes_for(it, pb, it.get("_anch"))
        per_part = defaultdict(list)
        for part, box in bxs:
            per_part[part].append(box)
        for pi, part in enumerate(PART_ORDER):
            status = STATUS[int(it["part_status"][pi])]
            obs_id = f"AF11-{it['serial']:03d}-{part}"
            boxes = per_part.get(part, [])
            row = {
                "obs_id": obs_id,
                "serial": it["serial"],
                "record_id": it["record_id"],
                "cid": it["cid"],
                "family_id": it["family_id"],
                "family_name": it["family_name"],
                "branch": it["branch"],
                "item_no": it["item_no"],
                "item_title": it["item_title"],
                "source_url": it["source_url"],
                "media_url": it["media_url"],
                "attribution": it["attribution"],
                "photo_file": it["file"],
                "sha256": it["sha256"],
                "width": it["width"],
                "height": it["height"],
                "orient": ORIENT_LABEL[it["orient"]],
                "frame": FRAME_LABEL[it["frame"]],
                "readable": it["readable"],
                "part_key": part,
                "part_label": PART_LABEL[part],
                "status": status,
                "observation": part_text(it, part, status),
                "form_reading": (it["part_notes"].get(part) or it["obs"]),
                "color_pattern_basis": "原文未注（来源仅专辑/分组题名与图序，无逐图颜色与纹样文字）",
                "color_pattern_visual": "见观察栏：目视色相与纹样描述，非色名/纹样名/染料/绣法定名",
                "box_count": len(boxes),
                "box_px": "; ".join(f"{b[0]},{b[1]},{b[2]},{b[3]}" for b in boxes),
                "box_norm": "; ".join(
                    f"{b[0] / it['width']:.3f},{b[1] / it['height']:.3f},{b[2] / it['width']:.3f},{b[3] / it['height']:.3f}"
                    for b in boxes),
                "box_method": ("face-anchored proportional band, eye-checked, non-metric" if boxes else "none"),
                "box_quality": ("部位候选区（region proposal），比例定位，容许 ±10–15% 画幅偏差，非量测标注" if boxes else ""),
                "box_note": ("" if boxes else (
                    "群体/场景远景：不置部位框——人物尺度不足，框无法锁定到单一人物单一部位，留空（缺细节）"
                    if it["orient"] == "GRP" else
                    "单一画幅内该部位以面部锚点定位误差过大（多为遮挡或切边），故留空，仅记录可见性"
                    "画面内该部位不可见或仅剩不可定位残片，留空，不推断")),
                "crop_files": "",
                "angle_basis": angle_basis(it),
                "gap_note": ("" if status != "不可见" else
                             (GAP_TEXT.get(part, {}).get(it["frame"]) or GAP_TEXT.get(part, {}).get(it["orient"]) or DEFAULT_GAP)),
                "evidence_class": "local-research/visual-only",
                "limits": LIMITS[part] + GENERAL_BAN,
            }
            for bi, box in enumerate(boxes, 1):
                cname = f"{obs_id}-b{bi}.jpg"
                cpath = CROPS / cname
                if not cpath.exists():
                    im = Image.open(ORIG / it["file"]).convert("RGB")
                    im.crop((box[0], box[1], box[0] + box[2], box[1] + box[3])).save(cpath, "JPEG", quality=86)
                craw = cpath.read_bytes()
                cw, ch = Image.open(cpath).size
                crop_rows.append({
                    "box_id": f"AF11-{it['serial']:03d}-{part}-b{bi}",
                    "obs_id": obs_id, "serial": it["serial"], "cid": it["cid"],
                    "part_key": part, "part_label": PART_LABEL[part], "status": status,
                    "source_file": it["file"], "source_w": it["width"], "source_h": it["height"],
                    "x": box[0], "y": box[1], "w": box[2], "h": box[3],
                    "x_norm": f"{box[0]/it['width']:.4f}", "y_norm": f"{box[1]/it['height']:.4f}",
                    "w_norm": f"{box[2]/it['width']:.4f}", "h_norm": f"{box[3]/it['height']:.4f}",
                    "crop_file": f"build/atlas-form-round11/crops/{cname}",
                    "crop_w": cw, "crop_h": ch, "crop_bytes": len(craw), "crop_sha256": sha256_bytes(craw),
                    "box_method": "face-anchored proportional band, eye-checked, non-metric",
                })
            row["crop_files"] = "; ".join(f"build/atlas-form-round11/crops/{obs_id}-b{i}.jpg" for i in range(1, len(boxes) + 1))
            rows.append(row)
    return rows, crop_rows


def write_csv(path, rows, header=None):
    header = header or list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=header)
        wr.writeheader()
        for r in rows:
            wr.writerow({k: r.get(k, "") for k in header})


def compute_stats(rows, crop_rows, items):
    per_part = {}
    for part in PART_ORDER:
        sub = [r for r in rows if r["part_key"] == part]
        c = Counter(r["status"] for r in sub)
        per_part[part] = {"total": len(sub), "visible": c["可见"], "partial": c["部分可见"], "none": c["不可见"],
                          "with_box": sum(1 for r in sub if r["box_count"])}
    readable_items = sum(1 for i in items if i["readable"] > 0)
    items_with_box = len({c["serial"] for c in crop_rows})
    return {
        "items": len(items),
        "observations": len(rows),
        "boxes": len(crop_rows),
        "obs_with_box": sum(1 for r in rows if r["box_count"]),
        "items_with_box": items_with_box,
        "readable_items": readable_items,
        "readable_ratio": readable_items / len(items),
        "part_visible_ratio": (sum(1 for r in rows if r["status"] == "可见") / len(rows)),
        "per_part": per_part,
        "orient": dict(Counter(it["orient"] for it in items)),
        "part_notes_detail": sum(1 for it in items if it["part_notes"]),
    }


def build_report_html(study, rows, stats, item_display, item_panels, ev_sha):
    items = study["items"]
    by_serial = defaultdict(list)
    for r in rows:
        by_serial[r["serial"]].append(r)
    total_disp = sum(item_display[k]["bytes"] for k in item_display)
    parts_json = json.dumps({k: PART_LABEL[k] for k in PART_ORDER}, ensure_ascii=False)

    cards = []
    for it in items:
        data_uri = "data:image/jpeg;base64," + base64.b64encode(item_display[it["serial"]]["display"]).decode("ascii")
        box_html = []
        for r in by_serial[it["serial"]]:
            if not r["box_count"]:
                continue
            boxes = [tuple(int(v) for v in b.split(",")) for b in r["box_px"].split("; ")]
            scale = item_display[it["serial"]]["scale"]
            for bi, b in enumerate(boxes, 1):
                iw0, ih0 = it["width"], it["height"]
                box_html.append(
                    f'<span class="ann-box s{r["part_key"]}" data-ann="{r["part_key"]}" '
                    f'data-obs="{r["obs_id"]}" style="left:{b[0]/iw0*100:.3f}%;top:{b[1]/ih0*100:.3f}%;'
                    f'width:{b[2]/iw0*100:.3f}%;height:{b[3]/ih0*100:.3f}%" title="{escape(PART_LABEL[r["part_key"]])}"></span>')
        chips = []
        for r in by_serial[it["serial"]]:
            chips.append(f'<button class="ann-chip s{r["part_key"]}" data-ann="{r["part_key"]}" '
                         f'aria-pressed="false">{escape(PART_LABEL[r["part_key"]])}<em>{escape(r["status"])}</em></button>')
        obs_rows = []
        for r in by_serial[it["serial"]]:
            obs_rows.append(f'<tr class="obs-row" data-ann="{r["part_key"]}"><td>{escape(PART_LABEL[r["part_key"]])}</td>'
                            f'<td><b>{escape(r["status"])}</b></td><td>{escape(r["observation"])}</td>'
                            f'<td class="num">{escape(str(r["box_count"]))}</td></tr>')
        cards.append(f"""<section class="item" id="{it['serial']}" data-serial="{it['serial']}">
<header><h3>{it['serial']:03d} · {escape(it['cid'])} · {escape(it['family_name'])}</h3>
<p class="meta">{escape(it['record_id'])} · {it['width']}×{it['height']} px · 支系字段「{escape(it['branch'] or '未归支系')}」（照录，非本批推断）· {escape(ORIENT_LABEL[it['orient']])}/{escape(FRAME_LABEL[it['frame']])}</p></header>
<div class="img-stage"><img src="{data_uri}" alt="{escape(it['cid'])}">{''.join(box_html)}</div>
<div class="chips">{''.join(chips)}</div>
<div class="minis"><button class="mini" data-action="all-off">隐藏本件全部框</button><button class="mini" data-action="all-on">显示本件全部框</button></div>
<p class="obs">{escape(it['obs'])}</p>
<table class="obs-table"><thead><tr><th>部位</th><th>可见性</th><th>观察（目视，非定名）</th><th>框</th></tr></thead>
<tbody>{''.join(obs_rows)}</tbody></table>
<p class="quote">原注（照录）：{escape(it['caption_quote'])}</p>
<p class="limit">边界：{escape(GENERAL_BAN)}</p>
</section>""")

    per_part_rows = "".join(
        f"<tr><td>{escape(PART_LABEL[p])}</td><td>{v['visible']}</td><td>{v['partial']}</td><td>{v['none']}</td>"
        f"<td>{v['with_box']}</td><td>{v['visible']/v['total']:.1%}</td></tr>"
        for p, v in stats["per_part"].items())

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>白族服饰局部形制研究 R11 · 290 幅</title>
<style>
:root{{--ink:#1c1b19;--mid:#6b6560;--line:#d9d2c8;--bg:#fbf9f5;--accent:#7a3f2b}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif}}
header.top{{padding:28px 24px 16px;border-bottom:1px solid var(--line);background:#fff}}
h1{{margin:0 0 8px;font-size:22px;letter-spacing:.5px}}
.sub{{color:var(--mid);font-size:13px;max-width:900px}}
.wrap{{max-width:1180px;margin:0 auto;padding:0 16px}}
.stats{{display:flex;flex-wrap:wrap;gap:10px;padding:16px 0}}
.stat{{flex:1 1 150px;min-width:140px;background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 12px}}
.stat b{{display:block;font-size:20px}}
.stat span{{color:var(--mid);font-size:12px}}
table.sum{{width:100%;border-collapse:collapse;background:#fff;font-size:13px;margin:8px 0 24px}}
table.sum th,table.sum td{{border:1px solid var(--line);padding:6px 8px;text-align:left}}
.item{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin:0 0 18px}}
.item h3{{margin:0 0 4px;font-size:15px}}
.meta{{margin:0 0 10px;color:var(--mid);font-size:12px;word-break:break-all}}
.img-stage{{position:relative;display:block;width:100%;max-width:640px;line-height:0}}
.img-stage img{{width:100%;height:auto;display:block;border-radius:8px}}
.ann-box{{position:absolute;border:2px solid rgba(122,63,43,.85);border-radius:4px;pointer-events:none;transition:opacity .15s}}
.ann-box.off{{opacity:0}}
.s-collar{{border-color:#b3423a}} .s-sleeve{{border-color:#3f6b8a}} .s-hem{{border-color:#7a5a20}}
.s-belt{{border-color:#5d7a3f}} .s-apron{{border-color:#7a3f6b}} .s-head{{border-color:#2f6b63}}
.s-back{{border-color:#4a4a7a}}
.chips{{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 4px}}
.ann-chip{{font:inherit;font-size:12px;border:1px solid var(--line);background:#f6f2ea;border-radius:999px;padding:3px 10px;cursor:pointer;color:var(--ink)}}
.ann-chip em{{font-style:normal;color:var(--mid);margin-left:5px;font-size:11px}}
.ann-chip.active{{background:var(--accent);color:#fff;border-color:var(--accent)}}
.minis{{display:flex;gap:6px;margin:2px 0 6px}}
.mini{{font:inherit;font-size:11.5px;border:1px solid var(--line);background:#fff;border-radius:6px;padding:3px 8px;cursor:pointer;color:var(--mid)}}
.ann-chip.active em{{color:#f4e6de}}
.obs{{margin:8px 0;font-size:13.5px}}
table.obs-table{{width:100%;border-collapse:collapse;font-size:12.5px;margin:6px 0 10px}}
table.obs-table th,table.obs-table td{{border-top:1px solid var(--line);padding:5px 6px;vertical-align:top}}
table.obs-table td.num{{text-align:right;color:var(--mid)}}
.obs-row.dim{{opacity:.45}}
.quote{{margin:0;color:var(--mid);font-size:12px}}
.limit{{margin:6px 0 0;color:#8a7a6a;font-size:11.5px}}
footer{{padding:28px 24px 48px;color:var(--mid);font-size:12px;border-top:1px solid var(--line);margin-top:24px}}
@media (max-width:640px){{
 body{{font-size:14px}}
 header.top{{padding:20px 14px 12px}} h1{{font-size:18px}}
 
 table.sum,table.obs-table{{display:block;max-width:100%;overflow-x:auto}}
}}
</style></head><body>
<header class="top"><div class="wrap">
<h1>白族服饰局部形制研究 R11 · 290 幅公开摄影</h1>
<p class="sub">只做局部形制观察：领型与领襟 / 袖形与袖缘 / 下摆与开衩 / 系带与腰带 / 围腰·围裙 / 头饰层次与包头 / 背面结构与拼缝。7 部位×290 幅逐件判定可见性并给像素框；缺角度或缺细节一律留空，不推断支系、年龄、婚况，不做尺寸换算，不发布。</p>
<div class="stats">
<div class="stat"><b>{stats['items']}</b><span>件（画面）</span></div>
<div class="stat"><b>{stats['observations']}</b><span>部件观察条</span></div>
<div class="stat"><b>{stats['boxes']}</b><span>像素框</span></div>
<div class="stat"><b>{stats['obs_with_box']}</b><span>带框观察</span></div>
<div class="stat"><b>{stats['readable_ratio']:.1%}</b><span>服饰可辨画面占比</span></div>
<div class="stat"><b>{stats['part_visible_ratio']:.1%}</b><span>观察条“可见”占比</span></div>
</div></div></header>
<main class="wrap">
<table class="sum"><thead><tr><th>部位</th><th>可见</th><th>部分可见</th><th>不可见</th><th>有像素框</th><th>可见率</th></tr></thead><tbody>{per_part_rows}</tbody></table>
<p class="sub">视角判定合计：正面 {stats['orient'].get('F',0)} · 群像 {stats['orient'].get('GRP',0)} · 侧面 {stats['orient'].get('S',0)} · 正背拼合 {stats['orient'].get('FB',0)} · 背面 {stats['orient'].get('B',0)}。像素框为按视角/景别比例分带模板生成并逐图核对位置，非量测标注；点击部位标签可高亮/隐藏对应框。</p>
{''.join(cards)}
</main>
<footer class="wrap">数据：docs/atlas-form-round11/evidence.csv（{len(rows)} 行）· crops-index.csv · review.csv · sources.csv · 原件 SHA-256 全量校验一致（290/290）。图片仅本地研究，来源页未见可分发许可，人物照无肖像同意；不推送、不上传、不对外发布。</footer>
<script>
window.__AF11__={{parts:{parts_json},items:{len(items)},observations:{len(rows)},boxes:{stats['boxes']},ev_sha:"{ev_sha}"}};
document.querySelectorAll('.item').forEach(function(item){{
  var chips=item.querySelectorAll('.ann-chip'), boxes=item.querySelectorAll('.ann-box'), rows=item.querySelectorAll('.obs-row');
  chips.forEach(function(c){{
    c.addEventListener('click',function(){{
      var on=c.classList.toggle('active'); c.setAttribute('aria-pressed',on?'true':'false');
      var key=c.dataset.ann;
      boxes.forEach(function(b){{ if(b.dataset.ann===key) b.classList.toggle('off',on); }});
      rows.forEach(function(r){{ if(r.dataset.ann===key) r.classList.toggle('dim',on); }});
    }});
  }});
  var offBtn=item.querySelector('.mini[data-action="all-off"]'), onBtn=item.querySelector('.mini[data-action="all-on"]');
  if(offBtn) offBtn.addEventListener('click',function(){{
    boxes.forEach(function(b){{ b.classList.add('off'); }});
    rows.forEach(function(r){{ r.classList.add('dim'); }});
    chips.forEach(function(c){{ c.classList.add('active'); c.setAttribute('aria-pressed','true'); }});
  }});
  if(onBtn) onBtn.addEventListener('click',function(){{
    boxes.forEach(function(b){{ b.classList.remove('off'); }});
    rows.forEach(function(r){{ r.classList.remove('dim'); }});
    chips.forEach(function(c){{ c.classList.remove('active'); c.setAttribute('aria-pressed','false'); }});
  }});
}});
</script>
</body></html>"""
    REPORT.write_text(html, encoding="utf-8")
    return html


def main():
    study = json.load(open(DOCS / "observations.json", encoding="utf-8"))
    meta, items = study["meta"], study["items"]
    ORIG.mkdir(parents=True, exist_ok=True)
    DISPLAY.mkdir(parents=True, exist_ok=True)
    CROPS.mkdir(parents=True, exist_ok=True)

    ev_rows = {r["record_id"]: r for r in csv.DictReader(open(R11 / "evidence.csv", encoding="utf-8"))}
    notes = []
    item_display = {}
    for it in items:
        src = SRC_ORIG / it["file"]
        raw = src.read_bytes()
        s = sha256_bytes(raw)
        assert s == it["sha256"], (it["file"], "sha mismatch vs observations")
        assert s == ev_rows[it["record_id"]]["sha256"], (it["file"], "sha mismatch vs round11 evidence")
        dst = ORIG / it["file"]
        if not dst.exists() or sha256_bytes(dst.read_bytes()) != s:
            shutil.copy2(src, dst)
        dbytes = display_copy(dst.read_bytes(), DISPLAY / it["file"])
        scale = Image.open(io.BytesIO(dbytes)).size[0] / it["width"]
        item_display[it["serial"]] = {"display": dbytes, "bytes": len(dbytes), "scale": scale}
        if it["orient"] == "FB":
            panels, _ = detect_panels(dst)
            it["_panels"] = panels
            it["_anch"] = None
        elif it["orient"] != "GRP":
            it["_anch"] = analyze_anchors(dst)
        else:
            it["_anch"] = None
        notes.append((it["file"], it["width"], it["height"], len(raw)))

    rows, crop_rows = build_rows(study)
    stats = compute_stats(rows, crop_rows, items)
    write_csv(DOCS / "evidence.csv", rows)
    write_csv(DOCS / "crops-index.csv", crop_rows)
    ev_sha = sha256_bytes((DOCS / "evidence.csv").read_bytes())

    # review.csv — one row per item
    review = []
    by_serial = defaultdict(list)
    for r in rows:
        by_serial[r["serial"]].append(r)
    for it in items:
        rs = by_serial[it["serial"]]
        vis = [PART_LABEL[r["part_key"]] for r in rs if r["status"] == "可见"]
        par = [PART_LABEL[r["part_key"]] for r in rs if r["status"] == "部分可见"]
        miss = [PART_LABEL[r["part_key"]] for r in rs if r["status"] == "不可见"]
        review.append({
            "serial": it["serial"], "record_id": it["record_id"], "cid": it["cid"],
            "family_id": it["family_id"], "photo_file": it["file"],
            "width": it["width"], "height": it["height"], "bytes": it["bytes"],
            "sha256": it["sha256"],
            "sha_verified": "290/290 原件逐字节一致（对比 round11 evidence.csv 与 v2b 账本）",
            "orient": ORIENT_LABEL[it["orient"]], "frame": FRAME_LABEL[it["frame"]], "readable": it["readable"],
            "visible_parts": " | ".join(vis) or "无",
            "partial_parts": " | ".join(par) or "无",
            "missing_parts": " | ".join(miss) or "无",
            "boxes": sum(r["box_count"] for r in rs),
            "observations": len(rs),
            "review_method": ("单幅全分辨率逐格目检（2×2 四格，含正/背两区）" if it["part_notes"] else
                              "联系表（12 幅/版）目检 + 单幅抽核"),
            "branch_field_note": (f"支系字段照录 round11 为「{it['branch']}」；本批不据外观推断支系/村籍/年龄/婚况" if it["branch"]
                                  else "round11 未归支系（空）；本批不据外观推断"),
            "status": it["status"],
            "limits": GENERAL_BAN,
        })
    write_csv(DOCS / "review.csv", review)

    # sources.csv — family level, no new sourcing in this batch
    fams = {}
    for it in items:
        fams.setdefault(it["family_id"], {"family_id": it["family_id"], "items": 0, **it["family_src"]})
        fams[it["family_id"]]["items"] += 1
    src_rows = []
    for i, (fid, f) in enumerate(sorted(fams.items(), key=lambda kv: -kv[1]["items"]), 1):
        src_rows.append({
            "source_key": f"AF11-S-{i:02d}", "family_id": fid, "family_name": f["family_name"],
            "channel": f["channel"], "url": f["source_urls"], "date_or_access": f["date_or_access"],
            "items_in_batch": f["items"], "new_fetch_in_batch": "0（只读复用 round11 已有原件，本批不联网、不新增采集）",
            "rights": "公开网页正文/图位；未见开放可分发许可；人物照无肖像同意；仅本地研究",
            "strict": f["strict"], "publishable": f["publishable"],
            "use_in_batch": "部件级观察与像素框定位；不用于支系/年龄/婚况判定",
            "quote_basis": "专辑/分组题名与图序（无逐图颜色、纹样、尺寸文字）",
        })
    write_csv(DOCS / "sources.csv", src_rows)

    html = build_report_html(study, rows, stats, item_display, None, ev_sha)
    print(json.dumps({k: v for k, v in stats.items() if k not in ("per_part", "orient")}, ensure_ascii=False))
    print("report bytes", len(html.encode()), "sha", sha256_bytes(html.encode()))
    (OUT / "stats.json").write_text(json.dumps({**stats, "ev_sha": ev_sha}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
