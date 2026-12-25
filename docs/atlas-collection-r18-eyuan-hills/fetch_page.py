#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抓公开页面的图片清单（不登录、不绕墙）：标题、img src、上下文文字。

用法: python3 fetch_page.py <url> [--save-dir DIR]
输出: 打印 JSON（title, images[{src, alt, near_text}]）
"""
import json
import re
import sys
import urllib.request
from html.parser import HTMLParser

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self.in_title = False
        self.imgs = []
        self.text_buf = []
        self.cur_alt = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self.in_title = True
        if tag == "img":
            src = a.get("src") or a.get("data-src") or a.get("data-original") or a.get("data-lazy-src") or ""
            if src:
                self.imgs.append({"src": src, "alt": a.get("alt", ""), "near": " ".join(self.text_buf[-40:])[-300:]})

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        d = data.strip()
        if not d:
            return
        if self.in_title:
            self.title += d
        self.text_buf.append(d)
        if len(self.text_buf) > 500:
            self.text_buf = self.text_buf[-200:]


def main():
    url = sys.argv[1]
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": url})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
    enc = "utf-8"
    m = re.search(rb'charset=["\']?([\w-]+)', raw[:3000], re.I)
    if m:
        enc = m.group(1).decode("ascii", "ignore")
    html = raw.decode(enc, "ignore")
    p = P()
    p.feed(html)
    out = {"url": url, "title": p.title.strip(), "images": p.imgs}
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
