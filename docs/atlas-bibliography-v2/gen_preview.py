#!/usr/bin/env python3
"""Render index.html: a static, self-contained preview of the four tables.
No external assets, no network. Used for the 1280/390 dual-viewport check."""
import csv, html, os

HERE = os.path.dirname(os.path.abspath(__file__))

TABLES = [
    ("bibliography.csv", "bibliography.csv · 全量底账（627 条）",
     [("bib_id", 7), ("theme", 5), ("tier", 3), ("author", 12), ("title", 22), ("venue", 13),
      ("year", 8), ("vol_issue", 8), ("pages", 6), ("has_dress_text", 3), ("has_plates", 3), ("verify", 8)]),
    ("by-theme.csv", "by-theme.csv · 入账八栏（145 条）",
     [("bib_id", 7), ("theme", 5), ("tier", 3), ("author", 13), ("title", 25), ("venue", 14),
      ("year", 9), ("pages", 7), ("has_dress_text", 5), ("has_plates", 5)]),
    ("with-plates.csv", "with-plates.csv · 有图版且页级可核（43 条）",
     [("bib_id", 7), ("theme", 5), ("author", 14), ("title", 24), ("venue", 14),
      ("year", 8), ("pages", 8), ("plates_basis", 20)]),
    ("to-acquire.csv", "to-acquire.csv · 待补清单（46 条）",
     [("priority", 5), ("ref", 7), ("item", 23), ("theme", 8), ("missing", 27), ("route", 30)]),
]


THEME_SHORT = {f"T{i} ": f"T{i}" for i in range(1, 9)}


ALIAS = {"has_dress_text": "dress", "has_plates": "plates", "plates_basis": "图版依据",
         "vol_issue": "卷期", "bib_id": "bib_id"}


def cell(v, key):
    v = (v or "").replace("\n", " · ")
    if key not in ("title", "note", "missing", "route", "plates_basis") and len(v) > 72:
        v = v[:72] + "…"
    v = html.escape(v)
    if key in ("has_dress_text", "has_plates"):
        if v == "yes":
            return '<td class="y">✓</td>'
        if v == "no":
            return '<td class="n">✗</td>'
        return '<td class="u">?</td>'
    if key == "theme":
        return f'<td title="{v}">{v.split(" ")[0]}</td>'
    if key == "tier":
        return f'<td class="t{tier_cls(v)}">{v}</td>'
    if key == "priority":
        return f'<td class="tier-{v[:2].lower()}">{v}</td>'
    return f"<td>{v}</td>"


def tier_cls(v):
    return {"A": "a", "B": "b"}.get(v, "c")


parts = ["""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>atlas-bibliography-v2 · 文献底账</title>
<style>
:root{--ink:#1c1a17;--mid:#5b554d;--line:#d9d2c5;--bg:#faf7f1;--acc:#8c3a1e}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"Songti SC","Source Han Serif SC",serif}
header{padding:28px 24px 18px;border-bottom:1px solid var(--line)}
h1{margin:0 0 6px;font-size:26px;letter-spacing:.02em}
.sub{color:var(--mid);font-size:14px;margin:0}
.badge{display:inline-block;margin-top:12px;padding:4px 10px;border:1px solid var(--line);border-radius:3px;
  background:#fff;font:12px/1.4 ui-monospace,Menlo,monospace;color:var(--mid)}
section{padding:22px 24px 34px}
h2{font-size:17px;margin:0 0 10px;padding-bottom:6px;border-bottom:2px solid var(--ink)}
.meta{color:var(--mid);font-size:12px;margin:0 0 10px}
.wrap{overflow-x:auto}
table{border-collapse:collapse;width:100%;table-layout:fixed;font-size:12.5px;line-height:1.5}
th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top;word-break:break-word}
th{background:#f2ece0;font-weight:600;font-size:11.5px;color:var(--mid);white-space:nowrap;position:sticky;top:0}
tbody tr:nth-child(even){background:#fff}
td.y{color:#2f6b3a;text-align:center;font-weight:700}
td.n{color:#9a917f;text-align:center}
td.u{color:#b8873a;text-align:center}
td.ta{color:#8c3a1e;font-weight:700}
td.tb{color:#5b554d}
td.tc{color:#9a917f}
td.tier-p1{color:#8c3a1e;font-weight:700}
td.tier-p2{color:#5b554d}
td.tier-p3{color:#9a917f}
footer{padding:18px 24px 40px;color:var(--mid);font-size:12px;border-top:1px solid var(--line)}
@media (max-width:720px){
  header{padding:20px 16px 14px} h1{font-size:20px}
  section{padding:16px 16px 26px} h2{font-size:15px}
  table{font-size:12px} th,td{padding:5px 6px}
  table.stack{display:block;table-layout:auto}
  table.stack colgroup{display:none}
  table.stack tbody{display:block}
  table.stack thead{display:none}
  table.stack tr{display:block;border-bottom:2px solid var(--line);padding:8px 0}
  table.stack td{display:block;border:0;padding:2px 0;width:auto}
  table.stack td::before{content:attr(data-k) "：";color:var(--mid);font-size:11px}
}
</style></head><body>
<header><h1>atlas-bibliography-v2 · 文献底账</h1>
<p class="sub">大理白族服饰形制研究 · 目录学底账　strict = 0　publishable = 0</p>
<div class="badge" id="vp">viewport …</div></header>"""]

for fn, title, cols in TABLES:
    rows = list(csv.DictReader(open(os.path.join(HERE, fn), encoding="utf-8")))
    stack = "stack"
    ratio = sum(w for _, w in cols)
    colgroup = "<colgroup>" + "".join(f'<col style="width:{w * 100 / ratio:.2f}%">' for _, w in cols) + "</colgroup>"
    parts.append(f'<section><h2>{html.escape(title)}</h2><p class="meta">行 {len(rows)}，列 {len(cols)}。'
                 f'theme 列只显示栏目代号 T1–T8（悬停见全名）。✓ 可核　✗ 已核确认无　? unknown（未核读，不猜）</p>'
                 f'<div class="wrap"><table class="{stack.strip()}">{colgroup}'
                 "<thead><tr>" + "".join(f"<th>{ALIAS.get(c, c)}</th>" for c, _ in cols) + "</tr></thead><tbody>")
    for r in rows:
        tds = []
        for c, _ in cols:
            td = cell(r.get(c, ""), c)
            tds.append(td.replace("<td", f'<td data-k="{ALIAS.get(c, c)}"', 1))
        parts.append("<tr>" + "".join(tds) + "</tr>")
    parts.append("</tbody></table></div></section>")

parts.append("""<footer>数据源：14 个 worktree 的 49 份 literature.csv → 792 行 → 723 作品 → 627 条底账。
本页为静态验收预览，无外部依赖、无脚本请求。</footer>
<script>
(function(){var w=document.documentElement.scrollWidth,i=window.innerWidth;
var ok=w<=i;document.getElementById('vp').textContent='viewport '+i+'px / scrollWidth '+w+'px · '+(ok?'无横向溢出':'横向溢出');})();
</script></body></html>""")

open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write("\n".join(parts))
print("index.html written")
