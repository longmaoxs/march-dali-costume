#!/usr/bin/env python3
"""Stage 3: download one usable image per audited object.

Rule (same 400 px floor as the earlier rounds, not relaxed): keep the widest
image whose width >= 400 px; record the licence fields verbatim. Images below
the floor are not downloaded and the object is audited from text only.
"""
import json
import os
import urllib.parse
from urllib.parse import quote
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache")
IMG = os.path.join(ROOT, "images")
HOST = "https://samlingar.etnografiskamuseet.se"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) research-fetch/1.0 (atlas-texts-r8)"
FLOOR = 400


def main():
    os.makedirs(IMG, exist_ok=True)
    audit = json.load(open(os.path.join(CACHE, "audit-set.json")))
    manifest = []
    for rec in audit:
        inv = rec["inv"]
        cands = [im for im in rec["images"] if (im.get("width") or 0) >= FLOOR]
        cands.sort(key=lambda im: (im.get("width") or 0), reverse=True)
        row = {"inv": inv, "masidn": rec["masidn"], "chosen": None,
               "n_images": len(rec["images"]), "n_over_floor": len(cands)}
        if not cands:
            manifest.append(row)
            continue
        im = cands[0]
        out = os.path.join(IMG, f"{inv}.jpg")
        if not os.path.exists(out):
            url = HOST + "/api/blob?href=" + quote(im["href"], safe="")
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as r, open(out, "wb") as fh:
                fh.write(r.read())
        row["chosen"] = {
            "file": os.path.basename(out),
            "name": im.get("name"),
            "width": im.get("width"),
            "height": im.get("height"),
            "license": im.get("license"),
            "license_uri": im.get("license_uri"),
            "copyright": im.get("copyright"),
            "photographer": im.get("photographer"),
            "url": HOST + "/api/blob?href=" + quote(im["href"], safe=""),
        }
        manifest.append(row)
        print(inv, im.get("width"), im.get("height"), im.get("license"))
    json.dump(manifest, open(os.path.join(CACHE, "image-manifest.json"), "w"),
              ensure_ascii=False, indent=1)
    print("downloaded", sum(1 for r in manifest if r["chosen"]), "/", len(manifest))


if __name__ == "__main__":
    main()
