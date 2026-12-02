"""生成《大理白族服饰支系图》：水彩风 SVG + 手写标注 + Chrome 截图。

数据：
    docs/figures/geo/dali-counties.json   大理州 12 县市行政边界（阿里 DataV）
    docs/figures/geo/neighbor-*.json      州外邻县边界：玉龙 530721、兰坪 533325、隆阳 530502
    docs/figures/geo/erhai-osm.json       洱海水面（OpenStreetMap，ODbL，外环由 49 段拼接）
    docs/figures/branches-map-points.yaml 支系点位（OSM place 节点坐标）与标签偏移

用法：
    python system/tools/branches_map.py            # 生成 HTML
    python system/tools/branches_map.py --check    # 只校验点位是否落在所属县内
然后（macOS）：
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu \
      --force-device-scale-factor=2 --screenshot=docs/figures/png/branches-map.png \
      --window-size=1500,2000 --hide-scrollbars "file://$PWD/docs/figures/branches-map.html"

注意：点位是「支系所在乡镇／县城驻地」的 OSM 地名节点坐标（精度约 1 km），不是支系村坐标，只用于示意分布。
"""
import json
import math
import pathlib
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
GEO = ROOT / "docs/figures/geo"
PTS = ROOT / "docs/figures/branches-map-points.yaml"
OUT = ROOT / "docs/figures/branches-map.html"

W, H = 1500, 2000
FRAME = (56, 236, 1444, 1600)
LAT0 = 25.85
# 州外三支要上图，投影范围在州界外扩一点（度）：北为九河，西为阿石寨
PAD = {"w": 0.03, "e": 0.02, "s": 0.02, "n": 0.105}

# 邻县（州外）底图：极浅底 + 虚线边界，只为交代「这三个点在州外哪个方向」
NEIGHBOR_FILES = {530721: "玉龙县", 530722: "永胜县", 533325: "兰坪县", 530502: "隆阳区"}
NEIGHBOR_LABELS = {
    530721: None,  # 玉龙一支已用「丽江·九河」自述，不再重复标县名
    530722: (100.618, 26.712, "永胜县 · 丽江"),
    533325: (99.185, 26.618, "兰坪县"),
    530502: (98.960, 25.145, "隆阳区 · 保山"),
}

# 白族占比分档（县级，来源见 docs/branches-report.md）
BAI = {
    532901: 67.5, 532922: None, 532923: 10.2, 532924: 14.4, 532925: None,
    532926: None, 532927: 2.48, 532928: None, 532929: 70.0, 532930: 63.06,
    532931: 89.25, 532932: 59.7,
}
FILL = ["#d3cec4", "#ded0b4", "#cbb07a", "#c08a54", "#b4623f"]  # 0 无数据 → 4 ≥80
INK = "#4a3a28"
TIER_COLOR = {"A": "#8b2e1f", "B": "#b4763a", "C": "#5c6b72"}

# 县名标注位置（lon, lat）与字号，人工避让
COUNTY_LABEL = {
    532901: (100.336, 25.588, 40), 532922: (99.985, 25.450, 30),
    532923: (100.640, 25.372, 30), 532924: (100.650, 25.905, 30),
    532925: (100.688, 25.168, 29), 532926: (100.530, 24.950, 28),
    532927: (100.205, 25.058, 30), 532928: (99.455, 25.515, 28),
    532929: (99.215, 26.010, 30), 532930: (100.112, 26.245, 30),
    532931: (99.700, 26.490, 30), 532932: (100.398, 26.545, 30),
}


def bai_class(adcode):
    v = BAI.get(adcode)
    if v is None:
        return 0
    return 4 if v >= 80 else 3 if v >= 60 else 2 if v >= 20 else 1


def rings(feature):
    g = feature["geometry"]
    if g["type"] == "Polygon":
        return [[(p[0], p[1]) for p in g["coordinates"][0]]]
    return [[(p[0], p[1]) for p in poly[0]] for poly in g["coordinates"]]


