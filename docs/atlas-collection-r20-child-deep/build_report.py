# -*- coding: utf-8 -*-
"""离线报告生成器：读同目录 CSV，产出 report/index.html（无外链、可离线打开）。

用法： python3 build_report.py
产物： report/index.html（图标引用 report/thumbs/*.jpg）
"""
import csv, html, os

OUT = os.path.dirname(os.path.abspath(__file__))
REP = os.path.join(OUT, 'report')
SO_SRC = {}


def rd(name):
    p = os.path.join(OUT, name)
    if not os.path.exists(p):
        return []
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f))


def esc(s):
    return html.escape(s or '')


CSS = """
:root{--ink:#1b1b1b;--sub:#5a5a5a;--line:#e2ddd4;--bg:#faf8f4;--acc:#8a3b2e;--gold:#b8862b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.7 "Noto Serif CJK SC","Songti SC",serif;}
.wrap{max-width:1180px;margin:0 auto;padding:28px 22px 60px}
header{border-bottom:3px double var(--line);padding-bottom:18px;margin-bottom:26px}
h1{font-size:26px;margin:0 0 6px;letter-spacing:.02em}
h1 small{font-size:13px;color:var(--sub);font-weight:400;letter-spacing:0}
h2{font-size:18px;margin:38px 0 10px;padding-left:10px;border-left:4px solid var(--acc)}
h3{font-size:15px;margin:22px 0 8px;color:var(--acc)}
.lede{color:var(--sub);margin:0}
.kpi{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 6px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:6px;padding:8px 14px;min-width:104px}
.kpi b{display:block;font-size:22px;color:var(--acc);line-height:1.2}
.kpi span{font-size:12px;color:var(--sub)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px;margin-top:12px}
figure{margin:0;background:#fff;border:1px solid var(--line);border-radius:8px;overflow:hidden}
figure img{width:100%;height:230px;object-fit:cover;display:block;background:#eee}
figcaption{padding:10px 12px 12px;font-size:13px;line-height:1.6}
figcaption .rid{color:var(--gold);font-weight:700;letter-spacing:.04em}
figcaption .g{float:right;border:1px solid var(--acc);color:var(--acc);border-radius:3px;
 padding:0 5px;font-size:11px}
figcaption p{margin:6px 0 0;color:var(--sub)}
table{width:100%;border-collapse:collapse;background:#fff;font-size:13px;margin-top:8px;
 table-layout:fixed}
td{word-break:break-word;overflow-wrap:anywhere}
th,td{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}
th{background:#f2ede4;font-weight:600;white-space:nowrap}
td.num{white-space:nowrap;color:var(--sub)}
blockquote{margin:8px 0;padding:8px 12px;background:#fff;border-left:3px solid var(--gold);
 font-size:13px;color:#333}
blockquote cite{display:block;font-size:12px;color:var(--sub);font-style:normal;margin-top:4px}
.muted{color:var(--sub);font-size:13px}
footer{margin-top:44px;border-top:1px solid var(--line);padding-top:14px;color:var(--sub);font-size:12px}
@media (max-width:520px){
 .wrap{padding:16px 13px 40px}
 h1{font-size:20px}
 figure img{height:158px}
 .kpi div{min-width:44%;padding:7px 10px}
 table{display:block;overflow-x:auto;font-size:12px}
 th,td{padding:5px 6px}
 blockquote{font-size:12px}
 img{max-width:100%}
}
"""


