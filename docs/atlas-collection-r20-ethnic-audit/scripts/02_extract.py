#!/usr/bin/env python3
"""Stage 2: normalise the 134 cached records into one JSON, then decide which
belong to the "Yunnan costume" subset the audit works on.

Every field is copied verbatim from the museum record; nothing is inferred here.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache")
DETAIL = os.path.join(CACHE, "detail")

KEYS = {
    "Beskrivning": "description",
    "Sakord, engelska": "sakord_en",
    "Etnisk grupp / ursprung (text)": "ethnic",
    "Etnisk grupp / tidigare benämning": "ethnic_old",
    "Region / ursprung": "region",
    "Region / brukad": "region_used",
    "Land / ursprung": "country",
    "Material / tillverkning": "material",
    "Teknik / tillverkning": "technique",
    "Höjd": "height",
    "Bredd": "width",
    "Längd": "length",
    "Diameter": "diameter",
    "Tidpunkt / förvärv i fält": "field_year",
    "Tidpunkt / förvärv till museet": "museum_year",
    "Tidpunkt / användning, senast": "used_last",
    "Förvärvsomständigheter / i fält": "acq_circumstances",
    "Klassifikation, OCM (bred)": "ocm_broad",
    "Klassifikation, OCM (smal)": "ocm_narrow",
    "Sökord": "keywords",
    "Ursprungsdatabas": "db",
}


def fields(doc):
    out = {}
    for blk in ("mainElements", "elements"):
        for el in doc.get(blk, []):
            lab = el.get("label")
            vals = [v.get("text") for v in el.get("values", []) if v.get("text")]
            if not vals:
                continue
            key = KEYS.get(lab, lab)
            out.setdefault(key, [])
            for v in vals:
                if v not in out[key]:
                    out[key].append(v)
    return out


def images(doc):
    out = []
    for im in doc.get("images") or []:
        out.append({
            "name": im.get("name"),
            "width": im.get("width"),
            "height": im.get("height"),
            "bytes": im.get("size"),
            "href": im.get("href"),
            "license": im.get("licenseName"),
            "license_uri": im.get("licenseUri"),
            "copyright": im.get("copyright"),
            "photographer": im.get("photographerName"),
        })
    return out


def main():
    band = json.load(open(os.path.join(CACHE, "search-band.json")))
    recs = []
    for inv, meta in sorted(band.items(), key=lambda kv: int(kv[0].split(".")[-1])):
        mid = meta.get("masidn")
        if not mid:
            continue
        path = os.path.join(DETAIL, f"EM-{mid}.json")
        doc = json.load(open(path))
        F = fields(doc)
        hl = [v.get("text") for v in (doc.get("headline") or {}).get("values", [])]
        recs.append({
            "inv": inv,
            "masidn": mid,
            "headline_sv": hl,
            "fields": F,
            "images": images(doc),
            "kms": f"http://kulturarvsdata.se/SMVK-EM/objekt/{mid}",
            "page": f"https://samlingar.etnografiskamuseet.se/objects/{mid}",
        })
    with open(os.path.join(CACHE, "batch.json"), "w") as fh:
        json.dump(recs, fh, ensure_ascii=False, indent=1)

    # classify: costume = OCM 290/291 or Swedish sakord in the dress vocabulary
    DRESS = ("dräkt", "kläder", "mössa", "huva", "skjorta", "tröja", "kjol", "byxor",
             "förkläde", "bälte", "skärp", "sjal", "halsduk", "strumpor", "skor",
             "smycke", "halsband", "armband", "ring", "örhänge", "hårprydnad",
             "huvudbonad", "kappa", "väst", "livstycke", "band", "hårband", "tyg",
             "vävnad", "broderi", "väska", "pung", "påse", "docka")
    rows = []
    for r in recs:
        F = r["fields"]
        ocm = " ".join(F.get("ocm_broad", []) + F.get("ocm_narrow", []))
        text = " ".join(r["headline_sv"] + F.get("sakord_en", []) + [ocm]).lower()
        is_dress = ("dräkt (29" in ocm) or any(w in text for w in DRESS)
        yunnan = any("Yunnan" in x for x in F.get("region", []) + F.get("region_used", []))
        rows.append((r["inv"], r["headline_sv"], is_dress, yunnan, F.get("ethnic"), F.get("ethnic_old")))
    for x in rows:
        print(x)
    print("total", len(rows), "dress", sum(1 for x in rows if x[2]), "dress&yunnan",
          sum(1 for x in rows if x[2] and x[3]))


if __name__ == "__main__":
    main()
