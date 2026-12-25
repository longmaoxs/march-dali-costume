#!/usr/bin/env python3
"""Dedup harvested candidates against the read-only library baseline.
EXACT  = sha256 present in baseline
DHASH0 = nearest old dHash distance == 0
NEAR   = distance <= 6
NEW    = distance > 6
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.join(HERE, "..", "atlas-collection-r15-age-ceremony")


def ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def main():
    base = json.load(open(os.path.join(BASE_DIR, "baseline.json")))
    bdh = json.load(open(os.path.join(BASE_DIR, "baseline-dhash.json")))
    shas = set(base["sha"])
    dhashes = list(bdh.keys())
    out = []
    for r in json.load(open(os.path.join(HERE, "harvest.json"))):
        if "sha256" not in r:
            continue
        d = dict(r)
        if r["sha256"] in shas:
            d.update(verdict="EXACT", dist=0, nearest=None)
        else:
            best, bf = 99, None
            for h in dhashes:
                x = ham(r["dhash"], h)
                if x < best:
                    best, bf = x, h
                    if best == 0:
                        break
            near = bdh[bf][0] if bf else None
            verdict = "DHASH0" if best == 0 else ("NEAR" if best <= 6 else "NEW")
            d.update(verdict=verdict, dist=best, nearest=near)
        out.append(d)
    json.dump(out, open(os.path.join(HERE, "dedup_raw.json"), "w"), ensure_ascii=False, indent=1)
    import collections
    print(collections.Counter(r["verdict"] for r in out))
    print("NEW list:", [r["cid"] for r in out if r["verdict"] == "NEW"][:40])


if __name__ == "__main__":
    main()
