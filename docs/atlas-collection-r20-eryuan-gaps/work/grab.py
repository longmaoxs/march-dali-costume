#!/usr/bin/env python3
"""Fetch a page, save HTML, extract image URLs (og/img/data-src/lazy/background), and text.

Usage:
  python3 grab.py page <url> <slug>
  python3 grab.py imgs <slug>      # list extracted image urls
  python3 grab.py text <slug> [n]  # first n chars of extracted text
"""
import sys, os, re, json, hashlib, urllib.request, urllib.parse, html as htmlmod

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "..", "raw")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def fetch(url, referer=None):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,image/*,*/*",
        **({"Referer": referer} if referer else {}),
    })
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read(), r.headers.get("Content-Type", ""), r.geturl()


def page(url, slug):
    os.makedirs(RAW, exist_ok=True)
    data, ctype, final = fetch(url)
    # charset
    head = data[:4000].decode("utf-8", "ignore")
    m = re.search(r'charset=["\']?([\w-]+)', head, re.I)
    enc = (m.group(1) if m else "utf-8")
    try:
        htm = data.decode(enc, "ignore")
    except LookupError:
        htm = data.decode("utf-8", "ignore")
    with open(os.path.join(RAW, slug + ".html"), "w", encoding="utf-8") as f:
        f.write(htm)
    with open(os.path.join(RAW, slug + ".url"), "w") as f:
        f.write(final)
    print(f"OK {slug} bytes={len(data)} ctype={ctype} final={final}")
    print(f"title={(re.search(r'<title>(.*?)</title>', htm, re.S|re.I).group(1).strip() if re.search(r'<title>(.*?)</title>', htm, re.S|re.I) else '')[:120]}")


def extract(htm, base):
    urls = []
    pats = [
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image',
        r'<img[^>]+(?:data-original|data-src|data-lazy-src|data-lazy|src)=["\']([^"\']+)',
        r'background-image\s*:\s*url\(["\']?([^"\')]+)',
        r'"(?:img|image|pic|url)"\s*:\s*"([^"]+\.(?:jpg|jpeg|png|webp)[^"]*)"',
    ]
    for p in pats:
        for m in re.findall(p, htm, re.I):
            urls.append(m)
    # de-dup preserving order
    seen, out = set(), []
    for u in urls:
        u = htmlmod.unescape(u).strip()
        if not u or u.startswith("data:"):
            continue
        if u.startswith("//"):
            u = "https:" + u
        u = urllib.parse.urljoin(base, u)
        if any(x in u.lower() for x in ("logo", "icon", "qrcode", "beian", "avatar", "spacer", ".gif")):
            continue
        if u in seen:
            continue
        seen.add(u)
        out.append(u)
    return out


def imgs(slug):
    p = os.path.join(RAW, slug + ".html")
    htm = open(p, encoding="utf-8").read()
    base = open(os.path.join(RAW, slug + ".url")).read().strip()
    out = extract(htm, base)
    json.dump(out, open(os.path.join(RAW, slug + ".imgs.json"), "w"), ensure_ascii=False, indent=1)
    print(f"{len(out)} images")
    for i, u in enumerate(out):
        print(i, u)


def text(slug, n=3000):
    p = os.path.join(RAW, slug + ".html")
    htm = open(p, encoding="utf-8").read()
    htm = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", htm, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", "\n", htm)
    t = htmlmod.unescape(t)
    t = re.sub(r"[ \t\r]+", " ", t)
    t = "\n".join(x.strip() for x in t.split("\n") if x.strip())
    print(t[:n])


def download(slug, idx, outname, referer=None):
    """download image idx from raw/<slug>.imgs.json"""
    lst = json.load(open(os.path.join(RAW, slug + ".imgs.json")))
    u = lst[idx]
    data, ctype, final = fetch(u, referer or open(os.path.join(RAW, slug + ".url")).read().strip())
    out = os.path.join(RAW, outname)
    open(out, "wb").write(data)
    print(f"{out} {len(data)}B {ctype} from={u}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "page":
        page(sys.argv[2], sys.argv[3])
    elif cmd == "imgs":
        imgs(sys.argv[2])
    elif cmd == "text":
        text(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3000)
    elif cmd == "dl":
        download(sys.argv[2], int(sys.argv[3]), sys.argv[4])
