#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Harvest public page images for r20-accessories.
Plain GET of publicly reachable pages only; no login, no paywall/JS-shell bypass.
Usage: python3 harvest.py urls.txt
  urls.txt: one line per page, "<page_id>\t<url>"
Outputs candidates/ and pages/, plus candidates.json (page_id, media_url, referer, alt).
"""
import json, os, re, subprocess, sys
from urllib.parse import urljoin

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAND = os.path.join(BASE, "candidates")
SNAP = os.path.join(BASE, "pages")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
MIN_W = 560


def fetch(url, referer=None, binary=False, timeout=40):
    cmd = ["curl", "-sSL", "-A", UA, "--max-time", str(timeout), "--compressed"]
    if referer:
        cmd += ["-e", referer]
    cmd.append(url)
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0 or not p.stdout:
        return None
    if binary:
        return p.stdout
    raw = p.stdout
    for enc in ("utf-8", "gb18030"):
        try:
            t = raw.decode(enc)
            if "\ufffd" not in t[:3000]:
                return t
        except Exception:
            continue
    return raw.decode("utf-8", "ignore")


IMG_RE = re.compile(r"<img[^>]*>", re.I)


def attr(tag, name):
    m = re.search(r'%s\s*=\s*["\']([^"\']+)' % name, tag, re.I)
    return m.group(1) if m else None


def page_images(html, page_url):
    out = []
    for m in IMG_RE.finditer(html):
        tag = m.group(0)
        src = None
        for a in ("data-original", "real_src", "data-src", "data-lazy-src", "data-url", "data-mce-src", "src"):
            v = attr(tag, a)
            if v and not v.startswith("data:") and not v.endswith(".svg") and not v.endswith(".gif"):
                src = v
                break
        if not src:
            continue
        src = src.strip()
        if src.startswith("//"):
            src = "https:" + src
        elif src.startswith("/") or not src.startswith("http"):
            src = urljoin(page_url, src)
        alt = attr(tag, "alt") or ""
        title = attr(tag, "title") or ""
        out.append({"media_url": src, "alt": (alt or title).strip()})
    # de-dup same url keep order
    seen, res = set(), []
    for o in out:
        if o["media_url"] in seen:
            continue
        seen.add(o["media_url"])
        res.append(o)
    return res


def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(CAND, exist_ok=True)
    os.makedirs(SNAP, exist_ok=True)
    urls = []
    for line in open(sys.argv[1], encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        pid, url = line.split("\t")
        urls.append((pid, url))
    manifest = []
    for pid, url in urls:
        html = fetch(url)
        if not html:
            manifest.append({"page_id": pid, "page_url": url, "status": "fetch-fail"})
            open(os.path.join(SNAP, pid + ".html"), "w").write("")
            continue
        open(os.path.join(SNAP, pid + ".html"), "w", encoding="utf-8").write(html)
        imgs = page_images(html, url)
        n = 0
        for i, im in enumerate(imgs, 1):
            raw = fetch(im["media_url"], referer=url, binary=True, timeout=45)
            if not raw or len(raw) < 12000:
                continue
            fn = "%s-%02d.jpg" % (pid, i)
            path = os.path.join(CAND, fn)
            open(path, "wb").write(raw)
            try:
                from PIL import Image
                from io import BytesIO
                with Image.open(BytesIO(raw)) as imo:
                    w, h = imo.size
            except Exception:
                os.remove(path)
                continue
            if w < MIN_W:
                os.remove(path)
                continue
            n += 1
            manifest.append({"page_id": pid, "page_url": url, "file": fn, "media_url": im["media_url"],
                             "alt": im["alt"], "w": w, "h": h, "bytes": len(raw)})
        print("%s %s imgs=%d kept=%d" % (pid, url[:70], len(imgs), n))
    json.dump(manifest, open(os.path.join(BASE, "candidates.json"), "w"), ensure_ascii=False, indent=1)
    print("total kept", sum(1 for m in manifest if m.get("file")))


if __name__ == "__main__":
    main()
