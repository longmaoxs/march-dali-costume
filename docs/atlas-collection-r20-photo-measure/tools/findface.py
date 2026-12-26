# -*- coding: utf-8 -*-
"""粗定位人脸框：YCbCr 肤色阈值 + 最大连通块，仅用于决定裁剪窗口，不参与测量。
用法：python3 tools/findface.py E-P031 [E-P030 ...]
输出：照片 id、肤色块 bbox、建议裁剪窗口
"""
import os
import sys

import numpy as np
from PIL import Image

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(D, "..", ".."))


def facebox(path):
    im = Image.open(path).convert("RGB")
    im.thumbnail((900, 900))
    a = np.asarray(im).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    y = 0.299 * r + 0.587 * g + 0.114 * b
    cb = 128 - 0.168736 * r - 0.331264 * g + 0.5 * b
    cr = 128 + 0.5 * r - 0.418688 * g - 0.081312 * b
    mask = (cb > 77) & (cb < 127) & (cr > 133) & (cr < 173) & (y > 60)
    if mask.sum() < 200:
        return None
    # 行/列投影取主带，避开背景大片肤色干扰
    cols = mask.sum(0)
    rows = mask.sum(1)
    cx = np.argsort(cols)[-1]
    cy = np.argsort(rows)[-1]
    lo = cx
    while lo > 0 and cols[lo] > cols.max() * 0.25:
        lo -= 1
    hi = cx
    while hi < len(cols) - 1 and cols[hi] > cols.max() * 0.25:
        hi += 1
    ty = cy
    while ty > 0 and rows[ty] > rows.max() * 0.3:
        ty -= 1
    by = cy
    while by < len(rows) - 1 and rows[by] > rows.max() * 0.3:
        by += 1
    w, h = im.size
    return lo, ty, hi - lo, by - ty, w, h


def main():
    import yaml

    with open(os.path.join(D, "landmarks.yaml"), encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    for pid in sys.argv[1:]:
        path = os.path.join(ROOT, data["photos"][pid]["file"])
        res = facebox(path)
        print(pid, res)


if __name__ == "__main__":
    main()
