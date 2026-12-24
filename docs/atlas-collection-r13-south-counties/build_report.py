#!/usr/bin/env python3
"""Render the single-file offline report for r13 south-counties collection.

Reads evidence.csv / image-delta.csv / dedup.csv / review.csv / sources.csv /
literature.csv / search-log.csv and the ignored original cache, writes
<build>/report/atlas-collection-r13-south-counties-report.html with base64
thumbnails so the file is fully offline and free of external resources.
"""
import base64, collections, csv, hashlib, html, io, os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(os.path.dirname(os.path.dirname(HERE)), "build", "atlas-collection-r13-south-counties")
OUT = os.path.join(BUILD, "report", "atlas-collection-r13-south-counties-report.html")
COUNTY_ORDER = [("binchuan", "宾川"), ("xiangyun", "祥云"), ("weishan", "巍山"),
                ("midu", "弥渡"), ("yangbi", "漾濞"), ("yongping", "永平")]


def rows(name):
    with open(os.path.join(HERE, name), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def esc(s):
    return html.escape(s or "")


def thumb(path, box=560):
    with Image.open(path) as im:
        im = im.convert("RGB")
        im.thumbnail((box, box))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=72)
    return base64.b64encode(buf.getvalue()).decode()


ev = rows("evidence.csv")
delta = {r["record_id"]: r for r in rows("image-delta.csv")}
dedup = rows("dedup.csv")
rev = {r["record_id"]: r for r in rows("review.csv")}
src = rows("sources.csv")
lit = rows("literature.csv")
log = rows("search-log.csv")

county_net = collections.Counter(d["county"] for d in delta.values() if d["net_new"] == "1")
strict = sum(1 for d in delta.values() if d["strict_delta"] == "1")
pub = sum(1 for d in delta.values() if d["publishable_delta"] == "1")
dec = collections.Counter(d["dedup_decision"] for d in dedup)

cards = []
for county, cname in COUNTY_ORDER:
    items = [r for r in ev if r["county"] == county]
    if not items:
        continue
    c = []
    for r in items:
        d = delta[r["record_id"]]
        badge = "证据A" if r["attest_level"] == "A" else "证据B"
        cls = "ok" if d["net_new"] == "1" else "dup"
        img = thumb(os.path.join(BUILD, os.path.basename(os.path.dirname(r["local_file"])), os.path.basename(r["local_file"])))
        c.append(f"""
        <figure class="card {cls}">
          <img alt="{esc(r['record_id'])}" src="data:image/jpeg;base64,{img}">
          <figcaption>
            <p class="rid">{esc(r['record_id'])} · <span class="badge {cls}">{badge}</span> · {esc(r['view'])}</p>
            <p class="cap">{esc(r['caption'])}</p>
            <p class="meta">族属：{esc(r['ethnicity'])}｜村籍：{esc(r['township'])} {esc(r['village'])}</p>
            <p class="basis">族属依据：{esc(r['ethnicity_basis'])}</p>
            <p class="basis">村籍依据：{esc(r['village_basis'])}</p>
            <p class="meta">出处：{esc(r['channel'])}《{esc(r['title'])}》{esc(r['date'])}；作者：{esc(r['author'])}</p>
            <p class="meta">授权：{esc(r['rights_note'])}｜净新 {esc(d['net_new'])}｜去重 {esc(d['dedup_decision'])}｜{esc(r['width'])}×{esc(r['height'])}｜{esc(r['sha256'][:16])}…</p>
          </figcaption>
        </figure>""")
    cards.append(f"<section class=\"county\"><h2>{cname}县（净新 {county_net[county]} 幅 / 登记 {len(items)} 幅）</h2><div class=\"grid\">{''.join(c)}</div></section>")

src_rows = "".join(
    f"<tr><td>{esc(r['family_id'])}</td><td>{esc(r['county'])}</td><td>{esc(r['locality'])}</td>"
    f"<td>{esc(r['channel'])}</td><td>{esc(r['title'])}</td><td>{esc(r['date'])}</td>"
    f"<td>{esc(r['included'])}</td><td>{esc(r['net_new'])}</td><td>{esc(r['status'])}</td></tr>" for r in src)
