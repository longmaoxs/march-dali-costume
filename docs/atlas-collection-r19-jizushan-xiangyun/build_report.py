# -*- coding: utf-8 -*-
"""r19 离线报告构建器（宾川鸡足山朝山会 + 祥云禾甸/米甸 + 弥渡密祉灯会大面积采集）。

读同目录 CSV（evidence / image-delta / dedup / review / sources / literature / search-log /
gap-fill-report / coverage）与 report/thumbs/*.jpg，输出 report/index.html 及双视口验收页。
不联网、不引外部字体与 CDN；宽窄两屏自适应（1280 / 390 双视口验收）。
用法：python3 build_report.py
"""
import csv, html, os, datetime, subprocess, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
IMG = os.path.join(ROOT, 'build/atlas-collection-r19-jizushan-xiangyun/images/originals')


def rows(name):
    p = os.path.join(HERE, name)
    if not os.path.exists(p):
        return []
    return list(csv.DictReader(open(p, encoding='utf-8')))


EV = rows('evidence.csv')
GAP = rows('gap-fill-report.csv')
DEDUP = rows('dedup.csv')
SRC = rows('sources.csv')
LIT = rows('literature.csv')
SL = rows('search-log.csv')
COV = rows('coverage.csv')


def e(x):
    return html.escape(str(x or ''), quote=True)


# ---- thumbs ----
TH = os.path.join(HERE, 'report', 'thumbs')
os.makedirs(TH, exist_ok=True)
for r in EV:
    src = os.path.join(ROOT, r['local_path'])
    dst = os.path.join(TH, r['record_id'] + '.jpg')
    if os.path.exists(src) and not os.path.exists(dst):
        subprocess.run(['sips', '-Z', '640', src, '--out', dst], capture_output=True)

village_counts = {}
for g in GAP:
    v = g['village']
    village_counts[v] = village_counts.get(v, 0) + 1
filled_cells = sum(1 for c in COV if int(c['added'] or 0) > 0)
net_new = len(EV)
cells_total = len(COV) + len(GAP)
zero_cells = len(GAP)
zero_by_village = {}
for g in GAP:
    zero_by_village[g['village']] = zero_by_village.get(g['village'], 0) + 1
grade_count = {}
for r in EV:
    grade_count[r['evidence_grade']] = grade_count.get(r['evidence_grade'], 0) + 1
town_counts = {}
for c in COV:
    town_counts[c['town']] = town_counts.get(c['town'], 0) + int(c['added'] or 0)

town_bar = ''
for t, n in town_counts.items():
    cells = [c for c in COV if c['town'] == t]
    filled = sum(1 for c in cells if int(c['added'] or 0) > 0)
    town_bar += f'<div class="vrow"><span>{e(t)}</span><b>{n} 幅</b><em>{filled}/{len(cells)} 格有图</em></div>'

village_bar = ''
for v, n in village_counts.items():
    z = zero_by_village.get(v, 0)
    village_bar += f'<div class="vrow"><span>{e(v)}</span><b>{n - z}/{n}</b><em>仍 0：{z} 格</em></div>'
cov_bar = ''
for c in COV:
    mark = '✔' if int(c['added'] or 0) > 0 else '0'
    cov_bar += (f'<div class="vrow"><span>{e(c["town"])}·{e(c["village"])}</span>'
                f'<b>{e(c["occasion_cell"])}：{e(c["added"])} 幅 {mark}</b>'
                f'<em>基线 {e(c["prior_count"])} · {e(c["record_ids"])}</em></div>')

def vkey(x):
    return x.split('（')[0]
chip_keys = sorted({vkey(r['locality']) for r in EV})
chips = ''.join(
    f'<button class="chip" data-v="{e(k)}">{e(k)}<span>{sum(1 for r in EV if vkey(r["locality"]) == k)}</span></button>'
    for k in chip_keys)

