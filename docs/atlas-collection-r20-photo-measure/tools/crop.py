# -*- coding: utf-8 -*-
"""放大网格切片：给一个矩形，输出 2x/3x 放大并带 10px 细网格的核对图。
用法：python3 tools/crop.py E-P019 140 150 300 180 [scale]
"""
import os
import sys

from PIL import Image, ImageDraw

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(D, "..", ".."))
OUT = os.path.join(D, "_work")


def main():
    pid, x, y, w, h = sys.argv[1], *map(int, sys.argv[2:6])
    scale = int(sys.argv[6]) if len(sys.argv) > 6 else 2
    path = os.path.join(ROOT, "01-evidence/photos")
    # 用 grids 里的同名原图反查
    import glob

    hits = glob.glob(os.path.join(ROOT, "01-evidence/photos/*/*.jpg"))
    cand = [p for p in hits if os.path.basename(p).startswith(pid.lower())]
    src = cand[0] if cand else None
    if not src:
        import json

        import yaml
        with open(os.path.join(D, "landmarks.yaml"), encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        src = os.path.join(ROOT, data["photos"][pid]["file"])
    im = Image.open(src).convert("RGB")
    box = im.crop((x, y, x + w, y + h)).resize((w * scale, h * scale), Image.LANCZOS)
    dr = ImageDraw.Draw(im=box, mode="RGBA")
    for xx in range(0, w + 1, 10):
        c = (255, 30, 30, 150) if xx % 50 == 0 else (255, 170, 170, 70)
        dr.line([(xx * scale, 0), (xx * scale, h * scale)], fill=c, width=1)
    for yy in range(0, h + 1, 10):
        c = (255, 30, 30, 150) if yy % 50 == 0 else (255, 170, 170, 70)
        dr.line([(0, yy * scale), (w * scale, yy * scale)], fill=c, width=1)
    for xx in range(0, w + 1, 50):
        for yy in range(0, h + 1, 50):
            dr.text((xx * scale + 2, yy * scale + 1), f"{x+xx},{y+yy}", fill=(0, 80, 200, 255))
    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, f"crop-{pid}-{x}-{y}.png")
    box.save(dst)
    print(dst, box.size)


if __name__ == "__main__":
    main()
