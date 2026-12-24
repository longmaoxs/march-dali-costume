# -*- coding: utf-8 -*-
"""构建 atlas-texts-r8b 旧库去重基线：
载入 r8 baseline（兄弟工作区＋主仓 12,969 图），再补扫 atlas-texts-r8 工作区（含 r8 5 图版/显示副本等），
排除 atlas-texts-r8b 自身；输出 evidence/cache/atlas-texts-r8b/baseline.json（Git 忽略）。
"""
import hashlib, json, os, warnings
from pathlib import Path
from PIL import Image
warnings.filterwarnings('ignore')
Image.MAX_IMAGE_PIXELS = None

ROOT = Path('/Users/louis/orca/workspaces/march-dali-costume/atlas-texts-r8')
R8 = ROOT / 'evidence/cache/atlas-texts-r8/baseline.json'
OUT = ROOT / 'evidence/cache/atlas-texts-r8b/baseline.json'
EXTS = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif'}

def dhash(im):
    im = im.convert('L').resize((9, 8), Image.Resampling.LANCZOS)
    px = list(im.getdata()); bits = 0
    for r in range(8):
        for c in range(8):
            bits = (bits << 1) | (1 if px[r * 9 + c] > px[r * 9 + c + 1] else 0)
    return f'{bits:016x}'

base = json.loads(R8.read_text(encoding='utf-8'))
shas = set(base['sha']); dhashes = dict(base['dhash']); sha_src = dict(base['sha_src'])
paths = []
for dp, dn, fn in os.walk(ROOT):
    if '/.git' in dp or '/node_modules' in dp or 'atlas-texts-r8b' in dp:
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
added = 0
for p in paths:
    try:
        b = p.read_bytes(); s = hashlib.sha256(b).hexdigest()
        if s not in shas:
            shas.add(s); sha_src[s] = str(p); added += 1
        try:
            with Image.open(p) as im:
                d = dhash(im)
            lst = dhashes.setdefault(d, [])
            if str(p) not in lst:
                lst.append(str(p))
        except Exception:
            pass
    except Exception:
        pass
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps({
    'count': base['count'] + added,
    'sha': sorted(shas),
    'dhash': dhashes,
    'sha_src': sha_src,
    'note': 'r8 baseline + all images under atlas-texts-r8 workspace (excluding atlas-texts-r8b)'
}, ensure_ascii=False), encoding='utf-8')
print('r8 base', base['count'], 'added', added, 'total', base['count'] + added,
      'unique sha', len(shas), 'unique dhash', len(dhashes))
