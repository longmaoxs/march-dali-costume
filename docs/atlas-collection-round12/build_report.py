#!/usr/bin/env python3
"""生成单文件离线嵌图报告：report.html（图片 base64 内嵌，无任何外链／外部资源）。
用法：python3 build_report.py
"""
import csv, base64, html, json, mimetypes
from pathlib import Path
from collections import Counter, OrderedDict

DOCS = Path(__file__).resolve().parent
ev = list(csv.DictReader(open(DOCS / 'evidence.csv', encoding='utf-8')))

ROUTE = {'F01': 'A', 'F02': 'A', 'F03': 'B', 'F04': 'B', 'F05': 'B', 'F06': 'B', 'F07': 'B',
         'F08': 'C', 'F09': 'C'}
ROUTE_TITLE = {
 'A': ('路线 A · 实名新人婚礼双方与回门', '净新 18 幅｜双方实名 10 幅，回门 0 幅'),
 'B': ('路线 B · 丧葬与祭仪', '净新 32 幅｜丧葬 7 幅（2001 年喜洲胶片 ＋ 州文旅局资料图），本主祭仪 25 幅'),
 'C': ('路线 C · 少年男／少女', '净新 4 幅｜全部由图注直证"儿童"，无外观年龄推断'),
}

def b64(p):
    b = Path(p).read_bytes()
    mt = mimetypes.guess_type(p)[0] or 'image/jpeg'
    return f'data:{mt};base64,{base64.b64encode(b).decode()}'

cards = OrderedDict((k, []) for k in 'ABC')
for r in ev:
    k = ROUTE[r['family_id']]
    cards[k].append(r)

def esc(s): return html.escape(s or '')

def card(r):
    data = b64(r['local_path'])
    return f"""
  <figure class="card">
    <img src="{data}" alt="{esc(r['person_or_object'])}／{esc(r['occasion'])}" loading="lazy">
    <figcaption>
      <div class="cap">{esc(r['caption'])}</div>
      <div class="meta"><b>{esc(r['person_or_object'])}</b> · {esc(r['occasion'])}</div>
      <div class="meta dim">{esc(r['locality'])} · {esc(r['published_at'])} · {esc(r['pixel_size'])}</div>
      <div class="meta dim">服饰：{esc(r['wear_state'])}</div>
      <div class="tag">{esc(r['family_id'])}／{esc(r['item_no'])}</div>
    </figcaption>
  </figure>"""

nA, nB, nC = len(cards['A']), len(cards['B']), len(cards['C'])
fam = Counter(r['family_id'] for r in ev)

sections = []
for k in 'ABC':
    t, sub = ROUTE_TITLE[k]
    sections.append(f"""
<section>
  <h2>{esc(t)}</h2>
  <p class="sub">{esc(sub)}</p>
  <div class="grid">{''.join(card(r) for r in cards[k])}</div>
</section>""")

