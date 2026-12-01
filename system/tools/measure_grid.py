#!/usr/bin/env python3
"""比例测绘辅助：在实拍上叠加带像素刻度坐标的格网，供人眼读数。

用法: python system/tools/measure_grid.py <照片> <输出.png> [--step 40] [--zoom x0,y0,x1,y1]
格网每 step 像素一条细线、每 4 条一条粗线，边缘标注像素坐标。
"""
import sys, argparse
from PIL import Image, ImageDraw, ImageFont

def font(sz):
    for p in ("/System/Library/Fonts/Supplemental/Arial.ttf",
              "/System/Library/Fonts/Supplemental/Courier New.ttf"):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--step", type=int, default=40)
    ap.add_argument("--zoom", default=None, help="x0,y0,x1,y1 先裁切再画格网")
    ap.add_argument("--scale", type=float, default=1.0)
    a = ap.parse_args()
    im = Image.open(a.src).convert("RGB")
    if a.zoom:
        x0, y0, x1, y1 = [int(v) for v in a.zoom.split(",")]
        im = im.crop((x0, y0, x1, y1))
    if a.scale != 1.0:
        im = im.resize((int(im.width*a.scale), int(im.height*a.scale)), Image.LANCZOS)
    W, H = im.size
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f = font(max(11, W//70))
    step = a.step
    for x in range(0, W, step):
        i = x // step
        d.line([(x, 0), (x, H)], fill=(255, 40, 40, 110 if i % 4 == 0 else 55),
               width=2 if i % 4 == 0 else 1)
        if i % 4 == 0:
            d.text((x+2, 2), str(x), fill=(255, 255, 255, 230), font=f,
                   stroke_width=2, stroke_fill=(0, 0, 0, 230))
    for y in range(0, H, step):
        i = y // step
        d.line([(0, y), (W, y)], fill=(40, 120, 255, 110 if i % 4 == 0 else 55),
               width=2 if i % 4 == 0 else 1)
        if i % 4 == 0:
            d.text((2, y+1), str(y), fill=(255, 255, 255, 230), font=f,
                   stroke_width=2, stroke_fill=(0, 0, 0, 230))
    Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB").save(a.dst)
    print(f"{a.dst}  {W}x{H}  step={step}px")

if __name__ == "__main__":
    main()
