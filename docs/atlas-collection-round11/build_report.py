# -*- coding: utf-8 -*-
"""生成第十一轮公开摄影展赛/摄影家作品/摄影博客白族服饰专题单文件嵌图报告与逐图映射。
运行：python3 docs/atlas-collection-round11/build_report.py
原件在忽略目录 evidence/cache/atlas-collection-round11/originals/；报告内嵌等比显示副本（非原件字节）。
"""
import base64, csv, hashlib, html, io, json
from datetime import datetime
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-round11'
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
        im.thumbnail((720, 720), Image.Resampling.LANCZOS)
        im.save(dst, 'JPEG', quality=72, optimize=True)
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
    for label, key in [('支系','branch'),('地点','locality'),('部件','parts'),('视角','view'),('穿着','wear_state'),
                       ('类别','person_or_object'),('身份/角色','role'),('场合','occasion'),('年代','era'),
                       ('年龄原注','age'),('性别原注','gender'),('婚况原注','marital_status'),('民族原注','ethnicity'),
                       ('署名','attribution'),('发布日期','published_at')]:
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
scope_br = table(scope, ['branch','name','r11_scope','net_new_images','literature_rows','strict_delta','publishable_delta','note'], ['支系','名称','本轮范围','净新图','文献行','严格','可发布','说明'])
people_cols = ['person_id','name','gender_attested','age_attested','marriage_attested','village_attested','village_basis','level','batch','project','photo_search_status','same_outfit_clue','image_binding_limit','authorization_status','source_refs']
people_table = table(people, people_cols, ['人物ID','姓名','性别原注','年龄原注','婚姻原注','村籍原注','村籍原文依据','级别','批次','项目','公开图检索结果','同人同套线索','图-人绑定边界','授权状态','出处'])
people_facts = ''.join(f'<p class="note"><b>{e(p["name"])}</b>：{e(p["attested_facts"])} ｜ 检索：{e(p["photo_search_status"])} ｜ 同人同套：{e(p["same_outfit_clue"])} ｜ 边界：{e(p["image_binding_limit"])}</p>' for p in people)

priority_html = '''
<div class="warn"><b>本轮核心结论（先看）：</b>①新发现 2023 第十届大理国际影会张孝雷《大理的白族服饰》6 幅 <b>2×2 四格正/背拼合</b>展陈作品：每幅含上下两组各一正、一背成对（共12组正/背），为历轮首次获得同套成对正/背展示，但<b>无侧视、无真人同人正/侧/背三视全身原照</b>，人物未题名、支系/村籍未原注。②观远《白子白孙·白族人像》新浪博客四专辑（2010/2018）共 269 幅净新，按专辑/分组补剑川67、鹤庆72、大理州100、洱源14、宾川7、兰坪1、云龙5；逐图仅专辑/分组题注，无姓名/年龄/婚况/村籍原注，不以外观推断。③九州摄影闵铖《白族风情》9 幅、开屏新闻2026南博（大理）国际影会3幅、网易号平念荣专题8幅、影会路德民俗现场4幅。④仍缺：婚礼双方实名新人+回门（新浪鹤庆婚礼62图位全为失效占位GIF；小红书登录墙；腾讯婚礼为视频）；丧葬（知乎反爬、网易404、云龙印象微信验证页）；具名未成年人少年男/少女与监护人同意；同人同套正/侧/背三视全身原照；新实名人物村籍。⑤严格准入0、可发布0：全部图片仅本地研究，公开页未见开放许可、人物照无肖像同意。</div>
<table><thead><tr><th>优先缺口</th><th>本轮结果</th><th>证据/止点</th></tr></thead><tbody>
<tr><td>同人同套正/侧/背全身</td><td>部分：张孝雷6幅四格正背拼合（12组正背成对）；三视全身原照仍0</td><td>图文位83–88；无侧视、人物未题名；旧库低距为帽饰拼图/白底三视不同画面，目检排除</td></tr>
<tr><td>实名人物村籍</td><td>被摄者实名/村籍净增0；新增摄影师署名：张孝雷、闵铖、平念荣、路德、乔崎、观远、常世伟等</td><td>album/展陈均无逐图人物姓名；people.tsv 9人</td></tr>
<tr><td>婚礼双方/回门</td><td>0幅</td><td>新浪《鹤庆白族婚礼》62图位全为360×360 GIF占位；小红书婚礼/回门登录墙；腾讯婚礼为视频未取帧</td></tr>
<tr><td>丧葬</td><td>0幅</td><td>知乎反爬空壳；网易转载404；微信云龙印象验证页；抖音/小红书登录墙</td></tr>
<tr><td>少年男/少女</td><td>0实名；观远专辑中可见儿童/少女肖像但原文未题名/年龄/监护人同意</td><td>不据外观推断；具名未成年人仍0</td></tr>
<tr><td>分支覆盖</td><td>剑川67、鹤庆72、大理州100、洱源14、宾川7、兰坪1、云龙5、未归支系24</td><td>仅按专辑/分组/组照题名归属；县以下村籍未注</td></tr>
</tbody></table>
'''

