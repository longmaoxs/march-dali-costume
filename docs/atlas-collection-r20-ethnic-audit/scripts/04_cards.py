#!/usr/bin/env python3
"""Stage 4: pull the handwritten catalogue cards (katalogkort) for the audited
numbers.

Every number in the batch has its own archival card; the cards carry what the
modern record dropped -- the collector's own place and group notes. Cards are
scanned at ~500x800 and licensed CC BY-NC-ND, so they are read here for
evidence only and are not redistributed.
"""
import json
import os
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache")
CARDS = os.path.join(CACHE, "kort")
HOST = "https://samlingar.etnografiskamuseet.se"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) research-fetch/1.0 (atlas-texts-r8)"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def find_card(inv):
    q = urllib.parse.urlencode({"search": inv, "discriminator": "", "requireImage": "false",
                                "page": 0, "pageSize": 30, "language": "sv"})
    d = get(f"{HOST}/api/objects?{q}")
    for r in d.get("records") or []:
        if r.get("register") == "Arkivdokument":
            doc = get(f"{HOST}/api/object/{r['objectId']}?language=sv")
            name = ""
            for blk in ("mainElements", "elements"):
                for el in doc.get(blk, []):
                    if el.get("label") == "Arkivdokument":
                        name = " ".join(v.get("text", "") for v in el.get("values", []))
            if "kort" in name:
                return r["objectId"], doc
    return None, None


def main():
    os.makedirs(CARDS, exist_ok=True)
    audit = json.load(open(os.path.join(CACHE, "audit-set.json")))
    out = {}
    for rec in audit:
        inv = rec["inv"]
        mid, doc = find_card(inv)
        row = {"inv": inv, "card_id": mid, "file": None, "license": None, "name": None}
        if mid:
            for im in doc.get("images") or []:
                if (im.get("width") or 0) >= 400:
                    path = os.path.join(CARDS, f"{inv}.jpg")
                    if not os.path.exists(path):
                        url = HOST + "/api/blob?href=" + urllib.parse.quote(im["href"], safe="")
                        req = urllib.request.Request(url, headers={"User-Agent": UA})
                        with urllib.request.urlopen(req, timeout=90) as r, open(path, "wb") as fh:
                            fh.write(r.read())
                    row.update({"file": os.path.basename(path), "name": im.get("name"),
                                "license": im.get("licenseName")})
                    break
        out[inv] = row
        print(inv, mid, row["file"], row["license"])
    json.dump(out, open(os.path.join(CACHE, "cards.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
