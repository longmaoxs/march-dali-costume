#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 剑川格位补采：按页取正文图 → 存正文图文序列 → 下载 → SHA/dHash → 旧账去重。

不登录、不绕墙，只取公开页正文 img。
输出：
  build/atlas-collection-r20-jianchuan-gaps/pages/<fam>.txt   图注-图片顺序
  build/atlas-collection-r20-jianchuan-gaps/cand/<fam>-NN.jpg
  build/atlas-collection-r20-jianchuan-gaps/raw.jsonl
"""
import hashlib
import io
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BUILD = REPO / "build" / "atlas-collection-r20-jianchuan-gaps"
OUT = BUILD / "cand"
PAGES_DIR = BUILD / "pages"

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

PAGES = [
    # 沙溪镇（新华社影像志：寺登／石龙／北龙／华龙，图注点名到村）
    ("F21-01", "https://news.qq.com/rain/a/20250427A037SV00"),
    # 乔琦《白族群像》三河村喜鹊装、炼坪村、向湖村
    ("F21-02", "https://m.sohu.com/a/104199731_100650/"),
    # 剑川白族服饰面面观（米子坪山花服、三河少女／中老年）
    ("F21-03", "http://blog.sina.com.cn/s/blog_998426d50102wiwh.html"),
    # 石龙村 乡村旅游（大理文旅）
    ("F21-04", "http://m.toutiao.com/group/6899046390161474052/"),
    # 人民画报 石龙
    ("F21-05", "http://www.rmhb.com.cn/yszg/yssy/202012/t20201228_800231174.html"),
    # 大理日报 弥沙乡街天
    ("F21-06", "https://dalidaily.dlzrm.cn/pad/202507/02/content_71435.html"),
    # 大理日报 石宝山非遗进景区（石龙村传承人）
    ("F21-07", "https://dalidaily.dlzrm.cn/pad/202508/08/content_72607.html"),
    # 大理日报 石宝山歌会
    ("F21-08", "https://dalidaily.dlzrm.cn/pad/202509/11/content_73872.html"),
    # 大理日报 李兆元（石龙村）
    ("F21-09", "https://dalidaily.dlzrm.cn/pad/202508/07/content_72579.html"),
    # 大理旅游网 白族服饰（三河群像）
    ("F21-10", "https://www.dalitravel.cn/content/read/353.html"),
    # 甸南天马村娃娃街
    ("F21-11", "https://www.dlzrm.cn/daliwenl/2025/0710/50915.html"),
    # 孝感博物馆 剑川三河少女服 展陈
    ("F21-12", "https://whhly.xiaogan.gov.cn/ywgz/wh/202405/t20240517_210470.shtml"),
    # 剑川火把节（大理发布）
    ("F21-13", "http://m.toutiao.com/group/7528684192759169588/"),
    # 金华镇概况
    ("F21-14", "https://www.jianchuan.gov.cn/jcxrmzf/c102333/pc/content/1984050096646492160/content_1984050096646492160.html"),
]

BAD_PAT = re.compile(
    r"(logo|icon|qrcode|qr_|erweima|share|weixin|weibo|avatar|/ad/|banner|"
    r"spacer|blank|grey\.|loading|default|/static/|emoji|/face/)", re.I)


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


def parse_page(html, page):
    """返回 [(img_url, 其后紧跟的文本)]，同时返回全序列文本。"""
    html = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S | re.I)
    parts = re.split(r"(<img\b[^>]*>)", html, flags=re.I)
    seq, imgs = [], []
    for p in parts:
        if p.lower().startswith("<img"):
            src = ""
            for attr in ("src", "data-src", "data-original", "data-lazy-src", "data-url",
                         "data-original-src"):
                mm = re.search(attr + r'=["\']([^"\']+)', p, re.I)
                if mm:
                    src = mm.group(1)
                    break
            if not src:
                continue
            if src.startswith("//"):
                src = "https:" + src
            elif src.startswith("/"):
                u = urllib.parse.urlsplit(page)
                src = f"{u.scheme}://{u.netloc}" + src
            elif not src.startswith("http"):
                src = urllib.parse.urljoin(page, src)
            if BAD_PAT.search(src):
                continue
            imgs.append({"url": src, "after": ""})
            seq.append(f"\n[IMG {len(imgs):02d}] {src}\n")
        else:
            t = re.sub(r"<[^>]+>", "\n", p)
            t = re.sub(r"[ \t\u00a0]+", " ", t)
            t = re.sub(r"\n\s*\n+", "\n", t).strip()
            if t:
                if imgs:
                    imgs[-1]["after"] = (imgs[-1]["after"] + " " + t).strip()[:400]
                seq.append(t + "\n")
    return imgs, "".join(seq)


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    OUT.mkdir(parents=True, exist_ok=True)
    PAGES_DIR.mkdir(parents=True, exist_ok=True)
    base = json.loads((BUILD / "baseline.json").read_text())
    base_sha = set(base["sha256"])
    base_dh = [d for d in base["dhash"] if d not in ("0000000000000000", "ffffffffffffffff")]
    base_urls = set(base["urls"])

    rows = []
    for fam, page in PAGES:
        if only and only != fam:
            continue
        try:
            raw, _ = get(page)
            html = decode(raw)
        except Exception as e:
            print(f"{fam} PAGE FAIL {e!r}")
            rows.append({"family_id": fam, "page": page, "ok": False, "error": f"page: {e!r}"})
            continue
        imgs, seq = parse_page(html, page)
        (PAGES_DIR / f"{fam}.txt").write_text(f"### {page}\n\n{seq}", encoding="utf-8")
        print(f"{fam} imgs={len(imgs)} {page}")
        for i, it in enumerate(imgs):
            cid = f"{fam}-{i+1:02d}"
            rec = {"cid": cid, "family_id": fam, "page": page, "url": it["url"],
                   "caption_after": it["after"]}
            path = OUT / f"{cid}.jpg"
            try:
                if not (path.exists() and path.stat().st_size > 1000):
                    data, _ = get(it["url"], referer=page)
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
                rec["url_hit"] = (urllib.parse.urlsplit(it["url"]).netloc +
                                  urllib.parse.urlsplit(it["url"]).path) in base_urls
                rec["dhash_near"] = min([ham(rec["dhash"], d) for d in base_dh], default=99)
                rec["ok"] = True
            except Exception as e:
                rec["ok"] = False
                rec["error"] = repr(e)
            rows.append(rec)
            if rec.get("ok"):
                print(f"  {cid} {rec['w']}x{rec['h']} sha_hit={rec['sha_hit']} "
                      f"near={rec['dhash_near']} cap={rec['caption_after'][:40]!r}")
            else:
                print(f"  {cid} FAIL {rec.get('error')}")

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

    raw_path = BUILD / "raw.jsonl"
    old = []
    if only and raw_path.exists():
        for line in raw_path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["family_id"] != only:
                old.append(r)
    with open(raw_path, "w", encoding="utf-8") as fh:
        for r in old + rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"total={len(rows)} ok={len(oks)} sha_hit={sum(1 for r in oks if r['sha_hit'])} "
          f"near<=4={sum(1 for r in oks if r['dhash_near'] <= 4)} "
          f"dup_in_round={sum(1 for r in oks if r['dup_in_round'])}")


if __name__ == "__main__":
    main()
