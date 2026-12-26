# -*- coding: utf-8 -*-
"""按预览相对坐标裁原图（判读辅助）。

用法：python3 tools/zoom.py V3-C081 0.52 0.40 0.68 0.54 [maxw]
坐标是相对整图的 0–1 小数，便于直接看着预览估位置。
"""
import csv
import os
import sys

from PIL import Image

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Image.MAX_IMAGE_PIXELS = None


def main():
    cid = sys.argv[1]
    x0, y0, x1, y1 = [float(v) for v in sys.argv[2:6]]
    maxw = int(sys.argv[6]) if len(sys.argv) > 6 else 900
    rows = {r["cid"]: r for r in csv.DictReader(open(os.path.join(D, "_work/pool-82.csv"), encoding="utf-8"))}
    r = rows[cid]
    im = Image.open(r["abs"]).convert("RGB")
    box = (int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height))
    c = im.crop(box)
    if c.width > maxw:
        c = c.resize((maxw, int(c.height * maxw / c.width)))
    elif c.width < 600:
        f = 600 / c.width
        c = c.resize((int(c.width * f), int(c.height * f)))
    out = os.path.join(D, "_work/look", "%s-%s.png" % (cid, "_".join("%.2f" % v for v in (x0, y0, x1, y1))))
    c.save(out)
    print(out, c.size, "src", im.size, "crop", box)


if __name__ == "__main__":
    main()
