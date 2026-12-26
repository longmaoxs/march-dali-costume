#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 剑川格位补采（第二批：图床直连清单）。

Sohu / 新浪博客正文图走加密路径或占位域名，collect.py 取不到正文 img，
这里按已知图床地址直取（新浪 ww1.sinaimg.cn/large/<key>.jpg；搜狐图走检索索引缓存）。
输出与 collect.py 同构，追加进 build/.../raw.jsonl。
"""
import hashlib
import io
import json
from pathlib import Path

import urllib.request
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BUILD = REPO / "build" / "atlas-collection-r20-jianchuan-gaps"
OUT = BUILD / "cand"

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

SINA = "http://ww1.sinaimg.cn/large/"
BLOG = "http://blog.sina.com.cn/s/blog_998426d50102wiwh.html"

# (cid, url, 该图在原文中的位置说明)
ITEMS = [
    ("F21-16-01", SINA + "998426d5gw1f7e4ivogmlj20dw098diz.jpg", "沙溪米子坪“山花服” 图片1"),
    ("F21-16-02", SINA + "998426d5gw1f7e4hngkwgj20dw0980wu.jpg", "沙溪米子坪“山花服” 图片2"),
    ("F21-16-03", SINA + "998426d5gw1f7e4hus0klj20dw098adf.jpg", "沙溪米子坪“山花服” 帽饰“等尖等”"),
    ("F21-16-04", SINA + "998426d5gw1f7e4ja8b2rj20dw09877s.jpg", "剑川东山白族服饰 图片1"),
    ("F21-16-05", SINA + "998426d5gw1f7e4jfs3chj20dw0ah77o.jpg", "剑川东山白族服饰 图片2"),
    ("F21-16-06", SINA + "998426d5gw1f7e4jng70uj20dw099goz.jpg", "剑川东山白族服饰 图片3"),
    ("F21-16-07", SINA + "998426d5gw1f7e4jygs3kj20dw09njug.jpg", "三河白族少女服饰 图片1"),
    ("F21-16-08", SINA + "998426d5gw1f7e4o01eztj20dw07hmzj.jpg", "三河白族少女服饰 图片2"),
    ("F21-16-09", SINA + "998426d5gw1f7e4or4nzfj20dw098tbd.jpg", "三河白族少女服饰 帽饰"),
    ("F21-16-10", SINA + "998426d5gw1f7e4p1pznpj20dw09841l.jpg", "三河中老年妇女服饰 图片1"),
    ("F21-16-11", SINA + "998426d5gw1f7e4p9vyxzj20dw098tby.jpg", "三河中老年妇女服饰 图片2"),
    ("F21-16-12", SINA + "998426d5gw1f7e4pgy1gjj20dw098adb.jpg", "三河中老年妇女服饰 图片3"),
    ("F21-16-13", SINA + "998426d5gw1f7e4pnh29rj20dw098tbv.jpg", "坝区白族少女喜鹊服 图片1"),
    ("F21-16-14", SINA + "998426d5gw1f7e4q173yoj20dw098jum.jpg", "坝区白族少女喜鹊服 图片2"),
    ("F21-16-15", SINA + "998426d5gw1f7e4qonug2j20dw098n0l.jpg", "坝区白族女性服饰“衣子比袈” 图片1"),
    ("F21-16-16", SINA + "998426d5gw1f7e4qypqlhj20dw09877d.jpg", "坝区白族女性服饰“衣子比袈” 图片2"),
    ("F21-16-17", SINA + "998426d5gw1f7e4uer8uqj20dw0ku44q.jpg", "坝区“蓝天白云”装 图片1"),
    ("F21-16-18", SINA + "998426d5gw1f7e4upo4tdj20dw098n0o.jpg", "坝区“蓝天白云”装 图片2"),
    ("F21-16-19", SINA + "998426d5gw1f7e4uycwg0j20dw098q69.jpg", "儿童莲花帽／书生帽 图片1"),
    ("F21-16-20", SINA + "998426d5gw1f7e4v5vitrj20dw0kvgsc.jpg", "儿童莲花帽／书生帽 图片2"),
    # 搜狐《白族群像》三河村喜鹊装（原图直连 404，取检索索引缓存 600×399）
    ("F21-17-01", "https://aka.doubaocdn.com/l/wmGO2892wT", "剑川金华镇三河村 喜鹊装 群像（背视）"),
]


def get(url, referer=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": referer or url})
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.read()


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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    base = json.loads((BUILD / "baseline.json").read_text())
    base_sha = set(base["sha256"])
    base_dh = [d for d in base["dhash"] if d not in ("0000000000000000", "ffffffffffffffff")]

    rows = []
    for cid, url, note in ITEMS:
        fam = cid.rsplit("-", 1)[0]
        page = BLOG if fam == "F21-16" else "https://m.sohu.com/a/104199731_100650/"
        rec = {"cid": cid, "family_id": fam, "page": page, "url": url, "caption_after": note}
        path = OUT / f"{cid}.jpg"
        try:
            if not (path.exists() and path.stat().st_size > 1000):
                data = get(url, referer=page)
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
            rec["url_hit"] = False
            rec["dhash_near"] = min([ham(rec["dhash"], d) for d in base_dh], default=99)
            rec["ok"] = True
        except Exception as e:
            rec["ok"] = False
            rec["error"] = repr(e)
        rows.append(rec)
        if rec.get("ok"):
            print(f"  {cid} {rec['w']}x{rec['h']} sha_hit={rec['sha_hit']} near={rec['dhash_near']} {note}")
        else:
            print(f"  {cid} FAIL {rec.get('error')}")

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

    raw_path = BUILD / "raw.jsonl"
    old = [json.loads(l) for l in raw_path.read_text(encoding="utf-8").splitlines()
           if json.loads(l)["family_id"] not in ("F21-16", "F21-17")]
    with open(raw_path, "w", encoding="utf-8") as fh:
        for r in old + rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"total={len(rows)} ok={len(oks)}")


if __name__ == "__main__":
    main()
