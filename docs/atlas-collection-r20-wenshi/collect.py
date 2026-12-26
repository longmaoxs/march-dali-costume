#!/usr/bin/env python3
"""R20W 取图：打开公开报道页 -> 抽正文图 -> 下载 -> 指纹 -> 与基线比净新。
不登录、不绕墙、不绕付费墙；失败一律记进 search-log 由主脚本汇总。"""
import hashlib, json, os, re, sys, urllib.request, urllib.parse
from PIL import Image
import io

HERE = os.path.dirname(os.path.abspath(__file__))
EV = os.path.join(HERE, "evidence")
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
BASE = json.load(open(os.path.join(HERE, "baseline.json"), encoding="utf-8"))
BASE_SHA = BASE["sha256"]
BASE_DH = [(int(d), p) for d, p in BASE["dhash"]]

PAGES = [
    ("W01", "新华网/云南日报《云南洱源：传承农耕文化 展示农业智慧》",
     "http://www.yn.xinhuanet.com/20250410/3e709d4ecce1434ba2f78db41d636e7a/c.html"),
    ("W02", "云南网《洱源县乡村博物馆：传承农耕文化 展示农业智慧》",
     "https://m.yunnan.cn/system/2025/04/10/033445005.shtml"),
    ("W03", "风花雪月网《那一年，坐船去赶月街……》（李志华 三月街老照片）",
     "https://www.dlzrm.cn/daliwenl/2025/0407/45052.html"),
    ("W04", "春城文艺《1985年前的大理影像记忆》（林坚 摄）",
     "http://wl.km.gov.cn/c/2018-09-20/2749321.shtml"),
    ("W05", "云南网《" + "阿夫甲" + "有真情 桑岭村有大美》（桑岭村乡愁馆）",
     "https://m.yunnan.cn/system/2026/04/28/033984134.shtml"),
]


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
        return r.geturl(), raw


def decode(raw, headers=None):
    for enc in ("utf-8", "gb18030", "gbk"):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode("utf-8", "ignore")


def img_urls(html, base_url):
    out = []
    for m in re.finditer(r'<img[^>]+src="([^"]+)"', html, re.I):
        u = urllib.parse.urljoin(base_url, m.group(1))
        if u.lower().split("?")[0].endswith((".jpg", ".jpeg", ".png", ".webp")):
            out.append(u)
    for m in re.finditer(r'<img[^>]+data-original="([^"]+)"', html, re.I):
        u = urllib.parse.urljoin(base_url, m.group(1))
        if u.lower().split("?")[0].endswith((".jpg", ".jpeg", ".png", ".webp")):
            out.append(u)
    seen, uniq = set(), []
    for u in out:
        if u not in seen:
            seen.add(u)
            uniq.append(u)
    return uniq


def dhash(img, size=8):
    img = img.convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(img.getdata())
    bits = 0
    for r in range(size):
        for c in range(size):
            bits = (bits << 1) | (1 if px[r * (size + 1) + c] < px[r * (size + 1) + c + 1] else 0)
    return bits


def nearest(dh):
    best = (99, None)
    for b, p in BASE_DH:
        d = bin(dh ^ b).count("1")
        if d < best[0]:
            best = (d, p)
    return best


def main():
    os.makedirs(EV, exist_ok=True)
    log, rows = [], []
    for pid, title, url in PAGES:
        rec = {"pid": pid, "title": title, "page": url, "status": "", "n_img": 0, "items": []}
        try:
            final, raw = fetch(url)
        except Exception as e:
            rec["status"] = "page_fail: %s" % e
            log.append(rec)
            print(pid, "PAGE FAIL", e)
            continue
        html = decode(raw)
        urls = img_urls(html, final)
        rec["n_img"] = len(urls)
        rec["final_url"] = final
        for i, u in enumerate(urls[:24], 1):
            try:
                fu, iraw = fetch(u, timeout=30)
            except Exception as e:
                rec["items"].append({"i": i, "url": u, "status": "img_fail: %s" % e})
                continue
            try:
                im = Image.open(io.BytesIO(iraw))
                w, h = im.size
                dh = dhash(im)
            except Exception as e:
                rec["items"].append({"i": i, "url": u, "status": "decode_fail: %s" % e})
                continue
            sha = hashlib.sha256(iraw).hexdigest()
            dist, near = nearest(dh)
            name = "cand-%s-%02d%s" % (pid, i, ".png" if u.lower().endswith(".png") else ".jpg")
            path = os.path.join(EV, name)
            with open(path, "wb") as f:
                f.write(iraw)
            rec["items"].append({"i": i, "url": u, "file": name, "size": "%dx%d" % (w, h),
                                 "bytes": len(iraw), "sha": sha,
                                 "sha_hit": BASE_SHA.get(sha), "near": near, "dist": dist})
        log.append(rec)
        print(pid, "ok", rec["n_img"], "imgs", len([x for x in rec["items"] if x.get("file")]), "saved")
    with open(os.path.join(HERE, "collect-log.json"), "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
