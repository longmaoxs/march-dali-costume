#!/usr/bin/env python3
"""Fetch a page, list its images in document order, and download them.

Usage:
    python3 collect.py --family F03 --name "海东宣传·金梭岛本主节" --url URL [--url URL ...]

Writes:
    build/pages/<family>-<idx>.html
    build/originals/<family>/<family>-cNN.jpg
    build/candidates/<family>.csv

Nothing is decided here: this is only a fetch+measure step. Curation happens later.
"""
import argparse, csv, hashlib, html, io, json, os, re, sys, time
from html.parser import HTMLParser
from urllib.parse import urljoin

import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36")


def fetch(url, referer=None, timeout=40, raw=False):
    req = urllib.request.Request(url)
    req.add_header("User-Agent", UA)
    req.add_header("Accept", "text/html,application/xhtml+xml,image/*,*/*;q=0.8")
    req.add_header("Accept-Language", "zh-CN,zh;q=0.9")
    if referer:
        req.add_header("Referer", referer)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
        status = r.status
        ctype = r.headers.get("Content-Type", "")
    if raw:
        return status, data, ctype
    enc = "utf-8"
    m = re.search(r"charset=([\w-]+)", ctype)
    if m:
        enc = m.group(1)
    else:
        m = re.search(rb'charset=["\']?([\w-]+)', data[:4000])
        if m:
            enc = m.group(1).decode("ascii", "ignore")
    try:
        return status, data.decode(enc, "replace"), ctype
    except LookupError:
        return status, data.decode("utf-8", "replace"), ctype


