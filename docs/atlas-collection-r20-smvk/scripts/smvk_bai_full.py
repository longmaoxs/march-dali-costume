#!/usr/bin/env python3
"""Stage 2b: completeness pass.

The list record only carries place/name/sakord, never the ethnic-group field, so
a Bai object catalogued with place "Kina" alone would slip past the stage-2
pre-filter. This pass therefore fetches the full record for *every* hit of the
term "Bai" on both hosts (the variant spellings returned nothing or only noise),
plus the Yunnan/Dali hits that stage 2 already covered.
"""
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache")
DETAIL = os.path.join(CACHE, "detail")
HOSTS = {
    "EM": "https://samlingar.etnografiskamuseet.se",
    "VKM": "https://samlingar.varldskulturmuseet.se",
}
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) research-fetch/1.0 (atlas-texts-r8)"


def fetch(tag, oid):
    fn = os.path.join(DETAIL, f"{tag}-{oid}.json")
    if os.path.exists(fn):
        return "cached"
    url = f"{HOSTS[tag]}/api/object/{oid}?language=sv"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA,
                                                       "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.loads(r.read().decode())
            json.dump(d, open(fn, "w"), ensure_ascii=False)
            time.sleep(0.05)
            return "ok"
        except Exception:  # noqa: BLE001
            if attempt == 2:
                return "fail"
            time.sleep(1.5 * (attempt + 1))
    return "fail"


def main():
    os.makedirs(DETAIL, exist_ok=True)
    todo = []
    for tag in HOSTS:
        data = json.load(open(os.path.join(CACHE, f"search-{tag}.json")))
        for oid in {r["objectId"] for r in data.get("Bai", [])}:
            if not os.path.exists(os.path.join(DETAIL, f"{tag}-{oid}.json")):
                todo.append((tag, oid))
    print("to fetch:", len(todo), flush=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(lambda t: fetch(*t), todo))
    print("cached:", res.count("cached"), "ok:", res.count("ok"), "fail:", res.count("fail"))


if __name__ == "__main__":
    sys.exit(main())
