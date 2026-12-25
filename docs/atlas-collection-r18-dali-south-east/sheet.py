#!/usr/bin/env python3
"""Make a labelled contact sheet from downloaded candidates, for visual screening."""
import csv, os, sys, glob
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")


def rows(families=None):
    out = []
    for p in sorted(glob.glob(os.path.join(BUILD, "candidates", "*.csv"))):
        fam = os.path.basename(p)[:-4]
        if families and fam not in families:
            continue
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if int(r["width"] or 0) < 380 or int(r["height"] or 0) < 380:
                continue
            out.append(r)
    return out


def sheet(rows, out_path, cols=6, cell=300):
    n = len(rows)
    rowsn = (n + cols - 1) // cols
    W, H = cols * cell, rowsn * (cell + 22)
    canvas = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(canvas)
    for i, r in enumerate(rows):
        x, y = (i % cols) * cell, (i // cols) * (cell + 22)
        try:
            im = Image.open(os.path.join(HERE, r["local_path"]))
            im.thumbnail((cell - 6, cell - 6))
            canvas.paste(im, (x + 3, y + 3))
        except Exception as e:  # noqa: BLE001
            d.text((x + 5, y + 5), "ERR", fill="red")
        d.text((x + 3, y + cell), f"{r['cand_id']}", fill="black")
    canvas.save(out_path, quality=88)
    print(out_path, canvas.size, n)


if __name__ == "__main__":
    fams = sys.argv[2:] or None
    sheet(rows(fams), sys.argv[1])
