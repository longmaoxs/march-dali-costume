#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R19 候选图采集：按页取正文图 → 下载 → SHA/dHash → 旧账去重。

不登录、不绕墙，只取公开页正文 img。
输出 build/atlas-collection-r19-male/{candidates/, raw.jsonl}
"""
import hashlib
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BUILD = REPO / "build" / "atlas-collection-r19-male"
OUT = BUILD / "candidates"

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

PAGES = [
    ("F19-01", "https://www.dali.gov.cn/dlzrmzf/c101707/pc/content/1968886854429282304/content_1968886854429282304.html"),
    ("F19-02", "http://union.china.com.cn/txt/2023-08/14/content_42481926.html"),
    ("F19-03", "https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886790038327296/content_1968886790038327296.html"),
    ("F19-04", "https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html"),
    ("F19-05", "https://www.ynnmuseum.cn/news/show-286.html"),
    ("F19-06", "http://ynscsp.cn/nd.jsp?fromColId=160&id=3477"),
    ("F19-07", "https://m.thepaper.cn/newsDetail_forward_34107494"),
    ("F19-08", "https://dct.yn.gov.cn/ztzl/2022n/zayn/202207/t20220720_1825109.html"),
    ("F19-09", "https://www.sohu.com/a/1090355872_121106902"),
    ("F19-10", "http://society-app.people.cn/n1/2025/0605/c1008-40494120.html"),
    ("F19-11", "http://news.qq.com/rain/a/20251031A0702600"),
    ("F19-12", "http://www.ce.cn/culture/gd/201810/16/t20181016_30534905.shtml"),
    ("F19-13", "http://news.qq.com/rain/a/20260506A06FN000"),
    ("F19-14", "https://news.cctv.com/2022/12/08/ARTIKpyX12U0CeFJFZPOl60E221208.shtml"),
    ("F19-15", "http://shuhua.gmw.cn/2026-11/26/content_39109301.htm"),
    ("F19-16", "http://news.qq.com/rain/a/20240612A0AEVM00"),
    ("F19-17", "https://www.sohu.com/a/61086908_376237"),
    ("F19-18", "https://m.kunming.cn/news/c/2017-12-10/4874556.shtml"),
    ("F19-19", "https://zgysyyw.shcmusic.edu.cn/2026/0227/c453a60482/page.htm"),
    ("F19-20", "http://m.daliwenlv.com/p/4029.html"),
    ("F19-21", "https://m.yunnan.cn/system/2026/10/19/034176650.shtml"),
    ("F19-22", "http://yn.people.com.cn/n2/2025/1009/c372453-41374212.html"),
    ("F19-25", "http://yn.xinhuanet.com/20260506/27e9d6e71ba8418e98fccbe2fc53395c/c.html"),
    ("F19-26", "http://www.yunnan.xinhua.org/20260915/ed00ea854f074126a8faab256363d3cf/c.html"),
]

BAD_PAT = re.compile(
    r"(logo|icon|qrcode|qr_|erweima|share|weixin|weibo|avatar|/ad/|banner|"
    r"public/|/images/public/|spacer|blank|grey\.|loading|default)", re.I)


def get(url, referer=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": referer or url})
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.read(), r.headers.get("Content-Type", "")


def decode(raw):
    enc = "utf-8"
    m = re.search(rb'charset=["\']?([\w-]+)', raw[:4000], re.I)
    if m:
        enc = m.group(1).decode("ascii", "ignore")
    if enc.lower() in ("gb2312", "gbk", "gb18030"):
        enc = "gb18030"
    return raw.decode(enc, "ignore")


def dhash(img, size=8):
    g = img.convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(g.getdata())
    bits = 0
    for row in range(size):
        for col in range(size):
            left = px[row * (size + 1) + col]
            right = px[row * (size + 1) + col + 1]
            bits = (bits << 1) | (1 if left > right else 0)
    return f"{bits:016x}"


def ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def extract_imgs(html, page):
    out = []
    for m in re.finditer(r"<img\b[^>]*>", html, re.I):
        tag = m.group(0)
        src = ""
        for attr in ("src", "data-src", "data-original", "data-lazy-src", "data-url"):
            mm = re.search(attr + r'=["\']([^"\']+)', tag, re.I)
            if mm:
                src = mm.group(1)
                break
        if not src:
            continue
        if src.startswith("//"):
            src = "http:" + src
        elif src.startswith("/"):
            u = urllib.parse.urlsplit(page)
            src = f"{u.scheme}://{u.netloc}" + src
        elif not src.startswith("http"):
            src = urllib.parse.urljoin(page, src)
        if BAD_PAT.search(src):
            continue
        out.append(src)
    # 去重保序
    seen, res = set(), []
    for s in out:
        if s not in seen:
            seen.add(s)
            res.append(s)
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    base = json.loads((BUILD / "baseline.json").read_text())
    base_sha = set(base["sha256"])
    base_dh = [d for d in base["dhash"] if d not in ("0000000000000000", "ffffffffffffffff")]
    base_urls = set(base["urls"])

    rows = []
    for fam, page in PAGES:
        try:
            raw, _ = get(page)
            html = decode(raw)
        except Exception as e:
            print(f"{fam} PAGE FAIL {e!r}")
            rows.append({"family_id": fam, "page": page, "ok": False, "error": f"page: {e!r}"})
            continue
        srcs = extract_imgs(html, page)
        print(f"{fam} imgs={len(srcs)} {page}")
        for i, src in enumerate(srcs):
            cid = f"{fam}-{i+1:02d}"
            rec = {"cid": cid, "family_id": fam, "page": page, "url": src}
            path = OUT / f"{cid}.jpg"
            try:
                if path.exists() and path.stat().st_size > 1000:
                    data = path.read_bytes()
                else:
                    data, ctype = get(src, referer=page)
                    if len(data) < 1500:
                        raise ValueError(f"too small {len(data)}")
                    img0 = Image.open(io.BytesIO(data))
                    img0.load()
                    if img0.mode in ("RGBA", "P", "LA"):
                        img0 = img0.convert("RGB")
                    img0.save(path, quality=94)
                img = Image.open(path)
                img.load()
                rec["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
                rec["dhash"] = dhash(img)
                rec["w"], rec["h"] = img.size
                rec["bytes"] = path.stat().st_size
                rec["sha_hit"] = rec["sha256"] in base_sha
                rec["url_hit"] = urllib.parse.urlsplit(src).netloc + urllib.parse.urlsplit(src).path in base_urls
                rec["dhash_near"] = min([ham(rec["dhash"], d) for d in base_dh], default=99)
                rec["ok"] = True
            except Exception as e:
                rec["ok"] = False
                rec["error"] = repr(e)
            rows.append(rec)
            if rec.get("ok"):
                print(f"  {cid} {rec['w']}x{rec['h']} sha_hit={rec['sha_hit']} near={rec['dhash_near']}")

    # 本轮内部去重
    oks = [r for r in rows if r.get("ok")]
    for i, a in enumerate(oks):
        a["dup_in_round"] = ""
        for b in oks[:i]:
            if b["sha256"] == a["sha256"]:
                a["dup_in_round"] = b["cid"]
                break
        if not a["dup_in_round"]:
            for b in oks[:i]:
                if ham(a["dhash"], b["dhash"]) <= 2:
                    a["dup_in_round"] = b["cid"] + f"~h{ham(a['dhash'], b['dhash'])}"
                    break

    with open(BUILD / "raw.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"total={len(rows)} ok={len(oks)} sha_hit={sum(1 for r in oks if r['sha_hit'])} "
          f"near<=4={sum(1 for r in oks if r['dhash_near'] <= 4)} "
          f"dup_in_round={sum(1 for r in oks if r['dup_in_round'])}")


if __name__ == "__main__":
    main()
