# -*- coding: utf-8 -*-
"""把四张表渲染成 report/index.html（单文件、离线、无外链、无脚本）。"""
import csv
import html
import os

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "report")
os.makedirs(OUT, exist_ok=True)


def load(fn):
    with open(os.path.join(D, fn), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


P = load("master-parts.csv")
C = load("master-conflicts.csv")
M = load("master-metrics.csv")
G = load("master-gaps.csv")

e = html.escape

LEVEL_CLASS = {"可定": "lv-a", "半可定": "lv-b", "只有名": "lv-c", "零": "lv-d"}

CSS = """
:root{--ink:#1b1d22;--mute:#5d6470;--line:#d8dde4;--bg:#fbfbfa;--panel:#fff;
--a:#1f6f4a;--b:#a8802a;--c:#8a5a2b;--d:#8d939c;--brand:#123f5a}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",system-ui,sans-serif;
font-size:15px;line-height:1.62;-webkit-font-smoothing:antialiased}
.wrap{max-width:1180px;margin:0 auto;padding:28px 22px 64px}
header.top{border-bottom:2px solid var(--brand);padding-bottom:18px;margin-bottom:26px}
h1{font-size:26px;margin:0 0 6px;letter-spacing:.02em}
.sub{color:var(--mute);font-size:14px}
.badges{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.badge{border:1px solid var(--line);background:var(--panel);border-radius:3px;
padding:3px 9px;font-size:12.5px;color:var(--mute)}
.badge b{color:var(--ink)}
h2{font-size:19px;margin:36px 0 10px;padding-left:9px;border-left:4px solid var(--brand)}
h3{font-size:15.5px;margin:22px 0 8px;color:var(--brand)}
p,li{color:var(--ink)}
.note{color:var(--mute);font-size:13.5px;margin:6px 0 14px;max-width:78ch}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:16px 0 6px}
.kpi{background:var(--panel);border:1px solid var(--line);border-radius:4px;padding:14px 16px}
.kpi .n{font-size:27px;font-weight:650;line-height:1.2}
.kpi .t{font-size:12.5px;color:var(--mute);margin-top:2px}
table{width:100%;border-collapse:collapse;background:var(--panel);
border:1px solid var(--line);font-size:13.4px;table-layout:fixed}
th,td{border-bottom:1px solid var(--line);padding:7px 9px;text-align:left;
vertical-align:top;overflow-wrap:anywhere;word-break:break-word}
th{background:#f1f3f5;font-weight:600;color:#39414c}
td.num{text-align:right;font-variant-numeric:tabular-nums}
.chip{display:inline-block;border-radius:3px;padding:1px 7px;font-size:12px;
border:1px solid currentColor}
.lv-a{color:var(--a)} .lv-b{color:var(--b)} .lv-c{color:var(--c)} .lv-d{color:var(--d)}
.cellcard{background:var(--panel);border:1px solid var(--line);border-left-width:4px;
border-radius:4px;padding:11px 13px;margin:0 0 10px}
.cellcard.lv-a{border-left-color:var(--a)} .cellcard.lv-b{border-left-color:var(--b)}
.cellcard.lv-c{border-left-color:var(--c)} .cellcard.lv-d{border-left-color:var(--d)}
.cellhead{display:flex;flex-wrap:wrap;gap:8px;align-items:baseline;margin-bottom:6px}
.cellhead .who{font-weight:640;font-size:14.6px}
.cellhead .fm{color:var(--mute);font-size:13px}
.kv{display:grid;grid-template-columns:118px 1fr;gap:2px 10px;font-size:13.2px}
.kv dt{color:var(--mute)}
.kv dd{margin:0;overflow-wrap:anywhere}
.sec{margin-top:10px}
legend-note{display:block;color:var(--mute);font-size:12.5px}
@media (max-width:760px){
 .wrap{padding:18px 13px 48px}
 h1{font-size:20px} h2{font-size:16.5px}
 .kpi .n{font-size:22px}
 .kv{grid-template-columns:96px 1fr;font-size:12.8px}
 table{font-size:12.4px}
 th,td{padding:5px 6px}
 .drop{display:none}
}
"""


def table(headers, rows, widths=None, drop_cols=()):
    w = ""
    if widths:
        w = "<colgroup>" + "".join(f'<col style="width:{x}">' for x in widths) + "</colgroup>"
    th = "".join(
        f'<th class="{"drop" if i in drop_cols else ""}">{e(h)}</th>' for i, h in enumerate(headers)
    )
    body = []
    for r in rows:
        tds = []
        for i, cell in enumerate(r):
            cls = "drop" if i in drop_cols else ""
            tds.append(f'<td class="{cls}">{cell}</td>')
        body.append("<tr>" + "".join(tds) + "</tr>")
    return f'<table>{w}<thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table>'


def chip(level):
    return f'<span class="chip {LEVEL_CLASS.get(level, "lv-d")}">{e(level)}</span>'


def kpi(n, t):
    return f'<div class="kpi"><div class="n">{n}</div><div class="t">{t}</div></div>'


# ---------------- 概览
from collections import Counter
lv = Counter(r["可定级别"] for r in P if not r["册别"].startswith("同源"))
kpis = "".join([
    kpi("120", "格＝24 支 × 5 部件（＋甸南成套 10 件单列）"),
    kpi(lv["可定"], "可定"),
    kpi(lv["半可定"], "半可定"),
    kpi(lv["只有名"], "只有名"),
    kpi(lv["零"], "零证据"),
    kpi(len(C), "冲突条目（含 2 条 2cm 漂移登记）"),
])

# ---------------- 计数表
m_rows = []
for r in M:
    if r["统计段"] in ("册别", "专项", "对账"):
        m_rows.append([
            e(r["统计段"]), e(r["对象"]), e(r["部件"]),
            f'<span class="num">{e(r["可定"])}</span>', e(r["半可定"]), e(r["只有名"]), e(r["零证据"]),
            e(r["合计"]), e(r["底册数"]),
            f'<b>{e(r["是否对上"])}</b>', e(r["差异与原因"]),
        ])
METRICS_T = table(
    ["段", "对象", "部件", "可定", "半可定", "只有名", "零", "合", "底册", "对账", "差异与原因"],
    m_rows, widths=["7%", "20%", "9%", "6%", "6%", "6%", "5%", "5%", "8%", "6%", "22%"],
    drop_cols=(1,),
)

part_rows = []
for r in M:
    if r["统计段"] == "部件":
        part_rows.append([e(r["部件"]), r["可定"], r["半可定"], r["只有名"], r["零证据"], r["合计"]])
PART_T = table(["部件", "可定", "半可定", "只有名", "零", "合计"], part_rows,
               widths=["26%", "15%", "15%", "16%", "14%", "14%"])

branch_rows = []
for r in M:
    if r["统计段"] == "支系":
        branch_rows.append([e(r["对象"]), r["可定"], r["半可定"], r["只有名"], r["零证据"],
                            e(r["差异与原因"])])
BRANCH_T = table(["支系（branch_id）", "可定", "半可定", "只有名", "零", "逐格级别"], branch_rows,
                 widths=["22%", "8%", "8%", "8%", "6%", "48%"], drop_cols=(5,))

axis_rows = []
for r in M:
    if r["统计段"] == "轴":
        axis_rows.append([e(r["对象"]), e(r["部件"]), r["可定"], r["半可定"]])
AXIS_T = table(["轴（类型）", "部件", "可定格靠此轴数", "底册九支有值支数"], axis_rows,
               widths=["44%", "14%", "21%", "21%"])

# ---------------- 总表（卡片式）
cards = []
for r in P:
    cls = LEVEL_CLASS.get(r["可定级别"], "lv-d")
    if r["册别"].startswith("同源"):
        cls = "lv-b"
    kv = [
        ("册别", r["册别"]), ("轴型", r["轴型"]), ("撑轴", r["撑轴"] or "—"),
        ("量目／量法", f'{r["有无量目"]}／{r["量法是否写明"]}'),
        ("证据条数／来源组", f'{r["证据条数"]} 条／{r["来源组数"]} 组'),
        ("同源成套", r["同源成套"]), ("真双源", r["真双源是否成立"]),
        ("主要来源组", r["主要来源组"]), ("主要证据行", r["主要证据行"]),
        ("上溯", r["上溯文件"]),
    ]
    if r["备注"]:
        kv.append(("备注", r["备注"]))
    kvh = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in kv if v and v != "—")
    cards.append(
        f'<div class="cellcard {cls}">'
        f'<div class="cellhead"><span class="who">{e(r["支系"])} · {e(r["部件"])}</span>'
        f'{chip(r["可定级别"])}<span class="fm">{e(r["册别"])}</span></div>'
        f'<div class="fm" style="margin-bottom:6px">具名形制（不合并）：{e(r["具名形制_不合并"])}</div>'
        f'<dl class="kv">{kvh}</dl></div>'
    )
