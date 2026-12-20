# -*- coding: utf-8 -*-
"""生成第九轮县市-乡镇-村公开补证单文件嵌图报告与逐图映射。
运行：python3 docs/atlas-collection-round9/build_report.py
原件在忽略目录 evidence/cache/atlas-collection-round9/originals/；报告内嵌等比显示副本（非原件字节）。
"""
import base64, csv, hashlib, html, io, json
from datetime import datetime
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-round9'
OUT = CACHE / 'report'
DISP = OUT / 'display'
DISP.mkdir(parents=True, exist_ok=True)

def rc(name):
    with (HERE / name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

ev = rc('evidence.csv'); rev = {r['cid']: r for r in rc('review.csv')}; ded = rc('dedup.csv')
lit = rc('literature.csv'); src = rc('sources.csv'); search = rc('search-log.csv')
scope = rc('branch-scope.csv'); delta = rc('image-delta.csv')
people = list(csv.DictReader((HERE / 'people.tsv').open(encoding='utf-8'), delimiter='\t'))

sha_to_cid = {d['sha256']: d['cid'] for d in ded if d.get('sha256')}
path_to_cid = {d['local_file']: d['cid'] for d in ded if d.get('local_file')}
figs = []
for i, r in enumerate(ev, 1):
    srcp = ROOT / r['local_path']
    dst = DISP / (r['record_id'] + '.jpg')
    with Image.open(srcp) as im:
        im = im.convert('RGB')
        im.thumbnail((960, 960), Image.Resampling.LANCZOS)
        im.save(dst, 'JPEG', quality=78, optimize=True)
    b = dst.read_bytes()
    with Image.open(io.BytesIO(b)) as chk:
        chk.load(); w, h = chk.size
    rr = dict(r); rr['_fig'] = i
    rr['_cid'] = sha_to_cid.get(r['sha256'], path_to_cid.get(r['local_path'], ''))
    rr['_esh'] = hashlib.sha256(b).hexdigest(); rr['_px'] = f'{w}×{h}'
    rr['_uri'] = 'data:image/jpeg;base64,' + base64.b64encode(b).decode()
    figs.append(rr)

with (HERE / 'report-image-map.csv').open('w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['figure_index','record_id','cid','family_id','caption','original_sha256','embedded_sha256','display_px','local_path','source_url'], lineterminator='\n')
    w.writeheader()
    for r in figs:
        w.writerow(dict(figure_index=r['_fig'], record_id=r['record_id'], cid=r['_cid'], family_id=r['family_id'],
                        caption=r['caption'], original_sha256=r['sha256'], embedded_sha256=r['_esh'],
                        display_px=r['_px'], local_path=r['local_path'], source_url=r['source_url']))

e = html.escape

def card(r):
    tags = []
    for label, key in [('支系','branch'),('地点','locality'),('部件','parts'),('视角','view'),('状态','wear_state'),
                       ('类别','person_or_object'),('身份/角色','role'),('场合','occasion'),('年代','era'),
                       ('年龄原注','age'),('性别原注','gender'),('婚况原注','marital_status'),('民族原注','ethnicity')]:
        v = r.get(key, '')
        if v: tags.append(f'<span class="tag">{label}：{e(v)}</span>')
    return f'''<figure id="fig-{r['_fig']}">
<img src="{r['_uri']}" alt="{e(r['caption'])}">
<figcaption>
<div class="fighead"><b>图 {r['_fig']:03d}</b> <code>{e(r['record_id'])}</code> <span class="fam">{e(r['family_id'])}</span></div>
<div class="cap">{e(r['caption'])}</div>
<div class="meta">{' '.join(tags)}</div>
<div class="limit"><b>依据：</b>{e(r['identity_basis'])}</div>
<div class="limit"><b>授权：</b>{e(r['rights'])}</div>
<div class="limit"><b>边界：</b>{e(r['limits'])}</div>
<div class="src">来源页（纯文本）：<span class="url">{e(r['source_url'])}</span>{' ｜ 媒体：<span class="url">'+e(r['source_media_url'])+'</span>' if r.get('source_media_url') else ''}</div>
</figcaption></figure>'''

fam_names = {r['family_id']: r['family_name'] for r in src}
fam_notes = {r['family_id']: r['notes'] for r in src}
fams = []
for r in figs:
    if r['family_id'] not in fams: fams.append(r['family_id'])
sections = []
for fid in fams:
    rows = [r for r in figs if r['family_id'] == fid]
    sections.append(f'''<section id="fam-{e(fid)}">
<h2>{e(fam_names.get(fid, fid))} <small>{len(rows)} 图</small></h2>
<p class="famnote">{e(fam_notes.get(fid, ''))}</p>
<div class="grid">{''.join(card(r) for r in rows)}</div></section>''')

def table(rows, cols, headers, cls=''):
    h = f'<table class="{cls}"><thead><tr>' + ''.join(f'<th>{e(x)}</th>' for x in headers) + '</tr></thead><tbody>'
    for r in rows:
        h += '<tr>' + ''.join(f'<td>{e(str(r.get(c, "")))}</td>' for c in cols) + '</tr>'
    return h + '</tbody></table>'

n_net = len(ev); n_fam_net = len(set(r['family_id'] for r in ev)); n_fam_all = len(src); n_lit = len(lit)
n_olddup = sum(1 for r in ded if r['decision'] == 'excluded-dup-old')
n_scope = sum(1 for r in ded if r['decision'] == 'excluded-scope')
n_cdup = sum(1 for r in ded if r['decision'] == 'excluded-dup-candidate')
stricts = sum(int(r['strict_delta']) for r in ev); pubs = sum(int(r['publishable_delta']) for r in ev)
uniq_sha = len(set(r['sha256'] for r in ev)); uniq_dh = len(set(r['sha_dhash'] for r in ev))

offline_note = '离线验收未运行或未通过，见 verification.md。'
oqa = CACHE / 'offline-qa.json'
if oqa.exists():
    try:
        q = json.loads(oqa.read_text()); c = q['checks'][0]
        offline_note = (f"离线验收：空目录副本、断网并禁用缓存；视口1280/390下解码 {c['decoded']}/{c['images']} 幅，"
                        f"全部 data:image 内嵌，外部链接 {c['externalLinks']}、外部资源 {c['externalResources']}、无横向溢出（详见 verification.md）。")
    except Exception:
        offline_note = '离线验收文件存在但未解析。'

olddup_rows = [d for d in ded if d['decision'] == 'excluded-dup-old']
olddup_table = table(olddup_rows, ['cid','family','sha256','nearest_old_dhash_distance','decision','reason'], ['候选','家族','SHA-256','旧库dHash最近','决定','说明'])
scope_rows = [d for d in ded if d['decision'] not in ('new-research','excluded-dup-old')]
scope_table = table(scope_rows, ['cid','family','reason','decision'], ['候选','家族','说明','决定'])
lit_table = table(lit, ['record_id','author','title','publisher','published_at','source_url','quote'], ['编号','作者/机构','题名','出版/站点','日期','URL（纯文本）','原文摘录'])
search_table = table(search, ['seq','route','public_status','candidates_or_pages','net_new','stop_or_switch','notes'], ['#','路线','公开状态','候选/页','净增','换路/止点','备注'])
src_table = table(src, ['family_id','family_name','channel','net_new_images','dedup_old_or_alias','literature_rows','strict','publishable','notes'], ['家族','名称','通道','净新图','旧图/去重','文献行','严格','可发布','备注'])
scope_br = table(scope, ['branch','name','r9_scope','net_new_images','literature_rows','strict_delta','publishable_delta','note'], ['支系','名称','本轮范围','净新图','文献行','严格','可发布','说明'])
people_table = table(people, list(people[0].keys()), ['人物ID','姓名','性别原注','年龄原注','婚姻原注','村籍原注','原注事实','图-人绑定边界'])
extra_table = table([{'k': k, 'v': v} for k, v in {
    '候选总数': len(ded), '纳入研究(净新画面)': n_net, '旧库同图/同字节去重': n_olddup, '候选内部重复': n_cdup,
    '范围/低相关/下载失败排除': n_scope, '未归支系': sum(1 for r in ev if not r['branch']), '归支系': sum(1 for r in ev if r['branch']),
    '严格净增': stricts, '可发布净增': pubs, '文献行': n_lit, '来源路线/家族': n_fam_all,
    '旧库基线': '7,482 SHA / 2,027 URL / 5,031 dHash（扫描10,149图像文件）'}.items()], ['k', 'v'], ['口径','数值'])
rev_new = [r for r in rev.values() if r['decision'] == 'new-research']
review_table = table(rev_new, ['cid','decision','age_attested','gender_attested','marital_attested','ethnicity_attested','branch_attested','review_note'], ['候选','决定','年龄原注','性别原注','婚况原注','民族原注','支系归属','复核备注'])
delta_table = table(delta, ['record_id','width','height','bytes','dhash','caption'], ['记录ID','宽','高','字节','dHash','图注'])

priority_html = '''
<h3>1) 凤羽（洱源·凤羽镇起凤村 / 凤羽古镇）净新9</h3>
<p class="note">①<b>洱源县人民政府网转洱源发布 2026-05-29《洱源凤羽举办白族传统栽秧节》</b>：8图取6新（2幅现代便装采访对象排除）；原文“5月25日，凤羽镇起凤村迎来了一年一度的栽秧节……起凤村的男女老少身着白族服饰，从村里起旗出发，一路敲锣打鼓，穿村过巷，来到水田边”，含秧官/背秧苗/舞台/近景/田间插秧/六名同装妇女合影；村寨级补证，无逐图独立题注。②<b>新华网 2026-07-31《云南：暑期入境游持续升温》</b>：8图中仅凤羽古镇2图入（图注原文“7月29日，以色列游客在云南省大理白族自治州洱源县凤羽古镇挑选白族手工饰品。新华网发（罗新才 摄）”及“了解国画”）；其余6图为文山普者黑/红河蒙自范围外排除。③<b>大理日报 2026-08-12《竹鞭翻飞处 青春正相遇》</b>：1新，图注“美国大学生在学习白族霸王鞭”，地点洱源县凤羽古镇，图/文罗新才、李雪梅、罗琳、尹斌。</p>
<h3>2) 宾川·萂村（服饰与童帽）净新35</h3>
<p class="note">①<b>宾川县融媒体中心 2026-04-29《【非遗宾川·萂村拾韵】一袭华服载文脉 一针一线绣乡愁——萂村白族服饰》</b>（图文/《萂村——非物质文化文献档案》）：28图取21新，含群像2、白底多视合成（正/背/3-4侧）与单幅、男装正背多视、童装多视、平铺部件（领褂/围腰/裤/花边）、天子节盛装妇女与童车、织布老人、绣花背扇、五件童帽拼图。②<b>宾川县融媒体中心 2025-08-19《萂村白族童帽：时光里的成长诗》</b>（图文/张义红）：21图取14新，含原图说明“宾川萂村天子节上穿戴民族服饰的白族小女孩”（性别原注女，年龄未注）、“萂村天子节，一位父亲带着孩子参加接天子活动”，以及鸡罩帽/百天帽/虎头帽、小牌坊帽/女孩凤凰帽人台正侧背多角度、大牌坊帽、已婚女子凉帽；1幅童帽侧脸与旧库round2/public/hat-rgb-004.png同画面排除。</p>
<h3>3) 剑川·石宝山歌会（沙溪）净新9</h3>
<p class="note"><b>云南日报-云新闻 2025-09-21《图集丨千年白族歌城再启幕，剑川石宝山万人踏歌欢唱》</b>：页面提示“未发布文章，仅支持48小时预览”；11图位中10有效取9新（1幅观众席现代便装为主排除）；含舞台群像、彩旗人群、对歌/弹龙头三弦、老人群像、少年/儿童舞台表演群像等，逐图无独立题注；引文“周边各县的白族群众聚集石宝山，万人纵情欢歌”。</p>
<h3>4) 大理市上关/双廊净新13</h3>
<p class="note">①<b>大理融媒/大理新闻网 2026-03-24《刘茂菲：好一朵美丽的“上关花”》</b>：上关镇兆邑村工作室12图取8新（1与round8 dlrm-shida-01同字节旧图、上关花logo、奖牌、缝纫机场景排除）；含整理服装、人台/挂衣盛装、2019“绣梦中国·风花雪月”发布会资料图、模特、接待握手、三名妇女刺绣；正文述刘茂菲1975年生、丈夫李文飞为兆邑村白族服饰制作世家第四代、学徒刘绪书/李家润，逐图未注姓名。②<b>腾讯新闻·大理融媒 2026-08-22《把非遗装进行囊，把生活留在双廊~》</b>：12图取5新（白族扎染服饰秀模特群像、扎染服饰摊主与游客、穿蓝白扎染服饰女性、白族刺绣绣片、手工饰品）；大理文旅同稿嵌mmbiz占位，改走腾讯同源公开页；正文述“模特身着蓝白交织的扎染华服，从魁星阁广场缓步而来”。</p>
<h3>5) 洱源·乔后镇白族手工布鞋净新7</h3>
<p class="note"><b>云南日报-云新闻 2026-07-20《我们村里有绝活丨大理乔后：守艺六十三载 一布一鞋皆民俗》</b>：页面提示“未发布文章，仅支持48小时预览”；8图位取7新（1幅loading占位失败）；含陈寿辉（79岁）与儿子陈燕飞（52岁）四代白族手工制鞋，猫头鞋/猪头鞋、布鞋陈列、儿童试鞋、手持红童鞋；逐图无独立图注，不据外观绑定父子；年龄/关系仅见文本。</p>
<h3>6) 鹤庆（甸南/草海新华村/黄龙潭）净新6</h3>
<p class="note">①<b>鹤庆县人民政府网 2020-04-30《匠心、技艺、情怀，惊艳时光的甸南刺绣》</b>（图片：杨立新）：6图取3新（2幅与旧库索引缩略同画面dHash0、1幅与主仓dn-c-a0ea8bc2a0.jpg同照片裁切排除）；含化龙村手持刺绣童帽女性、童帽陈列、龙纹童帽特写。②<b>鹤庆县人民政府网 2024-05-31《甸南刺绣》</b>：1新，围桌刺绣五名妇女群像。③<b>大理日报 2026-05-06《缤纷假日 乐享时光》</b>：2图取1新，黄龙潭花墙前四名白族传统服饰女性（图注“身着白族传统服饰”；寸春蕾摄）。④<b>中国社会科学网 2026-03-04《走进大理鹤庆新华村白族婚礼现场》</b>：3图取1新（2旧库同字节）；新华村（草海镇）白族婚礼帮辈/亲友群像，新闻文本补“新娘摘下红蓝配色流苏少女帽，换上沉稳棕色帽子”的婚礼服饰身份更迭线索。⑤<b>大理日报 2026-08-08 火把节专题</b>：周城段群像1新、海东段舞台盛装2新（其余火堆/夜景/航拍/其他民族/现代便装排除）。</p>
<h3>7) 州域通用层与南博会净新2</h3>
<p class="note"><b>云南网 2025-06-24《白族服饰闪耀南博会时装周》</b>：2025-06-23“丝路云裳·南博时装周”大理州专场2图均新（走秀、模特合影）；无逐图注；正文述白族服饰“戴包头、系围腰、穿前襟短后襟长的长袖窄内衫，外穿领褂，下着直筒裤”。</p>
<h3>8) 少年男/少女、婚礼双方、回门、丧葬、老年同人同套与旧缺口</h3>
<p class="note">①<b>少年男/少女</b>：本轮获宾川萂村天子节“白族小女孩”原图（图注明确，女性/年龄未注）与父亲带孩子参加接天子活动图（性/年龄未注）；剑川石宝山歌会舞台含少年/儿童表演群像（未注姓名年龄/监护）；仍无具名未成年人同人正/侧/背与监护人肖像同意。②<b>婚礼双方/回门</b>：中国社会科学网新华村婚礼仅得帮辈群像1新；美篇2026-11-01高斌/杨显银公开婚礼正文明确“新娘一身红裙，新郎西装笔挺”，非白族传统服饰主体，范围排除；宾川融媒2025-11-20流水席22图位为宴席/备菜/菜品/现代礼服，无白族传统服饰主体，0净新；回门仍仅文本线索（round8）。③<b>丧葬</b>：本轮未获净新图；宾川萂村丧葬旧图维持round8止点。④<b>老年同人同套正/侧/背</b>：鹤庆县政府2020化龙村手持童帽女性、宾川萂村2026织布老人、乔后陈寿辉（79岁）/陈燕飞（52岁）均仅单帧且未逐图绑定；人台/离体帽具多角度（童帽正/侧/背）不构成“老年同人同套正/侧/背”。⑤<b>旧缺口止点</b>：邓川（仅《洱源县民族宗教志》目录“20世纪60年代邓川地区白族少女头饰”付费未取、CNKI摘要、小红书龙王会登录页）、六合/中江（六合公开服饰为彝族白依人火草衣，非白族；中江仅地名人口）、阿石寨（仅旧图/地名/百科文本）、喜洲本村（新华网2025-10-28稿为建筑/美食/甲马/扎染体验，无服饰穿戴主体；搜狐蝴蝶会图加密不可取）、黑布帕（多平台仅文本/旧图；2026-01-30云龙稿10图全旧库同字节）均0净新，按规则记止点换路线。</p>
<h3>9) 微信/登录/JS壳/付费止点</h3>
<p class="note">微信“龙珠尖尖帽/三河村喜鹊装/辛屯围裙/拉玛人服饰图鉴/云南非遗隆阳刺绣”等返回验证页；学习强国“尖尖帽/村T”为JS壳；小红书“邓川龙王会/绕三灵”为登录/社交墙；史志库/CNKI付费；鹤庆县政府2025-07-27合作社稿仅2178字节JS壳；云南网2025-12-24长新完小、大理文旅2026-07-08挖色王丽美、云南网2026-05-19洱源夫妇、云南网2026-04-24三月街、大理文旅2026-08-23双廊均嵌微信mmbiz图床返回140×140占位不可引用（双廊改走腾讯同源页成功）；搜狐蝴蝶会data-src加密token；文旅新闻大博展讯本地抓取失败；均按规则停止未绕、未登录、未付费、未联外。</p>
'''

html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>第九轮县市-乡镇-村公开补证 · 单文件嵌图报告</title>
<style>
*{{box-sizing:border-box}}
body{{font-family:-apple-system,"PingFang SC","Songti SC",serif;margin:0;background:#f6f1e7;color:#2f2a24;line-height:1.55;max-width:100%;overflow-x:hidden;overflow-wrap:anywhere;word-break:break-word}}
header{{padding:28px 22px;background:#24506b;color:#f4fbff}}
header h1{{margin:0 0 6px;font-size:26px}} header p{{margin:2px 0;font-size:13px;opacity:.92}}
main{{max-width:1280px;width:100%;margin:0 auto;padding:18px}}
section,.panel{{background:#fffdf7;border:1px solid #e4d9c4;border-radius:8px;padding:16px;margin:14px 0;max-width:100%;overflow:hidden}}
h2{{margin:0 0 8px;font-size:20px;color:#1f4760;border-bottom:1px solid #eadfca;padding-bottom:6px}}
h2 small{{font-weight:400;color:#7c6c56;font-size:12px}}
h3{{margin:14px 0 6px;font-size:15px;color:#24506b}}
.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:10px 0}}
.metric{{background:#fbf6eb;border:1px solid #e4d9c4;border-radius:8px;padding:10px}}
.metric b{{display:block;font-size:24px;color:#24506b}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px;min-width:0}}
figure{{margin:0;background:#fff;border:1px solid #e7dcc8;border-radius:6px;overflow:hidden;display:flex;flex-direction:column;min-width:0}}
figure img{{width:100%;height:220px;object-fit:contain;background:#f3efe6;display:block}}
figcaption{{padding:8px;font-size:11px;line-height:1.45}}
.fighead{{font-size:11px;color:#1f4760;word-break:break-all}}
.cap{{font-size:12px;margin:4px 0;color:#2f2a24}}
.meta{{margin:3px 0}} .tag{{display:inline-block;background:#eef2e9;border-radius:4px;padding:1px 5px;margin:1px 3px 1px 0;font-size:10px;color:#40523a}}
.limit{{color:#6a5a45;margin-top:3px;font-size:10.5px}}
.src{{color:#87775f;font-size:10px;word-break:break-all;margin-top:3px}}
.url{{font-family:ui-monospace,Menlo,monospace;font-size:9.5px;color:#6d5c46}}
table{{border-collapse:collapse;width:100%;table-layout:fixed;font-size:11px;margin:8px 0}}
th,td{{border:1px solid #e0d5c1;padding:4px 5px;vertical-align:top;text-align:left;word-break:break-all;overflow-wrap:anywhere}}
th{{background:#f0e7d6}}
nav a{{color:#ffe9c8;margin-right:10px;font-size:12px}}
.note{{font-size:12px;color:#5a4b38}} .warn{{background:#fff1e6;border-left:4px solid #b5532c;padding:8px 10px;font-size:12px}}
code{{font-family:ui-monospace,Menlo,monospace;font-size:10px;color:#6d5c46}}
.famnote{{font-size:12px;color:#6a5a45;margin:4px 0 10px}}
@media(max-width:640px){{.grid{{grid-template-columns:1fr}} figure img{{height:240px}} table{{font-size:10px}}}}
</style></head><body>
<header>
<h1>第九轮县市-乡镇-村公开补证 · 单文件嵌图报告</h1>
<p>独立第九轮目录 docs/atlas-collection-round9 ｜ 生成时间 {datetime.now().strftime('%Y-%m-%d %H:%M')} CST ｜ 全部图片内嵌，无外部资源</p>
<p><nav><a href="#summary">摘要</a><a href="#method">方法与基线</a><a href="#findings">优先支系与缺口</a><a href="#gallery">逐图图注</a><a href="#literature">文献</a><a href="#dedup">去重与排除</a><a href="#logs">检索与止点</a><a href="#handover">交接断点</a></nav></p>
</header>
<main>
<section id="summary"><h2>一 · 摘要</h2>
<div class="metrics">
<div class="metric"><b>{n_net}</b>净新画面（唯一SHA {uniq_sha}；唯一dHash {uniq_dh}）</div>
<div class="metric"><b>{n_fam_net}</b>有净新画面的来源家族（含0新增路线共 {n_fam_all} 条）</div>
<div class="metric"><b>{n_lit}</b>文献/出处行</div>
<div class="metric"><b>{n_olddup}</b>旧库同图/同字节/同画面去重（不计数）</div>
<div class="metric"><b>{n_scope}</b>范围/低相关/下载失败排除（不计数）</div>
<div class="metric"><b>{n_cdup}</b>候选内部重复（不计数）</div>
<div class="metric"><b>{stricts}</b>严格准入净增</div>
<div class="metric"><b>{pubs}</b>可发布净增</div>
</div>
<div class="warn"><b>口径：</b>本轮 {n_net} 幅全部为内部研究级（internal-only），未取得摄影再分发许可与肖像同意，严格与可发布净增均为 0；不创建正式验收记录、不改旧账。人物姓名、年龄、性别、婚姻、民族、支系只录原注或报道明文；不以外观推断；不将报道主题/正文语境强行绑定到无逐图题注的个人。仅公开网页：未登录、不取视频帧、不绕验证码/付费/登录限制、未联系任何机构、未上传图片、未出正式图。原件、页面快照、联系表与图报均在 Git 忽略目录 evidence/cache/atlas-collection-round9/，本目录仅提交安全文本。</div>
<p class="note">构成（净新84）：宾川35（萂村白族服饰21+萂村童帽14）；大理上关/双廊13（刘茂菲8+双廊5）；洱源凤羽9；剑川石宝山/沙溪9；洱源乔后7；鹤庆甸南4；大理州通用2（南博会时装周）；大理海东2；鹤庆县1；鹤庆甸北/草海新华村1；大理周城1。</p>
</section>
<section id="method"><h2>二 · 方法、基线与去重</h2>
<p class="note">以全部既有 docs/cache（round1–8、r7 worktree、r8 siblings archive/texts/overseas、atlas-evidence-index build、atlas-form-pilot、主仓 01-evidence 及同级缓存）只读重建查重库：<b>7,482 个旧 SHA-256、2,027 个来源/媒体 URL、5,031 个旧图 64 位 dHash</b>（扫描 10,149 个图像文件）。本轮下载 {len(ded)} 个候选文件逐图计算 SHA-256 与 64 位 dHash；先查完整 SHA 命中，再列 dHash 最近距离；≤6 或人工怀疑者逐对原图并排目检。结果：{n_net} 纳入研究、{n_olddup} 旧库同图/同字节/同画面、{n_cdup} 候选内部重复、{n_scope} 范围/低相关/下载失败排除；纳入图 SHA 与 dHash 均唯一。</p>
<p class="note"><b>去重与换路：</b>①云南网/学习强国2026-01-30云龙山地白族服饰10图全部SHA命中旧库→0净新，只补文本；②大理日报2026-05-07赏非遗1图与旧库索引缩略同画面（dHash0目检）→排除；③鹤庆县政府2020甸南刺绣2图旧库同画面+1图与主仓dn-c-a0ea8bc2a0.jpg同照片裁切目检→排除；④宾川童帽1图与旧库round2/public/hat-rgb-004.png同画面目检→排除；⑤大理日报2025-06-11伦敦稿2图与round6同字节、社会科学网婚礼2图与旧库同字节、刘茂菲页1图与round8 dlrm-shida-01同字节；⑥白底多视合成8/11/12/14/17/19虽dHash彼此/旧库低距（灰白底结构相似），经并排目检确认服装/配色/版式不同，均纳入；⑦微信mmbiz 140×140占位、学习强国JS壳、小红书登录、史志库付费均停止未绕，双廊改走腾讯同源页成功。</p>
<p class="note"><b>视觉复核：</b>全部候选按来源生成联系表（忽略目录 qa/contact-*.jpg）过眼；旧画面/疑似重复逐对并排目检（qa/pairs-borderline.jpg、qa/pair-heqing2020-06.jpg）；纳入图逐图核对原文图注/段落位置与摄影署名。所有图片仅本地研究，不公开上传。</p>
</section>
<section id="findings"><h2>三 · 优先支系、人物主题与旧缺口</h2>
{priority_html}
</section>
<section id="gallery"><h2>四 · 逐图图注与来源（{n_net} 幅）</h2>
<p class="note">每图列记录 ID、来源家族、图注、支系/地点/部件/视角/状态/类别/角色/场合/年代/年龄性别婚况民族原注、依据、授权与边界、来源页与媒体地址（纯文本）。原件在忽略目录；此处为等比显示副本，逐图原件/内嵌哈希见 report-image-map.csv。</p>
{''.join(sections)}
</section>
<section id="literature"><h2>五 · 文献与公开出处（{n_lit} 条）</h2>
{lit_table}
</section>
<section id="dedup"><h2>六 · 去重、旧图命中与排除</h2>
<p class="note">全部候选 {len(ded)} 条：净新研究 {n_net}，旧库同图/同字节/旧画面 {n_olddup}，候选内部重复 {n_cdup}，范围/低相关/下载失败排除 {n_scope}。</p>
<h3>旧库同图/同字节/旧画面清单（{n_olddup} 条）</h3>
{olddup_table}
<h3>范围/低相关/候选内部重复清单（{n_scope + n_cdup} 条）</h3>
{scope_table}
<h3>来源家族汇总</h3>
{src_table}
<h3>口径汇总</h3>
{extra_table}
<h3>支系范围与净增（36档）</h3>
{scope_br}
<h3>纳入图逐图复核（年龄/性别/婚况/民族/支系原注）</h3>
{review_table}
<h3>纳入图尺寸/哈希（与 image-delta.csv 对应）</h3>
{delta_table}
<h3>人物原注与图-人绑定边界</h3>
{people_table}
</section>
<section id="logs"><h2>七 · 检索、换路与止点</h2>
{search_table}
</section>
<section id="handover"><h2>八 · 交接断点与未获净新</h2>
<p class="note"><b>严格与可发布：</b>0 / 0。全部来源未见可分发许可；人物照无肖像同意；微信验证页/学习强国JS壳/小红书登录/史志库付费/微信图床占位/搜狐加密图均按规则停止；未出正式图、未创建正式验收记录、未改旧账。</p>
<p class="note"><b>本轮所填：</b>凤羽镇起凤村村寨级栽秧节6图+凤羽古镇2+美国大学生霸王鞭1；宾川萂村白族服饰21（白底多视合成/平铺部件/群像/童帽/背扇/织布）+童帽14（白族小女孩原图注/天子节父子/人台正侧背/凉帽）；剑川石宝山歌会9；上关镇兆邑村刘茂菲工作室8（含2019发布资料图）；双廊2026非遗展示5（扎染服饰秀/摊主/绣片/饰品）；洱源乔后布鞋7（陈寿辉79/陈燕飞52，猫头鞋/猪头鞋）；鹤庆甸南4、鹤庆黄龙潭1、草海新华村婚礼帮辈1；周城/海东火把节3；南博会时装周2。</p>
<p class="note"><b>未获/止点：</b>①邓川镇、六合/中江（六合公开为彝族白依人火草衣）、保山阿石寨、喜洲本村、云龙黑布帕仍0净新（见 search-log.csv 与 branch-scope.csv）；②婚礼双方实名新人+回门实穿图0（美篇现代礼服排除；宾川流水席无白族传统服饰；新华村仅帮辈群像）；③丧葬0净新；④老年同人同套正/侧/背全身0（仅单人/人台/离体多角度）；⑤具名未成年人少年男/少女同人正侧背与监护人同意0；⑥微信龙珠尖尖帽/三河喜鹊装/辛屯围裙/拉玛服饰图鉴/兰坪/隆阳西山片白族刺绣等止于验证页/JS壳/登录/付费。</p>
<div class="warn"><b>离线核验：</b>{e(offline_note)} 原件 SHA-256、内嵌显示副本 SHA-256 与逐图映射见 report-image-map.csv；图片、联系表、页面快照与报告 HTML 均在 Git 忽略目录，仅安全文本入本地提交，不推送。</div>
</section>
</main></body></html>'''

outp = OUT / 'atlas-collection-round9-report.html'
outp.write_text(html_doc, encoding='utf-8')
print('report', outp, outp.stat().st_size, 'bytes; figures', len(figs))
print('report sha256', hashlib.sha256(outp.read_bytes()).hexdigest())
