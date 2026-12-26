# -*- coding: utf-8 -*-
"""瞳心读数辅助：在给定的小窗内取最暗像素簇的质心，画出十字，供人工复核。

用法：
  python3 tools/pupil.py V3-C007 "1480,700,1620,790" "1650,700,1790,790" left right

注意：这只是"读数辅助"，不替代判读。若十字没落在瞳孔上，说明窗口不对，必须重取；
输出图必须自己看一眼，坐标才写进 landmarks-v3.yaml。
"""
import csv
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Image.MAX_IMAGE_PIXELS = None


def darkest_centroid(a, frac=0.04):
    """在灰度图 a 上取最暗 frac 比例像素的质心。"""
    g = a.astype(np.float32).mean(axis=2) if a.ndim == 3 else a.astype(np.float32)
    thr = np.quantile(g, frac)
    m = g <= thr
    ys, xs = np.nonzero(m)
    return float(xs.mean()), float(ys.mean()), float(thr)


def main():
    cid = sys.argv[1]
    boxes = [tuple(int(v) for v in s.split(",")) for s in sys.argv[2:4]]
    tag = sys.argv[4] if len(sys.argv) > 4 else "pupil"
    rows = {r["cid"]: r for r in csv.DictReader(open(os.path.join(D, "_work/pool-82.csv"), encoding="utf-8"))}
    im = Image.open(rows[cid]["abs"]).convert("RGB")
    pts = []
    for b in boxes:
        c = im.crop(b)
        a = np.asarray(c, dtype=np.uint8)
        cx, cy, thr = darkest_centroid(a)
        pts.append((b[0] + cx, b[1] + cy))
    # 画复核图：覆盖两眼 + 周边
    x0 = min(b[0] for b in boxes) - 60
    x1 = max(b[2] for b in boxes) + 60
    y0 = min(b[1] for b in boxes) - 40
    y1 = max(b[3] for b in boxes) + 40
    x0, y0 = max(0, x0), max(0, y0)
    crop = im.crop((x0, y0, x1, y1)).convert("RGB")
    z = max(1.0, 900 / max(1, crop.width))
    crop = crop.resize((int(crop.width * z), int(crop.height * z)), Image.LANCZOS)
    dr = ImageDraw.Draw(crop)
    for i, (px, py) in enumerate(pts):
        X, Y = (px - x0) * z, (py - y0) * z
        dr.line([(X - 18, Y), (X + 18, Y)], fill=(0, 255, 255), width=2)
        dr.line([(X, Y - 18), (X, Y + 18)], fill=(0, 255, 255), width=2)
        dr.text((X + 6, Y - 24), "%s %.1f,%.1f" % ("LR"[i], px, py), fill=(0, 255, 255))
    os.makedirs(os.path.join(D, "_work/cv"), exist_ok=True)
    out = os.path.join(D, "_work/cv", "%s-%s.png" % (cid, tag))
    crop.save(out)
    import math
    d = math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])
    print("P0 %.1f,%.1f  P1 %.1f,%.1f  IPD %.1f px" % (pts[0][0], pts[0][1], pts[1][0], pts[1][1], d))
    print(out)


if __name__ == "__main__":
    main()
