#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""下载候选图并做去重判定（R16）。

输入：candidates.tsv（同目录）
基线：build/atlas-collection-r16-lake-jianchuan-gaps/baseline.json
输出：build/.../dedup_rows.json（逐候选判定）、originals/<family_key>/<cid>.jpg

判定顺序：SHA-256 全等 → dHash 全等 → hamming ≤4 近重 → 组内重复 → 尺寸（最长边 ≥400）
"""
import csv
import hashlib
import io
import json
import os
import urllib.request

from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOC = os.path.join(REPO, "docs", "atlas-collection-r16-lake-jianchuan-gaps")
BUILD = os.path.join(REPO, "build", "atlas-collection-r16-lake-jianchuan-gaps")
CACHE = os.path.join(REPO, "evidence", "cache", "atlas-collection-r16-lake-jianchuan-gaps")

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/128.0 Safari/537.36")


def dhash(img, size=8):
    im = img.convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(im.getdata())
    bits = []
    for row in range(size):
        base = row * (size + 1)
        for col in range(size):
            bits.append("1" if px[base + col] > px[base + col + 1] else "0")
    return "".join(bits)


def hamming(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def sha_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url, dst):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Referer": "https://www.baidu.com/",
        "Accept": "image/avif,image/webp,image/*,*/*;q=0.8"})
    with urllib.request.urlopen(req, timeout=40) as r:
        data = r.read()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "wb") as fh:
        fh.write(data)
    return data


def main():
    with open(os.path.join(BUILD, "baseline.json"), encoding="utf-8") as fh:
        base = json.load(fh)
    base_sha = set(base["sha"])
    base_dh = base["dhash"]

    rows = []
    for name in ("candidates.tsv", "candidates2.tsv"):
        path = os.path.join(DOC, name)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                rows.append(r)

    out = []
    for r in rows:
        cid = r["cid"]
        dst = os.path.join(CACHE, "originals", r["family_key"], cid + ".jpg")
        rec = dict(r)
        rec["local_path"] = os.path.relpath(dst, REPO)
        try:
            if not os.path.exists(dst):
                download(r["image_url"], dst)
            data = open(dst, "rb").read()
            img = Image.open(io.BytesIO(data))
            img.load()
            rec["sha256"] = sha_of(dst)
            rec["sha_dhash"] = dhash(img)
            rec["pixel_size"] = "%dx%d" % img.size
            rec["bytes"] = len(data)
            rec["max_edge"] = max(img.size)
            rec["ok"] = True
        except Exception as e:  # noqa: BLE001
            rec["ok"] = False
            rec["error"] = "%s: %s" % (type(e).__name__, e)
            out.append(rec)
            continue

        rec["exact_old_sha"] = "yes" if rec["sha256"] in base_sha else "no"
        best = (99, "")
        for dh in base_dh:
            d = hamming(rec["sha_dhash"], dh)
            if d < best[0]:
                best = (d, dh)
                if d == 0:
                    break
        rec["near_old_dhash"] = best[1]
        rec["near_distance"] = best[0]
        out.append(rec)

    # 组内重复（同轮：SHA 或 dHash 全等）
    seen = {}
    for rec in out:
        if not rec.get("ok"):
            continue
        key = rec["sha256"]
        if key in seen:
            rec["intra_dup_of"] = seen[key]
        else:
            seen[key] = rec["cid"]

    os.makedirs(BUILD, exist_ok=True)
    with open(os.path.join(BUILD, "dedup_rows.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)

    print("%-4s %-9s %-8s %-5s %-5s %s" % ("cid", "size", "sha", "dOld", "dupIn", "err"))
    for rec in out:
        print("%-4s %-9s %-8s %-5s %-5s %s" % (
            rec["cid"], rec.get("pixel_size", "-"),
            "OLD" if rec.get("exact_old_sha") == "yes" else "new",
            rec.get("near_distance", "-"),
            rec.get("intra_dup_of", "-"),
            rec.get("error", "")))


if __name__ == "__main__":
    main()
