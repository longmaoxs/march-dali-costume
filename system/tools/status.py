"""生成 STATUS.md：库做到哪了。三张表全部由文件事实推导，不许手填。

用法： python system/tools/status.py
"""
import pathlib, re, sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUTFIT_AUX_FILENAMES = {"proportion-tasks.yaml", "drawing-contract.yaml"}

S, P, K, O, Q, C = "形制", "比例", "骨架", "出图", "质检", "版式"
MARK = {"done": "✓", "todo": "·", "blocked": "✘", "na": "—", "wip": "…"}


def load(p):
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except Exception:
        return {}


branches = sorted(p.stem for p in (ROOT / "02-form/branches").glob("*.yaml"))
parts_dir = ROOT / "02-form/components"
parts = sorted(d.name for d in parts_dir.iterdir() if d.is_dir())
styles = sorted(d.name for d in (ROOT / "03-plate").iterdir() if d.is_dir() and (d / "parts").exists())

# 变体：outfits/<branch>/<variant>.yaml
variants = {}
for d in (ROOT / "02-form/outfits").iterdir():
    if d.is_dir():
        for f in d.glob("*.yaml"):
            if f.name in OUTFIT_AUX_FILENAMES:
                continue
            doc = load(f)
            variants.setdefault(d.name, {})[f.stem] = {
                "occasion": doc.get("occasion", ""), "identity": doc.get("lifecycle", "")}

# 比例表：按文件名里的支系 id 归属
proportions = {}
for f in (ROOT / "02-form/proportions").glob("*.yaml"):
    for b in branches:
        if b in f.stem:
            proportions.setdefault(b, []).append(f.stem)

# 骨架
sketch = {}
for f in (ROOT / "02-form/drawing").rglob("sketch*.png"):
    rel = f.relative_to(ROOT / "02-form/drawing").parts
    if len(rel) >= 3:
        sketch[(rel[0], rel[1])] = True
    elif len(rel) == 2 and rel[1].startswith("_body"):
        sketch[(rel[0], "_body")] = True

# 出图
plates = {}
for st in styles:
    for f in (ROOT / "03-plate" / st / "parts").rglob("*.png"):
        rel = f.relative_to(ROOT / "03-plate" / st / "parts").parts
        part = rel[0]          # <part>/full/<file>.png
        for b in branches:
            if f.name.startswith(b + "-"):
                plates.setdefault((st, b, part), []).append(f.name)
    for f in (ROOT / "03-plate" / st / "figure").glob("*"):
        for b in branches:
            if f.name.startswith(b + "-"):
                plates.setdefault((st, b, "_figure"), []).append(f.name)

# 质检
checks = {}
for f in (ROOT / "qc/checks").glob("*.yaml"):
    doc = load(f)
    passed = bool((doc.get("verdict") or {}).get("pass"))
    for b in branches:
        if b in f.stem:
            checks[b] = checks.get(b, 0) + (1 if passed else 0)

# 版式
cards = {}
for f in (ROOT / "04-package/card").rglob("*.png"):
    for b in branches:
        if b in f.stem or b in f.name:
            cards[b] = cards.get(b, 0) + 1

# 证据：按支系聚合角度
angles = {}
for f in (ROOT / "01-evidence/photos").glob("E-P*.yaml"):
    doc = load(f)
    a = doc.get("angle", "")
    for b in branches:
        key = doc.get("branch", "")
        if key == b or not key:
            if b == "heqing-dianbei" or key == b:
                angles.setdefault(b, set()).add(a)

def bid(part, stem):
    """组件文件名是 <part>-<branch>.yaml，剥掉部件前缀得到支系 id。"""
    return stem[len(part) + 1:] if stem.startswith(part + "-") else stem

comp_branches = set()
for part in parts:
    for f in (parts_dir / part).glob("*.yaml"):
        comp_branches.add(bid(part, f.stem))

def part_stage(b, part, variant=None):
    st = {}
    st[P] = "done" if proportions.get(b) else "todo"
    st[K] = "done" if sketch.get((b, part)) else "todo"
    def hit(style, name, part, variant):
        if not name.startswith(b + "-"):
            return False
        if variant in ("shared", "base"):
            return f"-{part}-" in name
        return f"-{variant}-" in name
    outs = [st for st in styles
            if any(hit(st, n, part, variant)
                   for n in plates.get((st, b, part), []))]
    st[O] = "done" if outs else "todo"
    st["质检"] = "done" if checks.get(b) else "todo"
    st["版式"] = "done" if cards.get(b) else "todo"
    return st

