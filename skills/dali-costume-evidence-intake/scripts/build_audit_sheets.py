#!/usr/bin/env python3
"""Build 10-photo audit sheets (HTML, optionally PNG) for vision review.

Each tile is labelled with the record id, so a vision model can return
`ID|category|angle|issue` lines that map straight back to records.

Usage:
  python scripts/build_audit_sheets.py --records 01-evidence --out audit
  python scripts/build_audit_sheets.py --records 01-evidence --out audit --render
  python scripts/build_audit_sheets.py --records 01-evidence --out audit \
      --project-root /path/to/old/library

Requires macOS `sips` for resizing; otherwise copies the originals.
`--render` needs Chrome/Chromium (set CHROME to its path if not auto-found).
"""
from __future__ import annotations

import argparse
import base64
import csv
import glob
import html
import os
import shutil
import subprocess
import sys

import yaml

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
]


def resolve(path: str, records: str, project_root: str | None) -> str | None:
    if not path:
        return None
    cand = [path]
    if project_root:
        cand += [
            os.path.join(project_root, path),
            os.path.join(project_root, "01-evidence", "photos", path),
        ]
    cand += [
        os.path.join(records, path),
        os.path.join(records, "photos", path),
        os.path.join(records, "..", "photos", path),
        os.path.join(records, "photos", os.path.basename(path)),
        os.path.join(records, "..", "photos", os.path.basename(path)),
    ]
    for c in cand:
        if c and os.path.exists(c):
            return c
    return None


def resize(src: str, dst: str, size: int) -> bool:
    if shutil.which("sips"):
        r = subprocess.run(
            ["sips", "-Z", str(size), "-s", "format", "jpeg",
             "-s", "formatOptions", "82", src, "--out", dst],
            capture_output=True,
        )
        return r.returncode == 0 and os.path.exists(dst)
    try:
        shutil.copy(src, dst)
        return True
    except Exception:
        return False


def render_html(html_path: str, png_path: str) -> bool:
    chrome = os.environ.get("CHROME") or next((c for c in CHROME_CANDIDATES if c and os.path.exists(c)), "")
    if not chrome:
        return False
    uri = "file://" + os.path.abspath(html_path)
    profile = os.path.join("/tmp", "audit-chrome-" + os.path.basename(html_path).replace(".", "-"))
    shutil.rmtree(profile, ignore_errors=True)
    r = subprocess.run(
        [chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
         "--user-data-dir=" + profile, "--window-size=1100,1900",
         "--screenshot=" + png_path, uri],
        capture_output=True,
    )
    return r.returncode == 0 and os.path.exists(png_path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--project-root", default=None)
    ap.add_argument("--per-sheet", type=int, default=10)
    ap.add_argument("--size", type=int, default=700)
    ap.add_argument("--render", action="store_true")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    photos = []
    for p in sorted(glob.glob(os.path.join(args.records, "photos", "**", "*.yaml"), recursive=True)):
        d = yaml.safe_load(open(p, encoding="utf-8"))
        if not isinstance(d, dict) or d.get("type") != "photo":
            continue
        src = resolve(d.get("local_path") or d.get("local") or "", args.records, args.project_root)
        if not src:
            print(f"MISSING {d.get('id')} {d.get('local_path')}", file=sys.stderr)
            continue
        photos.append((d, src))

    index_rows = []
    for page in range(0, len(photos), args.per_sheet):
        chunk = photos[page:page + args.per_sheet]
        n = page // args.per_sheet + 1
        cells = []
        for d, src in chunk:
            rid = d.get("id", "?")
            tmp = os.path.join(args.out, f"_{rid}.jpg")
            if not resize(src, tmp, args.size):
                print(f"resize fail {rid}", file=sys.stderr)
                continue
            b64 = base64.b64encode(open(tmp, "rb").read()).decode()
            os.remove(tmp)
            cells.append(
                '<div class="cell"><div class="lab">%s</div>'
                '<img src="data:image/jpeg;base64,%s"></div>' % (html.escape(rid), b64)
            )
            index_rows.append([n, rid, d.get("title", ""), d.get("subject_type", ""), d.get("angle", "")])
        doc = (
            '<html><head><meta charset="utf-8"><style>'
            'body{margin:0;background:#fff;font-family:-apple-system}'
            '.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:10px}'
            '.cell{border:1px solid #ddd;padding:4px}'
            '.lab{font-size:22px;font-weight:700;margin:2px 0 4px}'
            'img{width:100%;height:330px;object-fit:contain;background:#f4f4f4}'
            '</style></head><body><div class="grid">' + "".join(cells) + "</div></body></html>"
        )
        hp = os.path.join(args.out, f"page{n:02d}.html")
        open(hp, "w", encoding="utf-8").write(doc)
        if args.render:
            render_html(hp, os.path.join(args.out, f"page{n:02d}.png"))
        print(f"sheet {n}: {len(chunk)} photos -> {hp}")

    with open(os.path.join(args.out, "audit-index.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sheet", "id", "title", "subject_type", "angle"])
        w.writerows(index_rows)
    print(f"photos={len(photos)} sheets={len(index_rows) and ((len(index_rows)-1)//args.per_sheet+1)} out={args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
