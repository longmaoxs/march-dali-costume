# -*- coding: utf-8 -*-
"""Commons 公有领域／CC 授权影像采集：按分类与检索词取文件元数据，下载 1400px 预览，
逐图算 SHA-256 / dHash64 / 尺寸，写 commons-candidates.csv（缓存目录 Git 忽略）。

运行：/usr/bin/python3 docs/atlas-collection-r19-material-color/commons_harvest.py
"""
import csv, hashlib, json, os, subprocess, sys, time, urllib.parse
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-r19-material-color'
IMG_DIR = CACHE / 'commons'
OUT = CACHE / 'commons-candidates.csv'
UA = 'atlas-collection-r19/1.0 (research; local; no-bot)'
API = 'https://commons.wikimedia.org/w/api.php'

CATEGORIES = [
    'Category:Bai clothing',
    'Category:Bai tie-dye',
    'Category:Clothing in the Yunnan Nationalities Museum',
    'Category:Fabric in the Yunnan Nationalities Museum',
    'Category:Weaving in the Yunnan Nationalities Museum',
    'Category:Jewellery in the Yunnan Nationalities Museum',
    'Category:Collections in Yunnan Provincial Museum',
    'Category:Portraits of Bai people',
    'Category:Museums in Dali Prefecture',
]
SEARCHES = [
    '白族 服饰',
    '白族 扎染',
    '白族 银器',
    '大理 扎染',
    '板蓝根 染料',
    '蜡染 云南',
    '火草 布',
    '羊毛毡 云南',
    '白族 刺绣',
    'Dali tie-dye',
    'Bai people costume',
]


def curl(url, out=None, timeout=60, tries=8, follow=False):
    """本机出网间歇性握手超时，用短连接超时 + 多次重试。"""
    last = ''
    for i in range(tries):
        cmd = ['curl', '-sS', '--compressed', '--connect-timeout', '6',
               '-m', str(timeout), '-A', UA]
        if follow:
            cmd.append('-L')
        if out:
            cmd += ['-o', str(out)]
        cmd.append(url)
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode == 0 and (out is None or (Path(out).exists() and Path(out).stat().st_size > 200)):
            return p.stdout
        last = p.stderr[:200]
        time.sleep(1 + i)
    raise RuntimeError(f'curl failed: {url} :: {last}')


def api(**kw):
    kw.setdefault('format', 'json')
    kw.setdefault('formatversion', '2')
    url = API + '?' + urllib.parse.urlencode(kw)
    return json.loads(curl(url))


def category_files(cat, depth=1):
    titles = []
    cont = {}
    while True:
        params = dict(action='query', list='categorymembers', cmtitle=cat,
                      cmlimit='200', cmtype='file')
        params.update(cont)
        r = api(**params)
        for m in r.get('query', {}).get('categorymembers', []):
            titles.append(m['title'])
        if 'continue' in r:
            cont = r['continue']
            time.sleep(0.2)
        else:
            break
    return titles


def search_files(q, limit=50):
    r = api(action='query', list='search', srsearch=q, srnamespace='6', srlimit=str(limit))
    return [s['title'] for s in r.get('query', {}).get('search', [])]


def imageinfo(titles):
    out = {}
    for i in range(0, len(titles), 20):
        chunk = titles[i:i + 20]
        r = api(action='query', titles='|'.join(chunk), prop='imageinfo',
                iiprop='url|size|extmetadata|mime', iiurlwidth='1400')
        for p in r.get('query', {}).get('pages', []):
            if 'imageinfo' in p:
                out[p['title']] = p['imageinfo'][0]
        time.sleep(0.3)
    return out


def dhash(im):
    im = im.convert('L').resize((9, 8), Image.Resampling.LANCZOS)
    px = list(im.getdata())
    bits = 0
    for r in range(8):
        for c in range(8):
            bits = (bits << 1) | (1 if px[r * 9 + c] > px[r * 9 + c + 1] else 0)
    return f'{bits:016x}'


def meta(em, key):
    v = em.get(key, {})
    if isinstance(v, dict):
        return v.get('value', '') or ''
    return str(v or '')


