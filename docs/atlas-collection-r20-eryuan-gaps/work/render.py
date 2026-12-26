#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render report/index.html for atlas-collection-r20-eryuan-gaps."""
import csv, os, html, collections, json

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def rd(p):
    return list(csv.DictReader(open(os.path.join(BASE, p), encoding="utf-8")))


EV = rd("evidence.csv")
GAP = rd("gap-fill-report.csv")
COV = rd("coverage.csv")
SRC = rd("sources.csv")
TP = rd("text-passages.csv")
SUM = {r["metric"]: r["value"] for r in rd("stats/summary.csv")}

by_v = collections.defaultdict(list)
for r in EV:
    by_v[r["village"]].append(r)

VILLAGES = ["凤翔村", "起凤村", "松鹤村（会场）", "未注（县境）", "未注（镇域）", "未注（西湖六村七岛）"]

e = html.escape


def card(r):
    return f"""<figure class="card">
<img src="thumbs/{r['record_id']}.jpg" alt="{e(r['caption'])}" loading="lazy">
<figcaption>
<div class="rid">{r['record_id']} · {e(r['evidence_grade'])} 级 · {e(r['pixel_size'])}</div>
<div class="cap">{e(r['caption'])}</div>
<div class="parts">{e(r['parts'])}</div>
<details><summary>证据与边界</summary>
<div class="meta"><b>场合</b> {e(r['occasion'])}　<b>视角</b> {e(r['view'])}</div>
<div class="meta"><b>原文</b> {e(r['quote'][:220])}…</div>
<div class="meta"><b>边界</b> {e(r['limits'])}</div>
<div class="meta"><b>来源</b> <a href="{e(r['source_url'])}" target="_blank" rel="noopener">{e(r['attribution'])}</a> · {e(r['published_at'])}</div>
</details></figcaption></figure>"""


def sect(title, sub, rows, sid=""):
    return f"""<section id="{sid}"><h2>{e(title)}</h2><p class="sub">{e(sub)}</p>
<div class="grid">{''.join(card(r) for r in rows)}</div></section>"""


secs = []
secs.append(sect("凤翔村 · 凤羽镇", "李琴一家为主线；村籍、族属、凤凰帽称谓均有原文（S02）", by_v["凤翔村"], "fx"))
secs.append(sect("起凤村 · 凤羽镇", "第八届栽秧节：起旗、插秧、运秧、舞台（S08）", by_v["起凤村"], "qc"))
secs.append(sect("松鹤村会场 · 茈碧湖镇", "梅花文化季巡游与走秀；队伍来自九乡镇，落站点级（S06）", by_v["松鹤村（会场）"], "sh"))
secs.append(sect("右所镇 · 西湖（村籍未注）", "水上火把节彩排：船上、桥头、巡游（S03）", by_v["未注（西湖六村七岛）"], "xh"))
secs.append(sect("洱源县境 · 未注村", "栽秧会秧旗与盛装队列（S01）", by_v["未注（县境）"], "cty"))
secs.append(sect("凤羽镇 · 未注村", "斜侧、器物、田间与群像；只到镇级（S02）", by_v["未注（镇域）"], "fyz"))

gap_rows = "".join(
    f"<tr class='{'f' if g['status']=='filled' else 'n'}'><td data-l='格号'>{g['cell_id']}</td><td data-l='乡镇'>{e(g['town'])}</td><td data-l='村'>{e(g['village'])}</td>"
    f"<td data-l='场合'>{e(g['occasion'])}</td><td data-l='prior'>{g['prior_count']}</td><td data-l='状态'>{g['status']}</td><td data-l='层级'>{g['level']}</td>"
    f"<td class='ids' data-l='记录'>{e(g['record_ids'])}</td><td data-l='幅'>{g['new_images']}</td><td class='note' data-l='说明'>{e(g['note'])}</td></tr>"
    for g in GAP)

cov_rows = "".join(
    f"<tr><td>{e(c['town'])}</td><td>{e(c['village'])}</td><td>{c['cells']}</td><td>{c['filled']}</td>"
    f"<td>{e(c['filled_level'])}</td><td>{c['no_source']}</td><td>{c['images']}</td><td class='ids'>{e(c['record_ids'])}</td>"
    f"<td class='note'>{e(c['note'])}</td></tr>" for c in COV)

src_rows = "".join(
    f"<tr><td>{s['family_id']}</td><td>{e(s['name'])}</td><td>{e(s['publisher'])}</td><td>{e(s['published_at'])}</td>"
    f"<td>{s['candidates']}</td><td>{s['admitted']}</td><td class='note'>{e(s['note'])}</td></tr>" for s in SRC)

