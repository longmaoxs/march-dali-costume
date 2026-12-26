#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wikimedia Commons 开放许可候选：一次取回标题/像素/许可/作者/题注。

用法： python3 src/commons.py <out_prefix> <keyword> [<keyword> ...]
产出： /tmp/fbr20/commons/<prefix>.tsv + 缩略图（宽 360，仅判构图）
"""
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request

from PIL import Image

OUT = "/tmp/fbr20/commons"
API = "https://commons.wikimedia.org/w/api.php"


def api(params, tries=4):
    u = API + "?" + urllib.parse.urlencode(params)
    for _ in range(tries):
        try:
            r = urllib.request.Request(u, headers={"User-Agent": "atlas-form-pilot-research/1.0"})
            return json.load(urllib.request.urlopen(r, timeout=40))
        except Exception:
            time.sleep(2.5)
    return {}


def strip(s):
    import re
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s or "")).strip()


def main():
    prefix = sys.argv[1]
    kws = sys.argv[2:]
    os.makedirs(OUT, exist_ok=True)
    titles = []
    for kw in kws:
        res = api({"action": "query", "format": "json", "list": "search",
                   "srsearch": kw, "srnamespace": "6", "srlimit": "30"})
        for it in res.get("query", {}).get("search", []):
            t = it["title"]
            if t.lower().endswith((".pdf", ".ogv", ".webm", ".svg")) or "Category" in t:
                continue
            if t not in titles:
                titles.append(t)
    rows = []
    for i in range(0, len(titles), 10):
        chunk = titles[i:i + 10]
        res = api({"action": "query", "format": "json", "prop": "imageinfo",
                   "titles": "|".join(chunk), "iiprop": "url|size|extmetadata",
                   "iiurlwidth": "360"})
        for pid, page in res.get("query", {}).get("pages", {}).items():
            ii = (page.get("imageinfo") or [{}])[0]
            if not ii:
                continue
            md = ii.get("extmetadata") or {}
            lic = strip((md.get("LicenseShortName") or {}).get("value"))
            artist = strip((md.get("Artist") or {}).get("value"))
            desc = strip((md.get("ImageDescription") or {}).get("value"))[:160]
            credit = strip((md.get("Credit") or {}).get("value"))[:80]
            rows.append({
                "title": page["title"],
                "page": ii.get("descriptionurl", ""),
                "img": ii.get("url", ""),
                "thumb": ii.get("thumburl", ""),
                "w": ii.get("width", 0), "h": ii.get("height", 0),
                "license": lic, "artist": artist, "credit": credit, "desc": desc,
            })
    # 只留短边≥600 且许可非空
    keep = [r for r in rows if min(r["w"], r["h"]) >= 600]
    rows.sort(key=lambda r: -min(r["w"], r["h"]))
    with open(os.path.join(OUT, prefix + ".tsv"), "w") as fh:
        fh.write("idx\tpixels\tshort\tlicense\ttitle\tdesc\tpage\n")
        for n, r in enumerate(rows, 1):
            fh.write(f"{n}\t{r['w']}x{r['h']}\t{min(r['w'],r['h'])}\t{r['license']}\t{r['title']}\t{r['desc']}\t{r['page']}\n")
    # 缩略图
    for n, r in enumerate(rows, 1):
        if min(r["w"], r["h"]) < 600:
            continue
        try:
            req = urllib.request.Request(r.get("thumb") or r["img"], headers={"User-Agent": "atlas-research/1.0"})
            with urllib.request.urlopen(req, timeout=40) as rr:
                raw = rr.read()
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            im.thumbnail((360, 540))
            im.save(os.path.join(OUT, f"{prefix}-{n:03d}.jpg"), quality=82)
        except Exception as e:
            print("thumb_err", n, type(e).__name__)
    print(f"{prefix}: {len(rows)} rows, {len(keep)} >=600 short edge")
    for n, r in enumerate(rows, 1):
        if min(r["w"], r["h"]) >= 600:
            print(f"{n:03d}\t{r['w']}x{r['h']}\t{r['license']}\t{r['title']}\t{r['desc'][:70]}")


if __name__ == "__main__":
    main()
