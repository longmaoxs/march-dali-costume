#!/usr/bin/env python3
"""把检索到的图片直链落成 candidates.jsonl。

三种输入：
  --html page.html     保存下来的搜索结果页（解析 murl / data-src / img src）
  --json urls.json     浏览器脚本 extract_image_urls.js 返回的数组
  --url  "https://..." 单条或多条直链（可重复）

用法:
  python collect_images.py --branch <支系代码> --query "<查询词>" --html page.html --out candidates.jsonl
  python collect_images.py --branch <支系代码> --query "..." --json urls.json --out candidates.jsonl
"""
import argparse, html, json, re, sys

BAD = re.compile(r"(logo|icon|sprite|\.svg|avatar|emoji)", re.I)

def from_html(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    out = []
    for pat in [r'murl&quot;:&quot;(https?://[^&]+?)&quot;',
                r'"murl":"(https?://[^"]+?)"',
                r'data-src="(https?://[^"]+?)"',
                r'<img[^>]+src="(https?://[^"]+?)"']:
        out += [html.unescape(x) for x in re.findall(pat, raw)]
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--branch", required=True)
    ap.add_argument("--query", default="")
    ap.add_argument("--html", action="append", default=[])
    ap.add_argument("--json", action="append", default=[])
    ap.add_argument("--url", action="append", default=[])
    ap.add_argument("--out", default="candidates.jsonl")
    a = ap.parse_args()

    urls = list(a.url)
    for p in a.html:
        urls += from_html(p)
    for p in a.json:
        urls += json.load(open(p, encoding="utf-8"))

    seen, rows = set(), []
    for u in urls:
        if not u or u in seen or BAD.search(u):
            continue
        seen.add(u)
        rows.append({"branch": a.branch, "query": a.query, "image_url": u,
                     "title": "", "page_url": "", "sha256": ""})
    with open(a.out, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(rows)} urls -> {a.out}")
    if not rows:
        print("提示：搜索引擎多走 JS 渲染，直接抓 HTML 常为空；先用浏览器打开结果页，"
              "运行 extract_image_urls.js，再 --json 导入。", file=sys.stderr)

if __name__ == "__main__":
    main()
