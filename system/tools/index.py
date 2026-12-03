#!/usr/bin/env python3
"""生成 INDEX.md（总索引）与 data/*.csv（结构化出口）。

全部从文件事实推导，不许手填。用法： python system/tools/index.py
"""
import csv
import pathlib
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUTFIT_AUX_FILENAMES = {"proportion-tasks.yaml", "drawing-contract.yaml"}


def load(p):
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except Exception:
        return {}


def zh_name(d):
    """names 是 {zh, en} 字典；英文名不进索引表，只在 CSV 里留一份。"""
    n = d.get("names") or d.get("name") or ""
    if isinstance(n, dict):
        return n.get("zh") or n.get("en") or ""
    return "、".join(n) if isinstance(n, list) else str(n)


def place_txt(d):
    pl = d.get("place") or ""
    if isinstance(pl, dict):
        bits = [pl.get("county"), pl.get("township")]
        bits = [b for b in bits if b and b != "—"]
        return "·".join(bits)
    return str(pl)


branches = {}
for f in sorted((ROOT / "02-form/branches").glob("*.yaml")):
    if f.stem.startswith("_") or f.stem == "appendix":
        continue           # _tree / appendix 是索引页，不是支系
    d = load(f)
    branches[f.stem] = {
        "id": f.stem,
        "name": zh_name(d),
        "en": (d.get("names") or {}).get("en", "") if isinstance(d.get("names"), dict) else "",
        "place": place_txt(d), "zone": (d.get("place") or {}).get("zone", "") if isinstance(d.get("place"), dict) else "",
        "level": d.get("level") or "",
        "status": d.get("status") or "",
    }

parts = sorted(d.name for d in (ROOT / "02-form/components").iterdir() if d.is_dir())
part_schema = load(ROOT / "02-form/parts-schema.yaml") or {}
slots = part_schema.get("slots") or part_schema.get("parts") or {}


def slot_cn(part):
    if isinstance(slots, dict):
        s = slots.get(part)
        if isinstance(s, dict):
            return s.get("name_cn") or s.get("name") or part
    elif isinstance(slots, list):
        for s in slots:
            if isinstance(s, dict) and s.get("id") == part:
                return s.get("name_cn") or s.get("name") or part
    return part


def comp_path(part, b):
    p = ROOT / "02-form/components" / part / f"{part}-{b}.yaml"
    return p if p.exists() else None


variants = {}
for d in sorted((ROOT / "02-form/outfits").iterdir()):
    if d.is_dir():
        for f in sorted(d.glob("*.yaml")):
            if f.name in OUTFIT_AUX_FILENAMES:
                continue
            doc = load(f)
            variants.setdefault(d.name, {})[f.stem] = {
                "occasion": doc.get("occasion", ""), "lifecycle": doc.get("lifecycle", "")}

plates = {}
for st in sorted(d.name for d in (ROOT / "03-plate").iterdir() if (d / "parts").exists()):
    for f in (ROOT / "03-plate" / st / "parts").rglob("*.png"):
        for b in branches:
            if f.name.startswith(b + "-"):
                plates.setdefault((st, b), []).append(f.relative_to(ROOT).as_posix())
    for f in (ROOT / "03-plate" / st / "figure").glob("*"):
        for b in branches:
            if f.name.startswith(b + "-"):
                plates.setdefault((st, b), []).append(f.relative_to(ROOT).as_posix())

checks, cards = {}, {}
for f in (ROOT / "qc/checks").glob("*.yaml"):
    d = load(f)
    if (d.get("verdict") or {}).get("pass"):
        for b in branches:
            if b in f.stem:
                checks[b] = checks.get(b, 0) + 1
for f in (ROOT / "04-package/card").rglob("*.png"):
    for b in branches:
        if b in f.name:
            cards[b] = cards.get(b, 0) + 1

photos = []
for f in sorted((ROOT / "01-evidence/photos").glob("E-P*.yaml")):
    d = load(f)
    photos.append({
        "id": f.stem, "branch": d.get("branch", ""), "parts": "/".join(d.get("parts") or []),
        "variants": "/".join(d.get("variants") or []), "angle": d.get("angle", ""),
        "occasion": d.get("occasion", ""), "age_group": d.get("age_group", ""),
        "distance": d.get("distance", ""), "wear_state": d.get("wear_state", ""),
        "occlusion": d.get("occlusion", ""), "width_px": d.get("width_px", ""),
        "grade": d.get("grade", ""), "license": d.get("license", ""),
        "photo_type": d.get("photo_type", ""), "license_class": d.get("license_class", ""),
        "source": d.get("source", ""),
        "near": "1" if d.get("near") else "0", "staged": "1" if d.get("staged") else "0",
        "local": d.get("local", ""),
    })

# ---------- CSV ----------
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

