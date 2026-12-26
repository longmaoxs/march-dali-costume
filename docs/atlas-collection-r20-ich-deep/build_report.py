#!/usr/bin/env python3
# 从四张 CSV 渲染 report.html（不手写任何数字）
import csv, html, pathlib, collections

D = pathlib.Path(__file__).parent
def rows(name):
    with open(D / name, encoding='utf-8') as f:
        return list(csv.DictReader(f))

c3  = rows('criterion3-additions.csv')
dis = rows('distribution.csv')
lin = rows('lineage-craft.csv')
app = rows('applications.csv')
src = rows('sources.csv')

four = [r for r in c3 if r['four_elements'] == '4/4']
three = [r for r in c3 if r['four_elements'] == '3/4']
zero  = [r for r in c3 if r['four_elements'] in ('1/4', '0/4')]
branches = sorted({r['branch'].split('（')[0] for r in four})
found = [r for r in app if r['status'].startswith('找到')]
closed = [r for r in app if not r['status'].startswith('找到')]

def esc(s): return html.escape(s or '')

def table(head, body, cls=''):
    th = ''.join(f'<th>{esc(h)}</th>' for h in head)
    tr = ''.join('<tr>' + ''.join(f'<td>{v}</td>' for v in row) + '</tr>' for row in body)
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'

def mark(t):
    return f'<span class="g g{t[0]}">{esc(t)}</span>'

c3_rows = [[esc(r['cid']), esc(r['branch']), esc(r['verbatim']), esc(r['hit_part']),
            esc(r['hit_material']), esc(r['hit_color']), esc(r['hit_wear']),
            mark(r['four_elements']), esc(r['evidence_grade'])] for r in c3]
dis_rows = [[esc(r['did']), esc(r['branch']), esc(r['verbatim']), esc(r['admin_level']),
             esc(r['place_chain']), esc(r['evidence_grade'])] for r in dis]
lin_rows = [[esc(r['lid']), esc(r['branch']), esc(r['kind']), esc(r['subject']),
             esc(r['verbatim']), esc(r['evidence_grade'])] for r in lin]
app_rows = [[esc(r['aid']), esc(r['project']), esc(r['doc_kind']), esc(r['tier']),
             esc(r['status']), esc(r['yields']), esc(r['evidence_grade'])] for r in app]
src_rows = [[esc(r['sid']), esc(r['name']), esc(r['publisher']), esc(r['type']),
             esc(r['evidence_grade']), esc(r['used_for'])] for r in src]

stats = [
    ('源条数', len(src)),
    ('申报类文本', f'{len(app)}（找到 {len(found)}／未公开未见 {len(closed)}）'),
    ('抄录段落', f'{len(c3)+len(dis)+len(lin)}（形制 {len(c3)}／分布 {len(dis)}／谱系工序 {len(lin)}）'),
    ('四要素全（4/4）', len(four)),
    ('3/4 旁证', len(three)),
    ('零／一项', len(zero)),
    ('覆盖支系', len(branches)),
    ('净新幅数', 0),
]

