# -*- coding: utf-8 -*-
"""r20-mourning-roles 报告页与缩略图。

输出 report/index.html（供 1280/390 双视口验收）与 report/thumbs/*.jpg。
"""
import csv, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REP = os.path.join(HERE, 'report')
TH = os.path.join(REP, 'thumbs')
os.makedirs(TH, exist_ok=True)


def rows(name):
    with open(os.path.join(HERE, name), encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


ev = rows('evidence.csv')
for e in ev:
    src = os.path.join(HERE, 'evidence', e['file'])
    dst = os.path.join(TH, e['ev_id'] + '.jpg')
    im = Image.open(src).convert('RGB')
    im.thumbnail((560, 560), Image.LANCZOS)
    im.save(dst, 'JPEG', quality=82, optimize=True)

roles = rows('roles.csv')
dress = rows('role-dress.csv')
og = rows('old-gazetteer.csv')
rev = rows('review.csv')
lr = rows('low-res.csv')


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def role_table():
    out = ['<table><thead><tr><th>角色</th><th>类</th><th>地点</th><th>着装记载</th>'
           '<th>件数</th><th>级</th><th>说明</th></tr></thead><tbody>']
    for r in roles:
        out.append('<tr><td><b>%s</b><br><span class="rid">%s</span></td><td>%s</td><td>%s</td>'
                   '<td class="%s">%s</td><td class="num">%s</td><td class="g">%s</td>'
                   '<td class="note">%s</td></tr>' % (
                       esc(r['role_name']), esc(r['role_id']), esc(r['role_class']),
                       esc(r['locality']),
                       'yes' if r['dress_recorded'].startswith('有') else 'no',
                       esc(r['dress_recorded']), esc(r['item_count']),
                       esc(r['evidence_grade']), esc(r['note'])))
    out.append('</tbody></table>')
    return '\n'.join(out)


def dress_table():
    out = ['<table><thead><tr><th>件</th><th>角色</th><th>部位</th><th>形制</th>'
           '<th>级</th></tr></thead><tbody>']
    for r in dress:
        out.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s<br><span class="basis">%s</span></td>'
                   '<td class="g">%s</td></tr>' % (
                       esc(r['item']), esc(r['role_name']), esc(r['item_part']),
                       esc(r['form_detail']), esc(r['grade_basis']), esc(r['evidence_grade'])))
    out.append('</tbody></table>')
    return '\n'.join(out)


def og_block():
    out = []
    for r in og:
        q = r['transcription_or_search_path']
        if r['result'] == '取得':
            body = '<blockquote>%s</blockquote>' % esc(q)
        else:
            body = '<p class="path">%s</p>' % esc(q)
        out.append(
            '<div class="card"><div class="ch"><b>%s</b><span class="tag %s">%s</span></div>'
            '<div class="meta">%s｜%s｜%s｜%s</div>%s<p class="note">%s</p></div>' % (
                esc(r['title']), 'ok' if r['result'] == '取得' else 'no', esc(r['result']),
                esc(r['edition_verified']), esc(r['juan']), esc(r['section']), esc(r['page']),
                body, esc(r['note'])))
    return '\n'.join(out)


def ev_cards():
    out = []
    for e in ev:
        out.append(
            '<figure><img src="thumbs/%s.jpg" alt="%s">'
            '<figcaption><b>%s</b><span class="g">%s</span><br>%s｜%s<br>'
            '<span class="note">%s</span></figcaption></figure>' % (
                esc(e['ev_id']), esc(e['content']), esc(e['content']), esc(e['evidence_grade']),
                esc(e['locality']), esc(e['pixels']), esc(e['limits'])))
    return '\n'.join(out)


def rev_cards():
    out = []
    for r in rev:
        out.append('<div class="card"><div class="ch"><b>%s %s</b><span class="tag okx">%s</span></div>'
                   '<p>%s</p><p class="action">处置：%s</p></div>' % (
                       esc(r['vid']), esc(r['question']), esc(r['verdict']),
                       esc(r['evidence_and_reasoning']), esc(r['action'])))
    return '\n'.join(out)


