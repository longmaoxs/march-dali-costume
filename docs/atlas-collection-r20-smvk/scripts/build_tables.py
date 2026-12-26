#!/usr/bin/env python3
"""Stage 4: turn the cached SMVK records into objects.csv and the availability tables.

Inclusion rule, exactly as the R20 brief words it: a record counts when its own
catalogue text names one of the search words (Bai / Pai / Min-chia / 民家) or
places the object in Yunnan, AND the object itself is a garment, textile,
ornament, hat, shoe or back-carrier. Everything else (manuscripts, mirrors,
bridles, books, photographs) is dropped.

Ethnic attribution is copied, never inferred: `ethnic_group` is the museum's own
"Etnisk grupp / ursprung" value or empty, and `bai_relation` says whether the
Bai link is stated by the record itself or simply absent.
"""
import csv
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DETAIL = os.path.join(ROOT, "cache", "detail")
PRIOR = os.path.join(os.path.dirname(ROOT), "atlas-collection-r20-textile-objects", "objects.csv")

HOSTS = {
    "EM": ("https://samlingar.etnografiskamuseet.se", "Etnografiska museet, Stockholm (SMVK-EM)"),
    "VKM": ("https://samlingar.varldskulturmuseet.se", "Världskulturmuseet, Göteborg (SMVK-VKM)"),
    "MM": ("https://samlingar.medelhavsmuseet.se", "Medelhavsmuseet, Stockholm (SMVK-MM)"),
}

GARMENT = re.compile(
    r"klädnad|klänning|dräkt|skjorta|blus|tröja|jacka|byxa|kjol|förkläde|bälte|gördel|"
    r"mössa|hatt|huvudbonad|huvudkläde|pannband|hårprydnad|löskrage|krage|"
    r"sko|skor|sandal|strump|vante|handske|sjal|schal|halsduk|"
    r"väska|pung|börs|bärsele|bärdyna|vagga|filt|täcke|tyg|textil|"
    r"broderi|brodyr|smycke|halsband|armring|armband|örhäng|hårnål|ring|"
    r"batik|snodd|fläta",
    re.I,
)
# sakord for objects that are plainly not dress: excluded before grading
DENY = re.compile(
    r"bridle|betsel|knife|kniv|harpun|släde|skopa|torkställ|symaskin|hammare|yxa|"
    r"spjut|båge\b|pil\b|bärok|bäranordning|ryssja|korg|basket|fisknät",
    re.I,
)
NONGARMENT = re.compile(
    r"manuskript|manuskri|bok\b|böcker|spegel|betsel|mynt|dokument|brev|foto|"
    r"karta|skrift|piktogram|handskriven|album",
    re.I,
)
BAI = re.compile(r"\bBai\b|Baifolket|\bPai\b|Min-chia|Minchia|Minjia|民家|白族")

TYPE_MAP = [
    (r"förkläde", "围腰/围裙"), (r"mössa|hatt|huvudbonad|pannband|huvudkläde|hårprydnad|hårnät|huvudduk", "头饰/帽"),
    (r"skor|sko\b|sandal|strump", "鞋袜"), (r"bälte|gördel|skärp", "腰带"),
    (r"väska|pung|börs|task", "包袋"), (r"bärsele|bärdyna|vagga", "背被/背带"),
    (r"halsband|smycke|armring|armband|örhäng|ring|silver", "首饰"),
    (r"löskrage|krage", "领饰"), (r"kjol", "裙"), (r"byxa", "裤"),
    (r"klädnad|klänning|dräkt|skjorta|blus|tröja|jacka|väst|rock|kappa", "衣"),
    (r"batik|tyg|textil|vävnad|filt|täcke|broderi|band", "织物"),
]


def load(rec):
    el = {}
    for key in ("mainElements", "elements"):
        for e in rec.get(key) or []:
            lab = (e.get("label") or "").strip()
            vals = [v.get("text") for v in e.get("values") or [] if v.get("text")]
            if vals:
                el.setdefault(lab, []).extend(vals)
    head = " ".join(v.get("text") or "" for e in rec.get("mainElements") or []
                    for v in e.get("values") or [])
    return el, head


def one(el, *labels):
    for l in labels:
        if el.get(l):
            return el[l][0] if len(el[l]) == 1 else " | ".join(el[l])
    return ""


def objtype(text):
    for pat, name in TYPE_MAP:
        if re.search(pat, text, re.I):
            return name
    return "其他"


