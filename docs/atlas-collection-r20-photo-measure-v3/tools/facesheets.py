# -*- coding: utf-8 -*-
"""面部裁窗索引表：把 82 张的探针 box 周围裁出来，按原图像素 1:1～1.3:1 显示，
专门用来判第一关（瞳孔能不能看出）与第二关（正面/侧转角度）。

不参与测量，只用于判读。输出 _work/face-XX.jpg，格上标 V3-Cxxx 与 box 原始像素宽高。
"""
import csv
import os

from PIL import Image, ImageDraw

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Image.MAX_IMAGE_PIXELS = None

CELL = (470, 470)
COLS, ROWS = 4, 3
PER = COLS * ROWS


def main():
    rows = list(csv.DictReader(open(os.path.join(D, "_work/pool-82.csv"), encoding="utf-8")))
    for f in os.listdir(os.path.join(D, "_work")):
        if f.startswith("face-"):
            os.remove(os.path.join(D, "_work", f))

    for s in range(0, len(rows), PER):
        chunk = rows[s:s + PER]
        canvas = Image.new("RGB", (COLS * CELL[0], ROWS * CELL[1]), "white")
        dr = ImageDraw.Draw(canvas)
        for i, r in enumerate(chunk):
            box = [int(float(v)) for v in r["box"].split(",")] if r["box"] else None
            cx, cy = (i % COLS) * CELL[0], (i // COLS) * CELL[1]
            dr.rectangle([cx, cy, cx + CELL[0] - 1, cy + CELL[1] - 1], outline="gray")
            tag = "%s ipd%s" % (r["cid"], r["ipd_est"])
            try:
                im = Image.open(r["abs"]).convert("RGB")
                if box and box[2] > 2:
                    x, y, w, h = box
                    pad = int(max(w, h) * 0.55)
                    L = max(0, x - pad)
                    T = max(0, y - pad)
                    R = min(im.width, x + w + pad)
                    B = min(im.height, y + h + pad)
                    im = im.crop((L, T, R, B))
                    tag += " box%dx%d" % (w, h)
                im.thumbnail((CELL[0] - 6, CELL[1] - 24))
                canvas.paste(im, (cx + (CELL[0] - im.width) // 2, cy + 20))
            except Exception as e:
                dr.text((cx + 8, cy + 200), "ERR %s" % e, fill="red")
            dr.text((cx + 4, cy + 4), tag, fill="black")
        no = s // PER + 1
        canvas.save(os.path.join(D, "_work", "face-%02d.jpg" % no), quality=93)
        print("face-%02d.jpg" % no, "V3-C%03d..V3-C%03d" % (s + 1, min(s + PER, len(rows))))


if __name__ == "__main__":
    main()
