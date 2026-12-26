# -*- coding: utf-8 -*-
"""双图判读画布：把两张照片并排渲染在同一张图上，各带自身 10/50 px 网格与坐标标签。

目的：一次读数看两张，单张有效分辨率与 tools/canvas.py 全图版相同（约 750 px 宽）。
用法：python3 tools/pair.py a.jpg b.jpg --out _work/pair/x.jpg
"""
import argparse
import os

from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = None
CELL_W, CELL_H = 780, 1160


def render(path, cell_w=CELL_W, cell_h=CELL_H):
    im = Image.open(path).convert("RGB")
    W, H = im.size
    z = min(cell_w / W, cell_h / H)
    big = im.resize((int(W * z), int(H * z)), Image.LANCZOS)
    dr = ImageDraw.Draw(big, "RGBA")
    for i in range(0, W + 1, 10):
        x = i * z
        major = i % 50 == 0
        dr.line([(x, 0), (x, big.height)], fill=(255, 0, 0, 120 if major else 45),
                width=2 if major else 1)
    for j in range(0, H + 1, 10):
        y = j * z
        major = j % 50 == 0
        dr.line([(0, y), (big.width, y)], fill=(255, 0, 0, 120 if major else 45),
                width=2 if major else 1)
    for i in range(0, W + 1, 50):
        for j in range(0, H + 1, 50):
            dr.text((i * z + 2, j * z + 1), f"{i},{j}", fill=(255, 30, 30, 255))
    canvas = Image.new("RGB", (cell_w, cell_h), "white")
    canvas.paste(big, (0, 0))
    return canvas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    left = render(a.a)
    right = render(a.b)
    out = Image.new("RGB", (CELL_W * 2 + 8, CELL_H), (30, 30, 30))
    out.paste(left, (0, 0))
    out.paste(right, (CELL_W + 8, 0))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    out.save(a.out, quality=90)
    print(a.out, out.size)


if __name__ == "__main__":
    main()
