# -*- coding: utf-8 -*-
"""把本轮 4 张表渲染成 report/index.html（1280 / 390 双视口验收用）。"""
import csv
import html
import os

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "report")
os.makedirs(OUT, exist_ok=True)

SECTIONS = [
    ("mourning-firsthand.csv", "一 · 孝布长宽（第一手）", "mf_id",
     [("place", "地点"), ("item", "对象"), ("size_text", "原文数值"),
      ("size_tier", "档位"), ("measure_kind", "量取对象"), ("who", "谁用"),
      ("firsthand", "第一手"), ("chi_unit_evidence", "尺制")]),
    ("apron-widths.csv", "二 · 围腰宽（逐县）", "aw_id",
     [("place", "地点"), ("garment", "衣件"), ("size_text", "原文数值"),
      ("length_cm", "长 cm"), ("upper_width_cm", "上口 cm"),
      ("lower_width_cm", "下口／摆 cm"), ("trim_width_cm", "镶边 cm"),
      ("firsthand", "第一手")]),
    ("bridal-yardage.csv", "三 · 新娘装全套用料", "by_id",
     [("place", "地点"), ("target", "对象"), ("given", "原文给出"),
      ("given_unit", "给出单位"), ("yardage_full_set", "全套用布"), ("status", "状态")]),
    ("candidates.csv", "四 · candidates（可核但未入主表）", "cnd_id",
     [("group", "组"), ("place", "地点"), ("topic", "题目"),
      ("size_text", "原文数值"), ("why_candidate", "为何不入主表")]),
]

COUNTS = {}
for fn, *_ in SECTIONS:
    with open(os.path.join(D, fn), encoding="utf-8-sig") as f:
        COUNTS[fn] = len(list(csv.DictReader(f)))
TOTAL = sum(COUNTS.values())


def esc(s):
    return html.escape(str(s or ""))