cards = ''
for r in EV:
    thumb = f"thumbs/{e(r['record_id'])}.jpg"
    cards += f"""
    <article class="card" data-v="{e(vkey(r['locality']))}">
      <a class="shot" href="{thumb}" target="_blank" rel="noopener"><img src="{thumb}" alt="{e(r['item_title'])}" loading="lazy"></a>
      <div class="meta">
        <div class="kicker"><span class="pill g-{e(r['evidence_grade'])}">{e(r['evidence_grade'])} 级</span>
          <span class="lo">{e(r['locality'])}</span><span class="oc">{e(r['occasion'])}</span>
          <span class="yr">{e(r['era'])}</span></div>
        <h3>{e(r['item_title'])}</h3>
        <p class="cap">{e(r['caption'])}</p>
        <dl>
          <dt>村籍依据</dt><dd>{e(r['identity_basis'])}</dd>
          <dt>构件</dt><dd>{e(r['parts'])}</dd>
          <dt>视角 · 着装状态</dt><dd>{e(r['view'])} · {e(r['wear_state'])}</dd>
          <dt>判读备注</dt><dd>{e(r['detail_review'])}</dd>
          <dt>来源</dt><dd>{e(r['attribution'])} · {e(r['published_at'])} · {e(r['pixel_size'])}</dd>
          <dt>权利</dt><dd>内部研究用（internal-only）；未获再发布授权，strict/publishable 计 0</dd>
          <dt>指纹</dt><dd class="fp">{e(r['sha_dhash'])} · {e(r['sha256'])[:16]}…</dd>
        </dl>
        <a class="src" href="{e(r['source_url'])}" target="_blank" rel="noopener">原文页</a>
      </div>
    </article>"""

gap_rows = ''
for g in GAP:
    gap_rows += (f'<tr class="zero" data-v="{e(g["village"])}">'
                 f'<td class="num">{e(g["gap_rank"])}</td>'
                 f'<td>{e(g["town"])}·<b>{e(g["village"])}</b></td>'
                 f'<td>{e(g["occasion_cell"])}</td>'
                 f'<td class="dim">{e(g["status"])}</td>'
                 f'<td class="why">{e(g["reason_if_zero"])}</td></tr>')

dup_rows = ''
for d in DEDUP:
    cls = 'ok' if d['admitted'] == '1' else 'zero'
    dup_rows += (f'<tr class="{cls}"><td>{e(d["cand_id"])}</td><td>{e(d["locality"])}</td><td>{e(d["occasion"])}</td>'
                 f'<td class="dim">{e(d["pixel_size"])}</td><td class="num">{e(d["near_distance"])}</td>'
                 f'<td>{"纳入" if d["admitted"]=="1" else "排除"}</td>'
                 f'<td class="why">{e(d["exclude_reason"]) or "净新"}</td></tr>')

src_rows = ''
for s in SRC:
    src_rows += (f'<tr><td>{e(s["family_id"])}</td><td>{e(s["name"])}</td><td>{e(s["publisher"])}</td>'
                 f'<td class="num">{e(s["admitted_count"])}</td><td class="why">{e(s["status_note"])}</td></tr>')

lit_rows = ''
for l in LIT:
    lit_rows += (f'<tr><td>{e(l["lit_id"])}</td><td>{e(l["source_url"])}</td><td>{e(l["locality"])}</td>'
                 f'<td class="why">{e(l["title"])}</td><td class="why">{e(l["recorded_note"])}</td></tr>')

log_rows = ''
for s in SL:
    log_rows += (f'<tr><td class="num">{e(s["seq"])}</td><td class="dim">{e(s["action"])}</td>'
                 f'<td>{e(s["query_or_url"])}</td><td class="num">{e(s["items_found"])}</td>'
                 f'<td class="why">{e(s["result"])}</td><td class="dim">{e(s["blocked_by"])}</td></tr>')

