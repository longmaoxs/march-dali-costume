#!/usr/bin/env python3
"""360/Bing web search helper: fetch SERP, extract title+real URL pairs.

Usage: python3 serp.py "<query>" [360|bing] [pages]
Saves raw SERP html under pages/ and prints TSV: title<TAB>real_url.
Redirect links are resolved without downloading target bodies.
"""
import re
import sys
import time
import urllib.parse
import urllib.request
from html import unescape
from pathlib import Path

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
      "AppleWebKit/537.36 Chrome/126 Safari/537.36")
ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "pages"


def http_get(url, timeout=20):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), r.geturl(), r.status


def resolve(url):
    """Follow redirect links to the final URL, HEAD-ish via GET but body discarded."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        opener = urllib.request.build_opener(urllib.request.HTTPRedirectHandler)
        with opener.open(req, timeout=15) as r:
            return r.geturl()
    except Exception:
        return url


def search_360(query, page):
    q = urllib.parse.quote(query)
    sn = page * 10
    url = f"https://www.so.com/s?q={q}&pn={sn+1}"
    raw, _, _ = http_get(url)
    html_text = raw.decode("utf-8", "replace")
    tag = re.sub(r"[^\w一-鿿]+", "_", query)[:30]
    (PAGES / f"serp-360-{tag}-p{page}.html").write_text(html_text, encoding="utf-8")
    out = []
    for b in re.findall(r'<li class="res-list[^"]*"(.*?)</li>', html_text, re.S):
        m = re.search(r'<h3[^>]*>\s*<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', b, re.S)
        if not m:
            continue
        title = unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        link = m.group(1)
        data_urls = re.findall(r'data-[a-z]+="(https?[^"]+)"', b)
        real = [u for u in data_urls
                if "so.com" not in u and "qhimg.com" not in u
                and "360kan" not in u and "douyin" not in u]
        if real:
            link = real[0]
        elif "so.com/link" in link:
            cite = re.search(r'<cite[^>]*>(.*?)</cite>', b, re.S)
            link = "UNRESOLVED:" + (unescape(re.sub(r"<[^>]+>", "", cite.group(1))).strip()
                                    if cite else "so.com-link")
        cite = re.search(r'<cite[^>]*>(.*?)</cite>', b, re.S)
        cite_url = unescape(re.sub(r"<[^>]+>", "", cite.group(1))).strip() if cite else ""
        out.append((title, link, cite_url))
    return out


def search_bing(query, page):
    q = urllib.parse.quote(query)
    first = page * 10 + 1
    url = f"https://cn.bing.com/search?q={q}&first={first}"
    raw, _, _ = http_get(url)
    html_text = raw.decode("utf-8", "replace")
    tag = re.sub(r"[^\w一-鿿]+", "_", query)[:30]
    (PAGES / f"serp-bing-{tag}-p{page}.html").write_text(html_text, encoding="utf-8")
    out = []
    chunks = re.split(r'<li class="b_algo"', html_text)[1:]
    for b in chunks:
        m = re.search(r'<h2[^>]*>\s*<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', b, re.S)
        if not m:
            continue
        title = unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        cite = re.search(r'<cite[^>]*>(.*?)</cite>', b, re.S)
        cite_url = unescape(re.sub(r"<[^>]+>", "", cite.group(1))).strip() if cite else ""
        out.append((title, m.group(1), cite_url))
    return out


def main():
    query = sys.argv[1]
    engine = sys.argv[2] if len(sys.argv) > 2 else "360"
    pages = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    fn = search_360 if engine == "360" else search_bing
    for p in range(pages):
        for title, url, cite in fn(query, p):
            print(f"{title}\t{url}\t{cite}")
        time.sleep(0.5)


if __name__ == "__main__":
    main()
