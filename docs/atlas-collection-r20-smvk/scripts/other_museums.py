#!/usr/bin/env python3
"""Stage 3: other open collection databases.

Only institutions whose public catalogue actually opens and exposes an object
number are harvested. Every attempt is logged to cache/probe-log.json with the
HTTP status and the UTC timestamp, so blocked.csv can be written from real
observations rather than guesses.

Wereldmuseum / NMVW (collectie.wereldmuseum.nl) serves plain HTML: search pages
list /en/records/obj_<n> links, record pages carry a <dl class="record-facts">
block with Object number, Rights, Dimensions, Medium, Origin, Date.
"""
import html
import json
import os
import re
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache")
OUT = os.path.join(CACHE, "other")
UA = "Mozilla/5.0 (compatible; atlas-texts-r8 research fetch)"

PROBES = {
    "NMWC": "https://collectie.wereldmuseum.nl/en",
    "VOLKENKUNDE": "https://collectie.wereldmuseum.nl/en",
    "WELTMUSEUM": "https://www.weltmuseumwien.at/en/objects/search",
    "HORNIMAN": "https://www.horniman.ac.uk/collections/",
    "RJM": "https://rjm-digital.de/",
    "PITTRIVERS": "https://www.prm.ox.ac.uk/collections",
    "SI_NMNH": "https://collections.si.edu/search/",
    "PEABODY": "https://peabody.harvard.edu/collections",
    "BROOKLYN": "https://www.brooklynmuseum.org/opencollection",
    "AUCKLAND": "https://www.aucklandmuseum.com/collections-research/collections",
    "TEPAPA": "https://collections.tepapa.govt.nz/",
}


def fetch(url, timeout=45, want_bytes=False):
    req = urllib.request.Request(url, headers={"Accept-Language": "en"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            return {"url": url, "status": r.status, "final": r.geturl(),
                    "bytes": len(body), "secs": round(time.time() - t0, 1),
                    "body": body if want_bytes else body.decode("utf-8", "replace"),
                    "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    except urllib.error.HTTPError as e:
        return {"url": url, "status": e.code, "final": url,
                "bytes": len(e.read() or b""), "secs": round(time.time() - t0, 1),
                "body": "", "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    except Exception as e:  # noqa: BLE001
        return {"url": url, "status": 0, "final": url, "bytes": 0,
                "secs": round(time.time() - t0, 1), "body": "", "error": repr(e),
                "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def strip_tags(s):
    s = re.sub(r"<[^>]+>", "\n", s)
    lines = [html.unescape(x).strip() for x in s.split("\n")]
    return [x for x in lines if x]


def nmvw_record(url):
    r = fetch(url)
    if r["status"] != 200:
        return r, None
    h = r["body"]
    facts = {}
    # <dt>Label</dt><dd>value</dd>
    for m in re.finditer(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", h, re.S):
        label = " ".join(strip_tags(m.group(1)))
        val = " ".join(strip_tags(m.group(2)))
        facts.setdefault(label, []).append(val)
    # origin hierarchy: collect breadcrumb list after "Origin"
    origin = re.findall(r'<li><a href="/en/search\?h\.place=[^"]*">([^<]+)</a></li>', h)
    img = re.search(r'/api/blob[^"\']*|https://collectie\.wereldmuseum\.nl/media/[^"\']*', h)
    title = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S)
    return r, {
        "title": " ".join(strip_tags(title.group(1))) if title else "",
        "facts": facts,
        "origin_path": origin[:12],
        "image": img.group(0) if img else "",
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    log = {}
    for name, url in PROBES.items():
        r = fetch(url)
        log[name] = {k: r[k] for k in ("url", "status", "final", "bytes", "secs", "at") if k in r}
        if "error" in r:
            log[name]["error"] = r["error"]
        print(f"{name:12s} {log[name]['status']} {log[name].get('bytes',0)}B {log[name]['secs']}s -> {log[name]['final'][:70]}")

    # ---- Wereldmuseum / NMVW: place facet Yunnan, then q=Dali ----
    nmvw = {"searches": {}, "records": {}}
    for label, qs in [("place=Yunnan", "c.place.equals=Yunnan"), ("q=Dali", "q=Dali")]:
        url = "https://collectie.wereldmuseum.nl/en/search?" + qs
        r = fetch(url)
        hits = re.search(r"([\d,]+)\s+results", r["body"])
        ids = sorted(set(re.findall(r"records/obj_(\d+)", r["body"])))
        nmvw["searches"][label] = {"url": url, "status": r["status"],
                                   "hits": hits.group(1) if hits else None,
                                   "ids": ids, "at": r["at"]}
        html_path = os.path.join(OUT, f"nmvw-{re.sub(r'[^a-z0-9]+','-',label.lower())}.html")
        open(html_path, "w").write(r["body"])
        print(f"NMWC {label:14s} hits={nmvw['searches'][label]['hits']} ids={len(ids)}")

    for oid in sorted(set(sum((s["ids"] for s in nmvw["searches"].values()), []))):
        url = f"https://collectie.wereldmuseum.nl/en/records/obj_{oid}"
        r, rec = nmvw_record(url)
        if rec is None:
            nmvw["records"][oid] = {"status": r["status"], "url": url}
            print(f"  obj_{oid} FAIL {r['status']}")
            continue
        rec["status"] = r["status"]
        rec["url"] = url
        nmvw["records"][oid] = rec
        print(f"  obj_{oid} {rec['facts'].get('Object number')} {rec['title'][:50]}")
        time.sleep(0.4)
    json.dump(nmvw, open(os.path.join(CACHE, "nmvw.json"), "w"), ensure_ascii=False, indent=1)
    json.dump(log, open(os.path.join(CACHE, "probe-log.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
