#!/usr/bin/env python3
"""Stage 1: paginate the SMVK public collection API with the R20 term list.

Sites (Statens museer for varldskultur, one Next.js catalogue per museum):
  EM  = Etnografiska museet, Stockholm      -> samlingar.etnografiskamuseet.se
  VKM = Varldskulturmuseet, Gothenburg      -> samlingar.varldskulturmuseet.se
  MM  = Medelhavsmuseet, Stockholm          -> samlingar.medelhavsmuseet.se

Documented endpoint used by the public search page itself:
  GET /api/objects?search=<q>&discriminator=&requireImage=false&page=<n>&pageSize=200&language=sv
  GET /api/object/<masidn>?language=sv

Output: cache/search-<host>.json  (raw list responses, one per term/page)
"""
import json
import os
import time
import urllib.parse
import urllib.request

HOSTS = {
    "EM": "https://samlingar.etnografiskamuseet.se",
    "VKM": "https://samlingar.varldskulturmuseet.se",
    "MM": "https://samlingar.medelhavsmuseet.se",
}

# Term list fixed by the R20 brief (+ two obvious orthographic variants of Min-chia)
TERMS = [
    "Bai", "Pai", "Min-chia", "Minchia", "Minjia", "民家", "Tali", "Dali", "Yunnan",
    "Baifolket",
]

CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) research-fetch/1.0 (atlas-texts-r8)"


def get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def list_page(host, term, page, page_size=200):
    q = urllib.parse.urlencode({
        "search": term,
        "discriminator": "",
        "requireImage": "false",
        "page": page,
        "pageSize": page_size,
        "language": "sv",
    })
    return get(f"{host}/api/objects?{q}")


def main():
    os.makedirs(CACHE, exist_ok=True)
    log = {}
    for tag, host in HOSTS.items():
        for term in TERMS:
            key = f"{tag}|{term}"
            try:
                first = list_page(host, term, 0)
            except Exception as e:  # noqa: BLE001
                log[key] = {"error": repr(e)}
                print(f"{key:24s} ERROR {e!r}")
                continue
            pages = first["info"]["pages"] or 0
            recs = list(first.get("records") or [])
            for p in range(1, pages):
                try:
                    recs += list_page(host, term, p).get("records") or []
                except Exception as e:  # noqa: BLE001
                    log[key] = {"error": f"page {p}: {e!r}"}
                    break
                time.sleep(0.15)
            log[key] = {"host": host, "totalHits": first["info"]["totalHits"],
                        "fetched": len(recs)}
            out = os.path.join(CACHE, f"search-{tag}.json")
            store = json.load(open(out)) if os.path.exists(out) else {}
            store[term] = recs
            json.dump(store, open(out, "w"), ensure_ascii=False)
            print(f"{key:24s} hits={first['info']['totalHits']:5d} fetched={len(recs):5d}")
            time.sleep(0.3)
    json.dump(log, open(os.path.join(CACHE, "search-log.json"), "w"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
