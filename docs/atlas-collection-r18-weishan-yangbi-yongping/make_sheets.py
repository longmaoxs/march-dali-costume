# -*- coding: utf-8 -*-
"""把 new-candidate 图拼成带编号的检索表（contact sheet），供逐图人工复核。
输出到 Git 忽略目录 sheets/。
运行：/usr/bin/python3 docs/atlas-collection-r18-weishan-yangbi-yongping/make_sheets.py [每表格数]
"""
import csv, sys, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-r18-weishan-yangbi-yongping'
OUT = CACHE / 'sheets'
OUT.mkdir(parents=True, exist_ok=True)

COLS, ROWS = 6, 5
CELL = 300
LABEL = 34


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except Exception:
        return ImageFont.load_default()


with (CACHE / 'dedup-raw.csv').open(encoding='utf-8', newline='') as f:
    rows = [r for r in csv.DictReader(f) if r['decision'] == 'new-candidate']

fnt = font(22)
sheets = math.ceil(len(rows) / (COLS * ROWS))
for s in range(sheets):
    batch = rows[s * COLS * ROWS:(s + 1) * COLS * ROWS]
    W = COLS * CELL
    H = ROWS * (CELL + LABEL)
    canvas = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(canvas)
    for i, r in enumerate(batch):
        cx = (i % COLS) * CELL
        cy = (i // COLS) * (CELL + LABEL)
        try:
            with Image.open(CACHE / r['local_file']) as im:
                im = im.convert('RGB')
                im.thumbnail((CELL - 6, CELL - 6), Image.Resampling.LANCZOS)
                canvas.paste(im, (cx + (CELL - im.width) // 2, cy + (CELL - im.height) // 2))
        except Exception as e:
            d.text((cx + 8, cy + 100), 'ERR', fill='red', font=fnt)
        d.rectangle([cx, cy, cx + CELL - 1, cy + CELL + LABEL - 1], outline='#bbbbbb')
        d.text((cx + 4, cy + CELL + 4), r['cid'], fill='black', font=fnt)
    p = OUT / f'sheet-{s + 1:02d}.jpg'
    canvas.save(p, quality=88)
    print(p, len(batch))
print('total', len(rows), 'sheets', sheets)
