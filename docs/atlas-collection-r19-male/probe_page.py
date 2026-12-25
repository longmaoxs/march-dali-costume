#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按文档顺序输出图片与前后文字块，便于把每张图对到小节/图注。

用法: python3 probe_page.py <url> [--json]
输出: 每张图一行：idx  src  |  prev_text  ||  next_text
"""
import json
import re
import sys
import urllib.request
from html.parser import HTMLParser

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

SKIP_TAGS = {"script", "style", "noscript"}


class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self.in_title = False
        self.skip = 0
        self.seq = []  # ('t', text) / ('i', src)
        self.buf = []

    def flush(self):
        t = " ".join(self.buf).strip()
        if t:
            self.seq.append(("t", re.sub(r"\s+", " ", t)))
        self.buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in SKIP_TAGS:
            self.skip += 1
            return
        if tag == "title":
            self.in_title = True
        if tag == "img" and not self.skip:
            src = (a.get("src") or a.get("data-src") or a.get("data-original")
                   or a.get("data-lazy-src") or a.get("data-url") or "")
            if src:
                self.flush()
                self.seq.append(("i", {"src": src, "alt": a.get("alt", "")}))

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self.skip:
            self.skip -= 1
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.skip:
            return
        d = data.strip()
        if not d:
            return
        if self.in_title:
            self.title += d
        self.buf.append(d)
        if len(self.buf) > 30:
            self.flush()


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": url})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read()
    enc = "utf-8"
    m = re.search(rb'charset=["\']?([\w-]+)', raw[:4000], re.I)
    if m:
        enc = m.group(1).decode("ascii", "ignore")
    if enc.lower() in ("gb2312", "gbk"):
        enc = "gb18030"
    return raw.decode(enc, "ignore")


def main():
    url = sys.argv[1]
    html = fetch(url)
    p = P()
    p.feed(html)
    p.flush()
    seq = p.seq
    imgs = [(pos, s[1]) for pos, s in enumerate(seq) if s[0] == "i"]
    print(f"TITLE: {p.title.strip()}")
    print(f"IMAGES: {len(imgs)}")
    for i, (pos, item) in enumerate(imgs):
        prev = [t for k, t in seq[max(0, pos - 4):pos] if k == "t"]
        nxt = [t for k, t in seq[pos + 1:pos + 5] if k == "t"]
        print(f"[{i:02d}] {item['src']}")
        print(f"     prev: {' / '.join(prev)[-260:]}")
        print(f"     next: {' / '.join(nxt)[-260:]}")


if __name__ == "__main__":
    main()