def project(lon, lat, box):
    """等距圆柱投影（按纬度压缩），等比放进 box；范围＝州界外扩 PAD。"""
    xs, ys = [], []
    for f in COUNTIES:
        for ring in rings(f):
            for lo, la in ring:
                xs.append(lo * math.cos(math.radians(LAT0)))
                ys.append(-la)
    k = math.cos(math.radians(LAT0))
    minx, maxx = min(xs) - PAD["w"] * k, max(xs) + PAD["e"] * k
    miny, maxy = min(ys) - PAD["n"], max(ys) + PAD["s"]
    x0, y0, x1, y1 = box
    s = min((x1 - x0) / (maxx - minx), (y1 - y0) / (maxy - miny))
    ox = x0 + ((x1 - x0) - (maxx - minx) * s) / 2
    oy = y0 + ((y1 - y0) - (maxy - miny) * s) / 2
    return (ox + (lon * math.cos(math.radians(LAT0)) - minx) * s, oy + (-lat - miny) * s)


def rdp(pts, eps):
    if len(pts) < 3:
        return pts
    x1, y1 = pts[0]
    x2, y2 = pts[-1]
    dmax, idx = 0.0, 0
    for i in range(1, len(pts) - 1):
        x0, y0 = pts[i]
        num = abs((y2 - y1) * x0 - (x2 - x1) * y0 + x2 * y1 - y2 * x1)
        den = math.hypot(y2 - y1, x2 - x1) or 1e-12
        d = num / den
        if d > dmax:
            dmax, idx = d, i
    if dmax > eps:
        return rdp(pts[: idx + 1], eps)[:-1] + rdp(pts[idx:], eps)
    return [pts[0], pts[-1]]


def simplify_ring(pts, eps):
    """闭合环的 RDP：起点与终点重合会让 RDP 把整圈压成一个点，先在最远点处切两段。"""
    p = pts[:-1] if pts[0] == pts[-1] else pts[:]
    if len(p) < 4:
        return p + [p[0]]
    i = max(range(len(p)), key=lambda k: math.hypot(p[k][0] - p[0][0], p[k][1] - p[0][1]))
    a = rdp(p[: i + 1], eps)
    b = rdp(p[i:] + [p[0]], eps)
    out = a[:-1] + b
    return out if len(out) >= 6 else p + [p[0]]


def path_d(points, box, eps=0.0035, close=True):
    pts = simplify_ring(points, eps) if close else rdp(points, eps)
    if close and pts[0] != pts[-1]:
        pts = pts + [pts[0]]
    d = []
    for i, (lo, la) in enumerate(pts):
        x, y = project(lo, la, box)
        d.append(("M" if i == 0 else "L") + f"{x:.1f} {y:.1f}")
    return "".join(d) + " Z"


def point_in_ring(x, y, ring):
    ins = False
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % n]
        if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-15) + x1):
            ins = not ins
    return ins


def inside(lon, lat, feature):
    return any(point_in_ring(lon, lat, r) for r in rings(feature))


COUNTIES = json.loads((GEO / "dali-counties.json").read_text())["features"]
NEIGHBORS = [json.loads((GEO / f"neighbor-{ad}.json").read_text())["features"][0]
             for ad in NEIGHBOR_FILES]
ERHAI = json.loads((GEO / "erhai-osm.json").read_text())
DATA = yaml.safe_load(PTS.read_text(encoding="utf-8"))


def px_rings(feature, box):
    """县界多边形投影到像素坐标，供标签「必须落在本县境内」校验用。"""
    return [[project(lo, la, box) for lo, la in ring] for ring in rings(feature)]


def px_inside(x, y, prings):
    return any(point_in_ring(x, y, r) for r in prings)


def label_lines(b, fs=26):
    """长标签按“·”拆行：一行放不下就一段一行，避免为凑宽度越出县界。"""
    nm = b["name"]
    segs = nm.split("·")
    if b.get("wrap") and len(segs) > 1:
        return segs
    w1 = fs * (len(nm) + 1) + len(str(b["n"])) * 15
    if len(segs) > 1 and w1 > 205:
        return segs
    return [nm]


def text_w(b, fs=26, nfs=19):
    """标签宽度估算（中文按 1 字宽，西文按 0.55 字宽），够做避让判断。"""
    lines = label_lines(b, fs)
    w = 0.0
    for i, line in enumerate(lines):
        lw = (len(str(b["n"])) * nfs * 0.62 + nfs * 0.5) if i == 0 else 0.0
        for ch in line:
            lw += fs * (1.0 if ord(ch) > 127 else 0.55)
        w = max(w, lw)
    return w


