# -*- coding: utf-8 -*-
"""判读网格画布（v3 用）：给定裁窗与缩放，画 50px/10px 网格并标原图像素坐标。

用法：
  python3 tools/grid.py V3-C045 0 0 2400 2400 --zoom 0.4 --slug head
输出 _work/cv/<cid>-<slug>.jpg
"""
import argparse
import os

from PIL import Image, ImageDraw

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Image.MAX_IMAGE_PIXELS = None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cid")
    ap.add_argument("box", help="x0,y0,x1,y1 原图像素")
    ap.add_argument("--zoom", type=float, default=1.0)
    ap.add_argument("--slug", default="view")
    ap.add_argument("--step", type=int, default=50)
    a = ap.parse_args()

    rows = {}
    import csv
    for r in csv.DictReader(open(os.path.join(D, "_work/pool-82.csv"), encoding="utf-8")):
        rows[r["cid"]] = r
    src = rows[a.cid]["abs"]
    im = Image.open(src).convert("RGB")
    x0, y0, x1, y1 = [int(v) for v in a.box.split(",")]
    c = im.crop((x0, y0, x1, y1))
    W, H = c.size
    z = a.zoom
    big = c.resize((max(1, int(W * z)), max(1, int(H * z))), Image.LANCZOS)
    dr = ImageDraw.Draw(big, "RGBA")
    step = a.step
    for i in range(0, W + 1, 10):
        x = i * z
        major = (i % step == 0)
        dr.line([(x, 0), (x, big.height)], fill=(255, 0, 0, 120 if major else 45), width=2 if major else 1)
    for j in range(0, H + 1, 10):
        y = j * z
        major = (j % step == 0)
        dr.line([(0, y), (big.width, y)], fill=(255, 0, 0, 120 if major else 45), width=2 if major else 1)
    # 坐标只标在顶边与左边（每 step 一个），避免遮住画面
    for i in range(0, W + 1, step):
        dr.text((i * z + 2, 2), str(x0 + i), fill=(255, 30, 30, 255))
        dr.text((i * z + 2, big.height - 12), str(x0 + i), fill=(255, 30, 30, 255))
    for j in range(0, H + 1, step):
        dr.text((2, j * z + 1), str(y0 + j), fill=(255, 30, 30, 255))
        dr.text((big.width - 40, j * z + 1), str(y0 + j), fill=(255, 30, 30, 255))
    out = os.path.join(D, "_work/cv", "%s-%s.jpg" % (a.cid, a.slug))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    big.save(out, quality=93)
    print(out, big.size, "src", im.size, "crop", (x0, y0, x1, y1))


if __name__ == "__main__":
    main()
