# -*- coding: utf-8 -*-
"""Build report/index.html + report/thumbs from evidence/dedup/coverage/gap CSVs."""
import csv, html, os, sys
from collections import Counter, OrderedDict
from PIL import Image

DOC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(DOC, '..', '..'))
BUILD = os.path.join(ROOT, 'build/atlas-collection-r19-festival-season')
REP = os.path.join(DOC, 'report')
TH = os.path.join(REP, 'thumbs')
os.makedirs(TH, exist_ok=True)


def rd(name):
    return list(csv.DictReader(open(os.path.join(DOC, name), encoding='utf-8')))


ev = rd('evidence.csv')
dd = rd('dedup.csv')
cov = rd('coverage.csv')
gap = rd('gap-fill-report.csv')
src = rd('sources.csv')
lit = rd('literature.csv')
slog = rd('search-log.csv')

NODE_ORDER = ['N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'N7']
NODE_NAME = {'N1': '春节与年货街', 'N2': '栽秧会与开秧门', 'N3': '三月街', 'N4': '火把节',
             'N5': '绕三灵', 'N6': '石宝山歌会', 'N7': '中秋·重阳·冬至与年猪饭'}
NODE_PERIOD = {'N1': '农历十二月—正月', 'N2': '农历四月（栽秧季）', 'N3': '农历三月十五', 'N4': '农历六月二十五',
               'N5': '农历四月二十三—二十五', 'N6': '农历七月末', 'N7': '八月十五、九月初九、冬至'}

PREF = {'春节与年货街': 'N1', '栽秧会与开秧门': 'N2', '三月街': 'N3', '火把节': 'N4', '绕三灵': 'N5', '石宝山歌会': 'N6', '中秋·重阳·冬至与年猪饭': 'N7'}
def NODE_OF(cell):
    return PREF.get(cell.split('｜')[0], '')

for r in ev:
    src_path = os.path.join(ROOT, r['local_path'])
    im = Image.open(src_path).convert('RGB')
    im.thumbnail((520, 520))
    im.save(os.path.join(TH, r['record_id'] + '.jpg'), quality=82)

cnt = Counter(r['gap_occasion_cell'] for r in ev)
grade = Counter(r['evidence_grade'] for r in ev)
years = sorted({r['era'].split('（')[1].rstrip('）')[:4] for r in ev})

EX = Counter(d['exclude_reason'].split('（')[0] for d in dd if d['decision'] == 'exclude')

e = html.escape
out = []
out.append('''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>r19 农事与节令年历·七节点采集</title>
<style>
:root{--ink:#1b1b1f;--mut:#6b6b76;--line:#e2dfd8;--bg:#faf8f4;--acc:#8c2f2f;--chip:#f0ece2}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"PingFang SC","Hiragino Sans","Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 60px}
h1{font-size:26px;line-height:1.3;margin:0 0 6px}
.sub{color:var(--mut);font-size:13.5px;margin-bottom:18px}
.kpi{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin:18px 0 26px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.kpi b{display:block;font-size:21px;line-height:1.2}
.kpi span{color:var(--mut);font-size:12px}
h2{font-size:18px;margin:30px 0 4px;padding-bottom:6px;border-bottom:1px solid var(--line)}
.period{color:var(--mut);font-size:12.5px;margin:0 0 12px}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px;display:flex;gap:12px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.grid img{width:100%;height:180px;object-fit:cover;border-radius:8px;background:#eee}
.meta{font-size:12.5px;color:var(--mut);margin-top:6px}
.meta b{color:var(--ink)}
.tag{display:inline-block;background:var(--chip);color:#4a463c;border-radius:6px;padding:1px 6px;font-size:11.5px;margin-right:4px}
table{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden;font-size:13px}
th,td{padding:7px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:#f3efe6;font-weight:600;font-size:12.5px}
tr:last-child td{border-bottom:0}
.note{font-size:12.5px;color:var(--mut);margin:8px 0 0}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
.scroll table{min-width:560px}
@media (max-width:900px){.grid{grid-template-columns:repeat(2,1fr)}.kpi{grid-template-columns:repeat(3,1fr)}}
@media (max-width:560px){.grid{grid-template-columns:1fr}.kpi{grid-template-columns:repeat(2,1fr)}h1{font-size:21px}}
</style></head><body><div class="wrap">''')

out.append('<h1>农事与节令年历：白族“什么时候穿什么”七节点采集</h1>')
out.append('<div class="sub">r19-festival-season · 2026-12-25 · 按节令逐节收图，逐图记作者／媒体／拍摄日期／原图注／场地或村籍原文依据／授权 · 只计净新</div>')
out.append('<div class="kpi">')
for b, s in [(len(ev), '净新幅数'), (len(src), '来源族'), ('%d/%d' % (sum(1 for r in ev if r['evidence_grade'] == 'A'), len(ev)), 'A 级／总'),
             ('0', 'strict Δ'), ('0', 'publishable Δ'), ('%s—%s' % (years[0], years[-1]), '拍摄年份跨度')]:
    out.append('<div><b>%s</b><span>%s</span></div>' % (e(str(b)), e(s)))
out.append('</div>')

out.append('<h2>各节点得图</h2><div class="scroll"><table style="min-width:520px"><tr><th>节点</th><th>节期</th><th>幅数</th><th>A / B / C</th></tr>')
for n in NODE_ORDER:
    rs = [r for r in ev if NODE_OF(r['gap_occasion_cell']) == n]
    g = Counter(r['evidence_grade'] for r in rs)
    out.append('<tr><td>%s · %s</td><td>%s</td><td>%d</td><td>A%d / B%d / C%d</td></tr>' % (
        n, e(NODE_NAME[n]), e(NODE_PERIOD[n]), len(rs), g['A'], g['B'], g['C']))
out.append('</table></div>')

for n in NODE_ORDER:
    rs = [r for r in ev if NODE_OF(r['gap_occasion_cell']) == n]
    out.append('<h2>%s · %s（%d 幅）</h2><p class="period">节期：%s</p>' % (n, e(NODE_NAME[n]), len(rs), e(NODE_PERIOD[n])))
    out.append('<div class="grid">')
    for r in rs:
        out.append('''<div class="card"><div style="flex:1">
<img src="thumbs/%s.jpg" alt="%s" loading="lazy">
<div class="meta"><span class="tag">%s</span><span class="tag">%s</span><br><b>%s</b> · %s<br>%s<br>%s</div>
</div></div>''' % (r['record_id'], e(r['person_or_object'][:40]), e(r['evidence_grade']), e(r['era']),
                   e(r['item_no']), e(r['locality'][:40]), e(r['attribution'][:60]), e(r['caption'][:90])))
    out.append('</div>')

out.append('<h2>矩阵（乡镇×村×场合）</h2><div class="scroll"><table><tr><th>县市</th><th>村／场地</th><th>场合</th><th>本轮净新</th><th>等级</th></tr>')
for r in cov:
    out.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        e(r['town']), e(r['village']), e(r['occasion_cell']), e(r['added']), e(r['evidence_grades'])))
