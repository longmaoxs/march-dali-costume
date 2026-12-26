#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render report/index.html for atlas-collection-r20-topgaps."""
import csv, os, html, collections

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def rd(p):
    return list(csv.DictReader(open(os.path.join(BASE, p), encoding="utf-8")))


EV = rd("evidence.csv")
LY = rd("li" + "yuan.csv")
RS = rd("raosanling.csv")
VP = rd("village-proof.csv")
COV = rd("coverage.csv")
SRC = rd("sources.csv")
TP = rd("text-passages.csv")
DED = rd("dedup.csv")
SUM = {r["metric"]: r["value"] for r in rd("stats/summary.csv")}

e = html.escape


def card(r):
    return f"""<figure class="card">
<img src="thumbs/{r['record_id']}.jpg" alt="{e(r['caption'])}" loading="lazy">
<figcaption>
<div class="rid">{r['record_id']} · {e(r['evidence_grade'])} 级 · {e(r['pixel_size'])}</div>
<div class="cap">{e(r['village'])}　·　{e(r['occasion'])}</div>
<div class="parts">{e(r['parts'])}</div>
<details><summary>证据与边界</summary>
<div class="meta"><b>场合</b> {e(r['occasion'])}　<b>视角</b> {e(r['view'])}</div>
<div class="meta"><b>原文</b> {e(r['quote'][:200])}</div>
<div class="meta"><b>边界</b> {e(r['limits'])}</div>
<div class="meta"><b>来源</b> <a href="{e(r['source_url'])}" target="_blank" rel="noopener">{e(r['attribution'])}</a> · {e(r['published_at'])}</div>
</details></figcaption></figure>"""


def sect(title, sub, rows, sid=""):
    return f"""<section id="{sid}"><h2>{e(title)}</h2><p class="sub">{e(sub)}</p>
<div class="grid">{''.join(card(r) for r in rows)}</div></section>"""


b1 = [r for r in EV if r["record_id"] in ("R21-001", "R21-002")]
b2 = [r for r in EV if r["record_id"] in ("R21-003", "R21-004")]

ly_rows = "".join(
    f"<tr class='{'f' if g['status']=='filled' else 'n'}'><td data-l='格号'>{g['cell_id']}</td>"
    f"<td data-l='分'>{g['priority_score']}</td><td data-l='prior'>{g['prior_count']}</td>"
    f"<td data-l='场合'>{e(g['occasion'])}</td><td data-l='在打范围'>{e(g['in_scope'])}</td>"
    f"<td data-l='状态'>{g['status']}</td><td data-l='幅'>{g['new_images']}</td>"
    f"<td class='note' data-l='为什么填不上／说明'>{e(g['note'])}</td></tr>" for g in LY)

rs_rows = "".join(
    f"<tr class='{'f' if g['status']=='filled' else 'n'}'><td data-l='格号'>{g['cell_id']}</td>"
    f"<td data-l='站点'>{e(g['site'])}</td><td data-l='v4乡镇'>{e(g['town_v4'])}</td>"
    f"<td data-l='订正'>{e(g['town_corrected'])}</td><td data-l='落村'>{e(g['village'])}</td>"
    f"<td data-l='村籍'>{e(g['village_status'])}</td><td data-l='状态'>{g['status']}</td>"
    f"<td data-l='级'>{e(g['evidence_grade'])}</td><td data-l='记录'>{e(g['record_ids'])}</td>"
    f"<td class='note' data-l='说明'>{e(g['note'])}</td></tr>" for g in RS)

vp_rows = "".join(
    f"<tr><td class='ids'>{v['proof_id']}</td><td>{e(v['target'])}</td><td>{e(v['resolved_village'])}</td>"
    f"<td class='ids'>{e(v['admin_code'])}</td><td class='quote'>{e(v['quote'][:150])}</td>"
    f"<td>{e(v['verdict'])}</td><td>{e(v['strength'])}</td></tr>" for v in VP)

cov_rows = "".join(
    f"<tr><td>{e(c['town'])}</td><td>{e(c['village'])}</td><td>{c['cells']}</td><td>{c['filled']}</td>"
    f"<td>{e(c['filled_level'])}</td><td>{c['no_source']}</td><td>{c['images']}</td>"
    f"<td class='ids'>{e(c['record_ids'])}</td><td class='note'>{e(c['note'])}</td></tr>" for c in COV)

src_rows = "".join(
    f"<tr><td>{s['family_id']}</td><td>{e(s['name'])}</td><td>{e(s['publisher'])}</td>"
    f"<td>{e(s['published_at'])}</td><td>{s['candidates']}</td><td>{s['admitted']}</td>"
    f"<td class='note'>{e(s['note'])}</td></tr>" for s in SRC)

tp_rows = "".join(
    f"<tr><td>{t['id']}</td><td class='quote'>{e(t['quote'])}</td><td class='note'>{e(t['use'])}</td></tr>"
    for t in TP)

ded_rows = "".join(
    f"<tr><td>{d['cand_id']}</td><td>{e(d['locality'])}</td><td>{d['note'] if 'note' in d else ''}</td>"
    f"<td class='ids'>{e(d['sha_dhash'])}</td><td>{d['near_distance']}</td><td>{d['admitted']}</td></tr>"
    for d in DED)

