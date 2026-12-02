#!/usr/bin/env python3
"""出图双向分层：03-plate 的 PNG 收进 full/，另出 thumb/*.webp 与 index.json。

为什么要分：卡面/出书用 full（900×1200 起），Web/预览/列表用 thumb（长边 480）。混在一起会把
docs/preview/README.html 顶到 MB 级，也没法做瀑布流。

用法： python system/tools/plates.py          # 幂等，可反复跑
        python system/tools/plates.py --check  # 只报不一致，不改文件
"""
import json
import pathlib
import re
import sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
THUMB_EDGE = 480
THUMB_Q = 80
VIEWS = {"front": "正面", "side": "侧面", "back": "背面", "three-quarter": "斜侧",
         "three_quarter": "斜侧", "bust": "胸像", "half": "半身", "full": "全身"}
CHECK = "--check" in sys.argv


BRANCHES = sorted((p.stem for p in (ROOT / "02-form/branches").glob("*.yaml")
                    if not p.stem.startswith("_")), key=len, reverse=True)


def parse(name):
    """<branch>-<part|figure>-<variant>-<view>.png → (branch, part, variant, view)

    支系 id 本身带连字符（heqing-dianbei / eryuan-xishan-qiaohou），所以按「库内已知支系 id 最长匹配」
    切，而不是靠数连字符。
    """
    stem = pathlib.Path(name).stem
    view = stem.rsplit("-", 1)[-1]
    body = stem[: -len(view) - 1]
    branch = next((b for b in BRANCHES if body.startswith(b + "-")), "")
    rest = body[len(branch) + 1:] if branch else body
    bits = [x for x in rest.split("-") if x]
    if len(bits) >= 2:
        variant, part = bits[-1], "-".join(bits[:-1])
    else:
        variant, part = "", rest
    return branch, part, variant, view


def thumb(img_path, out_path):
    im = Image.open(img_path).convert("RGB")
    w, h = im.size
    scale = THUMB_EDGE / max(w, h)
    if scale < 1:
        im = im.resize((round(w * scale), round(h * scale)), Image.LANCZOS)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, "WEBP", quality=THUMB_Q, method=6)


def process(group_dir, kind):
    """group_dir: 03-plate/<style>/parts/<part> 或 .../figure"""
    full = group_dir / "full"
    imgs = sorted(p for p in group_dir.iterdir() if p.is_file() and p.suffix.lower() in (".png", ".jpg"))
    if imgs and not CHECK:
        full.mkdir(exist_ok=True)
        for p in imgs:
            p.rename(full / p.name)
    imgs = sorted(p for p in full.iterdir() if p.suffix.lower() in (".png", ".jpg")) if full.exists() else []
    entries, problems = [], []
    for p in imgs:
        t = group_dir / "thumb" / (p.stem + ".webp")
        if not CHECK:
            thumb(p, t)
        elif not t.exists():
            problems.append(f"缺缩略图 {t.relative_to(ROOT)}")
        b, part, v, view = parse(p.name)
        entries.append({
            "branch": b, "part": part, "variant": v, "view": view, "view_cn": VIEWS.get(view, view),
            "kind": kind, "full": p.relative_to(ROOT).as_posix(),
            "thumb": t.relative_to(ROOT).as_posix(),
        })
    idx = group_dir / "index.json"
    if not CHECK:
        idx.write_text(json.dumps({"dir": group_dir.relative_to(ROOT).as_posix(),
                                   "count": len(entries), "items": entries},
                                  ensure_ascii=False, indent=2), encoding="utf-8")
    return entries, problems


total, problems = 0, []
for style_dir in sorted((ROOT / "03-plate").iterdir()):
    if not style_dir.is_dir():
        continue
    for part_dir in sorted((style_dir / "parts").iterdir()) if (style_dir / "parts").exists() else []:
        if part_dir.is_dir() and not part_dir.name.startswith(("_", ".")):
            e, p = process(part_dir, "part")
            total += len(e)
            problems += p
    fig = style_dir / "figure"
    if fig.is_dir():
        e, p = process(fig, "figure")
        total += len(e)
        problems += p

if problems:
    print("\n".join(problems))
    sys.exit(1)
print(f"出图索引完成：{total} 张，切换 {'检查模式（未改动）' if CHECK else 'full/ + thumb/ 双层'}")