lit_rows = "".join(
    f"<tr><td>{esc(r['id'])}</td><td>{esc(r['type'])}</td><td>{esc(r['claim'])}</td><td>{esc(r['source'])}</td><td>{esc(r['url'])}</td></tr>" for r in lit)
log_rows = "".join(
    f"<tr><td>{esc(r['seq'])}</td><td>{esc(r['route'])}</td><td>{esc(r['query'])}</td><td>{esc(r['pages'])}</td>"
    f"<td>{esc(r['candidates'])}</td><td>{esc(r['net_new'])}</td><td>{esc(r['outcome'])}</td></tr>" for r in log)

doc = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>大理州南片与西片白族服饰公开图源采集 · 第十三轮（atlas-collection-r13）</title>
<style>
:root{{--ink:#1a1c1e;--muted:#5c6570;--line:#dde2e8;--bg:#f7f8fa;--ok:#0f7b52;--dup:#8a6d3b}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif}}
.wrap{{max-width:1180px;margin:0 auto;padding:32px 28px 64px}}
h1{{font-size:26px;line-height:1.35;margin:0 0 6px}}
.sub{{color:var(--muted);margin:0 0 22px}}
.kpis{{display:flex;flex-wrap:wrap;gap:12px;margin:0 0 26px}}
.kpi{{flex:1 1 150px;background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px}}
.kpi b{{display:block;font-size:22px}}
.kpi span{{color:var(--muted);font-size:13px}}
.panel{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin:0 0 22px}}
h2{{font-size:19px;margin:0 0 14px;padding-bottom:8px;border-bottom:1px solid var(--line)}}
h3{{font-size:16px;margin:18px 0 10px}}
.grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}}
.card{{margin:0;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden;display:flex;flex-direction:column}}
.card img{{width:100%;height:auto;display:block;background:#eceff3}}
.card.dup img{{opacity:.75}}
figcaption{{padding:10px 12px;font-size:12.5px;color:var(--muted)}}
.rid{{font-weight:700;color:var(--ink);margin:0 0 4px}}
.badge{{font-size:11px;border:1px solid currentColor;border-radius:20px;padding:0 6px}}
.badge.ok{{color:var(--ok)}} .badge.dup{{color:var(--dup)}}
.cap{{margin:0 0 6px;color:var(--ink);font-size:13px}}
.basis{{margin:0 0 4px}}
table{{width:100%;border-collapse:collapse;font-size:13px}}
th,td{{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top;overflow-wrap:anywhere;hyphens:auto}}
th{{background:#f2f5f8;font-weight:600}}
.url{{word-break:break-all;font-size:12px;color:var(--muted)}}
ul{{margin:0;padding-left:18px}}
@media (max-width:820px){{
  .wrap{{padding:20px 14px 48px}}
  .grid{{grid-template-columns:1fr}}
  h1{{font-size:21px}}
  .kpis{{gap:10px}}
  .kpi{{flex:1 1 45%}}
  table{{font-size:12px;table-layout:fixed}}
  th,td{{padding:5px 6px}}
  .panel{{padding:14px}}
}}
</style></head>
<body><div class="wrap">
<h1>大理州南片与西片白族服饰公开图源采集（第十三轮）</h1>
<p class="sub">宾川 · 祥云 · 巍山 · 弥渡 · 漾濞 · 永平｜只登记、不绘图、不做形制收口｜2026-12-24 CST｜离线单文件报告</p>

<div class="kpis">
  <div class="kpi"><b>{len(ev)}</b><span>登记图像（纳入）</span></div>
  <div class="kpi"><b>{len(dedup)}</b><span>候选与排除合计</span></div>
  <div class="kpi"><b>{sum(county_net.values())}</b><span>净新（相对旧台账）</span></div>
  <div class="kpi"><b>{sum(1 for r in ev if r['attest_level']=='A')}</b><span>证据A（族属+村籍同证）</span></div>
  <div class="kpi"><b>{strict}</b><span>严格（须书面授权，本轮 0）</span></div>
  <div class="kpi"><b>{pub}</b><span>可发布</span></div>
  <div class="kpi"><b>{len(src)}</b><span>来源家族</span></div>
</div>

<div class="panel">
<h2>口径与方法</h2>
<p>范围限于大理州南片与西片六县（宾川、祥云、巍山、弥渡、漾濞、永平）的<b>白族服饰</b>公开无登录来源，含鸡足山朝山节、密祉元宵灯会、巍山小吃节、接本主、博南文化节等场合。全部页面为普通 HTTP 公开访问：不登录、不绕墙、不推送、不联系机构、不请求许可。</p>
<p>逐图登记作者/媒体/日期/原图注/村籍原文依据/授权状态；<b>缺写缺</b>：年龄、婚况、族属一律不推断，原文未注明即留空并在依据列写明“原文未注”。<b>严格与可发布分开</b>：严格=族属与村籍均有原文、且画面直接呈现服饰；可发布=已取得著作权授权（本轮为 0）。严格另设门槛：族属与村籍同证之外，还须有书面授权出处与可核身份凭据；本轮无任何授权，故 <b>strict_delta 全为 0</b>，仅以“证据A/证据B”区分证据完备度（A=族属与村籍均有原文同证，B=族属未注或仅场合级）。<b>只计净新</b>：与 <code>docs/atlas-index-v2b/image-ledger.csv</code> 及各兄弟工作区旧台账做 SHA-256 精确比对与 dHash64≤4 近似比对，命中即不计净新。</p>
<p>原件只存放于 Git 忽略目录 <code>build/atlas-collection-r13-south-counties/</code>，本报告内嵌缩略图（data:image），无外部链接与外部资源请求。</p>
</div>

<div class="panel">
<h2>分县净新</h2>
<table><tr><th>县</th><th>登记</th><th>净新</th><th>说明</th></tr>
{''.join(f"<tr><td>{cn}</td><td>{sum(1 for r in ev if r['county']==ck)}</td><td>{county_net[ck]}</td><td>{'村籍/场合均落地' if county_net[ck]>=5 else '样本偏少，仅县级或场合级证据'}</td></tr>" for ck, cn in COUNTY_ORDER)}
</table>
</div>

{''.join(cards)}

<div class="panel">
<h2>来源家族</h2>
<table><tr><th>family</th><th>县</th><th>地点</th><th>渠道</th><th>标题</th><th>日期</th><th>纳入</th><th>净新</th><th>状态</th></tr>{src_rows}</table>
</div>

<div class="panel">
<h2>文献与口径依据</h2>
<table><tr><th>ID</th><th>类型</th><th>引文要点</th><th>出处</th><th>URL（文本，非链接）</th></tr>{lit_rows}</table>
</div>

<div class="panel">
<h2>检索与换路记录</h2>
<table><tr><th>#</th><th>路线</th><th>检索式/页面</th><th>页</th><th>候选</th><th>净新</th><th>结果</th></tr>{log_rows}</table>
</div>

<div class="panel">
<h2>仍为空的坐标（不推断、不补白）</h2>
<ul>
<li><b>永平</b>：仅 2 幅博南文化节《七彩霓裳》展演群像，族属未注、无村级白族服饰证据；杉阳、厂街未获可核验的白族服饰图。</li>
<li><b>漾濞</b>：苍山西镇马厂村 5 幅有“身着精美白族服饰”原文；平坡仅 1 幅学生队列（族属未注）。苍山西坡其余村无白族服饰图。</li>
<li><b>巍山</b>：古城小吃节 3 幅、绣苍洱特展 8 幅均为展演/走秀语境，庙街、大仓未获村级白族服饰图。</li>
<li><b>祥云</b>：禾甸检村、禾甸大营有图；云南驿、米甸仅有文字与古镇场景，无白族服饰人物图。</li>
<li><b>弥渡</b>：密祉灯会 18 幅均为灯班演出装，族属未注；红岩、寅街未获白族服饰图。</li>
<li><b>宾川</b>：鸡足山镇沙址、大营镇萂村有图；平川、州城仅文艺汇演（彝族/广场舞），未纳入。</li>
</ul>
</div>

<p class="sub">生成时间 2026-12-24 CST；报告由 <code>docs/atlas-collection-r13-south-counties/build_report.py</code> 生成，离线可用。</p>
</div></body></html>"""

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(doc)
print(OUT, len(doc.encode()), hashlib.sha256(doc.encode()).hexdigest())
