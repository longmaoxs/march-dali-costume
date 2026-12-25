#!/usr/bin/env python3
"""Harvest images that are only reachable through the search-layer proxy copy.

Each entry in sources-proxy.json is one source page:

  {"family": "F08", "name": "...", "page_url": "...", "publisher": "...",
   "media": "...", "published": "...", "shoot": "...",
   "images": [{"url": "https://aka.doubaocdn.com/l/xxx", "caption": "…", "credit": "…"}, ...]}

The proxy file is a re-encoded copy served by the search layer, not the publisher's own file;
every harvested row records that fact in `note` and keeps the publisher page in `page_url`.
"""
import csv, hashlib, io, json, os, sys, time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36")


def fetch(url, referer=None, timeout=60):
    req = urllib.request.Request(url)
    req.add_header("User-Agent", UA)
    if referer:
        req.add_header("Referer", referer)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read(), r.headers.get("Content-Type", "")


def dhash64(data, size=8):
    from PIL import Image
    im = Image.open(io.BytesIO(data)).convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(im.getdata())
    bits = 0
    for row in range(size):
        for col in range(size):
            l = px[row * (size + 1) + col]
            r = px[row * (size + 1) + col + 1]
            bits = (bits << 1) | (1 if l > r else 0)
    return "%016x" % bits


def main(manifest):
    spec = json.load(open(os.path.join(HERE, manifest), encoding="utf-8"))
    fields = ["cand_id", "family_id", "page_url", "idx", "media_url", "page_title",
              "published_at", "alt", "preceding", "http", "width", "height", "bytes",
              "sha256", "sha_dhash", "local_path", "note"]
    for fam in spec:
        fid = fam["family"]
        os.makedirs(os.path.join(BUILD, "originals", fid), exist_ok=True)
        rows, n = [], 0
        for it in fam["images"]:
            n += 1
            cid = f"{fid}-c{n:02d}"
            try:
                st, data, ct = fetch(it["url"], referer=fam["page_url"])
            except Exception as exc:  # noqa: BLE001
                rows.append(dict(cand_id=cid, family_id=fid, page_url=fam["page_url"], idx=n,
                                 media_url=it["url"], page_title=fam.get("name", ""),
                                 published_at=fam.get("published", ""), alt=it.get("credit", ""),
                                 preceding=it.get("caption", ""), http=0, width=0, height=0,
                                 bytes=0, sha256="", sha_dhash="", local_path="",
                                 note=f"download_fail:{type(exc).__name__}"))
                print("FAIL", cid, it["url"], exc, file=sys.stderr)
                continue
            from PIL import Image
            try:
                im = Image.open(io.BytesIO(data))
                w, h = im.size
            except Exception:  # noqa: BLE001
                w = h = 0
            local = os.path.join(BUILD, "originals", fid, f"{cid}.jpg")
            with open(local, "wb") as fh:
                fh.write(data)
            rows.append(dict(cand_id=cid, family_id=fid, page_url=fam["page_url"], idx=n,
                             media_url=it["url"], page_title=fam.get("name", ""),
                             published_at=fam.get("published", ""), alt=it.get("credit", ""),
                             preceding=it.get("caption", ""), http=st, width=w, height=h,
                             bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                             sha_dhash=dhash64(data), local_path=os.path.relpath(local, HERE),
                             note="proxy_copy(aka.doubaocdn)"))
            time.sleep(0.2)
        out = os.path.join(BUILD, "candidates", f"{fid}.csv")
        with open(out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
        print(f"[{fid}] {len(rows)} -> {os.path.relpath(out, HERE)}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sources-proxy.json")
