# -*- coding: utf-8 -*-
"""离线报告生成：把本轮五表渲染成单文件 report.html（图片用相对路径 images/）。

运行：/usr/bin/python3 docs/atlas-collection-r20-textile-objects/build_report.py
输出：
  docs/atlas-collection-r20-textile-objects/report.html
  docs/atlas-collection-r20-textile-objects/report-summary.txt

说明：表格用 <td data-label> 标注列名，窄视口（≤720px）下整表转卡片竖排，
不再出现 390px 横向溢出；宽视口保持常规表格。
"""
import csv, html
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = 'atlas-collection-r20-textile-objects'

CSS = """
:root{--ink:#1b1b1b;--mut:#6b6b6b;--line:#dcd7ce;--bg:#fbf9f4;--accent:#2f5d62}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.7 -apple-system,"PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:32px 20px 64px}
h1{font-size:26px;margin:0 0 4px;letter-spacing:.5px}
h2{font-size:19px;margin:36px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:15px;margin:22px 0 8px;color:var(--accent)}
.sub{color:var(--mut);font-size:13px;margin-bottom:18px}
.tw{overflow-x:auto;max-width:100%}
table{width:100%;border-collapse:collapse;font-size:13px;background:#fff}
th,td{border:1px solid var(--line);padding:7px 8px;vertical-align:top;text-align:left}
th{background:#f1ece1;font-weight:600}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
figure{margin:0;background:#fff;border:1px solid var(--line)}
figure img{display:block;width:100%;height:auto}
a{overflow-wrap:anywhere;word-break:break-word}
figcaption{font-size:12px;color:var(--mut);padding:7px 9px}
.warn{background:#fff6e5;border:1px solid #e8cf9b;padding:10px 12px;font-size:13px;margin:14px 0}
.q{color:#333;background:#f7f5ef;border-left:3px solid #cfc6b3;padding:6px 10px;margin:0;font-size:13px}
code{font-family:ui-monospace,Menlo,monospace;font-size:12px}
@media (max-width:720px){
 .wrap{padding:20px 14px 48px}
 h1{font-size:22px}
 .grid{grid-template-columns:1fr}
 .tw{overflow:visible}
 .tw table,.tw tbody,.tw tr,.tw td{display:block;width:100%}
 .tw thead{display:none}
 .tw tr{border:1px solid var(--line);margin:0 0 12px;background:#fff}
 .tw td{border:0;border-bottom:1px dashed #e6e1d7;padding:6px 10px;font-size:13px}
 .tw td:last-child{border-bottom:0}
 .tw td:before{content:attr(data-label);display:block;font-size:11px;color:var(--mut);
  letter-spacing:.5px;margin-bottom:2px}
 .q{padding:4px 8px}
}
"""


