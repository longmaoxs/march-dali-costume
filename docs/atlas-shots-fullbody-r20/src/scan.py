#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""页面扫描：抓页面 → 取 img → 探测原图头部像素 → 只留短边 ≥600 → 下缩略图到 /tmp。

用法： python3 src/scan.py <tag> <url> [<url> ...]
输出： /tmp/fbr20/<tag>/ 缩略图（宽 ≤420）+ /tmp/fbr20/<tag>/index.tsv
纪律：缩略图只用于构图判读，存 /tmp，不入库；原图不落盘，只读文件头。
"""
import os
import re
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from probe import dims, UA  # noqa: E402

from PIL import Image  # noqa: E402
import io  # noqa: E402

OUT = "/tmp/fbr20"


def get(url, timeout=25, head=False):
    req = urllib.request.Request(url, headers=dict(UA, Range="bytes=0-98432") if head else UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.geturl(), r.read()


def imgs_of(url):
    status, final, body = get(url)
    enc = "utf-8"
    m = re.search(rb'charset=([\w\-]+)', body[:4000], re.I)
    if m:
        enc = m.group(1).decode()
    txt = body.decode(enc, "ignore")
    # 正文段落，供人工核对题注（只打前 4000 字）
    out = []
    for m in re.finditer(r"<img[^>]*>", txt, re.I):
        tag = m.group(0)
        src = re.search(r'(?:data-original|data-src|data-mce-src|src)\s*=\s*["\']([^"\']+)', tag, re.I)
        if not src:
            continue
        s = src.group(1).strip()
        if s.startswith("data:"):
            continue
        s = urllib.parse.urljoin(final, s)
        # 网易/新浪等代理缩略图：?url=<原图>，解出原图地址（只读头部元数据）
        q = urllib.parse.urlparse(s)
        if q.query and "url=" in q.query:
            raw = urllib.parse.parse_qs(q.query).get("url", [""])[0]
            if raw:
                s = raw
        alt = re.search(r'alt\s*=\s*["\']([^"\']*)', tag, re.I)
        out.append((s, alt.group(1) if alt else ""))
    return status, final, out, txt


def main():
    tag = sys.argv[1]
    urls = sys.argv[2:]
    d = os.path.join(OUT, tag)
    os.makedirs(d, exist_ok=True)
    rows = []
    for u in urls:
        try:
            status, final, imgs, txt = imgs_of(u)
        except Exception as e:
            print("PAGE_ERR", u, type(e).__name__, e)
            continue
        print(f"# PAGE {status} {final} imgs={len(imgs)}")
        k = 0
        for s, alt in imgs:
            if not re.search(r"\.(jpe?g|png|webp)(\?|$)", s, re.I):
                continue
            try:
                wh = dims(s)
            except Exception as e:
                wh = None
            if not wh:
                continue
            w, h = wh
            if min(w, h) < 600:
                continue
            k += 1
            name = f"{tag}-{k:02d}.jpg"
            # 缩略图：读头里的字节通常不够解码，故此类图单独整取一次并立即缩到 ≤420 宽，不保存原图
            try:
                req = urllib.request.Request(s, headers=UA)
                with urllib.request.urlopen(req, timeout=30) as r:
                    raw = r.read()
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                im.thumbnail((420, 630))
                im.save(os.path.join(d, name), quality=82)
            except Exception as e:
                name = f"ERR:{type(e).__name__}"
            rows.append((name, f"{w}x{h}", min(w, h), alt.replace("\t", " "), s, final))
            print(f"{name}\t{w}x{h}\tshort={min(w,h)}\t{alt[:40]}\t{s}")
    with open(os.path.join(d, "index.tsv"), "w") as fh:
        fh.write("thumb\tpixels\tshort\talt\timg_url\tpage\n")
        for r in rows:
            fh.write("\t".join(str(x) for x in r) + "\n")


if __name__ == "__main__":
    main()
