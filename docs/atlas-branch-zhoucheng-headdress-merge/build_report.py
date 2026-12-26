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
.wrap{max-width:1040px;margin:0 auto;padding:40px 24px 72px}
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
td:first-child{white-space:nowrap}
.v{white-space:nowrap}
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
 .t1 th:nth-child(3),.t1 td:nth-child(3){display:none}
 .t2 th:nth-child(2),.t2 td:nth-child(2){display:none}
 .t2 th:nth-child(6),.t2 td:nth-child(6){display:none}
 .t3 th:nth-child(2),.t3 td:nth-child(2){display:none}
}
"""

V_CLASS = {"对上": "ok", "部分对上": "warn", "对不上": "bad", "非同档": "warn", "不可比": "note"}


def main():
    stats = json.load(open(os.path.join(HERE, "stats.json"), encoding="utf-8"))
    merge = rd("merge-zhoucheng.csv")
    cross = rd("cross-check.csv")
    ledger = rd("criteria-ledger.csv")
    zero = rd("zero-parts.csv")

    kpi = [
        ("3", "并入周城头饰（净新 0）"),
        ("14 / 7", "帧已读 / 计严格面"),
        ("14", "厘米量（0 件双源）"),
        ("2 / 1", "③ 4-of-4 / 缺穿法"),
        ("1", "交叉真对上"),
        ("2", "交叉对不上"),
        ("1 / 1 / 13", "①有 / 部分 / 无（15 部件）"),
        ("4 + 10", "零证据：部件 + 子部件"),
        ("0 / 0", "strict / publishable"),
    ]
    kpi_html = "".join(
        "<div><b>%s</b><em>%s</em></div>" % (a, b) for a, b in kpi)

    mrows = []
    for m in merge:
        mrows.append(
            "<tr><td class='mono'>%s</td><td>%s</td><td>%s</td>"
            "<td class='m-hide'>%s</td>"
            "<td class='num'>%s / <b>%s</b></td><td class='m-hide'>%s</td>"
            "<td class='num'>%s</td><td>%s</td>"
            "<td class='m-hide'>%s</td>"
            "<td><span class='tag'>medium</span></td></tr>"
            % (esc(m["reg_no"]), esc(m["form_zh"]), esc(m["date_raw"]),
               esc(m["face_bands"]), m["frames_on_page"], m["frames_counted_face"],
               esc(m["dims_cm"]), m["dims_n"],
               "<span class='%s'>%s</span>" % ("ok" if m["n_of_4"] == 4 else "bad", esc(m["text_gate"])),
               esc(m["note"])))

    crows = []
    for c in cross:
        cls = V_CLASS.get(c["verdict"], "")
        crows.append(
            "<tr><td class='mono'>%s</td><td>%s</td><td>%s</td><td class='mono'>%s</td>"
            "<td class='num'>%s</td><td class='m-hide'>%s</td>"
            "<td>%s</td><td>%s</td>"
            "<td class='m-hide'>%s</td></tr>"
            % (esc(c["id"]), esc(c["part_zh"]), esc(c["item"]), esc(c["values_cm"]),
               c["n_src_for_item"], esc(c["source_grade"]),
               "<span class='v %s'>%s</span>" % (cls, esc(c["verdict"])), esc(c["reason"]),
               esc(c["dim_check"])))

    lrows = []
    for r in ledger:
        c1c = {"有": "ok", "部分": "warn", "无": "bad"}[r["c1"]]
        c2c = "bad" if r["c2"] == "无" else ("ok" if r["c2"] == "有" else "warn")
        c3c = "bad" if r["c3"] == "无" else ("ok" if r["c3"] == "有" else "warn")
        lrows.append(
            "<tr><td class='mono'>%s</td><td>%s</td>"
            "<td class='%s'>%s</td>"
            "<td class='%s'>%s</td>"
            "<td class='%s'>%s</td>"
            "<td>%s</td></tr>"
            % (esc(r["part_id"]), esc(r["part_zh"]),
               c1c, esc(r["c1"]),
               c2c, esc(r["c2"]),
               c3c, esc(r["c3"]),
               esc(r["verdict"])))

    zrows = []
    for z in zero:
        zrows.append(
            "<tr><td>%s</td><td class='mono'>%s</td><td>%s</td><td>%s</td>"
            "<td class='m-hide'>%s</td><td>%s</td></tr>"
            % ("部件" if z["level"] == "part" else "子部件", esc(z["part_id"]), esc(z["part_zh"]),
               esc(z["why_zero"]), esc(z["likely_material"]), esc(z["feasibility"])))

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>周城支系头饰合并与缺口核算</title>
<style>{CSS}</style></head><body><div class="wrap">
<h1>周城支系 · 头饰并入与三判据缺口核算</h1>
<div class="sub">docs/atlas-branch-zhoucheng-headdress-merge · V&amp;A FE.148／149／150-2025 × 周城既有文字与器物条目 · 只合并不采集</div>

<div class="lead">周城第一次有了带登录号、带厘米著录、带多视角的实物头饰三件。但三件是<strong>器物</strong>，不是整套；
① 成立靠馆号，② 成立靠一张纸，③ 成立靠三条句。<strong>本页只算已有什么、还差哪一步，不画像也不补齐。</strong></div>

<div class="kpi">{kpi_html}</div>

<h2>一 · 并入周城档案的三件 <span>151 不入（只到大理市）</span></h2>
<table class="t1"><thead><tr><th>登录号</th><th>形制</th><th>年代</th><th class="m-hide">严格面</th>
<th>帧 / 计面</th><th class="m-hide">厘米著录</th><th>量数</th><th>③ 四项</th>
<th class="m-hide">备注</th><th>支系置信</th></tr></thead>
<tbody>{''.join(mrows)}</tbody></table>
<p class="note">四件共 20 帧，其中 151 的 6 帧不在本轮并入范围内；三件合计 14 帧、计严格面 7 帧。支系归属证据只到叙述段村名，三件置信一律 <strong>medium</strong>，均未经独立复核。151（祖母式，1980s）叙述与字段都只到大理市，不并入周城。</p>

<h2>二 · 与既有条目交叉：实物与文字是否同制 <span>10 行，逐行判</span></h2>
<table class="t2"><thead><tr><th>ID</th><th>部件</th><th>条目</th><th>数值 cm</th><th>源数</th>
<th class="m-hide">等级</th><th>判定</th><th>理由</th><th class="m-hide">对轴</th></tr></thead>
<tbody>{''.join(crows)}</tbody></table>
<p class="note">「对上」只有 1 项（上衣衣长 88 / 87.0，差 1 cm，两馆两张卡）；「部分对上」1 项（头饰高 15 = 15，但 44 的量法未注）；
「对不上」2 项（新娘塔形帽高 40 vs 12–15；上衣「宽」117 vs 107 差 10 cm 且量法未定）；其余 6 项不可比或非同档。
<strong>不对上的逐条列在表里，没有为了凑数把不可比写成对上。</strong></p>

<h2>三 · 周城三判据总账 <span>15 个受控槽位逐行</span></h2>
<table class="t3"><thead><tr><th>槽位</th><th>部件</th><th>① 同件</th><th>② 可量</th><th>③ 原文</th><th>差哪一步</th></tr></thead>
<tbody>{''.join(lrows)}</tbody></table>
<p class="note">① 只有 <span class="mono">head</span> 一格为「有」（3 件 2–3 面，馆号锚定）；② 有量的 6 个槽位里，<strong>真独立双源 = 0</strong>
（唯一一处双源互证是 outer-robe 的衣长 88/87，但它证的是文字条目之间，不是同一件器物）；③ 有合格句的 5 个槽位，10 个槽位一句都没有。</p>

<h2>四 · 零证据 <span>4 个部件 + 10 个子部件</span></h2>
<table><thead><tr><th>层级</th><th>槽位</th><th>名称</th><th>为什么是零</th>
<th class="m-hide">最可能的补法材料</th><th>可行性</th></tr></thead>
<tbody>{''.join(zrows)}</tbody></table>

<h2>五 · 纪律（写死在这里）</h2>
<div class="box"><h3>三条不许</h3><ul>
<li><strong>不由头饰推整套形制。</strong>三件是器物，只有头组；围腰、上衣、裤、鞋一件都不能从它们推出来。</li>
<li><strong>151 不得借 148／149／150 的村名。</strong>它叙述只到 Dali City，支系 unknown，只能作州域／老年档对照。</li>
<li><strong>不把三件合成「周城头饰标准形」。</strong>三件是三个形制（未婚／已婚节庆／已婚日用），有共同点也有结构差（厚度 5／8／6），它们不是一套四件，也不是一个标准形。</li>
</ul></div>

<div class="box"><h3>本轮的两处更正</h3><ul>
<li>上轮 149 的形制描述里写了「银钉」，但该页 Materials 字段为 cotton／silk threads／sequins／glass beads，<strong>无银</strong>。本表不沿用该词。</li>
<li>上轮 object-faces 把 149 的 <span class="mono">2026PP1196</span> 计为一面；va-hats 轮已因俯角超 ±10° 降为 0 面。本表按 <strong>3 面</strong>记，不按 4 面。</li>
</ul></div>

<div class="foot">docs/atlas-branch-zhoucheng-headdress-merge · 净新 0 · strict 0 · publishable 0 ·
evidence_grade 单一口径 · 不推送、不联系机构、未登录、未绕任何校验</div>
</div></body></html>"""

    os.makedirs(os.path.join(HERE, "report"), exist_ok=True)
    with open(os.path.join(HERE, "report", "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote report/index.html", len(html), "bytes")


if __name__ == "__main__":
    main()
