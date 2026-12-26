# -*- coding: utf-8 -*-
"""候选索引表（contact sheet）：给人工快速挑图用，只做缩览，不参与测量。

用法：
  python3 tools/sheets.py fullbody      # 只出"疑似全身正面"的
  python3 tools/sheets.py all           # 全部候选
输出 _work/sheet-XX.jpg（每张 24 格，格上标序号，序号对应 _work/sheet-index.csv）
"""
import csv
import os
import sys

from PIL import Image, ImageDraw

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Image.MAX_IMAGE_PIXELS = None
CELL = (300, 400)
COLS, ROWS = 6, 4
PER = COLS * ROWS

SKIP = ("atlas-bookplates", "jinhua-atlas-pilot/build", "atlas-form-pilot",
        "atlas-evidence-index/build")


def load():
    rows = list(csv.DictReader(open(os.path.join(D, "_work/pool-probed.csv"), encoding="utf-8")))
    out = []
    for r in rows:
        if any(s in r["relpath"] for s in SKIP):
            continue
        fh = float(r["face_h"]) if r.get("face_h") else 0
        H = float(r["h"] or 1)
        r["face_frac"] = fh / H if H else 0
        r["fullbody"] = "yes" if (r.get("face") == "yes" and 0.02 < r["face_frac"] < 0.13
                                  and 1.0 <= float(r["ar"] or 0) <= 2.2) else ""
        out.append(r)
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "fullbody"
    rows = load()
    if mode == "fullbody":
        rows = [r for r in rows if r["fullbody"]]
    rows.sort(key=lambda r: (r["relpath"].rsplit("/", 1)[0], r["relpath"]))
    idx_rows = []
    os.makedirs(os.path.join(D, "_work"), exist_ok=True)
    sheet_no = 0
    for s in range(0, len(rows), PER):
        chunk = rows[s:s + PER]
        canvas = Image.new("RGB", (COLS * CELL[0], ROWS * CELL[1]), "white")
        dr = ImageDraw.Draw(canvas)
        for i, r in enumerate(chunk):
            try:
                im = Image.open(r["abs"]).convert("RGB")
            except Exception:
                continue
            im.thumbnail(CELL)
            cx, cy = (i % COLS) * CELL[0], (i // COLS) * CELL[1]
            canvas.paste(im, (cx + (CELL[0] - im.width) // 2, cy + 18))
            no = s + i + 1
            dr.text((cx + 4, cy + 2), f"{no} {os.path.basename(r['relpath'])[:30]}", fill=(200, 0, 0))
            dr.rectangle([cx, cy, cx + CELL[0] - 1, cy + CELL[1] - 1], outline=(220, 220, 220))
            idx_rows.append({"no": no, "relpath": r["relpath"], "w": r["w"], "h": r["h"],
                             "ipd_est": r.get("ipd_est", ""), "album": r.get("album", ""),
                             "branch_meta": r.get("branch", ""), "caption": r.get("caption", "")[:120]})
        sheet_no += 1
        canvas.save(os.path.join(D, "_work", f"sheet-{mode}-{sheet_no:02d}.jpg"), quality=85)
    with open(os.path.join(D, "_work", f"sheet-index-{mode}.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(idx_rows[0].keys()))
        w.writeheader()
        for r in idx_rows:
            w.writerow(r)
    print(f"{mode}: {len(rows)} imgs -> {sheet_no} sheets")


if __name__ == "__main__":
    main()
