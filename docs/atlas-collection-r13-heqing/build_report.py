# -*- coding: utf-8 -*-
"""Build the single-file offline report for r13-heqing.
Inputs : docs/atlas-collection-r13-heqing/*.csv + build/.../images/originals
Output : build/atlas-collection-r13-heqing/report/atlas-collection-r13-heqing.html  (one file, no external refs)
Run    : /usr/bin/python3 docs/atlas-collection-r13-heqing/build_report.py
"""
import base64, csv, html, io
from pathlib import Path
from PIL import Image

PROJ = Path('/Users/louis/orca/workspaces/march-dali-costume/atlas-collection-r7')
DOCS = PROJ / 'docs/atlas-collection-r13-heqing'
BASE = PROJ / 'build/atlas-collection-r13-heqing'
OUT = BASE / 'report/atlas-collection-r13-heqing.html'
OUT.parent.mkdir(parents=True, exist_ok=True)

EV = list(csv.DictReader(open(DOCS / 'evidence.csv', encoding='utf-8')))
DED = list(csv.DictReader(open(DOCS / 'dedup.csv', encoding='utf-8')))
REV = list(csv.DictReader(open(DOCS / 'review.csv', encoding='utf-8')))
LIT = list(csv.DictReader(open(DOCS / 'literature.csv', encoding='utf-8')))
SRC = list(csv.DictReader(open(DOCS / 'sources.csv', encoding='utf-8')))
LOG = list(csv.DictReader(open(DOCS / 'search-log.csv', encoding='utf-8')))

TOWNS = [
 ('松桂镇', 'heqing-songgui', 0),
 ('六合彝族乡', 'heqing-liuhe', 0),
 ('中江镇', 'heqing-zhongjiang', 0),
 ('金墩乡（甸南）', 'heqing-jindun', 8),
 ('朵美乡', 'heqing-duomei', 0),
 ('黄坪镇', 'heqing-huangping', 0),
 ('辛屯镇', 'heqing-xintun', 0),
 ('草海镇（含新华村）', 'heqing-caohai', 11),
 ('鹤庆县城/未定位', 'heqing-countytown', 5),
]

