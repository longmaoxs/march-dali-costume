# -*- coding: utf-8 -*-
"""粗网格核对图：整图缩到 ≤1100 px 显示，红线每 100 原始像素、标注为原始坐标。
用来快速定位人脸/部件的大致坐标，精确读数再走 tools/crop.py。
用法：python3 tools/coarse.py E-P031 E-P030 ...
"""
import os
import sys

from PIL import Image, ImageDraw

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(D, "..", ".."))
OUT = os.path.join(D, "_work")


def main():
    import yaml

    with open(os.path.join(D, "landmarks.yaml"), encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    os.makedirs(OUT, exist_ok=True)
    for pid in sys.argv[1:]:
        path = os.path.join(ROOT, data["photos"][pid]["file"])
        im = Image.open(path).convert("RGB")
        W, H = im.size
        k = min(1.0, 1100 / max(W, H))
        im = im.resize((int(W * k), int(H * k)), Image.LANCZOS)
        dr = ImageDraw.Draw(im, "RGBA")
        step = 100 if max(W, H) > 1200 else 50
        for x in range(0, W, step):
            dr.line([(x * k, 0), (x * k, H * k)], fill=(255, 40, 40, 90), width=1)
            dr.text((x * k + 2, 2), str(x), fill=(255, 0, 0, 255))
        for y in range(0, H, step):
            dr.line([(0, y * k), (W * k, y * k)], fill=(255, 40, 40, 90), width=1)
            dr.text((2, y * k + 1), str(y), fill=(255, 0, 0, 255))
        dst = os.path.join(OUT, f"coarse-{pid}.png")
        im.save(dst)
        print(dst, im.size, "step", step)


if __name__ == "__main__":
    main()
