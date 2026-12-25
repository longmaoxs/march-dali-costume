#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重建 R16 去重基线（只读扫描，不写旧账）。

口径：把 v2b 固定索引、v3 归一账、r12/r13 各账、r14 空洞账、r15 年龄礼俗账，
以及各 worktree docs/**/*.csv 里出现的全部 64 位 SHA-256 与 16 位 dHash 并入。

输出：build/atlas-collection-r16-lake-jianchuan-gaps/baseline.json（build/ 被 git 忽略）
"""
import csv
import hashlib
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = os.path.dirname(REPO)  # march-dali-costume
OUT = os.path.join(REPO, "build", "atlas-collection-r16-lake-jianchuan-gaps")

WORKSPACES = [
    "atlas-index-r2",
    "atlas-evidence-index",
    "atlas-collection",
    "atlas-collection-r7",
    "atlas-archive-r8",
    "atlas-texts-r8",
    "atlas-overseas-r8",
    "atlas-form-pilot",
]

SHA_RE = re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{64}(?![0-9a-fA-F])")
DH_RE = re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{16}(?![0-9a-fA-F])")


def scan_csvs(base):
    out = []
    for ws in WORKSPACES:
        d = os.path.join(ROOT, ws)
        if not os.path.isdir(d):
            continue
        for dirpath, dirnames, filenames in os.walk(os.path.join(d, "docs")):
            dirnames[:] = [x for x in dirnames if not x.startswith(".")]
            for fn in filenames:
                if fn.lower().endswith(".csv"):
                    out.append(os.path.join(dirpath, fn))
    return sorted(out)


def main():
    files = scan_csvs(ROOT)
    sha, dhash = set(), set()
    per_file = {}
    for fp in files:
        try:
            with open(fp, "r", encoding="utf-8-sig", errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        s = set(x.lower() for x in SHA_RE.findall(text))
        d = set(x.lower() for x in DH_RE.findall(text))
        sha |= s
        dhash |= d
        per_file[os.path.relpath(fp, ROOT)] = [len(s), len(d)]

    # 追加 r14 的登记基线（dHash 集合更全，含短哈希）
    seed = os.path.join(ROOT, "atlas-collection-r7", "build",
                        "atlas-collection-r14-dali-ba-holes", "baseline.json")
    seeded = False
    if os.path.exists(seed):
        with open(seed, encoding="utf-8") as fh:
            b = json.load(fh)
        sha |= set(x.lower() for x in b.get("sha", []))
        dhash |= set(x.lower().zfill(16) for x in b.get("dhash", []))
        seeded = True

    os.makedirs(OUT, exist_ok=True)
    payload = {
        "sha": sorted(sha),
        "dhash": sorted(dhash),
        "files": len(files),
        "per_file": per_file,
        "seeded_from_r14": seeded,
    }
    dst = os.path.join(OUT, "baseline.json")
    with open(dst, "w", encoding="utf-8") as fh:
        json.dump(payload, fh)
    print("csv files scanned:", len(files))
    print("sha256 unique:", len(sha))
    print("dhash unique:", len(dhash))
    print("r14 seed merged:", seeded)
    print("written:", dst)


if __name__ == "__main__":
    main()