def b64(slug):
    p = PROJ / slug
    im = Image.open(p).convert('RGB')
    im.thumbnail((720, 720), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=72, optimize=True, progressive=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()

def esc(s):
    return html.escape(s or '')

def badge(text, cls=''):
    return '<span class="b %s">%s</span>' % (cls, esc(text))

order = {'heqing-songgui': 0, 'heqing-liuhe': 1, 'heqing-zhongjiang': 2, 'heqing-jindun': 3, 'heqing-duomei': 4,
         'heqing-huangping': 5, 'heqing-xintun': 6, 'heqing-caohai': 7, 'heqing-countytown': 8, 'heqing-unlocated': 9}
EVS = sorted(EV, key=lambda r: (order.get(r['branch'], 99), r['record_id']))

# group cards
groups = {}
for r in EVS:
    key = r['branch']
    groups.setdefault(key, []).append(r)

GNAME = {'heqing-songgui': '松桂镇', 'heqing-liuhe': '六合彝族乡', 'heqing-zhongjiang': '中江镇',
         'heqing-jindun': '金墩乡（甸南）', 'heqing-duomei': '朵美乡', 'heqing-huangping': '黄坪镇',
         'heqing-xintun': '辛屯镇', 'heqing-caohai': '草海镇（新华村/银匠村）', 'heqing-countytown': '鹤庆县城（云鹤镇）',
         'heqing-unlocated': '未定位（原文未注村名）'}

cards = []
for key, rows in groups.items():
    cards.append('<h3 id="%s">%s<span class="cnt">本期净新 %d 幅</span></h3>' % (key, esc(GNAME.get(key, key)), len(rows)))
    cards.append('<div class="grid">')
    for r in rows:
        cards.append('<article class="card">')
        cards.append('<div class="ph"><img src="%s" alt="%s" loading="lazy"></div>' % (b64(r['local_path']), esc(r['record_id'])))
        cards.append('<div class="meta">')
        cards.append('<div class="rid">%s<span>%s</span></div>' % (esc(r['record_id']), esc(r['kind'])))
        cards.append('<p class="cap">%s</p>' % esc(r['caption']))
        cards.append('<dl>')
        cards.append('<dt>形制可见</dt><dd>%s</dd>' % esc(r['parts'].replace('|', '／')))
        cards.append('<dt>视角</dt><dd>%s</dd>' % esc(r['view']))
        cards.append('<dt>穿着状态</dt><dd>%s</dd>' % esc(r['wear_state']))
        cards.append('<dt>村籍原文依据</dt><dd>%s</dd>' % esc(r['identity_basis']))
        cards.append('<dt>作者/媒体/日期</dt><dd>%s</dd>' % esc(r['attribution'] + '｜' + r['source_family'] + '｜' + r['published_at']))
        cards.append('<dt>原图注</dt><dd>%s</dd>' % esc(r['caption']))
        cards.append('<dt>限制</dt><dd>%s</dd>' % esc(r['limits']))
        cards.append('</dl>')
        cards.append('<p class="tags">%s %s %s</p>' % (badge('净新 strict', 'ok'), badge('不可发布（授权未获）', 'warn'),
                    badge('旧库最近距离 ' + next((d['nearest_old_dhash_distance'] for d in DED if d['cid'] == r['record_id'].replace('HQ13-', '').lower()), '—'), 'dim')))
        cards.append('</div></article>')
    cards.append('</div>')
    cards.append('</section>')

zero_towns = [(n, c) for n, k, c in TOWNS if c == 0]
zero_html = ''.join('<li><b>%s</b><span>本期净新 0 幅</span></li>' % esc(n) for n, c in zero_towns)

ex_by_decision = {}
for d in DED:
    if d['include'] == 'no':
        ex_by_decision.setdefault(d['decision'], []).append(d)
ex_html = []
for dec, rows in ex_by_decision.items():
    ex_html.append('<details><summary>%s · %d 幅</summary><table><tbody>' % (esc(dec), len(rows)))
    for d in rows:
        ex_html.append('<tr><td class="mono">%s</td><td>%s</td><td>%s</td></tr>' % (esc(d['cid']), esc(d['family']), esc(d['exclusion_reason'])))
    ex_html.append('</tbody></table></details>')

lit_rows = ''.join(
    '<tr><td class="mono">%s</td><td>%s<br><span class="sm">%s｜%s</span></td><td class="q">%s</td><td>%s</td></tr>' % (
        esc(r['record_id']), esc(r['title']), esc(r['publisher']), esc(r['published_at']), esc(r['quote']), esc(r['branch_scope']))
    for r in LIT)
src_rows = ''.join(
    ('<tr><td class="mono">%s</td><td>%s<br><span class="sm">%s</span></td><td>%s</td>'
     '<td class="n">%s</td><td class="n">%s</td><td>%s</td></tr>') % (
        esc(r['family_id']), esc(r['family_name']), esc(r['channel']), esc(r['date_or_access']),
        esc(r['net_new_images']), esc(r['strict']), esc(r['notes']))
    for r in SRC)
log_rows = ''.join('<tr><td class="n">%s</td><td class="mono tool">%s</td><td>%s</td><td class="n">%s</td><td class="n">%s</td><td>%s</td></tr>' % (
    esc(r['seq']), esc(r['tool']), esc(r['query_or_url']), esc(r['docs_returned']), esc(r['docs_used']), esc(r['decision']) + '｜' + esc(r['note']))
    for r in LOG)

town_rows = ''.join('<tr><td>%s</td><td class="n">%d</td><td>%s</td></tr>' % (esc(n), c, '— 仍为 0' if c == 0 else '已覆盖')
                     for n, k, c in TOWNS)

occ = {}
for r in EVS:
    occ[r['occasion']] = occ.get(r['occasion'], 0) + 1
occ_rows = ''.join('<tr><td>%s</td><td class="n">%d</td></tr>' % (esc(k), v) for k, v in sorted(occ.items(), key=lambda x: -x[1]))

N = len(EV)
HTML = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>鹤庆县域白族服饰公开来源采集 r13 · 净新 %(N)d 幅</title>
<style>
:root{--ink:#1b1a17;--mid:#57534a;--line:#e2ddd2;--bg:#faf8f3;--accent:#8a3b2c;--ok:#2f6b46;--warn:#8a5b12}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 "Songti SC","Source Han Serif SC",Georgia,serif;padding:0 18px 64px;overflow-wrap:break-word;word-break:break-word}
code{overflow-wrap:anywhere;word-break:break-all;font-size:.92em}
.wrap{max-width:1180px;margin:0 auto}
header{padding:44px 0 18px;border-bottom:2px solid var(--ink)}
h1{font-size:clamp(22px,4.6vw,40px);line-height:1.25;margin:0 0 8px;letter-spacing:.02em}
.sub{color:var(--mid);font-size:clamp(13px,2.2vw,15px)}
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:22px 0 6px}
.kpi{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.kpi b{display:block;font-size:clamp(20px,3.6vw,30px);line-height:1.15}
.kpi span{color:var(--mid);font-size:12px}
h2{scroll-margin-top:12px;margin:44px 0 10px;font-size:clamp(17px,3vw,24px);border-left:5px solid var(--accent);padding-left:10px}
h3{margin:26px 0 10px;font-size:clamp(15px,2.6vw,19px);display:flex;justify-content:space-between;align-items:baseline;gap:10px;border-bottom:1px dashed var(--line);padding-bottom:6px}
h3 .cnt{color:var(--mid);font-weight:400;font-size:12px;white-space:nowrap}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%%,320px),1fr));gap:14px}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.ph{background:#111;display:flex;justify-content:center}
.ph img{width:100%%;height:auto;max-height:420px;object-fit:contain;display:block}
.meta{padding:10px 12px 12px}
.rid{font:600 12px/1.4 ui-monospace,Menlo,monospace;color:var(--mid);display:flex;justify-content:space-between;gap:8px;margin-bottom:6px}
.cap{font-size:13.5px;margin:0 0 8px;color:#332f28}
dl{margin:0;font-size:12.5px}
dt{color:var(--accent);font-weight:600;margin-top:6px}
dd{margin:1px 0 0;color:var(--mid);word-break:break-word}
.tags{margin:9px 0 0;display:flex;flex-wrap:wrap;gap:5px}
.b{font:500 11px/1.6 system-ui,sans-serif;padding:1px 7px;border-radius:20px;border:1px solid var(--line);background:#f2efe7}
.b.ok{color:var(--ok);border-color:#c4dbc9;background:#eef6f0}
.b.warn{color:var(--warn);border-color:#e2d3ae;background:#fbf4e3}
.b.dim{color:var(--mid)}
table{width:100%%;border-collapse:collapse;font-size:12.5px;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden}
th,td{padding:7px 9px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left}
th{background:#f1ede3;font-weight:600;white-space:nowrap}
td.n{white-space:nowrap;text-align:right}
td.tool{white-space:nowrap}
td.mono{font-family:ui-monospace,Menlo,monospace;font-size:11.5px;color:var(--mid)}
td.q{max-width:520px}
.sm{color:var(--mid);font-size:11.5px}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
details{margin:10px 0;background:#fff;border:1px solid var(--line);border-radius:10px;padding:6px 12px}
details summary{cursor:pointer;font-size:13px;font-weight:600;color:var(--accent)}
ul.zeros{list-style:none;padding:0;margin:10px 0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%%,200px),1fr));gap:8px}
ul.zeros li{background:#fff;border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:8px;padding:9px 11px;display:flex;justify-content:space-between;gap:8px;font-size:13px}
ul.zeros li span{color:var(--mid);font-size:11.5px}
.note{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px;font-size:13px;color:#3a352c;overflow-wrap:anywhere}
.wrap{overflow-x:hidden}
footer{margin-top:46px;border-top:1px solid var(--line);padding-top:14px;color:var(--mid);font-size:11.5px}
@media (max-width:520px){
 .kpis{grid-template-columns:repeat(2,minmax(0,1fr))}
 body{padding:0 12px 48px}
 h3{flex-direction:column;align-items:flex-start;gap:2px}
 .ph img{max-height:300px}
 .scroll table{min-width:600px}
 .scroll table.t6{min-width:0}
 .tlog th:nth-child(4),.tlog td:nth-child(4),.tlog th:nth-child(5),.tlog td:nth-child(5){display:none}
 .tsrc th:nth-child(5),.tsrc td:nth-child(5){display:none}
}
@media print{.grid{grid-template-columns:repeat(2,1fr)}.card{break-inside:avoid}}
</style></head><body><div class="wrap">
<header>
<h1>鹤庆县域白族服饰 · 公开来源采集与净新核算（r13）</h1>
<div class="sub">范围：松桂、六合彝族乡、中江、金墩（甸南）、朵美、黄坪、辛屯、草海（含新华村银饰工艺场合、马耳山与草海湿地节庆）｜仅公开免登录来源｜采集日 2026-12-24｜单文件离线报告</div>
<div class="kpis">
 <div class="kpi"><b>%(N)d</b><span>本期严格净新幅数（旧库 SHA/dHash 不命中）</span></div>
 <div class="kpi"><b>0</b><span>可发布幅数（授权未获，全部 internal-only）</span></div>
 <div class="kpi"><b>13</b><span>旧库同图/近似命中（不计净新）</span></div>
 <div class="kpi"><b>5/9</b><span>仍为 0 的镇村（含六合、中江）</span></div>
</div>
</header>

<h2 id="sec-conclusion">结论先行</h2>
<div class="note">
<p><b>覆盖面</b>：本轮只计“可读服饰/工艺主体”的净新图，共 %(N)d 幅，落在 <b>草海 11</b>、<b>金墩（甸南）8</b>、<b>县城/未定位 5</b>。松桂、六合彝族乡、中江、朵美、黄坪仍为 0 幅。</p>
<p><b>六合不是没材料，而是材料不是白族</b>：六合彝族乡公开可得的服饰影像全部是彝族支系“白依人”火草衣（人民网/云南网/云南日报 2026-11 图组，8 幅）。这 8 幅与 <code>atlas-collection-round6/originals/baiyi-*.jpg</code> 逐一 dHash=0 同图，且 round6 已判 <b>excluded-scope</b>（非白族六合妇女装）。本轮沿用该口径，故六合白族服饰仍记 0，并留痕防止“外观像白族就并入白族”。</p>
<p><b>松桂只有文字没有图</b>：Jim Goodman（2020）明确记“松桂妇女进城赶集，除头饰外与县城相同；老幼皆戴大号黑色圆贝雷帽，左檐缀宝石星状饰”，与县城“灰色毛式宽檐帽”形成明确区分；美篇（2023）另记龙珠村“尖尖帽”（蓝布头巾+白线镶边+包尖髻+尖角蝴蝶）。两处均为文本，未见可直取的公开图。</p>
<p><b>可发布 = 0</b>：全部 13 个来源页均未声明开放许可，含党报“未经授权不得转载”声明；本轮一律 internal-only，不推送、不联系机构。</p>
</div>

<h2 id="sec-towns">镇村覆盖</h2>
<div class="scroll"><table><thead><tr><th>镇/村</th><th>本期净新</th><th>状态</th></tr></thead><tbody>%(towns)s</tbody></table></div>
<ul class="zeros">%(zero)s</ul>

<h2 id="sec-occasions">场合分布</h2>
<div class="scroll"><table><thead><tr><th>场合</th><th>净新幅数</th></tr></thead><tbody>%(occ)s</tbody></table></div>

<h2 id="sec-figures">图版（按镇村分组）</h2>
<p class="sub">每幅登记：作者/媒体/日期、原图注、村籍原文依据、可见形制、穿着状态、限制与授权。图中人物年龄/婚况/族属仅按原文或形制判读，不推断。</p>
%(cards)s

<h2 id="sec-excluded">排除清单（%(exN)d 幅，分组留痕）</h2>
%(ex)s

<h2 id="sec-literature">文献（%(litN)d 条）</h2>
<div class="scroll"><table><thead><tr><th>ID</th><th>标题/出版</th><th>可引原文</th><th>适用范围</th></tr></thead><tbody>%(lit)s</tbody></table></div>

<h2 id="sec-sources">来源（%(srcN)d 族）</h2>
<div class="scroll"><table class="t6 tsrc"><thead><tr><th>family_id</th><th>来源</th><th>日期/访问</th><th>净新</th><th>strict</th><th>说明</th></tr></thead><tbody>%(src)s</tbody></table></div>

<h2 id="sec-log">检索与抓取日志（%(logN)d 条）</h2>
<div class="scroll"><table class="t6 tlog"><thead><tr><th>#</th><th>工具</th><th>查询/URL</th><th>返回</th><th>采用</th><th>判定</th></tr></thead><tbody>%(log)s</tbody></table></div>

<footer>
<p>本报告为单文件离线交付：全部图片以 base64 内嵌，样式内联，无任何外部请求；断网可读。原始图像存于 Git 忽略目录 <code>build/atlas-collection-r13-heqing/images/originals/</code>，未推送、未上链、未联系任何机构或个人。</p>
<p>台账口径：只计净新（严格）与可发布分列；缺项不写，不推断年龄、婚况、族属；同一图多源转载按 SHA/dHash 归并。数据版本：evidence.csv / image-delta.csv / dedup.csv / review.csv / sources.csv / literature.csv / search-log.csv。</p>
</footer>
</div></body></html>""" % dict(
    N=N, towns=town_rows, zero=zero_html, occ=occ_rows, cards='\n'.join(cards),
    exN=sum(len(v) for v in ex_by_decision.values()), ex='\n'.join(ex_html),
    litN=len(LIT), lit=lit_rows, srcN=len(SRC), src=src_rows, logN=len(LOG), log=log_rows)

OUT.write_text(HTML, encoding='utf-8')
print('written', OUT, round(OUT.stat().st_size / 1024), 'KB')