rows = []
for part in parts:
    for f in sorted((parts_dir / part).glob("*.yaml")):
        b = bid(part, f.stem)
        doc = load(f)
        vs = variants.get(b) or {"base": {"identity": "", "occasion": ""}}
        scope = "per-variant" if doc.get("variants") else "shared"
        if scope == "shared":
            vs = {"shared": {"identity": "全部", "occasion": "全部"}}
        for v in list(vs)[:6]:
            st = part_stage(b, part, v)
            rows.append((b, v, part, st))

# 表一：支系 × 变体
t1 = ["| 支系 | 变体（identity/occasion） | 形制部件 | 出图件 | 质检过 | 版式 |",
      "|---|---|---|---|---|---|"]
for b in sorted(comp_branches):
    vs = variants.get(b) or {}
    vtxt = "、".join(f"{k}({v.get('identity','')}/{v.get('occasion','')})" for k, v in list(vs.items())[:6]) or "—"
    parts_n = sum(1 for p in parts if any((parts_dir / p / n).exists() for n in (f"{p}-{b}.yaml", f"{b}.yaml")))
    plate_n = sum(len(v) for k, v in plates.items() if k[1] == b)
    t1.append(f"| {b} | {vtxt} | {parts_n} | {plate_n} | {checks.get(b,0)} | {cards.get(b,0)} |")

# 表二：支系 × 变体 × 部件 × 六段
t2 = ["| 支系 | 变体 | 部件 | 形制 | 比例 | 骨架 | 出图 | 质检 | 版式 |",
      "|---|---|---|---|---|---|---|---|---|"]
for b, v, part, st in rows:
    exist = any((parts_dir / part / n).exists() for n in (f"{part}-{b}.yaml", f"{b}.yaml"))
    t2.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
        b, v, part, MARK["done"] if exist else MARK["todo"],
        MARK[st[P]], MARK[st[K]], MARK[st[O]], MARK[st["质检"]], MARK[st["版式"]]))

# 表三：证据角度
t3 = ["| 支系 | 正面 | 侧面 | 背面 | 近景 | 备注 |", "|---|---|---|---|---|---|"]
for b in sorted(comp_branches):
    a = angles.get(b, set())
    f_ = "✓" if any("正" in x for x in a) else "·"
    s_ = "✓" if any("侧" in x for x in a) else "·"
    bk = "✓" if any("背" in x for x in a) else "·"
    cl = "✓" if any("近" in x or "detail" in x.lower() for x in a) else "·"
    note = "无实拍" if not a else ("角度字段待统一" if f_ == "·" else "")
    t3.append(f"| {b} | {f_} | {s_} | {bk} | {cl} | {note} |")

# 表四：支系 × 部件 × 视角（证据覆盖格）
ph_recs = []
for f in (ROOT / "01-evidence/photos").glob("E-P*.yaml"):
    doc = load(f)
    if doc.get("branch"):
        ph_recs.append(doc)


def n_angle(docs, key):
    for d in docs:
        a = d.get("angle") or ""
        if key == "正" and "正" in a: return True
        if key == "侧" and "侧" in a: return True
        if key == "背" and "背" in a: return True
        if key == "近" and d.get("distance") in ("close", "macro"): return True
    return False


t4 = ["| 支系 | 部件 | 正面 | 侧面 | 背面 | 近景 | 张数 |", "|---|---|---|---|---|---|---|"]
for b in sorted({d["branch"] for d in ph_recs}):
    docs = [d for d in ph_recs if d["branch"] == b]
    for part in sorted({p for d in docs for p in (d.get("parts") or [])}):
        sub = [d for d in docs if part in (d.get("parts") or [])]
        t4.append("| {} | {} | {} | {} | {} | {} | {} |".format(
            b, part, *["✓" if n_angle(sub, k) else "·" for k in ("正", "侧", "背", "近")], len(sub)))

total_cells = len(rows)
done_cells = sum(1 for r in rows if r[3][O] == "done")
summary = (f"支系 {len(branches)} · 部件槽位 {len(parts)} · 有部件的支系 {len(comp_branches)} · "
           f"进度格 {total_cells} · 已出图格 {done_cells} · 风格系列 {len(styles)}")

