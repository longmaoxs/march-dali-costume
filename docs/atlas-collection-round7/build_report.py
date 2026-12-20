# -*- coding: utf-8 -*-
"""生成第七轮博物馆/高校数字馆藏/公开图录白族服饰单文件嵌图报告与逐图映射。
运行：python3 docs/atlas-collection-round7/build_report.py
原件在忽略目录 evidence/cache/atlas-collection-round7/；报告内嵌等比显示副本（非原件字节）。
"""
import base64, csv, hashlib, html, io, json
from datetime import datetime
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT/'evidence'/'cache'/'atlas-collection-round7'
OUT = CACHE/'report'; DISP = OUT/'display'; DISP.mkdir(parents=True, exist_ok=True)

def rc(name):
    with (HERE/name).open(encoding='utf-8') as f: return list(csv.DictReader(f))
ev = rc('evidence.csv'); rev = {r['cid']: r for r in rc('review.csv')}; ded = rc('dedup.csv'); lit = rc('literature.csv'); src = rc('sources.csv')
search = rc('search-log.csv'); scope = rc('branch-scope.csv'); mr = {r['record_id']: r for r in rc('museum-records.csv')}
people = list(csv.DictReader((HERE/'people.tsv').open(encoding='utf-8'), delimiter='\t'))
sha_to_cid = {d['sha256']: d['cid'] for d in ded if d.get('sha256')}

figs = []
for i, r in enumerate(ev, 1):
    srcp = ROOT/r['local_path']; dst = DISP/(r['record_id']+'.jpg')
    with Image.open(srcp) as im:
        im = im.convert('RGB'); im.thumbnail((960,960), Image.Resampling.LANCZOS); im.save(dst, 'JPEG', quality=78, optimize=True)
    b = dst.read_bytes()
    with Image.open(io.BytesIO(b)) as chk:
        chk.load(); w, h = chk.size
    rr = dict(r); rr['_fig']=i; rr['_cid']=sha_to_cid.get(r['sha256'],''); rr['_esh']=hashlib.sha256(b).hexdigest(); rr['_px']=f'{w}×{h}'
    rr['_uri']='data:image/jpeg;base64,'+base64.b64encode(b).decode()
    figs.append(rr)

