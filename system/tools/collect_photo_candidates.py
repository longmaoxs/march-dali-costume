#!/usr/bin/env python3
"""Collect web photo candidates for the three branch research queues.

This tool intentionally writes outside 01-evidence/photos. Candidate images are
research leads, not E-P evidence, and must not satisfy any drawing or publishing
gate until their branch attribution, viewpoint, consent and licence are checked.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import hashlib
import html
import io
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request

import yaml
from PIL import Image, ImageOps, UnidentifiedImageError


ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "01-evidence/photo-candidates"
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
}
BLOCKED_TITLE_TERMS = (
    "演出服",
    "表演服",
    "租赁",
    "淘宝",
    "天猫",
    "阿里巴巴",
    "1688",
    "京东",
    "拼多多",
    "矢量",
    "插画",
    "简笔画",
    "素材下载",
    "ai生成",
)
BRANCHES = {
    "heqing-dianbei": {
        "prefix": "db",
        "name": "鹤庆·甸北",
        "tokens": ("甸北",),
        "related": ("一点红", "龙珠尖尖帽", "蓝扇", "扇子帽", "鹤庆白族"),
        "exclude": ("甸南", "周城"),
        "queries": (
            "鹤庆白族服饰的一点红",
            "鹤庆龙珠尖尖帽",
            "鹤庆白族蓝扇包头",
            "鹤庆白族头饰 蓝色",
            "鹤庆白族传统服饰",
            "甸北白族服饰",
        ),
    },
    "heqing-diannan": {
        "prefix": "dn",
        "name": "鹤庆·甸南",
        "tokens": ("甸南",),
        "related": ("格格装", "盘盘帽", "甸南刺绣", "鹤庆白族新娘装"),
        "exclude": ("甸北", "周城"),
        "queries": (
            "鹤庆甸南白族服饰",
            "鹤庆甸南白族新娘装",
            "甸南格格装",
            "鹤庆甸南盘盘帽",
            "鹤庆甸南白族刺绣",
            "陈萍 鹤庆甸南白族新娘服赏析",
        ),
    },
    "dali-zhoucheng": {
        "prefix": "zc",
        "name": "大理·周城",
        "tokens": ("周城",),
        "related": ("周城扎染", "白族扎染服饰", "周城新娘"),
        "exclude": ("甸北", "甸南"),
        "queries": (
            "周城白族服饰",
            "周城白族扎染服饰",
            "周城扎染",
            "周城新娘装",
            "周城白族头饰",
            "大理周城白族妇女",
        ),
    },
}


def _request(url: str, *, referer: str | None = None, timeout: int = 25) -> bytes:
    # http.client encodes request and header lines as latin-1, so a raw CJK
    # character in a URL raises UnicodeEncodeError. Percent-encode first; this
    # is idempotent for URLs that are already encoded.
    url = urllib.parse.quote(url, safe=":/?#[]@!$&'()*+,;=%")
    headers = dict(HEADERS)
    if referer:
        headers["Referer"] = urllib.parse.quote(referer, safe=":/?#[]@!$&'()*+,;=%")
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read(20 * 1024 * 1024 + 1)


def _bing_url(query: str, first: int) -> str:
    params = {
        "q": query,
        "form": "HDRSC2",
        "first": first,
        "count": 35,
        "setlang": "zh-hans",
    }
    return "https://www.bing.com/images/search?" + urllib.parse.urlencode(params)


def _clean_text(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _normal_url(value: str) -> str:
    return urllib.parse.urldefrag(value.strip())[0]


def _classify(branch: str, item: dict) -> tuple[str | None, int, str]:
    cfg = BRANCHES[branch]
    text = " ".join(
        _clean_text(item.get(key)).lower()
        for key in ("title", "description", "page_url", "image_url")
    )
    if any(term.lower() in text for term in BLOCKED_TITLE_TERMS):
        return None, -100, "blocked_commercial_or_graphic"
    own_token = any(token.lower() in text for token in cfg["tokens"])
    other_token = any(token.lower() in text for token in cfg["exclude"])
    if other_token and not own_token:
        return None, -100, "different_branch_named"
    if own_token:
        return "explicit_branch_metadata", 100, "branch_name_in_search_metadata"
    if any(term.lower() in text for term in cfg["related"]):
        return "branch_specific_term", 60, "branch_specific_costume_term"
    return "query_only", 20, "query_only_branch_hint"


def _fetch_page(branch: str, query: str, first: int, timeout: int) -> list[dict]:
    raw = _request(_bing_url(query, first), timeout=timeout).decode("utf-8", "replace")
    rows = []
    for match in re.finditer(r"\bm=\"([^\"]+)\"", raw):
        try:
            item = json.loads(html.unescape(match.group(1)))
        except json.JSONDecodeError:
            continue
        murl = _normal_url(_clean_text(item.get("murl")))
        if not murl or not murl.startswith(("http://", "https://")):
            continue
        rows.append(
            {
                "branch": branch,
                "query": query,
                "title": _clean_text(item.get("t") or item.get("desc")),
                "description": _clean_text(item.get("desc")),
                "page_url": _normal_url(_clean_text(item.get("purl"))),
                "image_url": murl,
                "thumbnail_url": _normal_url(_clean_text(item.get("turl"))),
                "bing_media_id": _clean_text(item.get("mid")),
            }
        )
    return rows


def _collect_results(per_branch: int, max_pages: int, timeout: int) -> dict[str, list[dict]]:
    jobs = []
    for branch, cfg in BRANCHES.items():
        for query in cfg["queries"]:
            for page in range(max_pages):
                jobs.append((branch, query, 1 + page * 35))

    pages: list[tuple[str, str, list[dict]]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futures = {
            pool.submit(_fetch_page, branch, query, first, timeout): (branch, query)
            for branch, query, first in jobs
        }
        for future in concurrent.futures.as_completed(futures):
            branch, query = futures[future]
            try:
                rows = future.result()
            except Exception as exc:  # network failures are expected; keep other queries running
                print(f"WARN  {branch} / {query}: {type(exc).__name__}: {exc}", file=sys.stderr)
                continue
            pages.append((branch, query, rows))

    ranked: dict[str, list[dict]] = {branch: [] for branch in BRANCHES}
    seen_pages: dict[str, set[tuple[int, str]]] = {branch: set() for branch in BRANCHES}
    for branch, _query, rows in pages:
        for item in rows:
            key = (hash(item["page_url"]), item["image_url"])
            if key in seen_pages[branch]:
                continue
            seen_pages[branch].add(key)
            attribution, score, reason = _classify(branch, item)
            if attribution is None:
                continue
            item.update(
                attribution=attribution,
                attribution_reason=reason,
                score=score,
            )
            ranked[branch].append(item)

    # Avoid assigning the same image URL to more than one branch. If two branches
    # claim it, keep only the strongest branch-specific match.
    owners: dict[str, list[dict]] = {}
    for branch, rows in ranked.items():
        for item in rows:
            owners.setdefault(item["image_url"], []).append(item)
    selected: dict[str, list[dict]] = {branch: [] for branch in BRANCHES}
    for url, items in owners.items():
        best = max(items, key=lambda item: (item["score"], -list(BRANCHES).index(item["branch"])))
        if len(items) > 1 and len({item["score"] for item in items}) == 1:
            # Identical score across branches means the image has no defensible
            # branch hint. Do not put it into any branch by accident.
            continue
        selected[best["branch"]].append(best)

    for branch, rows in selected.items():
        rows.sort(key=lambda item: (-item["score"], item["query"], item["title"]))
        ranked[branch] = rows
    return ranked


def _dhash(image: Image.Image) -> str:
    image = ImageOps.exif_transpose(image).convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    pixels = list(image.getdata())
    bits = 0
    for row in range(8):
        for col in range(8):
            left = pixels[row * 9 + col]
            right = pixels[row * 9 + col + 1]
            bits = (bits << 1) | int(left > right)
    return f"{bits:016x}"


def _hamming(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def _download_one(item: dict, timeout: int) -> dict:
    errors = []
    for url_key in ("image_url", "thumbnail_url"):
        url = item.get(url_key)
        if not url:
            continue
        try:
            data = _request(url, referer=item.get("page_url"), timeout=timeout)
            if len(data) > 20 * 1024 * 1024:
                raise ValueError("image exceeds 20 MB")
            image = Image.open(io.BytesIO(data))
            image.load()
            image = ImageOps.exif_transpose(image)
            width, height = image.size
            if width < 300 or height < 240:
                raise ValueError(f"too small: {width}x{height}")
            if max(width, height) / max(1, min(width, height)) > 4.0:
                raise ValueError(f"extreme aspect ratio: {width}x{height}")
            digest = hashlib.sha256(data).hexdigest()
            dhash = _dhash(image)
            if max(width, height) > 2400:
                image.thumbnail((2400, 2400), Image.Resampling.LANCZOS)
            if image.mode not in ("RGB", "L"):
                background = Image.new("RGB", image.size, "white")
                if "A" in image.getbands():
                    background.paste(image, mask=image.getchannel("A"))
                else:
                    background.paste(image)
                image = background
            elif image.mode == "L":
                image = image.convert("RGB")
            buffer = io.BytesIO()
            image.save(buffer, format="JPEG", quality=90, optimize=True)
            stored = buffer.getvalue()
            return {
                **item,
                "download_url": url,
                "sha256_original": digest,
                "dhash": dhash,
                "original_width": width,
                "original_height": height,
                "width": image.width,
                "height": image.height,
                "bytes": len(stored),
                "transform": "max_edge_2400_jpeg_q90",
                "_stored_bytes": stored,
            }
        except Exception as exc:  # fall back from murl to Bing thumbnail
            errors.append(f"{url_key}: {type(exc).__name__}: {exc}")
    raise ValueError("; ".join(errors) or "no image URL")


def _safe_slug(item: dict) -> str:
    digest = hashlib.sha1(item["image_url"].encode("utf-8")).hexdigest()[:10]
    prefix = BRANCHES[item["branch"]]["prefix"]
    return f"{prefix}-c-{digest}.jpg"


def _load_manifest(path: pathlib.Path, branch: str) -> dict:
    if not path.exists():
        return {
            "branch": branch,
            "status": "candidate_only",
            "attribution_policy": "Never count as E-P evidence or satisfy a drawing/publishing gate.",
            "candidates": [],
        }
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if data.get("branch") != branch or not isinstance(data.get("candidates"), list):
        raise ValueError(f"invalid candidate manifest: {path}")
    return data


def _write_branch_readme(branch_dir: pathlib.Path, branch: str) -> None:
    cfg = BRANCHES[branch]
    text = f"""# {cfg['name']}照片候选池

