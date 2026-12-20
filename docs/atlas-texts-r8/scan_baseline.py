# -*- coding: utf-8 -*-
"""Scan local sibling workspaces for existing image SHA-256/dHash baseline.
Writes evidence/cache/atlas-texts-r8/baseline.json (ignored).
"""
import hashlib, json, os, warnings
from pathlib import Path
from PIL import Image
warnings.filterwarnings('ignore')
Image.MAX_IMAGE_PIXELS = None

ROOT = Path('/Users/louis/orca/workspaces/march-dali-costume')
SELF = (ROOT / 'atlas-texts-r8').resolve()
MAIN = Path('/Users/louis/project/march-dali-costume')
EXTS = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif'}
OUT = ROOT / 'atlas-texts-r8/evidence/cache/atlas-texts-r8/baseline.json'

def dhash(im):
    im = im.convert('L').resize((9, 8), Image.Resampling.LANCZOS)
    px = list(im.getdata()); bits = 0
    for r in range(8):
        for c in range(8):
            bits = (bits << 1) | (1 if px[r*9+c] > px[r*9+c+1] else 0)
    return f'{bits:016x}'

paths = []
for base in list(ROOT.iterdir()) + [MAIN]:
    if not base.is_dir(): continue
    if base.resolve() == SELF: continue
    for dp, dn, fn in os.walk(base):
        if '/.git' in dp or '/node_modules' in dp: continue
        for f in fn:
            p = Path(dp) / f
            if p.suffix.lower() not in EXTS: continue
            try:
                if p.stat().st_size < 800: continue
            except Exception: continue
            paths.append(p)
print('candidate files', len(paths), flush=True)
shas = {}; dhashes = {}; count = 0; errors = 0
for idx, p in enumerate(paths):
    try:
        b = p.read_bytes()
        s = hashlib.sha256(b).hexdigest()
        shas.setdefault(s, str(p))
        try:
            with Image.open(p) as im:
                d = dhash(im)
            dhashes.setdefault(d, []).append(str(p))
        except Exception:
            pass
        count += 1
    except Exception:
        errors += 1
    if idx % 1000 == 0:
        print('progress', idx, count, flush=True)
print('scanned', count, 'errors', errors, 'unique sha', len(shas), 'unique dhash', len(dhashes), flush=True)
OUT.write_text(json.dumps({'count': count, 'sha': sorted(shas), 'dhash': dhashes, 'sha_src': shas}, ensure_ascii=False), encoding='utf-8')
