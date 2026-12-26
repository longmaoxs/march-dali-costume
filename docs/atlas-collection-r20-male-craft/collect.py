#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R19 候选图采集：按页取正文图 → 下载 → SHA/dHash → 旧账去重。

不登录、不绕墙，只取公开页正文 img。
输出 build/atlas-collection-r20-male-craft/{candidates/, raw.jsonl}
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
BUILD = REPO / "build" / "atlas-collection-r20-male-craft"
OUT = BUILD / "candidates"

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

PAGES = [
    # 1 赶马人／盐帮背夫
    ("F20-01", "https://m.yunnan.cn/system/2022/09/27/032296180.shtml"),
    ("F20-02", "http://m.people.cn/n4/2022/0912/c1420-20266430.html"),
    # 2 工匠：木／石／银／陶
    ("F20-06", "https://www.dali.gov.cn/dlzrmzf/c101725/pc/content/1968887108138536960/content_1968887108138536960.html"),
    ("F20-07", "http://yn.people.com.cn/news/yunnan/n2/2022/0427/c403002-35243985.html"),
    ("F20-08", "https://k.sina.com.cn/article_2810373291_a782e4ab02002ii5x.html"),
    ("F20-09", "https://news.sina.cn/znl/2024-07-04/detail-incaxsxp8682139.d.html"),
    ("F20-10", "https://society.yunnan.cn/system/2024/10/21/033273140.shtml"),
    ("F20-11", "http://paper.people.com.cn/rmrb/html/2023-04/29/nw.D110000renmrb_20230429_1-07.htm"),
    ("F20-14", "https://m.jiemian.com/article/10187522.html"),
    ("F20-15", "http://www.rmzxw.com.cn/c/2025-11-10/3816711.shtml?n2m=1"),
    ("F20-16", "http://yn.people.com.cn/n2/2025/0609/c378439-41253368.html"),
    # 3 山区背运／采收
    ("F20-12", "https://dalidaily.dlzrm.cn/202509/15/content_73935.html"),
    # 4 渔民
    ("F20-03", "https://www.ztnews.net/article/show-477974.html"),
    ("F20-04", "https://view.inews.qq.com/a/20230923A08IUD00"),
    ("F20-05", "http://news.sina.com.cn/c/2011-10-24/070923351246.shtml"),
    # 5 老年男性
    ("F20-13", "http://mpre.lifeweek.com.cn/h5/article/detail?artId=2465"),
    # 第二批：补工匠与马帮
    ("F20-17", "http://yn.wenming.cn/2022gb/zsbb/dlz/202406/t20240625_6791462.html"),
    ("F20-18", "https://m.chinanews.com/wap/detail/chs/zw/9974412.shtml"),
    ("F20-19", "https://www.163.com/dy/article/J11D42700514DTKM.html"),
    ("F20-20", "http://www.rmhb.com.cn/yszg/yssy/202012/t20201228_800231184.html"),
    ("F20-21", "https://m.8264.com/findpost-5729341-92959349"),
    ("F20-22", "https://www.ls.gov.cn/2024/0625/42395.html"),
    ("F20-23", "https://m.yunnan.cn/system/2019/06/24/030306961.shtml"),
    ("F20-24", "https://www.sohu.com/a/209289100_750248"),
    ("F20-25", "https://view.inews.qq.com/k/20250423A06NDA00?no-redirect=1"),
    ("F20-26", "https://m.yunnan.cn/system/2026/01/09/033821655.shtml"),
    ("F20-27", "https://m.kunming.cn/news/c/2017-12-10/4874556.shtml"),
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
