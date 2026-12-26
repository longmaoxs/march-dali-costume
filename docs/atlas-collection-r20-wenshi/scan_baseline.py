#!/usr/bin/env python3
"""R20W 基线扫描：对全仓已有图片建 sha256 / dHash / url 索引，供净新判定。
只读，不改仓内任何文件。输出 baseline.json（与脚本同目录）。"""
import hashlib, json, os, sys
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SKIP = {".git", "build", "node_modules"}


def dhash(img, size=8):
    img = img.convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(img.getdata())
    bits = 0
    for r in range(size):
        for c in range(size):
            left = px[r * (size + 1) + c]
            right = px[r * (size + 1) + c + 1]
            bits = (bits << 1) | (1 if left < right else 0)
    return bits


def main():
    rec = {"sha256": {}, "dhash": [], "count": 0, "files": []}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        if "/docs/atlas-collection-r20-wenshi" in dirpath:
            continue
        for fn in filenames:
            if not fn.lower().endswith((".jpg", ".jpeg", ".png")):
                continue
            p = os.path.join(dirpath, fn)
            try:
                with open(p, "rb") as f:
                    h = hashlib.sha256(f.read()).hexdigest()
                with Image.open(p) as im:
                    d = dhash(im)
            except Exception:
                continue
            rec["sha256"][h] = os.path.relpath(p, ROOT)
            rec["dhash"].append([d, os.path.relpath(p, ROOT)])
            rec["count"] += 1
            rec["files"].append(os.path.relpath(p, ROOT))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "baseline.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False)
    print("baseline images:", rec["count"], "->", out)


if __name__ == "__main__":
    main()
