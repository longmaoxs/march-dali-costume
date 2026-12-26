# -*- coding: utf-8 -*-
"""判读画布：把一张照片（或指定裁窗）放大到适合肉眼看坐标的程度，叠 10px 细格 + 50px 粗格 + 坐标标签。

用法：
  python3 tools/canvas.py <img> --crop x,y,w,h --zoom 3 --out _work/cv/name.jpg
  python3 tools/canvas.py <img> --zoom 1.8         # 全图
坐标标签是"原图像素"，直接照抄写进 landmarks.yaml。
"""
import argparse
import os

from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = None


def draw(img, box, zoom, out, marks=None):
    im = Image.open(img).convert("RGB")
    if box:
        im = im.crop((box[0], box[1], box[0] + box[2], box[1] + box[3]))
    W, H = im.size
    big = im.resize((int(W * zoom), int(H * zoom)), Image.LANCZOS)
    dr = ImageDraw.Draw(big, "RGBA")
    step = 10 * zoom
    # 网格线：每 10 px 一条细线，每 50 px 一条粗线
    for i in range(0, W + 1, 10):
        x = i * zoom
        major = (i % 50 == 0)
        dr.line([(x, 0), (x, big.height)], fill=(255, 0, 0, 110 if major else 40),
                width=2 if major else 1)
    for j in range(0, H + 1, 10):
        y = j * zoom
        major = (j % 50 == 0)
        dr.line([(0, y), (big.width, y)], fill=(255, 0, 0, 110 if major else 40),
                width=2 if major else 1)
    for i in range(0, W + 1, 50):
        for j in range(0, H + 1, 50):
            dr.text((i * zoom + 2, j * zoom + 1), f"{i},{j}", fill=(255, 40, 40, 255))
    if marks:
        for (p, q, col) in marks:
            dr.line([p[0] * zoom, p[1] * zoom, q[0] * zoom, q[1] * zoom], fill=col, width=3)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    big.save(out, quality=92)
    print(f"{out}  {big.size[0]}x{big.size[1]}  (原图 {Image.open(img).size}, 裁窗 {box}, zoom {zoom})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("img")
    ap.add_argument("--crop", default=None)
    ap.add_argument("--zoom", type=float, default=1.8)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    box = tuple(int(v) for v in a.crop.split(",")) if a.crop else None
    out = a.out or os.path.join("_work", "cv", os.path.basename(a.img).rsplit(".", 1)[0] + ".jpg")
    draw(a.img, box, a.zoom, out)
