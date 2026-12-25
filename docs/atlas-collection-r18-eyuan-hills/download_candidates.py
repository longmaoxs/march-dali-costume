#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R18 候选图下载 + 去重（旧账基线 + 本轮内部）。

输出 build/.../candidates/<id>.jpg、raw.jsonl（含 sha256/dhash/尺寸/url）
"""
import hashlib
import io
import json
import os
import sys
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BUILD = REPO.parent / "atlas-evidence-index" / "build" / "atlas-collection-r18-eyuan-hills"
OUT = BUILD / "candidates"
BASE = BUILD / "baseline.json"

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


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


PAGES = {
    "xishan": ("https://news.qingdaonews.com/wap/2023-11/15/content_23510105.htm",
               ["1526572", "1526573", "1526574", "1526575", "1526576", "1526577",
                "1526578", "1526579", "1526580", "1526581"]),
    "qiaohou": ("https://news.qingdaonews.com/wap/2023-11/15/content_23510102.htm",
                ["1526724", "1526725", "1526726", "1526727", "1526728", "1526729",
                 "1526730", "1526731", "1526732", "1526733"]),
}

DLZRM = {
    "fengyu_portrait": ("https://www.dlzrm.cn/daliwenl/2025/0408/45138.html", [
        "1744093503500438", "1744093504966862", "1744093504135307", "1744093505506725",
        "1744093505564598", "1744093506176551", "1744093506429908", "1744093507934145",
        "1744093507123564", "1744093508304642", "1744093508896889", "1744093509196226",
        "1744093509992440", "1744093510211965", "1744093511796556", "1744093511303177",
        "1744093512537705", "1744093512313389", "1744093513870041", "1744093514975533",
        "1744093515189443", "1744093516438108", "1744093516688644", "1744093517475704",
    ]),
    "taiping": ("https://www.dlzrm.cn/daliwenl/2026/0810/81301.html", [
        "1786348253776284", "1786348254596502", "1786348254286463", "1786348254741854",
        "1786348255432114", "1786348255531332", "1786348256220399", "1786348256150990",
        "1786348257603812",
    ]),
    "yuansheng_museum": ("https://www.dlzrm.cn/daliwenl/2025/0312/43485.html", [
        "1741745662775356", "1741745663201027", "1741745663926296", "1741745663621091",
        "1741745664583082", "1741745664456290", "1741745665668703", "1741745665359732",
        "1741745666201302", "1741745666733997", "1741745666352293", "1741745667859696",
        "1741745667809346", "1741745668868396", "1741745668735811", "1741745668747964",
    ]),
}

YUNNAN = {
    "fengyu_costume": ("https://m.yunnan.cn/system/2024/10/10/033260639.shtml", [
        "202410091938039658", "202410091938047776", "202410091938048758", "202410091938056635",
        "202410091938075613", "202410091938076972", "202410091938072690", "202410091938082425",
        "202410091938088816", "202410091938107004", "202410091938103864", "202410091938107042",
        "202410091938124753",
    ]),
}


def build_manifest():
    items = []
    for key, (page, ids) in PAGES.items():
        for i, n in enumerate(ids):
            ext = "png" if key == "qiaohou" else "jpg"
            suf = "_2048x2048.png" if key == "qiaohou" else ".jpg"
            url = f"https://www.kunming.cn/news/upload/resources/image/2023/11/10/{n}{suf}"
            items.append({"id": f"{key}-{i+1:02d}", "page": key, "page_url": page, "url": url})
    for key, (page, ids) in DLZRM.items():
        for i, n in enumerate(ids):
            items.append({"id": f"{key}-{i+1:02d}", "page": key, "page_url": page,
                          "url": f"https://upload.dlzrm.cn/1/2025/0408/{n}.jpg" if key == "fengyu_portrait"
                          else f"https://upload.dlzrm.cn/1/2026/0810/{n}.jpg" if key == "taiping"
                          else f"https://upload.dlzrm.cn/1/2025/0312/{n}.jpg"})
    for i, n in enumerate(YUNNAN["fengyu_costume"][1]):
        items.append({"id": f"fengyu_costume-{i+1:02d}", "page": "fengyu_costume",
                      "page_url": YUNNAN["fengyu_costume"][0],
                      "url": f"http://img-issue.yunnan.cn/uploadfile/test/2024/1009/{n}.jpg"})
    # 单图页
    items.append({"id": "fenghuangmao-01", "page": "fenghuangmao",
                  "page_url": "http://www.eryuan.gov.cn/eyxrmzf/c102744/pc/content/1988831137840074752/content_1988831137840074752.html",
                  "url": "http://www.eryuan.gov.cn/eyxrmzf/c102744/1988831137840074752/h7XY6NKr.jpg"})
    items.append({"id": "fenghuangmao-02", "page": "fenghuangmao",
                  "page_url": "http://www.eryuan.gov.cn/eyxrmzf/c102744/pc/content/1988831137840074752/content_1988831137840074752.html",
                  "url": "http://www.eryuan.gov.cn/eyxrmzf/c102744/1988831137840074752/toDijLAo.jpg"})
    items.append({"id": "fenghuangmao-03", "page": "fenghuangmao",
                  "page_url": "http://www.eryuan.gov.cn/eyxrmzf/c102744/pc/content/1988831137840074752/content_1988831137840074752.html",
                  "url": "http://www.eryuan.gov.cn/eyxrmzf/c102744/1988831137840074752/1GPCmQa7.jpg"})
    items.append({"id": "xinhua_tianjiale-01", "page": "xinhua_tianjiale",
                  "page_url": "http://www.yn.xinhuanet.com/20250410/3e709d4ecce1434ba2f78db41d636e7a/c.html",
                  "url": "http://yn.news.cn/20250410/3e709d4ecce1434ba2f78db41d636e7a/202504103e709d4ecce1434ba2f78db41d636e7a_20250410d49d2d52c9d94707ad10b50e7bc47bf7.jpg"})
    for i in range(7):
        items.append({"id": f"niujie_market-{i+1:02d}", "page": "niujie_market",
                      "page_url": "https://m.kunming.cn/news/c/2026-11-16/14086894.shtml",
                      "url": f"https://www.kunming.cn/news/upload/resources/image/2026/11/16/{2195299+i}.png"})
    items.append({"id": "huobajie-01", "page": "huobajie",
                  "page_url": "https://m.yunnan.cn/system/2025/07/21/033552269.shtml",
                  "url": "https://m.yunnan.cn/pic/003/072/250/00307225053_768b79d2.jpg"})
    return items


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASE.read_text()) if BASE.exists() else {"sha256": [], "dhash": [], "urls": []}
    base_sha = set(base["sha256"])
    # 旧账里 0000000000000000 是占位值，不参与相似度比较，避免全零误判
    base_dhash = [d for d in base["dhash"] if d not in ("0000000000000000", "ffffffffffffffff")]
    base_urls = set(base["urls"])

    manifest = build_manifest()
    (BUILD / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")

    rows = []
    for it in manifest:
        path = OUT / f"{it['id']}.jpg"
        rec = dict(it)
        try:
            if not path.exists():
                req = urllib.request.Request(it["url"], headers={"User-Agent": UA, "Referer": it["page_url"]})
                raw = urllib.request.urlopen(req, timeout=45).read()
                img = Image.open(io.BytesIO(raw))
                img.load()
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                img.save(path, quality=92)
                rec["bytes"] = len(raw)
            img = Image.open(path)
            data = path.read_bytes()
            rec["sha256"] = hashlib.sha256(data).hexdigest()
            rec["dhash"] = dhash(img)
            rec["w"], rec["h"] = img.size
            rec["sha_hit"] = rec["sha256"] in base_sha
            rec["dhash_near"] = min([ham(rec["dhash"], d) for d in base_dhash], default=99)
            rec["ok"] = True
        except Exception as e:
            rec["ok"] = False
            rec["error"] = repr(e)
        rows.append(rec)
        print(rec["id"], rec.get("w"), rec.get("h"), rec.get("sha_hit"), rec.get("dhash_near"), rec.get("error", ""))

    # 本轮内部去重
    for i, a in enumerate(rows):
        a["dup_round"] = ""
        if not a.get("ok"):
            continue
        for b in rows[:i]:
            if b.get("ok") and b.get("sha256") == a["sha256"]:
                a["dup_round"] = b["id"]
                break
        if not a["dup_round"]:
            for b in rows[:i]:
                if b.get("ok") and ham(a["dhash"], b["dhash"]) <= 4:
                    a["dup_round"] = b["id"] + f"~h{ham(a['dhash'], b['dhash'])}"
                    break

    with open(BUILD / "raw.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    ok = [r for r in rows if r.get("ok")]
    print(f"total={len(rows)} ok={len(ok)} dup_old={sum(1 for r in ok if r.get('sha_hit'))} "
          f"near_old={sum(1 for r in ok if r.get('dhash_near', 99) <= 6)} "
          f"dup_round={sum(1 for r in ok if r.get('dup_round'))}")


if __name__ == "__main__":
    main()
