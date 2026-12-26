#!/usr/bin/env python3
"""Stage 3 (v2): one row per (normalized title + normalized url) work, aggregating
only the provenance rows that actually point at that work. Output: works.csv."""
import csv, os, re, collections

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


rows = list(csv.DictReader(open(os.path.join(HERE, "raw-pool.csv"), encoding="utf-8")))
groups = collections.OrderedDict()
for r in rows:
    t = norm_title(r["title"])
    u = norm_url(r["url"])
    if not t and not u:
        k = ("blank", r["src_file"] + "#" + r["src_row"])
    elif not t:
        k = ("url", u)
    else:
        k = (t, u)
    groups.setdefault(k, []).append(r)

out = []
for k, rs in groups.items():
    titles = [r["title"].strip() for r in rs if r["title"].strip()]
    title = max(titles, key=len) if titles else ""
    pick = lambda f: "; ".join(sorted({r[f].strip() for r in rs if r[f].strip()}))
    out.append({
        "key": str(k),
        "title": title,
        "author": pick("author"),
        "venue": pick("venue"),
        "year": pick("year"),
        "url": "; ".join(sorted({r["url"].strip() for r in rs if r["url"].strip()})),
        "locator": pick("locator"),
        "note": " / ".join(sorted({r["note"].strip()[:300] for r in rs if r["note"].strip()}))[:600],
        "n_rows": len(rs),
        "prov_files": ";".join(sorted({r["src_file"] for r in rs})),
        "prov_ids": ";".join(sorted({r["id"] for r in rs if r["id"]})),
    })
out.sort(key=lambda r: (-r["n_rows"], r["title"]))
with open(os.path.join(HERE, "works.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)
print("works:", len(out))
print("multi-row:", sum(1 for r in out if r["n_rows"] > 1))
print("no title:", sum(1 for r in out if not r["title"]))
print("no url:", sum(1 for r in out if not r["url"]))
