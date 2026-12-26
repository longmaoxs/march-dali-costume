# -*- coding: utf-8 -*-
"""把 5 张 CSV 渲染成可验收的 report/index.html（1280 / 390 双视口）。"""
import csv
import html
import os

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "report")
os.makedirs(OUT, exist_ok=True)

SECTIONS = [
    ("units-yunnan.csv", "一 · 云南与大理旧尺实测关系", "unit_id",
     [("unit_name", "计量单位"), ("region", "地域"), ("relation_cm", "原文关系"),
      ("record_type", "记录性质"), ("locator", "出处位置")]),
    ("exact-widths.csv", "二 · 几尺几寸的原文尺幅", "ex_id",
     [("part", "部位"), ("place", "地点"), ("size_text", "原文尺数"),
      ("tier", "档位"), ("measure_kind", "量取对象")]),
    ("fabric-new.csv", "三 · 用布丈数", "fab2_id",
     [("place", "地点"), ("material_or_garment", "布／衣"), ("size_text", "原文数值"),
      ("record_type", "记录性质")]),
    ("mourning-measures.csv", "四 · 孝服尺幅与孝布颜色", "mo_id",
     [("place", "地点"), ("route", "来源路径"), ("item", "对象"),
      ("size_text", "原文尺数"), ("size_tier", "档位"), ("who_wears", "谁戴"),
      ("color_system", "颜色"), ("firsthand", "第一手")]),
    ("conversion-audit.csv", "五 · 换算审计", "cv_id",
     [("formula_verbatim", "原式"), ("who_states", "提出者"),
      ("audit_result", "审计结论"), ("usable_for_garment", "可否用于服饰")]),
]

COUNTS = {}
for fn, *_ in SECTIONS:
    with open(os.path.join(D, fn), encoding="utf-8-sig") as f:
        COUNTS[fn] = len(list(csv.DictReader(f)))
TOTAL = sum(COUNTS.values())


def esc(s):
    return html.escape(str(s or ""))


CSS = """
:root{--ink:#1b1b1f;--mid:#5b5b66;--line:#dcd8d0;--paper:#faf8f4;--accent:#8a3324;}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);
 font:15px/1.75 -apple-system,"PingFang SC","Songti SC",serif;}
.wrap{max-width:1120px;margin:0 auto;padding:40px 28px 72px;}
h1{font-size:27px;line-height:1.35;margin:0 0 6px;letter-spacing:.02em;}
.sub{color:var(--mid);font-size:13.5px;margin-bottom:22px;}
.rule{height:2px;background:var(--accent);width:64px;margin:0 0 26px;}
.meta{border:1px solid var(--line);background:#fff;padding:16px 18px;margin-bottom:26px;font-size:13.5px;color:#3d3d45;}
.meta b{color:var(--accent);}
.cards{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-bottom:30px;}
.card{background:#fff;border:1px solid var(--line);padding:12px 13px;}
.card .n{font:600 22px/1 Georgia,serif;color:var(--accent);}
.card .t{font-size:12.5px;color:var(--mid);margin-top:4px;line-height:1.5;}
h2{font-size:17px;margin:34px 0 4px;padding-bottom:6px;border-bottom:1px solid var(--line);}
.lede{font-size:13px;color:var(--mid);margin:6px 0 14px;}
.row{background:#fff;border:1px solid var(--line);border-left:3px solid var(--accent);
 padding:14px 16px;margin-bottom:10px;}
.row .hd{font-size:13px;color:var(--mid);margin-bottom:6px;}
.row .hd b{color:var(--ink);}
blockquote{margin:0 0 8px;padding:8px 12px;background:#f6f3ed;border-left:2px solid #c9c2b4;
 font-size:13.5px;line-height:1.8;color:#26262b;}
dl{display:grid;grid-template-columns:96px 1fr;gap:2px 10px;margin:0;font-size:12.5px;}
dt{color:var(--mid);}
dd{margin:0;color:#33333a;}
.tag{display:inline-block;font-size:11px;padding:1px 7px;border:1px solid var(--line);
 border-radius:2px;color:var(--mid);margin-left:6px;background:#faf8f4;}
.warn{border:1px solid #d8b9a8;background:#fdf4ef;padding:14px 16px;margin:28px 0;font-size:13.5px;}
.warn b{color:var(--accent);}
@media(max-width:820px){
 .wrap{padding:24px 16px 56px}
 h1{font-size:21px}
 .cards{grid-template-columns:repeat(2,1fr)}
 dl{grid-template-columns:1fr;gap:0}
 dt{margin-top:6px}
 .row{padding:12px 13px}
 blockquote{font-size:13px}
}
"""

parts = [f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>尺寸原文·第二路：五项专攻（R20）</title><style>{CSS}</style></head><body><div class="wrap">
<h1>尺寸原文·第二路：五项专攻</h1>
<div class="sub">R20 · 大理白族服饰图鉴 · 只录原文，非原文不录 · 2026-12-26</div>
<div class="rule"></div>
<div class="meta">五张表共 <b>{TOTAL}</b> 条。<b>strict=0、publishable=0</b>，只保留 evidence_grade；
凡换算一律进 <i>conversion-audit.csv</i> 登记原式，任何表内都不做尺→厘米折算。
上一路 81 条（明确 59／约数 13／相对 9）中五项为 0，本轮只打这五项。</div>
<div class="cards">"""]
for fn, title, *_ in SECTIONS:
    short = title.split("· ")[-1]
    parts.append(f'<div class="card"><div class="n">{COUNTS[fn]}</div>'
                 f'<div class="t">{esc(short)}</div></div>')
parts.append("</div>")

for fn, title, idk, cols in SECTIONS:
    with open(os.path.join(D, fn), encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    parts.append(f"<h2>{esc(title)}　<span class='tag'>{len(rows)} 条</span></h2>")
    for r in rows:
        head = r[idk]
        name = r.get(cols[0][0], "")
        parts.append('<div class="row">')
        parts.append(f'<div class="hd"><b>{esc(head)}</b>　{esc(name)}'
                     f'　<span class="tag">grade {esc(r.get("evidence_grade","—"))}</span></div>')
        parts.append(f'<blockquote>{esc(r.get("quote_verbatim",""))}</blockquote>')
        parts.append("<dl>")
        for k, lab in cols[1:]:
            parts.append(f"<dt>{esc(lab)}</dt><dd>{esc(r.get(k,''))}</dd>")
        parts.append(f"<dt>来源</dt><dd>{esc(r.get('source_title',''))}</dd>")
        note = r.get("note") or ""
        if note:
            parts.append(f"<dt>判注</dt><dd>{esc(note)}</dd>")
        parts.append("</dl></div>")

parts.append("""<div class="warn"><b>四条风险，须随表一起引用：</b><br>
1. 大理老尺 37.6 厘米出自单篇论文的括注，同句又写“1尺≈32厘米”，该文自算的“9尺=320厘米”三者不能同时成立——<b>37.6 可引，但不可据此几何换算</b>。<br>
2. 剑川孝布三档并存：本城“八尺／六尺”（明确数值）、马登“三尺五左右”（约数），同一县内相差一倍以上，<b>不取舍、不平均、不合并</b>；六尺八尺的尺制一律 unknown。<br>
3. 围腰只有“方方二尺四左右”一条约数，<b>全县逐字的“宽几尺几寸”仍未取得</b>。<br>
4. 一套新娘装的用布丈数，五路检索只得到件数、工时与价钱，<b>用布数仍为 0</b>。</div>
</div></body></html>""")

with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write("\n".join(parts))
print("report/index.html", TOTAL, "条")