# 表五：来源通道 × 许可（网上优先之后必须能分开看：印得出来的 / 只能核形制的）
CH = [("field", "田野"), ("museum", "博物馆"), ("archive", "档案"), ("web", "网络转引"), ("derived", "派生/裁切")]
t5 = ["| 支系 | 登记 | 田野 | 博物馆 | 档案 | 网络 | 派生 | 可分发 | 仅内部 | 判读 |",
      "|---|---|---|---|---|---|---|---|---|---|"]
for b in sorted({d["branch"] for d in ph_recs} | {"dali-yunnan"}):
    docs = [d for d in ph_recs if d["branch"] == b]
    if not docs:
        continue
    cnt = {k: sum(1 for d in docs if d.get("photo_type") == k) for k, _ in CH}
    red = sum(1 for d in docs if d.get("license_class") == "redistributable")
    itn = sum(1 for d in docs if d.get("license_class") != "redistributable")
    judge = []
    if cnt["field"] == 0:
        judge.append("无田野实拍")
    if red < 8:
        judge.append("可分发不足 8")
    t5.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
        b, len(docs), *[cnt[k] for k, _ in CH], red, itn,
        "、".join(judge) if judge else "出书线版权侧已够"))

body = f"""# STATUS · 现在做到哪了

> 由 `system/tools/status.py` 从文件事实生成，**不许手改**。最后生成：见 git 提交时间。

**{summary}**

图例：`✓` 完成 ｜ `…` 进行中 ｜ `·` 未开始 ｜ `✘` 卡闸 ｜ `—` 不适用／该支系确无此件

## 一 · 支系 × 变体

{chr(10).join(t1)}

## 二 · 产出进度（支系 × 变体 × 部件）

{chr(10).join(t2)}

## 三 · 证据视角（支系聚合）

{chr(10).join(t3)}

## 四 · 证据覆盖（支系 × 部件 × 视角）

{chr(10).join(t4)}

## 五 · 来源通道与许可（网上优先之后，把「能进书」和「只能核形制」分开）

{chr(10).join(t5)}

## 判定依据

| 列 | 判定依据 |
|---|---|
| 形制 | `02-form/components/<部件>/<支系>.yaml` 存在 |
| 比例 | `02-form/proportions/` 有该支系的表 |
| 骨架 | `02-form/drawing/<支系>/<部件>/sketch.png` 存在 |
| 出图 | `03-plate/<风格>/parts/<部件>/` 有该支系四视图，或 `figure/` 有人像 |
| 质检 | `qc/checks/*.yaml` 中该支系 `verdict.pass: true` |
| 版式 | `04-package/card/<风格>/` 有该支系的卡面 |

口径：第四张表按 `E-Pxxx.yaml` 的 `parts` 字段聚合，标「裁切」的件不计独立角度；出书线（G1.5b）按 `qc/rules/G1.5b.yaml` 判。
"""

(ROOT / "STATUS.md").write_text(body, encoding="utf-8")

# README 汇总块（按支系聚合），只改 markers 之间的内容
readme = ROOT / "README.md"
beg, end = "<!-- STATUS:BEGIN -->", "<!-- STATUS:END -->"
if readme.exists() and beg in readme.read_text(encoding="utf-8"):
    txt = readme.read_text(encoding="utf-8")
    agg = ["| 支系 | 部件 | 变体 | 已出图 | 质检过 | 版式 |", "|---|---|---|---|---|---|"]
    for b in sorted(comp_branches):
        vs = len(variants.get(b) or {}) or 1
        parts_n = sum(1 for p in parts if any((parts_dir / p / n).exists()
                      for n in (f"{p}-{b}.yaml", f"{b}.yaml")))
        plate_n = sum(1 for r in rows if r[0] == b and r[3][O] == "done")
        agg.append(f"| {b} | {parts_n} | {vs} | {plate_n} | {checks.get(b,0)} | {cards.get(b,0)} |")
    block = ("\n".join(agg) +
             f"\n\n完整分部件进度见 [`STATUS.md`](STATUS.md) · 由 `system/tools/status.py` 生成\n")
    head, rest = txt.split(beg, 1)
    _, tail = rest.split(end, 1)
    readme.write_text(head + beg + "\n" + block + end + tail, encoding="utf-8")

print(f"STATUS.md 写出：{summary}")