def main():
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    META = CACHE / 'commons-meta.json'
    if META.exists():
        meta_all = json.loads(META.read_text(encoding='utf-8'))
        items = {k: set(v) for k, v in meta_all['items'].items()}
        info = meta_all['info']
        print('meta cache', len(items), flush=True)
    else:
        items = {}
        for c in CATEGORIES:
            try:
                ts = category_files(c)
                print('cat', c, len(ts), flush=True)
                for t in ts:
                    items.setdefault(t, set()).add(c)
            except Exception as e:
                print('cat fail', c, e, flush=True)
            time.sleep(0.4)
        for q in SEARCHES:
            try:
                ts = search_files(q)
                print('search', q, len(ts), flush=True)
                for t in ts:
                    items.setdefault(t, set()).add('search:' + q)
            except Exception as e:
                print('search fail', q, e, flush=True)
            time.sleep(0.4)
        titles = [t for t in items if t.lower().endswith(('.jpg', '.jpeg', '.png'))]
        print('files', len(titles), flush=True)
        info = imageinfo(titles)
        META.write_text(json.dumps({
            'items': {k: sorted(v) for k, v in items.items()},
            'info': info,
        }, ensure_ascii=False), encoding='utf-8')

    titles = [t for t in items if t.lower().endswith(('.jpg', '.jpeg', '.png'))]
    rows = []
    tasks = []
    for idx, t in enumerate(sorted(titles)):
        ii = info.get(t)
        if not ii:
            continue
        thumb = ('https://commons.wikimedia.org/wiki/Special:FilePath/'
                 + urllib.parse.quote(t.replace(' ', '_')) + '?width=1280')
        fn = f'{idx:04d}' + ('.jpg' if 'jpeg' in (ii.get('mime') or 'jpeg') else '.png')
        p = IMG_DIR / fn
        tasks.append((idx, t, ii, thumb, p))

    todo = [x for x in tasks if not (x[4].exists() and x[4].stat().st_size > 20000)]
    print('to download', len(todo), 'of', len(tasks), flush=True)

    def dl(x):
        try:
            curl(x[3], out=x[4], timeout=90, follow=True, tries=5)
            return x[0], 'ok'
        except Exception as e:
            return x[0], str(e)[:80]

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=10) as ex:
        done = 0
        for idx, st in ex.map(dl, todo):
            done += 1
            if done % 10 == 0:
                print('  dl', done, '/', len(todo), flush=True)

    for idx, t, ii, thumb, p in tasks:
        if not p.exists() or p.stat().st_size < 5000:
            continue
        em = ii.get('extmetadata', {})
        lic = meta(em, 'LicenseShortName')
        try:
            with Image.open(p) as im:
                w, h = im.size
                dh = dhash(im)
        except Exception:
            p.unlink(missing_ok=True)
            continue
        b = p.read_bytes()
        rows.append({
            'local_file': str(p.relative_to(CACHE)),
            'sha256': hashlib.sha256(b).hexdigest(),
            'dhash64': dh,
            'width': w, 'height': h, 'bytes': len(b),
            'title': t,
            'page_url': 'https://commons.wikimedia.org/wiki/' + urllib.parse.quote(t.replace(' ', '_')),
            'media_url': ii.get('url', ''),
            'thumb_url': thumb,
            'mime': ii.get('mime', ''),
            'description': meta(em, 'ImageDescription')[:600],
            'object_name': meta(em, 'ObjectName')[:200],
            'artist': meta(em, 'Artist')[:200],
            'credit': meta(em, 'Credit')[:200],
            'date': meta(em, 'DateTimeOriginal')[:80],
            'license': lic,
            'license_url': meta(em, 'LicenseUrl'),
            'usage_terms': meta(em, 'UsageTerms')[:200],
            'categories': ';'.join(sorted(items[t]))[:300],
            'wikipedia_categories': meta(em, 'Categories')[:400],
        })
        if idx % 25 == 0:
            print('  ', idx, t[:60], flush=True)
        time.sleep(0.25)

    with OUT.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print('saved', len(rows), '->', OUT)


if __name__ == '__main__':
    main()
