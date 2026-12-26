#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""页面探针：把页面按「文本段 / img」顺序打印，便于把图注和图片对上。

用法：python3 probe.py <url> [max_chars]
不下载图片，只读公开页 HTML。
"""
import re
import sys
import urllib.parse
import urllib.request

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": url})
    with urllib.request.urlopen(req, timeout=45) as r:
        raw = r.read()
        ctype = r.headers.get("Content-Type", "")
    enc = "utf-8"
    m = re.search(rb'charset=["\']?([\w-]+)', raw[:4000], re.I)
    if m:
        enc = m.group(1).decode("ascii", "ignore")
    if enc.lower() in ("gb2312", "gbk", "gb18030"):
        enc = "gb18030"
    return raw.decode(enc, "ignore"), ctype


def main():
    url = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 12000
    html, ctype = get(url)
    html = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S | re.I)
    parts = re.split(r"(<img\b[^>]*>)", html, flags=re.I)
    out = []
    for p in parts:
        if p.lower().startswith("<img"):
            src = ""
            for attr in ("src", "data-src", "data-original", "data-lazy-src", "data-url",
                         "data-original-src"):
                mm = re.search(attr + r'=["\']([^"\']+)', p, re.I)
                if mm:
                    src = mm.group(1)
                    break
            if not src:
                continue
            if src.startswith("//"):
                src = "https:" + src
            elif src.startswith("/"):
                u = urllib.parse.urlsplit(url)
                src = f"{u.scheme}://{u.netloc}" + src
            elif not src.startswith("http"):
                src = urllib.parse.urljoin(url, src)
            out.append(f"\n[IMG] {src}\n")
        else:
            t = re.sub(r"<[^>]+>", "\n", p)
            t = re.sub(r"[ \t\u00a0]+", " ", t)
            t = re.sub(r"\n\s*\n+", "\n", t).strip()
            if t:
                out.append(t + "\n")
    txt = "".join(out)
    print(f"### {url}  ({len(html)} bytes, {ctype})")
    print(txt[:limit])


if __name__ == "__main__":
    main()
