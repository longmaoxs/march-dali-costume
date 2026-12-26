#!/usr/bin/env python3
"""Hash candidates, dedup vs old-ledger baseline and within batch."""
import csv, hashlib, io, json, os
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAND = os.path.join(BASE, "candidates")


def dhash_raw(raw):
    with Image.open(io.BytesIO(raw)) as im:
        im = im.convert("RGB").resize((9, 8), Image.LANCZOS)
        px = list(im.getdata())
    bits = 0
    for y in range(8):
        row = y * 9
        for x in range(8):
            left = sum(px[row + x]) / 3
            right = sum(px[row + x + 1]) / 3
            bits = (bits << 1) | (1 if left > right else 0)
    return "%016x" % bits, bits


def ham(a, b):
    return bin(a ^ b).count("1")


def load_baseline():
    sha = set(x for x in open(os.path.join(BASE, ".baseline-sha.txt")).read().split() if x)
    dh = [int(x, 16) for x in open(os.path.join(BASE, ".baseline-dhash.txt")).read().split() if x]
    urls = set(x for x in open(os.path.join(BASE, ".baseline-urls.txt")).read().split("\n") if x)
    return sha, dh, urls


def main():
    sha_b, dh_b, url_b = load_baseline()
    rows = []
    for fn in sorted(os.listdir(CAND)):
        if not fn.endswith(".jpg"):
            continue
        p = os.path.join(CAND, fn)
        raw = open(p, "rb").read()
        s = hashlib.sha256(raw).hexdigest()
        with Image.open(p) as im:
            w, h = im.size
        d, db = dhash_raw(raw)
        rows.append({"file": fn, "sha256": s, "dhash": d, "bits": db, "w": w, "h": h, "bytes": len(raw)})

    # baseline compare
    for r in rows:
        r["dup_sha_old"] = 1 if r["sha256"] in sha_b else 0
        best = 99
        best_i = -1
        for i, b in enumerate(dh_b):
            dist = ham(r["bits"], b)
            if dist < best:
                best = dist
                best_i = i
                if best == 0:
                    break
        r["dhash_min_old"] = best
        r["dhash_near_old"] = 1 if best <= 6 else 0

    # batch-internal
    for i, r in enumerate(rows):
        r["dup_sha_batch"] = 0
        r["dup_dhash_batch"] = 0
        for j in range(i):
            o = rows[j]
            if o["sha256"] == r["sha256"]:
                r["dup_sha_batch"] = 1
                r["dup_of"] = o["file"]
                break
            if ham(r["bits"], o["bits"]) <= 2:
                r["dup_dhash_batch"] = 1
                r["dup_of"] = o["file"]
                break

    with open(os.path.join(BASE, "hashes.csv"), "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=["file", "sha256", "dhash", "w", "h", "bytes",
                                           "dup_sha_old", "dhash_min_old", "dhash_near_old",
                                           "dup_sha_batch", "dup_dhash_batch", "dup_of"])
        wr.writeheader()
        for r in rows:
            wr.writerow({k: r.get(k, "") for k in wr.fieldnames})

    fresh = [r for r in rows if not r["dup_sha_old"] and not r["dhash_near_old"]
             and not r["dup_sha_batch"] and not r["dup_dhash_batch"]]
    print(json.dumps({
        "total": len(rows),
        "sha_old": sum(r["dup_sha_old"] for r in rows),
        "dhash_old": sum(r["dhash_near_old"] for r in rows),
        "sha_batch": sum(r["dup_sha_batch"] for r in rows),
        "dhash_batch": sum(r["dup_dhash_batch"] for r in rows),
        "fresh": len(fresh),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
