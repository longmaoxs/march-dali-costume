# -*- coding: utf-8 -*-
"""生成离线报告：docs/atlas-collection-r18-dispersed-bai/report.html（单文件，图内嵌）。"""
import base64, csv, html, io, json
from pathlib import Path
from collections import Counter, defaultdict
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def rows(name):
    with (HERE / name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


ev = rows('evidence.csv')
dedup = rows('dedup.csv')
delta = rows('image-delta.csv')
review = rows('review.csv')
src = rows('sources.csv')
lit = rows('literature.csv')
txt = rows('text-passages.csv')
mp = rows('dispersed-map.csv')
log = rows('search-log.csv')

kept = [e for e in ev if e['screen_verdict'] == 'keep']
net = [e for e in dedup if e['net_new'] == 'Y']


def thumb(path, w=280):
    p = ROOT / path
    im = Image.open(p).convert('RGB')
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=70)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


E = html.escape
REGION_ORDER = ['湖南桑植', '贵州毕节/大方', '贵州六盘水', '贵州毕节/六盘水', '四川攀枝花盐边',
                '云南丽江', '云南昆明西山区', '云南玉溪元江', '云南安宁', '云南保山',
                '云南大理坝区（对照）', '云南大理（对照）', '跨区（历史影像，地点待考）']

cards = []
for e in kept:
    try:
        img = thumb(e['file'])
    except Exception:
        img = ''
    cards.append(f"""
<figure class="card">
  <img src="{img}" alt="{E(e['title'])[:80]}">
  <figcaption>
    <div class="rid">{E(e['record_id'])} · <b>{E(e['region'])}</b> · <span class="g g{E(e['evidence_grade'])}">{E(e['evidence_grade'])}级</span></div>
    <div class="t">{E(e['title'])[:90]}</div>
    <dl>
      <dt>作者/权属</dt><dd>{E(e['author'])}</dd>
      <dt>媒体</dt><dd>{E(e['media'])}</dd>
      <dt>日期</dt><dd>{E(e['published_at']) or '未标'}</dd>
      <dt>原图注</dt><dd>{E(e['caption_orig'])}</dd>
      <dt>地点依据</dt><dd>{E(e['place_basis'])}</dd>
      <dt>授权</dt><dd>{E(e['license'])}（{E(e['license_class'])}）</dd>
    </dl>
  </figcaption>
</figure>""")

map_rows = ''.join(
    f"<tr><td data-label='编号'>{E(r['map_id'])}</td><td data-label='散居区'><b>{E(r['region'])}</b><div class='sub'>{E(r['admin_units'])}</div></td>"
    f"<td data-label='支系'>{E(r['branch'])}</td><td data-label='女头饰'>{E(r['women_headwear']) or '<span class=gap>缺</span>'}</td>"
    f"<td data-label='女上衣'>{E(r['women_body']) or '<span class=gap>缺</span>'}</td>"
    f"<td data-label='围腰腰带'>{E(r['apron_belt']) or '<span class=gap>缺</span>'}</td>"
    f"<td data-label='披挂'>{E(r['back_cape']) or '<span class=gap>缺</span>'}</td>"
    f"<td data-label='本主'>{E(r['benzhzhu']) or '<span class=gap>缺</span>'}</td>"
    f"<td data-label='节庆'>{E(r['festivals']) or '<span class=gap>缺</span>'}</td>"
    f"<td data-label='等级'>{E(r['evidence_grade'])}</td></tr>" for r in mp)

txt_rows = ''.join(
    f"<tr><td data-label='编号'>{E(r['pid'])}<div class='sub'>{E(r['region'])}</div></td><td data-label='主题'>{E(r['theme'])}</td>"
    f"<td data-label='原文' class='q'>“{E(r['quote'])}”</td><td data-label='来源'>{E(r['src_id'])}</td></tr>" for r in txt)

src_rows = ''.join(
    f"<tr><td>{E(r['src_id'])}</td><td><b>{E(r['publisher'])}</b><div class='sub'>{E(r['title'])}</div></td>"
    f"<td>{E(r['published_at']) or '—'}</td><td>{E(r['grade'])}</td>"
    f"<td class='url'>{E(r['url'])}</td></tr>" for r in src)

lit_rows = ''.join(
    f"<tr><td>{E(r['lit_id'])}</td><td>{E(r['type'])}</td><td><b>{E(r['author'])}</b>《{E(r['title'])}》"
    f"<div class='sub'>{E(r['venue'])} {E(r['year'])}</div></td><td>{E(r['grade'])}</td>"
    f"<td class='sub'>{E(r['access_note'])}</td></tr>" for r in lit)

rev_rows = ''.join(
    f"<tr><td data-label='队列'>{E(r['queue_id'])}</td><td data-label='记录'>{E(r['record_id'])}</td><td data-label='原因'>{E(r['reason'])}</td>"
    f"<td data-label='等级'>{E(r['evidence_grade'])}</td></tr>" for r in review)

