#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Download every plausible content image from one page and fingerprint it.

usage: python3 harvest.py <slug> <page_url> [<extra_image_url> ...]

Writes build/candidates/<slug>.csv with cand_id, slug, page_url, media_url,
sha256, sha_dhash, pixel_size, bytes, path. Images land in build/candidates/<slug>/.
Plain GET only: no cookies, no login, no proxy, no access-control circumvention.
"""
import csv, hashlib, os, re, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, 'build')
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120 Safari/537.36')
UA_M = ('Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 '
        '(KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1')
MOBILE_HOSTS = ('toutiao', 'weibo', 'meipian', 'sohu')
SKIP = re.compile(r'(avatar|logo|icon|qrcode|ewm|share|blank|spacer|loading|placeholder|banner_ad|/ads?/)', re.I)
IMG = re.compile(r'https?://[^\s"\'<>()\\]+?\.(?:jpg|jpeg|png|webp)(?:\?[^\s"\'<>()\\]*)?', re.I)
# hosts that serve images without a file extension in the path
IMG_HOST = re.compile(r'https://[^\s"\'<>()\\]*?(?:toutiaoimg|byteimg|pstatp|hdslb|meipian)\.(?:com|cn)/[^\s"\'<>()\\]+', re.I)


def get(url, referer=None, timeout=30, mobile=False):
    ua = UA_M if (mobile and any(h in url for h in MOBILE_HOSTS)) else UA
    hdr = {'User-Agent': ua, 'Accept': '*/*'}
    if referer:
        hdr['Referer'] = referer
    req = urllib.request.Request(url, headers=hdr)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def dhash64(path):
    from PIL import Image
    im = Image.open(path).convert('L').resize((9, 8), Image.LANCZOS)
    px = list(im.getdata())
    bits = 0
    for row in range(8):
        for col in range(8):
            bits = (bits << 1) | (1 if px[row * 9 + col] > px[row * 9 + col + 1] else 0)
    return '%016x' % bits


def main():
    slug, page = sys.argv[1], sys.argv[2]
    extra = sys.argv[3:]
    outdir = os.path.join(BUILD, 'candidates', slug)
    os.makedirs(outdir, exist_ok=True)
    urls = []
    html = ''
    try:
        html = get(page, mobile=True).decode('utf-8', 'replace')
    except Exception as exc:
        print('PAGE FAIL', page, exc, file=sys.stderr)
    for m in re.findall(r'(?:data-original|data-src|data-actualsrc|data-lazy-src)="([^"]+)"', html):
        urls.append(m)
    urls.extend(IMG.findall(html))
    urls.extend(IMG_HOST.findall(html))
    urls.extend(extra)
    seen, rows = set(), []
    for u in urls:
        u = u.replace('&amp;', '&')
        if u.startswith('//'):
            u = 'https:' + u
        elif u.startswith('/'):
            u = urllib.parse.urljoin(page, u)
        if not u.startswith('http') or SKIP.search(u) or u in seen:
            continue
        seen.add(u)
        try:
            data = get(u, referer=page)
        except Exception as exc:
            print('  skip', u[:90], exc, file=sys.stderr)
            continue
        if len(data) < 25000:
            continue
        tmp = os.path.join(outdir, 'tmp.bin')
        open(tmp, 'wb').write(data)
        try:
            from PIL import Image
            im = Image.open(tmp)
            w, h = im.size
            if w < 300 or h < 200 or w * h < 160000:
                os.remove(tmp)
                continue
            im.convert('RGB').save(tmp + '.jpg', 'JPEG', quality=95)
            os.replace(tmp + '.jpg', tmp)
        except Exception:
            if os.path.exists(tmp):
                os.remove(tmp)
            continue
        sha = hashlib.sha256(data).hexdigest()
        final = os.path.join(outdir, sha[:12] + '.jpg')
        os.replace(tmp, final)
        rows.append({
            'cand_id': slug.upper().replace('-', '')[:6] + '-%02d' % (len(rows) + 1),
            'slug': slug, 'page_url': page, 'media_url': u,
            'sha256': sha, 'sha_dhash': dhash64(final),
            'pixel_size': '%dx%d' % (w, h), 'bytes': len(data),
            'path': os.path.relpath(final, HERE),
        })
        print('  ok %dx%d %dKB %s' % (w, h, len(data) // 1024, u[:95]))
    out = os.path.join(BUILD, 'candidates', slug + '.csv')
    with open(out, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['cand_id', 'slug', 'page_url', 'media_url', 'sha256',
                                           'sha_dhash', 'pixel_size', 'bytes', 'path'])
        w.writeheader()
        w.writerows(rows)
    print(slug, 'kept', len(rows))


if __name__ == '__main__':
    main()
