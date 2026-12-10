#!/usr/bin/env python3
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path('/Users/louis/project/march-dali-costume')
POOL = ROOT / '01-evidence/photo-candidates'
OUT = Path('/Users/louis/.openmausbot/task-workspaces/7420c55d-6315-467c-934d-aa1f35261882/411fac3d-bd33-4de6-be26-533f62820b6a/qc-work')
BRANCHES = ('dali-zhoucheng', 'heqing-dianbei', 'heqing-diannan')


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    for branch in BRANCHES:
        manifest = yaml.safe_load((POOL / branch / 'manifest.yaml').read_text())
        candidates = sorted(manifest['candidates'], key=lambda item: item['file'])
        rows = []
        for item in candidates:
            path = ROOT / item['file']
            row = {
                'branch': branch,
                'file': path.name,
                'relative_file': item['file'],
                'id': item['id'],
                'title': item.get('title', ''),
                'query': item.get('query', ''),
                'page_url': item.get('page_url', ''),
                'image_url': item.get('image_url', ''),
                'attribution': item.get('attribution', ''),
                'sha256': sha256(path) if path.exists() else '',
                'decode': False,
                'width': '',
                'height': '',
                'bytes': path.stat().st_size if path.exists() else '',
            }
            try:
                with Image.open(path) as image:
                    image.load()
                    row['decode'] = True
                    row['width'], row['height'] = image.size
                    row['format'] = image.format
            except Exception as exc:
                row['decode_error'] = str(exc)
            records.append(row)
            rows.append(row)

        font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 20)
        for page_start in range(0, len(rows), 25):
            page = rows[page_start:page_start + 25]
            sheet = Image.new('RGB', (1600, 1500), '#f4f1e8')
            draw = ImageDraw.Draw(sheet)
            for index, row in enumerate(page):
                col, line = index % 5, index // 5
                x, y = col * 320, line * 300
                label = f"{page_start + index + 1:02d} {row['file'][5:15]}"
                draw.rectangle((x + 2, y + 2, x + 317, y + 297), fill='white', outline='#999')
                if row['decode']:
                    path = ROOT / row['relative_file']
                    with Image.open(path) as original:
                        thumb = ImageOps.contain(original.convert('RGB'), (304, 250), Image.Resampling.LANCZOS)
                    px = x + (320 - thumb.width) // 2
                    py = y + 6 + (250 - thumb.height) // 2
                    sheet.paste(thumb, (px, py))
                else:
                    draw.text((x + 20, y + 110), 'DECODE FAIL', fill='red', font=font)
                draw.rectangle((x + 2, y + 258, x + 317, y + 297), fill='#111')
                draw.text((x + 8, y + 266), label, fill='white', font=font)
            page_no = page_start // 25 + 1
            sheet.save(OUT / f'{branch}-{page_no}.jpg', quality=92)

    with (OUT / 'mechanical.csv').open('w', newline='') as fh:
        writer = csv.DictWriter(fh, fieldnames=sorted({key for row in records for key in row}))
        writer.writeheader()
        writer.writerows(records)

    sha_groups = defaultdict(list)
    size_groups = defaultdict(list)
    for row in records:
        if row['sha256']:
            sha_groups[row['sha256']].append(row)
        if row['width'] and row['height']:
            size_groups[(row['width'], row['height'])].append(row)

    summary = {
        'total': len(records),
        'decode_fail': sum(not row['decode'] for row in records),
        'by_branch': dict(Counter(row['branch'] for row in records)),
        'exact_duplicate_hashes': [
            [{'branch': row['branch'], 'file': row['file']} for row in group]
            for group in sha_groups.values() if len(group) > 1
        ],
        'same_size_groups_over_3': [
            {'size': size, 'files': [{'branch': row['branch'], 'file': row['file']} for row in group]}
            for size, group in size_groups.items() if len(group) > 3
        ],
    }
    (OUT / 'mechanical.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
