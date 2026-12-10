#!/usr/bin/env python3
"""复核缩略图墙：带编号、文件名，供留剔用。

用法: python make_contact_sheet.py <图片目录> --out review.jpg [--cols 5]
"""
import argparse, os, sys

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("需要 Pillow: pip install pillow")

EXTS = {".jpg", ".jpeg", ".png", ".webp"}
FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]

def _font(size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

def build_sheet(folder, out, cols=5, width=300):
    files = sorted(os.path.join(folder, n) for n in os.listdir(folder)
                   if os.path.splitext(n)[1].lower() in EXTS)
    if not files:
        return 0
    W, H, GAP, CAP = width, int(width * 1.35), 12, 44
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (W + GAP) + GAP, rows * (H + CAP) + GAP), (250, 246, 238))
    d = ImageDraw.Draw(sheet); f = _font(16)
    for i, p in enumerate(files):
        r, c = divmod(i, cols)
        x = GAP + c * (W + GAP); y = GAP + r * (H + CAP)
        try:
            im = Image.open(p).convert("RGB")
        except Exception:
            continue
        w, h = im.size; t = W / H
        if w / h > t:
            nw = int(h * t); im = im.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
        else:
            nh = int(w / t); im = im.crop((0, (h - nh) // 2, w, (h + nh) // 2))
        sheet.paste(im.resize((W, H), Image.LANCZOS), (x, y + 22))
        d.text((x, y), f"#{i+1}", font=f, fill=(30, 30, 30))
        d.text((x, y + H + 26), os.path.basename(p)[:40], font=f, fill=(90, 85, 80))
    sheet.save(out, quality=90)
    return len(files)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--out", default="review.jpg")
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--width", type=int, default=300)
    a = ap.parse_args()
    n = build_sheet(a.folder, a.out, a.cols, a.width)
    if not n:
        sys.exit("no images")
    print(f"{n} images -> {a.out}")

if __name__ == "__main__":
    main()
