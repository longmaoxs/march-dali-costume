#!/usr/bin/env python3
"""Stage 2b: select the costume subset of the band.

A record enters the audit when the museum's own classification says it is worn
on the body:

  * OCM broad/narrow contains "Dräkt (290/291)" (dress) or
    "Kroppens prydnande och vård (300)" (body adornment), or
  * the Swedish sakord (headline) is one of the garment/ornament head terms
    below.

Everything else in the band (tools, baskets, ritual models, weapons,
instruments, textile samples, carrying yokes) stays out: it is not costume and
an ethnic re-reading of it is not what this round is for.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache")

COSTUME_TERMS = {
    "dräkt", "kostym", "kläder", "plagg", "sko", "skodon", "kvinnosko", "sandalsko",
    "sandal", "stövel", "strumpa", "benbinda", "byxor", "kjol", "kvinnokjol",
    "jacka", "kvinnojacka", "ytterplagg", "tröja", "skjorta", "väst", "livstycke",
    "kvinnorock", "rock", "kappa", "förkläde", "gördel", "bälte", "skärp", "sjal",
    "halsduk", "löskrage", "krage", "mössa", "flickmössa", "huva", "hatt",
    "huvudduk", "huvudprydnad", "hårprydnad", "hårband", "hårnät", "pannband",
    "slöja", "bröstlapp", "örhänge", "örlapp", "öronsmycke", "halssmycke",
    "halsband", "armband", "ring", "smycke", "tofs", "väska", "handväska",
}


def main():
    batch = json.load(open(os.path.join(CACHE, "batch.json")))
    audit = []
    for r in batch:
        F = r["fields"]
        ocm = " ".join(F.get("ocm_broad", []) + F.get("ocm_narrow", []))
        terms = set(t.strip().lower() for t in r["headline_sv"])
        by_ocm = ("Dräkt (29" in ocm) or ("Kroppens prydnande" in ocm)
        by_term = bool(terms & COSTUME_TERMS)
        if not (by_ocm or by_term):
            continue
        r2 = dict(r)
        r2["dress_reason"] = ("ocm" if by_ocm else "") + ("+term" if by_term else "")
        audit.append(r2)
    json.dump(audit, open(os.path.join(CACHE, "audit-set.json"), "w"),
              ensure_ascii=False, indent=1)
    print(len(batch), "->", len(audit))
    for r in audit:
        print(r["inv"], r["dress_reason"], ";".join(r["headline_sv"]))


if __name__ == "__main__":
    main()
