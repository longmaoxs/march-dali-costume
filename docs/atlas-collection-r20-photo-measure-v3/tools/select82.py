# -*- coding: utf-8 -*-
"""锁定 v3 的唯一候选池：v2 _work/pool-probed.csv 中 ipd_est >= 50 的 82 张。

不做任何重新筛选（口径照 v2），只是把这 82 行取出来、给稳定编号 V3-C001..C082，
按 ipd_est 降序排列，并生成 _work/sheet-v3-XX.jpg 索引表供逐张判读。

输出：
  _work/pool-82.csv
  _work/sheet-v3-01.jpg ...
"""
import csv
import os

from PIL import Image, ImageDraw

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V2 = os.path.join(D, "..", "atlas-collection-r20-photo-measure-v2")
Image.MAX_IMAGE_PIXELS = None

CELL = (660, 520)
COLS, ROWS = 3, 2
PER = COLS * ROWS


def ipd(r):
    try:
        return float(r["ipd_est"])
    except Exception:
        return -1.0


def main():
    rows = list(csv.DictReader(open(os.path.join(V2, "_work/pool-probed.csv"), encoding="utf-8")))
    sel = [r for r in rows if ipd(r) >= 50]
    sel.sort(key=lambda r: (-ipd(r), r["relpath"]))
    out = os.path.join(D, "_work", "pool-82.csv")
    fields = ["cid", "ipd_est", "relpath", "abs", "w", "h", "min_side", "ar",
              "branch", "album", "caption", "face_h", "box", "sha256"]
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for i, r in enumerate(sel, 1):
            w.writerow({
                "cid": "V3-C%03d" % i,
                "ipd_est": r["ipd_est"],
                "relpath": r["relpath"],
                "abs": r["abs"],
                "w": r["w"],
                "h": r["h"],
                "min_side": r["min_side"],
                "ar": r["ar"],
                "branch": r.get("branch", ""),
                "album": r.get("album", ""),
                "caption": r.get("caption", ""),
                "face_h": r.get("face_h", ""),
                "box": r.get("box", ""),
                "sha256": r["sha256"],
            })

    # contact sheets
    for f in os.listdir(os.path.join(D, "_work")):
        if f.startswith("sheet-v3-"):
            os.remove(os.path.join(D, "_work", f))

    for s in range(0, len(sel), PER):
        chunk = sel[s:s + PER]
        canvas = Image.new("RGB", (COLS * CELL[0], ROWS * CELL[1]), "white")
        dr = ImageDraw.Draw(canvas)
        for i, r in enumerate(chunk):
            cid = "V3-C%03d" % (s + i + 1)
            cx, cy = (i % COLS) * CELL[0], (i // COLS) * CELL[1]
            try:
                im = Image.open(r["abs"]).convert("RGB")
                im.thumbnail((CELL[0] - 8, CELL[1] - 26))
                canvas.paste(im, (cx + (CELL[0] - im.width) // 2, cy + 22))
            except Exception as e:
                dr.text((cx + 8, cy + 200), "ERR %s" % e, fill="red")
            dr.rectangle([cx, cy, cx + CELL[0] - 1, cy + CELL[1] - 1], outline="black")
            dr.text((cx + 4, cy + 4), "%s  ipd%s  %sx%s" % (cid, r["ipd_est"], r["w"], r["h"]), fill="black")
        no = s // PER + 1
        canvas.save(os.path.join(D, "_work", "sheet-v3-%02d.jpg" % no), quality=92)
        print("sheet-v3-%02d.jpg  %s..%s" % (no, "V3-C%03d" % (s + 1), "V3-C%03d" % min(s + PER, len(sel))))

    print("total", len(sel))


if __name__ == "__main__":
    main()
