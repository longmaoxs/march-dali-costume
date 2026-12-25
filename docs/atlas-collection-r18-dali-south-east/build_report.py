#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Single-file offline report for r18-dali-south-east (no external assets)."""
import base64, csv, html, io, os
from collections import Counter, defaultdict
from PIL import Image

import r18_data

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "report", "atlas-collection-r18-dali-south-east.html")


def thumb(path, width=520):
    im = Image.open(os.path.join(HERE, path))
    im = im.convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=72)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def rows(name):
    return list(csv.DictReader(open(os.path.join(HERE, name), encoding="utf-8")))


def main():
    ev = rows("evidence.csv")
    cov = rows("coverage.csv")
    src = rows("sources.csv")
    ded = rows("dedup.csv")
    lit = rows("literature.csv")
    grades = Counter(r["evidence_grade"] for r in ev)
    by_town = Counter(r["locality"].split("（")[0] for r in ev)

    cards = []
    for r in ev:
        img = thumb(r["local_path"])
        cards.append(f"""
    <article class="card">
      <img src="{img}" alt="{html.escape(r['locality'])} {html.escape(r['occasion'])}">
      <div class="meta">
        <div class="head"><span class="rid">{r['record_id']}</span>
          <span class="grade g{r['evidence_grade']}">{r['evidence_grade']}</span></div>
        <p class="loc"><strong>{html.escape(r['locality'])}</strong>·{html.escape(r['occasion'])}</p>
        <p class="cap">{html.escape(r['caption']) if r['caption'] != '无' else '<em>原图注：无逐图说明</em>'}</p>
        <p class="part">{html.escape(r['parts'])}</p>
        <p class="foot">{html.escape(r['era'])}｜{html.escape(r['pixel_size'])}｜{html.escape(r['attribution'])}｜{html.escape(r['view'])}｜{html.escape(r['wear_state'])}</p>
        <p class="limit">限制：{html.escape(r['limits'])}</p>
      </div>
    </article>""")

    cov_rows = "".join(
        f"<tr><td>{html.escape(c['venue'])}</td><td>{c['prior_rows']}</td><td>{c['jiezhu']}</td>"
        f"<td>{c['benzhu']}</td><td>{c['torch']}</td><td>{c['chunjiao']}</td><td>{c['kaihai']}</td>"
        f"<td>{c['market']}</td><td>{c['fishing']}</td><td>{c['costume_study']}</td>"
        f"<td>{c['total_new']}</td><td>{html.escape(c['note'])}</td></tr>" for c in cov)
    occ = [("jiezhu", "接本主"), ("benzhu", "本主节"), ("torch", "火把节"),
           ("chunjiao", "春醮会"), ("kaihai", "开海节"), ("market", "赶街"),
           ("fishing", "渔事"), ("costume_study", "服饰传习")]
    cov_cards = "".join(
        f"<div class='vc'><div class='vch'><b>{html.escape(c['venue'])}</b>"
        f"<span class='n{' zero' if c['total_new'] in ('0', '') else ''}'>{c['total_new']}</span></div>"
        + ("<p class='chips'>" + "".join(
            f"<span class='chip'>{lbl} {c[k]}</span>" for k, lbl in occ if c[k] not in ("0", "")) + "</p>"
           if any(c[k] not in ("0", "") for k, _ in occ) else "<p class='chips none'>本轮未增</p>")
        + (f"<p class='vcnote'>{html.escape(c['note'])}</p>" if c["note"] else "")
        + "</div>" for c in cov)

    src_rows = "".join(
        f"<tr><td>{s['family_id']}</td><td>{html.escape(s['name'])}</td><td>{html.escape(s['publisher'])}</td>"
        f"<td>{s['published']}</td><td>{s['admitted_count']}</td><td>{html.escape(s['status_note'])}</td></tr>"
        for s in src)
    lit_rows = "".join(
        f"<tr><td>{l['lit_id']}</td><td>{html.escape(l['title'])}</td><td>{html.escape(l['locality'])}</td>"
        f"<td class='q'>{html.escape(l['claim_verbatim'])}</td></tr>" for l in lit)
    rej = Counter(d["decision"] for d in ded)

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>大理南东片与渔村 · 图证采集 R18</title>
<style>
  :root {{ --ink:#1d1d1f; --mut:#6b6b70; --line:#dcdcdf; --bg:#faf9f7; --accent:#8c2f24; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
    font:16px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif; }}
  .wrap {{ max-width:1180px; margin:0 auto; padding:28px 20px 80px; }}
  h1 {{ font-size:26px; line-height:1.35; margin:0 0 6px; letter-spacing:.5px; }}
  h2 {{ font-size:19px; margin:38px 0 12px; padding-bottom:6px; border-bottom:1px solid var(--line); }}
  .lede {{ color:var(--mut); margin:0 0 18px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(132px,1fr)); gap:10px; margin:18px 0 6px; }}
  .kpi {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:12px 14px; }}
  .kpi b {{ display:block; font-size:22px; line-height:1.2; }}
  .kpi span {{ color:var(--mut); font-size:12.5px; }}
  table {{ width:100%; border-collapse:collapse; background:#fff; font-size:13.5px; }}
  th,td {{ border:1px solid var(--line); padding:6px 8px; text-align:left; vertical-align:top; }}
  th {{ background:#f2f0ec; font-weight:600; white-space:nowrap; }}
  td.q {{ color:#3d3d42; }}
  .scroll {{ overflow-x:auto; -webkit-overflow-scrolling:touch; }}
  .cards {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(320px,1fr)); gap:16px; }}
  .card {{ background:#fff; border:1px solid var(--line); border-radius:12px; overflow:hidden; display:flex; flex-direction:column; }}
  .card img {{ width:100%; height:auto; display:block; background:#eee; }}
  .meta {{ padding:10px 12px 12px; }}
  .head {{ display:flex; justify-content:space-between; align-items:center; margin-bottom:4px; }}
  .rid {{ font:600 12px/1 ui-monospace,Menlo,monospace; color:var(--mut); }}
  .grade {{ font-weight:700; font-size:12px; width:20px; height:20px; line-height:20px; text-align:center; border-radius:4px; color:#fff; }}
  .gA {{ background:#2f6b46; }} .gB {{ background:#9a6a1e; }} .gC {{ background:#7a7a80; }}
  .loc {{ margin:0 0 4px; font-size:14.5px; }}
  .cap {{ margin:0 0 6px; font-size:13px; color:#333; }}
  .part {{ margin:0 0 8px; font-size:13px; }}
  .foot {{ margin:0 0 4px; font-size:11.5px; color:var(--mut); }}
  .limit {{ margin:0; font-size:11.5px; color:var(--accent); }}
  ul {{ padding-left:20px; }} li {{ margin:4px 0; }}
  code {{ background:#efedea; padding:1px 5px; border-radius:4px; font-size:13px; }}
  .note {{ background:#fff; border:1px solid var(--line); border-left:3px solid var(--accent); padding:12px 14px; font-size:13.5px; }}
  .cov-cards {{ display:none; }}
  .vc {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:10px 12px; }}
  .vch {{ display:flex; justify-content:space-between; align-items:baseline; gap:10px; }}
  .vch .n {{ font-weight:700; font-size:18px; color:var(--accent); }}
  .vch .n.zero {{ color:#a9a9ae; }}
  .chips {{ margin:6px 0 0; display:flex; flex-wrap:wrap; gap:6px; }}
  .chip {{ background:#f1efe9; border-radius:999px; padding:2px 9px; font-size:12.5px; }}
  .chips.none {{ color:#a9a9ae; font-size:12.5px; margin:4px 0 0; }}
  .vcnote {{ margin:6px 0 0; font-size:12px; color:var(--mut); }}
  @media (max-width:430px) {{
    .cov-table {{ display:none; }}
    .cov-cards {{ display:grid; gap:10px; }}
    .wrap {{ padding:18px 14px 60px; }}
    h1 {{ font-size:20px; }} h2 {{ font-size:17px; }}
    .cards {{ grid-template-columns:1fr; }}
    body {{ font-size:15px; }}
  }}
</style></head>
<body><div class="wrap">
<h1>大理市南部与东部 · 图证采集 R18</h1>
<p class="lede">下关街道与城郊、凤仪、海东、挖色、上关、双廊；场合覆盖本主节与接本主、开海节与渔事、赶街、火把节、春醮会、服饰传习。只计净新，strict / publishable 恒为 0，强弱只用 evidence_grade。</p>

<div class="kpis">
  <div class="kpi"><b>{len(ev)}</b><span>净新幅数</span></div>
  <div class="kpi"><b>{grades.get('A',0)} / {grades.get('B',0)} / {grades.get('C',0)}</b><span>A / B / C</span></div>
  <div class="kpi"><b>0 / 0</b><span>strict / publishable</span></div>
  <div class="kpi"><b>{len([c for c in cov if c['total_new'] not in ('0','')])}</b><span>有新增的落点</span></div>
  <div class="kpi"><b>{len([c for c in cov if c['total_new']=='0'])}</b><span>仍为 0 的落点</span></div>
</div>

<h2>1 · 覆盖矩阵（村 × 场合）</h2>
<div class="cov-cards">{cov_cards}</div>
<div class="scroll cov-table"><table>
<tr><th>落点</th><th>旧账行数*</th><th>接本主</th><th>本主节</th><th>火把节</th><th>春醮会</th><th>开海节</th><th>赶街</th><th>渔事</th><th>服饰传习/标本</th><th>合计新增</th><th>备注</th></tr>
{cov_rows}
</table></div>
<p class="lede" style="font-size:12.5px;margin-top:8px">* 旧账行数为跨仓 locality/venue 列含村名的行数，是粗基线，不等于去重后的幅数，仅用于判断“此前近乎空白”。</p>

<h2>2 · 逐图著录</h2>
<div class="cards">{''.join(cards)}
</div>

<h2>3 · 来源族与入册数</h2>
<div class="scroll"><table>
<tr><th>族</th><th>来源</th><th>发布方</th><th>发布日</th><th>入册</th><th>状态</th></tr>
{src_rows}
</table></div>

<h2>4 · 文本依据（不计入幅数）</h2>
<div class="scroll"><table>
<tr><th>ID</th><th>标题</th><th>落点</th><th>原文摘句</th></tr>
{lit_rows}
</table></div>

<h2>5 · 落选与判重口径</h2>
<ul>
  <li>候选 {len(ded)} 幅，入册 {len(ev)} 幅；旧账同图（SHA-256 全等）{rej.get('reject_prior',0)} 幅，同族重复或服饰不可判读 {rej.get('reject_redundant',0)} 幅，全族未取 {rej.get('reject_family',0)} 幅。</li>
  <li>判重顺序：SHA-256 全等 → dHash64 汉明距离 ≤4 判旧账近图 → 组内同图（≤2）。基线为 17,544 个 SHA 与 14,377 个 dHash，取自 atlas-index-v2b、r13-dali-ba、r14、r16、r17、r18 及本仓 CSV。</li>
  <li>村籍：只用原文可引句；图注不点村而只能按段落位置判读的，`village_status` 记 <code>paragraph_pos</code>，并在 review.csv 写明依据。</li>
  <li>授权：全部为媒体公开页引用，未取得再发布授权，故 strict 与 publishable 逐行写 0。</li>
</ul>

<h2>6 · 方法与复现</h2>
<ul>
  <li><code>build_baseline.py</code> → baseline.csv / baseline.json；<code>collect.py</code> 直取页面图；<code>harvest_proxy.py</code> 取检索层代理副本；<code>dedupe.py</code> 判重；<code>build_tables.py</code> 出 8 张表；<code>build_text_tables.py</code> 出文献与检索日志；本脚本出离线报告。</li>
  <li>技术字段（SHA、dHash、像素、字节、媒体 URL、发布时间）一律从 <code>build/candidates/*.csv</code> 回读，不手工录入。</li>
  <li>全部为公开页访问，未登录、未绕墙、未联系机构、未推送。</li>
</ul>
</div></body></html>"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(doc)
    print(OUT, f"{os.path.getsize(OUT)/1e6:.2f} MB")


if __name__ == "__main__":
    main()
