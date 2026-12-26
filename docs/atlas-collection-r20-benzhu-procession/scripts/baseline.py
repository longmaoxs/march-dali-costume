#!/usr/bin/env python3
"""Collect old-ledger SHA-256 / dHash64 / media URL baseline from sibling workspaces (read-only)."""
import csv, glob, json, os, pathlib

ROOTS = [
    "/Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2/docs",
    "/Users/louis/orca/workspaces/march-dali-costume/atlas-collection/docs",
    "/Users/louis/orca/workspaces/march-dali-costume/atlas-collection-r7/docs",
    "/Users/louis/orca/workspaces/march-dali-costume/atlas-evidence-index/docs",
    "/Users/louis/orca/workspaces/march-dali-costume/atlas-archive-r8/docs",
    "/Users/louis/orca/workspaces/march-dali-costume/atlas-texts-r8/docs",
    "/Users/louis/orca/workspaces/march-dali-costume/atlas-overseas-r8/docs",
    "/Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot/docs",
    "/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot/docs",
    "/Users/louis/orca/workspaces/march-dali-costume/jinhua-lane-academic/docs",
    "/Users/louis/orca/workspaces/march-dali-costume/jinhua-lane-gov/docs",
    "/Users/louis/orca/workspaces/march-dali-costume/jinhua-lane-overseas/docs",
    "/Users/louis/orca/workspaces/march-dali-costume/jinhua-lane-ugc/docs",
]
OUT = "/Users/louis/orca/workspaces/march-dali-costume/atlas-archive-r8/build/atlas-collection-r20-benzhu-procession/.baseline"
SKIP = "atlas-collection-r20-benzhu-procession"

sha = {}
dhash = {}
urls = set()
rows = 0
for root in ROOTS:
    for p in glob.glob(os.path.join(root, "**", "*.csv"), recursive=True):
        if SKIP in p:
            continue
        try:
            with open(p, newline="", encoding="utf-8") as fh:
                rd = csv.DictReader(fh)
                cols = rd.fieldnames or []
                s_cols = [c for c in cols if c.lower() in ("sha256", "sha256_declared", "sha256_recomputed", "sha")]
                d_cols = [c for c in cols if c.lower() in ("dhash", "dhash64", "dhash64_recomputed", "sha_dhash", "dhash64_declared")]
                u_cols = [c for c in cols if c.lower() in ("source_url", "source_media_url", "media_url", "prior_url", "url", "image_url")]
                for r in rd:
                    rows += 1
                    for c in s_cols:
                        v = (r.get(c) or "").strip()
                        if len(v) == 64:
                            sha.setdefault(v, p)
                    for c in d_cols:
                        v = (r.get(c) or "").strip()
                        if len(v) == 16:
                            dhash.setdefault(v, p)
                    for c in u_cols:
                        v = (r.get(c) or "").strip()
                        if v.startswith("http"):
                            urls.add(v)
        except Exception:
            pass
os.makedirs(os.path.dirname(OUT), exist_ok=True)
pathlib.Path(OUT + "-sha.txt").write_text("\n".join(sorted(sha)), encoding="utf-8")
pathlib.Path(OUT + "-dhash.txt").write_text("\n".join(sorted(dhash)), encoding="utf-8")
pathlib.Path(OUT + "-urls.txt").write_text("\n".join(sorted(urls)), encoding="utf-8")
print(json.dumps({"sha": len(sha), "dhash": len(dhash), "urls": len(urls), "csv_rows": rows}, ensure_ascii=False))
