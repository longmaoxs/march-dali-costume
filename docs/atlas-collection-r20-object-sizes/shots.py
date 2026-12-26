#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1280 / 390 双视口验收截图。依赖本机 Google Chrome + Pillow。

1280：直接截 report/index.html，按内容高度裁掉尾部空白。
390：Chrome 无头最小布局宽度≈500，故套一层 390px iframe 再截，避免被强行放大。
"""
import os
import shutil
import subprocess

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def shoot(url, w, h, out, crop_w=None):
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--window-size=%d,%d" % (w, h), "--screenshot=" + out, url],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(out).convert("RGB")
    a = np.array(im)
    cols, counts = np.unique(a.reshape(-1, 3), axis=0, return_counts=True)
    bg = cols[counts.argmax()]
    mask = (np.abs(a.astype(int) - bg.astype(int)).sum(axis=2) > 10)
    rows = np.where(mask.any(axis=1))[0]
    bottom = min(im.size[1], rows.max() + 36)
    im.crop((0, 0, crop_w or min(w, im.size[0]), bottom)).save(out)
    return Image.open(out).size


def main():
    src = "file://" + os.path.join(HERE, "report", "index.html")
    print("1280 ->", shoot(src, 1280, 20000, os.path.join(HERE, "verification-1280.png")))

    wrap = os.path.join(HERE, "_view390.html")
    with open(wrap, "w", encoding="utf-8") as f:
        f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><style>'
                'html,body{margin:0;padding:0;background:#fbfaf7}'
                'iframe{width:390px;height:20000px;border:0;display:block}</style></head><body>'
                '<iframe src="report/index.html" scrolling="no"></iframe></body></html>')
    print("390  ->", shoot("file://" + wrap, 400, 20000,
                           os.path.join(HERE, "verification-390.png"), crop_w=390))
    os.remove(wrap)


if __name__ == "__main__":
    main()