HTML = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 丧服角色着装 · 交付页</title>
<style>
:root{--ink:#1c1a17;--sub:#6b6459;--line:#e2dcd2;--bg:#faf8f4;--accent:#8c2f1e}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:16px/1.72 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1140px;margin:0 auto;padding:44px 28px 80px}
h1{font-size:30px;line-height:1.35;margin:0 0 6px;letter-spacing:.01em}
.lede{color:var(--sub);font-size:15px;margin:0 0 26px}
h2{font-size:20px;margin:44px 0 12px;padding-bottom:8px;border-bottom:2px solid var(--ink)}
h3{font-size:16px;margin:26px 0 8px}
.kpi{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:22px 0 8px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.kpi b{display:block;font-size:26px;line-height:1.2}
.kpi span{color:var(--sub);font-size:13px}
table{width:100%;border-collapse:collapse;background:#fff;font-size:14px;
 border:1px solid var(--line);border-radius:10px;overflow:hidden}
th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}
th{background:#f2ede4;font-weight:600;font-size:13px;color:#4a443b}
tr:last-child td{border-bottom:0}
td.num{text-align:center;font-variant-numeric:tabular-nums}
.rid,.basis,.note{color:var(--sub);font-size:12.5px}
td.note{font-size:12.5px;color:var(--sub);max-width:32ch}
td.yes{color:var(--accent);font-weight:600}
td.no{color:#8a8378}
.g{font-weight:600;font-size:12px;color:#7a4b00}
.card{background:#fff;border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}
.ch{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;margin-bottom:6px}
.tag{font-size:12px;padding:1px 8px;border-radius:20px;border:1px solid}
.tag.ok{color:#1c6b3a;border-color:#bcd9c6;background:#eef7f1}
.tag.no{color:#8c2f1e;border-color:#e6c9c2;background:#fbefec}
.tag.okx{color:#0f5c6b;border-color:#bdd8dd;background:#ecf5f7}
.meta{color:var(--sub);font-size:13px;margin-bottom:8px}
blockquote{margin:8px 0;padding:12px 16px;background:#f6f2ea;border-left:3px solid var(--accent);
 font-size:15.5px;line-height:2;letter-spacing:.02em}
.path{font-size:13.5px;color:#4a443b;background:#f6f2ea;padding:10px 14px;border-radius:6px}
.action{font-size:13.5px;color:var(--accent);margin:6px 0 0}
figure{margin:0;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden}
figure img{display:block;width:100%;height:auto}
figcaption{padding:10px 12px;font-size:13px;line-height:1.6}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.foot{margin-top:44px;padding-top:14px;border-top:1px solid var(--line);color:var(--sub);font-size:13px}
@media (max-width:760px){
 .wrap{padding:26px 16px 60px}
 h1{font-size:23px}
 .kpi{grid-template-columns:1fr 1fr}
 .grid2{grid-template-columns:1fr}
 table{font-size:13px}
 th,td{padding:8px 9px}
 td.note{max-width:none}
 blockquote{font-size:15px;line-height:1.95}
}
</style></head><body><div class="wrap">
<h1>白族丧服 · 五类角色着装与旧志丧服条</h1>
<p class="lede">R20 丧服角色专路（第二轮）｜大理州全境＋剑川、鹤庆、宾川重点｜strict 0　publishable 0　只用 evidence_grade</p>

<div class="kpi">
 <div><b>11</b><span>角色条目</span></div>
 <div><b>16</b><span>着装条目</span></div>
 <div><b>3</b><span>零记载类别</span></div>
 <div><b>1</b><span>净新幅</span></div>
</div>

<h2>一、结论先说</h2>
<div class="card">
<p><b>1. 外家（后家）：白族原文里只有「权」，没有「衣」。</b>剑川两处文献都写后家到场的法理效力——
「要等后家来人亲临确认死者系正常死亡」「要等后家亲临认证才能入棺」，但没有一处写后家穿什么、孝布几尺。
唯一给出具体规格的是鹤庆六合<b>彝族支系白依人</b>：给后主「女一件白布孝衣和一块头巾，男一件火草布孝衣和一条白布套头」。
族属非白族，只作跨族对照，不入白族形制。</p>
<p><b>2. 道士与阿吒力：道士 0 条，阿吒力 6 条。</b>念经先生、绕棺、奠土三处都只记职能，不记法衣。
但剑川阿吒力的法衣与冠有整套色阶原文：袈裟分黄、朱红、粉红三等并对应僧阶，毗卢帽分黄缎、黑二色，另有五佛冠。
<b>「带」这一件三类角色全缺</b>——阿吒力表内只有袈裟与帽冠两行，没有腰带条。</p>
<p><b>3. 洞经会：礼服在昆明，不在白族村。</b>罗养儒记民国昆明洞经会「俱各穿长衫马褂，戴红帽，排班而后入坛」；
但剑川沙溪石龙村白族洞经会做丧事法事的合照里，会员着衬衫、夹克、毛线背心——
长衫、礼帽、绶带三样，白族村落当代一件都对不上。绶带在云南洞经文献中未取得任何记载。</p>
<p><b>4. 抬棺与挖坑：三轮检索、四处原文，零着装记载。</b>原文只回答「谁抬」（街坊邻友自带抬具）、
「怎么谢」（路祭祭物归抬棺者）、「谁挖」（请人打掘）、「回来做什么」（熏手），
没有一处写系白布或戴孝。掩土者与抬棺者多同一批人。</p>
<p><b>5. 哭丧：有实物件，无职业人。</b>新增三件——孝男手持<b>哭丧棒</b>、马登<b>三尺五白布包头</b>、
<b>白布或白麻布孝帽</b>；吊客中孙辈、重孙辈在孝帕上加红布。白族雇请代哭者（哭丧婆）
本轮定向检索<b>未取得</b>任何记述，不据此推断其有无。</p>
<p><b>6. 旧志：拿到了，但不是道光本。</b>逐字得康熙五十二年《剑川州志》卷十六「风俗·丧葬」页五七全文，
其中丧服只有「<b>丧服有制</b>」四字——有形制之名，无形制之文。目录核对未见道光《剑川州志》刊本，上一路书名疑误记。</p>
</div>

<h2>二、五类角色</h2>
__ROLES__

<h2>三、着装条目（16 件）</h2>
__DRESS__

<h2>四、旧志丧服条</h2>
__OG__

<h2>五、复核上一路留的三处</h2>
__REV__

<h2>六、低清记档（不并主账）</h2>
__LR__

<h2>七、图证（净新 1 幅＋旧志影印 1 页）</h2>
<div class="grid2">
__EV__
</div>

<p class="foot">R20 丧服角色专路｜五表：roles.csv / role-dress.csv / old-gazetteer.csv / low-res.csv / text-passages.csv｜
strict 0　publishable 0｜不推送、不联系机构、不登录、不绕墙｜族属、性别、年龄、村籍无原文依据一律记「未注」</p>
</div></body></html>"""


def lr_table():
    out = ['<table><thead><tr><th>图</th><th>内容</th><th>像素</th><th>为何低清</th>'
           '<th>处置</th></tr></thead><tbody>']
    for r in lr:
        out.append('<tr><td>%s</td><td>%s</td><td class="num">%s</td><td>%s</td>'
                   '<td class="note">%s<br>%s</td></tr>' % (
                       esc(r['lr_id']), esc(r['content']), esc(r['pixels']),
                       esc(r['why_low_res']), esc(r['status']), esc(r['note'])))
    out.append('</tbody></table>')
    return '\n'.join(out)


html = (HTML.replace('__ROLES__', role_table())
            .replace('__DRESS__', dress_table())
            .replace('__OG__', og_block())
            .replace('__REV__', rev_cards())
            .replace('__LR__', lr_table())
            .replace('__EV__', ev_cards()))

with open(os.path.join(REP, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(html)
print('report/index.html', len(html), 'bytes; thumbs', len(os.listdir(TH)))
