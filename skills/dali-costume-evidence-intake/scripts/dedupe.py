#!/usr/bin/env python3
"""sha256 + dhash 双重去重。

用法: python dedupe.py <图片目录> --report dups.csv [--apply]
"""
import argparse, csv, hashlib, os, sys

try:
    from PIL import Image
except ImportError:
    sys.exit("需要 Pillow: pip install pillow")

EXTS = {".jpg", ".jpeg", ".png", ".webp"}

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def dhash(path, size=8):
    with Image.open(path) as im:
        im = im.convert("L").resize((size + 1, size), Image.LANCZOS)
        px = list(im.tobytes())
    bits = 0
    for row in range(size):
        for col in range(size):
            left = px[row * (size + 1) + col]
            right = px[row * (size + 1) + col + 1]
            bits = (bits << 1) | (1 if left > right else 0)
    return f"{bits:016x}"

def ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--report", default="dups.csv")
    ap.add_argument("--threshold", type=int, default=6)
    ap.add_argument("--apply", action="store_true", help="把重复项移到 _dups/")
    a = ap.parse_args()

    files = []
    for root, _, names in os.walk(a.folder):
        for n in names:
            if os.path.splitext(n)[1].lower() in EXTS:
                files.append(os.path.join(root, n))
    files.sort()
    print(f"{len(files)} images")

    by_sha, hashes, dups = {}, [], []
    for p in files:
        s = sha256(p)
        if s in by_sha:
            dups.append((p, by_sha[s], "sha256", 0)); continue
        by_sha[s] = p
        d = dhash(p)
        for q, od in hashes:
            dist = ham(d, od)
            if dist <= a.threshold:
                dups.append((p, q, "dhash", dist)); break
        else:
            hashes.append((p, d))

    with open(a.report, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["file", "duplicate_of", "method", "distance"])
        w.writerows(dups)
    print(f"{len(dups)} duplicates -> {a.report}")

    if a.apply:
        out = os.path.join(a.folder, "_dups"); os.makedirs(out, exist_ok=True)
        for p, _, _, _ in dups:
            os.rename(p, os.path.join(out, os.path.basename(p)))
        print(f"moved to {out}")

if __name__ == "__main__":
    main()
