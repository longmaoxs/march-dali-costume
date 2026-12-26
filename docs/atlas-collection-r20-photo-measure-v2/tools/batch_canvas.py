# -*- coding: utf-8 -*-
"""批量生成判读画布：按 manifest（_work/batch.txt，每行 一个文件名，可带 #注释）出图。

用法：python3 tools/batch_canvas.py _work/batch.txt [--zoom 1.8]
输出：_work/cv/<basename>.jpg，并打印每张的原图尺寸，便于决定 zoom。
"""
import os
import sys

import csv
from PIL import Image

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(D, "tools"))
from canvas import draw  # noqa: E402

Image.MAX_IMAGE_PIXELS = None


def main():
    man = sys.argv[1]
    zoom = float(sys.argv[sys.argv.index("--zoom") + 1]) if "--zoom" in sys.argv else None
    idx = {os.path.basename(r["relpath"]): r for r in
           csv.DictReader(open(os.path.join(D, "_work/pool-probed.csv"), encoding="utf-8"))}
    for line in open(man, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        bn = line.split()[0]
        r = idx.get(bn)
        if not r:
            print("NOT IN POOL", bn)
            continue
        W, H = int(r["w"]), int(r["h"])
        z = zoom or min(2.0, max(1.2, 1150 / max(W, H)))
        out = os.path.join(D, "_work", "cv", bn.rsplit(".", 1)[0] + ".jpg")
        draw(r["abs"], None, z, out)


if __name__ == "__main__":
    main()