def label_rect(dx, dy, w, lines=1):
    """以标签锚点为原点的包围盒：基线在 dy+9，字号 26，两行时行距 30。"""
    if dx > 0:
        x0, x1 = dx, dx + w
    elif dx < 0:
        x0, x1 = dx - w, dx
    else:
        x0, x1 = dx - w / 2, dx + w / 2
    return x0, dy - 13, x1, dy + 16 + 30 * (lines - 1)


def rect_inside(x0, y0, x1, y1, prings, need=7):
    """3×3 采样点里至少 need 个落在本县境内（留一格容差，兼顾窄县与长标签）。"""
    ok = 0
    for i in range(3):
        for j in range(3):
            if px_inside(x0 + (x1 - x0) * i / 2, y0 + (y1 - y0) * j / 2, prings):
                ok += 1
    return ok >= need


def overlaps(a, b, pad=7):
    return not (a[2] + pad < b[0] or b[2] + pad < a[0]
                or a[3] + pad < b[1] or b[3] + pad < a[1])


def candidates(b, r0=38, r1=420, step=8):
    """候选偏移：先试 YAML 里的手调位置，再围绕它按角度/半径枚举。"""
    seen = set()
    out = [(b["dx"], b["dy"])]
    seen.add(out[0])
    base = math.atan2(b["dy"], b["dx"])
    for r in range(r0, r1, step):
        for da in range(0, 181, 8):
          for sgn in ((1,) if da == 180 else (1, -1)):
            a = base + math.radians(da * sgn)
            c = (round(r * math.cos(a)), round(r * math.sin(a)))
            if c not in seen:
                seen.add(c)
                out.append(c)
    return out


def layout_labels(box):
    """给每条支系挑一个「整块文字都落在本县境内」的标签位置；州外三支只做反向校验。"""
    county_px = {f["properties"]["adcode"]: px_rings(f, box) for f in COUNTIES}
    # 洱海湖面计入大理市：湖面本身在州域内，标签压在湖上不算越界
    lake_px = [[project(lo, la, box) for lo, la in erhai_ring()]]
    county_px[532901] = county_px[532901] + lake_px
    pts = {b["n"]: project(b["lon"], b["lat"], box) for b in DATA["branches"]}
    placed, layout, notes = [], {}, []

    # 县名先占位，支系标签不许压县名
    for ad, (lo, la, fs) in COUNTY_LABEL.items():
        cx, cy = project(lo, la, box)
        cw = len(name_of(ad)) * fs
        placed.append((cx - cw / 2 - 6, cy - fs, cx + cw / 2 + 6, cy + fs * 0.35))

    # 先按 YAML 手调位置落位；再只对「越出本县」的少数标签做最小位移修正
    for b in DATA["branches"]:
        x, y = pts[b["n"]]
        w = text_w(b)
        bx0, by0, bx1, by1 = label_rect(b["dx"], b["dy"], w, len(label_lines(b)))
        layout[b["n"]] = {"dx": b["dx"], "dy": b["dy"], "rect": (x + bx0, y + by0, x + bx1, y + by1)}

    for _pass in range(0):  # 手调位置优先；如需自动纠偏，把 0 改回 3
        for b in DATA["branches"]:
            x, y = pts[b["n"]]
            w = text_w(b)
            nl = len(label_lines(b))
            prings = county_px.get(b["county"])
            cur = layout[b["n"]]
            if b.get("outside") or prings is None:
                continue
            if rect_inside(*cur["rect"], prings, 8):
                continue
            others = [(k, v["rect"]) for k, v in layout.items() if k != b["n"]]
            best = None
            for need in (9, 8):
                for dx, dy in candidates(b, r0=24, r1=210, step=6):
                    bx0, by0, bx1, by1 = label_rect(dx, dy, w, nl)
                    r = (x + bx0, y + by0, x + bx1, y + by1)
                    if not rect_inside(r[0], r[1], r[2], r[3], prings, need):
                        continue
                    if any(overlaps(r, q) for _, q in others):
                        continue
                    if any(overlaps(r, (pts[n][0] - 13, pts[n][1] - 13, pts[n][0] + 13, pts[n][1] + 13), 0)
                           for n in pts if n != b["n"]):
                        continue
                    if px_inside(r[0] + (r[2] - r[0]) / 2, r[1] + (r[3] - r[1]) / 2, lake_px):
                        d += 34
                    d = math.hypot(dx - b["dx"], dy - b["dy"]) + (9 - need) * 40
                    if best is None or d < best[0]:
                        best = (d, dx, dy, r)
                if best:
                    break
            if best:
                layout[b["n"]] = {"dx": best[1], "dy": best[2], "rect": best[3]}
                notes.append(f"FIX {b['n']:>2} {b['full']}：({b['dx']},{b['dy']}) → ({best[1]},{best[2]})")
            else:
                notes.append(f"WARN {b['n']:>2} {b['full']}：未找到境内位置")

    for b in DATA["branches"]:
        dx, dy = layout[b["n"]]["dx"], layout[b["n"]]["dy"]
        dist = math.hypot(dx, dy)
        layout[b["n"]].update({"anchor": "end" if dx < 0 else "start" if dx > 0 else "middle",
                               "leader": 1 if dist > 26 else 0})
    for b in DATA["branches"]:
        if b.get("outside"):
            r = layout[b["n"]]["rect"]
            cx, cy = r[0] + (r[2] - r[0]) / 2, r[1] + (r[3] - r[1]) / 2
            for ad, pg in county_px.items():
                if ad != 532901 and px_inside(cx, cy, pg):
                    notes.append(f"WARN {b['n']:>2} {b['full']}：州外标签压到 {name_of(ad)}")
    return layout, notes



