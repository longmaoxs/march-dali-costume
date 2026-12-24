# -*- coding: utf-8 -*-
"""扫描本机兄弟工作区与固定索引旧账，建立去重基线（SHA-256 / dHash64）。
输出 evidence/cache/atlas-collection-r13-yunlong-lanping/baseline.json（Git 忽略）。
运行：/usr/bin/python3 docs/atlas-collection-r13-yunlong-lanping/scan_baseline.py
"""
import csv, hashlib, json, os, warnings
from pathlib import Path
from PIL import Image
warnings.filterwarnings('ignore')
Image.MAX_IMAGE_PIXELS = None

ROOT = Path('/Users/louis/orca/workspaces/march-dali-costume')
SELF_REPO = (ROOT / 'atlas-texts-r8').resolve()
CACHE = SELF_REPO / 'evidence/cache/atlas-collection-r13-yunlong-lanping'
OUT = CACHE / 'baseline.json'
LEDGER = ROOT / 'atlas-index-r2/docs/atlas-index-v2b/image-ledger.csv'
EXTS = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif'}


def dhash(im):
    im = im.convert('L').resize((9, 8), Image.Resampling.LANCZOS)
    px = list(im.getdata())
    bits = 0
    for r in range(8):
        for c in range(8):
            bits = (bits << 1) | (1 if px[r * 9 + c] > px[r * 9 + c + 1] else 0)
    return f'{bits:016x}'


def walk_files():
    paths = []
    for base in ROOT.iterdir():
        if not base.is_dir():
            continue
        for dp, dn, fn in os.walk(base):
            if '/.git' in dp or '/node_modules' in dp:
                continue
            if str(CACHE) in dp:
                continue
            for f in fn:
                p = Path(dp) / f
                if p.suffix.lower() not in EXTS:
                    continue
                try:
                    if p.stat().st_size < 800:
                        continue
                except Exception:
                    continue
                paths.append(p)
    return paths


files = walk_files()
print('candidate files', len(files), flush=True)
sha_src, dhash_paths = {}, {}
count = errors = 0
for idx, p in enumerate(files):
    try:
        b = p.read_bytes()
        s = hashlib.sha256(b).hexdigest()
        sha_src.setdefault(s, str(p))
        try:
            with Image.open(p) as im:
                d = dhash(im)
            dhash_paths.setdefault(d, []).append(str(p))
        except Exception:
            pass
        count += 1
    except Exception:
        errors += 1
    if idx and idx % 2000 == 0:
        print('progress', idx, count, flush=True)

# 固定索引旧账声明的 SHA/dHash 一并纳入
ledger_count = 0
if LEDGER.exists():
    with LEDGER.open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            s = (row.get('sha256_recomputed') or row.get('sha256_declared') or '').strip()
            d = (row.get('dhash64_recomputed') or '').strip()
            if len(s) == 64:
                sha_src.setdefault(s, 'LEDGER:' + row.get('record_id', ''))
            if len(d) == 16:
                dhash_paths.setdefault(d, []).append('LEDGER:' + row.get('record_id', ''))
            ledger_count += 1

print('scanned', count, 'errors', errors, 'ledger rows', ledger_count,
      'unique sha', len(sha_src), 'unique dhash', len(dhash_paths), flush=True)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps({
    'count': count,
    'ledger_rows': ledger_count,
    'sha': sorted(sha_src),
    'sha_src': sha_src,
    'dhash': dhash_paths,
}, ensure_ascii=False), encoding='utf-8')
print('baseline ->', OUT, flush=True)