def dims(el):
    parts = []
    for k in ("Höjd", "Bredd", "Längd", "Diameter", "Djup", "Tjocklek"):
        if el.get(k):
            parts.append(f"{k} {el[k][0]}")
    return "; ".join(parts)


def grade(inv, desc, eth, img, lic):
    if not inv:
        return "C"
    if BAI.search(" ".join([desc, eth])) and img:
        return "A"
    if desc and (img or lic):
        return "B"
    return "C"


def main():
    rows = []
    for fn in sorted(os.listdir(DETAIL)):
        if not fn.endswith(".json"):
            continue
        tag, oid = fn[:-5].split("-", 1)
        rec = json.load(open(os.path.join(DETAIL, fn)))
        el, head = load(rec)
        desc = one(el, "Beskrivning")
        eth = one(el, "Etnisk grupp / ursprung")
        region = one(el, "Region / ursprung", "Region / brukad")
        land = one(el, "Land / ursprung")
        inv = one(el, "Inventarienummer")
        blob = " ".join([head, desc, eth, region, " ".join(el.get("Sakord, engelska", []))])
        place_ok = bool(re.search(r"\bYunnan\b", region + " " + desc + " " + head, re.I))
        bai_ok = bool(BAI.search(desc + " " + eth))
        if rec.get("type") != "Föremål" or not inv:
            continue
        if not (place_ok or bai_ok):
            continue
        if DENY.search(one(el, "Sakord, engelska") + " " + head):
            continue
        if not GARMENT.search(blob) or (NONGARMENT.search(head) and not GARMENT.search(desc)):
            continue
        imgs = rec.get("images") or []
        img0 = imgs[0] if imgs else {}
        thumb = ""
        for d in img0.get("downloads") or []:
            if d.get("label") == "Tumnagelbild":
                thumb = HOSTS[tag][0] + d.get("href", "")
                break
        if not thumb and img0.get("href"):
            thumb = HOSTS[tag][0] + img0["href"]
        lic = img0.get("licenseName") or ""
        lic_uri = img0.get("licenseUri") or ""
        rows.append({
            "institution_code": tag,
            "institution": HOSTS[tag][1],
            "masidn": oid,
            "collection_no": inv,
            "object_name_orig": one(el, "Sakord, engelska") or head.split(" ", 1)[-1][:80],
            "object_type": next((t for t in (objtype(rec.get("attribution") or ""),
                                             objtype(one(el, "Sakord, engelska")),
                                             objtype(head), objtype(blob)) if t != "其他"), "其他"),
            "attribution": rec.get("attribution") or "",
            "caption_original": desc,
            "ethnic_group": eth,
            "region": region,
            "country": land,
            "material": one(el, "Material / tillverkning"),
            "technique": one(el, "Teknik / tillverkning"),
            "dimensions": dims(el),
            "acquired_year": one(el, "Tidpunkt / förvärv till museet"),
            "field_year": one(el, "Tidpunkt / förvärv i fält"),
            "collector": one(el, "Förvärvsomständigheter / i fält", "Namn"),
            "license": lic or "unknown",
            "license_uri": lic_uri,
            "copyright": img0.get("copyright") or "",
            "photographer": img0.get("photographerName") or "",
            "thumb_url": thumb,
            "page_url": f"{HOSTS[tag][0]}/object/{oid}",
            "kms_uri": next((a.get("uri") for a in rec.get("alternateLinks") or []
                             if a.get("type") == "permalink"), ""),
            "bai_relation": ("direct" if BAI.search(" ".join([eth, desc])) else
                             ("other:" + eth if eth else "unknown")),
            "evidence_grade": grade(inv, desc, eth, bool(thumb), lic),
            "note": "",
        })
    rows.sort(key=lambda r: (r["institution_code"], r["collection_no"]))
    prior_nos = set()
    if os.path.exists(PRIOR):
        for p in csv.DictReader(open(PRIOR, encoding="utf-8")):
            prior_nos.add((p["institution"][:30], p["collection_no"]))
    out = os.path.join(ROOT, "objects-raw.json")
    json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
    print("kept:", len(rows))
    for r in rows:
        print(f'{r["collection_no"]:14s} {r["institution_code"]:4s} {r["ethnic_group"]:8s} '
              f'{r["object_type"]:8s} {r["evidence_grade"]} {r["object_name_orig"][:40]!r}')


if __name__ == "__main__":
    main()
