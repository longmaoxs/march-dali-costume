# -*- coding: utf-8 -*-
"""为单篇笔记的落地图生成带编号缩略图墙。"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

BASE = Path('/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot/build/jinhua-branch/batch-07-social')
nid = sys.argv[1]
img_dir = BASE / 'imgs' / nid
files = sorted(p for p in img_dir.iterdir() if p.suffix in ('.webp', '.jpg', '.png', '.jpeg'))
thumb_w, thumb_h = 360, 480
cols = 4
rows = (len(files) + cols - 1) // cols
sheet = Image.new('RGB', (cols * thumb_w, rows * (thumb_h + 28)), 'white')
draw = ImageDraw.Draw(sheet)
for i, fp in enumerate(files):
    im = Image.open(fp).convert('RGB')
    im.thumbnail((thumb_w - 8, thumb_h - 8))
    x = (i % cols) * thumb_w + 4
    y = (i // cols) * (thumb_h + 28) + 24
    sheet.paste(im, (x, y))
    draw.text(((i % cols) * thumb_w + 6, (i // cols) * (thumb_h + 28) + 4),
              f'{i:02d} {fp.name} {Image.open(fp).width}x{Image.open(fp).height}', fill='black')
out = BASE / f'contact-{nid}.jpg'
sheet.save(out, quality=88)
print(out, len(files), 'images')
