# -*- coding: utf-8 -*-
"""判读辅助：给出参照与目标的"建议坐标"，并画带网格的叠图供人工核对。

只提建议，不做判定。所有最终坐标以人工在叠图上读数后写进 landmarks.yaml 的为准。

用法：
  python3 tools/propose.py <image path> [--face 0.02]      # 单图，输出叠图 + 建议坐标
  python3 tools/propose.py --batch <csv with abs column>   # 批量
"""
import argparse
import csv
import os
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageDraw

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Image.MAX_IMAGE_PIXELS = None


def skin_mask(a):
    r, g, b = a[..., 0].astype(np.int16), a[..., 1].astype(np.int16), a[..., 2].astype(np.int16)
    y = 0.299 * r + 0.587 * g + 0.114 * b
    cb = 128 - 0.168736 * r - 0.331264 * g + 0.5 * b
    cr = 128 + 0.5 * r - 0.418688 * g - 0.081312 * b
    return (cb > 77) & (cb < 127) & (cr > 133) & (cr < 173) & (y > 55)


def label(mask, min_area):
    h, w = mask.shape
    seen = np.zeros((h, w), bool)
    boxes = []
    ys, xs = np.nonzero(mask)
    for y0, x0 in zip(ys.tolist(), xs.tolist()):
        if seen[y0, x0]:
            continue
        q = deque([(y0, x0)])
        seen[y0, x0] = True
        area = 0
        minx = maxx = x0
        miny = maxy = y0
        while q:
            y, x = q.popleft()
            area += 1
            if x < minx: minx = x
            if x > maxx: maxx = x
            if y < miny: miny = y
            if y > maxy: maxy = y
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        if area >= min_area:
            boxes.append((area, minx, miny, maxx, maxy))
    boxes.sort(reverse=True)
    return boxes


def face_box(path, target_w=900):
    im = Image.open(path).convert("RGB")
    W, H = im.size
    s = min(1.0, target_w / W)
    small = im.resize((int(W * s), int(H * s)))
    a = np.asarray(small)
    m = skin_mask(a)
    boxes = label(m, min_area=int(small.size[0] * small.size[1] * 0.002))
    best = None
    for area, x0, y0, x1, y1 in boxes[:12]:
        bw, bh = x1 - x0 + 1, y1 - y0 + 1
        ar = bw / bh
        fill = area / (bw * bh)
        if not (0.5 <= ar <= 1.5 and fill > 0.4):
            continue
        # 偏上、面积极大优先
        score = fill * (1 - abs(ar - 0.8)) * (1.2 - y0 / small.size[1])
        if best is None or score > best[0]:
            best = (score, x0, y0, bw, bh)
    if not best:
        return im, None
    _, x0, y0, bw, bh = best
    k = 1 / s
    return im, (x0 * k, y0 * k, bw * k, bh * k)


def eyes_in_box(im, fb):
    """在脸框上 28%–55% 高度带里找两条"暗带"，取横向两簇暗块中心作瞳孔。"""
    x, y, w, h = fb
    crop = im.crop((int(x), int(y + 0.22 * h), int(x + w), int(y + 0.62 * h))).convert("L")
    a = np.asarray(crop).astype(np.float32)
    # 暗度
    d = 255.0 - a
    band = d[int(0.25 * d.shape[0]):int(0.75 * d.shape[0]), :]
    col = band.mean(0)
    n = len(col)
    half = n // 2
    def argmin(rng):
        lo, hi = rng
        seg = col[lo:hi]
        if seg.size == 0:
            return None
        i = int(np.argmin(seg)) + lo
        return i
    li = argmin((int(0.08 * n), int(0.48 * n)))
    ri = argmin((int(0.52 * n), int(0.92 * n)))
    if li is None or ri is None:
        return None
    cx = x + (li + ri) / 2
    ipd = abs(ri - li)
    # 眼高：在两眼列附近取暗度峰值行
    y0, y1 = int(0.22 * h), int(0.62 * h)
    eye_y = y + y0 + (y1 - y0) * 0.45
    return (x + li, eye_y, x + ri, eye_y, ipd)


def draw_overlay(path, out, fb, eye):
    im = Image.open(path).convert("RGB")
    W, H = im.size
    scale = 2 if max(W, H) < 900 else 1
    big = im.resize((W * scale, H * scale), Image.LANCZOS)
    dr = ImageDraw.Draw(big, "RGBA")
    step = 20 * scale
    for gx in range(0, W * scale, step):
        c = (255, 0, 0, 90) if (gx // step) % 5 == 0 else (255, 0, 0, 35)
        dr.line([(gx, 0), (gx, H * scale)], fill=c, width=1)
    for gy in range(0, H * scale, step):
        c = (255, 0, 0, 90) if (gy // step) % 5 == 0 else (255, 0, 0, 35)
        dr.line([(0, gy), (W * scale, gy)], fill=c, width=1)
    for gx in range(0, W * scale, step * 5):
        dr.text((gx + 2, 2), str(gx // scale), fill=(255, 0, 0, 255))
    for gy in range(0, H * scale, step * 5):
        dr.text((2, gy + 1), str(gy // scale), fill=(255, 0, 0, 255))
    if fb:
        x, y, w, h = [v * scale for v in fb]
        dr.rectangle([x, y, x + w, y + h], outline=(0, 160, 255, 255), width=2)
    if eye:
        x1, y1, x2, y2, _ = [v * scale for v in eye]
        dr.line([(x1, y1), (x2, y2)], fill=(0, 210, 60, 255), width=3)
        for p in ((x1, y1), (x2, y2)):
            dr.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=(0, 255, 90, 255))
    big.save(out, quality=90)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--batch", default=None)
    ap.add_argument("--outdir", default=os.path.join(D, "_work", "prop"))
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    items = []
    if a.batch:
        for r in csv.DictReader(open(a.batch, encoding="utf-8")):
            items.append((r.get("abs") or r["relpath"], r.get("relpath", "")))
    for p in a.paths:
        items.append((p, p))
    for p, tag in items:
        if not os.path.exists(p):
            print("MISSING", p)
            continue
        im, fb = face_box(p)
        eye = eyes_in_box(im, fb) if fb else None
        name = os.path.basename(p).rsplit(".", 1)[0]
        out = os.path.join(a.outdir, name + ".jpg")
        draw_overlay(p, out, fb, eye)
        W, H = im.size
        print(f"{name}\t{W}x{H}\tface={tuple(round(v) for v in fb) if fb else None}"
              f"\teye={tuple(round(v) for v in eye[:4]) if eye else None}"
              f"\tipd={round(eye[4]) if eye else 0}\t{out}")


if __name__ == "__main__":
    main()
