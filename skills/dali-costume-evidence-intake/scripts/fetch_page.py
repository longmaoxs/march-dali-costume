#!/usr/bin/env python3
"""抓网页先落盘，再抽正文：避免把整页 HTML 灌进上下文。

用法:
  python fetch_page.py --url <URL> --out page.html --text-out page.txt [--max-chars 4000] [--grep 关键词]
只打印前 max-chars 字或命中的行，全文在文件里。
"""
import argparse, re, sys, urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/126 Safari/537.36"

def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
        enc = r.headers.get_content_charset() or "utf-8"
    return raw, enc

def to_text(html):
    html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    html = re.sub(r"(?is)<br\s*/?>|</p>|</div>|</h[1-6]>", "\n", html)
    html = re.sub(r"(?s)<[^>]+>", " ", html)
    import html as h
    txt = h.unescape(html)
    txt = re.sub(r"[ \t\u3000]+", " ", txt)
    txt = re.sub(r"\n\s*\n+", "\n", txt)
    return txt.strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", default="page.html")
    ap.add_argument("--text-out", default="page.txt")
    ap.add_argument("--max-chars", type=int, default=600)
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--grep", default="")
    a = ap.parse_args()
    raw, enc = fetch(a.url)
    open(a.out, "wb").write(raw)
    txt = to_text(raw.decode(enc, errors="replace"))
    open(a.text_out, "w", encoding="utf-8").write(txt)
    print(f"# saved {len(raw)} bytes -> {a.out}; text {len(txt)} chars -> {a.text_out}")
    if a.quiet:
        return
    if a.grep:
        for line in txt.splitlines():
            if a.grep in line:
                print(line[:400])
    else:
        print(txt[:a.max_chars])

if __name__ == "__main__":
    main()
