#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 /tmp/fbr20/<tag> 缩略图拼成带编号的接触表，供构图判读（不入库）。"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

CELL_W, CELL_H, COLS = 300, 420, 5


def main():
    d = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else f"/tmp/fbr20/sheet-{os.path.basename(d.rstrip('/'))}.jpg"
    files = sorted(glob.glob(os.path.join(d, "*.jpg"))) + sorted(glob.glob(os.path.join(d, "*.jpeg")))
    if not files:
        print("no files"); return
    rows = (len(files) + COLS - 1) // COLS
    sheet = Image.new("RGB", (CELL_W * COLS, CELL_H * rows), "white")
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 18)
    except Exception:
        font = ImageFont.load_default()
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB")
        im.thumbnail((CELL_W - 8, CELL_H - 34))
        x = (i % COLS) * CELL_W + 4
        y = (i // COLS) * CELL_H + 28
        sheet.paste(im, (x, y))
        dr.text((x, (i // COLS) * CELL_H + 4), os.path.basename(f).replace(".jpg", ""), fill="black", font=font)
    sheet.save(out, quality=85)
    print(out, sheet.size, len(files))


if __name__ == "__main__":
    main()
