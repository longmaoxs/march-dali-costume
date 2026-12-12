#!/usr/bin/env python3
"""Mine ynich.cn inheritor list pages (men.html .. men_79.html).

Fetches every static list page, parses entries, keeps only those whose
description mentions 剑川/金华 (and separately logs all 大理 Bai embroidery/
cloth/costume inheritors), writes a compact CSV. Only summary output prints.
"""
import csv
import re
import sys
import time
import urllib.request
from html import unescape

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
      "AppleWebKit/537.36 Chrome/126 Safari/537.36")
BASE = "https://www.ynich.cn"
OUT = sys.argv[1] if len(sys.argv) > 1 else "logs/ynich-inheritors.csv"
MAX_PAGE = int(sys.argv[2]) if len(sys.argv) > 2 else 79

ENTRY_RE = re.compile(r"<li>\s*<a href=\"(/men/\d+\.html)\">.*?</li>", re.S)
HREF_NAME_RE = re.compile(r"<a href=\"(/men/\d+\.html)\">([^<]+)</a>")
ATTR_RE = re.compile(r"<strong>([^：]+)：</strong>([^<]*)")
P_RE = re.compile(r"<p>(.*?)</p>", re.S)
TAG_RE = re.compile(r"<[^>]+>")


def fetch(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            wait = 5 * (i + 1)
            print(f"retry {i+1} after {wait}s: {e}", file=sys.stderr)
            time.sleep(wait)


def parse_page(html_text):
    rows = []
    for mo in ENTRY_RE.finditer(html_text):
        block = mo.group(0)
        m = HREF_NAME_RE.search(block)
        if not m:
            continue
        url, name = m.group(1), unescape(m.group(2)).strip()
        attrs = dict((k.strip(), unescape(v).strip()) for k, v in ATTR_RE.findall(block))
        desc = ""
        pm = P_RE.search(block)
        if pm:
            desc = unescape(TAG_RE.sub("", pm.group(1))).strip()
        rows.append({
            "url": BASE + url,
            "name": name,
            "gender": attrs.get("性别", ""),
            "level": attrs.get("级别", ""),
            "ethnicity": attrs.get("民族", ""),
            "batch": attrs.get("批次", ""),
            "region": attrs.get("地区", ""),
            "desc": desc,
        })
    return rows


def main():
    all_rows = []
    for p in range(1, MAX_PAGE + 1):
        url = f"{BASE}/men.html" if p == 1 else f"{BASE}/men_{p}.html"
        html_text = fetch(url)
        rows = parse_page(html_text)
        for r in rows:
            r["page"] = p
        all_rows.extend(rows)
        print(f"page {p}: {len(rows)} entries (total {len(all_rows)})", file=sys.stderr)
        time.sleep(0.4)

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[
            "page", "name", "gender", "level", "ethnicity", "batch",
            "region", "url", "desc"])
        w.writeheader()
        w.writerows(all_rows)

    jc = [r for r in all_rows if "剑川" in r["desc"] or "金华" in r["desc"]]
    print(f"\n=== {len(all_rows)} inheritors parsed; {len(jc)} mention 剑川/金华 ===")
    for r in jc:
        print(f"{r['name']}|{r['gender']}|{r['ethnicity']}|{r['level']}|"
              f"{r['region']}|{r['batch']}|{r['url']}")
        print(f"  {r['desc'][:150]}")

    craft = ("绣", "布扎", "服饰", "服装", "裁缝", "织")
    dl = [r for r in all_rows if r["region"] == "大理"
          and r["ethnicity"] == "白族" and any(c in r["desc"] for c in craft)]
    print(f"\n=== {len(dl)} Dali Bai textile/costume inheritors ===")
    for r in dl:
        hit = "剑川" in r["desc"] or "金华" in r["desc"]
        print(f"{r['name']}|{r['gender']}|{r['level']}|{r['url']}|jc={hit}")
        print(f"  {r['desc'][:120]}")


if __name__ == "__main__":
    main()
