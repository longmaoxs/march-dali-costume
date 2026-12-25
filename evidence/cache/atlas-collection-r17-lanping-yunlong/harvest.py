#!/usr/bin/env python3
"""Fetch public article pages, list <img> candidates, download large ones.
No login, no referer spoofing, no proxy. One request per page, low rate.
"""
import hashlib, io, json, os, re, sys, time, urllib.parse, urllib.request
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CAND = os.path.join(HERE, "candidates")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

SKIP_PAT = re.compile(r"(logo|icon|qrcode|qr_|wx_|share|avatar|banner_top|sprite|blank|loading|erweima)", re.I)


def get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), r.status


def extract_imgs(html, base):
    out = []
    for m in re.finditer(r'<img[^>]+(?:data-original|data-src|data-mce-src|src)="([^"]+)"', html):
        u = m.group(1).strip()
        if u.startswith("data:") or SKIP_PAT.search(u):
            continue
        out.append(urllib.parse.urljoin(base, u))
    # de-dup keep order
    seen, ded = set(), []
    for u in out:
        if u not in seen:
            seen.add(u)
            ded.append(u)
    return ded


def dhash(img, size=8):
    img = img.convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(img.getdata())
    w = size + 1
    bits = 0
    for row in range(size):
        for col in range(size):
            bits = (bits << 1) | (1 if px[row * w + col] > px[row * w + col + 1] else 0)
    return f"{bits:016x}"


def main(pages):
    os.makedirs(CAND, exist_ok=True)
    log = []
    for fid, page_url, tag in pages:
        try:
            html_b, status = get(page_url)
        except Exception as e:
            log.append({"family": fid, "page": page_url, "error": f"page:{e}"})
            continue
        html = html_b.decode("utf-8", "ignore")
        imgs = extract_imgs(html, page_url)
        if not imgs:
            log.append({"family": fid, "page": page_url, "status": status, "imgs": 0})
            continue
        for i, u in enumerate(imgs, 1):
            cid = f"{fid}-{i:03d}"
            try:
                b, st = get(u, timeout=25)
            except Exception as e:
                log.append({"cid": cid, "family": fid, "media": u, "error": str(e)[:80]})
                continue
            try:
                im = Image.open(io.BytesIO(b))
                im.load()
            except Exception as e:
                log.append({"cid": cid, "family": fid, "media": u, "error": "notimg:" + str(e)[:60]})
                continue
            w, h = im.size
            if w < 420 or h < 240:
                log.append({"cid": cid, "family": fid, "media": u, "error": f"small {w}x{h}"})
                continue
            ext = "." + (im.format or "jpg").lower().replace("jpeg", "jpg")
            fp = os.path.join(CAND, cid + ext)
            with open(fp, "wb") as f:
                f.write(b)
            sha = hashlib.sha256(b).hexdigest()
            log.append({"cid": cid, "family": fid, "page": page_url, "media": u,
                        "file": os.path.relpath(fp, HERE), "sha256": sha,
                        "dhash": dhash(im), "w": w, "h": h, "bytes": len(b), "tag": tag})
            time.sleep(0.3)
        time.sleep(1.0)
    with open(os.path.join(HERE, "harvest.json"), "w") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
    ok = sum(1 for r in log if "sha256" in r)
    print(f"pages={len(pages)} entries={len(log)} downloaded={ok}")


if __name__ == "__main__":
    P = json.load(open(os.path.join(HERE, "pages.json")))
    main([(p["fid"], p["url"], p["tag"]) for p in P])