PARTS_CARDS = "".join(cards)

# ---------------- 冲突
c_rows = []
for r in C:
    c_rows.append([
        f'<b>{e(r["冲突号"])}</b>', e(r["主题"]), e(r["合并去重关系"]),
        f'{e(r["A说"])}<br><span class="fm">＝ {e(r["A值"])}｜{e(r["A出处"])}</span>',
        f'{e(r["B说"])}<br><span class="fm">＝ {e(r["B值"])}｜{e(r["B出处"])}</span>',
        e(r["是否同一物"]), e(r["当前处置"]), e(r["待补什么"]),
    ])
CONF_T = table(["号", "主题", "去重关系", "A 说", "B 说", "是否同一物", "当前处置", "待补什么"],
               c_rows, widths=["5%", "14%", "11%", "19%", "19%", "9%", "12%", "11%"],
               drop_cols=(2, 5))

# ---------------- 缺口
g_rows = []
for r in G:
    g_rows.append([r["排名"], e(r["支系"]), e(r["最缺哪件"]), e(r["缺什么（具体）"]),
                   e(r["补什么最快"]), e(r["补一件能到"]), e(r["成本"]), e(r["备注"])])
GAP_T = table(["#", "支系", "最缺哪件（现判／源组）", "缺什么（具体）", "补什么最快", "补了能到", "成本", "备注"],
              g_rows, widths=["3%", "13%", "16%", "24%", "20%", "10%", "7%", "7%"],
              drop_cols=(7,))

