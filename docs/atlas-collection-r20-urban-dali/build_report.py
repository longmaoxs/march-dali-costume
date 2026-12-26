# -*- coding: utf-8 -*-
"""Build report/index.html (responsive) + _v1280.html + _v390.html for viewport acceptance."""
import csv, os, shutil, sys

DOC = os.path.dirname(os.path.abspath(__file__))
# thumbs are produced by build/atlas-collection-r20-urban-dali/build_report.py
# (build/ is gitignored); this copy only renders from CSV + existing thumbs.
REP = os.path.join(DOC, 'report')
TH = os.path.join(REP, 'thumbs')
os.makedirs(TH, exist_ok=True)

def rows(name):
    with open(os.path.join(DOC, name), encoding='utf-8') as fh:
        return list(csv.DictReader(fh))

ev = rows('evidence.csv')
delta = {r['record_id']: r for r in rows('image-delta.csv')}
shops = rows('shops.csv')
lit = rows('literature.csv')
cov = rows('coverage.csv')
gap = rows('gap-fill-report.csv')
src = rows('sources.csv')

missing = [r['record_id'] for r in ev if not os.path.exists(os.path.join(TH, r['record_id'] + '.jpg'))]
if missing:
    print('WARN missing thumbs:', len(missing))

CAT = {'daily': ('日常', '#1f7a4d'), 'performance': ('表演／场合', '#8a4b13'), 'commercial': ('商业／供给', '#1c4f8a')}
cnt = {k: sum(1 for r in ev if r['category'] == k) for k in CAT}

def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def cards(cat):
    out = []
    for r in [x for x in ev if x['category'] == cat]:
        d = delta[r['record_id']]
        out.append(f'''
<figure class="card">
  <a href="{TH}/{r['record_id']}.jpg"><img loading="lazy" src="{TH}/{r['record_id']}.jpg" alt="{esc(r['caption'])[:60]}"></a>
  <figcaption>
    <span class="rid">{r['record_id']}</span> <span class="grade">evidence_grade {r['evidence_grade']}</span>
    <div class="loc">{esc(r['locality'])}</div>
    <div class="cell">{esc(r['occasion'])}</div>
    <div class="mt">{d['pixel_size']} · {int(d['bytes'])//1024} KB · dHash {r['sha_dhash']}</div>
    <p class="cap">{esc(r['caption']) or '<i>该页无逐图注</i>'}</p>
    <p class="lim">{esc(r['limits'])}</p>
    <p class="src">{esc(r['source_name'])} · {esc(r['published_at'])} · <a href="{esc(r['source_url'])}">原文</a></p>
  </figcaption>
</figure>''')
    return '\n'.join(out)

def table(headers, body, cls='t'):
    h = ''.join(f'<th>{esc(x)}</th>' for x in headers)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in row) + '</tr>' for row in body)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

shop_rows = [[esc(s['name']), esc(s['address']), esc(s['sells']), esc(s['makes']), esc(s['customer']),
              f'<a href="{esc(s["source_url"])}">来源</a> {esc(s["source_date"])}', esc(s['limits'])] for s in shops]
lit_rows = [[r['lit_id'], esc(r['title']), f'<a href="{esc(r["source_url"])}">{esc(r["media"])}</a> {esc(r["published"])}',
             '<span class="q">' + esc(r['quote']) + '</span>', esc(r['use_in_round'])] for r in lit]
cov_rows = [[c['cell_id'], esc(c['place']), esc(c['occasion_cell']), esc(c['category']), c['added'],
             esc(c['record_ids']), esc(c['evidence_grades']), esc(c['status'])] for c in cov]
gap_rows = [[g['gap_id'], g['cell_id'], esc(g['place']), esc(g['category']), g['images_added'],
             esc(g['status']), esc(g['reason_if_zero'])] for g in gap]
src_rows = [[s['family_id'], esc(s['name']), f'<a href="{esc(s["url"])}">链接</a>', esc(s['publisher']),
             esc(s['published']), s['admitted_count'], esc(s['capture_method'])] for s in src]

