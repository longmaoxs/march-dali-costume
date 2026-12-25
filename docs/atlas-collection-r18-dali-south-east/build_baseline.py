#!/usr/bin/env python3
"""Build the dedup baseline for r18-dali-south-east.

Scans every CSV in the sibling atlas workspaces (atlas-index-r2, atlas-evidence-index,
atlas-collection, atlas-collection-r7) plus this repo, harvests every 64-hex SHA256
and every 64-bit dHash, and writes:

  baseline.csv   dedup_key,key_type,source_file,row_hint
  baseline.json  {"sha": [...], "dhash": [...]}

Only the standard library is used. Nothing is written outside this directory.
"""
import csv, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))  # march-dali-costume/
REPO = os.path.abspath(os.path.join(HERE, "../.."))        # jinhua-lane-ugc/

CANDIDATE_ROOTS = [
    os.path.join(ROOT, "atlas-index-r2"),
    os.path.join(ROOT, "atlas-evidence-index"),
    os.path.join(ROOT, "atlas-collection"),
    os.path.join(ROOT, "atlas-collection-r7"),
    os.path.join(ROOT, "atlas-form-pilot"),
    os.path.join(ROOT, "atlas-overseas-r8"),
    os.path.join(ROOT, "atlas-texts-r8"),
    os.path.join(ROOT, "atlas-archive-r8"),
    os.path.join(ROOT, "atlas-evidence-index"),
    REPO,
]

HEX64 = re.compile(r"^[0-9a-f]{64}$")
HEX16 = re.compile(r"^[0-9a-f]{16}$")


def harvest():
    rows = []
    sha, dh = set(), set()
    for base in CANDIDATE_ROOTS:
        if not os.path.isdir(base):
            continue
        for path in glob.glob(os.path.join(base, "**", "*.csv"), recursive=True):
            if os.sep + ".git" + os.sep in path:
                continue
            try:
                with open(path, newline="", encoding="utf-8", errors="replace") as fh:
                    rd = csv.DictReader(fh)
                    if not rd.fieldnames:
                        continue
                    fields = [f for f in rd.fieldnames if f]
                    for i, row in enumerate(rd):
                        for f in fields:
                            v = (row.get(f) or "").strip().lower()
                            if not v:
                                continue
                            if HEX64.match(v) and f not in ("sha_dhash",):
                                if v not in sha:
                                    sha.add(v)
                                    rows.append((v, "sha256", os.path.relpath(path, ROOT), i))
                            elif HEX16.match(v):
                                if v not in dh:
                                    dh.add(v)
                                    rows.append((v, "dhash64", os.path.relpath(path, ROOT), i))
                # any 64-hex token may also sit inside a longer cell (e.g. lists)
            except Exception as exc:  # noqa: BLE001
                print("skip", path, exc, file=sys.stderr)
    return rows, sha, dh


def main():
    rows, sha, dh = harvest()
    with open(os.path.join(HERE, "baseline.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["dedup_key", "key_type", "source_file", "row_hint"])
        w.writerows(rows)
    with open(os.path.join(HERE, "baseline.json"), "w", encoding="utf-8") as fh:
        json.dump({"sha": sorted(sha), "dhash": sorted(dh)}, fh, ensure_ascii=False)
    print("sha256:", len(sha), "dhash64:", len(dh), "rows:", len(rows))


if __name__ == "__main__":
    main()