class Stream(HTMLParser):
    """Ordered stream of text blocks and <img> tags, with the text just before each image."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tokens = []   # ("text"|"img", payload)
        self.meta = {}
        self._in = []
        self._buf = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "nav", "footer", "aside"):
            self._skip += 1
            return
        if tag == "meta":
            p = (a.get("property") or a.get("name") or "").lower()
            c = a.get("content") or ""
            if p in ("og:title", "og:description", "article:published_time",
                     "og:image", "weibo:article:create_at", "og:site_name"):
                self.meta.setdefault(p, c)
        if tag == "title" and not self.meta.get("title"):
            self._in.append("title")
        if tag in ("p", "div", "br", "h1", "h2", "h3", "li", "td", "section", "figcaption"):
            self._flush()
        if tag == "img":
            self._flush()
            src = (a.get("data-src") or a.get("data-original") or a.get("data-lazy-src")
                   or a.get("src") or "")
            if src:
                self.tokens.append(("img", {"src": src, "alt": a.get("alt") or "",
                                            "w": a.get("width"), "h": a.get("height")}))
        if tag in ("figure", "figcaption"):
            pass

    def handle_endtag(self, tag):
        if tag in ("script", "style", "nav", "footer", "aside"):
            self._skip = max(0, self._skip - 1)
            return
        if tag == "title":
            if self._in and self._in[-1] == "title":
                self._in.pop()
            self._flush()
        if tag in ("p", "div", "br", "h1", "h2", "h3", "li", "td", "figcaption", "section"):
            self._flush()

    def handle_data(self, d):
        if self._skip:
            return
        if self._in and self._in[-1] == "title":
            self.meta.setdefault("title", d.strip())
            return
        self._buf.append(d)

    def _flush(self):
        t = re.sub(r"\s+", " ", "".join(self._buf)).strip()
        self._buf = []
        if t:
            self.tokens.append(("text", t))


def parse_page(raw_html):
    p = Stream()
    p.feed(raw_html)
    p.close()
    p._flush()
    # attach preceding text to each image
    out, last = [], []
    for kind, payload in p.tokens:
        if kind == "text":
            last.append(payload)
            last = last[-3:]
        else:
            out.append({"img": payload, "preceding": " | ".join(last)})
    return p.meta, out


def dhash64(path_or_bytes, size=8):
    from PIL import Image
    if isinstance(path_or_bytes, bytes):
        im = Image.open(io.BytesIO(path_or_bytes))
    else:
        im = Image.open(path_or_bytes)
    im = im.convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(im.getdata())
    bits = 0
    for row in range(size):
        for col in range(size):
            left = px[row * (size + 1) + col]
            right = px[row * (size + 1) + col + 1]
            bits = (bits << 1) | (1 if left > right else 0)
    return "%016x" % bits


IMG_EXT = re.compile(r"\.(jpe?g|png|webp|bmp)(?:[?#!]|$)", re.I)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--name", default="")
    ap.add_argument("--url", action="append", default=[])
    ap.add_argument("--max", type=int, default=40)
    ap.add_argument("--min-side", type=int, default=380)
    args = ap.parse_args()

    os.makedirs(os.path.join(BUILD, "pages"), exist_ok=True)
    os.makedirs(os.path.join(BUILD, "originals", args.family), exist_ok=True)
    os.makedirs(os.path.join(BUILD, "candidates"), exist_ok=True)

    rows = []
    n = 0
    for pi, page_url in enumerate(args.url):
        try:
            status, page, ctype = fetch(page_url)
        except Exception as exc:  # noqa: BLE001
            print("PAGE FAIL", page_url, exc, file=sys.stderr)
            continue
        with open(os.path.join(BUILD, "pages", f"{args.family}-p{pi}.html"), "w",
                  encoding="utf-8") as fh:
            fh.write(page)
        meta, imgs = parse_page(page)
        print(f"[{args.family}] page{pi} status={status} imgs={len(imgs)} title={meta.get('title') or meta.get('og:title')!r}")
        seen = set()
        for it in imgs:
            src = urljoin(page_url, it["img"]["src"])
            if not IMG_EXT.search(src):
                continue
            if src in seen:
                continue
            seen.add(src)
            n += 1
            cid = f"{args.family}-c{n:02d}"
            try:
                st, data, ct = fetch(src, referer=page_url, raw=True)
            except Exception as exc:  # noqa: BLE001
                rows.append(dict(cand_id=cid, family_id=args.family, page_url=page_url, idx=n,
                                 media_url=src, page_title=meta.get("og:title") or meta.get("title") or "",
                                 published_at=meta.get("article:published_time") or meta.get("weibo:article:create_at") or "",
                                 alt=it["img"]["alt"], preceding=it["preceding"], http=0,
                                 width=0, height=0, bytes=0, sha256="", sha_dhash="",
                                 local_path="", note=f"download_fail:{type(exc).__name__}"))
                print("  IMG FAIL", cid, src, exc, file=sys.stderr)
                continue
            w = h = 0
            try:
                from PIL import Image
                im = Image.open(io.BytesIO(data))
                w, h = im.size
            except Exception:  # noqa: BLE001
                pass
            sha = hashlib.sha256(data).hexdigest()
            dh = ""
            try:
                dh = dhash64(data)
            except Exception:  # noqa: BLE001
                pass
            ext = os.path.splitext(src.split("?")[0])[1].lower() or ".jpg"
            if ext not in (".jpg", ".jpeg", ".png", ".webp", ".bmp"):
                ext = ".jpg"
            local = os.path.join(BUILD, "originals", args.family, f"{cid}{ext}")
            with open(local, "wb") as fh:
                fh.write(data)
            ok = min(w, h) >= args.min_side
            rows.append(dict(cand_id=cid, family_id=args.family, page_url=page_url, idx=n,
                             media_url=src, page_title=meta.get("og:title") or meta.get("title") or "",
                             published_at=meta.get("article:published_time") or meta.get("weibo:article:create_at") or "",
                             alt=it["img"]["alt"], preceding=it["preceding"], http=st,
                             width=w, height=h, bytes=len(data), sha256=sha, sha_dhash=dh,
                             local_path=os.path.relpath(local, HERE),
                             note="" if ok else "below_min_side"))
            time.sleep(0.15)
            if n >= args.max:
                break

    out = os.path.join(BUILD, "candidates", f"{args.family}.csv")
    fields = ["cand_id", "family_id", "page_url", "idx", "media_url", "page_title",
              "published_at", "alt", "preceding", "http", "width", "height", "bytes",
              "sha256", "sha_dhash", "local_path", "note"]
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"[{args.family}] wrote {len(rows)} candidates -> {os.path.relpath(out, HERE)}")


if __name__ == "__main__":
    main()
