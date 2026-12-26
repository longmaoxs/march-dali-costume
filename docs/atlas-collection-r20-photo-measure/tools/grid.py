# -*- coding: utf-8 -*-
"""生成核对用网格图：每 25 px 细线、100 px 粗线并标注坐标。
用途：人工读点时把像素坐标读到 ±2 px，且任何人可拿同一张网格图复核。
用法：python3 tools/grid.py            # 全部在 landmarks.json 里的照片
      python3 tools/grid.py E-P012     # 指定
"""
import json
import os
import sys

from PIL import Image, ImageDraw

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(D, "..", ".."))
OUT = os.path.join(D, "grids")


def load():
    import yaml
    with open(os.path.join(D, "landmarks.yaml"), encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def draw_grid(path, dst):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    dr = ImageDraw.Draw(im, "RGBA")
    step = 25 if max(w, h) <= 1400 else 50
    major = step * 4
    for x in range(0, w, step):
        col = (255, 40, 40, 110) if x % major == 0 else (255, 160, 160, 60)
        dr.line([(x, 0), (x, h)], fill=col, width=1)
    for y in range(0, h, step):
        col = (255, 40, 40, 110) if y % major == 0 else (255, 160, 160, 60)
        dr.line([(0, y), (w, y)], fill=col, width=1)
    for x in range(0, w, major):
        for y in range(0, h, major):
            dr.text((x + 2, y + 1), f"{x},{y}", fill=(0, 90, 200, 235))
    dr.text((4, h - 14), f"{os.path.basename(dst)}  {w}x{h}  grid={step}", fill=(0, 0, 0, 255))
    im.save(dst, quality=92)
    return w, h


def main():
    data = load()
    only = set(sys.argv[1:])
    os.makedirs(OUT, exist_ok=True)
    for pid, rec in data["photos"].items():
        if only and pid not in only:
            continue
        src = os.path.join(ROOT, rec["file"])
        if not os.path.exists(src):
            print("missing", src)
            continue
        dst = os.path.join(OUT, f"{pid}-grid.jpg")
        print(pid, *draw_grid(src, dst))


if __name__ == "__main__":
    main()