CSS = """
:root{--ink:#1b1b1f;--mid:#5b5b66;--line:#dcd8d0;--paper:#faf8f4;--accent:#8a3324;--zero:#a8261a;}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);
 font:15px/1.75 -apple-system,"PingFang SC","Songti SC",serif;}
.wrap{max-width:1120px;margin:0 auto;padding:40px 28px 72px;}
h1{font-size:27px;line-height:1.35;margin:0 0 6px;letter-spacing:.02em;}
.sub{color:var(--mid);font-size:13.5px;margin-bottom:22px;}
.rule{height:2px;background:var(--accent);width:64px;margin:0 0 26px;}
.meta{border:1px solid var(--line);background:#fff;padding:16px 18px;margin-bottom:24px;font-size:13.5px;color:#3d3d45;}
.meta b{color:var(--accent);}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:30px;}
.card{background:#fff;border:1px solid var(--line);padding:12px 13px;}
.card .n{font:600 22px/1 Georgia,serif;color:var(--accent);}
.card .t{font-size:12.5px;color:var(--mid);margin-top:4px;line-height:1.5;}
h2{font-size:17px;margin:34px 0 4px;padding-bottom:6px;border-bottom:1px solid var(--line);}
.row{background:#fff;border:1px solid var(--line);border-left:3px solid var(--accent);
 padding:14px 16px;margin-bottom:10px;}
.row .hd{font-size:13px;color:var(--mid);margin-bottom:6px;}
.row .hd b{color:var(--ink);}
blockquote{margin:0 0 8px;padding:8px 12px;background:#f6f3ed;border-left:2px solid #c9c2b4;
 font-size:13.5px;line-height:1.8;color:#26262b;}
dl{display:grid;grid-template-columns:104px 1fr;gap:2px 10px;margin:0;font-size:12.5px;}
dt{color:var(--mid);}
dd{margin:0;color:#33333a;word-break:break-word;}
.tag{display:inline-block;font-size:11px;padding:1px 7px;border:1px solid var(--line);
 border-radius:2px;color:var(--mid);margin-left:6px;background:#faf8f4;}
.zero{border:1px solid #d8b9a8;background:#fdf4ef;padding:14px 16px;margin:18px 0 28px;font-size:13.5px;}
.zero b{color:var(--zero);}
.warn{border:1px solid #d8b8a8;background:#fbf3ee;padding:14px 16px;margin:28px 0;font-size:13.5px;}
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
<title>实测专攻：孝布长宽 · 围腰宽 · 新娘装用料（R20）</title><style>{CSS}</style></head><body><div class="wrap">
<h1>实测专攻：孝布长宽 · 围腰宽 · 新娘装全套用料</h1>
<div class="sub">R20 · 大理白族服饰图鉴 · 只计第一手、只计净新 · 2026-12-26</div>
<div class="rule"></div>
<div class="meta">四张表共 <b>{TOTAL}</b> 条（孝布 4／围腰 3／新娘装 5／candidates 11）。
<b>strict=0、publishable=0</b>，只用 evidence_grade。凡原文未标尺制一律 unknown，
note 内并列 35.5 与 33.33 两种尺长的差，不择一、不折算。
上一路已收的剑川“六尺／八尺”（M01／M02）、马登“三尺五”（M03）、鹤庆“方方二尺四”（E01）不再计数。</div>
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
        parts.append('<div class="row">')
        parts.append(f'<div class="hd"><b>{esc(r[idk])}</b>　{esc(r.get(cols[0][0],"") or r.get(cols[1][0],""))}'
                     f'　<span class="tag">grade {esc(r.get("evidence_grade","—"))}</span></div>')
        parts.append(f'<blockquote>{esc(r.get("quote_verbatim",""))}</blockquote>')
        parts.append("<dl>")
        for k, lab in cols[1:]:
            parts.append(f"<dt>{esc(lab)}</dt><dd>{esc(r.get(k,''))}</dd>")
        parts.append(f"<dt>来源</dt><dd>{esc(r.get('source_title',''))}</dd>")
        if r.get("locator"):
            parts.append(f"<dt>可核定位</dt><dd>{esc(r.get('locator'))}</dd>")
        note = r.get("note") or ""
        if note:
            parts.append(f"<dt>判注</dt><dd>{esc(note)}</dd>")
        parts.append("</dl></div>")
    if fn == "bridal-yardage.csv":
        parts.append('<div class="zero"><b>结论：新娘装全套用料 = 仍为 0。</b>'
                     '五条记录分别给的是“男装 2.4 丈／套”“5 人一年布票指标”“过礼 4—6 套（每套 5 件）”'
                     '“大礼 18／26 套”“云龙嫁妆 20 套”——件数、配额、套数都有，'
                     '<b>没有一条给出新娘装全套的尺数</b>，也没有一条允许把“一匹／一套”折成尺。</div>')

parts.append("""<div class="warn"><b>四条风险，须随表一起引用：</b><br>
1. 鹤庆甸南围腰两稿冲突：州政府页镶边 <b>14 厘米</b>、县政府页 <b>16 厘米</b>，主体三数 72／72／96 一致——
两条各自成条，<b>不合并、不取中</b>，做图前须回调其一。<br>
2. 大理江尾沙坪藏品卡的“围腰74厘米”<b>未点明是长还是宽</b>，本表按语序读作长，属定位明确而读数待考。<br>
3. 鹤庆“方方二尺四左右”可能是<b>衣尾</b>而非围腰（同源文本另有一句“衣尾是二尺四长的一块布”）——
上一路 E01／E02 的归属歧义未解，围腰的尺制宽度仍为 0。<br>
4. 剑川／洱源／云龙三县的<b>围腰宽全部为 0</b>：剑川只有腰带 2 米，洱源只有色别，云龙只有刺绣部位；
这不是漏查，是逐县查过后的空档（见 candidates C08／C09）。</div>
</div></body></html>""")

with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write("\n".join(parts))
print("report/index.html", TOTAL, "条")