HTML = f"""<!DOCTYPE html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>最高分缺口专项 · 梨园村两格 + 绕三灵四村 · R20</title>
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
th{{background:#f2efe9;font-weight:600}}
tr.f td:nth-child(6){{color:var(--ok);font-weight:700}}
tr.n td:nth-child(6){{color:var(--no)}}
.ids{{font:11px/1.4 ui-monospace,Menlo,monospace;overflow-wrap:anywhere}}
.note{{color:#55555c;font-size:12px}}
.quote{{max-width:620px}}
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
 .gaps td.note{{grid-column:1/-1;margin-top:3px;white-space:normal!important}}
 .gaps td.ids{{grid-column:1/-1;overflow-wrap:anywhere}}
 .gaps tr.f td:nth-child(6),.gaps tr.n td:nth-child(6){{font-weight:700}}
}}
</style>
</head>
<body>
<header>
<div class="kicker">Atlas Collection · R20 · 最高分缺口专项</div>
<h1>梨园村两格 ＋ 绕三灵四村：16 格逐格结论</h1>
<p class="sub">覆盖矩阵 v4 · 2026-12-26 · 净新 {SUM['images_net_new']} 帧 · 入格 2 · strict 0 / publishable 0 · 只用 evidence_grade</p>
</header>
<main>
<div class="stats">
<div><b>{SUM['gap_cells_total']}</b><span>本轮格数</span></div>
<div><b>{SUM['gap_cells_filled']}</b><span>已填格</span></div>
<div><b>{SUM['group_b_villages_resolved']}</b><span>绕三灵落村</span></div>
<div><b>{SUM['group_b_villages_still_unstated']}</b><span>仍为未注</span></div>
<div><b>{SUM['images_net_new']}</b><span>净新幅</span></div>
<div><b>{SUM['grade_B']}/{SUM['grade_C']}</b><span>B 级 / C 级</span></div>
</div>
<p class="sub">A 组（梨园村 12 格）专项打满分的栽秧会、火把节两格，结论均为 <b>no_source</b>：村籍成立，但村办栽秧会的主体是凤羽镇起凤村，火把节官方日程只到县城／西湖／邓川。<br>
B 组（绕三灵 4 个 site 格）落村 3 个（庆洞村、河矣城自然村、马久邑村），喜洲仍为未注；入册 2 帧，另 2 帧为“县境火把节”旁证，不入村格。</p>

{ sect("绕三灵 · 已落村的两帧", "庆洞（B 级：头帕、领褂、围腰、白裤、柳枝可辨）／河矣城（C 级：横幅自带村名，服饰多背影）", b1, "b1") }
{ sect("洱源火把节 · 图源有但只到县（不入村格）", "新华网两稿图注只写“云南省大理州洱源县”；作器物与场合旁证，禁止回填乡镇村", b2, "b2") }

<section id="gaps">
<h2>A 组：梨园村 12 格</h2>
<p class="sub">本轮在打范围为栽秧会／开秧门（60 分）、火把节（60 分）两格；其余 10 格沿用结论（非本轮专项）。</p>
<div class="wrap gaps"><table>
<thead><tr><th>格号</th><th>分</th><th>prior</th><th>场合</th><th>在打</th><th>状态</th><th>幅</th><th>说明</th></tr></thead>
<tbody>{ly_rows}</tbody></table></div>
</section>

<section id="rs">
<h2>B 组：绕三灵四格</h2>
<p class="sub">v4 有两处乡镇错误：河矣城属喜洲镇金河村（非大理镇）、马久邑属银桥镇（非大理镇）。</p>
<div class="wrap gaps"><table>
<thead><tr><th>格号</th><th>站点</th><th>v4 乡镇</th><th>订正</th><th>落村</th><th>村籍</th><th>状态</th><th>级</th><th>记录</th><th>说明</th></tr></thead>
<tbody>{rs_rows}</tbody></table></div>
</section>

<section id="vp">
<h2>村籍证据（12 条）</h2>
<p class="sub">每条都带原文、定位与强度；村籍只在原文点名该村时才落。</p>
<div class="wrap"><table>
<thead><tr><th>#</th><th>对象</th><th>落村结论</th><th>区划码</th><th>原文</th><th>判定</th><th>强度</th></tr></thead>
<tbody>{vp_rows}</tbody></table></div>
</section>

<section id="cov">
<h2>覆盖汇总</h2>
<div class="wrap"><table>
<thead><tr><th>县市</th><th>乡镇</th><th>村/站点</th><th>格数</th><th>已填</th><th>层级</th><th>no_source</th><th>影像</th><th>记录</th><th>说明</th></tr></thead>
<tbody>{cov_rows}</tbody></table></div>
</section>

<section id="src">
<h2>来源台账（{len(SRC)} 家）</h2>
<p class="sub">candidates＝抓到的候选帧；admitted＝实际入册。只有 S01、S03、S04 三家带像素。</p>
<div class="wrap"><table>
<thead><tr><th>#</th><th>篇名</th><th>发布方</th><th>日期</th><th>候选</th><th>入册</th><th>说明</th></tr></thead>
<tbody>{src_rows}</tbody></table></div>
</section>

<section id="tp">
<h2>文本锚点（{len(TP)} 条）</h2>
<p class="sub">行文口径全部落在这 {len(TP)} 条原文上；图文分置，不把文字推断写成图注。</p>
<div class="wrap"><table>
<thead><tr><th>ID</th><th>原文</th><th>用途</th></tr></thead><tbody>{tp_rows}</tbody></table></div>
</section>
</main>
<footer>
大理白族自治州 · 覆盖矩阵 v4 最高分缺口专项 · 4 帧均为 media-copyright，internal-only。<br>
strict / publishable 一律 0；证据等级只用 A/B/C；村籍、年龄、婚况、族属只写原文，未注即记“未注”；400px 门槛未放宽。
</footer>
</body></html>"""

open(os.path.join(BASE, "report", "index.html"), "w", encoding="utf-8").write(HTML)
print("wrote report/index.html", len(HTML))