CSS = '''
:root{--ink:#1a1a1a;--mut:#6b6b6b;--line:#e3ded6;--bg:#faf8f4;--acc:#8a4b13}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1280px;margin:0 auto;padding:0 24px 80px}
header{padding:44px 0 18px;border-bottom:2px solid var(--ink)}
h1{font-size:27px;margin:0 0 8px;letter-spacing:-.3px}
.sub{color:var(--mut);font-size:13.5px}
h2{font-size:19px;margin:44px 0 6px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:15.5px;margin:26px 0 8px}
p.lead{color:#333;margin:8px 0 0}
.kpi{display:flex;flex-wrap:wrap;gap:10px;margin:22px 0 4px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 16px;min-width:120px}
.kpi b{display:block;font-size:23px;line-height:1.2}
.kpi span{font-size:11.5px;color:var(--mut);letter-spacing:.04em}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px;margin-top:14px}
.card{background:#fff;border:1px solid var(--line);border-radius:10px;margin:0;overflow:hidden}
.card img{width:100%;height:240px;object-fit:contain;display:block;background:#f4f1ea}
figcaption{padding:10px 12px 12px}
.rid{font-weight:700;font-size:12px}
.grade{font-size:11px;color:#fff;background:#8a8a8a;border-radius:4px;padding:1px 5px;margin-left:4px}
.loc{font-size:13px;margin-top:3px}
.cell{font-size:12px;color:var(--acc)}
.mt{font-size:11px;color:var(--mut);margin-top:3px}
.cap{font-size:12px;color:#444;margin:6px 0 0}
.lim{font-size:11.5px;color:#7a6a58;margin:5px 0 0;border-left:2px solid #e3ded6;padding-left:7px}
.src{font-size:11px;color:var(--mut);margin:6px 0 0}
.tw{overflow-x:auto;margin:10px 0 0}
table{border-collapse:collapse;width:100%;font-size:12.5px;background:#fff}
th,td{border:1px solid #e8e4dc;padding:6px 8px;text-align:left;vertical-align:top}
th{background:#f2eee7;font-weight:600;white-space:nowrap}
.q{color:#333}
.tag{display:inline-block;font-size:11px;padding:1px 7px;border-radius:99px;color:#fff;margin-right:6px}
.note{background:#fff;border:1px solid var(--line);border-left:3px solid var(--acc);border-radius:6px;padding:10px 14px;font-size:13px;color:#3a3229;margin:12px 0}
footer{margin-top:60px;border-top:1px solid var(--line);padding-top:14px;font-size:11.5px;color:var(--mut)}
/* 390 */
@media (max-width:520px){
  .wrap{padding:0 14px 60px}
  h1{font-size:21px}
  .kpi div{min-width:calc(50% - 5px);flex:1 1 calc(50% - 5px);padding:8px 10px}
  .grid{grid-template-columns:1fr;gap:14px}
  .card img{height:220px}
  table{font-size:11.5px}
  th,td{padding:5px 6px}
}
'''

