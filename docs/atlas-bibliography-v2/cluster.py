#!/usr/bin/env python3
"""Stage 2: cluster raw-pool.csv rows into unique works.

Clustering key: normalized title (whitespace/quotes removed). Rows with an
empty title are clustered by normalized URL instead. Every cluster keeps the
list of provenance rows so nothing is lost. Output: clusters.json (working
file, not a deliverable)."""
import csv, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))


def norm_title(t):
    t = (t or "").strip()
    t = re.sub(r"[\s\u3000]+", "", t)
    t = re.sub(r"[《》“”\"'‘’··…\.。,，、;；:：!！?？\-—_()（）\[\]【】]", "", t)
    return t.lower()


def norm_url(u):
    u = (u or "").strip()
    u = re.sub(r"^https?://", "", u)
    u = re.sub(r"[?#].*$", "", u)
    return u.rstrip("/").lower()


def main():
    rows = list(csv.DictReader(open(os.path.join(HERE, "raw-pool.csv"), encoding="utf-8")))
    clusters = {}
    for r in rows:
        k = norm_title(r["title"])
        if not k:
            k = "url:" + norm_url(r["url"])
        if not k.strip("url:"):
            k = "blank:" + r["src_file"] + "#" + r["src_row"]
        clusters.setdefault(k, []).append(r)

    out = []
    for k, rs in clusters.items():
        titles = [r["title"].strip() for r in rs if r["title"].strip()]
        # prefer the longest title (usually the fuller form)
        title = max(titles, key=len) if titles else ""
        authors = sorted({r["author"].strip() for r in rs if r["author"].strip()})
        venues = sorted({r["venue"].strip() for r in rs if r["venue"].strip()})
        years = sorted({r["year"].strip() for r in rs if r["year"].strip()})
        urls = sorted({r["url"].strip() for r in rs if r["url"].strip()})
        out.append({
            "key": k, "title": title, "authors": authors, "venues": venues,
            "years": years, "urls": urls, "n_rows": len(rs),
            "provenance": [{"f": r["src_file"], "row": r["src_row"], "id": r.get("id", "")} for r in rs],
            "rows": rs,
        })
    out.sort(key=lambda c: (-c["n_rows"], c["key"]))
    json.dump(out, open(os.path.join(HERE, "clusters.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("clusters:", len(out))
    print("with title:", sum(1 for c in out if c["title"]))
    print("no url:", sum(1 for c in out if not c["urls"]))


if __name__ == "__main__":
    main()
