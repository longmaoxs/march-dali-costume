# -*- coding: utf-8 -*-
"""无 PIL 环境：生成文件图墙 HTML，再用 Chrome 截图供视觉复核。"""
import html
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'


def make(folder, per_sheet=12):
    folder = Path(folder)
    files = sorted(p for p in folder.glob('h*.jpg'))
    for start in range(0, len(files), per_sheet):
        group = files[start:start + per_sheet]
        cards = []
        for p in group:
            cards.append(f'<figure><figcaption>{html.escape(p.name)}</figcaption>'
                         f'<img src="{p.resolve().as_uri()}"></figure>')
        doc = ('<!doctype html><meta charset="utf-8"><style>'
               'body{margin:0;background:#222;color:#fff;font:16px sans-serif}'
               '.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;padding:8px}'
               'figure{margin:0;background:#111}figcaption{padding:4px 8px}'
               'img{width:100%;height:300px;object-fit:contain;display:block;background:#000}'
               '</style><div class="grid">' + ''.join(cards) + '</div>')
        hp = BASE / 'logs' / f'{folder.name}-contact-{start // per_sheet}.html'
        hp.write_text(doc, encoding='utf-8')
        png = BASE / 'imgs' / f'{folder.name}-contact-{start // per_sheet}.jpg'
        png.parent.mkdir(exist_ok=True)
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-sandbox',
                         '--hide-scrollbars', '--force-device-scale-factor=1',
                         '--window-size=1500,1320', f'--screenshot={png}', hp.as_uri()],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        print(png)


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        make(arg)
