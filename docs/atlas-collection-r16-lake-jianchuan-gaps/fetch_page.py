#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抓取单个页面并列出图片直链（只做提取，不做判定）。

用法：python3 fetch_page.py <url> [--out name]
输出：build/.../pages/<name>.html 与 <name>.imgs.txt
"""
import hashlib
import os
import re
import sys
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, "build", "atlas-collection-r16-lake-jianchuan-gaps", "pages")

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/128.0 Safari/537.36")

IMG_RE = re.compile(r'<img[^>]+>', re.I)
SRC_RE = re.compile(r'(?:data-src|data-original|src)\s*=\s*["\']([^"\']+)["\']', re.I)
ALT_RE = re.compile(r'alt\s*=\s*["\']([^"\']*)["\']', re.I)


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Referer": "https://www.baidu.com/",
        "Accept-Language": "zh-CN,zh;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
        ctype = r.headers.get("Content-Type", "")
    if "charset=gb" in ctype.lower() or "gb2312" in ctype.lower():
        return raw.decode("gb18030", "replace")
    return raw.decode("utf-8", "replace")


def main():
    url = sys.argv[1]
    name = sys.argv[3] if len(sys.argv) > 3 else hashlib.md5(url.encode()).hexdigest()[:10]
    os.makedirs(OUT, exist_ok=True)
    html = fetch(url)
    with open(os.path.join(OUT, name + ".html"), "w", encoding="utf-8") as fh:
        fh.write(html)
    rows = []
    for tag in IMG_RE.findall(html):
        src = SRC_RE.search(tag)
        alt = ALT_RE.search(tag)
        if not src:
            continue
        u = src.group(1)
        if u.startswith("//"):
            u = "https:" + u
        if not u.startswith("http"):
            continue
        if re.search(r"\.(gif|svg)(\?|$)", u, re.I):
            continue
        rows.append((u, alt.group(1) if alt else ""))
    dst = os.path.join(OUT, name + ".imgs.txt")
    with open(dst, "w", encoding="utf-8") as fh:
        for u, a in rows:
            fh.write(u + "\t" + a.replace("\t", " ") + "\n")
    print("page:", len(html), "chars; imgs:", len(rows))
    for u, a in rows[:40]:
        print(" ", u, "|", a[:60])


if __name__ == "__main__":
    main()
