#!/usr/bin/env python3
"""结构骨架稿生成器：按 proportions 比值画正面结构线稿（不填色）。

用途：AI 生成无法稳定守住尺寸，改用「先画骨架（比例由代码保证）→ 再上色」。
用法: python system/tools/sketch.py 02-form/proportions/P-heqing-dianbei-girl.yaml out.png
"""
import sys, math, yaml
from PIL import Image, ImageDraw, ImageFont

def font(sz):
    for p in ("/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

def main():
    spec = yaml.safe_load(open(sys.argv[1], encoding="utf-8")) if len(sys.argv) > 1 else {}
    out = sys.argv[2] if len(sys.argv) > 2 else "02-form/drawing/_legacy/sketch.png"
    m = {x["key"]: x["ratio"] for x in (spec.get("measures") or [])}
    dp = spec.get("drawing_params") or {}

    W, Hc = 1000, 1500
    img = Image.new("RGB", (W, Hc), (247, 243, 233))
    d = ImageDraw.Draw(img)
    INK = (52, 58, 70); RED = (176, 42, 42); BLUE = (40, 62, 132); GREY = (150, 145, 132)
    f = font(17); fs = font(13)

    H = 132.0                       # 头宽基准单位（px）
    cx = W // 2
    head_top = 150
    head_h = 1.30 * H               # 头长
    body_top = head_top
    body_h = 7.30 * head_h

    # ---- 头 ----
    d.ellipse([cx-H/2, head_top, cx+H/2, head_top+head_h], outline=INK, width=2)
    jaw_y = head_top + head_h
    # ---- 红箍 ----
    band_h = m.get("band_height", 0.30) * H
    band_top = head_top + 0.30 * head_h
    d.rectangle([cx-H/2-2, band_top, cx+H/2+2, band_top+band_h], outline=RED, width=3)
    for i in range(9):              # 绕线横纹示意
        y = band_top + (i+1)*band_h/10
        d.line([cx-H/2-2, y, cx+H/2+2, y], fill=(220,170,170), width=1)
    # ---- 白齿 11 ----
    teeth_n = int(dp.get("teeth_count", 11))
    tooth_h = m.get("tooth_height", 0.092) * H
    tw = (H * 1.02) / teeth_n
    x0 = cx - H * 0.51
    for i in range(teeth_n):
        a = x0 + i*tw
        d.line([(a, band_top), (a+tw/2, band_top-tooth_h), (a+tw, band_top)], fill=(120, 118, 112), width=2)
    # ---- 扇面（正面只见立边，可见高 0.34H，宽 1.1H）----
    fan_w = m.get("fan_width", 1.10) * H
    fan_vis = 0.34 * H
    fan_top = band_top - tooth_h - fan_vis
    box = [cx-fan_w/2, fan_top - fan_w/2 + 0.55*fan_w, cx+fan_w/2, fan_top - fan_w/2 + 0.55*fan_w + fan_w]
    d.arc(box, start=200, end=340, fill=BLUE, width=4)
    # 褶棱投影（从顶部放射）
    for i in range(1, 20):
        t = i/20
        ax = cx - fan_w/2 + t*fan_w
        d.line([(cx, fan_top - fan_w/2 + 0.62*fan_w), (ax, fan_top + fan_vis*0.9)], fill=(120,140,190), width=1)
    # 扇缘内边
    d.line([(cx-fan_w/2, band_top-tooth_h), (cx, fan_top), (cx+fan_w/2, band_top-tooth_h)], fill=BLUE, width=2)
    # ---- 穗 ----
    tassel = m.get("tassel_length", 0.41) * H
    d.line([(cx+fan_w/2-4, band_top+band_h*0.4), (cx+fan_w/2+10, band_top+band_h*0.4+tassel)], fill=RED, width=3)
    # ---- 银簪（正面仅侧露 2 点）----
    for k, yy in [(0, band_top+band_h*0.5)]:
        d.ellipse([cx-fan_w/2+6, yy-4, cx-fan_w/2+14, yy+4], outline=GREY, width=2)
        d.ellipse([cx+fan_w/2-16, yy-4, cx+fan_w/2-8, yy+4], outline=GREY, width=2)

    # ---- 身体 ----
    sh_y = jaw_y + 0.55 * head_h
    shoulder = 1.40 * H
    hip_y = sh_y + 1.55 * head_h
    waist_y = sh_y + 0.9 * head_h
    # 肩/躯干
    d.polygon([(cx-shoulder/2, sh_y), (cx+shoulder/2, sh_y), (cx+shoulder*.40, waist_y), (cx+shoulder*.40, hip_y),
               (cx-shoulder*.40, hip_y), (cx-shoulder*.40, waist_y)], outline=INK)
    # 领褂（黑色区示意，竖线打斜纹）
    for i in range(int(shoulder/16)):
        x = cx-shoulder/2 + i*16
        d.line([(x, sh_y+6), (x+8, hip_y-6)], fill=(200, 198, 192), width=1)
    # 领口 + 尖领
    d.line([(cx-26, sh_y), (cx, sh_y+26), (cx+26, sh_y)], fill=INK, width=2)
    # 银链与流苏
    d.ellipse([cx+18, sh_y+40, cx+34, sh_y+56], outline=GREY, width=2)
    for i in range(4):
        d.line([(cx+26-6+i*4, sh_y+58), (cx+26-6+i*4, sh_y+120)], fill=GREY, width=1)
    # 围裙（腰到膝）
    knee_y = sh_y + 2.7 * head_h
    d.polygon([(cx-shoulder*.42, waist_y), (cx+shoulder*.42, waist_y), (cx+shoulder*.46, knee_y),
               (cx-shoulder*.46, knee_y)], outline=INK)
    # 裤与鞋
    leg_w = shoulder*0.34
    d.line([(cx-shoulder*.46, knee_y), (cx-shoulder*.46-4, body_top+body_h-16)], fill=INK, width=2)
    d.line([(cx+shoulder*.46, knee_y), (cx+shoulder*.46+4, body_top+body_h-16)], fill=INK, width=2)
    d.line([(cx-leg_w/2, knee_y), (cx-leg_w/2-6, body_top+body_h-16)], fill=INK, width=1)
    d.line([(cx+leg_w/2, knee_y), (cx+leg_w/2+6, body_top+body_h-16)], fill=INK, width=1)
    d.ellipse([cx-leg_w/2-24, body_top+body_h-16, cx-leg_w/2+8, body_top+body_h+6], outline=INK, width=2)
    d.ellipse([cx+leg_w/2-8, body_top+body_h-16, cx+leg_w/2+24, body_top+body_h+6], outline=INK, width=2)

    # ---- 标注 ----
    notes = [
        f"扇宽 {m.get('fan_width',1.10)}H", f"扇可见高 0.34H", f"箍高 {m.get('band_height',0.30)}H",
        f"齿高 {m.get('tooth_height',0.092)}H ×{teeth_n}", f"穗 {m.get('tassel_length',0.41)}H",
        "头长 1.30H", "肩宽 1.40H", "身高 7.30 头长",
    ]
    y = Hc-104
    for i, n in enumerate(notes):
        d.text((28, y+i*15), n, fill=(90, 90, 90), font=fs)
    d.text((28, 40), "结构骨架稿（比例由 proportions 表生成，未上色）", fill=INK, font=f)
    d.text((28, 62), "front view · H = head width", fill=(120,120,120), font=fs)
    # 比例标尺
    d.line([(W-160, 60), (W-160, 60+H)], fill=GREY, width=2)
    d.line([(W-170, 60), (W-150, 60)], fill=GREY, width=2)
    d.line([(W-170, 60+H), (W-150, 60+H)], fill=GREY, width=2)
    d.text((W-146, 60+H/2-8), "H", fill=GREY, font=fs)
    d.line([(0, band_top-tooth_h), (W, band_top-tooth_h)], fill=(210,205,195), width=1)

    img.save(out)
    print(f"{out}  H={H}px  fan_w={fan_w:.0f} band_h={band_h:.0f} teeth={teeth_n}")

if __name__ == "__main__":
    main()
