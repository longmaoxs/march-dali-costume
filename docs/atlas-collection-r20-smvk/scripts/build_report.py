#!/usr/bin/env python3
"""Stage 7: report.html - one self-contained page for the 1280/390 check."""
import csv
import html
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def esc(x):
    return html.escape(x or "")


def main():
    objs = list(csv.DictReader(open(os.path.join(ROOT, "objects.csv"), encoding="utf-8")))
    inst = list(csv.DictReader(open(os.path.join(ROOT, "institutions.csv"), encoding="utf-8")))
    block = list(csv.DictReader(open(os.path.join(ROOT, "blocked.csv"), encoding="utf-8")))

    net = sum(1 for o in objs if o["net_new"] == "yes")
    withno = sum(1 for o in objs if o["collection_no"])
    lic = {}
    for o in objs:
        lic[o["license"]] = lic.get(o["license"], 0) + 1
    grades = {}
    for o in objs:
        grades[o["evidence_grade"]] = grades.get(o["evidence_grade"], 0) + 1

    cards = []
    for o in objs:
        img = f'images/{o["collection_no"].replace("/", "_")}.jpg'
        img_html = (f'<img src="{esc(img)}" alt="{esc(o["collection_no"])}">'
                    if os.path.exists(os.path.join(ROOT, img)) else
                    '<div class="noimg">无影像</div>')
        cards.append(f"""
      <article class="card">
        <div class="thumb">{img_html}</div>
        <div class="meta">
          <div class="id">{esc(o['object_id'])} · {esc(o['collection_no'])}</div>
          <h3>{esc(o['object_name_zh'])}</h3>
          <p class="orig">{esc(o['caption_original'])[:420]}</p>
          <p class="zh">{esc(o['caption_zh'])[:520]}</p>
          <dl>
            <dt>类型</dt><dd>{esc(o['object_type'])}</dd>
            <dt>族属</dt><dd>{esc(o['ethnic_group']) or '未注'}</dd>
            <dt>白族关系</dt><dd>{esc(o['bai_relation'])}</dd>
            <dt>地区</dt><dd>{esc(o['region'])}</dd>
            <dt>材质</dt><dd>{esc(o['material'])}</dd>
            <dt>尺寸</dt><dd>{esc(o['dimensions']) or '未标'}</dd>
            <dt>采集</dt><dd>{esc(o['field_year']) or '未标'} · {esc(o['collector'])[:90]}</dd>
            <dt>许可</dt><dd>{esc(o['license'])}</dd>
            <dt>评级</dt><dd>{esc(o['evidence_grade'])} · 净新 {esc(o['net_new'])}</dd>
          </dl>
          <p class="links"><a href="{esc(o['page_url'])}">馆方页面</a>
             <a href="{esc(o['kms_uri'])}">K-samsök</a></p>
        </div>
      </article>""")

    irows = "".join(
        f"<tr><td data-l=\"编号\">{esc(i['institution_id'])}</td>"
        f"<td data-l=\"机构\">{esc(i['name_zh'])}</td>"
        f"<td class=g data-l=\"给馆藏号\">{esc(i['collection_no'])}</td>"
        f"<td class=g data-l=\"给许可\">{esc(i['license'])}</td>"
        f"<td class=g data-l=\"收录\">{esc(i['objects'])}</td>"
        f"<td data-l=\"状态\"><span class=s-{esc(i['status'].split('-')[0])}>"
        f"{esc(i['status'])}</span> <span class=code>{esc(i['code'])}</span></td></tr>"
        for i in inst)
    brows = "".join(
        f"<tr><td data-l=\"机构\">{esc(b['institution'])}</td>"
        f"<td class=code data-l=\"状态码\">{esc(b['code'])}</td>"
        f"<td data-l=\"原因\">{esc(b['reason'])}</td></tr>" for b in block)

    doc = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>R20 · SMVK 馆藏号可得性核查</title>
<style>
:root{{--ink:#1b1b1b;--mut:#6a6a6a;--line:#e2ddd4;--bg:#faf8f4;--acc:#8a5a2b}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);
 font:16px/1.65 -apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif}}
.wrap{{max-width:1120px;margin:0 auto;padding:28px 20px 64px}}
h1{{font-size:clamp(22px,4.6vw,34px);margin:0 0 6px;letter-spacing:-.01em}}
.lead{{color:var(--mut);margin:0 0 26px}}
.kpi{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin:0 0 30px}}
.kpi div{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px}}
.kpi b{{display:block;font-size:24px;line-height:1.2}}
.kpi span{{color:var(--mut);font-size:13px}}
h2{{font-size:18px;margin:34px 0 12px;padding-top:14px;border-top:1px solid var(--line)}}
table{{width:100%;border-collapse:collapse;font-size:14px;background:#fff;
 border:1px solid var(--line);border-radius:10px;overflow:hidden}}
