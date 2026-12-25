#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 r17 单文件离线嵌图报告（兰坪拉玛／那马 × 云龙山区双轨）。

用法：python3 build_report.py            # 需要 Pillow
输出：evidence/cache/atlas-collection-r17-lanping-yunlong/report/r17-lanping-yunlong-report.html
报告全部资源内嵌（data: URI），无外链，可在离线打开。
"""
import base64, csv, io
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = Path(__file__).resolve().parent
CACHE = ROOT / 'evidence' / 'cache' / 'atlas-collection-r17-lanping-yunlong'
OUT = CACHE / 'report' / 'r17-lanping-yunlong-report.html'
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
:root{--ink:#191b1d;--sub:#5b636c;--line:#e2e6e9;--bg:#fbfbfa;--accent:#5c4a2e;--ok:#1f6b3a;--warn:#8a4b2a;}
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
blockquote{margin:6px 0;padding:7px 10px;background:#fff;border-left:3px solid #cbd3d9;font-size:12.8px;line-height:1.6;overflow-wrap:anywhere}
blockquote .zh{color:#3a4048}
blockquote .tr{color:var(--sub);font-size:12px;margin-top:4px}
blockquote .src{color:var(--accent);font-size:11.5px;margin-top:4px}
ul,ol{margin:6px 0 0 18px;padding:0;overflow-wrap:anywhere}
li{margin:3px 0}
.foot{margin-top:46px;padding-top:14px;border-top:1px solid var(--line);color:var(--sub);font-size:12px}
#selfcheck{display:none}
@media(max-width:640px){
 .wrap{padding:20px 14px 46px} h1{font-size:20px}
 .kpi{grid-template-columns:repeat(2,1fr)} table{font-size:12px} th,td{padding:5px 6px}
 .grid{grid-template-columns:1fr} blockquote{font-size:12px}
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
ded = rows('dedup.csv')
src = rows('sources.csv')
lit = rows('literature.csv')
tp = rows('text-passages.csv')
log = rows('search-log.csv')

A = [r for r in ev if r['route'] == 'r17-A-lanping']
B = [r for r in ev if r['route'] == 'r17-B-yunlong']
BG = [r for r in ev if r['evidence_grade'] == 'B']
CG = [r for r in ev if r['evidence_grade'] == 'C']
T_A = [r for r in tp if r['branch_scope'].startswith('A')]
T_B = [r for r in tp if r['branch_scope'].startswith('B')]
T_X = [r for r in tp if r['branch_scope'].startswith('对照')]

FAM_TITLE = {r['family_id']: r['family_name'] for r in src}
FAM_URL = {r['family_id']: r['source_urls'] for r in src}

NAMA_TP = [r for r in tp if '那马' in r['branch_scope']]
LAMA_TP = [r for r in tp if '拉玛' in r['branch_scope'] or r['branch_scope'] == 'A·兰坪白族']

BLACK = [r for r in ded if r['reason'] == '黑布帕疑虑']
BLACK_DUP = [r for r in ded if r['reason'] == '重图' and r['family'] in ('F09', 'F11')]

ROUTE_TABLE = [
 ('A·兰坪', '营盘镇黄梅村', '节庆·腊八节（首届拉玛人腊八节）', '3', 'F01/F02；剧目见 T27'),
 ('A·兰坪', '中排乡大土基村', '节庆·开秧门（舞台）', '2', 'F04；独唱与赶街摊贩'),
 ('A·兰坪', '中排乡烟川村', '农事·开秧门（出行／犁田／插秧／唢呐）', '4', 'G05；原文 T28/T29 逐项对应'),
 ('A·兰坪', '石登乡三角河村', '节庆·拉玛民歌大赛（打跳）', '2', 'G01；男装群像为全库男装缺口'),
 ('A·兰坪', '河西乡共兴村', '祭祀·杯日往傩戏（二月八）', '2', 'G03；角色服饰依 T21–T26'),
 ('B·云龙', '白石镇云顶村（香木土）', '日常·出行／歇脚／羊皮加工', '4', 'F12/H04；羊皮褂与羊皮衣分型见 T43/T44'),
 ('B·云龙', '诺邓镇青松村（杨加爱）', '器物·围腰与绣片', '2', 'H02；围腰三栏结构见 T37/T38'),
]

GAPS = [
 ('那马人影像（0 幅）', 'L04《那马山寨行》全文无任何配图；检索那马／拉马／拉玛三写均只落到同一批拉玛节庆图，无标"那马"的人物照'),
 ('拉玛男性全套正装（仅 1 幅）', 'G01-004 为半身群像，对襟／右衽与领型不可整幅核；男性长衫、麻布口袋、弩弓等形制（T19/T20）无图'),
 ('拉玛女装背视与后襟（仅 1 幅）', 'G05-004 弯腰插秧，仅背与围腰可读；T09 所述"后长前短、后襟及臀"仍缺站姿背视'),
 ('云龙漕涧／宝丰（0 幅）', '两镇无公开可下的人物服饰图；漕涧、宝丰仅有文字线索，未获图'),
 ('云龙关坪（0 幅）', '主篇 daliwenlv.com 本轮域名不可连（curl 7），450×253 配图未取得；关坪只能靠 T46 文字'),
 ('云龙赶街／背运人物（0 幅）', '诺邓 48 幅均为建筑、盐井、驮马与便装人物（F14-006/007 背篓上坡属现代便装），按"服饰为主体"剔除'),
 ('黑布帕（0 幅可入册）', '库内 11 帧云龙山地组图已饱和；本轮新遇 5 帧深色／黑色头帕均无"露顶与否"的原文对应，按铁律全部不入册'),
 ('羊皮褂"毛朝里"（0 幅净新）', 'T43 明确"羊毛可以翻在里面，也可以翻在外面"；库内 yunlong-yangpi 组 7 帧均为毛朝外，毛朝里仍缺'),
]

parts = []
parts.append(f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>atlas-collection r17 · 兰坪拉玛／那马 × 云龙山区 双轨证据报告</title><style>{css}</style></head><body>
<div class="wrap">
<h1>白族服饰图鉴 · 兰坪拉玛／那马 × 云龙山区 双轨深挖报告（round17）</h1>
<p class="lead">本轮不是扫面。两处是全库最薄、且证据形态最特殊的地方：<b>影像极少、文字描述较多</b>。
因此改走双轨：A 路把拉玛（及那马）的服饰描述逐段摘成原文，再用公开无登录的节庆影像做最小配图；
B 路专补云龙山区的日常与劳作（羊皮褂、背运、赶街），平坝图文不再重复采。
不绘图、不推送、不联系机构、不登录、不绕墙。</p>
<div class="kpi">
<div><b>{len(ev)}</b><span>净新入册（A {len(A)} / B {len(B)}）</span></div>
<div><b>{len(tp)}</b><span>逐字原文段落（A {len(T_A)} / B {len(T_B)} / 对照 {len(T_X)}）</span></div>
<div><b>{len(lit)}</b><span>文献条目（论文／政府页／报道）</span></div>
<div><b>0</b><span>strict ／ publishable（两栏一律 0）</span></div>
</div>
<p class="lead">净新 ≠ 可发布，也 ≠ 形制可定。{len(ev)} 幅全部为「内部研究级」；strict_delta／publishable_delta 一律为 0，不是漏填。
证据强弱只用 evidence_grade（B {len(BG)} 幅／C {len(CG)} 幅）：B＝县级／州级政府或省级党媒正文，地点与场合可核；
C＝聚合门户或自媒体转发，署名与水印可核但非一手发布。</p>''')

# 1 双轨结构
parts.append('<h2>1. 双轨怎么分的</h2><div class="tscroll"><table>'
             '<tr><th>轨</th><th>地域</th><th>取证据的重点</th><th>为什么这样取</th></tr>'
             '<tr><td>A</td><td>兰坪（营盘·中排·石登·河西）</td><td>论文与方志式页面的服饰层级段落＋节庆影像</td>'
             '<td>拉玛人文字描述极细（按性别、按年龄分层），但影像只在节庆现场出现，日常照几乎不公开</td></tr>'
             '<tr><td>B</td><td>云龙（白石·诺邓·关坪·长新·漕涧·宝丰）</td><td>山区日常／劳作装、羊皮褂、背运、赶街</td>'
             '<td>平坝与山地盛装在库内已达 11 帧同位重图（EXACT），边际收益为 0；山区劳作与羊皮褂才是缺口</td></tr>'
             '</table></div>')

# 2 路线 × 村 × 场合
parts.append('<h2>2. 两路补到的村与场合</h2><div class="tscroll"><table>'
             '<tr><th>轨</th><th>村／点</th><th>场合</th><th class="num">净新</th><th>依据门</th></tr>')
for rt, vil, occ, n, note in ROUTE_TABLE:
    parts.append(f'<tr><td>{esc(rt)}</td><td>{esc(vil)}</td><td>{esc(occ)}</td>'
                 f'<td class="num">{n}</td><td>{esc(note)}</td></tr>')
parts.append('</table></div>')

# 3 拉玛 vs 那马
lama_imgs = sum(1 for r in A if '那马' not in r['branch'])
nama_imgs = sum(1 for r in A if '那马' in r['branch'])
parts.append('<h2>3. 拉玛与那马各得多少</h2><div class="tscroll"><table>'
             '<tr><th>名目</th><th class="num">影像（净新）</th><th class="num">文字段落</th><th>说明</th></tr>'
             f'<tr><td>拉玛人</td><td class="num">{lama_imgs}</td><td class="num">{len(LAMA_TP)}</td>'
             '<td>影像全部来自营盘腊八节、中排开秧门、石登民歌大赛、河西杯日往傩戏四类公开场合</td></tr>'
             f'<tr><td>那马人</td><td class="num zero">{nama_imgs}</td><td class="num">{len(NAMA_TP)}</td>'
             '<td>影像为零不是没搜，而是那马一侧公开图文全部无配图；三篇（L02/L04/L05）只给文字</td></tr>'
             '</table></div>')
parts.append('<p class="lead">族称说明：L02 明言「那马人是纳西族对澜沧江沿岸白族的称呼，有时也称“拉马人”或“拉玛人”」。'
             '本库行文统一用「拉玛人」，但统计上把原文自称那马的段落单列，避免把两个名目混计。</p>')

# 4 黑布帕台账
parts.append('<h2>4. 黑布帕台账（旧账未清，本轮只加证不加图）</h2>')
parts.append(f'<p class="lead">库内 errata 已建议撤回 7 条，本轮据此把黑布帕当"先证原文再入册"的硬门。'
             f'结果：<b>相关图 {len(BLACK) + len(BLACK_DUP)} 条</b>，其中<b>有原文可证形制的 0 条</b>，'
             f'故净新入册 0 幅。</p>')
parts.append('<div class="tscroll"><table><tr><th>cid</th><th>门</th><th>性质</th><th>处置</th></table>')
for r in BLACK:
    parts.append(f'<tr><td>{esc(r["cid"])}</td><td>{esc(r["family"])}</td><td>新遇深色／黑色头帕，露顶与否无原文对应</td>'
                 '<td>不入册（review.csv 记疑）</td></tr>')
parts.append(f'<tr><td>F09 组 11 帧</td><td>F09</td><td>与库内完全相同（EXACT）</td><td>不计净新</td></tr></table></div>')
parts.append('<p class="lead">唯一形制原文是 T31–T34（徐东海文，转载）：未婚不露顶、已婚露顶，红绳分两半、黑网布套、'
             '双尖簪横插、钗下挂彩珠，过门时婆婆改装；头巾 2.4 丈×1 尺、两端 3–5 个网状图案、留 2 尺长须、折 2 寸宽；'
             '并明记"可用头巾背东西"。此后任何黑布帕图，须能对上"露顶／不露顶"与"网状图案"其一，方可入册。</p>')

# 5 逐图
parts.append('<h2>5. 逐图证据（按轨分组，可离线看）</h2>')
for label, items in (('A · 兰坪（拉玛）', A), ('B · 云龙山区', B)):
    parts.append(f'<h3>{esc(label)} — {len(items)} 幅</h3>')
    cards = []
    for r in items:
        lp = Path(r['local_path'])
        p = CACHE / 'candidates' / lp.name
        img = (f'<img src="{thumb(p)}" alt="{esc(r["item_no"])}">' if p.exists()
               else '<img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt="缺图">')
        cards.append(
            f'<figure>{img}<figcaption><span class="cid">{esc(r["record_id"])} · {esc(r["item_no"])}</span>'
            f'<span class="grade">{esc(r["evidence_grade"])}</span><br>{esc(r["caption"])}'
            f'<div class="meta">{esc(r["pixel_size"])} · {esc(r["branch"])} · {esc(r["locality"])} · {esc(r["occasion"])}</div>'
            f'<div class="note">原句：{esc(r["text_ref"])}｜性别：{esc(r["gender"] or "缺")}｜年龄：{esc(r["age"] or "缺")}'
            f'<br>限：{esc(r["limits"])}</div></figcaption></figure>')
    parts.append('<div class="grid">' + ''.join(cards) + '</div>')

# 6 文字段落
parts.append('<h2>6. 逐字原文（text-passages.csv 全文）</h2>')
parts.append('<p class="lead">每条＝原文／白话转写／出处三段。原文不改词、不补字；省略处标省略号。'
             '转载或摘要级来源（L01 L03 L05 L20）已在 identification 中注明。</p>')
for label, items in (('A · 兰坪（拉玛／那马）', T_A), ('B · 云龙（山地／羊皮／黑布帕）', T_B), ('对照（不计数）', T_X)):
    parts.append(f'<h3>{esc(label)} — {len(items)} 段</h3>')
    for r in items:
        parts.append(f'<blockquote><span class="cid">{esc(r["passage_id"])}｜{esc(r["branch_scope"])}｜{esc(r["topic_tags"])}</span>'
                     f'<div class="zh">原文：{esc(r["original_text"])}</div>'
                     f'<div class="tr">译／注：{esc(r["translation"])}｜{esc(r["translation_note"])}</div>'
                     f'<div class="src">{esc(r["author"])}《{esc(r["title"])}》，{esc(r["publisher"])}，'
                     f'{esc(r["published_at"])}，{esc(r["locator"])}｜{esc(r["source_id"])}</div></blockquote>')

# 7 缺口
parts.append('<h2>7. 仍为 0 的格（下轮入口）</h2><div class="tscroll"><table>'
             '<tr><th>缺口</th><th>现状与原因</th></tr>')
for g, why in GAPS:
    parts.append(f'<tr><td>{esc(g)}</td><td>{esc(why)}</td></tr>')
parts.append('</table></div>')

# 8 门账
parts.append('<h2>8. 门账（sources.csv）</h2><div class="tscroll"><table>'
             '<tr><th>门</th><th>来源</th><th>渠道</th><th class="num">候选</th><th class="num">重图</th>'
             '<th class="num">净新</th><th class="num">文献</th><th>备注</th></tr>')
dstat = {}
for r in ded:
    d = dstat.setdefault(r['family'], {'n': 0, 'dup': 0})
    d['n'] += 1
    if r['reason'] == '重图':
        d['dup'] += 1
for r in src:
    fam = r['family_id']
    parts.append(f'<tr><td>{esc(fam)}</td><td>{esc(r["family_name"])}</td><td>{esc(r["channel"])}</td>'
                 f'<td class="num">{dstat.get(fam,{}).get("n",0)}</td><td class="num">{dstat.get(fam,{}).get("dup",0)}</td>'
                 f'<td class="num">{esc(r["net_new_images"])}</td><td class="num">{esc(r["literature_rows"])}</td>'
                 f'<td>{esc(r["notes"])}</td></tr>')
parts.append('</table></div>')

# 9 检索日志
parts.append('<h2>9. 检索与停止记录（search-log.csv）</h2><div class="tscroll"><table>'
             '<tr><th>#</th><th>轨</th><th>方式</th><th>检索／目标</th><th>状态</th>'
             '<th class="num">净新</th><th>为何停／转</th></tr>')
for r in log:
    parts.append(f'<tr><td class="num">{esc(r["seq"])}</td><td>{esc(r["route"])}</td><td>{esc(r["method"])}</td>'
                 f'<td>{esc(r["url"])}</td><td>{esc(r["public_status"])}</td><td class="num">{esc(r["net_new"])}</td>'
                 f'<td>{esc(r["stop_or_switch"])}；{esc(r["notes"])}</td></tr>')
parts.append('</table></div>')

parts.append(f'''<div class="foot">
本报告为单文件离线版：所有图片以 data: URI 内嵌，无任何外链、无字体请求、无脚本依赖（底部自检除外）。
净新 {len(ev)} 幅、文字段落 {len(tp)} 段、文献 {len(lit)} 条；strict 与 publishable 均为 0（内部研究级，未获授权）。
图片版权归原发布方（兰坪县政府网、怒江大峡谷网、云南网、云南省文旅厅、兰坪县中排乡、昆明信息港、中国大理网、德宏网等），
本报告仅作检索索引与引文核对，不转载、不再分发。图像未作任何美化或合成。
<div id="selfcheck"></div>
</div></div><script>{JS}</script></body></html>''')


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(''.join(parts), encoding='utf-8')
    kb = OUT.stat().st_size / 1024
    print(f'written {OUT}  {kb:.0f} KB  imgs={len(ev)}  tp={len(tp)}')


if __name__ == '__main__':
    main()