out.append('</table></div>')

out.append('<h2>仍为 0 的格（%d）</h2><div class="scroll"><table><tr><th>县市</th><th>村</th><th>格</th><th>原因</th></tr>' % len(gap))
for r in gap:
    out.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        e(r['town']), e(r['village']), e(r['occasion_cell']), e(r['reason_if_zero'])))
out.append('</table></div>')

out.append('<h2>来源族（%d）</h2><div class="scroll"><table><tr><th>ID</th><th>名称</th><th>发布者／媒体</th><th>发布</th><th>拍摄</th><th>入册</th></tr>' % len(src))
for r in src:
    out.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        e(r['family_id']), e(r['name']), e(r['publisher']), e(r['published']), e(r['shoot']), e(r['admitted_count'])))
out.append('</table></div>')

out.append('<h2>判重构成</h2><div class="scroll"><table><tr><th>类别</th><th>条数</th></tr>')
for k, v in EX.most_common():
    out.append('<tr><td>%s</td><td>%d</td></tr>' % (e(k), v))
out.append('</table></div><p class="note">候选 %d 条 → 入册 %d 幅；既有基线 18,832 SHA / 15,594 dHash / 9,508 URL。</p>' % (len(dd), len(ev)))

out.append('<h2>检索与抓取记录</h2><div class="scroll"><table><tr><th>#</th><th>动作</th><th>对象</th><th>结果</th><th>得图</th><th>说明</th></tr>')
for r in slog:
    out.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        e(r['seq']), e(r['action']), e(r['query_or_url'][:70]), e(r['result']), e(r['items_found']), e(r['notes'][:90])))
out.append('</table></div>')

out.append('<p class="note">全部图片均为媒体公开报道图，仅作内部研究留档：不推送、不转载、不商用；未获肖像与再发布授权，故 strict Δ 与 publishable Δ 一律为 0。生成于 2026-12-25。</p>')
out.append('</div></body></html>')

open(os.path.join(REP, 'index.html'), 'w', encoding='utf-8').write(''.join(out))
print('report ok', sum(os.path.getsize(os.path.join(TH, f)) for f in os.listdir(TH)) // 1024, 'KB thumbs', len(os.listdir(TH)))
