#!/usr/bin/env python3
"""R20W 第二遍取图：按 DOM 顺序把「图—图注」成对取出（只处理图注紧跟其后的页面），
再判净新。用于风花雪月网三月街老照片（李志华摄）与春城文艺 1985 年前大理影像（林坚摄）。"""
import hashlib, html, io, json, os, re, urllib.parse, urllib.request
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
EV = os.path.join(HERE, "evidence")
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
BASE = json.load(open(os.path.join(HERE, "baseline.json"), encoding="utf-8"))
BASE_SHA, BASE_DH = BASE["sha256"], [(int(d), p) for d, p in BASE["dhash"]]


def get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.geturl(), r.read()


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


def pairs(url, base_filter):
    final, raw = get(url)
    s = raw.decode("utf-8", "ignore")
    toks = re.findall(r'(<img[^>]+src="([^"]+)"[^>]*>)|(<p[^>]*>[\s\S]*?</p>)', s)
    out, pending = [], []
    for a, src, para in toks:
        if src:
            u = urllib.parse.urljoin(final, src)
            if base_filter not in u:
                continue
            if re.search(r"(logo|qr|wechat|weibo|phone|share)", u, re.I):
                continue
            if "1743988840146657.png" in u:  # 站点懒加载占位图，尺寸 386x41
                continue
            pending.append(u)
            pending = pending[-3:]
        elif para:
            t = re.sub(r"<[^>]+>", "", para)
            t = html.unescape(t).strip()
            if pending and t and len(t) < 120:
                out.append((pending[-1], t))
                pending = []
    return out


def main():
    jobs = [
        ("W03", "https://www.dlzrm.cn/daliwenl/2025/0407/45052.html", "upload.dlzrm.cn"),
        ("W04", "http://wl.km.gov.cn/c/2018-09-20/2749321.shtml", "wl.km.gov.cn"),
    ]
    allrec = []
    for pid, url, flt in jobs:
        try:
            prs = pairs(url, flt)
        except Exception as e:
            print(pid, "PAIR FAIL", e)
            continue
        print(pid, "pairs:", len(prs))
        for i, (u, cap) in enumerate(prs, 1):
            rec = {"pid": pid, "i": i, "url": u, "caption": cap}
            try:
                _, raw = get(u)
                im = Image.open(io.BytesIO(raw))
                rec["size"] = "%dx%d" % im.size
                rec["bytes"] = len(raw)
                rec["sha"] = hashlib.sha256(raw).hexdigest()
                dh = dhash(im)
                rec["dist"], rec["near"] = nearest(dh)
                rec["sha_hit"] = BASE_SHA.get(rec["sha"])
                ext = ".png" if u.lower().endswith(".png") else ".jpg"
                name = "cand-%s-p%02d%s" % (pid, i, ext)
                rec["file"] = name
                with open(os.path.join(EV, name), "wb") as f:
                    f.write(raw)
            except Exception as e:
                rec["err"] = str(e)
            allrec.append(rec)
            print("  %02d %-58s %s dist=%s sha_hit=%s" % (i, cap[:40], rec.get("size"), rec.get("dist"), bool(rec.get("sha_hit"))))
    with open(os.path.join(HERE, "pairs.json"), "w", encoding="utf-8") as f:
        json.dump(allrec, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
