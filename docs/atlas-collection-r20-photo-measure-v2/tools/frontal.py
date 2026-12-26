# -*- coding: utf-8 -*-
"""双眼对检测：判"是否近似正面"并给出瞳孔坐标建议（只作辅助，最终坐标以人工叠图为准）。

做法（确定性、可复跑）：
  1. 在候选图缩到 900px 宽以内，按 YCbCr 肤色阈值求掩膜；
  2. 取面积最大且宽高比 0.5–1.4 的连通块作为"脸"；
  3. 在脸框 18%–55% 高度带内做暗度列投影，取左右两段各自最暗列 ≤ 瞳孔 x；
  4. 用两瞳孔 y 的中位数做眼高；两个瞳孔若纵横差与对称度超限则判非正面。
输出 CSV：file, face box, L/R 瞳孔, ipd, sym_err, dy, verdict
"""
import csv
import os
import sys
from collections import deque

import numpy as np
from PIL import Image

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Image.MAX_IMAGE_PIXELS = None


def skin(a):
    r, g, b = a[..., 0].astype(np.int16), a[..., 1].astype(np.int16), a[..., 2].astype(np.int16)
    y = 0.299 * r + 0.587 * g + 0.114 * b
    cb = 128 - 0.168736 * r - 0.331264 * g + 0.5 * b
    cr = 128 + 0.5 * r - 0.418688 * g - 0.081312 * b
    return (cb > 77) & (cb < 127) & (cr > 133) & (cr < 173) & (y > 50)


def label(mask, min_area):
    h, w = mask.shape
    seen = np.zeros((h, w), bool)
    ys, xs = np.nonzero(mask)
    out = []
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
            out.append((area, minx, miny, maxx, maxy))
    out.sort(reverse=True)
    return out


def analyse(path):
    im = Image.open(path).convert("RGB")
    W, H = im.size
    s = min(1.0, 900.0 / W)
    small = im.resize((max(1, int(W * s)), max(1, int(H * s))))
    a = np.asarray(small)
    m = skin(a)
    sw, sh = small.size
    boxes = label(m, int(sw * sh * 0.0015))
    fb = None
    for area, x0, y0, x1, y1 in boxes[:15]:
        bw, bh = x1 - x0 + 1, y1 - y0 + 1
        if 0.45 <= bw / bh <= 1.6 and area / (bw * bh) > 0.35 and bh > sh * 0.05:
            fb = (x0, y0, bw, bh)
            break
    if not fb:
        return None
    x, y, w, h = fb
    crop = np.asarray(small.crop((x, y + int(0.15 * h), x + w, y + int(0.60 * h))).convert("L")).astype(np.float32)
    dark = 255.0 - crop
    # 眼带：中间 60% 高度
    hh = dark.shape[0]
    band = dark[int(0.25 * hh):int(0.85 * hh), :]
    col = band.mean(0)
    n = len(col)
    if n < 20:
        return None
    li = int(np.argmin(col[int(0.04 * n):int(0.46 * n)])) + int(0.04 * n)
    ri = int(np.argmin(col[int(0.54 * n):int(0.96 * n)])) + int(0.54 * n)
    # 各自 y：在 ±0.06w 的窄条里找最暗行
    def eye_y(xc):
        w2 = max(2, int(0.06 * n))
        strip = dark[:, max(0, xc - w2):min(n, xc + w2 + 1)]
        rows = strip.mean(1)
        return int(np.argmin(rows)) + int(0.25 * hh) - int(0.25 * hh)
    yl = eye_y(li) + y + int(0.15 * h) + int(0.25 * hh)
    yr = eye_y(ri) + y + int(0.15 * h) + int(0.25 * hh)
    k = 1 / s
    L = ((x + li) * k, yl * k)
    R = ((x + ri) * k, yr * k)
    ipd = abs(R[0] - L[0])
    dy = abs(L[1] - R[1])
    cx = (L[0] + R[0]) / 2
    face_cx = (x + w / 2) * k
    sym = abs(cx - face_cx) / (w * k)
    verdict = "frontal" if (dy < 0.06 * h * k and sym < 0.12 and ipd > 0.25 * w * k) else "oblique"
    return dict(face=f"{x},{y},{w},{h}", face_px=f"{w*k:.0f}x{h*k:.0f}",
                L=f"{L[0]:.0f},{L[1]:.0f}", R=f"{R[0]:.0f},{R[1]:.0f}",
                ipd=f"{ipd:.0f}", dy=f"{dy:.0f}", sym=f"{sym:.2f}", verdict=verdict)


def main():
    src = os.path.join(D, "_work/pool-probed.csv")
    rows = list(csv.DictReader(open(src, encoding="utf-8")))
    rows = [r for r in rows if "round11" in r["relpath"]]
    out = []
    for r in rows:
        try:
            res = analyse(r["abs"])
        except Exception as e:
            res = None
        out.append({"relpath": r["relpath"], "album": r["album"], "w": r["w"], "h": r["h"],
                    **(res or {"verdict": "noface"})})
    p = os.path.join(D, "_work", "frontal.csv")
    cols = ["relpath", "album", "w", "h", "verdict", "ipd", "face_px", "L", "R", "dy", "sym", "face"]
    with open(p, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        wr.writeheader()
        for r in out:
            wr.writerow(r)
    from collections import Counter
    print(Counter(r["verdict"] for r in out))
    print("frontal ipd>=45:", sum(1 for r in out if r["verdict"] == "frontal" and r.get("ipd") and float(r["ipd"]) >= 45))


if __name__ == "__main__":
    main()
