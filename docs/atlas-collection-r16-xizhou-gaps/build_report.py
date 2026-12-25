# -*- coding: utf-8 -*-
"""r16 离线报告构建器。

读同目录 CSV（evidence / image-delta / dedup / review / sources / literature / search-log /
gap-fill-report）与 report/thumbs/*.jpg，输出 report/index.html。
不联网、不引外部字体与 CDN；宽窄两屏自适应（1280 / 390 双视口验收）。
用法：python3 build_report.py
"""
import csv, html, os, datetime

HERE = os.path.dirname(os.path.abspath(__file__))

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

def e(x):
    return html.escape(str(x or ''), quote=True)

def chips(village):
    return ''.join(
        f'<button class="chip" data-v="{e(v)}">{e(v)}<span>{n}</span></button>'
        for v, n in village_counts.items())

village_counts = {}
for g in GAP:
    village_counts[g['village']] = village_counts.get(g['village'], 0) + 1

filled_cells = sum(1 for g in GAP if g['filled'] == 'yes')
net_new = sum(int(g['images_added'] or 0) for g in GAP)
zero_by_village = {}
for g in GAP:
    if g['filled'] != 'yes':
        zero_by_village[g['village']] = zero_by_village.get(g['village'], 0) + 1

grade_count = {}
for r in EV:
    grade_count[r['evidence_grade']] = grade_count.get(r['evidence_grade'], 0) + 1

cards = ''
for r in EV:
    thumb = f"thumbs/{e(r['record_id'])}.jpg"
    cards += f"""
    <article class="card" data-v="{e(r['locality'])}">
      <a class="shot" href="{thumb}" target="_blank" rel="noopener"><img src="{thumb}" alt="{e(r['item_title'])}" loading="lazy"></a>
      <div class="meta">
        <div class="kicker"><span class="pill g-{e(r['evidence_grade'])}">{e(r['evidence_grade'])} 级</span>
          <span class="lo">{e(r['locality'])}</span><span class="oc">{e(r['occasion'])}</span>
          <span class="yr">{e(r['era'])}</span></div>
        <h3>{e(r['item_title'])}</h3>
        <p class="cap">{e(r['caption'])}</p>
        <dl>
          <dt>村籍依据</dt><dd>{e(r['identity_basis'])}</dd>
          <dt>构件</dt><dd>{e(r['parts'])}</dt>
          <dt>视角 · 着装状态</dt><dd>{e(r['view'])} · {e(r['wear_state'])}</dd>
          <dt>形制判读</dt><dd>{e(r['detail_review'])}</dd>
          <dt>来源</dt><dd>{e(r['attribution'])} · {e(r['published_at'])} · {e(r['pixel_size'])}</dd>
          <dt>权利</dt><dd>内部研究用（internal-only）；未获再发布授权，strict/publishable 计 0</dd>
          <dt>指纹</dt><dd class="fp">{e(r['sha_dhash'])} · {e(r['sha256'])[:16]}…</dd>
        </dl>
        <a class="src" href="{e(r['source_url'])}" target="_blank" rel="noopener">原文页</a>
      </div>
    </article>"""

gap_rows = ''
for g in GAP:
    st = 'ok' if g['filled'] == 'yes' else 'zero'
    gap_rows += (f'<tr class="{st}" data-v="{e(g["village"])}">'
                 f'<td class="num">{e(g["gap_rank"])}</td><td>{e(g["village"])}</td><td class="dim">{e(g["town"])}</td>'
                 f'<td>{e(g["occasion_cell"])}</td><td class="num">{e(g["images_added"])}</td>'
                 f'<td>{"✔" if g["filled"]=="yes" else "0"}</td>'
                 f'<td class="dim">{e(g["record_ids"]) or "—"}</td><td class="dim">{e(g["evidence_grades"])}</td>'
                 f'<td class="why">{e(g["reason_if_zero"]) or e(g["note"])}</td></tr>')

dup_rows = ''
for d in DEDUP:
    cls = 'ok' if d['decision'] == 'include' else 'zero'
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
    lit_rows += (f'<tr><td>{e(l["lit_id"])}</td><td>{e(l["title"])}</td><td>{e(l["locality"])}</td>'
                 f'<td class="why">{e(l["claim_verbatim"])}</td><td class="why">{e(l["recorded_note"])}</td></tr>')

log_rows = ''
for s in SL:
    log_rows += (f'<tr><td class="num">{e(s["seq"])}</td><td class="dim">{e(s["action"])}</td>'
                 f'<td>{e(s["query_or_url"])}</td><td class="num">{e(s["items_found"])}</td>'
                 f'<td class="why">{e(s["result"])}</td><td class="dim">{e(s["blocked_by"])}</td></tr>')