def assemble(segments, tol=1e-6):
    """把 OSM 里被切成多段的外环拼回闭合环。"""
    segs = [list(s) for s in segments if len(s) > 1]
    ring = segs.pop(0)
    while segs:
        hit = None
        for k, s in enumerate(segs):
            if math.dist(ring[-1], s[0]) < tol:
                hit = (k, s)
                break
            if math.dist(ring[-1], s[-1]) < tol:
                hit = (k, s[::-1])
                break
        if hit is None:
            break
        ring += hit[1][1:]
        segs.pop(hit[0])
    return ring


def erhai_ring():
    segs = []
    for el in ERHAI["elements"]:
        for m in el.get("members", []):
            if m.get("geometry") and m.get("role") in ("outer", ""):
                segs.append([(p["lon"], p["lat"]) for p in m["geometry"]])
        if el["type"] == "way" and el.get("geometry"):
            segs.append([(p["lon"], p["lat"]) for p in el["geometry"]])
    segs.sort(key=len, reverse=True)
    return assemble(segs)


def name_of(ad):
    for f in COUNTIES:
        if f["properties"]["adcode"] == ad:
            nm = (f["properties"]["name"].replace("彝族回族自治县", "")
                  .replace("彝族自治县", "").replace("白族自治县", ""))
            if not nm.endswith("县") and not nm.endswith("市"):
                nm += "县"
            return nm
    return ""


def check_labels():
    """校验每条支系的标签是否整块落在所属县境内（洱海计入大理市）。"""
    box = FRAME
    cpx = {f["properties"]["adcode"]: px_rings(f, box) for f in COUNTIES}
    cpx[532901] = cpx[532901] + [[project(lo, la, box) for lo, la in erhai_ring()]]
    bad = 0
    for b in DATA["branches"]:
        x, y = project(b["lon"], b["lat"], box)
        w = text_w(b)
        x0, y0, x1, y1 = label_rect(b["dx"], b["dy"], w, len(label_lines(b)))
        r = (x + x0, y + y0, x + x1, y + y1)
        pg = cpx.get(b["county"])
        if b.get("outside") or pg is None:
            print(f"—    {b['n']:>2} {b['full']:<20} 州外，不校验县界")
            continue
        ok = sum(px_inside(r[0] + (r[2] - r[0]) * i / 2, r[1] + (r[3] - r[1]) * j / 2, pg)
                 for i in range(3) for j in range(3))
        flag = "OK  " if ok >= 8 else "OUT "
        bad += 0 if ok >= 8 else 1
        print(f"{flag} {b['n']:>2} {b['full']:<20} 境内覆盖 {ok}/9")
    print(f"\n{len(DATA['branches'])} 条标签，越出所属县界 {bad} 条")
    return bad


