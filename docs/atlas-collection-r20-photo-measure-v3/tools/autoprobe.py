# -*- coding: utf-8 -*-
"""候选图自动探针（只用于排序与裁窗，不参与测量）

对 _work/pool-candidates.csv 里每张图：
  1. 缩到最长边 700 px，算 YCbCr 肤色掩膜；
  2. 8×8 分块池化成粗网格，在粗网格上做连通块（快且够定位）；
  3. 按 bbox 宽高比 / 填充率 / 不贴边 三项过滤，取最高分作"疑似人脸"；
  4. 输出原图尺度的 face_w / face_h / 估计 IPD（0.42×face_w），供人工决定是否值得打开。

只排序、只给裁窗：进不了这里的图不代表不可测（可能是平铺件/远景全身），只是没有可读人脸。
"""
import csv
import os
from collections import deque

import numpy as np
from PIL import Image

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Image.MAX_IMAGE_PIXELS = None
BLK = 8


def skin_mask(a):
    r, g, b = a[..., 0].astype(np.int16), a[..., 1].astype(np.int16), a[..., 2].astype(np.int16)
    y = 0.299 * r + 0.587 * g + 0.114 * b
    cb = 128 - 0.168736 * r - 0.331264 * g + 0.5 * b
    cr = 128 + 0.5 * r - 0.418688 * r * 0 - 0.081312 * b
    return (cb > 77) & (cb < 127) & (cr > 133) & (cr < 173) & (y > 60)


def coarse_boxes(mask):
    h, w = mask.shape
    gh, gw = h // BLK, w // BLK
    if gh < 4 or gw < 4:
        return []
    m = mask[:gh * BLK, :gw * BLK].reshape(gh, BLK, gw, BLK).mean(axis=(1, 3))
    g = m > 0.55
    seen = np.zeros_like(g, dtype=bool)
    boxes = []
    for y in range(gh):
        for x in range(gw):
            if not g[y, x] or seen[y, x]:
                continue
            q = deque([(y, x)])
            seen[y, x] = True
            cells = 0
            minx = maxx = x
            miny = maxy = y
            while q:
                cy, cx = q.popleft()
                cells += 1
                minx = min(minx, cx); maxx = max(maxx, cx)
                miny = min(miny, cy); maxy = max(maxy, cy)
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < gh and 0 <= nx < gw and g[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            q.append((ny, nx))
            boxes.append((cells, minx, miny, maxx, maxy))
    boxes.sort(reverse=True)
    return boxes[:8], gh, gw


def probe(path):
    im = Image.open(path).convert("RGB")
    W, H = im.size
    small = im.copy()
    small.thumbnail((700, 700))
    a = np.asarray(small)
    sw, sh = small.size
    m = skin_mask(a)
    res = coarse_boxes(m)
    if not res:
        return {}
    boxes, gh, gw = res
    sx, sy = sw / gw, sh / gh
    best = None
    for cells, gx0, gy0, gx1, gy1 in boxes:
        bw, bh = (gx1 - gx0 + 1), (gy1 - gy0 + 1)
        if bw < 2 or bh < 2:
            continue
        ar = bw / bh
        fill = cells / (bw * bh)
        if not (0.55 <= ar <= 1.35 and fill > 0.45):
            continue
        # 原图尺度
        x0, y0 = gx0 * sx, gy0 * sy
        fw, fh = bw * sx, bh * sy
        cx, cy = (x0 + fw / 2) / sw, (y0 + fh / 2) / sh
        edge = 0.0 if (0.06 < cx < 0.94 and 0.03 < cy < 0.97) else 0.15
        score = fill * (1.0 - abs(ar - 0.8)) - edge
        if best is None or score > best[0]:
            best = (score, x0, y0, fw, fh)
    if not best:
        return {}
    score, x0, y0, fw, fh = best
    k = W / sw
    return dict(face="yes", face_w=f"{fw*k:.0f}", face_h=f"{fh*k:.0f}",
                ipd_est=f"{fw*k*0.42:.0f}", score=f"{score:.2f}",
                box=f"{x0*k:.0f},{y0*k:.0f},{fw*k:.0f},{fh*k:.0f}")


def main():
    src = os.path.join(D, "_work/pool-candidates.csv")
    rows = list(csv.DictReader(open(src, encoding="utf-8")))
    out = []
    for i, r in enumerate(rows):
        try:
            pr = probe(r["abs"])
        except Exception as e:
            pr = {"err": str(e)[:60]}
        out.append({**r, **pr})
        if (i + 1) % 250 == 0:
            print(f"  {i+1}/{len(rows)}", flush=True)
    cols = list(rows[0].keys()) + ["face", "face_w", "face_h", "ipd_est", "score", "box", "err"]
    with open(os.path.join(D, "_work/pool-probed.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in out:
            w.writerow(r)
    hit = [r for r in out if r.get("face") == "yes"]
    big = [r for r in hit if r["ipd_est"] and float(r["ipd_est"]) >= 37]
    print(f"total {len(out)}  face-proposed {len(hit)}  ipd>=37px {len(big)}")


if __name__ == "__main__":
    main()
