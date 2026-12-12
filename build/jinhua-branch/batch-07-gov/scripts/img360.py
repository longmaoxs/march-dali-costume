#!/usr/bin/env python3
"""360 image API discovery: image.so.com/j -> aggregated source pages.

Usage: python3 img360.py "<query>" [pages]
Prints TSV: link(source page)\ttitle\timg(preview url)
Saves raw JSON under pages/. Aggregates by source link.
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
      "AppleWebKit/537.36 Chrome/126 Safari/537.36")
ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "pages"


def query(q, sn):
    url = ("https://image.so.com/j?q=" + urllib.parse.quote(q)
           + f"&src=srp&correct={urllib.parse.quote(q)}&sn={sn}&pn=40")
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Referer": "https://image.so.com/"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def main():
    q = sys.argv[1]
    pages = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    tag = re.sub(r"[^\w一-鿿]+", "_", q)[:30]
    seen = {}
    total = 0
    for p in range(pages):
        try:
            data = query(q, p * 30)
        except Exception as e:  # noqa: BLE001
            print(f"# ERROR page {p}: {e}", file=sys.stderr)
            time.sleep(8)
            continue
        (PAGES / f"img360-{tag}-p{p}.json").write_text(
            json.dumps(data, ensure_ascii=False), encoding="utf-8")
        items = data.get("list", [])
        total += len(items)
        for it in items:
            link = it.get("link", "")
            if not link or link in seen:
                continue
            seen[link] = (it.get("title", ""), it.get("img", ""))
        time.sleep(0.4)
    print(f"# query={q} rows={total} source_pages={len(seen)}", file=sys.stderr)
    for link, (title, img) in seen.items():
        print(f"{link}\t{title}\t{img}")


if __name__ == "__main__":
    main()
