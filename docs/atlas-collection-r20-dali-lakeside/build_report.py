#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render report/index.html plus fixed-width 1280 / 390 variants from the CSVs."""
import csv, os

DOC = os.path.dirname(os.path.abspath(__file__))
REP = os.path.join(DOC, 'report')
TH = os.path.join(REP, 'thumbs')
os.makedirs(TH, exist_ok=True)


def rows(name):
    with open(os.path.join(DOC, name), encoding='utf-8') as fh:
        return list(csv.DictReader(fh))


ev = rows('evidence.csv')
delta = {r['record_id']: r for r in rows('image-delta.csv')}
lit = rows('literature.csv')
cov = rows('coverage.csv')
gap = rows('gap-fill-report.csv')
src = rows('sources.csv')
log = rows('search-log.csv')
ded = rows('dedup.csv')

CAT = {'daily': ('日常 daily', '#1f7a4d'), 'festival': ('节庆 festival', '#8a4b13'),
       'performance': ('表演 performance', '#7a1f4d'), 'staged_portrait': ('盛装出镜 staged', '#555')}
cnt = {k: sum(1 for r in ev if r['category'] == k) for k in CAT}


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def cards(cat):
    out = []
    for r in [x for x in ev if x['category'] == cat]:
        d = delta[r['record_id']]
        out.append(f'''
<figure class="card">
  <a href="thumbs/{r['record_id']}.jpg"><img loading="lazy" src="thumbs/{r['record_id']}.jpg" alt="{esc(r['caption'])[:60]}"></a>
  <figcaption>
    <span class="rid">{r['record_id']}</span> <span class="grade">grade {r['evidence_grade']}</span>
    <div class="loc">{esc(r['locality'])}</div>
    <div class="cell">{esc(r['occasion'])} · {esc(r['view'])}</div>
    <div class="mt">{d['pixel_size']} · {int(d['bytes'])//1024} KB · staged {r['staged']}</div>
    <p class="cap">着装构件：{esc(r['parts'])}</p>
    <p class="cap">头饰：{esc(r['headwear'])}</p>
    <p class="lim">{esc(r['limits'])}</p>
    <p class="src">{esc(r['attribution'])} · {esc(r['published_at'])} · <a href="{esc(r['source_url'])}">原文</a></p>
  </figcaption>
</figure>''')
    return '\n'.join(out)


def table(headers, body):
    h = ''.join(f'<th>{esc(x)}</th>' for x in headers)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in row) + '</tr>' for row in body)
    return f'<div class="tw"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


gap_rows = [[g['gap_id'], g['cell_id'], esc(g['place']), g['category'], g['prior_count'],
             g['images_added'], esc(g['status']), esc(g['reason_if_zero'])] for g in gap]
cov_rows = [[c['cell_id'], esc(c['place']), esc(c['cell']), c['category'], c['images_added'],
             c['filled'], esc(c['grades'])] for c in cov]
lit_rows = [[r['lit_id'], esc(r['source']), f'<a href="{esc(r["url"])}">链接</a>',
             '<span class="q">' + esc(r['quote_verbatim']) + '</span>',
             esc(r['use_in_this_round'])] for r in lit]
src_rows = [[s['family_id'], esc(s['publisher']), f'<a href="{esc(s["url"])}">{esc(s["title"])}</a>',
             esc(s['published_at']), s['admitted_images'], esc(s['fetch_method'])] for s in src]
log_rows = [[l['log_id'], esc(l['query_or_url']), esc(l['tool']), esc(l['result']), esc(l['action'])] for l in log]
dup_n = len(ded)
adm_n = sum(1 for d in ded if d['use'] == 'admitted')

CSS = '''
:root{--ink:#1a1a1a;--mut:#6b6b6b;--line:#e3ded6;--bg:#faf8f4;--acc:#8a4b13}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1280px;margin:0 auto;padding:0 24px 80px}
header{padding:44px 0 18px;border-bottom:2px solid var(--ink)}
h1{font-size:26px;margin:0 0 8px;letter-spacing:-.3px}
.sub{color:var(--mut);font-size:13.5px}
h2{font-size:19px;margin:44px 0 6px;padding-bottom:6px;border-bottom:1px solid var(--line)}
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


def body(label):
    tags = ''.join(f'<span class="tag" style="background:{CAT[k][1]}">{CAT[k][0]} {cnt[k]}</span>' for k in CAT)
    return f'''
<div class="wrap">
<header>
  <h1>R20 洱海西岸五村 · 日常、赶街、节庆与祭仪</h1>
  <div class="sub">atlas-collection-r7 / docs/atlas-collection-r20-dali-lakeside · 2026-12-26 · 视口 {esc(label)} · 只计净新 · strict/publishable 一律 0 · 仅用 evidence_grade</div>
  <p class="lead">v4 缺口表里大理市占 279 格，是全州最多的；而分数最高的几个村几乎都在洱海西岸。这一轮不铺新县，只把七个村逐格打：康廊、才村、桃源、龙龛（日常＋赶街），西城尾（节庆／表演），古生（节庆），城北（祭仪／供物）。凡落在日常的，必须是非节庆、非演出、非摆拍的自然穿着；节庆与表演单列，摆拍单独标 staged。</p>
  <div class="kpi">
    <div><b>{len(ev)}</b><span>净新幅数</span></div>
    <div><b>{cnt['daily']}</b><span>日常 daily</span></div>
    <div><b>{cnt['festival']}</b><span>节庆 festival</span></div>
    <div><b>{cnt['performance']}</b><span>表演 performance</span></div>
    <div><b>{cnt['staged_portrait']}</b><span>盛装出镜 staged</span></div>
    <div><b>{len(gap)}</b><span>逐格结论</span></div>
    <div><b>{dup_n}</b><span>候选判重</span></div>
  </div>
  <div class="note">读法：{tags} 四栏互不折算。演出队服、摆拍年照、文艺队服装一律不进 daily；同页风景、建筑、食物图不计。</div>
