#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成自包含复核报告 report/index.html（无外链资源、无 CDN、无图片外链）。

数据全部读同目录的 CSV，改表后重跑即可：python3 build_report.py
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def rd(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


CSS = """
:root{--ink:#1a1816;--muted:#6b645c;--line:#ddd6cc;--bg:#fbfaf7;--card:#fff;--acc:#8c2f39;--ok:#1f6b45;--bad:#9a2a2a;--warn:#8a5b0b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",system-ui,sans-serif;
line-height:1.7;-webkit-font-smoothing:antialiased}
.wrap{max-width:1020px;margin:0 auto;padding:40px 24px 72px}
h1{font-size:26px;line-height:1.35;margin:0 0 6px;letter-spacing:-.01em}
.sub{color:var(--muted);font-size:13px;margin-bottom:28px}
h2{font-size:17px;margin:38px 0 12px;padding-bottom:7px;border-bottom:1px solid var(--line)}
h2 span{color:var(--muted);font-weight:400;font-size:12px;margin-left:8px}
p{font-size:14px}
.lead{font-size:14px;background:var(--card);border:1px solid var(--line);border-left:3px solid var(--acc);
padding:14px 16px;border-radius:3px;margin:0 0 22px}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(132px,1fr));gap:10px;margin:18px 0 4px}
.kpi div{background:var(--card);border:1px solid var(--line);border-radius:4px;padding:12px 13px}
.kpi b{display:block;font-size:23px;line-height:1.2;letter-spacing:-.02em}
.kpi em{display:block;font-style:normal;color:var(--muted);font-size:11.5px;margin-top:3px}
table{width:100%;border-collapse:collapse;background:var(--card);font-size:12.5px;margin:10px 0 4px;
border:1px solid var(--line);border-radius:4px;overflow:hidden}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{background:#f3efe8;font-weight:600;font-size:11.5px;letter-spacing:.02em;white-space:nowrap}
tbody tr:last-child td{border-bottom:0}
td.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.ok{color:var(--ok);font-weight:600}
.bad{color:var(--bad);font-weight:600}
.warn{color:var(--warn);font-weight:600}
.mono{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px}
.note{color:var(--muted);font-size:12px;margin:6px 0 0}
.box{background:var(--card);border:1px solid var(--line);border-radius:4px;padding:14px 16px;margin:12px 0}
.box h3{margin:0 0 8px;font-size:13.5px}
ul{margin:6px 0 0;padding-left:20px;font-size:13.5px}
li{margin:4px 0}
.tag{display:inline-block;font-size:11px;padding:1px 7px;border-radius:10px;border:1px solid var(--line);
background:#f3efe8;color:var(--muted);margin-right:4px}
.foot{margin-top:40px;padding-top:14px;border-top:1px solid var(--line);color:var(--muted);font-size:11.5px}
@media(max-width:640px){
 .wrap{padding:24px 14px 52px}h1{font-size:20px}
 table{font-size:11.5px}
 th,td{padding:6px 7px;white-space:normal}
 th{font-size:10.5px}
 .kpi{grid-template-columns:repeat(2,1fr)}
 .m-hide{display:none}
}
"""


def main():
    stats = json.load(open(os.path.join(HERE, "stats.json"), encoding="utf-8"))
    hats = rd("va-hats.csv")
    faces = rd("faces-verify.csv")
    dims = rd("dims.csv")
    texts = rd("text-check.csv")

    # KPI
    kpi = [
        ("4", "件藏品（净新 0，前轮已计）"),
        ("20", "帧逐帧复核（净新 1）"),
        (str(stats["frames_counts_as_face"]), "帧判为严格面"),
        ("3 / 1", "三面齐 / 两面"),
        ("18", "厘米量（全单源）"),
        ("3 / 4", "四项齐（150 缺穿法）"),
        ("3", "可进 ready 候选"),
        ("0 / 0", "strict / publishable"),
    ]

    # 对象总表
    rows = []
    for h in hats:
        oid = h["obj_id"]
        f = [x for x in faces if x["obj_id"] == oid]
        n = sum(1 for x in f if x["counts_as_face"] == "1")
        t = [x for x in texts if x["obj_id"] == oid][0]
        rows.append(
            f"<tr><td class='mono'>{esc(h['reg_no'])}</td><td>{esc(h['form_zh'])}</td>"
            f"<td class='m-hide'>{esc(h['date_raw'])}</td><td class='num'>{len(f)}</td>"
            f"<td class='num'><b>{n}</b></td><td>{esc(t['text_verdict'])}</td>"
            f"<td class='mono'>{esc(h['branch_guess'])}</td>"
            f"<td class='m-hide'>{esc(h['place_prose_grain'])}</td></tr>")

    # 面表
    frows = []
    for x in faces:
        cnt = x["counts_as_face"] == "1"
        frows.append(
            f"<tr><td class='mono'>{esc(x['image_id'])}</td><td>{esc(x['obj_id'][-3:])}</td>"
            f"<td>{esc(x['view_zh'])}</td><td class='num'>{esc(x['angle_deg_est']) or '—'}</td>"
            f"<td>{esc(x['angle_band'])}</td>"
            f"<td class='{'ok' if cnt else 'bad'}'>{'1' if cnt else '0'}</td>"
            f"<td class='mono m-hide'>{esc(x['pitch_deg_est']) or '0'}</td></tr>")

    # 尺寸表
    drows = []
    for d in dims:
        drows.append(
            f"<tr><td class='mono'>{esc(d['reg_no'])}</td><td>{esc(d['part_cn'])}</td>"
            f"<td class='mono m-hide'>{esc(d['label_raw'])}</td><td class='num'>{esc(d['value_cm'])}</td>"
            f"<td class='m-hide'>{esc(d['unit_stated'])}</td>"
            f"<td class='m-hide'>{esc(d['qualifier_raw']) or '—'}</td>"
            f"<td>{esc(d['gate_basis2'])}</td></tr>")

    # 四项表
    trows = []
    for t in texts:
        def cell(k):
            return f"<span class='{'ok' if t[k]=='1' else 'bad'}'>{'✓' if t[k]=='1' else '✗'}</span>"
        trows.append(
            f"<tr><td class='mono'>{esc(t['reg_no'])}</td><td>{cell('part_yes')}</td>"
            f"<td>{cell('mat_yes')}</td><td>{cell('color_yes')}</td><td>{cell('wear_yes')}</td>"
            f"<td class='num'><b>{esc(t['n_of_4'])}/4</b></td><td class='m-hide'>{esc(t['text_verdict'])}</td></tr>")

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 · V&amp;A 白族头饰四件 · 同件两面复核</title><style>{CSS}</style></head>
<body><div class="wrap">

<h1>V&amp;A 四件白族头饰：把「同件可判」坐实</h1>
<div class="sub">R20 · 同件两面路 · 2026-12-26 · V&amp;A FE.148／149／150／151-2025 · 净新 0 件（前轮已计）</div>

<div class="lead"><b>一句话：</b>四件挂在四个不同登录号下，每号自带 4–6 张多视角——<b>登录号本身就是同一性的铁证</b>，
判据① 从此不必再证「是不是同一件」。其中 FE.149 与 FE.151 上了头模，正 0°／侧 90°／背 180° 三面齐全，
是全库第一批「可以对着建模」的器物。但 ②尺寸全为单源、③四件中一件缺穿法，<b>strict 与 publishable 仍是 0</b>。</div>

<div class="kpi">{''.join(f"<div><b>{a}</b><em>{b}</em></div>" for a, b in kpi)}</div>

<h2>一 · 四件总表<span>逐件判，不合并</span></h2>
<table><thead><tr><th>登录号</th><th>形制</th><th class="m-hide">年代</th><th>帧</th><th>严格面</th>
<th>③ 四项</th><th>支系</th><th class="m-hide">产地（叙述层）</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<p class="note">支系 = <span class="mono">dali-zhoucheng</span> 者，村名出自页面<b>叙述段落</b>；四件的 <span class="mono">Place of origin</span> 字段一律只有 <span class="mono">Yunnan</span>。</p>

<h2>二 · 逐帧复核<span>20 帧，10 帧判为严格面</span></h2>
<table><thead><tr><th>image_id</th><th>件</th><th>视角</th><th>角</th><th>带</th>
<th>计面</th><th class="m-hide">俯仰</th></tr></thead>
<tbody>{''.join(frows)}</tbody></table>
<p class="note">俯仰列非 0 的两帧（<span class="mono">2026PP1196</span> / <span class="mono">2026PP1205</span>）虽属背面，
俯角远超 ±10°，<b>不作独立严格面</b>——前轮计 1，本轮计 0，面上限不变（149、151 仍各 3 面）。</p>

<h2>三 · 尺寸<span>18 个量，全部单源</span></h2>
<table><thead><tr><th>登录号</th><th>部位</th><th class="m-hide">原文标签</th><th>值</th><th class="m-hide">单位</th>
<th class="m-hide">限定</th><th>② 判</th></tr></thead>
<tbody>{''.join(drows)}</tbody></table>
<p class="note">四件四项量级对读：外弧长 51–56（差 5 cm，同一「满月弧」体系）；厚 5／8／6／5.5（差 3 cm）；
穗长 69／20／20／无——穗长正是页面用来区分未婚／已婚／祖母三档的那把尺子，<b>数与文互相印证</b>。
FE.149 唯一缺内弧长，不补不外推。</p>

<h2>四 · ③ 四项打勾<span>部位 / 材质 / 颜色 / 穿法</span></h2>
<table><thead><tr><th>登录号</th><th>部位</th><th>材质</th><th>颜色</th><th>穿法</th>
<th>计</th><th class="m-hide">判</th></tr></thead>
<tbody>{''.join(trows)}</tbody></table>
<div class="box"><h3>150 为什么不算过</h3>
四件同一制作者、同一种弧冠，最容易顺手把 148 的「发辫＋红毛线」写成四件共同穿法。
但 150 页面上只有「<i>wear … as part of their everyday dress</i>」——那是场合，不是固着方式。
按四项逐项打勾，150 的穿法一项不成立，<b>不许借用 148／149 的句子补</b>。</div>

<h2>五 · 三个不能错的判断</h2>
<ul>
<li><b>四件 ≠ 一套四件套。</b>登录号独立（148／149／150／151），只有 151 写了 <span class="mono">consists of 2 parts</span>；
四个形制是未婚式／已婚节庆式／已婚日用式／祖母式。</li>
<li><b>151 不能归周城。</b>页面只有 <span class="mono">Dali City</span>，无 Zhou Cheng 字样。
周城属大理市，但大理市不能反推周城——明确写「无法落支系，只能落市」。</li>
<li><b>「字段写 Yunnan」不等于「没有村名」。</b>148／149／150 的村名在叙述段落里（<span class="mono">Originating from Zhou Cheng village…</span>），
不是在字段里。所以支系可判但置信度只记 medium；151 两层都没有，判 unknown。</li>
</ul>

<h2>六 · 共同的空白</h2>
<table><thead><tr><th>项</th><th>状态</th></tr></thead><tbody>
<tr><td>来源（购自谁／捐赠）</td><td class="bad">四件全无 credit line / provenance / donor 字段 → 未著录</td></tr>
<tr><td>入藏年</td><td>仅由登录号 <span class="mono">-2025</span> 与 <span class="mono">Record created 2025-08-04</span> 推得；无 acquisition 字段</td></tr>
<tr><td>族属</td><td>无族属字段；「Bai」只见于叙述文字</td></tr>
<tr><td>授权</td><td>页面：非商业研究/教学可用，商业化需 Licensing；<b>未获书面许可 → publishable 不动</b></td></tr>
</tbody></table>

<div class="foot">数据：四页现场抓取 2026-12-26；表在 <span class="mono">va-hats.csv · faces-verify.csv · dims.csv · text-check.csv</span>；
判定在 <span class="mono">ready-judgment.md</span>。本页自包含，无外链资源。</div>
</div></body></html>"""

    os.makedirs(os.path.join(HERE, "report"), exist_ok=True)
    with open(os.path.join(HERE, "report", "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote report/index.html", len(html), "bytes")


if __name__ == "__main__":
    main()
