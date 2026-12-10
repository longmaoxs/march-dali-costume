#!/usr/bin/env python3
"""Harvest every usable image from article pages, then dedupe by SHA-256.

Why this exists: image-search APIs give noise; a single local-news article often
has 10-20 usable photos. This script fetches pages, extracts <img>/data-src/
background/JSON image URLs, downloads with the page as Referer, and writes an
index that can go straight into the audit-sheet step.

Usage:
  python scripts/harvest_page_images.py --out raw/harvest pages.txt
  python scripts/harvest_page_images.py --out raw/harvest URL1 URL2 ...
  python scripts/harvest_page_images.py --out raw/harvest --save-html pages.txt

pages.txt: one URL per line; blank lines and # comments are ignored.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36")
IMG_RE = re.compile(r"\.(?:jpe?g|png|webp|gif)(?:\?|$)", re.I)
SKIP = ("logo", "icon", "avatar", "qrcode", "qr-code", "blank.gif", "share",
        "spacer", "pixel.gif", "beian", "favicon")


def fetch(url: str, timeout: int) -> bytes:
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,image/avif,image/webp,*/*;q=0.8",
        "Accept-Encoding": "identity",
        "Referer": "https://www.baidu.com/",
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def extract_urls(text: str, base: str) -> list[str]:
    vals: list[str] = []
    patterns = [
        r'<img[^>]+(?:src|data-src|data-original|data-lazy-src)=["\']([^"\']+)',
        r'background-image\s*:\s*url\(["\']?([^"\')]+)',
        r'"(?:img|image|pic|thumb|url)"\s*:\s*"([^"]+)"',
    ]
    for pat in patterns:
        vals += re.findall(pat, text, re.I)
    out: list[str] = []
    for v in vals:
        v = html.unescape(v).replace("\\/", "/").strip()
        if not v or v.startswith(("data:", "javascript:", "mailto:")):
            continue
        if v.startswith("//"):
            v = "https:" + v
        else:
            v = urllib.parse.urljoin(base, v)
        if not v.startswith(("http://", "https://")):
            continue
        if not IMG_RE.search(v):
            continue
        low = v.lower()
        if any(k in low for k in SKIP):
            continue
        if v not in out:
            out.append(v)
    return out


def download(item, out_dir: str, timeout: int):
    i, url, page_url = item
    fn = os.path.join(out_dir, f"h{i:03d}.jpg")
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
        "Accept-Encoding": "identity",
        "Referer": page_url,
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
    except Exception:
        return None
    if len(data) < 12000:
        return None
    with open(fn, "wb") as f:
        f.write(data)
    return fn, hashlib.sha256(data).hexdigest(), url, page_url


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pages", nargs="*", help="page URLs")
    ap.add_argument("--urls", help="file with one page URL per line")
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=int, default=25)
    ap.add_argument("--max-pages", type=int, default=80)
    ap.add_argument("--max-images", type=int, default=300)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--save-html", action="store_true")
    args = ap.parse_args()

    pages = list(args.pages)
    if args.urls:
        for line in open(args.urls, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#"):
                pages.append(line)
    # stable unique
    seen_pages = set()
    pages = [p for p in pages if not (p in seen_pages or seen_pages.add(p))]
    pages = pages[: args.max_pages]
    if not pages:
        print("no pages", file=sys.stderr)
        return 2

    os.makedirs(args.out, exist_ok=True)
    all_urls: dict[str, str] = {}
    for n, page in enumerate(pages, 1):
        try:
            raw = fetch(page, args.timeout)
            text = raw.decode("utf-8", "ignore")
        except Exception as e:
            print(f"page {n}/{len(pages)} FAIL {page} {e}", file=sys.stderr)
            continue
        if args.save_html:
            with open(os.path.join(args.out, f"page{n:02d}.html"), "wb") as f:
                f.write(raw)
        urls = extract_urls(text, page)
        for u in urls:
            all_urls.setdefault(u, page)
        print(f"page {n}/{len(pages)} {len(urls):3d} imgs  {page}")
        if len(all_urls) >= args.max_images:
            break

    items = [(i, u, p) for i, (u, p) in enumerate(all_urls.items())]
    items = items[: args.max_images]
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        for r in ex.map(lambda x: download(x, args.out, args.timeout), items):
            if r:
                results.append(r)

    seen_sha = set()
    kept = []
    for fn, sha, url, page in results:
        if sha in seen_sha:
            os.remove(fn)
            continue
        seen_sha.add(sha)
        kept.append({"file": fn, "sha256": sha, "url": url, "page": page})

    with open(os.path.join(args.out, "index.json"), "w", encoding="utf-8") as f:
        json.dump(kept, f, ensure_ascii=False, indent=1)
    with open(os.path.join(args.out, "manifest.csv"), "w", encoding="utf-8-sig",
              newline="") as f:
        import csv
        w = csv.writer(f)
        w.writerow(["file", "sha256", "url", "page"])
        for x in kept:
            w.writerow([x["file"], x["sha256"], x["url"], x["page"]])

    print(f"pages={len(pages)} urls={len(all_urls)} downloaded={len(results)} unique={len(kept)} out={args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