tp_rows = "".join(
    f"<tr><td>{t['id']}</td><td class='quote'>{e(t['quote'])}</td><td class='note'>{e(t['use'])}</td></tr>" for t in TP)

HTML = f"""<!DOCTYPE html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>洱源县缺口补拍验收 · R20</title>
<style>
:root{{--ink:#1c1c1e;--mute:#6b6b70;--line:#e3e0da;--bg:#faf8f4;--accent:#2f5d8a;--ok:#2f6b46;--no:#8a4b2f}}
*{{box-sizing:border-box}}
body{{margin:0;max-width:100vw;overflow-x:hidden;background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,"PingFang SC","Noto Sans SC",system-ui,sans-serif}}
header{{padding:36px 28px 20px;border-bottom:1px solid var(--line);background:#fff}}
h1{{margin:0 0 6px;font-size:26px;letter-spacing:.02em;overflow-wrap:anywhere}}
.kicker{{font-size:12px;letter-spacing:.16em;color:var(--mute);text-transform:uppercase}}
.sub{{color:var(--mute);margin:.3em 0 0;font-size:14px}}
main{{max-width:1180px;margin:0 auto;padding:0 20px 64px}}
.stats{{display:grid;grid-template-columns:repeat(6,1fr);gap:1px;background:var(--line);border:1px solid var(--line);margin:22px 0 8px}}
.stats div{{background:#fff;padding:14px 12px}}
.stats b{{display:block;font-size:24px;line-height:1.1}}
.stats span{{font-size:12px;color:var(--mute)}}
section{{margin:38px 0 0}}
h2{{font-size:18px;margin:0 0 4px;padding-top:8px;border-top:2px solid var(--ink)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:16px;margin-top:16px}}
.card{{margin:0;background:#fff;border:1px solid var(--line);display:flex;flex-direction:column}}
.card img{{width:100%;height:210px;object-fit:cover;display:block;background:#eee}}
figcaption{{padding:10px 12px 12px;font-size:13px}}
.rid{{font:11px/1.4 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--accent);letter-spacing:.04em}}
.cap{{font-weight:600;margin:4px 0 6px;font-size:14px}}
.parts{{color:#3d3d42}}
details{{margin-top:8px}}summary{{cursor:pointer;color:var(--accent);font-size:12px}}
.meta{{font-size:12px;color:#4a4a50;margin-top:4px}}
table{{width:100%;border-collapse:collapse;margin-top:14px;font-size:12.5px;background:#fff}}
th,td{{border-bottom:1px solid var(--line);padding:7px 8px;text-align:left;vertical-align:top}}
th{{background:#f2efe9;font-weight:600;position:sticky;top:0}}
tr.f td:nth-child(6){{color:var(--ok);font-weight:700}}
tr.n td:nth-child(6){{color:var(--no)}}
.ids{{font:11px/1.4 ui-monospace,Menlo,monospace;overflow-wrap:anywhere}}
.note{{color:#55555c;font-size:12px}}
.wrap table td:nth-child(1),.wrap table td:nth-child(2),.wrap table td:nth-child(3),.wrap table td:nth-child(4),.wrap table td:nth-child(5),.wrap table td:nth-child(6),.wrap table td:nth-child(7){{white-space:nowrap}}
.wrap table td:nth-child(4),.wrap table th:nth-child(4){{min-width:104px}}
.wrap table td:nth-child(9),.wrap table th:nth-child(9){{min-width:340px}}
.wrap table td:nth-child(8),.wrap table th:nth-child(8){{min-width:150px}}
.quote{{max-width:640px}}
.wrap{{overflow-x:auto;max-width:100%;-webkit-overflow-scrolling:touch}}
footer{{max-width:1180px;margin:40px auto 0;padding:18px 20px 60px;color:var(--mute);font-size:12px;border-top:1px solid var(--line)}}
@media (max-width:820px){{
 .stats{{grid-template-columns:repeat(2,1fr)}}
 .grid{{grid-template-columns:1fr}}
 .card img{{height:auto;max-height:320px}}
 table{{min-width:920px}}
 .quote{{max-width:520px}}
 .wrap.gaps{{overflow-x:visible}}
 .gaps table{{min-width:0;display:block;font-size:13px}}
 .gaps thead{{display:none}}
 .gaps tbody,.gaps tr{{display:block}}
 .gaps tr{{display:grid;grid-template-columns:1fr 1fr;gap:2px 10px;padding:9px 2px;border-bottom:1px solid var(--line)}}
 .gaps td{{display:block;border:0;padding:0;white-space:normal!important;min-width:0!important}}
 .gaps td:empty{{display:none}}
 .gaps td::before{{content:attr(data-l);display:inline;color:var(--mute);font-size:10.5px;margin-right:4px}}
 .gaps td.note{{grid-column:1/-1;margin-top:3px;white-space:normal!important;min-width:0!important}}
 .gaps td.ids{{grid-column:1/-1;overflow-wrap:anywhere}}
 .gaps tr.f td:nth-child(6),.gaps tr.n td:nth-child(6){{font-weight:700}}
}}
</style>
</head>
<body>
<header>
<div class="kicker">Atlas Collection · R20 · 洱源县缺口补拍</div>
<h1>洱源县 123 个缺口格：逐格结论与入册影像</h1>
<p class="sub">覆盖矩阵 v4 · 2026-12-26 · {SUM['images_net_new']} 帧净新（候选 {SUM['images_candidates']} 帧，{SUM['images_duplicate_excluded']} 帧与库内同图作废）· strict 0 / publishable 0 · 只用 evidence_grade</p>
</header>
<main>
<div class="stats">
<div><b>{SUM['gap_cells_total']}</b><span>缺口格</span></div>
<div><b>{SUM['gap_cells_filled']}</b><span>已填格</span></div>
<div><b>{SUM['gap_cells_filled_village']}</b><span>村籍已明</span></div>
<div><b>{SUM['gap_cells_no_source']}</b><span>no_source</span></div>
<div><b>{SUM['images_net_new']}</b><span>净新幅</span></div>
<div><b>{SUM['grade_B']}/{SUM['grade_C']}</b><span>B 级 / C 级</span></div>
</div>
<p class="sub">{SUM['gap_cells_filled']} 格入账：{SUM['gap_cells_filled_village']} 格有村籍原文（凤翔村、起凤村），{SUM['gap_cells_filled_town_or_site']} 格只到乡镇或站点（西湖水上火把节、松鹤村梅林会场）。其余 {SUM['gap_cells_no_source']} 格逐格写明缺在哪一环；另有 2 格候选被判为库内同图（起凤村劳作、表演），按 0 净新记 no_source 并标注原库记录。</p>
{''.join(secs)}
<section id="gaps">
<h2>逐格结论（123 行）</h2>
<p class="sub">filled＝本轮有影像入账（level 列标明村/乡镇/站点）；no_source＝本轮公开渠道无可判服饰帧，note 写明缺在哪一环。</p>
<div class="wrap gaps"><table>
<thead><tr><th>格号</th><th>乡镇</th><th>村</th><th>场合</th><th>prior</th><th>状态</th><th>层级</th><th>记录</th><th>幅</th><th>说明</th></tr></thead>
<tbody>{gap_rows}</tbody></table></div>
</section>
<section id="cov">
<h2>村与站点覆盖</h2>
<p class="sub">按 v4 的 11 个 location_key 逐条汇总；“未注”行是不入村格的县/镇/站点级入账。</p>
<div class="wrap"><table>
<thead><tr><th>乡镇</th><th>村/站点</th><th>格数</th><th>已填</th><th>层级</th><th>no_source</th><th>影像</th><th>记录</th><th>说明</th></tr></thead>
<tbody>{cov_rows}</tbody></table></div>
</section>
<section id="src">
<h2>来源台账（14 家）</h2>
<p class="sub">candidates＝抓到的候选帧；admitted＝实际入册。云南网 img-issue 宿主全站 404，S02 改取同稿转载页原图，S04 因无法取得像素未计数。</p>
<div class="wrap"><table>
<thead><tr><th>#</th><th>篇名</th><th>发布方</th><th>日期</th><th>候选</th><th>入册</th><th>说明</th></tr></thead>
<tbody>{src_rows}</tbody></table></div>
</section>
<section id="tp">
<h2>文本锚点（20 条）</h2>
<p class="sub">行文口径全部落在这 20 条原文上；图文分置，不把文字推断写成图注。</p>
<div class="wrap"><table>
<thead><tr><th>ID</th><th>原文</th><th>用途</th></tr></thead><tbody>{tp_rows}</tbody></table></div>
</section>
</main>
<footer>
洱源县（大理白族自治州）· 覆盖矩阵 v4 缺口补拍 · 24 帧均为 media-copyright，internal-only。<br>
strict / publishable 一律 0；证据等级只用 A/B/C。村籍、年龄、婚况、族属只写原文，未注即记“未注”。
</footer>
</body></html>"""

open(os.path.join(BASE, "report", "index.html"), "w", encoding="utf-8").write(HTML)
print("wrote report/index.html", len(HTML))