with (HERE/'report-image-map.csv').open('w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['figure_index','record_id','cid','family_id','caption','original_sha256','embedded_sha256','display_px','local_path','source_url'], lineterminator='\n'); w.writeheader()
    for r in figs:
        w.writerow(dict(figure_index=r['_fig'], record_id=r['record_id'], cid=r['_cid'], family_id=r['family_id'], caption=r['caption'],
                        original_sha256=r['sha256'], embedded_sha256=r['_esh'], display_px=r['_px'], local_path=r['local_path'], source_url=r['source_url']))

e = html.escape
def card(r):
    tags = []
    for label, key in [('支系','branch'),('地点','locality'),('部件','parts'),('视角','view'),('状态','wear_state'),('类别','kind'),('人物/器物','person_or_object'),('场合','occasion'),('年代','era'),('年龄原注','age'),('性别原注','gender'),('婚况原注','marital_status')]:
        v = r.get(key, '')
        if v: tags.append(f'<span class="tag">{label}：{e(v)}</span>')
    m = mr.get(r['record_id'], {})
    mrow = ''.join(f'<div class="limit"><b>{e(k)}：</b>{e(m.get(mk,""))}</div>' for k, mk in [('馆藏号','accession_no'),('馆卡原文','card_text_original'),('使用地','use_place'),('年代（卡片）','era'),('材质','material'),('尺寸','dimensions')]) if m else ''
    return f'''<figure id="fig-{r['_fig']}">
<img src="{r['_uri']}" alt="{e(r['caption'])}">
<figcaption>
<div class="fighead"><b>图 {r['_fig']:03d}</b> <code>{e(r['record_id'])}</code> <span class="fam">{e(r['family_id'])}</span></div>
<div class="cap">{e(r['caption'])}</div>
<div class="meta">{' '.join(tags)}</div>
<div class="limit"><b>机构/页面：</b>{e(m.get('institution',''))} ｜ {e(m.get('page_type',''))}</div>
{mrow}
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
    h = f'<table class="{cls}"><thead><tr>'+''.join(f'<th>{e(x)}</th>' for x in headers)+'</tr></thead><tbody>'
    for r in rows:
        h += '<tr>'+''.join(f'<td>{e(str(r.get(c, "")))}</td>' for c in cols)+'</tr>'
    return h+'</tbody></table>'

n_net = len(ev); n_fam_net = len(set(r['family_id'] for r in ev)); n_fam_all = len(src); n_lit = len(lit)
n_olddup = sum(1 for r in ded if r['decision']=='excluded-dup-old'); n_scope = sum(1 for r in ded if r['decision']=='excluded-scope'); n_cdup = sum(1 for r in ded if r['decision']=='excluded-dup-candidate')
stricts = sum(int(r['strict_delta']) for r in ev); pubs = sum(int(r['publishable_delta']) for r in ev)
uniq_sha = len(set(r['sha256'] for r in ev)); uniq_dh = len(set(r['sha_dhash'] for r in ev))
mrs = list(mr.values())
n_acc = sum(1 for r in mrs if '未标' in r.get('accession_no','') or not r.get('accession_no'))
n_dim = sum(1 for r in mrs if r.get('dimensions','') and '未标' not in r.get('dimensions',''))
n_mat = sum(1 for r in mrs if r.get('material','') and '未标' not in r.get('material',''))
offline_note = '离线验收未运行或未通过，见 verification.md。'
oqa = CACHE/'offline-qa.json'
if oqa.exists():
    try:
        q = json.loads(oqa.read_text()); c = q['checks'][0]
        offline_note = f"离线验收：空目录副本、断网并禁用缓存；视口1280/390下解码 {c['decoded']}/{c['images']} 幅，全部 data:image 内嵌，外部链接 {c['externalLinks']}、外部资源 {c['externalResources']}、无横向溢出（详见 verification.md）。"
    except Exception: offline_note = '离线验收文件存在但未解析。'
olddup_rows = [d for d in ded if d['decision']=='excluded-dup-old']
olddup_table = table(olddup_rows, ['cid','family','sha256','nearest_old_dhash_distance','decision','reason'], ['候选','家族','SHA-256','旧库dHash最近','决定','说明'])
scope_rows = [d for d in ded if d['decision'] not in ('new-research','excluded-dup-old','excluded-dup-candidate')]
lit_table = table(lit, ['record_id','author','title','publisher','published_at','source_url','quote'], ['编号','作者/机构','题名','出版/站点','日期','URL（纯文本）','原文摘录'])
search_table = table(search, ['seq','route','public_status','candidates_or_pages','net_new','stop_or_switch','notes'], ['#','路线','公开状态','候选/页','净增','换路/止点','备注'])
src_table = table(src, ['family_id','family_name','channel','net_new_images','dedup_old_or_alias','literature_rows','strict','publishable','notes'], ['家族','名称','通道','净新图','旧图/去重','文献行','严格','可发布','备注'])
scope_table = table(scope, ['branch','name','r7_scope','net_new_images','note'], ['支系','名称','本轮范围','净新图','说明'])
people_table = table(people, list(people[0].keys()), ['人物ID','姓名','性别原注','年龄原注','婚姻原注','村籍原注','原注事实','图-人绑定边界'])
mr_table = table(mrs, ['record_id','institution','page_type','accession_no','item_title','use_place','era','material','dimensions','source_url'], ['记录ID','机构','页面类型','馆藏号','名称','使用地','年代','材质','尺寸','URL（纯文本）'])
extra_table = table([{'k':k,'v':v} for k,v in {
 '候选总数':len(ded),'纳入研究(净新画面)':n_net,'旧库同图/同画面去重':n_olddup,'候选内部重复':n_cdup,'范围/低相关排除':n_scope,
 '独立藏品详情页':sum(1 for r in mrs if '详情页' in r['page_type']),'馆藏解读文章藏品配图':sum(1 for r in mrs if '馆藏解读' in r['page_type']),
 '馆方专栏配图':sum(1 for r in mrs if '专栏' in r['page_type']),'展览预告展品配图':sum(1 for r in mrs if '展览预告' in r['page_type']),
 '公开馆藏号未标':n_acc,'公开材质未标':len(mrs)-n_mat,'公开尺寸未标':len(mrs)-n_dim,
 '未归支系':sum(1 for r in ev if not r['branch']),'归支系':sum(1 for r in ev if r['branch']),
 '严格净增':stricts,'可发布净增':pubs,'文献行':n_lit,'来源路线':n_fam_all}.items()], ['k','v'], ['口径','数值'])

html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>第七轮博物馆/高校数字馆藏/公开图录白族服饰采集 · 单文件嵌图报告</title>
<style>
*{{box-sizing:border-box}}
body{{font-family:-apple-system,"PingFang SC","Songti SC",serif;margin:0;background:#f6f1e7;color:#2f2a24;line-height:1.55;max-width:100%;overflow-x:hidden;overflow-wrap:anywhere;word-break:break-word}}
header{{padding:28px 22px;background:#24506b;color:#f4fbff}}
header h1{{margin:0 0 6px;font-size:26px}} header p{{margin:2px 0;font-size:13px;opacity:.92}}
main{{max-width:1280px;width:100%;margin:0 auto;padding:18px}}
section,.panel{{background:#fffdf7;border:1px solid #e4d9c4;border-radius:8px;padding:16px;margin:14px 0;max-width:100%;overflow:hidden}}
h2{{margin:0 0 8px;font-size:20px;color:#1f4760;border-bottom:1px solid #eadfca;padding-bottom:6px}}
h2 small{{font-weight:400;color:#7c6c56;font-size:12px}}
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
@media(max-width:640px){{.grid{{grid-template-columns:1fr}} figure img{{height:240px}} table{{font-size:10px}}}}
</style></head><body>
<header>
<h1>第七轮博物馆/高校数字馆藏/公开图录白族服饰采集 · 单文件嵌图报告</h1>
<p>独立第七轮目录 docs/atlas-collection-round7 ｜ 生成时间 {datetime.now().strftime('%Y-%m-%d %H:%M')} CST ｜ 全部图片内嵌，无外部资源</p>
<p><nav><a href="#summary">摘要</a><a href="#method">方法与基线</a><a href="#records">馆藏著录字段</a><a href="#gallery">逐图图注</a><a href="#sources">机构与页面类型</a><a href="#literature">文献</a><a href="#dedup">去重与排除</a><a href="#logs">检索与止点</a><a href="#handover">交接断点</a></nav></p>
</header>
<main>
<section id="summary"><h2>一 · 摘要</h2>
<div class="metrics">
<div class="metric"><b>{n_net}</b>净新画面（唯一SHA {uniq_sha}；唯一dHash {uniq_dh}）</div>
<div class="metric"><b>{n_fam_net}</b>有净新画面的来源家族（共核 {n_fam_all} 家）</div>
<div class="metric"><b>{n_lit}</b>文献/公开出处行</div>
<div class="metric"><b>{n_olddup}</b>旧库同图/同画面去重（不计数）</div>
<div class="metric"><b>{n_scope}</b>范围/低相关排除（不计数）</div>
<div class="metric"><b>{n_cdup}</b>候选内部重复（不计数）</div>
<div class="metric"><b>{stricts}</b>严格准入净增</div>
<div class="metric"><b>{pubs}</b>可发布净增</div>
</div>
<div class="warn"><b>口径：</b>本轮 {n_net} 幅全部为内部研究级（internal-only），未取得可分发许可与肖像同意，严格与可发布净增均为 0；不创建正式验收记录、不改动旧账。所有人物/模特年龄、性别、婚姻、民族、支系只记原注或原文；未据外观推断身份。仅公开网页：未登录、未取视频帧、未绕验证码/付费/登录限制、未联系任何机构、未上传图片、未出正式图。</div>
<p class="note"><b>馆藏字段核查结论：</b>公开页未刊馆藏号 {n_acc}/{len(mrs)}；未列材质 {len(mrs)-n_mat}/{len(mrs)}；未列尺寸 {len(mrs)-n_dim}/{len(mrs)}。四馆中仅云南民族博物馆馆藏精品详情给出民族/使用地/材质（部分尺寸）、云南省博物馆官网给出年代与规格、大理州博物馆专栏与2020云南省博物馆展讯给出型名与形制说明；高校数字馆藏（北服民族服饰博物馆维护/404、央民民族博物馆无白族页、云大人类学博物馆无公开藏品库）与公开图录（山西博物院《中国少数民族服饰艺术》无白族服饰条目）本轮均 0 净新。</p>
<p class="note"><b>构成：</b>云南省博物馆官网4（白族女子套装/绣花背被/绣花香包/扎染）；云南省博物馆公众号2020白族服饰精品展10；云南民族博物馆馆藏精品4（勒墨人女服/中老年女服/扎染布/绕山灵女服列表）；云南民族博物馆2025五朵金花民族美学6（围腰/金花帽/男性衬衣领褂包头/扎染/银五须/银扭丝手镯）；大理州博物馆白族服饰专栏10（裹背/童帽/绚丽白族服饰3+周城新郎新娘服7）。</p>
</section>
<section id="method"><h2>二 · 方法、基线与去重</h2>
<p class="note">以全部既有 docs/cache（含轮1–6、索引 build、form-pilot、主仓 01-evidence 与 jinhua lane build）重建查重库：6,202 个旧 SHA-256、1,718 个来源/媒体 URL、3,918 个旧图 64 位 dHash（扫描 7,323 个图像文件）。本轮候选 82 个文件逐图计算 SHA-256 与 dHash；先查完整 SHA 命中，再列 dHash 最近距离，≤6 或人工怀疑者一律原图并排目检；旧库命中以字节或像面对读确认。本轮 34 净新、14 旧库同图/同画面、1 候选内部重复、33 范围/低相关排除；纳入图 SHA 与 dHash 均唯一。</p>
<p class="note"><b>换路与止点：</b>①北服民族服饰博物馆官网处于“系统维护中”，collection/search 路由 404，检索索引虽见白族藏品条目但页面不可达，未绕、未取图；②央民民族博物馆虚拟展“南方民族传统服饰”15 族无白族，2026“衣无语、绎大千”展页无白族逐件说明；③云南大学伍马瑶人类学博物馆无公开在线藏品库，《藏品图集》（2006）仅见馆藏书目/非官方网盘；④大理市博物馆无独立可访问官网/藏品库（dlsbwg.com 702、dlsbwg.cn/.net 无关域名）；⑤公开图录《中国少数民族服饰艺术》82 页全读无白族服饰条目（白族仅节日简表）；⑥中国民族博物馆藏品集萃不在指定范围，不取图；⑦Google Arts & Culture 云南省博物馆 3 条白族资产连接超时，未引未读正文；⑧红河州博物馆微信小微展厅返回验证页，未绕；⑨大理州博物馆历年白族服饰精品展巡展展讯为展讯非单件藏品页，且同批展品巡展/旧库重复，不取图；⑩大理州博物馆“大博微课堂”纹样长图为 10 幅图文海报分栏，非独立藏品照，仅记文献。</p>
<p class="note"><b>云南民族博物馆访问说明：</b>其 HTTPS 证书已于 2025-07-02 过期、HTTP 被 ICP 拦截；本轮以正常浏览器界面仅确认证书警告后读取公开页（未登录、未绕验证码/付费/登录限制），详情页/列表页字段与图片均已如实登记；该站公开页未刊馆藏号/年代，图片多为 410×410 透明底；5317 列表页可见但详情页 404，仅取列表缩略图并在 limits 注明。</p>
<p class="note"><b>视觉复核：</b>全部候选按来源生成联系表（含 65/63 专栏、134 长图、白族文化展厅、2020 展讯、云南民族博物馆图文、云南省博物馆官网 4 图）；高风险旧画面（dHash≤8 或人工怀疑）逐对并排复核并生成 qa/dup_pairs.jpg、qa/dlzbwg63_vs_old.jpg、qa/borderline.jpg；联系表在忽略目录 qa/。</p>
</section>
<section id="records"><h2>三 · 博物馆著录字段（馆藏号/馆卡原文/使用地/年代/材质/尺寸/来源URL）</h2>
<p class="note">逐图记录见 museum-records.csv（34 行×13 列）。下表为紧凑视图；完整馆卡原文见 CSV 与逐图卡片。</p>
{mr_table}
</section>
<section id="gallery"><h2>四 · 逐图图注与来源（{n_net} 幅）</h2>
<p class="note">每图列记录ID、来源家族、图注、支系/地点/部件/视角/状态/类别/人物器物/场合/年代/年龄性别婚况原注、机构与页面类型、馆藏号/馆卡原文/使用地/年代/材质/尺寸、依据、授权与边界、来源页与媒体地址（纯文本）。原件在忽略目录；此处为等比显示副本，逐图原件/内嵌哈希见 report-image-map.csv。</p>
{''.join(sections)}
</section>
<section id="sources"><h2>五 · 来源家族、机构与公开页类型（{n_fam_all} 条）</h2>
{src_table}
</section>
<section id="literature"><h2>六 · 文献与公开出处（{n_lit} 条）</h2>
{lit_table}
</section>
<section id="dedup"><h2>七 · 去重、旧图命中与排除</h2>
<p class="note">全部候选 {len(ded)} 条：净新研究 {n_net}，旧库同图/同画面去重 {n_olddup}，候选内部重复 {n_cdup}，范围/低相关排除 {n_scope}。</p>
<h3>旧库同图/同画面命中清单（{n_olddup} 条）</h3>
{olddup_table}
<h3>口径汇总</h3>
{extra_table}
<h3>支系范围与净增</h3>
{scope_table}
<h3>人物原注</h3>
{people_table}
</section>
<section id="logs"><h2>八 · 检索、换路与止点</h2>
{search_table}
</section>
<section id="handover"><h2>九 · 交接断点与未获净新</h2>
<p class="note"><b>严格与可发布：</b>0 / 0。全部来源未见可分发许可；人物/展陈模特照无肖像同意；博物馆官网/公众号图文未逐件授权；高校/图录/平台路线未获可核藏品页；未出正式图。</p>
<p class="note"><b>本轮所填：</b>净新34幅：云南省博物馆官网4；云南省博物馆公众号2020展讯10（周城新娘单人/海东2/绕三灵女+男/洱源腊坪全身/宾川半身/大理坝区/上关2）；云南民族博物馆馆藏精品4（4104/4105/4738/5317）；云南民族博物馆2025五朵金花6（围腰/金花帽/男装/扎染/银五须/银扭丝手镯）；大理州博物馆专栏10（裹背/童帽/绚丽白族服饰+周城7）。覆盖支系/档：大理州18、周城8、海东2、上关2、洱源腊坪1、宾川1、兰坪1、大理市1。</p>
<p class="note"><b>未获/止点：</b>①四馆公开页均未刊馆藏号（0/34）；②北服民族服饰博物馆官网维护/404，白族女花鞋/黑平绒刺绣拼布钱纹背扇等索引条目无法取原图与馆藏号；③央民民族博物馆无白族服饰藏品页；④云南大学伍马瑶人类学博物馆无公开在线藏品库；⑤大理市博物馆无独立可访问官网/藏品库；⑥公开图录《中国少数民族服饰艺术》无白族服饰条目；⑦Google Arts & Culture 云南省博物馆3条白族资产连接超时；⑧红河州博物馆微信小微展厅验证页；⑨大理州博物馆历年巡展展讯为展讯非单件藏品页；⑩严格/可发布仍为0。</p>
<div class="warn"><b>离线核验：</b>{e(offline_note)} 原件 SHA-256、内嵌显示副本 SHA-256 与逐图映射见 report-image-map.csv；图片、联系表、页面快照与报告 HTML 均在 Git 忽略目录，仅安全文本入本地提交。</div>
</section>
</main></body></html>'''
outp = OUT/'atlas-collection-round7-report.html'
outp.write_text(html_doc, encoding='utf-8')
print('report', outp, outp.stat().st_size, 'bytes; figures', len(figs))
print('report sha256', hashlib.sha256(outp.read_bytes()).hexdigest())