HTML = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>r19 鸡足山朝山会与祥云弥渡大面采集 · 离线报告</title>
<style>
  :root {{ --ink:#15181d; --dim:#6b7280; --line:#e5e7eb; --bg:#fbfbfa; --accent:#8c2f1f; --ok:#1f6b45; --zero:#9aa1ab; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
    font:16px/1.6 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif; }}
  .wrap {{ max-width:1180px; margin:0 auto; padding:28px 20px 72px; }}
  header h1 {{ font-size:clamp(20px,4.6vw,30px); line-height:1.25; margin:0 0 6px; }}
  header .sub {{ color:var(--dim); font-size:14px; }}
  .kpi {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(128px,1fr)); gap:10px; margin:22px 0 8px; }}
  .kpi div {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:12px 14px; }}
  .kpi b {{ display:block; font-size:24px; line-height:1.2; }}
  .kpi span {{ color:var(--dim); font-size:12px; }}
  .note {{ background:#fff8ef; border:1px solid #f1dfc4; border-radius:10px; padding:12px 14px; font-size:14px; margin:16px 0 26px; }}
  h2 {{ font-size:18px; margin:34px 0 10px; padding-bottom:6px; border-bottom:1px solid var(--line); }}
  .vrow {{ display:flex; flex-wrap:wrap; gap:0 10px; align-items:baseline; font-size:14px; padding:6px 0; border-bottom:1px solid #f1f0ea; }}
  .vrow span {{ flex:1 1 auto; min-width:0; overflow-wrap:anywhere; }}
  .vrow b {{ color:var(--ok); white-space:nowrap; }} .vrow em {{ color:var(--dim); font-style:normal; white-space:nowrap; }}
  .chips {{ display:flex; flex-wrap:wrap; gap:8px; margin:12px 0; }}
  .chip {{ border:1px solid var(--line); background:#fff; border-radius:999px; padding:5px 12px; font-size:13px; color:var(--ink); cursor:pointer; }}
  .chip span {{ color:var(--dim); margin-left:6px; }}
  .chip.on {{ border-color:var(--accent); color:var(--accent); }}
  .cards {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(320px,1fr)); gap:18px; }}
  .card {{ background:#fff; border:1px solid var(--line); border-radius:12px; overflow:hidden; display:flex; flex-direction:column; }}
  .shot {{ display:block; background:#f3f4f6; }}
  .shot img {{ display:block; width:100%; height:auto; max-height:520px; object-fit:cover; }}
  .meta {{ padding:14px 16px 18px; }}
  .kicker {{ display:flex; flex-wrap:wrap; gap:8px; align-items:center; font-size:12px; color:var(--dim); margin-bottom:6px; }}
  .pill {{ border-radius:6px; padding:2px 7px; color:#fff; font-weight:600; }}
  .g-A {{ background:#1f6b45; }} .g-B {{ background:#8c6a1f; }} .g-C {{ background:#6b7280; }} .g-D {{ background:#9aa1ab; }}
  .lo {{ color:var(--accent); font-weight:600; }}
  h3 {{ font-size:15px; margin:4px 0 8px; line-height:1.45; }}
  .cap {{ font-size:13px; color:var(--dim); margin:0 0 10px; }}
  dl {{ margin:0; font-size:13px; }}
  dt {{ color:var(--dim); margin-top:8px; }}
  dd {{ margin:2px 0 0; }}
  .fp {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:11px; color:var(--dim); word-break:break-all; }}
  .src {{ display:inline-block; margin-top:12px; font-size:12px; color:var(--accent); text-decoration:none; border-bottom:1px dotted currentColor; }}
  table {{ width:100%; min-width:560px; border-collapse:collapse; font-size:13px; background:#fff; }}
  th,td {{ text-align:left; padding:8px 10px; border-bottom:1px solid var(--line); vertical-align:top; white-space:nowrap; }}
  th {{ position:sticky; top:0; background:#f7f7f6; font-weight:600; font-size:12px; }}
  .num {{ text-align:right; font-variant-numeric:tabular-nums; }}
  .dim {{ color:var(--dim); }}
  .why {{ color:#4b5563; white-space:normal; min-width:260px; max-width:460px; }}
  tr.zero td {{ background:#fcfcfb; }}
  .gaptable {{ min-width:0; }}
  .gaptable th, .gaptable td {{ white-space:normal; }}
  @media (max-width:600px) {{
    .gaptable, .gaptable tbody, .gaptable tr, .gaptable td {{ display:block; width:auto; }}
    .gaptable thead {{ display:none; }}
    .gaptable tr {{ border-bottom:1px solid var(--line); padding:10px 12px; }}
    .gaptable td {{ border:0; padding:1px 0; }}
    .gaptable td.why {{ min-width:0; max-width:none; color:#4b5563; }}
    .gaptable td:nth-child(4) {{ display:none; }}
  }}
  .scroll {{ overflow-x:auto; border:1px solid var(--line); border-radius:10px; }}
  footer {{ margin-top:36px; color:var(--dim); font-size:12px; }}
  @media (max-width:600px) {{
    .wrap {{ padding:18px 14px 56px; }}
    .cards {{ grid-template-columns:1fr; }}
    table {{ font-size:12px; min-width:700px; }}
    th,td {{ padding:6px 8px; }}
    .why {{ min-width:220px; max-width:300px; }}
    .vrow span {{ flex:1 0 100%; }}
    .vrow b {{ margin-right:10px; }}
    .vrow em {{ white-space:normal; overflow-wrap:anywhere; flex:1 0 100%; }}
  }}
</style>
</head>
<body>
<div class="wrap">
<header>
  <h1>宾川鸡足山朝山会 · 祥云禾甸米甸 · 弥渡密祉灯会 · r19</h1>
  <div class="sub">atlas-collection-r19-jizushan-xiangyun · 宾川鸡足山镇／平川镇 · 祥云禾甸镇／米甸镇 · 弥渡密祉镇／寅街镇／红岩镇 · 生成于 {datetime.date.today().isoformat()} · 离线单文件（无外链资源、无 CDN）</div>
</header>

<section class="kpi">
  <div><b>{net_new}</b><span>净新幅数</span></div>
  <div><b>{filled_cells}</b><span>已回填格</span></div>
  <div><b>{cells_total}</b><span>目标格</span></div>
  <div><b>{zero_cells}</b><span>仍为 0 格</span></div>
  <div><b>0</b><span>strict / publishable</span></div>
  <div><b>{len(DEDUP)}</b><span>候选判重（含排除）</span></div>
</section>

<div class="note">
  本批为<b>大面积采集</b>，不绘图。净新 {net_new} 幅；strict 与 publishable 一律计 0（全部 internal-only）；
  证据强弱仅用 evidence_grade（{", ".join(f"{k} 级 {v} 幅" for k, v in sorted(grade_count.items()))}）。
  缺证据处一律写缺，不推断年龄、婚况与族属；山村多为多民族混居，凡图注未指明族属者按"族属未注"处理，彝族村图按 scope 排除、不充白族账。
</div>

<h2 id="town">按乡镇看产出</h2>
{town_bar}

<h2 id="village">按村（场合格）看回填率</h2>
{cov_bar}

<h2 id="images">净新图（点击图像看大图）</h2>
<div class="chips" id="chipsV">{chips}</div>
<div class="cards" id="cards">{cards}</div>

<h2 id="gaps">仍为 0 的格（{len(GAP)} 格）</h2>
<div class="scroll"><table class="gaptable">
  <thead><tr><th>优先级</th><th>乡镇 · 村</th><th>场合格</th><th>状态</th><th>仍 0 的原因</th></tr></thead>
  <tbody>{gap_rows}</tbody>
</table></div>

<h2 id="dedup">判重（候选 → 净新 / 排除）</h2>
<div class="scroll"><table>
  <thead><tr><th>候选</th><th>村</th><th>场合</th><th>尺寸</th><th>最近距离</th><th>结论</th><th>原因</th></tr></thead>
  <tbody>{dup_rows}</tbody>
</table></div>

<h2 id="sources">来源族</h2>
<div class="scroll"><table>
  <thead><tr><th>族</th><th>名称</th><th>出版方</th><th>入册</th><th>备注</th></tr></thead>
  <tbody>{src_rows}</tbody>
</table></div>

<h2 id="lit">文献与文本依据（不计幅）</h2>
<div class="scroll"><table>
  <thead><tr><th>ID</th><th>来源</th><th>地域</th><th>摘句</th><th>本轮用法</th></tr></thead>
  <tbody>{lit_rows}</tbody>
</table></div>

<h2 id="log">检索与抓取日志</h2>
<div class="scroll"><table>
  <thead><tr><th>#</th><th>动作</th><th>查询 / 目标</th><th>命中</th><th>结果</th><th>阻塞</th></tr></thead>
  <tbody>{log_rows}</tbody>
</table></div>

<footer>r19 · 内部研究材料 · 所有图像 media-copyright，未获再发布与肖像授权，请勿外发或用于生成式训练。</footer>
</div>
<script>
(function(){{
  var btns=document.querySelectorAll('#chipsV .chip'), cards=document.querySelectorAll('#cards .card');
  btns.forEach(function(b){{ b.addEventListener('click',function(){{
    var on=b.classList.contains('on');
    btns.forEach(function(x){{x.classList.remove('on')}});
    if(!on) b.classList.add('on');
    var v=on?null:b.dataset.v;
    cards.forEach(function(c){{ c.style.display=(!v||c.dataset.v.indexOf(v)===0)?'':'none'; }});
  }}); }});
}})();
</script>
</body>
</html>
"""

out = os.path.join(HERE, 'report', 'index.html')
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, 'w', encoding='utf-8').write(HTML)
print('wrote', out, len(HTML), 'bytes')

# viewport harness pages
def harness(name, width, anchor=''):
    src = 'index.html' + ('#' + anchor if anchor else '')
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;background:#ddd}}
iframe{{display:block;width:{width}px;height:2600px;border:0;background:#fff}}
</style></head><body><iframe src="{src}"></iframe></body></html>"""
    p = os.path.join(HERE, 'report', name)
    open(p, 'w', encoding='utf-8').write(doc)
    return p


print(harness('_v1280.html', 1280))
print(harness('_v390.html', 390))
print(harness('_v_gaps.html', 390, 'gaps'))
