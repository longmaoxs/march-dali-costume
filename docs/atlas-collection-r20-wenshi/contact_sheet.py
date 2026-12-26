#!/usr/bin/env python3
"""候选联表：把下载到的候选按页拼成缩略图，便于整批粗筛（不判质量，只判有无人物/服饰）。"""
import json, os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
EV = os.path.join(HERE, "evidence")
OUT = os.path.join(HERE, "build", "contact")
os.makedirs(OUT, exist_ok=True)
log = json.load(open(os.path.join(HERE, "collect-log.json"), encoding="utf-8"))

CELL, COLS = 260, 5
for rec in log:
    imgs = [it for it in rec["items"] if it.get("file") and it.get("size")
            and int(it["size"].split("x")[0]) >= 280]
    if not imgs:
        continue
    rows = (len(imgs) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * CELL, rows * (CELL + 18)), "white")
    d = ImageDraw.Draw(sheet)
    for k, it in enumerate(imgs):
        try:
            im = Image.open(os.path.join(EV, it["file"])).convert("RGB")
        except Exception:
            continue
        im.thumbnail((CELL - 8, CELL - 8))
        x, y = (k % COLS) * CELL, (k // COLS) * (CELL + 18)
        sheet.paste(im, (x + 4, y + 4))
        d.text((x + 4, y + CELL + 3), it["file"].replace("cand-", ""), fill="black")
    p = os.path.join(OUT, "%s.jpg" % rec["pid"])
    sheet.save(p, quality=88)
    print(p, len(imgs))
