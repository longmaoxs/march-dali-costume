#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 r15 单文件离线嵌图报告（年龄轴／礼仪轴）。

用法：python3 build_report.py        # 需要 Pillow
输出：evidence/cache/atlas-collection-r15-age-ceremony/report/r15-age-ceremony-report.html
"""
import base64, csv, io
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = Path(__file__).resolve().parent
CACHE = ROOT / 'evidence' / 'cache' / 'atlas-collection-r15-age-ceremony'
OUT = CACHE / 'report' / 'r15-age-ceremony-report.html'
THUMB, QUAL = 560, 74


def thumb(path):
    from PIL import Image
    im = Image.open(path).convert('RGB')
    im.thumbnail((THUMB, THUMB))
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=QUAL, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def rows(name):
    with open(DOCS / name, encoding='utf-8') as f:
        return list(csv.DictReader(f))


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


css = """
:root{--ink:#191b1d;--sub:#5b636c;--line:#e2e6e9;--bg:#fbfbfa;--accent:#7a2e2e;--ok:#1f6b3a;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,BlinkMacSystemFont,
 "PingFang SC","Hiragino Sans GB","Source Han Sans SC",sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:34px 22px 64px}
h1{font-size:25px;line-height:1.32;margin:0 0 6px}
h2{font-size:19px;margin:40px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:16px;margin:26px 0 8px;color:#2a2f34}
.lead{color:var(--sub);font-size:13.5px;margin:0 0 18px}
.kpi{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:18px 0 6px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:8px;padding:12px 14px}
.kpi b{display:block;font-size:24px;line-height:1.2}
.kpi span{color:var(--sub);font-size:12px}
.tscroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:8px 0 4px}
table{width:100%;border-collapse:collapse;font-size:13px;background:#fff}
th,td{border:1px solid var(--line);padding:7px 9px;vertical-align:top;text-align:left;overflow-wrap:anywhere}
th{background:#f4f6f7;font-weight:600;white-space:nowrap}
td.num{text-align:right;font-variant-numeric:tabular-nums}
td.zero{color:#aa3b3b;font-weight:600}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px;margin:12px 0 4px}
figure{margin:0;background:#fff;border:1px solid var(--line);border-radius:8px;overflow:hidden}
figure img{display:block;width:100%;height:auto;background:#eee}
figcaption{padding:8px 10px 10px;font-size:12.5px;color:#333;line-height:1.5}
.cid{font:11.5px/1 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--accent)}
.grade{display:inline-block;font-size:11px;border:1px solid currentColor;border-radius:3px;padding:0 4px;margin-left:4px}
.meta{color:var(--sub);font-size:11.5px;margin-top:3px}
.note{color:#444;font-size:12px;margin-top:4px;border-left:2px solid #d8dee3;padding-left:7px}
ul,ol{margin:6px 0 0 18px;padding:0;overflow-wrap:anywhere}
li{margin:3px 0}
.foot{margin-top:46px;padding-top:14px;border-top:1px solid var(--line);color:var(--sub);font-size:12px}
#selfcheck{display:none}
@media(max-width:640px){
 .wrap{padding:20px 14px 46px} h1{font-size:20px}
 .kpi{grid-template-columns:repeat(2,1fr)} table{font-size:12px} th,td{padding:5px 6px}
 .grid{grid-template-columns:1fr}
}
"""

JS = """
(function(){
  var imgs=[].slice.call(document.images), broken=0, ext=0;
  imgs.forEach(function(im){var s=im.getAttribute('src')||'';
    if(!s||im.naturalWidth===0) broken++; if(!/^data:/.test(s)) ext++;});
  var ov=document.documentElement.scrollWidth-window.innerWidth;
  var links=[].slice.call(document.querySelectorAll('link[href],script[src]')).filter(function(x){
    var u=x.getAttribute('src')||x.getAttribute('href')||''; return u && !/^data:/.test(u);}).length;
  document.getElementById('selfcheck').textContent=
   'viewport='+window.innerWidth+'x'+window.innerHeight+' | imgs='+imgs.length
   +' embedded='+(imgs.length-ext)+' broken='+broken+' | external_link_tags='+(ext+links)
   +' | h_overflow='+ov+'px';
})();
"""

ev = rows('evidence.csv')
A = [r for r in ev if r['route'] == 'A·儿童与少年']
B = [r for r in ev if r['route'] == 'B·老年']
C = [r for r in ev if r['route'] == 'C·人生礼仪']
BG = [r for r in ev if r['evidence_grade'] == 'B']
CG = [r for r in ev if r['evidence_grade'] == 'C']
src = rows('sources.csv')
age = rows('age-coverage.csv')
ded = rows('dedup.csv')
lit = rows('literature.csv')
log = rows('search-log.csv')

FAM_TITLE = {r['family_id']: r['family_name'] for r in src}
FAM_CHAN = {r['family_id']: r['channel'] for r in src}
FAM_DATE = {r['family_id']: r['date_or_access'] for r in src}
ROUTES = [('A·儿童与少年', '路线 A：儿童与少年'), ('B·老年', '路线 B：老年'),
          ('C·人生礼仪', '路线 C：人生礼仪')]

COVER = [
    ('A', '宾川大营镇萂村', '童帽（含童鞋）', 5,
     'F01；原文按帽型标岁数（2–3／4–6／6 岁起），逐图无图注，帽型按图集顺序就近判定；凉帽 1 幅与旧库同图已剔'),
    ('A', '大理（展品村籍缺）', '育儿·背被（裹背）', 1, 'F03 孝感巡展，展签未拍清'),
    ('A', '大理（村籍缺）', '育儿·背被／背扇底样', 2, 'F04 博客背被；F05 云南民族博物馆背扇底样'),
    ('A', '洱源凤羽镇', '童帽·日常', 2, 'F06 童帽绣鞋平铺；三名戴童帽儿童'),
    ('A', '大理市（三月街）', '节庆赶街·育儿', 1, 'F11 原文「裹着『好宝宝』裹背的婴孩儿」'),
    ('B', '洱源凤羽镇', '老年妇女日常', 3, 'F06「年纪长的妇女褂子颜色较深」「老年人依然保留」'),
    ('B', '洱源凤羽镇', '凤凰帽（器物）', 1, '原文「最早给十三四岁小女孩戴」，器物不绑佩戴者'),
    ('B', '洱源凤羽镇', '妇女田间队列', 1, '年龄原文未标，留空'),
    ('C', '大理（原文未标村）', '婚礼前·上头／婚礼当日', 7, 'F07 2024 婚俗；F08 2018 正喜日迎亲拜堂'),
    ('C', '大理市喜洲镇周城村', '回门（后喜）', 4, 'F10「正喜过后的第一天回门」；R12 回门格为 0'),
    ('C', '大理市下关', '丧葬·孝服／祭仪', 13, 'F09 黑白纪实；孝服分级＋寿衣＋领魂鸡＋开吊'),
    ('C', '大理市挖色镇光邑村', '本主祭仪', 2, 'F13 2023-03-03'),
    ('C', '大理市喜洲镇周城村', '本主节·霸王鞭', 1, 'F14 2023-02-14'),
    ('C', '大理市挖色镇海印村', '本主祭仪', 1, 'F15 2025-02-10'),
    ('C', '大理市挖色镇挖色村', '本主祭仪·演戏酬神', 1, 'F16 2023-01-30'),
    ('C', '宾川大营镇黑家邑', '本主祭仪·供桌', 1, 'F12；R12 已采同篇 34 幅同 SHA'),
]

GAPS = [
    ('7–12 岁 / 13–17 岁', '萂村凉帽（原文「6 岁起至成人」）那一幅与 R9 旧库同物同图，已剔重，两段复归为 0'),
    ('开笔礼（5–9 岁）', '大理文庙仪典着汉服式礼服，非白族服饰主体；只记年龄分段，不入形制'),
    ('成人礼／成童礼（10–18 岁）', '同上；白族女孩成年礼未见可下原图者'),
    ('订婚', '检索到的订婚图文均为文字流程与彩礼清单，无订婚着装照'),
    ('寿衣·寿被', '萂村八十岁寿服仅文字（红帽／长衫／红鞋）；寿被无公开图'),
    ('老年男性传统服饰', '唯一候选为便装（格纹衬衫）且与旧库同图，已剔重'),
    ('18–40 岁 / 41–59 岁 年龄段', '本轮 0 幅：礼仪图与器物图原文均不标年龄'),
    ('回门·新娘传统盛装', '4 幅均为现代红衣或视频截图；传统盛装仍缺'),
    ('婚礼盛装（清晰正装）', '7 幅全部 641×361 级视频截图，分辨率不足以定形制'),
]

parts = []
parts.append(f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>atlas-collection r15 · 年龄轴与礼仪轴 净新证据报告</title><style>{css}</style></head><body>
<div class="wrap">
<h1>白族服饰图鉴 · 年龄轴与礼仪轴 公开来源净新证据报告（round15）</h1>
<p class="lead">采集轮：不绘图、不推送、不登录、不绕墙。三条互不重叠路线（儿童与少年／老年／人生礼仪）。
逐图记年龄段（原文有则记，无则留空并说明）、性别、婚况（仅原文依据）、村籍、场合；严禁仅凭外观推断年龄婚况族属。</p>
<div class="kpi">
<div><b>{len(ev)}</b><span>净新入册（A {len(A)} / B {len(B)} / C {len(C)}）</span></div>
<div><b>0</b><span>严格准入净增（需书面授权＋可核身份）</span></div>
<div><b>0</b><span>可发布净增（需授权＋肖像同意）</span></div>
<div><b>{len(ded)}</b><span>候选总图（dedup.csv 全量）</span></div>
</div>
<p class="lead">净新 ≠ 可发布，也 ≠ 形制可定。{len(ev)} 幅全部为「内部研究级」；strict_delta／publishable_delta 一律为 0，不是漏填。
证据强弱只用 evidence_grade（B {len(BG)} 幅／C {len(CG)} 幅）：B＝原文直接给出主体与场合且画面清晰；C＝主体或年龄需借助图位／器物推定。</p>''')

parts.append('<h2>1. 年龄 × 场合矩阵（age-coverage.csv）</h2><div class="tscroll"><table><tr><th>年龄段</th>')
occ_cols = [k for k in age[0].keys() if k not in ('age_band', 'range', '合计（区间重叠计）')]
for c in occ_cols:
    parts.append(f'<th>{esc(c)}</th>')
parts.append('<th class="num">合计</th></tr>')
for r in age:
    parts.append(f'<tr><td>{esc(r["age_band"])}</td>')
    for c in occ_cols:
        v = r[c]
        parts.append(f'<td class="num{" zero" if v=="0" else ""}">{esc(v)}</td>')
    parts.append(f'<td class="num">{esc(r["合计（区间重叠计）"])}</td></tr>')
parts.append('</table></div><p class="lead">区间重叠计：如萂村凉帽「6 岁至成人」同时落入 4–6、7–12、13–17 三格。</p>')

parts.append('<h2>2. 三条路线 × 村／点 × 场合</h2><div class="tscroll"><table>'
             '<tr><th>路线</th><th>村／点</th><th>场合</th><th class="num">净新</th><th>依据</th></tr>')
for rt, vil, occ, n, note in COVER:
    parts.append(f'<tr><td>{esc(rt)}</td><td>{esc(vil)}</td><td>{esc(occ)}</td>'
                 f'<td class="num">{n}</td><td>{esc(note)}</td></tr>')
parts.append('</table></div>')

parts.append('<h2>3. 仍为 0 的年龄格与礼仪格</h2><div class="tscroll"><table>'
             '<tr><th>格</th><th>现状与原因</th></tr>')
for g, why in GAPS:
    parts.append(f'<tr><td>{esc(g)}</td><td>{esc(why)}</td></tr>')
parts.append('</table></div>')

parts.append('<h2>4. 逐图证据（按路线）</h2>')
for key, label in ROUTES:
    items = [r for r in ev if r['route'] == key]
    parts.append(f'<h3>{esc(label)} — {len(items)} 幅</h3>')
    cards = []
    for r in items:
        lp = Path(r['local_path'])
        p = CACHE / 'candidates' / lp.parent.name / lp.name
        img = (f'<img src="{thumb(p)}" alt="{esc(r["item_no"])}">' if p.exists()
               else '<img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt="缺图">')
        cards.append(
            f'<figure>{img}<figcaption><span class="cid">{esc(r["record_id"])} · {esc(Path(r["local_path"]).stem)}</span>'
            f'<span class="grade">{esc(r["evidence_grade"])}</span><br>{esc(r["caption"])}'
            f'<div class="meta">{esc(r["pixel_size"])} · {esc(r["branch"])} · {esc(r["locality"])}</div>'
            f'<div class="note">年龄：{esc(r["age"] or "缺")}｜性别：{esc(r["gender"] or "缺")}'
            f'｜婚况：{esc(r["marital_status"] or "缺")}<br>依据：{esc(r["identity_basis"])}</div>'
            f'</figcaption></figure>')
    parts.append('<div class="grid">' + ''.join(cards) + '</div>')

parts.append('<h2>5. 来源家族（sources.csv）</h2><div class="tscroll"><table>'
             '<tr><th>家族</th><th>来源</th><th>渠道</th><th>日期</th><th class="num">净新</th>'
             '<th class="num">旧库重图</th><th>备注</th></tr>')
for r in src:
    parts.append(f'<tr><td>{esc(r["family_id"])}</td><td>{esc(r["family_name"])}</td>'
                 f'<td>{esc(r["channel"])}</td><td>{esc(r["date_or_access"])}</td>'
                 f'<td class="num">{esc(r["net_new_images"])}</td>'
                 f'<td class="num">{esc(r["dedup_old_or_alias"])}</td><td>{esc(r["notes"])}</td></tr>')
parts.append('</table></div>')

parts.append('<h2>6. 文字证据（literature.csv）</h2><div class="tscroll"><table>'
             '<tr><th>ID</th><th>标题</th><th>出处</th><th>日期</th><th>范围</th><th>要点</th></tr>')
for r in lit:
    parts.append(f'<tr><td>{esc(r["record_id"])}</td><td>{esc(r["title"])}</td>'
                 f'<td>{esc(r["publisher"])}</td><td>{esc(r["published_at"])}</td>'
                 f'<td>{esc(r["branch_scope"])}</td><td>{esc(r["notes"])}</td></tr>')
parts.append('</table></div>')

bad = [r for r in log if r['public_status'] not in ('公开可读',)]
parts.append('<h2>7. 硬止点与跨区剔除（未绕墙）</h2><ul>')
for r in bad:
    parts.append(f'<li><b>{esc(r["url"])}</b>：{esc(r["public_status"])} —— {esc(r["notes"])}</li>')
parts.append('</ul>')

parts.append(f'''<div class="foot">单文件离线嵌图报告：全部缩略图以 data URI 内嵌，断网可读。
数据来自 docs/atlas-collection-r15-age-ceremony/ 下 8 个 CSV；原图在 git 忽略目录
evidence/cache/atlas-collection-r15-age-ceremony/。<span id="selfcheck"></span></div>
</div><script>{JS}</script></body></html>''')


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    html = ''.join(parts).replace('<table>', '<div class="tscroll"><table>').replace('</table>', '</table></div>')
    OUT.write_text(html, encoding='utf-8')
    print('written', OUT, OUT.stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main()