def main():
    os.makedirs(REP, exist_ok=True)
    ev = rd('evidence.csv')
    ob = rd('objects.csv')
    tp = rd('text-passages.csv')
    so = rd('sources.csv')
    lit = rd('literature.csv')
    de = rd('dedup.csv')
    me = rd('material-evidence.csv')
    for s in so:
        SO_SRC[s['sid']] = s['title'][:38]

    def delta_rows():
        rows = []
        with open(os.path.join(OUT, 'image-delta.csv'), encoding='utf-8') as f:
            for r in csv.reader(f):
                rows.append(r)
        return rows[1:]

    hats = [e for e in ev if e['branch'] == '童帽']
    quilts = [e for e in ev if e['branch'] == '背被']
    shoes = [e for e in ev if e['branch'] == '童鞋']
    netnew = [e for e in delta_rows() if e[2] == '净新']

    def card(e):
        return ('<figure><img src="thumbs/%s.jpg" alt="%s" loading="lazy">'
                '<figcaption><span class="rid">%s</span>'
                '<span class="g">%s</span>%s'
                '<p>%s</p></figcaption></figure>') % (
            e['record_id'], esc(e['item_title']), e['record_id'], e['evidence_grade'],
            esc(e['item_title']), esc(e['detail_review']))

    parts = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             '<title>r20 童帽·背被深挖 · 离线报告</title><style>%s</style></head><body>' % CSS,
             '<div class="wrap"><header>',
             '<h1>白族童帽与背被深挖（r20）<small> 大理白族服饰图鉴 · 器物层第 20 轮</small></h1>',
             '<p class="lede">r19 的童帽背被仅 8 条。本轮按「馆藏实物 / 非遗传承人与工坊 / 地方民族志」三路补证，'
             '只计净新；年龄、族属一律不推断，凡未著录者写「未注」。</p>',
             '<div class="kpi">',
             '<div><b>%d</b><span>净新影像</span></div>' % len(netnew),
             '<div><b>%d</b><span>童帽帧</span></div>' % len(hats),
             '<div><b>%d</b><span>背被帧</span></div>' % len(quilts),
             '<div><b>%d</b><span>童鞋帧</span></div>' % len(shoes),
             '<div><b>%d</b><span>器物台账</span></div>' % len(ob),
             '<div><b>%d</b><span>原文段落</span></div>' % len(tp),
             '<div><b>%d</b><span>来源族</span></div>' % len(so),
             '</div></header>']

    parts.append('<h2>一、童帽：同一顶帽子的年龄序列</h2>')
    parts.append('<p class="muted">萂村（大理市挖色镇）把童帽按年龄排成一列：鸡罩帽→百天帽→虎头帽→鸭子帽→'
                 '小牌坊帽→凤凰帽／大牌坊帽→凉帽三型。这不是类型学，而是本地人自己给出的顺序——'
                 '本轮把它当作器物分期的第一条地方性依据。</p>')
    parts.append('<div class="grid">')
    for e in hats:
        parts.append(card(e))
    parts.append('</div>')

    parts.append('<h2>二、背被与童鞋</h2>')
    parts.append('<p class="muted">背被（裹背／背扇）三段式：山字形帽头＋挑花菱格身部＋绣花背带。'
                 '中国美术馆藏「花鸟铜钱背扇」是本轮唯一带完整展签（族属／地区／技法／尺寸／年代／捐赠人）的白族器物。</p>')
    parts.append('<div class="grid">')
    for e in quilts + shoes:
        parts.append(card(e))
    parts.append('</div>')

    parts.append('<h2>三、原文摘句</h2>')
    for t in tp:
        parts.append('<blockquote>%s<cite>%s ｜ %s ｜ %s</cite></blockquote>' % (
            esc(t['quote']), t['tp_id'], esc(t['locator']),
            esc(SO_SRC.get(t['sid'], t['sid']))))

    parts.append('<h2>四、器物台账</h2><table><tr><th>器物</th><th>类</th><th>族属</th>'
                 '<th>收藏</th><th>馆藏号</th><th>尺寸</th><th>材质／技法</th><th>纹样</th></tr>')
    for o in ob:
        parts.append('<tr><td>%s<br><span class="muted">%s</span></td><td class="num">%s</td>'
                     '<td class="num">%s</td><td>%s</td><td>%s</td><td class="num">%s</td>'
                     '<td>%s<br><span class="muted">%s</span></td><td>%s</td></tr>' % (
                         esc(o['name']), o['obj_id'], esc(o['cls']), esc(o['eth']),
                         esc(o['holder']), esc(o['acc']), esc(o['size']),
                         esc(o['material']), esc(o['tech']), esc(o['motif'])))
    parts.append('</table>')

    parts.append('<h2>五、材料证据（逐件逐要素）</h2><table><tr><th>器物</th><th>要素</th>'
                 '<th>证据</th><th>形态</th><th>工艺</th><th>级</th></tr>')
    for m in me:
        parts.append('<tr><td class="num">%s</td><td>%s</td><td>%s</td><td class="num">%s</td>'
                     '<td class="num">%s</td><td class="num">%s</td></tr>' % (
                         m['obj_id'], esc(m['element']), esc(m['evidence_text']),
                         esc(m['unit_or_form']), esc(m['tech']), m['grade']))
    parts.append('</table>')

    parts.append('<h2>六、来源与文献</h2><table><tr><th>号</th><th>题名</th><th>发布方</th>'
                 '<th>日期</th><th>图（见／入）</th></tr>')
    for s in so:
        parts.append('<tr><td class="num">%s</td><td>%s</td><td>%s</td><td class="num">%s</td>'
                     '<td class="num">%s / %s</td></tr>' % (
                         s['sid'], esc(s['title']), esc(s['publisher']), s['published_at'],
                         s['images_seen'], s['images_admitted']))
    parts.append('</table>')
    for l in lit:
        parts.append('<h3>%s ｜ %s ｜ %s</h3><p class="muted">%s</p>' % (
            l['lit_id'], esc(l['locality']), esc(l['title']), esc(l['extract'])))

    parts.append('<h2>七、去重</h2><p class="muted">每条候选算 64 位 dHash，与基线比对：基线＝仓库内全部 '
                 '<code>docs/**/evidence.csv</code> 的 sha256／sha_dhash，另并入 r19 的 8 条 sha256 与 54 条 dHash 种子。'
                 '汉明距离 ≤4 判近似重复。本轮 17 帧全部净新（与 r19 全部 54 条 dHash 的最近距离为 18），'
                 '5 条候选因最小边 &lt;400px 剔除。</p><table><tr><th>候选</th><th>dHash</th>'
                 '<th>最近基线</th><th>距离</th><th>判定</th></tr>')
    for d in de[:40]:
        parts.append('<tr><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td>'
                     '<td class="num">%s</td><td>%s</td></tr>' % (
                         d['candidate'], d['sha_dhash'], d['nearest_prior_hash'],
                         d['ham_distance'], esc(d['verdict'])))
    parts.append('</table>')

    parts.append('<footer>离线自包含报告｜由 build_report.py 依据同目录 CSV 生成｜'
                 'strict Δ=0、publishable Δ=0，仅记 evidence_grade｜不推断年龄与族属</footer>')
    parts.append('</div></body></html>')

    with open(os.path.join(REP, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(''.join(parts))
    print('report/index.html written')


if __name__ == '__main__':
    main()