这里保存从网页检索得到、但**尚未完成支系归属与授权核验**的候选图，仅供筛选和追源。

- 不计入 `E-P` 证据数量。
- 不满足 G1.5、G1.5b 或任何出版准入。
- 图片版权状态默认为未知，禁止直接公开、出版或再许可。
- 每条元数据保留检索词、来源页、图片地址、尺寸和 dHash。
- 只有补齐作者、发布日期、支系锚点、穿戴角度和许可后，才能另建 `01-evidence/photos/E-Pxxx.yaml`。

检索词：
{chr(10).join(f'- `{query}`' for query in cfg['queries'])}
"""
    (branch_dir / "README.md").write_text(text, encoding="utf-8")


def collect(per_branch: int, max_pages: int, timeout: int) -> dict[str, dict]:
    all_results = _collect_results(per_branch, max_pages, timeout)
    summaries = {}
    global_hashes: set[str] = set()
    global_dhashes: list[str] = []
    for branch, cfg in BRANCHES.items():
        branch_dir = OUT / branch
        branch_dir.mkdir(parents=True, exist_ok=True)
        _write_branch_readme(branch_dir, branch)
        manifest_path = branch_dir / "manifest.yaml"
        manifest = _load_manifest(manifest_path, branch)
        existing = manifest["candidates"]
        existing_hashes = {
            row.get("sha256_original") for row in existing if row.get("sha256_original")
        }
        existing_dhashes = [row.get("dhash") for row in existing if row.get("dhash")]
        global_hashes.update(existing_hashes)
        global_dhashes.extend(existing_dhashes)

        accepted = []
        candidates = all_results[branch][: per_branch * 6]
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            futures = {pool.submit(_download_one, item, timeout): item for item in candidates}
            for future in concurrent.futures.as_completed(futures):
                if len(existing) + len(accepted) >= per_branch:
                    future.cancel()
                    continue
                source = futures[future]
                try:
                    row = future.result()
                except Exception as exc:
                    print(
                        f"SKIP  {branch}: {type(exc).__name__}: {exc} / {source['image_url']}",
                        file=sys.stderr,
                    )
                    continue
                if row["sha256_original"] in global_hashes or row["sha256_original"] in existing_hashes:
                    continue
                if any(_hamming(row["dhash"], old) <= 4 for old in existing_dhashes + global_dhashes):
                    continue
                filename = _safe_slug(row)
                target = branch_dir / filename
                target.write_bytes(row.pop("_stored_bytes"))
                global_hashes.add(row["sha256_original"])
                global_dhashes.append(row["dhash"])
                existing_hashes.add(row["sha256_original"])
                existing_dhashes.append(row["dhash"])
                row.update(
                    id=f"C-{cfg['prefix'].upper()}-{target.stem.rsplit('-', 1)[-1]}",
                    file=target.relative_to(ROOT).as_posix(),
                    status="candidate_only",
                    licence_status="unknown",
                    publishable=False,
                    reviewed_visually=False,
                )
                accepted.append(row)
                # Persist progress: a long run that is killed must not lose the
                # metadata (and therefore the provenance) of images already on disk.
                if len(accepted) % 10 == 0:
                    manifest.update(
                        generated_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                        count=len(existing) + len(accepted),
                        candidates=existing + accepted,
                    )
                    manifest_path.write_text(
                        yaml.safe_dump(manifest, allow_unicode=True, sort_keys=False),
                        encoding="utf-8",
                    )
                print(
                    f"OK    {branch} {len(existing) + len(accepted):02d}/{per_branch} "
                    f"{row['width']}x{row['height']} {row['title'][:60]}"
                )

        rows = existing + accepted
        rows.sort(key=lambda row: row["id"])
        manifest.update(
            generated_at=dt.datetime.now(dt.timezone.utc).isoformat(),
            count=len(rows),
            candidates=rows,
        )
        manifest_path.write_text(
            yaml.safe_dump(manifest, allow_unicode=True, sort_keys=False), encoding="utf-8"
        )
        summaries[branch] = {
            "total": len(rows),
            "new": len(accepted),
            "explicit_branch_metadata": sum(
                row.get("attribution") == "explicit_branch_metadata" for row in rows
            ),
            "query_only": sum(row.get("attribution") == "query_only" for row in rows),
            "manifest": manifest_path.relative_to(ROOT).as_posix(),
        }
    return summaries


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--per-branch", type=int, default=50)
    parser.add_argument("--max-pages", type=int, default=2)
    parser.add_argument("--timeout", type=int, default=25)
    args = parser.parse_args()
    if args.per_branch < 1:
        parser.error("--per-branch must be positive")
    summaries = collect(args.per_branch, args.max_pages, args.timeout)
    (OUT / "index.yaml").write_text(
        yaml.safe_dump(
            {
                "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
                "status": "candidate_only",
                "warning": "Web candidates are leads, not evidence. Verify branch, rights and viewpoint before creating E-P cards.",
                "branches": summaries,
            },
            allow_unicode=True,
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    print(json.dumps(summaries, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
