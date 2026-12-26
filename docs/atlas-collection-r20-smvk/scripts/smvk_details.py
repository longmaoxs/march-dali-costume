#!/usr/bin/env python3
"""Stage 2: pull full records for every plausible candidate.

Candidates are taken from the stage-1 list responses and narrowed at list level
(cheap) before the expensive per-object fetch:

  A) list record already carries a Yunnan / Dali / Tali place or text value
  B) list headline names a garment / textile / ornament and the record text
     carries the word "Bai" (catches Bai objects whose place field stops at
     "Kina")

Everything else is dropped without a request. The decision on whether an object
is really Bai/Dali clothing is made later, in build_tables.py, from the full
record's "Etnisk grupp / ursprung" + "Beskrivning".
"""
import json
import os
import re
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
    "MM": "https://samlingar.medelhavsmuseet.se",
}
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) research-fetch/1.0 (atlas-texts-r8)"

GARMENT = re.compile(
    r"klänning|dräkt|skjorta|tröja|jacka|byxor|byxa|kjol|förkläde|bälte|gördel|"
    r"hatt|mössa|hårprydnad|huvudbonad|huvudkläde|sko|skor|sandal|strump|"
    r"tyg|textil|broderi|brodyr|smycke|halsband|armring|armband|ring|örhäng|"
    r"hårnål|väska|bärsele|bärdyna|vagga|filt|täcke|sjal|halsduk|vante|"
    r"handskar|skärp|rock|kappa|väst|kjortel|huva|slöja|pannband|band|"
    r"batik|väv|vävnad|silver|pärl|hår|krage|ärm|spets|"
    r"schal|tuch|gewebe|mütze|schuh|kostüm",
    re.I,
)
PLACE = re.compile(r"Yunnan|Dali|Tali|Eryuan|Min-chia|Minchia|民家", re.I)
BAIWORD = re.compile(r"\bBai\b|\bPai\b", re.I)


def blob(r):
    s = " ".join(v["text"] or "" for v in r["headline"]["values"])
    for c in r["categories"]:
        s += " | " + c["label"] + ": " + ", ".join(v["text"] or "" for v in c["values"])
    return s


def get(url, timeout=90):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def candidates(tag):
    path = os.path.join(CACHE, f"search-{tag}.json")
    data = json.load(open(path))
    seen = {}
    for term, recs in data.items():
        for r in recs:
            e = seen.setdefault(r["objectId"], {"rec": r, "terms": []})
            if term not in e["terms"]:
                e["terms"].append(term)
    out = []
    for oid, e in seen.items():
        b = blob(e["rec"])
        head = " ".join(v["text"] or "" for v in e["rec"]["headline"]["values"])
        keep = False
        if PLACE.search(b):
            keep = True
        elif BAIWORD.search(b) and GARMENT.search(head):
            keep = True
        if keep:
            out.append({"objectId": oid, "terms": e["terms"], "registerId": e["rec"].get("registerId")})
    return out


def fetch(tag, oid):
    fn = os.path.join(DETAIL, f"{tag}-{oid}.json")
    if os.path.exists(fn):
        return fn, True
    url = f"{HOSTS[tag]}/api/object/{oid}?language=sv"
    for attempt in range(3):
        try:
            d = get(url)
            json.dump(d, open(fn, "w"), ensure_ascii=False)
            time.sleep(0.05)
            return fn, False
        except Exception as e:  # noqa: BLE001
            if attempt == 2:
                return f"ERR {e!r}", False
            time.sleep(1.5 * (attempt + 1))


def main():
    os.makedirs(DETAIL, exist_ok=True)
    idx = []
    want = tuple(sys.argv[1:]) or ("EM", "VKM", "MM")
    for tag in want:
        if not os.path.exists(os.path.join(CACHE, f"search-{tag}.json")):
            continue
        cands = candidates(tag)
        print(f"{tag}: {len(cands)} candidates", flush=True)
        with ThreadPoolExecutor(max_workers=4) as ex:
            for (fn, _cached), c in zip(ex.map(lambda c: fetch(tag, c["objectId"]), cands), cands):
                idx.append({"host": tag, "objectId": c["objectId"], "terms": c["terms"],
                            "registerId": c["registerId"], "detail": os.path.basename(fn)})
        print(f"{tag}: done", flush=True)
    json.dump(idx, open(os.path.join(CACHE, "candidates-" + "-".join(want) + ".json"), "w"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    sys.exit(main())
