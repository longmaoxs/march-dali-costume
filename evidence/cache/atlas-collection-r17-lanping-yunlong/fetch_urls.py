#!/usr/bin/env python3
"""Download explicit media URLs (from JS-rendered pages) into candidates/."""
import hashlib, io, json, os, sys, time, urllib.request
from PIL import Image
from harvest import dhash, UA

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = "https://m.sohu.com/a/219323737_185829/"


def main(fid_tag, urls):
    os.makedirs(os.path.join(HERE, "candidates"), exist_ok=True)
    rows = []
    for i, u in enumerate(urls, 1):
        cid = f"{fid_tag}-{i:03d}"
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                b = r.read()
            im = Image.open(io.BytesIO(b)); im.load()
        except Exception as e:
            rows.append({"cid": cid, "family": fid_tag.split('-')[0], "media": u, "error": str(e)[:70]})
            continue
        w, h = im.size
        if w < 420 or h < 240:
            rows.append({"cid": cid, "family": fid_tag.split('-')[0], "media": u, "error": f"small {w}x{h}"})
            continue
        ext = "." + (im.format or "jpg").lower().replace("jpeg", "jpg")
        fp = os.path.join(HERE, "candidates", cid + ext)
        open(fp, "wb").write(b)
        rows.append({"cid": cid, "family": fid_tag.split('-')[0], "page": PAGE, "media": u,
                     "file": os.path.relpath(fp, HERE), "sha256": hashlib.sha256(b).hexdigest(),
                     "dhash": dhash(im), "w": w, "h": h, "bytes": len(b)})
        time.sleep(0.2)
    print(f"{fid_tag}: {sum(1 for r in rows if 'sha256' in r)} ok / {len(rows)}")
    return rows


if __name__ == "__main__":
    rows = []
    for fam, urls in json.load(open(os.path.join(HERE, "urls.json"))).items():
        rows += main(fam, urls)
    json.dump(rows, open(os.path.join(HERE, "harvest_js.json"), "w"), ensure_ascii=False, indent=1)