grade_c = Counter(e['evidence_grade'] for e in kept)
cov = Counter(e['region'] for e in kept)
net_regions = Counter()
for e in kept:
    if e['record_id'] in {d['record_id'] for d in net}:
        net_regions[e['region']] += 1

stats = [
    ('下载/入库图', len(ev)),
    ('目检合格', len(kept)),
    ('目检剔除', len(ev) - len(kept)),
    ('重复（SHA/近重）', sum(1 for e in ev if e['dedup_status'] in ('dup-sha', 'dup-near'))),
    ('净新（合格且不重）', len(net)),
    ('文字段落', len(txt)),
    ('来源条目', len(src)),
    ('文献条目', len(lit)),
    ('待复核队列', len(review)),
]

HTML = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>散居白族服饰采集 R18 · 离线报告</title>
<style>
:root{{--ink:#1b1b1b;--sub:#6b6b6b;--line:#e3e0da;--bg:#fbfaf7;--accent:#8c3b2e}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,"PingFang SC","Noto Sans SC",sans-serif}}
.wrap{{max-width:1240px;margin:0 auto;padding:32px 24px 80px}}
h1{{font-size:28px;line-height:1.3;margin:0 0 6px}}
h2{{font-size:20px;margin:44px 0 12px;padding-bottom:6px;border-bottom:2px solid var(--line)}}
h3{{font-size:17px;margin:26px 0 8px}}
.lede{{color:var(--sub);margin:0 0 22px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:18px 0 8px}}
.kpi{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px}}
.kpi b{{display:block;font-size:26px;line-height:1.2}}
.kpi span{{color:var(--sub);font-size:13px}}
table{{width:100%;border-collapse:collapse;background:#fff;font-size:14px}}
th,td{{border-bottom:1px solid var(--line);padding:9px 10px;vertical-align:top;text-align:left}}
th{{background:#f3f1ec;font-weight:600;font-size:13px;white-space:nowrap}}
.sub{{color:var(--sub);font-size:12.5px;font-weight:400}}
.gap{{color:#b03a2e;font-size:12px;border:1px dashed #d8b4ae;border-radius:4px;padding:0 4px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}}
.card{{margin:0;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden}}
.card img{{width:100%;display:block;background:#eee}}
.card figcaption{{padding:10px 11px 12px}}
.rid{{font-size:12px;color:var(--sub)}}
.t{{font-size:13.5px;margin:5px 0 6px;font-weight:600}}
dl{{margin:0;font-size:12px;display:grid;grid-template-columns:62px 1fr;gap:2px 6px}}
dt{{color:var(--sub)}}
dd{{margin:0}}
.g{{display:inline-block;font-size:11px;padding:0 5px;border-radius:3px;color:#fff}}
.gA{{background:#2f6f4e}}.gB{{background:#8a6d2f}}.gC{{background:#8a4b4b}}
.q{{font-size:13.5px;line-height:1.7}}
.url{{font-size:11.5px;word-break:break-all;color:#3a5a80}}
.scroll{{overflow-x:auto}}
.note{{background:#fff;border-left:3px solid var(--accent);padding:12px 14px;font-size:14px;color:#333}}
@media (max-width:520px){{
  .wrap{{padding:18px 14px 60px}} h1{{font-size:22px}} h2{{font-size:18px}}
  table{{font-size:12.5px}} th,td{{padding:7px 6px}}
  .cards{{grid-template-columns:1fr}}
  table.stack thead{{display:none}}
  table.stack tr{{display:block;border:1px solid var(--line);border-radius:8px;margin:0 0 10px;background:#fff;padding:4px 2px}}
  table.stack td{{display:grid;grid-template-columns:78px 1fr;gap:8px;border:none;border-bottom:1px dashed var(--line);padding:6px 8px}}
  table.stack tr td:last-child{{border-bottom:none}}
  table.stack td::before{{content:attr(data-label);color:var(--sub);font-size:12px}}
  dl{{grid-template-columns:1fr}}
  dt{{margin-top:4px}}
}}
</style></head>
<body><div class="wrap">
<h1>大理州外散居白族 · 服饰证据采集（R18）</h1>
<p class="lede">范围：昆明西山（观音山、团结）、安宁、玉溪元江、丽江（九河、金山、金江、石头）、保山、四川攀枝花盐边与凉山、贵州毕节与六盘水、湖南桑植。怒江泸水与兰坪按口径另路，未计入。strict=0、publishable=0，仅以 evidence_grade 分级。</p>

<div class="kpis">{''.join(f'<div class="kpi"><b>{v}</b><span>{k}</span></div>' for k, v in stats)}</div>

<h2>一、结论先看</h2>
<div class="note">
<p><b>散居不等于同一件衣服。</b>九条支线里，只有昆明西山、安宁、玉溪因远与大理坝区保持同构（右衽大襟、围腰、包头），差别在细节与用色；真正“变形”的是三处：<b>湖南桑植</b>把白布包头做成身份刻度（未婚插花、已婚挽髻、老年染青），上衣是白汗衣外套青“满肩巴衣”，整体被形容为“像鸦鹊”；<b>贵州</b>白族把礼服做成双面“白素衣”，彩面用于婚事、白面用于丧事，丧礼全程穿白；<b>保山芒宽、西山</b>一支整体转黑，与大理的明快形成反向。丽江四乡（九河、金山、金江、石头）介于两者之间：仍用比甲、七星羊披，但迁出地不同导致头饰分两路——九河（剑川系）用“首巾/锥尕”，金山、七河、金江（鹤庆系）用窄袖大襟长衫加坎肩与红头线球花。</p>
<p><b>最稀缺的证据是“穿在身上”的实拍。</b>桑植、贵州、元江可得节庆与舞台照，攀枝花盐边只有志书文字与村情页，凉山、保山芒宽几乎空白；这些空白已写进表内，不做推断。</p>
</div>

<h2>二、散居区 × 支系 × 服饰要点</h2>
<p class="lede">空缺一律标“缺”，不以推测填充。等级：A 官方/学术/名录，B 地方媒体专题或口述，C 自媒体与平台转载。</p>
<div class="scroll"><table class="stack">
<thead><tr><th>ID</th><th>散居区 / 村寨</th><th>支系与来源</th><th>女头饰</th><th>女上衣</th><th>围腰腰带</th><th>披挂</th><th>本主</th><th>节庆</th><th>级</th></tr></thead>
<tbody>{map_rows}</tbody></table></div>

<h2>三、文字证据（{len(txt)} 条）</h2>
<div class="scroll"><table class="stack">
<thead><tr><th>编号</th><th>主题</th><th>原文摘录</th><th>来源</th></tr></thead>
<tbody>{txt_rows}</tbody></table></div>

<h2>四、影像证据（目检合格 {len(kept)} 张）</h2>
<p class="lede">共入库 {len(ev)} 张，剔除 {len(ev)-len(kept)} 张（展板拼图、横幅、风景、证言人像、重复系列等），净新 {len(net)} 张。每张均记作者/媒体/日期/原图注/地点依据/授权。</p>
<div class="cards">{''.join(cards)}</div>

<h2>五、来源与文献</h2>
<h3>来源条目</h3>
<div class="scroll"><table><thead><tr><th>ID</th><th>发布方 / 标题</th><th>日期</th><th>级</th><th>链接</th></tr></thead><tbody>{src_rows}</tbody></table></div>
<h3>文献</h3>
<div class="scroll"><table><thead><tr><th>ID</th><th>类型</th><th>题录</th><th>级</th><th>可得性</th></tr></thead><tbody>{lit_rows}</tbody></table></div>

<h2>六、待复核与缺项</h2>
<p class="lede">复核队列 {len(review)} 条：可辨识人像、地点仅到州/馆级、Commons 未标村寨、相似度提示。</p>
<div class="scroll"><table class="stack"><thead><tr><th>队列</th><th>记录</th><th>原因</th><th>级</th></tr></thead><tbody>{rev_rows}</tbody></table></div>
<h3>已知空白</h3>
<ul>
<li>凉山州：仅得省志“凉山州境内白族”总述与男装、头饰描述，县乡村三级分布与实拍均缺，故 D-09 不指认具体村寨。</li>
<li>保山芒宽/西山：仅区情页一句“以黑调为主”，无部件级描述与图。</li>
<li>贵州：15 个白族乡均为联合乡，村级服饰差异未分项；“白素衣”实物为 1955 年大方青山征集，来源页未标馆藏号。</li>
<li>桑植：“满肩巴衣”的领型、开襟结构缺；童帽（虎头鼓钉菩萨帽）有文无图。</li>
<li>攀枝花盐边：白石岩村有文字与年节记录，未取到服饰实拍。</li>
</ul>

<h2>七、方法与口径</h2>
<ul>
<li>检索入口：公开网页检索 + Wikimedia Commons API（分类树与文件检索），全程无登录、无付费墙绕行、未联系机构。</li>
<li>去重基线：atlas-index-v2b/image-ledger.csv（SHA-256 + dHash），并补入本仓库 r8/r9 的 evidence.csv 作二次比对。</li>
<li>判定：SHA 相同 → dup-sha；dHash 汉明距离 ≤6 → dup-near；7–10 → suspect-near（保留并进复核）；>10 视为净新。</li>
<li>分级只用 evidence_grade：A 官方/学术/名录，B 地方媒体专题/口述，C 自媒体/平台转载。strict 与 publishable 一律 0。</li>
<li>影像授权：Commons 项按文件页许可标注（PD/CC 可再分发，其余仅内部研究）；中方媒体与政府页未见开放许可，统一记“版权归原媒体，仅内部研究”。</li>
</ul>
<p class="lede">生成脚本：<code>build_report.py</code>；采集与筛图脚本在 <code>evidence/cache/atlas-collection-r18-dispersed-bai/</code>（已被 .gitignore 忽略）。</p>
</div></body></html>"""

(HERE / 'report.html').write_text(HTML, encoding='utf-8')
print('report.html', len(HTML) // 1024, 'KB')
