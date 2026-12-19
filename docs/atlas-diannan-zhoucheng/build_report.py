"""Build and verify the offline research report from already acquired local images."""
import base64
import csv
import hashlib
import re
from collections import Counter
from html import escape
from html.parser import HTMLParser
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
DOCS = Path(__file__).resolve().parent
BUILD = ROOT / "build/atlas-diannan-zhoucheng"
STOCK = ROOT / "build/atlas-existing-review/origin"
LOCAL = {
    "old-115": ROOT / "01-evidence/photos/heqing-diannan/d01-four-women-full.jpg",
    "old-205": STOCK / "D043.jpg",
    "old-210": STOCK / "D111.jpg",
}


def records(path, delimiter=","):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter=delimiter))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "img":
            image_id = attrs["id"]
            assert image_id not in self.images
            assert attrs["alt"]
            self.images[image_id] = digest(base64.b64decode(attrs["src"].split(",", 1)[1], validate=True))
        if tag in {"script", "iframe", "link", "video", "audio"}:
            raise ValueError(f"Unexpected tag {tag}")


def main():
    source_pages = {row["id"]: row for row in records(DOCS / "sources.tsv", "\t")}
    rows = records(DOCS / "figures.tsv", "\t")
    fetch = {
        row["id"]: row
        for path in sorted(BUILD.glob("fetch*.csv"))
        for row in records(path)
        if row["width"]
    }
    match_data = {row["id"]: row for row in records(BUILD / "matches.csv")}
    prior_docs = {
        row["record_id"]: row["media_url"]
        for row in records(ROOT / "docs/atlas-existing-review/evidence.csv")
    }
    figures = []
    metadata = []
    expected = {}
    for row in rows:
        key = row["id"]
        source = source_pages[row["source"]]
        page = source["page"]
        file = LOCAL.get(key, BUILD / "originals" / key)
        media = fetch.get(key, {}).get("url", "")
        if key == "old-115":
            page = "https://m.163.com/dy/article/H8G65HK10534EACN.html"
        if key in ("old-205", "old-210"):
            media = prior_docs[f"AF-{key.split('-')[1]}"]
        raw = file.read_bytes()
        sha = digest(raw)
        with Image.open(file) as im:
            im.load()
            width, height = im.size
            mime = Image.MIME[im.format]
        expected[key] = sha
        matches = match_data.get(key, {})
        if matches and matches["sha256"] != sha:
            raise ValueError(f"Outdated deduplication result for {key}")
        metadata.append({
            **row, "family": source["family"], "source_page": page, "media_url": media,
            "path": str(file.relative_to(ROOT)), "sha256": sha,
            "width": width, "height": height, "exact_baseline": matches.get("exact", ""),
            "near_baseline_candidates": matches.get("nearest_candidates", ""),
            "net_frames": int(row["decision"] in {"新研究", "旁支新参考"}),
            "strict": 0, "publishable": 0, "portrait_rights": "未证／器物不适用",
        })
        safe = {name: escape(value) for name, value in row.items()}
        payload = base64.b64encode(raw).decode("ascii")
        figures.append(f"""<figure><img id="{safe['id']}" src="data:{mime};base64,{payload}"
          alt="{safe['subject']}，{safe['view']}" width="{width}" height="{height}">
          <figcaption><h3>{safe['id']} · {safe['subject']}</h3>
          <p>{safe['scope']} · {safe['view']} · {width} × {height} · {safe['decision']}</p>
          <p>{safe['locator']}。{safe['visible']}。</p><p>{safe['limits']}。</p>
          <p>{escape(page)}</p></figcaption></figure>""")
    summary = Counter(row["decision"] for row in rows)
    assert len(expected) == len(rows)
    assert sum(item["net_frames"] for item in metadata) == 29
    assert summary["新研究"] == 23
    assert all(not row["exact_baseline"] for row in metadata if row["net_frames"])
    with (DOCS / "image-delta.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=metadata[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(metadata)
    notes = escape((DOCS / "README.md").read_text(encoding="utf-8"))
    route = escape((DOCS / "search.md").read_text(encoding="utf-8"))
    verification = BUILD / "embedding-verification.txt"
    body = f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
      <title>甸南与周城实物补采 · 内部研究</title>
      <style>
      *{{box-sizing:border-box}} body{{margin:0;background:#f4f2eb;color:#252823;font:16px/1.6 system-ui,sans-serif}}
      main{{max-width:1250px;margin:auto;padding:clamp(12px,4vw,44px)}}
      h1,h2,h3,p{{margin:0 0 12px}} h1{{line-height:1.2}} .status{{margin-bottom:24px}}
      .gallery{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:16px}}
      figure,details{{margin:0;background:white;border:1px solid #d6d6ce;border-radius:10px;overflow:hidden}}
      figure img{{display:block;width:100%;height:310px;object-fit:contain;background:#eae9e4}}
      figcaption,details{{padding:14px;overflow-wrap:anywhere}} summary{{cursor:pointer}} pre{{white-space:pre-wrap;font:inherit}}
      </style><main><h1>甸南与周城实物补采</h1>
      <p class="status">内部研究。主任务净增 23 个画面，旁支对照 6 个画面。严格与授权各 0。</p>
      <details><summary>结论、历史文献、出处和检索断点</summary><pre>{notes}\n{route}</pre></details>
      <h2>逐幅刊载原件与核验结论</h2><div class="gallery">{''.join(figures)}</div></main></html>"""
    report = BUILD / "research-report.html"
    report.write_text(body, encoding="utf-8")
    parser = Images()
    parser.feed(report.read_text(encoding="utf-8"))
    assert parser.images == expected
    verification.write_text(
        f"嵌入文件 SHA-256 全部匹配，图像逐件解码 {len(expected)} / {len(expected)}。\n"
        f"报告 SHA-256 {digest(report.read_bytes())}\n", encoding="utf-8",
    )
    print(f"Verified {len(expected)} embedded images")


if __name__ == "__main__":
    main()
