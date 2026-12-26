#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成候选图的联表（contact sheet），便于人工判读。"""
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
B = REPO / "build" / "atlas-collection-r20-male-craft"
SH = B / "sheets"

FONTS = ["/System/Library/Fonts/Supplemental/Arial.ttf",
         "/System/Library/Fonts/Helvetica.ttc"]


def font(sz=18):
    for p in FONTS:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def main():
    SH.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(l) for l in open(B / "raw.jsonl")]
    rows = [r for r in rows if "cid" in r]
    cids = sys.argv[1:]
    if cids:
        sel = [r for r in rows if r["cid"] in cids]
    else:
        sel = [r for r in rows if r.get("ok") and min(r["w"], r["h"]) >= 280
               and r["dhash_near"] > 4 and not r.get("dup_in_round")]
    sel.sort(key=lambda r: r["cid"])
    per = 12
    cols = 4
    tw, th = 300, 300
    f = font(17)
    for s in range(math.ceil(len(sel) / per)):
        chunk = sel[s * per:(s + 1) * per]
        sheet = Image.new("RGB", (cols * tw, math.ceil(len(chunk) / cols) * (th + 26)), "white")
        d = ImageDraw.Draw(sheet)
        for i, r in enumerate(chunk):
            p = B / "candidates" / f"{r['cid']}.jpg"
            try:
                im = Image.open(p).convert("RGB")
            except Exception:
                continue
            im.thumbnail((tw - 8, th - 8))
            x = (i % cols) * tw
            y = (i // cols) * (th + 26)
            sheet.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
            d.text((x + 5, y + th + 3), f"{r['cid']} {r['w']}x{r['h']}", fill="black", font=f)
        out = SH / f"sheet-{s+1:02d}.jpg"
        sheet.save(out, quality=88)
        print(out, len(chunk))


if __name__ == "__main__":
    main()
