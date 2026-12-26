#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R21-W1 · report/index.html 生成器（离线单文件，无外链、无脚本、无图版）。"""
import csv, json, os

OUT = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(OUT, 'stats-v7.json')), )


def rd(p):
    with open(os.path.join(OUT, p), encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


LANES = [
    ('周城村志 SP20', 15, 12, 3, 12, 3, 9, 0, 0),
    ('政协文史 WS20＋甸南套', 70, 67, 3, 57, 34, 8, 0, 25),
    ('馆藏尺寸（35 件）', 35, 33, 2, 33, 33, 0, 0, 0),
    ('银饰重量（80 条）', 80, 80, 0, 80, 11, 0, 28, 41),
    ('丧服角色（38 件句）', 38, 38, 0, 38, 6, 0, 0, 32),
    ('器物（28 条）', 28, 28, 0, 28, 0, 1, 27, 0),
    ('本主／太子会（51 帧）', 51, 0, 51, 0, 0, 0, 0, 0),
    ('当代逐部件（21 条）', 21, 21, 0, 21, 2, 19, 0, 0),
    ('白素衣（27 条）', 27, 27, 0, 27, 24, 0, 0, 3),
]

RP = [
    ('记录总数', '2456', '2821', '+365'),
    ('计入 counted=1', '2286', '2592', '+306'),
    ('净新', '0', '296', '+296'),
    ('白族可用 合计', '1640', '1790', '+150'),
    ('白族可用 入格', '1586', '1736', '+150'),
    ('白族可用 未落格', '54', '54', '0'),
    ('有证据格（任一）', '426', '436', '+10'),
    ('— 图像层', '426', '426', '0'),
    ('格总数', '72352', '72352', '0'),
    ('地点数', '133', '133', '0'),
]

LV = [
    ('村', '176', '176', '0', '0.44%', '0.44%'),
    ('镇', '131', '131', '0', '0.65%', '0.65%'),
    ('县／州外', '114', '114', '0', '1.16%', '1.16%'),
    ('场合场地', '5', '5', '0', '0.18%', '0.18%'),
]

ERR = [
    ('E1', '周城孝布 男 117／女 150', '117／150（B 级）', '无出处（清空，D 级）', 'object-sizes §6：18 馆回查无任何可访问著录'),
    ('E2', '围腰镶边宽', '14 与 16 并列，判无法判定', '16（定值）', '一手 1994 原句「各宽16cm」；州政府页 −2cm'),
    ('E2', '坎肩肩窝', '35 与 33 并列，判无法判定', '33（定值）', '一手 1994 原句「足有33cm」；州政府页 +2cm'),
    ('E3', '回忆值 35 条量目', '按尺寸句入档', 'recall_value=yes', '政协文史为回忆体例，非实测'),
]

RBK = [('维持（无新增证据）', '339'), ('维持（同族新证据未改判）', '75'), ('维持（他族）', '2'), ('翻案', '0')]
CEF = [('留「未注」', '109'), ('确认他族', '6'), ('补「白族」', '0')]

INV = [
    ('格键同 v6（72352）', 'True', '逐格同键，0 多 0 少'),
    ('图像层有证据格', '426', '与 v6 相同，0 丢失'),
    ('村／镇／县州外／场地', '176／131／114／5', '与 v6 相同，0 变动'),
    ('图幅复算 net_new_count', 'mismatch 0', '用 records-v7 中 counted_bai=1 的图像单元逐格复算'),
    ('文本层单元', '150', '覆盖 21 格，其中 10 格 v6 为空'),
    ('计入／未计入', '2592／229', '未计入均带判重或理由'),
    ('strict／publishable／ready', '0／0／0', '恒 0，只用 evidence_grade'),
]


def table(head, rows, cls=''):
    h = ''.join(f'<th>{c}</th>' for c in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


tot = [sum(l[i] for l in LANES) for i in range(1, 9)]
lane_rows = [list(l) for l in LANES] + [['合计', *tot]]
lane_head = ['来源', '行数', '计入', '不计', '净新', '白族可用', '推定', '工艺参照', '他族或未注']

HTML = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>atlas-index v7 · R21-W1 总合并</title>
<style>
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0}}
body{{font-family:-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
background:#f5f6f8;color:#1c2026;line-height:1.7;-webkit-text-size-adjust:100%}}
.wrap{{max-width:1180px;margin:0 auto;padding:20px}}
header{{background:#0f2b46;color:#fff;padding:22px 20px}}
header .wrap{{padding:0}}
h1{{font-size:22px;margin:0 0 6px}}
.sub{{font-size:13px;opacity:.85}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:18px 0 6px}}
.kpi{{background:#fff;border:1px solid #dde3ea;border-radius:10px;padding:12px 14px}}
.kpi b{{display:block;font-size:24px;color:#0f2b46;letter-spacing:-.5px}}
.kpi span{{font-size:12px;color:#5b6673}}
h2{{font-size:17px;margin:26px 0 8px;padding-left:9px;border-left:4px solid #2f6fab}}
p{{margin:8px 0;font-size:14px}}
.note{{background:#fff8e6;border:1px solid #f0dca8;border-radius:8px;padding:12px 14px;font-size:13px;margin:12px 0}}
.tw{{width:100%;overflow-x:auto;background:#fff;border:1px solid #dde3ea;border-radius:10px}}
table{{width:100%;border-collapse:collapse;font-size:13px}}
thead th{{background:#eef3f8;color:#22364d;font-weight:600;text-align:left;padding:9px 10px;border-bottom:1px solid #dde3ea;white-space:nowrap}}
tbody td{{padding:8px 10px;border-bottom:1px solid #eef1f5;overflow-wrap:anywhere}}
tbody tr:last-child td{{border-bottom:none}}
tbody tr:last-child td:nth-child(n){{font-weight:600}}
figcaption,.cap{{font-size:12px;color:#6b7684;margin:6px 0 0}}
footer{{font-size:12px;color:#6b7684;padding:26px 0 40px}}

@media (max-width:480px){{
h1{{font-size:19px}}
.kpis{{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}}
.kpi b{{font-size:20px}}
table{{font-size:11.5px}}
thead th{{padding:7px 6px}}
tbody td{{padding:6px 6px}}
h2{{font-size:15.5px}}
}}
</style></head><body>
<header><div class="wrap">
<h1>atlas-index v7 · R21-W1 索引第二版总合并</h1>
<div class="sub">v6 2456 条 → v7 2821 条 ｜ 九路增量一次合入 ｜ 本轮不采集、不检索外网 ｜ 2026-12-26</div>
</div></header>
<div class="wrap">

<div class="kpis">
<div class="kpi"><b>2821</b><span>记录总数（v6 2456 一行未删）</span></div>
<div class="kpi"><b>296</b><span>本轮净新（新行 365／计入 306）</span></div>
<div class="kpi"><b>1790</b><span>白族可用合计（写族名 874＋推定 916）</span></div>
<div class="kpi"><b>1736</b><span>入矩阵单元（图像 1586＋文本 150）</span></div>
<div class="kpi"><b>426</b><span>图像层有证据格（与 v6 相同，0 丢失）</span></div>
<div class="kpi"><b>0</b><span>可印／strict／publishable／ready</span></div>
</div>

<div class="note"><b>一句话结论</b>：九路增量全部并入索引，白族可用 1640→1790（+150）、入格 1586→1736（+150），
但 <b>图像层一格没动</b>（426 格、村 176／镇 131／县州外 114／场地 5 与 v6 一字不差、0 丢失）——
因为本主／太子会 20 帧的 sha256 与 v6 库内 20 条全部相同，本轮没有一张新图。新增的是文本与器物证据，单列一层。</div>

<h2>1 九路增量的行数与落位</h2>
{table(lane_head, lane_rows)}
<p class="cap">不计 59 ＝ 周城 3（同句数量子句）＋文史 3（同句二次摘录）＋馆藏 2（同件）＋本主 51（20 帧 sha256 全同、31 帧无村名依据）；
甸南套 10 部件计入但不计净新（同源成套按 1 个来源组 DN-1994 计）。</p>

<h2>2 覆盖矩阵 v6 → v7</h2>
{table(['项', 'v6', 'v7', '变化'], RP)}

<h2>3 四层级逐格对账（图像层不许变）</h2>
{table(['层级', 'v6 格数', 'v7 格数', '丢失', 'v6 填充率', 'v7 填充率'], LV)}
<p class="cap">72352 个格键与 v6 逐一相同（0 多 0 少）；v6 的 426 个有证据格在 v7 一个不少。文本层新填的 10 格单列在 text_count，不与图像层混算。</p>

<h2>4 勘误落地（3 处 13 行）</h2>
{table(['编号', '对象', 'before', 'after', '依据'], ERR)}
<p class="cap">全部写入 errata-applied.csv（13 行）与 dims-inventory-v7.csv（431 行＋recall_value／status／superseded_by／errata_id 四列，可直接替换上游表）；上游原表未改。</p>

<h2>5 复核：RB 四批与 53 个归零县级格</h2>
<div class="kpis">
<div class="kpi"><b>416</b><span>RB 逐条复核（RB06 344／RB04 33／RB05 30／RB02 9）</span></div>
<div class="kpi"><b>0</b><span>翻案（只登记不改上游）</span></div>
<div class="kpi"><b>53</b><span>归零县级格（115 条复核）</span></div>
<div class="kpi"><b>0</b><span>可回填「白族」的格</span></div>
</div>
{table(['RB 判定', '条数'], RBK)}
{table(['归零格复核结论', '条数'], CEF)}
<p class="cap">上游未存任何写明白族的题注原文，因此 53 格仍为 0；唯一回填的归零格是「大理州（县级未落）×婚礼/回门」，由文史文本填入（属文本层，不是补族名得来的）。</p>

<h2>6 自检</h2>
{table(['检查项', '结果', '说明'], INV)}

<h2>7 口径与边界</h2>
<p><b>族属只认原文</b>：写「白族／民家」→N1，写他族→N3，只有地名可推→P，器件著录无族名→U2，无族名无著录→U0／U1。<b>村籍只认原文</b>，无原文依据记「未注」、不推村。
<b>数据不倒推</b>：尺制未明记 unknown 或区间，找不到确数写「仍为 0」。<b>133 地点不新增</b>：新记录里出现的兆邑村、安吉村、六米等照录村名字段，格只落到上级已登记键，note 写明「不新增地点」。</p>
<p><b>本主帧不进净新</b>是本轮的硬发现：20 帧 sha256 与库内全同、31 帧无村名原文依据，合计 51 行 counted=0。
<b>甸南 10 件</b>同源成套按 1 个来源组计。本轮不判 ready、不开画；形制端四项口径仍按 2026-12-26 定案执行。</p>

<footer>离线单文件报告：无外链、无脚本、无图版。数据源为本目录下 records-v7／coverage-v7／locations-v7／stats-v7／v6-v7-diff／rb-recheck／county-ethnic-fill／errata-applied。<br>
复算：python3 build_v7.py → build_stats.py → build_recheck.py → build_errata.py → gen_report.py。</footer>
</div></body></html>
"""

os.makedirs(os.path.join(OUT, 'report'), exist_ok=True)
open(os.path.join(OUT, 'report', 'index.html'), 'w', encoding='utf-8').write(HTML)
print('report/index.html', len(HTML), 'bytes')