th,td{{padding:8px 10px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}}
th{{background:#f3efe8;font-weight:600;font-size:13px;white-space:nowrap}}
td.g,td.code{{white-space:nowrap}}
.s-open{{color:#1f6b3a}}.s-blocked{{color:#9c2b23}}.s-open-but{{color:#8a5a2b}}
.code{{color:var(--mut);font-variant-numeric:tabular-nums}}
.scroll{{overflow-x:auto;-webkit-overflow-scrolling:touch}}
.cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px}}
.card{{display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);
 border-radius:12px;overflow:hidden}}
.thumb{{background:#f0ece4;aspect-ratio:4/3;display:flex;align-items:center;justify-content:center}}
.thumb img{{max-width:100%;max-height:100%;object-fit:contain}}
.noimg{{color:var(--mut);font-size:13px}}
.meta{{padding:12px 14px 14px}}
.id{{font-size:12px;color:var(--acc);letter-spacing:.04em}}
h3{{font-size:16px;margin:2px 0 8px}}
.orig{{font-size:12px;color:var(--mut);margin:0 0 6px;max-height:5.2em;overflow:hidden}}
.zh{{font-size:13.5px;margin:0 0 10px}}
dl{{display:grid;grid-template-columns:76px 1fr;gap:2px 8px;font-size:12.5px;margin:0}}
dt{{color:var(--mut)}}dd{{margin:0}}
.links{{margin:10px 0 0;font-size:12.5px}}
.links a{{color:var(--acc);margin-right:12px}}
.note{{font-size:13px;color:var(--mut);margin-top:8px}}
@media (max-width:600px){{
 table{{border:0;background:transparent}}
 thead{{display:none}}
 tbody tr{{display:block;background:#fff;border:1px solid var(--line);
  border-radius:10px;margin:0 0 10px;padding:6px 12px}}
 tbody td{{display:block;border:0;padding:6px 0}}
 tbody td:before{{content:attr(data-l);display:block;font-size:11.5px;color:var(--mut);
  letter-spacing:.04em;margin-bottom:1px}}
}}
@media (max-width:430px){{
 .wrap{{padding:18px 14px 48px}}
 .cards{{grid-template-columns:1fr}}
 kpi,.kpi{{grid-template-columns:1fr 1fr}}
 table{{font-size:12.5px}}
 th,td{{padding:6px 8px}}
 dl{{grid-template-columns:66px 1fr}}
}}
</style></head><body><div class="wrap">
<h1>馆藏号可得性核查 · R20</h1>
<p class="lead">以 SMVK（瑞典世界文化博物馆群）公开藏品库为主线的系统检索。所有馆藏号、题注、许可均取自机构自身的公开记录页；未标注 CC/PD 的一律记 unknown。</p>

<div class="kpi">
  <div><b>{len(objs)}</b><span>记录件数</span></div>
  <div><b>{net}</b><span>净新（不计前路）</span></div>
  <div><b>{withno}/{len(objs)}</b><span>有馆藏号</span></div>
  <div><b>{grades.get('A',0)}</b><span>evidence_grade A</span></div>
  <div><b>{lic.get('unknown',0)}</b><span>许可 unknown</span></div>
</div>

<h2>逐馆结论</h2>
<div class="scroll"><table>
<thead><tr><th>馆</th><th>名称</th><th>给馆藏号</th><th>给许可</th><th>收录</th><th>状态 / 码</th></tr></thead>
<tbody>{irows}</tbody></table></div>
<p class="note">状态 open = 可开且给馆藏号；open-but-no-inventory-number = 可开但记录页不公开馆藏号；blocked = 未能取得内容（详见 blocked.csv）。</p>

<h2>藏品</h2>
<div class="cards">{''.join(cards)}</div>

<h2>阻断清单</h2>
<div class="scroll"><table>
<thead><tr><th>机构</th><th>状态码</th><th>原因</th></tr></thead>
<tbody>{brows}</tbody></table></div>
</div></body></html>"""
    out = os.path.join(ROOT, "report.html")
    open(out, "w", encoding="utf-8").write(doc)
    print("wrote", out, len(doc), "bytes")


if __name__ == "__main__":
    main()
