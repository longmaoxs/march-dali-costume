# -*- coding: utf-8 -*-
"""Commons 公有领域／CC 授权影像采集（r20 实物与织物细节专用）。

与 r19 的差别：不再追人像与场景，只取「实物／细节／工艺环节」相关的分类与检索词；
另外把 Europeana、SMVK 在 Commons 的批量上传分类也纳入（Europeana 直连需 API key，
本轮不申请，改走 Commons 上的同源副本）。

运行：/usr/bin/python3 docs/atlas-collection-r20-textile-objects/commons_harvest.py
输出：evidence/cache/atlas-collection-r20-textile-objects/{commons/*.jpg, commons-candidates.csv}
"""
import csv, hashlib, json, subprocess, time, urllib.parse
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = 'atlas-collection-r20-textile-objects'
CACHE = ROOT / 'evidence/cache' / RUN
IMG_DIR = CACHE / 'commons'
OUT = CACHE / 'commons-candidates.csv'
UA = 'atlas-collection-r20/1.0 (research; local; no-bot)'
API = 'https://commons.wikimedia.org/w/api.php'

CATEGORIES = [
    # 白族主线（实物与细节，不含人像）
    'Category:Bai people', 'Category:Bai clothing', 'Category:Bai tie-dye',
    'Category:Bai embroidery',
    # 云南民族博物馆（Commons 上唯一成规模的国内实物影像库）
    'Category:Clothing in the Yunnan Nationalities Museum',
    'Category:Fabric in the Yunnan Nationalities Museum',
    'Category:Jewellery in the Yunnan Nationalities Museum',
    'Category:Yunnan Nationalities Museum',
    # 扎染
    'Category:Tie-dye',
]

# 只保留真正出结果的检索词；泛类（Shibori / Indigo dye / Chinese embroidery）会带来
# 大量与白族无关的日、印、汉地样本，已剔除，避免污染实物台账。
SEARCHES = [
    '喜洲 扎染', '周城 扎染', '白族 扎染 布', '火草 布',
    'Bai silver jewellery', 'Bai people Yunnan costume', 'Yunnan textile museum object',
]


def curl(url, out=None, timeout=60, tries=8, follow=False):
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
    """带退避的 API 调用：Commons 在批量查询时会返回 429 或非 JSON，必须重试。"""
    kw.setdefault('format', 'json')
    kw.setdefault('formatversion', '2')
    kw.setdefault('maxlag', '5')
    url = API + '?' + urllib.parse.urlencode(kw)
    last = ''
    for i in range(7):
        txt = curl(url, timeout=60, tries=2)
        try:
            r = json.loads(txt)
        except Exception:
            last = 'non-json: ' + txt[:120].replace('\n', ' ')
            time.sleep(3 + 4 * i)
            continue
        if r.get('error', {}).get('code') in ('maxlag', 'ratelimited'):
            last = r['error']['code']
            time.sleep(5 + 5 * i)
            continue
        return r
    raise RuntimeError(f'api failed: {url} :: {last}')


def category_files(cat):
    titles, cont = [], {}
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
    for i in range(0, len(titles), 50):
        chunk = titles[i:i + 50]
        r = api(action='query', titles='|'.join(chunk), prop='imageinfo',
                iiprop='url|size|extmetadata|mime', iiurlwidth='1400')
        for p in r.get('query', {}).get('pages', []):
            if 'imageinfo' in p:
                out[p['title']] = p['imageinfo'][0]
        time.sleep(0.8)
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
            time.sleep(0.3)
        for q in SEARCHES:
            try:
                ts = search_files(q)
                print('search', q, len(ts), flush=True)
                for t in ts:
                    items.setdefault(t, set()).add('search:' + q)
            except Exception as e:
                print('search fail', q, e, flush=True)
            time.sleep(0.3)
        titles = [t for t in items if t.lower().endswith(('.jpg', '.jpeg', '.png'))]
        print('files', len(titles), flush=True)
        info = imageinfo(titles)
        META.write_text(json.dumps({'items': {k: sorted(v) for k, v in items.items()},
                                    'info': info}, ensure_ascii=False), encoding='utf-8')

    titles = [t for t in items if t.lower().endswith(('.jpg', '.jpeg', '.png'))]
    tasks = []
    for idx, t in enumerate(sorted(titles)):
        ii = info.get(t)
        if not ii:
            continue
        thumb = ('https://commons.wikimedia.org/wiki/Special:FilePath/'
                 + urllib.parse.quote(t.replace(' ', '_')) + '?width=1280')
        fn = f'{idx:04d}' + ('.jpg' if 'jpeg' in (ii.get('mime') or 'jpeg') else '.png')
        tasks.append((idx, t, ii, thumb, IMG_DIR / fn))

    todo = [x for x in tasks if not (x[4].exists() and x[4].stat().st_size > 20000)]
    print('to download', len(todo), 'of', len(tasks), flush=True)

    def dl(x):
        try:
            curl(x[3], out=x[4], timeout=90, follow=True, tries=4)
            return x[0], 'ok'
        except Exception as e:
            return x[0], str(e)[:80]

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=10) as ex:
        done = 0
        for idx, st in ex.map(dl, todo):
            done += 1
            if done % 20 == 0:
                print('  dl', done, '/', len(todo), flush=True)

    rows = []
    for idx, t, ii, thumb, p in tasks:
        if not p.exists() or p.stat().st_size < 5000:
            continue
        em = ii.get('extmetadata', {})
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
            'dhash64': dh, 'width': w, 'height': h, 'bytes': len(b),
            'title': t,
            'page_url': 'https://commons.wikimedia.org/wiki/' + urllib.parse.quote(t.replace(' ', '_')),
            'media_url': ii.get('url', ''),
            'thumb_url': thumb,
            'mime': ii.get('mime', ''),
            'description': meta(em, 'ImageDescription')[:700],
            'object_name': meta(em, 'ObjectName')[:300],
            'artist': meta(em, 'Artist')[:200],
            'credit': meta(em, 'Credit')[:200],
            'date': meta(em, 'DateTimeOriginal')[:80],
            'license': meta(em, 'LicenseShortName'),
            'license_url': meta(em, 'LicenseUrl'),
            'usage_terms': meta(em, 'UsageTerms')[:200],
            'categories': ';'.join(sorted(items[t]))[:400],
            'wikipedia_categories': meta(em, 'Categories')[:400],
        })

    with OUT.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print('saved', len(rows), '->', OUT)


if __name__ == '__main__':
    main()
