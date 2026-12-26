# -*- coding: utf-8 -*-
"""Build report/index.html + report/thumbs from this folder's CSVs."""
import csv, html, os
from collections import Counter
from PIL import Image

DOC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(DOC, '..', '..'))
REP = os.path.join(DOC, 'report')
TH = os.path.join(REP, 'thumbs')
os.makedirs(TH, exist_ok=True)


def rd(n):
    with open(os.path.join(DOC, n), encoding='utf-8') as f:
        return list(csv.DictReader(f))


ev = rd('evidence.csv')
dd = rd('dedup.csv')
cov = rd('coverage.csv')
gap = rd('gap-fill-report.csv')
src = rd('sources.csv')
lit = rd('literature.csv')
slog = rd('search-log.csv')

for r in ev:
    im = Image.open(os.path.join(ROOT, r['local_path'])).convert('RGB')
    im.thumbnail((640, 640))
    im.save(os.path.join(TH, r['record_id'] + '.jpg'), quality=84)

grade = Counter(r['evidence_grade'] for r in ev)
ex = Counter(d['exclude_reason'].split('（')[0] for d in dd if d['decision'] == 'exclude')
e = html.escape

CSS = """
:root{--ink:#1b1b1f;--mut:#6b6b76;--line:#e2dfd8;--bg:#faf8f4;--acc:#8c2f2f;--chip:#efe9dd}
*{box-sizing:border-box}
body{margin:0;overflow-x:hidden;background:var(--bg);color:var(--ink);font:15px/1.68 -apple-system,"PingFang SC","Hiragino Sans","Microsoft YaHei",sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:26px 18px 70px}
h1{font-size:25px;line-height:1.3;margin:0 0 6px}
.sub{color:var(--mut);font-size:13.5px;margin-bottom:20px}
h2{font-size:19px;margin:34px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:15.5px;margin:20px 0 8px}
p{margin:8px 0}
.kpi{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 4px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 14px;min-width:120px}
.kpi b{display:block;font-size:22px;line-height:1.2}
.kpi span{color:var(--mut);font-size:12.5px}
table{width:100%;border-collapse:collapse;background:#fff;font-size:13.5px;margin:10px 0 4px}
th,td{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top;overflow-wrap:anywhere;word-break:break-word}
th{background:var(--chip);font-weight:600}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px;margin:12px 0;display:grid;grid-template-columns:300px 1fr;gap:14px}
.card img{width:100%;border-radius:8px;display:block}
.card .m{color:var(--mut);font-size:12.5px;margin-top:2px}
.tag{display:inline-block;background:var(--chip);border-radius:999px;padding:1px 9px;font-size:12px;margin:0 6px 4px 0}
.gA{background:#e7f2e9}.gB{background:#f6efdf}.gC{background:#eeeceb}
.q{border-left:3px solid var(--acc);padding:2px 0 2px 10px;color:#3a3a3f;margin:8px 0}
@media(max-width:700px){.card{grid-template-columns:1fr}.wrap{padding:16px 12px 60px;max-width:100%;overflow-x:hidden}h1{font-size:21px}table{font-size:12px;table-layout:auto;display:block;overflow-x:auto;width:100%}th,td{padding:5px 6px}.card{grid-template-columns:1fr;overflow:hidden}.card img{width:100%;height:auto}.kpi div{min-width:calc(50% - 10px)}}
"""

o = []
o.append('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
         '<meta name="viewport" content="width=device-width,initial-scale=1">'
         '<title>r20 新娘头面专项采集</title><style>%s</style></head><body><div class="wrap">' % CSS)
o.append('<h1>r20 新娘头面（新娘头饰／头面）专项采集</h1>')
o.append('<div class="sub">白族服饰图鉴 · 采集第 20 轮 · 只做采集与判读，不绘图 · 全部 internal-only</div>')

o.append('<div class="kpi">')
for k, v in [('净新幅数', len(ev)), ('A 级', grade.get('A', 0)), ('B 级', grade.get('B', 0)),
             ('C 级', grade.get('C', 0)), ('得帧县', 1), ('缺帧县', 5),
             ('候选判重', len(dd)), ('文字依据', len(lit))]:
    o.append('<div><b>%s</b><span>%s</span></div>' % (v, k))
o.append('</div>')

o.append('<p>主流公开图文已被既库吃干：17 帧净新全部出自大理市融媒体中心《大理风物丨白族传统婚俗——正喜》'
         '（2024-07-15）的正喜日现场。鹤庆甸南、洱源凤羽、剑川、云龙、兰坪的图文要么全部命中基线，'
         '要么图源被拦，只能靠文字立形制，图证记 0。</p>')

o.append('<h2>逐县覆盖</h2><table><tr><th>县</th><th>采集点</th><th>场合格</th><th>净新</th><th>记录</th><th>等级</th></tr>')
for r in cov:
    o.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        e(r['town']), e(r['village']), e(r['occasion_cell']), e(r['added']),
        e(r['record_ids'] or '—'), e(r['evidence_grades'] or '—')))
o.append('</table>')

o.append('<h2>入册 17 帧</h2>')
for r in ev:
    o.append('<div class="card"><div><img src="thumbs/%s.jpg" alt="%s"><div class="m">%s · %s · %s</div></div>'
             '<div><b>%s</b> <span class="tag g%s">%s 级</span><span class="tag">%s</span>'
             '<div class="m">%s ｜ %s ｜ %s ｜ 距基线 %s bits</div>'
             '<p><b>构件：</b>%s</p><div class="q">%s</div>'
             '<div class="m">判读：%s</div><div class="m">限制：%s</div></div></div>' % (
                 e(r['record_id']), e(r['item_title']), e(r['location'] if 'location' in r else r['locality']),
                 e(r['item_no']), e(r['pixel_size']),
                 e(r['item_title']), e(r['evidence_grade']), e(r['evidence_grade']), e(r['role']),
                 e(r['attribution']), e(r['published_at']), e(r['era']), e(r['prior_hash']),
                 e(r['parts']), e(r['quote']), e(r['detail_review']), e(r['limits'])))