HTML = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>形制总表 form-master-v1 · 五册合并</title>
<style>{CSS}</style></head><body><div class="wrap">
<header class="top">
<h1>形制总表 · form-master-v1</h1>
<div class="sub">五册（围腰／上衣／头帕／下装／鞋履）＋形制底册 v4.3 ＋甸南成套 10 件 → 一张（支系 × 部件）总表｜2026-12-26（v4.3 补录 2027-01-01：上关／双廊头帕 半可定）</div>
<div class="badges">
<span class="badge">strict <b>0</b></span>
<span class="badge">publishable <b>0</b></span>
<span class="badge">净新 <b>0 幅</b></span>
<span class="badge">不采集 · 不绘图 · 不改上游</span>
<span class="badge">只用 evidence_grade</span>
</div>
</header>

<h2>一 · 三个总数</h2>
<div class="kpis">{kpis}</div>
<p class="note">可定 25／半可定 30／只有名 17／零证据 48，与底册 v4.3 逐项对上（v4.3：上关／双廊头帕 只有名→半可定，EW85／S037，R23-SG-01，C 级单源，V02「一块…包」，仅 HW-1 单轴）。甸南成套 10 件按 C-08 只算 1 个来源组，单列但**不计入 120 格**。</p>

<h2>二 · 计数对账</h2>
<p class="note">"对账"段是任务要求的四个数：总数 25／30／17／48、九支 16／11／8／10、扩支 9／19／9／38、头帕 7／5／5／7。凡与历史任务书字面不符者，逐条写出差异与原因，**不改数凑平**。</p>
{METRICS_T}
<h3>按部件</h3>
{PART_T}
<h3>14 轴：可定格靠哪条轴站住</h3>
<p class="note">左列"可定格靠此轴数"是本表实算（120 格里可定且 keep_axis 含该轴的行数）；右列"底册九支有值支数"照抄底册，本轮不复算。</p>
{AXIS_T}

<h2>三 · 逐支行（24 支 × 5 部件）</h2>
<p class="note">每行给出该支五格的四档分布与逐格级别；逐格细节见第四节。</p>
{BRANCH_T}

<h2>四 · 部件 × 支系总表（130 行）</h2>
<p class="note">120 格 ＋ 甸南成套 10 件单列。级别色条：绿＝可定、金＝半可定、棕＝只有名、灰＝零证据。具名形制一列**只做索引、不合并**。</p>
{PARTS_CARDS}

<h2>五 · 冲突台账（11 条，已合并去重）</h2>
<p class="note">C-01…C-07 为原有 7 条；C-08（同源成套＝1 组）、C-09（镶边 14 vs 16）为 v5 新增；C-10（肩窝 33 vs 35）、C-11（镶边 2cm 漂移量登记）为本次两条 2cm 转抄漂移。C-11 与 C-09 是同一对数值，**不重复计冲突**。</p>
{CONF_T}

<h2>六 · 每个支系最缺的那一项（24 条，按性价比排序）</h2>
<p class="note">排序规则：先"补一句结构句就能升档"（只有名格），再"补一个量目＋量法"（半可定格），最后"整格空白"（零证据格）；同一档内按已有可用行数从多到少（越靠前越便宜）。</p>
{GAP_T}

<h2>七 · 合并时守住的线</h2>
<h3>不合并</h3>
<ul class="note">
<li>头帕八个名各留各行（头帕／包头／包头帕／帕子・帕／头巾／包头巾／白帕／勒子）；「白帕」不出现，拆白头巾／白布包头／白孝布三行。</li>
<li>桑植「7–9 尺×2 尺」是女帕句、「包三圈以上」在男帕句——不拼、不转写。</li>
<li>鹤庆头帕与扇面包头分两格但常驻同源标记；等尖等／鱼尾帽／凤凰帽三名同物不合并。</li>
</ul>
<h3>量目禁令</h3>
<ul class="note">
<li>单字色与泛称「布」不凑数（具名形制列由断言拦住）。</li>
<li>象征数不进量目：365 圈／24 个纵子／2 丈 4 尺＝24 节令。</li>
<li>尺制未明即 unknown 或区间；「半斤八两」不折单一克数。</li>
<li>位置量不是围度（裤「10cm 处」）；层数不是厚度（鞋「三层」）；口径不明只记 band（肩窝 33cm）。</li>
</ul>

<footer class="note" style="margin-top:40px;border-top:1px solid var(--line);padding-top:14px">
数据源：master-parts.csv（130 行）、master-conflicts.csv（11 行）、master-metrics.csv（50 行）、master-gaps.csv（24 行）。本页单文件离线，无外链、无脚本。
</footer>
</div></body></html>
"""

import re as _re
HTML = _re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", HTML)
p = os.path.join(OUT, "index.html")
with open(p, "w", encoding="utf-8") as f:
    f.write(HTML)
print("wrote", p, len(HTML), "bytes")
