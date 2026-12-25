# -*- coding: utf-8 -*-
"""采集公开无登录页面正文配图（只落 Git 忽略目录 candidates/raw），并逐图算 SHA-256/dHash/尺寸。
运行：/usr/bin/python3 docs/atlas-collection-r18-weishan-yangbi-yongping/harvest.py [source_id ...]
"""
import csv, hashlib, html, os, re, sys, time, urllib.parse, urllib.request, warnings
from pathlib import Path
from PIL import Image
warnings.filterwarnings('ignore')
Image.MAX_IMAGE_PIXELS = None

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-r18-weishan-yangbi-yongping'
RAW = CACHE / 'raw'
CAND = CACHE / 'candidates'
RAW.mkdir(parents=True, exist_ok=True)
CAND.mkdir(parents=True, exist_ok=True)
MANIFEST = HERE / 'sources.csv'
OUT = CACHE / 'candidates.csv'
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0 Safari/537.36')
IMG_ATTR = re.compile(r'<(?:img|IMG)\b[^>]*>')
ATTR = re.compile(r'(src|data-src|data-original|data-lazy-src|data-url|data-actualsrc)\s*=\s*["\']([^"\']+)["\']')
ALT = re.compile(r'alt\s*=\s*["\']([^"\']*)["\']')
SKIP_TOKENS = ('logo', 'icon', 'ico/', 'qrcode', 'erweima', 'weixin', 'weibo', 'banner',
               'arrow', 'share', 'sprite', 'blank.gif', 'loading.gif', 'placeholder',
               'default.', 'bg.jpg', 'spacer', 'pixel', 'wx.jpg', 'wb.jpg', 'gongan',
               'beian', 'jiucuo', 'zfjd')


def dhash(im):
    im = im.convert('L').resize((9, 8), Image.Resampling.LANCZOS)
    px = list(im.getdata())
    bits = 0
    for r in range(8):
        for c in range(8):
            bits = (bits << 1) | (1 if px[r * 9 + c] > px[r * 9 + c + 1] else 0)
    return f'{bits:016x}'


def fetch(url, referer=None):
    req = urllib.request.Request(url, headers={
        'User-Agent': UA,
        'Accept': 'text/html,application/xhtml+xml,image/avif,image/webp,*/*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        **({'Referer': referer} if referer else {}),
    })
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.read(), r.headers.get('Content-Type', '')


def parse_page(text):
    imgs = []
    for tag in IMG_ATTR.findall(text):
        m = ATTR.search(tag)
        if not m:
            continue
        url = html.unescape(m.group(2)).strip()
        if not url or url.startswith('data:'):
            continue
        if any(t in url.lower() for t in SKIP_TOKENS):
            continue
        alt = ALT.search(tag)
        imgs.append({'url': url, 'alt': html.unescape(alt.group(1)).strip() if alt else ''})
    return imgs


def abs_url(base, u):
    if u.startswith('//'):
        return 'https:' + u
    return urllib.parse.urljoin(base, u)


def main():
    wanted = set(sys.argv[1:])
    with MANIFEST.open(encoding='utf-8', newline='') as f:
        sources = [r for r in csv.DictReader(f) if not wanted or r['source_id'] in wanted]
    rows = []
    if wanted and OUT.exists():
        with OUT.open(encoding='utf-8', newline='') as f:
            rows = [r for r in csv.DictReader(f) if r['source_id'] not in wanted]
    for s in sources:
        sid = s['source_id']
        page = s['source_url']
        print('##', sid, page, flush=True)
        try:
            body, ctype = fetch(page)
        except Exception as e:
            print('  page fail', e, flush=True)
            rows.append({'source_id': sid, 'page': page, 'idx': '', 'status': 'page_fail',
                         'media_url': '', 'local_file': '', 'alt': str(e)[:120],
                         'sha256': '', 'dhash': '', 'width': '', 'height': '', 'bytes': '',
                         'page_title': ''})
            continue
        text = body.decode('utf-8', 'ignore')
        (RAW / f'{sid}.html').write_text(text, encoding='utf-8')
        title = re.search(r'<title>(.*?)</title>', text, re.S)
        title = html.unescape(title.group(1)).strip() if title else ''
        imgs = parse_page(text)
        print('  imgs', len(imgs), title[:40], flush=True)
        d = CAND / sid
        d.mkdir(parents=True, exist_ok=True)
        n = 0
        for i, im in enumerate(imgs):
            u = abs_url(page, im['url'])
            ext = os.path.splitext(urllib.parse.urlparse(u).path)[1].lower()
            if ext not in ('.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp'):
                ext = '.jpg'
            try:
                data, _ = fetch(u, referer=page)
                if len(data) < 20000:
                    continue
                fn = f'{i:02d}{ext}'
                (d / fn).write_bytes(data)
                with Image.open(d / fn) as img:
                    w, h = img.size
                    dh = dhash(img)
                if min(w, h) < 240:
                    continue
                rows.append({
                    'source_id': sid, 'page': page, 'idx': f'{i:02d}', 'status': 'ok',
                    'media_url': u, 'local_file': str((d / fn).relative_to(CACHE)),
                    'alt': im['alt'][:200], 'sha256': hashlib.sha256(data).hexdigest(),
                    'dhash': dh, 'width': w, 'height': h, 'bytes': len(data),
                    'page_title': title,
                })
                n += 1
            except Exception as e:
                rows.append({'source_id': sid, 'page': page, 'idx': f'{i:02d}', 'status': 'img_fail',
                             'media_url': u, 'local_file': '', 'alt': str(e)[:120],
                             'sha256': '', 'dhash': '', 'width': '', 'height': '', 'bytes': '',
                             'page_title': title})
            time.sleep(0.3)
        print('  saved', n, flush=True)
    with OUT.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    ok = [r for r in rows if r['status'] == 'ok']
    print('total saved', len(ok), 'rows', len(rows), '->', OUT, flush=True)


if __name__ == '__main__':
    main()
