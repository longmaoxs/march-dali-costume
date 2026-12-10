#!/usr/bin/env python3
"""分配下一个证据编号（按类型前缀，扫描已有记录避免重号）。

用法: python next_id.py <证据目录> --type photo --count 3
"""
import argparse, os, re, sys

PREFIX = {"photo": "E-P", "object": "E-M", "literature": "E-L", "oral": "E-O",
          "negative": "N", "attribution": "N"}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--type", required=True, choices=list(PREFIX))
    ap.add_argument("--count", type=int, default=1)
    a = ap.parse_args()

    pre = PREFIX[a.type]
    pat = re.compile(rf"^{re.escape(pre)}(\d{{3}})$")
    nums = []
    for root, dirs, names in os.walk(a.folder):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("_dups", "_bad")]
        for n in names:
            stem = os.path.splitext(n)[0]
            m = pat.match(stem)
            if m:
                nums.append(int(m.group(1)))
    start = (max(nums) + 1) if nums else 1
    for i in range(start, start + a.count):
        print(f"{pre}{i:03d}")

if __name__ == "__main__":
    main()
