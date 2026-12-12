#!/usr/bin/env python3
"""Jianchuan gov site-search client (POST /search5/search/s).

Usage: python3 gov_search.py "<kw>" [<kw2> ...]
Paginates each keyword, dedupes by URL, writes raw JSON pages under pages/,
appends TSV rows: keyword<TAB>pubDate<TAB>title<TAB>url<TAB>column<TAB>image
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from html import unescape
from pathlib import Path

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
      "AppleWebKit/537.36 Chrome/126 Safari/537.36")
SITE = "5329310057"
API = "https://www.jianchuan.gov.cn/search5/search/s"
ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "pages"


def clean(s):
    return unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def search(kw, page_num, page_size=20):
    data = {
        "siteCode": SITE,
        "searchWord": kw,
        "column": "",
        "wordPlace": "0",
        "orderBy": "1",
        "pageSize": str(page_size),
        "pageNum": str(page_num),
        "checkHandle": "1",
        "conditionsPattern": "1",
    }
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(API, data=body, headers={
        "User-Agent": UA,
        "Referer": "https://www.jianchuan.gov.cn/search5/html/searchResult.html",
        "Content-Type": "application/x-www-form-urlencoded",
    })
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def main():
    seen = {}
    for kw in sys.argv[1:]:
        page_num = 0
        total = None
        tag = re.sub(r"[^\w一-鿿]+", "_", kw)[:20]
        while True:
            try:
                d = search(kw, page_num)
            except Exception as e:  # noqa: BLE001
                print(f"# ERROR {kw} p{page_num}: {e}", file=sys.stderr)
                time.sleep(10)
                break
            (PAGES / f"govsearch-{tag}-p{page_num}.json").write_text(
                json.dumps(d, ensure_ascii=False), encoding="utf-8")
            sra = d.get("searchResultAll") or {}
            items = sra.get("searchTotal") or sra.get("searchResult") or []
            if total is None:
                total = d.get("totalSearch") or sra.get("total") or 0
                print(f"# {kw}: total={total}", file=sys.stderr)
            for it in items:
                url = it.get("url", "").replace("http://", "https://")
                if not url or url in seen:
                    continue
                seen[url] = True
                col = "/".join(x for x in (it.get("second_column"),
                                            it.get("third_column"),
                                            it.get("fourth_column")) if x)
                image = it.get("image", "")
                if isinstance(image, list):
                    image = "|".join(str(x) for x in image)
                print("\t".join([
                    kw,
                    it.get("pubDate", "")[:16],
                    clean(it.get("title")),
                    url,
                    col,
                    str(image or ""),
                ]))
            if (page_num + 1) * 20 >= int(total or 0) or not items:
                break
            page_num += 1
            time.sleep(0.5)
            if page_num >= 10:
                break
            time.sleep(0.2)
    print(f"# unique urls: {len(seen)}", file=sys.stderr)


if __name__ == "__main__":
    main()