o.append('<h2>银饰件名目与位置</h2><table><tr><th>件名</th><th>位置</th><th>依据</th></tr>')
for a, b, c in [
    ('帽花（珠玑／银丝扭拼，金鸡或稻穗图案）', '盘盘帽“帽墙”左侧（有花一方居左）', 'LIT20BH-01'),
    ('冠针／长衣针', '冠体固定于后脑发髻', 'LIT20BH-01、LIT20BH-11'),
    ('三须／五须（垂链）', '冠侧，垂至耳下', 'LIT20BH-11 ＋ S28-07、S34-21 图证'),
    ('空心圆形银钮扣', '坎肩门襟', 'LIT20BH-02'),
    ('银链', '甸北新娘右侧领褂的一对扣子', 'LIT20BH-08'),
    ('二龙抢宝、双凤朝阳、银象', '凤凰帽冠面', 'LIT20BH-02'),
    ('银饰玉珠、绿松石、琥珀、珐琅彩、翡翠', '凤凰帽帽身满缀', 'LIT20BH-03、LIT20BH-07'),
    ('银质“黄鳝骨”垂链', '喜洲河涘城新娘胸前', 'LIT20BH-09'),
    ('海贝、白纽扣垂串（头箍）', '兰坪勒墨人女服头部（头饰未入镜，未入册）', '云南民族博物馆藏品说明'),
]:
    o.append('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (e(a), e(b), e(c)))
o.append('</table>')

o.append('<h2>上头与开脸</h2><table><tr><th>环节</th><th>要点</th><th>图证</th><th>文字依据</th></tr>')
for a, b, c, d in [
    ('梳头（上头）', '面对测定方位、脚踩装粮升斗、升斗点喜神灯、坐定后脚不落地；独辫解散编两长辫，红毛线缠扎', 'S28-03/04/05', 'LIT20BH-05'),
    ('戴冠', '红毛线织绒球堆成冠状，冠高约头高 1.5 倍；冠面正中嵌小镜，耳侧缀绢花，冠侧银链垂饰', 'S28-07、S34-21', 'LIT20BH-05、LIT20BH-09'),
    ('挂照妖镜', '红毛线系心状镜挂胸前；坝区另有戴墨镜之俗', 'S28-08', 'LIT20BH-05、LIT20BH-06、LIT20BH-10'),
    ('换头礼（凤羽）', '先戴凤冠（凤凰帽），再换纱帕；高寿妇女梳头，脚踩粮斗，斗内置秤与剪刀', '无', 'LIT20BH-03'),
    ('换头饰（甸北）', '结婚当晚由婆婆换头饰，改戴已婚妇女帽', '无', 'LIT20BH-08'),
    ('开脸（绞脸）', '绞去面部颈部汗毛、绞净额前鬓角短发，长发盘起插簪，称“冠（笄）礼”；开脸人须父母子女双全', '无（公开图文 0 帧）', 'LIT20BH-12'),
    ('交梳', '母亲把梳子交与新郎', 'S28-12', 'LIT20BH-05'),
]:
    o.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (e(a), e(b), e(c), e(d)))
o.append('</table>')

o.append('<h2>缺口（5 县仍为 0）</h2><table><tr><th>县／点</th><th>状态</th><th>原因</th></tr>')
for r in gap:
    o.append('<tr><td>%s · %s</td><td>%s</td><td>%s</td></tr>' % (
        e(r['town']), e(r['village']), e(r['status']), e(r['reason_if_zero'])))
o.append('</table>')

o.append('<h2>文字依据（12 条）</h2><table><tr><th>编号</th><th>题名</th><th>发布</th><th>要点</th></tr>')
for r in lit:
    o.append('<tr><td>%s</td><td>%s</td><td>%s · %s</td><td>%s</td></tr>' % (
        e(r['lit_id']), e(r['title']), e(r['media']), e(r['published']), e(r['recorded_note'])))
o.append('</table>')

o.append('<h2>判重</h2><p>候选 %d 件：纳入 %d；排除 %d（%s）。17 幅对基线最近汉明距最小 9 bits，批内两两最近 21 bits。</p>' % (
    len(dd), len(ev), len(dd) - len(ev),
    '、'.join('%s %d' % (k, v) for k, v in ex.most_common())))

o.append('<h2>来源族（17）</h2><table><tr><th>族</th><th>来源</th><th>发布</th><th>入册</th><th>状态</th></tr>')
for r in src:
    o.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        e(r['family_id']), e(r['name']), e(r['published']), e(r['admitted_count']), e(r['status_note'])))
o.append('</table>')

o.append('<h2>检索与抓取记录（%d）</h2><table><tr><th>#</th><th>动作</th><th>对象</th><th>结果</th><th>备注</th></tr>' % len(slog))
for r in slog:
    o.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s%s</td><td>%s</td></tr>' % (
        e(r['seq']), e(r['action']), e(r['query_or_url'][:90]), e(r['result']),
        (' · ' + e(r['blocked_by'])) if r['blocked_by'] else '', e(r['notes'])))
o.append('</table>')

o.append('<p style="color:#6b6b76;font-size:12.5px;margin-top:24px">'
         '全部图片为媒体公开报道图，仅作内部研究留档；不推送、不转载、不商用。'
         'strict / publishable 均为 0，只给 evidence_grade。</p>')
o.append('</div></body></html>')

with open(os.path.join(REP, 'index.html'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(o))
print('report ok', len(ev), 'cards')
