#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R19 判旧定位：把候选的 dHash/SHA 命中的旧账位置找出来（文件 + 记录 id + URL）。

输出 build/atlas-collection-r20-jianchuan-gaps/prior-index.json
  { "dhash": {hash: [[file, rid, url], ...]}, "sha256": {sha: [[file, rid, url], ...]} }
"""
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ROOT = REPO.parent
BUILD = REPO / "build" / "atlas-collection-r20-jianchuan-gaps"

WORKSPACES = [
    "atlas-evidence-index", "atlas-index-r2", "atlas-collection", "atlas-collection-r7",
    "atlas-archive-r8", "atlas-form-pilot", "atlas-texts-r8", "atlas-overseas-r8",
]

SHA_COLS = ("sha256", "sha", "exact_old_sha", "prior_hash", "sha256_declared",
            "sha256_recomputed", "report_embedded_sha256", "report_original_sha256")
DHASH_COLS = ("dhash", "sha_dhash", "dhash64", "prior_dhash", "sha_dhash_declared",
              "dhash64_recomputed")
ID_COLS = ("record_id", "cid", "cand_id", "id", "item_no", "image_id", "asset_id")
URL_COLS = ("source_url", "media_url", "page_url", "original_path", "source_media_url")

HEX64 = re.compile(r"\b[0-9a-fA-F]{64}\b")
HEX16 = re.compile(r"^[0-9a-fA-F]{16}$")


def main():
    dh_index, sha_index = {}, {}
    for ws in WORKSPACES:
        base = ROOT / ws
        if not base.exists():
            continue
        for path in sorted(base.rglob("*.csv")):
            if path.parts[-2] in ("evidence",) or "build" in path.parts or ".git" in path.parts:
                continue
            rel = str(path.relative_to(ROOT))
            try:
                with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
                    reader = csv.DictReader(fh)
                    if not reader.fieldnames:
                        continue
                    low = {h.lower().strip(): h for h in reader.fieldnames if h}
                    for row in reader:
                        rid = ""
                        for c in ID_COLS:
                            if c in low and row.get(low[c]):
                                rid = str(row[low[c]]).strip()
                                break
                        url = ""
                        for c in URL_COLS:
                            if c in low and row.get(low[c]) and str(row[low[c]]).startswith("http"):
                                url = str(row[low[c]]).strip()
                                break
                        for c in DHASH_COLS:
                            if c in low:
                                v = str(row.get(low[c]) or "").strip().lower()
                                if HEX16.match(v):
                                    dh_index.setdefault(v, [[rel, rid, url]])
                                    if [rel, rid, url] not in dh_index[v]:
                                        dh_index[v].append([rel, rid, url])
                        for c in SHA_COLS:
                            if c in low:
                                for m in HEX64.findall(str(row.get(low[c]) or "")):
                                    m = m.lower()
                                    sha_index.setdefault(m, [[rel, rid, url]])
                                    if [rel, rid, url] not in sha_index[m]:
                                        sha_index[m].append([rel, rid, url])
            except Exception:
                continue
    BUILD.mkdir(parents=True, exist_ok=True)
    out = {"dhash": dh_index, "sha256": sha_index}
    (BUILD / "prior-index.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(f"dhash keys={len(dh_index)} sha keys={len(sha_index)}")


if __name__ == "__main__":
    main()