village_bar = ''
for v, n in village_counts.items():
    z = zero_by_village.get(v, 0)
    village_bar += f'<div class="vrow"><span>{e(v)}</span><b>{n - z}/{n}</b><em>仍 0：{z} 格</em></div>'

HTML = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>r16 喜洲片区 P1 空格定向补采 · 离线报告</title>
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
  .vrow {{ display:flex; gap:10px; align-items:baseline; font-size:14px; padding:4px 0; }}
  .vrow b {{ color:var(--ok); }} .vrow em {{ color:var(--dim); font-style:normal; }}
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
  table {{ width:100%; min-width:760px; border-collapse:collapse; font-size:13px; background:#fff; }}
  th,td {{ text-align:left; padding:8px 10px; border-bottom:1px solid var(--line); vertical-align:top; white-space:nowrap; }}
  th {{ position:sticky; top:0; background:#f7f7f6; font-weight:600; font-size:12px; }}
  .num {{ text-align:right; font-variant-numeric:tabular-nums; }}
  .dim {{ color:var(--dim); }}
  .why {{ color:#4b5563; white-space:normal; min-width:260px; max-width:460px; }}
  tr.zero td {{ background:#fcfcfb; }}
  .scroll {{ overflow-x:auto; border:1px solid var(--line); border-radius:10px; }}
  footer {{ margin-top:36px; color:var(--dim); font-size:12px; }}
  @media (max-width:600px) {{
    .wrap {{ padding:18px 14px 56px; }}
    .cards {{ grid-template-columns:1fr; }}
    table {{ font-size:12px; min-width:700px; }}
    th,td {{ padding:6px 8px; }}
    .why {{ min-width:220px; max-width:300px; }}
  }}
</style>
</head>
<body>
<div class="wrap">
<header>
  <h1>喜洲片区 P1 空格定向补采 · r16</h1>
  <div class="sub">atlas-collection-r16-xizhou-gaps · 依据 atlas-index-v3-coverage/gaps-priority.csv 的 P1 空格 · 生成于 {datetime.date.today().isoformat()} · 离线单文件（无外链、无 CDN）</div>
</header>

<section class="kpi">
  <div><b>{len(GAP)}</b><span>P1 目标格</span></div>
  <div><b>{filled_cells}</b><span>已回填格</span></div>
  <div><b>{net_new}</b><span>净新幅数</span></div>
  <div><b>{len(GAP)-filled_cells}</b><span>仍为 0 格</span></div>
  <div><b>0</b><span>strict / publishable</span></div>
  <div><b>{len(DEDUP)}</b><span>候选判重（含排除）</span></div>
</section>

<div class="note">
  本轮为<b>定向补采</b>，不是重扫：逐村逐场合单独检索，只计可与本村建立原文依据的图。净新 {net_new} 幅、回填 {filled_cells} 格；
  strict 与 publishable 一律计 0（全部 internal-only）；证据强弱仅用 evidence_grade（A/B/C/D，本轮 {", ".join(f"{k} {v} 幅" for k,v in sorted(grade_count.items()))}）。
  其余 {len(GAP)-filled_cells} 格未见可核的本村图注，逐格列明原因，不以邻村或镇区图充数。
</div>

<h2 id="village">按村看回填率</h2>
{village_bar}

<h2 id="images">净新图（点击图像看大图）</h2>
<div class="chips" id="chipsV">{chips('')}</div>
<div class="cards" id="cards">{cards}</div>

<h2 id="gaps">逐格回填结果（50 格）</h2>
<div class="scroll"><table>
  <thead><tr><th>#</th><th>村</th><th>镇</th><th>场合格</th><th>新增</th><th>回填</th><th>记录</th><th>等级</th><th>依据 / 仍 0 的原因</th></tr></thead>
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
  <thead><tr><th>ID</th><th>题名</th><th>地域</th><th>摘句</th><th>本轮用法</th></tr></thead>
  <tbody>{lit_rows}</tbody>
</table></div>

<h2 id="log">检索日志</h2>
<div class="scroll"><table>
  <thead><tr><th>#</th><th>动作</th><th>查询 / 目标</th><th>命中</th><th>结果</th><th>阻塞</th></tr></thead>
  <tbody>{log_rows}</tbody>
</table></div>

<footer>r16 · 内部研究材料 · 所有图像 media-copyright，未获再发布与肖像授权，请勿外发或用于生成式训练。</footer>
</div>
<script>
(function(){{
  var btns=document.querySelectorAll('#chipsV .chip'), cards=document.querySelectorAll('#cards .card');
  btns.forEach(function(b){{ b.addEventListener('click',function(){{
    var on=b.classList.contains('on');
    btns.forEach(function(x){{x.classList.remove('on')}});
    if(!on) b.classList.add('on');
    var v=on?null:b.dataset.v;
    cards.forEach(function(c){{ c.style.display=(!v||c.dataset.v===v)?'':'none'; }});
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