HTML = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>atlas-collection round12 · 离线嵌图报告</title>
<style>
  :root {{ --ink:#1c1f24; --dim:#6b7280; --line:#e5e7eb; --bg:#fbfaf7; --accent:#8a2b1f; }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin:0; padding:0; background:var(--bg); color:var(--ink);
    font-family: -apple-system, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    overflow-x: hidden; }}
  body {{ line-height:1.6; -webkit-text-size-adjust:100%; }}
  .wrap {{ max-width: 1180px; margin:0 auto; padding: 28px 20px 56px; }}
  header h1 {{ font-size: clamp(20px, 4vw, 30px); margin:0 0 6px; letter-spacing:.5px; }}
  header p {{ color:var(--dim); margin:0 0 18px; font-size:14px; }}
  .kpis {{ display:grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap:10px; margin:18px 0 6px; }}
  .kpi {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:12px 14px; min-width:0; }}
  .kpi b {{ display:block; font-size:22px; color:var(--accent); line-height:1.25; }}
  .kpi span {{ display:block; font-size:12px; color:var(--dim); margin-top:2px; }}
  .note {{ background:#fff; border-left:3px solid var(--accent); padding:12px 16px; border-radius:0 8px 8px 0;
    font-size:13.5px; margin:18px 0 8px; }}
  section {{ margin-top:34px; }}
  h2 {{ font-size: clamp(17px, 3.2vw, 22px); margin:0 0 4px; }}
  .sub {{ color:var(--dim); font-size:13px; margin:0 0 14px; }}
  .grid {{ display:grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap:14px; }}
  .card {{ margin:0; background:#fff; border:1px solid var(--line); border-radius:10px; overflow:hidden;
    display:flex; flex-direction:column; min-width:0; }}
  .card img {{ width:100%; height:auto; display:block; background:#eee; }}
  .card figcaption {{ padding:9px 11px 12px; min-width:0; }}
  .cap {{ font-size:12px; color:#374151; margin-bottom:5px; word-break:break-word; }}
  .meta {{ font-size:12.5px; word-break:break-word; }}
  .meta.dim {{ color:var(--dim); }}
  .tag {{ display:inline-block; margin-top:7px; font-size:11px; color:#9a3412; background:#fdf2ee;
    border:1px solid #f3d9d1; border-radius:20px; padding:1px 9px; }}
  footer {{ margin-top:40px; padding-top:16px; border-top:1px solid var(--line); font-size:12px; color:var(--dim); }}
  #selfcheck {{ font-variant-numeric: tabular-nums; }}
  @media (max-width: 420px) {{
    .wrap {{ padding: 18px 14px 40px; }}
    .grid {{ grid-template-columns: 1fr; }}
    .kpi b {{ font-size:19px; }}
  }}
</style>
</head>
<body>
<div class="wrap">
<header>
  <h1>round12 · 高价值空白场合专攻</h1>
  <p>婚礼双方／丧葬祭仪／少年少女 —— 净新 54 幅，严格准入净增 0，可发布净增 0。本文件离线单文件，图片全部内嵌。</p>
  <div class="kpis">
    <div class="kpi"><b>54</b><span>净新原件（去重后）</span></div>
    <div class="kpi"><b>{nA}</b><span>路线 A 婚礼双方</span></div>
    <div class="kpi"><b>{nB}</b><span>路线 B 丧葬与祭仪</span></div>
    <div class="kpi"><b>{nC}</b><span>路线 C 少年少女</span></div>
    <div class="kpi"><b>0</b><span>严格准入净增</span></div>
    <div class="kpi"><b>0</b><span>可发布净增</span></div>
  </div>
  <div class="note"><b>净新 ≠ 可发布。</b>54 幅全部为"内部研究级"：媒体版权图、个人博客、政府网站资料图，
  无一具备书面授权或肖像同意。人物年龄、婚况、族属只在原文／图注直说时登记，绝不以外观推断。</div>
</header>
{''.join(sections)}
<footer>
  家族分布：{ ' · '.join(f'{k} {v}' for k, v in sorted(fam.items())) }<br>
  自检（本页加载后由内联脚本计算）：<span id="selfcheck">计算中…</span>
</footer>
</div>
<script>
(function () {{
  var d = document.documentElement;
  var overflow = Math.max(0, d.scrollWidth - d.clientWidth);
  var ext = 0;
  var nodes = document.querySelectorAll('[src],[href]');
  for (var i = 0; i < nodes.length; i++) {{
    var v = nodes[i].getAttribute('src') || nodes[i].getAttribute('href') || '';
    if (/^(http|https|\\/\\/)/i.test(v)) ext++;
  }}
  var imgs = document.images.length;
  document.getElementById('selfcheck').textContent =
    '视口 ' + d.clientWidth + 'px · 横向溢出 ' + overflow + 'px · 外链资源 ' + ext + ' 项 · 内嵌图 ' + imgs + ' 幅';
}})();
</script>
</body>
</html>
"""

out = DOCS / 'report.html'
out.write_text(HTML, encoding='utf-8')
print('written', out, out.stat().st_size // 1024, 'KB', 'images', len(ev))
