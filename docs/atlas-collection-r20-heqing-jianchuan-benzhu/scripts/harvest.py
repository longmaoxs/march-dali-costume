#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Harvest public page images (v2): handles real_src, &amp;, and &NNN size suffixes on sina blogs."""
import html as htmlmod
import json, os, re, subprocess, sys
from io import BytesIO
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAND = os.path.join(BASE, "candidates")
SNAP = os.path.join(BASE, "pages")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"


def fetch(url, referer=None, binary=False, timeout=45):
    cmd = ["curl", "-sSL", "-A", UA, "--max-time", str(timeout)]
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


def strip_tags(s):
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = htmlmod.unescape(s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


IMG_RE = re.compile(r"<img[^>]*>", re.I)


def attr(tag, name):
    m = re.search(r'%s\s*=\s*["\']?\s*([^"\'>\s]+)' % name, tag, re.I)
    return m.group(1) if m else None


def clean(u):
    u = htmlmod.unescape(u or "")
    u = re.sub(r"&(690|700|710|720|750|800|850|900|1000|1200)$", "", u)
    if "sinaimg.cn" in u:
        u = re.sub(r"/(mw690|bmiddle|crop\.\w+|orj\d+|thumbnail|thumb|w\d+)/", "/large/", u)
    return u


def page_images(html, page_url):
    out = []
    for m in IMG_RE.finditer(html):
        tag = m.group(0)
        src = None
        for a in ("data-original", "real_src", "data-src", "data-lazy-src", "data-url", "src"):
            v = attr(tag, a)
            if v and not v.startswith("data:") and not v.endswith(".svg") and not v.endswith(".gif"):
                src = v
                break
        if not src:
            continue
        src = clean(src)
        if src.startswith("//"):
            src = "https:" + src
        elif src.startswith("/"):
            mm = re.match(r"(https?://[^/]+)", page_url)
            if not mm:
                continue
            src = mm.group(1) + src
        if not src.startswith("http"):
            from urllib.parse import urljoin
            src = urljoin(page_url, src)
        if not src.startswith("http"):
            continue
        alt = strip_tags(attr(tag, "alt") or "")
        title = strip_tags(attr(tag, "title") or "")
        pre = strip_tags(html[max(0, m.start() - 1500):m.start()])[-200:]
        post = strip_tags(html[m.end():m.end() + 400])[:200]
        out.append({"media_url": src, "alt": alt, "title": title,
                    "ctx_before": pre, "ctx_after": post})
    return out


def main():
    os.makedirs(CAND, exist_ok=True)
    os.makedirs(SNAP, exist_ok=True)
    pages = json.load(open(os.path.join(BASE, "pages.json"), encoding="utf-8"))
    want = set(sys.argv[1:])
    if want:
        pages = [p for p in pages if p["page_id"] in want]
    rows = []
    for p in pages:
        pid = p["page_id"]
        html = fetch(p["url"])
        if not html:
            rows.append({**p, "status": "blocked", "reason": "fetch failed"})
            print(f"[blocked] {pid} {p['url']}", flush=True)
            continue
        open(os.path.join(SNAP, pid + ".html"), "w", encoding="utf-8").write(html)
        imgs = page_images(html, p["url"])
        seen = set()
        n = 0
        for im in imgs:
            u = im["media_url"]
            if u in seen:
                continue
            seen.add(u)
            if any(x in u.lower() for x in ("logo", "icon", "avatar", "qrcode", "share", "weixin", "wx_", "sg_trans")):
                continue
            raw = fetch(u, referer=p["url"], binary=True)
            if not raw or len(raw) < 12000:
                continue
            try:
                with Image.open(BytesIO(raw)) as im_obj:
                    w, h = im_obj.size
                    im_obj.verify()
            except Exception:
                continue
            if w < 480 or h < 320:
                continue
            n += 1
            fn = f"{pid}-{n:02d}.jpg"
            with Image.open(BytesIO(raw)) as im_obj:
                im_obj.convert("RGB").save(os.path.join(CAND, fn), "JPEG", quality=92)
            rows.append({**p, "status": "ok", "file": fn, "width": w, "height": h,
                         "bytes": len(raw), "media_url": u, "alt": im["alt"],
                         "title": im["title"], "ctx_before": im["ctx_before"],
                         "ctx_after": im["ctx_after"]})
            print(f"[ok] {fn} {w}x{h} {u}", flush=True)
        if n == 0:
            rows.append({**p, "status": "noimg"})
    with open(os.path.join(BASE, "candidates.jsonl"), "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    ok = sum(1 for r in rows if r.get("status") == "ok")
    print(json.dumps({"rows": len(rows), "ok": ok}, ensure_ascii=False))


if __name__ == "__main__":
    main()
