#!/usr/bin/env python3
"""Stage 1: pull every SMVK-EM record whose Inventarienummer falls in the
Lessing 1933 batch 1935.50.3714-3847.

The public catalogue API is the same one used by the R20 SMVK round:
  GET /api/objects?search=<q>&discriminator=&requireImage=false&page=<n>&pageSize=200&language=sv
  GET /api/object/<masidn>?language=sv

Strategy: search each single inventory number in the band (search matches the
register number), keep only the record whose own Inventarienummer equals it,
then fetch and cache its detail document.

Output:
  cache/search-band.json     probe log: number -> hit count / chosen masidn
  cache/detail/EM-<id>.json  raw detail documents
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request

HOST = "https://samlingar.etnografiskamuseet.se"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache")
DETAIL = os.path.join(CACHE, "detail")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) research-fetch/1.0 (atlas-texts-r8)"

BAND = (3714, 3847)


def get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def search(term, page=0, page_size=50):
    q = urllib.parse.urlencode({
        "search": term, "discriminator": "", "requireImage": "false",
        "page": page, "pageSize": page_size, "language": "sv",
    })
    return get(f"{HOST}/api/objects?{q}")


def inv_of(doc):
    for blk in ("mainElements", "elements"):
        for el in doc.get(blk, []):
            if el.get("label") == "Inventarienummer":
                for v in el.get("values", []):
                    if v.get("text"):
                        return v["text"].strip()
    return ""


def fetch_detail(masidn):
    path = os.path.join(DETAIL, f"EM-{masidn}.json")
    if os.path.exists(path) and os.path.getsize(path) > 500:
        return json.load(open(path))
    doc = get(f"{HOST}/api/object/{masidn}?language=sv")
    with open(path, "w") as fh:
        json.dump(doc, fh, ensure_ascii=False)
    return doc


def main():
    os.makedirs(DETAIL, exist_ok=True)
    probe = {}
    for n in range(BAND[0], BAND[1] + 1):
        inv = f"1935.50.{n}"
        try:
            res = search(inv)
        except Exception as e:  # noqa: BLE001
            probe[inv] = {"error": repr(e)}
            print(f"{inv} ERROR {e!r}")
            continue
        recs = res.get("records") or []
        chosen = None
        for r in recs:
            try:
                doc = fetch_detail(r["objectId"])
            except Exception as e:  # noqa: BLE001
                continue
            if inv_of(doc) == inv:
                chosen = r["objectId"]
                break
        probe[inv] = {"hits": res.get("info", {}).get("totalHits"), "masidn": chosen}
        print(f"{inv} hits={res.get('info', {}).get('totalHits')} -> {chosen}")
        time.sleep(0.12)
    json.dump(probe, open(os.path.join(CACHE, "search-band.json"), "w"),
              ensure_ascii=False, indent=1)
    got = sum(1 for v in probe.values() if v.get("masidn"))
    print(f"matched {got}/{BAND[1] - BAND[0] + 1}")


if __name__ == "__main__":
    main()
