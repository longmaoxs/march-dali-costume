#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""页面抓取 + 图片头部像素探测（只读元数据，不落原图）。

用法：
  python3 src/probe.py page <url>              # 输出页面正文段落与 img 清单
  python3 src/probe.py dims <image_url> [...]  # 读头 96KB 解出宽高

纪律：图片只读文件头（PNG IHDR / JPEG SOFn / WebP VP8X），不落盘、不保存原图，
      以便在"只登记链接与原图注"的前提下判定短边像素。
"""
import io
import re
import struct
import sys
import urllib.request
import urllib.parse

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}

HEAD_BYTES = 98432


def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.geturl(), r.read(), dict(r.headers)


def parse_png(b):
    if len(b) >= 24 and b[:8] == b"\x89PNG\r\n\x1a\n" and b[12:16] == b"IHDR":
        w, h = struct.unpack(">II", b[16:24])
        return w, h


def parse_jpeg(b):
    i = 2
    n = len(b)
    while i + 9 < n:
        if b[i] != 0xFF:
            i += 1
            continue
        m = b[i + 1]
        if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
            i += 2
            continue
        if m == 0xD9:
            break
        seglen = struct.unpack(">H", b[i + 2:i + 4])[0]
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            return w, h
        i += 2 + seglen
    return None


def parse_gif(b):
    if b[:6] in (b"GIF87a", b"GIF89a") and len(b) >= 10:
        w, h = struct.unpack("<HH", b[6:10])
        return w, h


def parse_webp(b):
    if b[:4] != b"RIFF" or b[8:12] != b"WEBP":
        return None
    chunk = b[12:16]
    if chunk == b"VP8X" and len(b) >= 30:
        w = int.from_bytes(b[24:27], "little") + 1
        h = int.from_bytes(b[27:30], "little") + 1
        return w, h
    if chunk == b"VP8 " and len(b) >= 30:
        w = struct.unpack("<H", b[26:28])[0] & 0x3FFF
        h = struct.unpack("<H", b[28:30])[0] & 0x3FFF
        return w, h
    if chunk == b"VP8L" and len(b) >= 25:
        bits = b[21:25]
        w = 1 + (((bits[1] & 0x3F) << 8) | bits[0])
        h = 1 + (((bits[3] & 0xF) << 10) | (bits[2] << 2) | ((bits[1] & 0xC0) >> 6))
        return w, h


def dims(url, timeout=25):
    req = urllib.request.Request(url, headers=dict(UA, Range=f"bytes=0-{HEAD_BYTES}"))
    with urllib.request.urlopen(req, timeout=timeout) as r:
        b = r.read(HEAD_BYTES + 1)
    for fn in (parse_png, parse_jpeg, parse_webp, parse_gif):
        try:
            got = fn(b)
        except Exception:
            got = None
        if got:
            return got
    return None


def page(url):
    status, final, body, headers = fetch(url)
    enc = "utf-8"
    m = re.search(rb'charset=([\w\-]+)', body[:4000], re.I)
    if m:
        enc = m.group(1).decode()
    txt = body.decode(enc, "ignore")
    # 图片清单：src / 声明宽高 / alt
    imgs = []
    for m in re.finditer(r"<img[^>]*>", txt, re.I):
        tag = m.group(0)
        src = re.search(r'src\s*=\s*["\']([^"\']+)', tag, re.I)
        if not src:
            continue
        s = urllib.parse.urljoin(final, src.group(1))
        w = re.search(r'width\s*=\s*["\']?([0-9]{2,5})', tag, re.I)
        h = re.search(r'height\s*=\s*["\']?([0-9]{2,5})', tag, re.I)
        alt = re.search(r'alt\s*=\s*["\']([^"\']*)', tag, re.I)
        imgs.append((s, (w.group(1) if w else ""), (h.group(1) if h else ""),
                     (alt.group(1) if alt else "")))
    # 正文：去标签，保留段落
    body_html = re.sub(r"<(script|style)[\s\S]*?</\1>", " ", txt, flags=re.I)
    paras = []
    for m in re.finditer(r"<p[^>]*>([\s\S]*?)</p>|<!--[\s\S]*?-->", body_html, re.I):
        seg = m.group(1) or ""
        seg = re.sub(r"<[^>]+>", "", seg)
        seg = re.sub(r"&nbsp;|&#160;", " ", seg)
        seg = re.sub(r"\s+", " ", seg).strip()
        if len(seg) >= 2:
            paras.append(seg)
    print("STATUS", status)
    print("FINAL", final)
    print("TITLE", re.search(r"<title>([\s\S]*?)</title>", txt, re.I).group(1).strip() if re.search(r"<title>", txt, re.I) else "")
    print("=== PARAS ===")
    for p in paras:
        print(p)
    print("=== IMGS ===")
    for s, w, h, alt in imgs:
        print(f"{w}x{h}\t{alt}\t{s}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "dims":
        for u in sys.argv[2:]:
            try:
                d = dims(u)
            except Exception as e:
                d = f"ERR {type(e).__name__}: {e}"
            if isinstance(d, tuple):
                w, h = d
                print(f"{w}x{h}\tshort={min(w,h)}\t{u}")
            else:
                print(f"{d}\t{u}")
    else:
        page(sys.argv[2])