with open(DATA / "branches.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["branch", "name", "name_en", "place", "zone", "level", "status", "parts", "variants", "plates", "checks", "cards"])
    for b, m in branches.items():
        w.writerow([b, m["name"], m["en"], m["place"], m["zone"], m["level"], m["status"],
                    sum(1 for p in parts if comp_path(p, b)),
                    len(variants.get(b) or {}),
                    len(plates.get(("watercolor", b), [])) + sum(len(v) for k, v in plates.items() if k[1] == b and k[0] != "watercolor"),
                    checks.get(b, 0), cards.get(b, 0)])

with open(DATA / "coverage.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["branch", "variant", "part", "form", "proportion", "sketch", "plate", "check", "card"])
    for b in sorted(branches):
        for part in parts:
            if not comp_path(part, b):
                continue
            vs = list(variants.get(b) or {"_shared": {}})
            for v in vs:
                name = "" if v == "_shared" else v
                hits = [x for (st, bb), files in plates.items() if bb == b
                        for x in files if (f"-{v}-" in x or (v == "_shared" and f"-{part}-" in x))
                        and f"/{part}/" in x]
                w.writerow([b, name, part,
                            "1", "1" if any(p for p in (ROOT / "02-form/proportions").glob(f"*{b}*")) else "0",
                            "1" if list((ROOT / "02-form/drawing" / b).rglob("sketch*.png")) else "0",
                            "1" if hits else "0", "1" if checks.get(b) else "0", "1" if cards.get(b) else "0"])

with open(DATA / "evidence.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["id", "branch", "parts", "variants", "angle", "occasion",
                                      "age_group", "distance", "wear_state", "occlusion", "width_px",
                                      "grade", "license", "photo_type", "license_class", "source",
                                      "near", "staged", "local"])
    w.writeheader()
    for p in photos:
        w.writerow(p)

# ---------- INDEX.md ----------
styles = sorted(d.name for d in (ROOT / "03-plate").iterdir() if (d / "parts").exists())
out = ["# INDEX · 总索引", "",
       "> 由 `system/tools/index.py` 从文件事实生成，**不许手改**。入口一览：谁在哪、能不能点进去。", ""]

out += ["## 一 · 支系（%d）" % len(branches), "",
        "| 支系 | 名称 | 地点 | 层级 | 部件 | 变体 | 实拍 | 出图 | 状态 |",
        "|---|---|---|---|---|---|---|---|---|"]
for b, m in branches.items():
    ph_n = sum(1 for p in photos if p["branch"] == b)
    out.append(f"| [`{b}`](02-form/branches/{b}.yaml) | {m['name']} | {m['place']} | {m['level']} | "
               f"{sum(1 for p in parts if comp_path(p, b))} | {len(variants.get(b) or {})} | {ph_n} | "
               f"{sum(len(v) for k, v in plates.items() if k[1] == b)} | {m['status']} |")

out += ["", "## 二 · 部件槽位（%d）" % len(parts), "",
        "| 槽位 | 中文名 | 已登记支系 | 目录 |", "|---|---|---|---|"]
for part in parts:
    owners = [b for b in branches if comp_path(part, b)]
    out.append(f"| `{part}` | {slot_cn(part)} | {len(owners)} | [components/{part}](02-form/components/{part}/) |")

out += ["", "## 三 · 变体（身份 × 场合）", ""]
for b, vs in sorted(variants.items()):
    cell = "、".join(f"[{v}](02-form/outfits/{b}/{v}.yaml)（{m['lifecycle']}/{m['occasion']}）" for v, m in vs.items())
    out.append(f"- **{b}**：{cell}")

out += ["", "## 四 · 风格系列", ""]
for st in styles:
    n = sum(len(v) for k, v in plates.items() if k[0] == st)
    out.append(f"- `{st}` —— {n} 张，目录 [03-plate/{st}](03-plate/{st}/)")

out += ["", "## 五 · 文档与进度", "",
        "- [README.md](README.md) —— 项目总览",
        "- [STATUS.md](STATUS.md) —— 做到哪了（三张表）",
        "- [ERRATA.md](ERRATA.md) —— 勘误与复盘",
        "- [docs/benchmark.md](docs/benchmark.md) —— GitHub 同类项目对标",
        "- [00-standards/PIPELINE.md](00-standards/PIPELINE.md) —— 八段工序与六闸",
        "- [00-standards/18-structure.md](00-standards/18-structure.md) —— 目录规范",
        "- [data/](data/) —— CSV 出口（branches / coverage / evidence）",
        ""]

(ROOT / "INDEX.md").write_text("\n".join(out), encoding="utf-8")
print(f"INDEX.md 写出：支系 {len(branches)} · 部件 {len(parts)} · 实拍 {len(photos)} · CSV 3 份")