</header>

<h2>一 · 结论</h2>
<p class="lead">洱海西岸这七个村，<strong>日常还在，但只剩“头帕＋便装”这一层</strong>：康廊的铁匠铺与糕点坊、才村的菜市场、桃源的田间保洁、龙龛的客事，画面里的民族构件全部集中在头饰与围腰，上衣多已是现代外套、工装或成衣。男装在日常层面基本看不到——龙龛收葱那幅 5 个男人，一件民族构件也没有。节庆一侧倒是完整：古生古戏台的舞狮与扇舞、城北重阳的文艺队，都是成队、成建制地穿。<strong>祭仪／供物这一格仍然为 0</strong>：城北村的公开图文只有栽秧会插秧与重阳敬老，供桌与执事的近景在人民网、云南网、州政府、搜狐四条线上都没取到。</p>

<h2>二 · 日常 daily（{cnt['daily']} 幅）</h2>
<p class="lead">按“村内、非节庆、非演出”筛。康廊两幅在铺子里（打铁、卖糕点），才村一幅在村内菜市场，桃源一幅在田间保洁，龙龛两幅分别是客事吃席与田间收葱归家。</p>
<div class="grid">{cards('daily')}</div>

<h2>三 · 节庆 festival（{cnt['festival']} 幅）</h2>
<p class="lead">古生村古戏台前的舞狮属现场抓拍，非组织化舞台，故记 festival 而非 performance。</p>
<div class="grid">{cards('festival')}</div>

<h2>四 · 表演 performance（{cnt['performance']} 幅）</h2>
<p class="lead">两幅都是“有人组织、成队形、统一服装”：古生古戏台前的文艺队扇舞，城北村重阳敬老活动的城北文艺队。演出服与日常装形制不同，故单列，且不入日常。</p>
<div class="grid">{cards('performance')}</div>

<h2>五 · 盛装出镜 staged（{cnt['staged_portrait']} 幅）</h2>
<p class="lead">康廊民宿房东家女儿应摄影者之请盛装出镜。构图为摆拍，服装为盛装，按 staged 单列，不折入日常，也不当节庆现场。</p>
<div class="grid">{cards('staged_portrait')}</div>

<h2>六 · 逐格结论（{len(gap)} 格，详见 gap-fill-report.csv）</h2>
{table(['缺口', '格', '地点／格', '类', 'prior', '本轮', '状态', '原因'], gap_rows)}

<h2>七 · 覆盖矩阵（{len(cov)} 格）</h2>
{table(['格', '地点', '格名', '类', '本轮新增', 'filled', 'grade'], cov_rows)}

<h2>八 · 文字依据（{len(lit)} 段，逐段原文）</h2>
<p class="lead">图能读到构件，读不到因果。这一轮的文字依据用来锚定村籍、场合性质与器物清单，尤其是“祭仪／供物”这一格——缺的是图，不是文。</p>
{table(['编号', '来源', '链接', '原文摘句', '在本轮中的用处'], lit_rows)}

<h2>九 · 来源家族（{len(src)} 个）</h2>
{table(['family', '发布方', '页面', '日期', '入册', '取图方式'], src_rows)}

<h2>十 · 检索与抓取记录（{len(log)} 条）</h2>
{table(['编号', '查询／URL', '工具', '结果', '处置'], log_rows)}

<footer>本页图片均由公开页面直接下载后本地留档，仅作研究比对；版权归原媒体与摄影者。不推送、不转载、不商用，未联系任何机构与个人，未使用登录态或任何绕过手段。strict 与 publishable 计数一律为 0；基线 {len(ded)} 件候选、纳入 {adm_n} 件。</footer>
</div>'''


for name, label in [('index.html', '自适应'), ('report_v1280.html', '1280px'), ('report_v390.html', '390px')]:
    extra = ''
    if 'v1280' in name:
        extra = '<style>.wrap{max-width:1240px}</style>'
    if 'v390' in name:
        extra = ('<style>html{width:390px}body{width:390px;max-width:390px;overflow-x:hidden}'
                 '.wrap{width:390px;max-width:390px;padding:0 14px 60px}'
                 'img{max-width:100%}table{font-size:11px;table-layout:fixed;width:100%}'
                 'th,td{white-space:normal;word-break:break-word;overflow-wrap:anywhere}'
                 '.tw{max-width:100%;overflow-x:auto}</style>')
    html = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 洱海西岸五村 · 日常、赶街、节庆与祭仪</title><style>{CSS}</style>{extra}</head>
<body>{body(label)}</body></html>'''
    open(os.path.join(REP, name), 'w', encoding='utf-8').write(html)
    print(name, len(html), 'bytes')
print('thumbs', len(os.listdir(TH)))