def body(width_label):
    tags = ''.join(f'<span class="tag" style="background:{CAT[k][1]}">{CAT[k][0]} {cnt[k]}</span>' for k in ['daily', 'performance', 'commercial'])
    return f'''
<div class="wrap">
<header>
  <h1>R20 城市大理：白族服饰的日常、表演与商业</h1>
  <div class="sub">atlas-collection-r7 · 2026-12-26 · 视角 {esc(width_label)} · 只计净新 · strict/publishable 一律 0 · 仅用 evidence_grade</div>
  <p class="lead">前 19 轮集中在村镇与节庆，城市化这一轴几乎空白。本轮把镜头对准大理古城与下关城区：谁还在日常穿、店里在卖什么、舞台上与旅拍里被穿的是什么。这三件事分开记，才能判断哪些形制还在用、哪些已成表演。</p>
  <div class="kpi">
    <div><b>{len(ev)}</b><span>净新幅数</span></div>
    <div><b>{cnt['daily']}</b><span>daily 日常</span></div>
    <div><b>{cnt['performance']}</b><span>performance 表演/场合</span></div>
    <div><b>{cnt['commercial']}</b><span>commercial 商业/供给</span></div>
    <div><b>{len(shops)}</b><span>商铺/裁缝台账</span></div>
    <div><b>{len(lit)}</b><span>文字依据段落</span></div>
    <div><b>{len(src)}</b><span>来源家族</span></div>
  </div>
  <div class="note">读法：{tags} 三栏互不折算。演出服、旅拍装、店内陈列一律不算 daily；daily 只收“非节庆、非演出、非商业拍摄”的自然穿着。</div>
</header>

<h2>一 · 一句话结论</h2>
<p class="lead">城区里还在日常穿白族装的，画面几乎只剩<strong>早市与菜场的中老年女性</strong>；男装在日常层面已基本退场，只在舞台与节庆队伍里成套出现；而“白族服饰”在城市经济里的主要形态是<strong>租赁、旅拍、演出与改良时装</strong>——供给端活着，日常端在退。</p>

<h2>二 · 日常（daily，{cnt['daily']} 幅）</h2>
<p class="lead">两处菜场：古城南门绿玉菜场（中国网 2022）与一处城区早市（CGTN 2025）。共同点是：穿着者是卖菜与买菜的中老年女性，蓝布上衣＋深色围腰＋缠头帕／包头，构件完整，无舞台妆造。</p>
<div class="grid">{cards('daily')}</div>

<h2>三 · 表演与场合（performance，{cnt['performance']} 幅）</h2>
<p class="lead">学校（非遗课间操统一着装）、下关社区文明实践演出与非遗展台、满江社区火把节。这一栏的共同点是<strong>有人组织</strong>：服装由学校、社区、文艺队提供或指定，出现时间与场合绑定。</p>
<div class="grid">{cards('performance')}</div>

<h2>四 · 商业与供给端（commercial，{cnt['commercial']} 幅）</h2>
<p class="lead">右半是“被卖、被租、被演”的白族服饰：古城沉浸式宫宴的舞台装、租赁店衣架上的跨民族旅拍装、学府路民族服饰厂店的成衣与体验课。左半是供给端的作坊：周城芸作银绣坊的绣娘、婚服与影视道具——它同时解释了为什么城市店里卖的多是“改良款”。</p>
<div class="grid">{cards('commercial')}</div>

<h2>五 · 商铺与裁缝台账（{len(shops)} 条）</h2>
<p class="lead">供给端不只看图，也看谁在开店、做什么活、卖给谁。下表全部来自公开页面，地址与营业范围照抄原文；无商品明细的只记“零售”，不补。</p>
{table(['店/人', '地址', '卖什么', '做什么（工艺/服务）', '顾客是谁', '来源', '限度'], shop_rows)}

<h2>六 · 文字依据（{len(lit)} 段，逐段原文）</h2>
<p class="lead">这一轴的关键判断几乎都在文字里：官网页面对男装退场的直陈、论文对“沦为戏台服装”的判断、旅拍行业的量化口径、绣坊主对“整件卖不动、小件好卖”的自述。</p>
{table(['编号', '篇名', '来源', '原文摘句', '在本轮中的用处'], lit_rows)}

<h2>七 · 覆盖矩阵（{len(cov)} 格）</h2>
{table(['格', '地点', '场合格', '类', '本轮新增', '记录', 'grade', '状态'], cov_rows)}

<h2>八 · 仍为 0 的格（{len(gap)} 条）</h2>
{table(['缺口', '格', '地点', '类', '新增', '状态', '原因'], gap_rows)}

<h2>九 · 来源家族（{len(src)} 个）</h2>
{table(['family', '页面', '链接', '发布方', '日期', '入册', '取图方式'], src_rows)}

<footer>本页图片均由公开页面下载后本地留档，仅作研究比对；版权归原媒体与摄影者。不推送、不转载、不商用，未联系任何机构与个人。strict 与 publishable 计数一律为 0。</footer>
</div>'''

for name, label in [('index.html', '自适应'), ('report_v1280.html', '1280px'), ('report_v390.html', '390px')]:
    extra = ''
    if 'v1280' in name:
        extra = '<style>.wrap{max-width:1240px}</style>'
    if 'v390' in name:
        extra = '<style>html,body{max-width:100%;overflow-x:hidden}.tw{max-width:100%;overflow-x:auto}table{font-size:11px}</style>'
    html = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 城市大理 · 白族服饰的日常、表演与商业</title><style>{CSS}</style>{extra}</head>
<body>{body(label)}</body></html>'''
    open(os.path.join(REP, name), 'w', encoding='utf-8').write(html)
    print(name, len(html), 'bytes')
print('thumbs', len(os.listdir(TH)))