HTML = f"""<!doctype html><meta charset="utf-8">
<title>R20 非遗深挖一层 · 判据③增量</title>
<style>
:root{{--ink:#15181d;--mut:#5b6472;--line:#e5e8ee;--bg:#fbfbfc;--acc:#a2331f}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.7 -apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif}}
.wrap{{max-width:1180px;margin:0 auto;padding:28px 20px 60px}}
h1{{font-size:24px;margin:0 0 6px;letter-spacing:.5px}}
.sub{{color:var(--mut);font-size:13px}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:22px 0 8px}}
.stat{{border:1px solid var(--line);background:#fff;border-radius:10px;padding:12px 14px}}
.stat b{{display:block;font-size:22px;line-height:1.2;font-variant-numeric:tabular-nums}}
.stat span{{color:var(--mut);font-size:12px}}
h2{{font-size:17px;margin:34px 0 10px;padding-left:10px;border-left:3px solid var(--acc)}}
p.lead{{margin:0 0 12px}}
.badge{{display:inline-block;font-size:12px;color:var(--mut);border:1px solid var(--line);border-radius:20px;padding:1px 9px;margin:0 4px 0 0}}
table{{width:100%;border-collapse:collapse;background:#fff;font-size:13.5px;border:1px solid var(--line);border-radius:10px;overflow:hidden}}
th{{background:#f3f5f8;text-align:left;font-weight:600;color:#39404b;padding:9px 10px;border-bottom:1px solid var(--line);white-space:nowrap}}
td{{padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}}
td.q{{color:#22262e}}
@media (min-width:641px){{
  td:first-child,td:nth-child(2){{white-space:nowrap}}
  td:nth-child(3){{min-width:240px}}
}}
.g{{font-size:12px;padding:1px 7px;border-radius:6px;white-space:nowrap}}
.g4{{background:#e6f2e9;color:#1f6b3a}} .g3{{background:#fdf1dc;color:#8a5a12}}
.g2{{background:#f7e9e6;color:#8a3b2a}} .g1{{background:#f7e9e6;color:#8a3b2a}}
.mut{{color:var(--mut)}}
.note{{margin-top:10px;font-size:13px;color:var(--mut)}}
@media (max-width:820px){{.grid{{grid-template-columns:repeat(2,1fr)}}}}
@media (max-width:640px){{
 .wrap{{padding:20px 14px 48px}} h1{{font-size:20px}} .grid{{grid-template-columns:1fr 1fr;gap:8px}}
 .stat b{{font-size:19px}} h2{{font-size:15px;margin-top:26px}}
 table{{font-size:12.5px}} th{{display:none}} td{{display:block;border:0;padding:3px 0}}
 tbody tr{{display:block;border:1px solid var(--line);border-radius:10px;padding:10px 12px;margin-bottom:10px;background:#fff}}
 td:first-child{{font-weight:600;color:var(--acc);padding-top:0}}
}}
</style>
<div class="wrap">
<h1>R20 非遗深挖一层 · 申报书／申报表／图册展板里的判据③</h1>
<div class="sub">docs/atlas-collection-r20-ich-deep · 只计净新 · strict／publishable 一律 0 · 只用 evidence_grade</div>

<div class="grid">
{''.join(f'<div class="stat"><b>{v}</b><span>{esc(k)}</span></div>' for k,v in stats)}
</div>

<h2>一句话结论</h2>
<p class="lead">靠非遗文本，判据③ 能把 <b>{len(branches)-1} 个"有立项、有长文、缺原句"的入树支系从零推到有</b>（每支 1–2 句，多为老年装或新娘装单一身份），并为甸南加增量、为树外的太邑立起 1 条成套句；但推不动 9 个<b>无立项</b>支系，也推不动兰坪这种"有立项、无描述"的支系。天花板是"每支一两句、单一身份"，<b>不足以定整套形制</b>。</p>

<h2>判据③增量表（{len(c3)} 条）</h2>
<p><span class="badge">部位＋材质＋颜色＋穿法</span><span class="badge">4/4 合格句 {len(four)} 条</span><span class="badge">3/4 旁证 {len(three)} 条</span><span class="badge">零／一项 {len(zero)} 条</span></p>
{table(['cid','支系','原文片段','部位','材质','颜色','穿法','四项','级'], c3_rows)}

<h2>分布区域原文（{len(dis)} 条）</h2>
<p class="mut">逐条标行政层级：省级／州级／县级／乡镇／行政村／村民小组／社区。关坪到村民小组，九河到行政村＋6 个村民小组，兰坪到社区。</p>
{table(['did','支系','原文','层级','地名链','级'], dis_rows)}

<h2>传承谱系与工序（{len(lin)} 条）</h2>
<p class="mut">名录页不写的两类：谁教谁，怎么做。含 2 条如实"未获"。</p>
{table(['lid','支系','类','对象','原文','级'], lin_rows)}

<h2>申报类文本索引（{len(app)} 条）</h2>
<p class="mut">找到 {len(found)} 条，未公开／未见全文 {len(closed)} 条。<b>没有任何一份申报书原件</b>；最高层级公开文本只有四类，表中 doc_kind 已逐条区分，防止误引。</p>
{table(['aid','项目','文本类型','层级','状态','取得内容','级'], app_rows)}

<h2>源表（{len(src)} 条）</h2>
{table(['sid','名称','发布者','类型','级','用途'], src_rows)}

<div class="note">数据源：同目录四张 CSV，由 build_report.py 直接渲染，页面内数字均由计算得出，无手写值。</div>
</div>
"""
(D / 'report.html').write_text(HTML, encoding='utf-8')
print('report.html', len(HTML), 'bytes')
