#!/usr/bin/env python3
"""Collect every literature*.csv row across the march-dali-costume worktrees
into one long table (raw-pool.csv). No judgement, no dedupe, no editing:
one output row per input row, keeping provenance (file + row id)."""
import csv, os, sys, glob

ROOT = "/Users/louis/orca/workspaces/march-dali-costume"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw-pool.csv")

# field aliases -> canonical column
ALIASES = {
    "id": ["record_id", "lit_id", "lid", "id", "record"],
    "author": ["author", "author_or_institution", "author_issuer", "credit"],
    "title": ["title"],
    "venue": ["publisher", "venue", "media", "outlet", "medium", "source_name",
              "edition", "source", "source_family", "edition_note"],
    "year": ["year", "published_at", "date", "published", "publish_time"],
    "url": ["source_url", "url", "http", "recovered_url"],
    "locator": ["locator", "locus_used"],
    "note": ["notes", "note", "recorded_note", "claim_verbatim", "finding",
             "research_extract", "key_content", "quote", "relevance",
             "excerpt_original", "struct_note", "value_for_axes", "limits",
             "usage", "type", "kind", "lit_type", "evidence_type",
             "evidence_level", "use_in_round", "access", "access_note",
             "quote_type", "quote_status", "topic", "theme", "branch",
             "branch_scope", "locality", "county", "township", "village",
             "date_basis", "rights", "family_id", "source_id", "claim",
             "observation", "quote_or_find", "finding_verbatim"],
}


def canon(header):
    h = header.strip().lstrip("\ufeff").strip('"')
    for c, names in ALIASES.items():
        if h in names:
            return c
    return "other:" + h


def main():
    files = sorted(glob.glob(os.path.join(ROOT, "*/docs/**/literature*.csv"), recursive=True))
    rows = []
    for f in files:
        rel = os.path.relpath(f, ROOT)
        wt = rel.split("/")[0]
        with open(f, newline="", encoding="utf-8-sig") as fh:
            rdr = csv.DictReader(fh)
            if not rdr.fieldnames:
                continue
            for i, r in enumerate(rdr, start=1):
                rec = {"wt": wt, "src_file": rel, "src_row": i}
                for k, v in r.items():
                    if k is None:
                        continue
                    rec[canon(k)] = (v or "").strip()
                rows.append(rec)
    cols = ["wt", "src_file", "src_row", "id", "author", "title", "venue",
            "year", "url", "locator", "note"]
    extra = sorted({k for r in rows for k in r if k.startswith("other:")})
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols + extra, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols + extra})
    print(f"files={len(files)} rows={len(rows)} -> {OUT}")
    print("extra cols:", extra)


if __name__ == "__main__":
    main()
