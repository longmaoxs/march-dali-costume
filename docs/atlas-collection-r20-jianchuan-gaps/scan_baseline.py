#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R19 旧账去重基线：扫各 worktree 的 docs/**/*.csv + atlas-index-v2b 台账，抽 SHA256 / dHash / 图片 URL。

用法：
  python3 docs/atlas-collection-r20-jianchuan-gaps/scan_baseline.py
输出：
  build/atlas-collection-r20-jianchuan-gaps/baseline.json  （build/ 在 .gitignore 内）
"""
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ROOT = REPO.parent  # workspaces/march-dali-costume

WORKSPACES = [
    "atlas-evidence-index",
    "atlas-index-r2",
    "atlas-collection",
    "atlas-collection-r7",
    "atlas-archive-r8",
    "atlas-form-pilot",
    "atlas-texts-r8",
    "atlas-overseas-r8",
]

# 列名里出过 SHA / dHash / URL 的写法
SHA_COLS = ("sha256", "sha", "exact_old_sha", "prior_hash", "sha_dhash_sha",
            "sha256_declared", "sha256_recomputed", "report_embedded_sha256",
            "report_original_sha256", "old_nearest_thumb_sha")
DHASH_COLS = ("dhash", "sha_dhash", "dhash64", "prior_dhash", "sha_dhash_declared",
              "dhash64_recomputed", "dhash256_recomputed", "old_nearest_dhash")
URL_COLS = ("source_url", "media_url", "prior_url", "url", "page_url", "img_url",
            "source", "source_media_url", "original_path")

HEX64 = re.compile(r"\b[0-9a-fA-F]{64}\b")
HEX16 = re.compile(r"^[0-9a-fA-F]{16}$")


def norm_url(u):
    if not u:
        return ""
    u = u.strip()
    u = re.sub(r"^https?://", "", u)
    u = u.split("#")[0]
    return u.rstrip("/")


def main():
    out_dir = ROOT / "atlas-evidence-index" / "build" / "atlas-collection-r20-jianchuan-gaps"
    out_dir.mkdir(parents=True, exist_ok=True)

    shas, dhshs, urls = set(), set(), set()
    files = 0
    per_file = {}
    for ws in WORKSPACES:
        base = ROOT / ws
        if not base.exists():
            continue
        for path in sorted(base.rglob("*.csv")):
            if "build" in path.parts or "node_modules" in path.parts:
                continue
            if ".git" in path.parts:
                continue
            if path.parts[-2] == "evidence":
                continue
            files += 1
            n_sha = n_dh = 0
            try:
                with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
                    reader = csv.DictReader(fh)
                    if not reader.fieldnames:
                        continue
                    low = {h.lower().strip(): h for h in reader.fieldnames if h}
                    for row in reader:
                        for col in SHA_COLS:
                            v = row.get(low.get(col, ""), "") if col in low else ""
                            if v:
                                for m in HEX64.findall(str(v)):
                                    if m.lower() not in shas:
                                        n_sha += 1
                                    shas.add(m.lower())
                        for col in DHASH_COLS:
                            v = row.get(low.get(col, ""), "") if col in low else ""
                            if v and HEX16.match(str(v).strip()):
                                if str(v).strip().lower() not in dhshs:
                                    n_dh += 1
                                dhshs.add(str(v).strip().lower())
                        for col in URL_COLS:
                            v = row.get(low.get(col, ""), "") if col in low else ""
                            if v and str(v).startswith("http"):
                                urls.add(norm_url(str(v).split()[0]))
                        for v in row.values():
                            if v and len(str(v)) == 64 and HEX64.fullmatch(str(v).strip()):
                                shas.add(str(v).strip().lower())
            except Exception:
                continue
            if n_sha or n_dh:
                per_file[str(path.relative_to(ROOT))] = [n_sha, n_dh]

    payload = {
        "csv_files": files,
        "sha256": sorted(shas),
        "dhash": sorted(dhshs),
        "urls": sorted(urls),
        "per_file": per_file,
        "seeded_from": "atlas-index-v2b image-ledger + r3..r18 rounds + form/archive/texts/overseas",
    }
    target = out_dir / "baseline.json"
    target.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    print(f"files={files} sha={len(shas)} dhash={len(dhshs)} url={len(urls)} -> {target}")


if __name__ == "__main__":
    main()