def check():
    bad = 0
    nei = {f["properties"]["adcode"]: f for f in NEIGHBORS}
    for b in DATA["branches"]:
        pool = nei if b.get("outside") else {x["properties"]["adcode"]: x for x in COUNTIES}
        f = pool[b["county"]]
        ok = inside(b["lon"], b["lat"], f)
        print(f"{'OK ' if ok else 'OUT'}  {b['n']:>2} {b['full']:<22} {f['properties']['name']}")
        bad += 0 if ok else 1
    print(f"\n{len(DATA['branches'])} 个点位，越界 {bad} 个")
    return bad


def build_svg():
    box = FRAME
    paper = """
<defs>
  <filter id="grain" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="4" seed="7" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.35  0 0 0 0 0.28  0 0 0 0 0.18  0 0 0 -0.10 0.06"/>
    <feComposite operator="over" in2="SourceGraphic"/>
  </filter>
  <filter id="wash" x="-15%" y="-15%" width="130%" height="130%">
    <feTurbulence type="fractalNoise" baseFrequency="0.008 0.011" numOctaves="4" seed="11" result="t"/>
    <feDisplacementMap in="SourceGraphic" in2="t" scale="17" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="1"/>
  </filter>
  <filter id="wash2" x="-15%" y="-15%" width="130%" height="130%">
    <feTurbulence type="fractalNoise" baseFrequency="0.015 0.019" numOctaves="3" seed="29" result="t"/>
    <feDisplacementMap in="SourceGraphic" in2="t" scale="11" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.6"/>
  </filter>
  <filter id="ink" x="-10%" y="-10%" width="120%" height="120%">
    <feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves="2" seed="5" result="t"/>
    <feDisplacementMap in="SourceGraphic" in2="t" scale="2.6" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <filter id="lakewash" x="-20%" y="-20%" width="140%" height="140%">
    <feTurbulence type="fractalNoise" baseFrequency="0.010 0.016" numOctaves="4" seed="41" result="t"/>
    <feDisplacementMap in="SourceGraphic" in2="t" scale="5" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.6"/>
  </filter>
  <filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="bigsoft" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="22"/></filter>
  <filter id="dot" x="-60%" y="-60%" width="220%" height="220%">
    <feTurbulence type="fractalNoise" baseFrequency="0.5" numOctaves="2" seed="3" result="t"/>
    <feDisplacementMap in="SourceGraphic" in2="t" scale="1.3" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <pattern id="noh" width="6" height="6" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">
    <line x1="0" y1="0" x2="0" y2="6" stroke="#b9ae99" stroke-width="0.9" opacity="0.45"/>
  </pattern>
  <filter id="gran" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.6" numOctaves="5" seed="17" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.42  0 0 0 0 0.33  0 0 0 0 0.20  0 0 0 -0.55 0.14"/>
  </filter>
</defs>
"""
    # 水彩颗粒：用县界并集做剪切，整片叠一层低频色斑 + 高频颗粒
    union = " ".join(path_d(r, FRAME) for f in COUNTIES for r in rings(f))
    gran = (f'<clipPath id="pref"><path d="{union}"/></clipPath>'
            f'<g clip-path="url(#pref)" style="mix-blend-mode:multiply">'
            f'<rect x="0" y="0" width="{W}" height="{H}" fill="#f7f1e2" filter="url(#gran)" opacity="0.75"/>'
            f'</g>')

    paper_rects = f"""
<rect width="{W}" height="{H}" fill="#f3e9d4"/>
<rect width="{W}" height="{H}" fill="#f3e9d4" filter="url(#grain)"/>
<rect x="24" y="22" width="{W - 48}" height="{H - 44}" fill="none" stroke="#d8c9ab" stroke-width="1"/>
<rect x="31" y="29" width="{W - 62}" height="{H - 58}" fill="none" stroke="#d8c9ab" stroke-width="0.55"/>
"""

    shadow = "".join(
        f'<path d="{path_d(r, box)}" fill="#7d6a4c" opacity="0.12" filter="url(#soft)" transform="translate(5,8)"/>'
        for f in COUNTIES for r in rings(f)
    )

    # ── 州外邻区：极浅底 + 虚线界，只为交代三个州外支系的方向 ──
    fx0, fy0, fx1, fy1 = box
    neighbor_svg = (f'<clipPath id="mapbox"><rect x="{fx0}" y="{fy0}" '
                    f'width="{fx1 - fx0}" height="{fy1 - fy0}"/></clipPath>'
                    f'<g clip-path="url(#mapbox)">')
    for f in NEIGHBORS:
        for r in rings(f):
            d = path_d(r, box, eps=0.004)
            neighbor_svg += (f'<g filter="url(#wash2)"><path d="{d}" fill="#e9e3d6" '
                             f'opacity="0.9"/></g>')
            neighbor_svg += (f'<path d="{d}" fill="none" stroke="#bda98a" stroke-width="1.15" '
                             f'opacity="0.55" stroke-dasharray="8 6"/>')
    for ad, conf in NEIGHBOR_LABELS.items():
        if not conf:
            continue
        lo, la, txt = conf
        x, y = project(lo, la, box)
        neighbor_svg += (f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="middle" font-size="22" '
                         f'font-family="Kaiti SC,STKaiti,serif" fill="#a8977c" opacity="0.85" '
                         f'letter-spacing="4">{txt}</text>')
    neighbor_svg += '</g>'

    county_svg = ""
    for f in COUNTIES:
        ad = f["properties"]["adcode"]
        cls = bai_class(ad)
        fill = FILL[cls]
        for r in rings(f):
            d = path_d(r, box)
            county_svg += f'<clipPath id="c{ad}"><path d="{d}"/></clipPath>'
            county_svg += f'<g filter="url(#wash)"><path d="{d}" fill="{fill}" opacity="0.60"/></g>'
            county_svg += (f'<g filter="url(#wash2)" transform="translate(4,-3)">'
                           f'<path d="{d}" fill="#8a9a7b" opacity="0.15"/></g>')
            if cls == 0:
                county_svg += f'<path d="{d}" fill="url(#noh)" opacity="0.8"/>'
            county_svg += (f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="9" '
                           f'opacity="0.30" filter="url(#soft)"/>')
            # 水彩积色：县界内撒三团更深的水渍，模拟颜料在纸上的沉聚
            pts = [project(lo, la, box) for lo, la in r]
            xs2 = [p[0] for p in pts]
            ys2 = [p[1] for p in pts]
            bw, bh = max(xs2) - min(xs2), max(ys2) - min(ys2)
            seed = ad % 7
            blobs = ""
            for fx, fy, fr in ((0.30, 0.34, 0.26), (0.64, 0.56, 0.22), (0.46, 0.74, 0.19)):
                cx2 = min(xs2) + bw * (fx + 0.03 * ((seed % 3) - 1))
                cy2 = min(ys2) + bh * fy
                blobs += (f'<ellipse cx="{cx2:.0f}" cy="{cy2:.0f}" rx="{bw * fr:.0f}" '
                          f'ry="{bh * fr * 0.8:.0f}" fill="{INK}" opacity="0.055" filter="url(#bigsoft)"/>')
            county_svg += f'<g clip-path="url(#c{ad})">{blobs}</g>'
            county_svg += (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.4" '
                           f'opacity="0.5" filter="url(#ink)"/>')

    lake = ""
    ring = erhai_ring()
    if ring:
        d = path_d(ring, box, eps=0.0018)
        lake = (
            f'<g filter="url(#lakewash)"><path d="{d}" fill="#9dbac1" opacity="0.70"/></g>'
            f'<g filter="url(#wash2)"><path d="{d}" fill="#5f8b9b" opacity="0.32" transform="translate(0,2)"/></g>'
            f'<path d="{d}" fill="none" stroke="#48697a" stroke-width="1.1" opacity="0.55" filter="url(#ink)"/>'
        )

    county_text = ""
    for ad, (lo, la, fs) in COUNTY_LABEL.items():
        x, y = project(lo, la, box)
        county_text += (f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="middle" font-size="{fs}" '
                        f'font-family="Kaiti SC,STKaiti,serif" fill="#5b4a33" opacity="0.66" '
                        f'letter-spacing="3">{name_of(ad)}</text>')

    lx, ly = project(100.172, 25.800, FRAME)
    water_lab = (f'<g transform="translate({lx:.0f},{ly:.0f}) rotate(-77)">'
                 f'<text x="0" y="0" text-anchor="middle" font-size="15" '
                 f'font-family="Kaiti SC,STKaiti,serif" fill="#2f5568" opacity="0.92" '
                 f'letter-spacing="6">洱海</text></g>')
    cang = ""  # 苍山不再单独标注，避免与喜洲/银桥一带标签挤在一起

    layout, notes = layout_labels(box)
    for line in notes:
        print(line)

    dots = ""
    for b in DATA["branches"]:
        x, y = project(b["lon"], b["lat"], box)
        col = TIER_COLOR[b["tier"]]
        lay = layout[b["n"]]
        dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="17" fill="{col}" opacity="0.13"/>'
        if b.get("level") == "county":
            dots += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.4" fill="#f8f2e2" '
                     f'stroke="{col}" stroke-width="2.4"/>')
        else:
            dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.2" fill="{col}" filter="url(#dot)"/>'
        if b.get("outside"):
            dots += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11.5" fill="none" stroke="{col}" '
                     f'stroke-width="1.2" opacity="0.7" stroke-dasharray="3.5 3.5"/>')
        lx2, ly2 = x + lay["dx"], y + lay["dy"]
        if lay["leader"]:
            dots += (f'<path d="M{x:.1f} {y:.1f} L{lx2:.1f} {ly2:.1f}" stroke="{col}" '
                     f'stroke-width="0.7" opacity="0.45" fill="none"/>')
        lines = label_lines(b)
        body = f'<tspan font-size="19" fill="{col}">{b["n"]}</tspan> {lines[0]}'
        for extra in lines[1:]:
            body += f'<tspan x="{lx2:.1f}" dy="30">{extra}</tspan>'
        dots += (f'<text x="{lx2:.1f}" y="{ly2 + 9:.1f}" text-anchor="{lay["anchor"]}" font-size="26" '
                 f'font-family="Kaiti SC,STKaiti,serif" fill="#3b2c1c">{body}</text>')

    # ── 右上角图例 ───────────────────────────────
    lg = ""
    ax, ay = 852, 56
    lg += (f'<text x="{ax}" y="{ay}" font-size="21" font-family="PingFang SC,sans-serif" '
           f'fill="#8b7a5f" letter-spacing="3">档案三档</text>')
    for i, (k, txt) in enumerate([("A", "A 可写"), ("B", "B 缺证据"), ("C", "C 只有坐标")]):
        cx2 = ax + i * 156
        lg += (f'<circle cx="{cx2 + 6}" cy="{ay + 27}" r="6" fill="{TIER_COLOR[k]}"/>'
               f'<text x="{cx2 + 22}" y="{ay + 34}" font-size="21" fill="#4a3a28" '
               f'font-family="Kaiti SC,STKaiti,serif">{txt}</text>')
    lg += (f'<circle cx="{ax + 6}" cy="{ay + 56}" r="5.4" fill="#f8f2e2" stroke="#5c6b72" stroke-width="2.4"/>'
           f'<text x="{ax + 22}" y="{ay + 63}" font-size="17.5" fill="#6b5a42" '
           f'font-family="Kaiti SC,STKaiti,serif">空心＝县域级待考，只有县名、没有村点</text>')
    ay2 = ay + 108
    lg += (f'<text x="{ax}" y="{ay2}" font-size="21" font-family="PingFang SC,sans-serif" '
           f'fill="#8b7a5f" letter-spacing="3">县级白族人口占比</text>')
    for i in range(5):
        lg += (f'<rect x="{ax + i * 74}" y="{ay2 + 8}" width="68" height="16" fill="{FILL[i]}"'
               f'{" stroke=\"#b9ae99\"" if i == 0 else ""}/>')
        lg += (f'<text x="{ax + i * 74 + 34}" y="{ay2 + 42}" text-anchor="middle" font-size="16" '
               f'fill="#5b4a33" font-family="PingFang SC,sans-serif">'
               f'{["无数据", "<20%", "20–60%", "60–80%", "≥80%"][i]}</text>')

    # ── 州外三支已直接落点（虚线圆），不再另设说明框 ──
    outside = ""

    title = f"""
<g font-family="Songti SC,STSong,serif">
  <text x="56" y="118" font-size="50" fill="#3b2c1c" letter-spacing="9">大理白族服饰支系图</text>
  <text x="60" y="160" font-size="18" fill="#7b6a52" letter-spacing="2.5" font-family="Kaiti SC,STKaiti,serif">
    {DATA['meta']['subtitle']}
  </text>
  <text x="60" y="190" font-size="16" fill="#8b7a5f" letter-spacing="1.5" font-family="Kaiti SC,STKaiti,serif">
    编号与下方名录对应；圆点颜色＝档案三档；底色＝县级白族人口占比
  </text>
</g>
<path d="M56 210 L1444 210" stroke="#b9a683" stroke-width="0.9"/>
"""

    # ── 下方支系名录（四列）─────────────────────
    cols = [
        [1, 2, 3, 4, 5, 6, 7, 8, 9],
        [10, 11, 12, 13, 14, 15, 16],
        [17, 18, 19, 20, 21],
        [22, 23, 24, 25, 26, 27],
    ]
    groups = {1: "大理市", 7: "鹤庆县", 10: "洱源县", 14: "剑川县",
              17: "云龙县", 20: "宾川 / 祥云", 22: "弥渡 / 巍山 / 漾濞", 25: "州外（图上）"}
    by_no = {b["n"]: b for b in DATA["branches"]}
    lst = ""
    xs = [56, 416, 776, 1136]
    for ci, col in enumerate(cols):
        y = 1606
        lst += (f'<text x="{xs[ci]}" y="{y - 32}" font-size="19" font-family="PingFang SC,sans-serif" '
                f'fill="#a2947c" letter-spacing="4">支系名录</text>' if ci == 0 else "")
        for n in col:
            b = by_no[n]
            if n in groups:
                lst += (f'<text x="{xs[ci]}" y="{y}" font-size="18" '
                        f'font-family="PingFang SC,sans-serif" fill="#9c8a6d" letter-spacing="3">'
                        f'{groups[n]}</text>')
                y += 26
            colr = TIER_COLOR[b["tier"]]
            if b.get("level") == "county":
                lst += (f'<circle cx="{xs[ci] + 6}" cy="{y - 7}" r="4.4" fill="#f8f2e2" '
                        f'stroke="{colr}" stroke-width="2"/>')
            else:
                lst += f'<circle cx="{xs[ci] + 6}" cy="{y - 7}" r="4.6" fill="{colr}"/>'
            lst += (f'<text x="{xs[ci] + 22}" y="{y}" font-size="22" '
                    f'font-family="Kaiti SC,STKaiti,serif" fill="#3b2c1c">'
                    f'<tspan font-size="17" fill="{colr}">{b["n"]:>2}</tspan>  {b["full"]}</text>')
            y += 24

    src = f"""
<g font-family="PingFang SC,sans-serif" fill="#8b7a5f">
  <path d="M56 1892 L1026 1892" stroke="#d8c9ab" stroke-width="0.7"/>
  <text x="56" y="1918" font-size="15">底图　12 县市界 + 邻县（玉龙 / 永胜 / 兰坪 / 隆阳）· 阿里 DataV · 洱海水面 OSM（ODbL）</text>
  <text x="56" y="1942" font-size="15">点位　支系所在乡镇／县城的 OSM 地名节点，非村坐标，精度约 1 km；阿石寨取瓦房乡驻地</text>
  <text x="56" y="1966" font-size="15">数据　35 条 = 27 条 L3 支系 + 6 条县域 + 2 条州域　·　图版 v3 · 2026-12-02</text>
  <text x="56" y="1990" font-size="15">口径　三档定义与县级白族占比的来源、算法见 docs/branches-report.md</text>
</g>
"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
{paper}
{paper_rects}
{neighbor_svg}
{shadow}
{county_svg}
{gran}
{outside}
{lake}
{water_lab}
{county_text}
{dots}
{title}
{lg}
{lst}
{src}
  <image href="brand/logo-lockup-clear.png" x="960" y="1814" width="484" height="156"/>
</svg>"""


def main():
    if "--check-labels" in sys.argv:
        return check_labels()
    if "--check" in sys.argv:
        sys.exit(1 if check() else 0)
    print(f"洱海外环 {len(erhai_ring())} 个点")
    html = f"""<!doctype html>
<html lang="zh-CN" data-canvas-width="{W}" data-canvas-height="{H}">
<head><meta charset="utf-8"><title>大理白族服饰支系图</title>
<style>html,body{{margin:0;padding:0;background:#f3e9d4}}svg{{display:block}}</style></head>
<body>
{build_svg()}
</body></html>"""
    OUT.write_text(html, encoding="utf-8")
    print(f"OK  {OUT.relative_to(ROOT)}  ({len(html) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