def load(name):
    with (HERE / name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def esc(s):
    return html.escape(str(s if s is not None else ''))


def table(cols, rows):
    """cols: [(label, fn(row)->html)]"""
    out = ['<div class="tw"><table><thead><tr>']
    out.append(''.join(f'<th>{esc(c[0])}</th>' for c in cols))
    out.append('</tr></thead><tbody>')
    for r in rows:
        out.append('<tr>')
        for label, fn in cols:
            out.append(f'<td data-label="{esc(label)}">{fn(r)}</td>')
        out.append('</tr>')
    out.append('</tbody></table></div>')
    return ''.join(out)


def q(v):
    return f'<div class="q">{v}</div>'


def main():
    objs = load('objects.csv')
    evs = load('evidence.csv')
    me = load('material-evidence.csv')
    ps = load('process-steps.csv')
    lit = load('literature.csv')
    srcs = load('sources.csv')
    delta = load('image-delta.csv')

    colors = [r for r in me if r['color_name']]
    pats = [r for r in me if r['pattern_name']]
    others = [r for r in me if not r['color_name'] and not r['pattern_name']]

    out = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>大理白族服饰图鉴 · r20 实物与织物细节</title>',
           f'<style>{CSS}</style></head><body><div class="wrap">',
           '<h1>大理白族服饰图鉴 · r20 实物与织物细节</h1>',
           f'<div class="sub">docs/{RUN} · 离线报告 · 2026-12-26 · '
           f'实物藏品 {len(objs)} 条 · 工艺环节 {len(ps)} 条 · '
           f'材料/色名/纹样 {len(me)} 条 · 影像 {len(evs)} 幅</div>',
           '<div class="warn"><b>去重口径：</b>基线为 r19 的 28 254 幅（唯一 SHA 18 840、唯一 dHash 15 114），'
           f'本轮 {len(evs)} 幅逐幅比对：SHA 精确命中即判重，其余按 dHash64 汉明距离 ≤6 判近重复。'
           f'净新 <b>{sum(1 for e in evs if e["net_new"]=="yes")}</b> 幅。'
           'strict / publishable 按本轮要求一律 0，只用 evidence_grade。</div>']

    out.append('<h2>一、实物藏品</h2>')
    out.append(table(
        [('编号', lambda r: esc(r['object_id'])),
         ('机构／馆藏号', lambda r: esc(r['institution']) + '<br><code>' + esc(r['collection_no']) + '</code>'),
         ('名称', lambda r: esc(r['object_name'])),
         ('题注原文', lambda r: f'<span lang="sv">{esc(r["caption_original"])}</span>'),
         ('材质', lambda r: esc(r['material'])),
         ('尺寸', lambda r: esc(r['dimensions'])),
         ('部位', lambda r: esc(r['part'])),
         ('许可', lambda r: esc(r['license'])),
         ('级', lambda r: esc(r['evidence_grade']))],
        objs))

    out.append(f'<h2>二、影像（{len(evs)} 幅）</h2><div class="grid">')
    for e in evs:
        out.append(f"<figure><img src='../../evidence/cache/{RUN}/{esc(e['local_file'])}' alt=''>"
                   f"<figcaption><b>{esc(e['object_id'])}</b> {esc(e['caption_zh'])}<br>"
                   f"{esc(e['width'])}×{esc(e['height'])} · {esc(e['license'])} · "
                   f"dhash {esc(e['dhash64'])}</figcaption></figure>")
    out.append('</div>')

    out.append('<h3>影像增量（按主题）</h3>')
    out.append(table(
        [('主题', lambda r: esc(r['theme']) + '　' + esc(r['theme_name'])),
         ('判读', lambda r: esc(r['reviewed'])),
         ('入选', lambda r: esc(r['included'])),
         ('排除', lambda r: esc(r['excluded'])),
         ('A', lambda r: esc(r['grade_a'])),
         ('B', lambda r: esc(r['grade_b'])),
         ('C', lambda r: esc(r['grade_c'])),
         ('净新', lambda r: esc(r['net_new']))],
        delta))

    out.append(f'<h2>三、色名（{len(colors)} 条）</h2>')
    out.append(table(
        [('色名', lambda r: esc(r['color_name'])),
         ('色系', lambda r: esc(r['color_family'])),
         ('地点／实践', lambda r: esc(r['place']) + '／' + esc(r['practice'])),
         ('原文', lambda r: q(esc(r['quote_original']))),
         ('来源', lambda r: esc(r['source_id'])),
         ('级', lambda r: esc(r['evidence_grade']))],
        colors))

    out.append(f'<h2>四、纹样名（{len(pats)} 条）</h2>')
    out.append(table(
        [('纹样名', lambda r: esc(r['pattern_name'])),
         ('部位／实践', lambda r: esc(r['place']) + '／' + esc(r['practice'])),
         ('原文', lambda r: q(esc(r['quote_original']))),
         ('来源', lambda r: esc(r['source_id'])),
         ('级', lambda r: esc(r['evidence_grade']))],
        pats))

    out.append(f'<h2>五、材质与工艺（{len(others)} 条）</h2>')
    out.append(table(
        [('类', lambda r: esc(r['category'])),
         ('材质', lambda r: esc(r['material'])),
         ('工艺', lambda r: esc(r['technique'])),
         ('要点', lambda r: esc(r['claim'])),
         ('原文', lambda r: q(esc(r['quote_original']))),
         ('源', lambda r: esc(r['source_id']))],
        others))

    out.append(f'<h2>六、工艺环节（{len(ps)} 条）</h2>')
    for theme in dict.fromkeys(r['theme'] for r in ps):
        rows = [r for r in ps if r['theme'] == theme]
        out.append(f'<h3>{esc(theme)}　{esc(rows[0]["theme_name"])}</h3>')
        out.append(table(
            [('#', lambda r: esc(r['step_no'])),
             ('环节', lambda r: esc(r['step_name'])),
             ('做法', lambda r: esc(r['detail'])),
             ('原文', lambda r: q(esc(r['quote_original']))),
             ('工具', lambda r: esc(r['tool'])),
             ('影像索引', lambda r: esc(r['image_ref']) or '—')],
            rows))

    out.append('<h2>七、文献</h2>')
    out.append(table(
        [('编号', lambda r: esc(r['record_id'])),
         ('作者', lambda r: esc(r['author'])),
         ('题名', lambda r: esc(r['title'])),
         ('出处', lambda r: esc(r['publisher']) + ' ' + esc(r['year'])),
         ('原文', lambda r: q(esc(r['quote'])))],
        lit))

    out.append('<h2>八、来源清单</h2>')
    out.append(table(
        [('ID', lambda r: esc(r['source_id'])),
         ('机构', lambda r: esc(r['publisher'])),
         ('题名', lambda r: esc(r['title'])),
         ('发布', lambda r: esc(r['published_at'])),
         ('链接', lambda r: f'<a href="{esc(r["source_url"])}">{esc(r["source_url"])}</a>')],
        srcs))

    out.append('</div></body></html>')
    (HERE / 'report.html').write_text('\n'.join(out), encoding='utf-8')

    summary = [
        f'objects        {len(objs)}',
        f'  A 级         {sum(1 for o in objs if o["evidence_grade"]=="A")}',
        f'  B 级         {sum(1 for o in objs if o["evidence_grade"]=="B")}',
        f'material       {len(me)}  （色名 {len(colors)} / 纹样 {len(pats)} / 其他 {len(others)}）',
        f'process-steps  {len(ps)}',
        f'sources        {len(srcs)}',
        f'literature     {len(lit)}',
        f'evidence       {len(evs)}  （净新 {sum(1 for e in evs if e["net_new"]=="yes")} 幅）',
        'viewports      1280×1800 / 390×1500 已截图，见 verification.md',
    ]
    (HERE / 'report-summary.txt').write_text('\n'.join(summary) + '\n', encoding='utf-8')
    print('\n'.join(summary))


if __name__ == '__main__':
    main()
