#!/usr/bin/env python3
"""Dedup every candidate against the baseline (earlier rounds) and against itself.

Rules
  exact    : same SHA256 as a baseline record  -> prior, not counted
  near     : dHash64 Hamming distance <= 4 to a baseline record -> prior, not counted
  intra    : same SHA or dHash<=2 to an earlier candidate in this round -> duplicate, keep first
  net_new  : none of the above -> an eligible net-new candidate
"""
import csv, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")


def ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def main():
    base = json.load(open(os.path.join(HERE, "baseline.json"), encoding="utf-8"))
    bsha = set(base["sha"])
    bdh = base["dhash"]

    rows = []
    for p in sorted(glob.glob(os.path.join(BUILD, "candidates", "*.csv"))):
        rows.extend(list(csv.DictReader(open(p, encoding="utf-8"))))

    order = {r["cand_id"]: i for i, r in enumerate(rows)}
    out, kept = [], []
    stats = {"exact": 0, "near": 0, "intra": 0, "net_new": 0, "broken": 0}
    for r in rows:
        sha, dh = r.get("sha256", ""), r.get("sha_dhash", "")
        verdict, detail = "net_new", ""
        if not sha or not dh:
            verdict, detail = "broken", "no_hash"
        elif sha in bsha:
            verdict, detail = "exact", "sha256 hit in baseline"
        else:
            best = min(((ham(dh, b), b) for b in bdh), default=None)
            if best and best[0] <= 4:
                verdict, detail = "near", f"dhash hamming={best[0]} vs {best[1]}"
            else:
                for k in kept:
                    if k["sha256"] == sha:
                        verdict, detail = "intra", f"same sha as {k['cand_id']}"
                        break
                    d = ham(dh, k["sha_dhash"])
                    if d <= 2:
                        verdict, detail = "intra", f"near {k['cand_id']} hamming={d}"
                        break
                if verdict == "net_new":
                    kept.append(r)
        stats[verdict] += 1
        out.append({**r, "verdict": verdict, "detail": detail})

    fields = list(rows[0].keys()) + ["verdict", "detail"]
    with open(os.path.join(BUILD, "dedupe.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(out)
    print(stats, "total", len(rows))


if __name__ == "__main__":
    main()