html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>第十一轮公开摄影展赛与摄影家作品白族服饰专题 · 单文件嵌图报告</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#fbf7ef;color:#2b241a;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif}}
header{{background:#2f3e46;color:#fdf6e9;padding:16px 18px}}
header h1{{font-size:18px;margin:0 0 6px}}
header p{{font-size:12px;margin:3px 0;color:#e8dfce}}
main{{max-width:1280px;margin:0 auto;padding:12px 14px 40px}}
h2{{font-size:16px;border-left:5px solid #b5532c;padding-left:8px;margin:22px 0 8px}}
h3{{font-size:13px;margin:14px 0 6px}}
.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin:8px 0}}
.metric{{background:#fff;border:1px solid #e5dac5;border-radius:6px;padding:8px;font-size:12px;color:#5a4b38}}
.metric b{{display:block;font-size:20px;color:#2f3e46}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}}
figure{{margin:0;background:#fff;border:1px solid #e5dac5;border-radius:6px;padding:6px}}
figure img{{width:100%;height:230px;object-fit:contain;background:#eee;border-radius:4px}}
figcaption{{font-size:10.5px;line-height:1.45;color:#3a3127;margin-top:5px;word-break:break-word;overflow-wrap:anywhere}}
.fighead{{font-size:10px;color:#6d5c46}} .fam{{color:#8a5a2b}}
.cap{{font-weight:600;margin:3px 0;word-break:break-word}}
.tag{{display:inline-block;background:#f3ece0;border-radius:3px;padding:1px 4px;margin:1px 2px 1px 0;font-size:9px;color:#5a4b38}}
.limit{{color:#5a4b38;margin-top:2px}} .src{{color:#6d5c46;margin-top:2px}}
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
<h1>第十一轮公开摄影展赛与摄影家作品白族服饰专题 · 单文件嵌图报告</h1>
<p>独立第十一轮目录 docs/atlas-collection-round11 ｜ 生成时间 {datetime.now().strftime('%Y-%m-%d %H:%M')} CST ｜ 全部图片内嵌，无外部资源</p>
<p><nav><a href="#summary">摘要</a><a href="#method">方法与基线</a><a href="#findings">缺口结果</a><a href="#people">人物登记</a><a href="#gallery">逐图图注</a><a href="#literature">文献</a><a href="#dedup">去重与排除</a><a href="#logs">检索与止点</a><a href="#handover">交接与口径</a></nav></p>
</header>
<main>
<section id="summary"><h2>一 · 摘要</h2>
<div class="metrics">
<div class="metric"><b>{n_net}</b>净新画面（唯一SHA {uniq_sha}；唯一dHash {uniq_dh}）</div>
<div class="metric"><b>{n_fam_net}</b>有净新画面的来源家族（含0新增路线共 {n_fam_all} 条）</div>
<div class="metric"><b>{n_lit}</b>文献/出处行</div>
<div class="metric"><b>{len(people)}</b>人物登记（署名摄影师/相关人物）</div>
<div class="metric"><b>{n_olddup}</b>旧库同图/同字节/旧索引去重（不计数）</div>
<div class="metric"><b>{n_scope}</b>范围/低相关/失效占位排除（不计数）</div>
<div class="metric"><b>{n_cdup}</b>候选内部重复（不计数）</div>
<div class="metric"><b>{stricts}</b>严格准入净增</div>
<div class="metric"><b>{pubs}</b>可发布净增</div>
</div>
<p class="warn">授权边界：全部照片仅本地研究；来源页未见开放可分发许可，人物照无肖像同意；严格净增0、可发布净增0。图片、页面快照、联系表、显示副本与报告均在 Git 忽略目录 evidence/cache/atlas-collection-round11/；本目录只安全文本。未推送、未联系机构、未改旧账。</p>
<p class="note">{e(offline_note)}</p>
{priority_html}
</section>
<section id="method"><h2>二 · 方法、旧库基线与口径</h2>
<p class="note">先读 docs/atlas-collection-round10 与 round3–9 的 README/evidence/dedup/search-log 口径。查重库只读重建：9,750 个旧 SHA-256、2,785 个旧 URL、7,078 个旧图 dHash（扫描12,961图像文件，dHash成功12,883；含round1–10、r7/r8 worktrees、索引build、form-pilot、主仓01-evidence及同级缓存；排除round11目录自身）。SHA-256 优先，dHash 仅作提示；旧库同图/旧索引同媒体URL/目检同画面与候选内部重复均不计数。仅公开无登录网页：未登录、未取视频帧、未绕验证码/付费/登录/403/JS壳/付费墙；未上传图片、未联系机构、未出正式图。来源原文摘录见 literature.csv；路线与止点见 search-log.csv。</p>
<p class="note">逐图规则：作者署名、展赛/原发媒体、日期、原文图注/无题注说明、人物与场合原文依据、授权状态逐图落入 evidence.csv；`age/gender/marital_status/ethnicity/branch` 只录原文/专辑题名/分组/作品题名，逐图无原注者留空并注明；不凭外观推断民族、支系、年龄、婚况或人物身份。专辑按县/地区分组只记分组层，不下推村籍。</p>
</section>
<section id="findings"><h2>三 · 优先缺口与净新分布</h2>
<p class="note">净新按来源：观远100幅86、剑川专辑59、鹤庆专辑67、上集30、下集18（合计269）；张孝雷6；闵铖9；路德4；开屏南博3；平念荣8；赵渝0（7图旧库SHA命中）；乔崎0（9图无服饰主体）；搜狐60幅0（旧库同URL+与上/下同画面）。</p>
</section>
<section id="people"><h2>四 · 人物登记（{len(people)}人）</h2>
<p class="note">逐人登记姓名、性别/年龄/婚姻/村籍原注、原文依据、身份/项目、公开图检索结果、同人同套线索、图-人绑定边界与授权状态。被摄者均无逐图实名；不据外观绑定。</p>
{people_table}
<h3>逐人原文事实</h3>
{people_facts}
</section>
<section id="gallery"><h2>五 · 逐图图注与边界（{n_net}幅）</h2>
<p class="note">按来源家族分组；每图登记原文图注（或“原文无逐图题注”说明）、署名、身份/场合依据、授权状态、边界、部件/视角/穿着与来源页/媒体URL纯文本。</p>
{''.join(sections)}
</section>
<section id="literature"><h2>六 · 文献与公开出处（{n_lit}条）</h2>
<p class="note">摄影专辑/展赛策展文/报道原文/止点说明；含原文摘录。</p>
{lit_table}
</section>
<section id="dedup"><h2>七 · 去重与排除</h2>
<p class="note">候选全量 {len(ded)}：纳入研究 {n_net} + 旧库同图/同字节/旧索引 {n_olddup} + 候选内部重复 {n_cdup} + 范围/低相关/失效占位排除 {n_scope}。SHA-256 优先，dHash 辅助提示，低距不代表同一画面（白底/深底版式、帽饰拼图、旧画面复用需目检）。</p>
<h3>7.1 候选内部重复/范围排除</h3>
{scope_table}
<h3>7.2 旧库同图/同字节/旧索引</h3>
{olddup_table}
</section>
<section id="logs"><h2>八 · 检索路线、换路与止点（{len(search)}项）</h2>
{search_table}
<h3>8.1 来源线路/家族（{len(src)}条）</h3>
{src_table}
<h3>8.2 支系范围与净新（{len(scope)}档）</h3>
{scope_br}
<h3>8.3 逐图尺寸/字节/dHash</h3>
{table(delta, ['record_id','family_id','branch','width','height','bytes','dhash','view','caption'], ['记录','家族','支系','宽','高','字节','dHash','视角','图注'])}
</section>
<section id="handover"><h2>九 · 交接、边界与复跑</h2>
<p class="warn">审核边界：①全部{n_net}图仅内部研究；来源页未见开放许可，人物照无肖像同意；严格0、可发布0。②姓名/年龄/性别/婚况/民族/支系只录原文/专辑/分组/作品题名；逐图无题注者不绑定；不以外观推断。③张孝雷6幅为2×2四格正/背拼合展陈作品（每幅上下两组各正/背；人物未题名、无侧视、非三视全身原照），不得表述为“同人正/侧/背三视全身”。④观远专辑269幅逐图仅专辑/分组题注，县以下村籍/人物姓名/年龄/婚况均未注；剑川/鹤庆/云龙/宾川/兰坪/洱源/大理分组仅按原文分组。⑤失效/止点：搜狐60幅旧库重复；新浪鹤庆婚礼62图位全为360×360 GIF占位；知乎反爬、网易转载404；微信云龙印象/白族人像60幅/省摄协名单验证页；百度安全验证；ZOL空页；小红书/抖音登录墙；色影无忌8图展陈装置低清；林添福7幅白族金婚未展示；赵渝7图旧库SHA；均未绕、未登录、未付费、未联系机构。⑥图片、页面快照、联系表与单文件报告只在忽略目录 evidence/cache/atlas-collection-round11/。</p>
<p class="note"><b>优先下一站：</b>①同人同套正/侧/背全身原照（张孝雷展陈是否有未裁切单幅原图/侧视；杨文焕全套甸南新娘装；张岳芳/杨桃应/段银开等）；②婚礼双方实名新人+回门实穿原图（鹤庆/甸南/宾川/洱源公开融媒原报道；替换失效新浪图位）；③丧葬逐图身份/授权（云龙/凤仪/萂村公开原摄影）；④具名未成年人少年男/少女与监护人同意；⑤观远专辑原摄影村落/姓名考据（仅文本线索，不据外观猜）；⑥新实名人物村籍与官方名单无登录镜像。</p>
<p class="note">复跑：python3 evidence/cache/atlas-collection-round11/build_dataset.py && python3 docs/atlas-collection-round11/build_report.py；离线验收见 verification.md。</p>
</section>
</main></body></html>'''

OUT.mkdir(parents=True, exist_ok=True)
rep = OUT / 'atlas-collection-round11-report.html'
rep.write_text(html_doc, encoding='utf-8')
print('report', rep, len(html_doc.encode('utf-8')), hashlib.sha256(rep.read_bytes()).hexdigest())
print('figs', n_net, 'unique sha', uniq_sha, 'unique dhash', uniq_dh)
