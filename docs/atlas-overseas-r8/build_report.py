# -*- coding: utf-8 -*-
"""生成海外开放馆藏第八轮单文件嵌图报告与逐图映射。
运行（工作区根目录）：python3 docs/atlas-overseas-r8/build_report.py
原件在忽略目录 evidence/cache/atlas-overseas-r8/originals/；报告内嵌等比显示副本（非原件字节）。
"""
import base64, csv, hashlib, html, io, json
from collections import Counter, OrderedDict
from datetime import datetime
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-overseas-r8'
OUT = CACHE / 'report'
DISP = OUT / 'display'
DISP.mkdir(parents=True, exist_ok=True)

def rc(name):
    with (HERE / name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

ev = rc('evidence.csv')
rev = {r['cid']: r for r in rc('review.csv')}
ded = rc('dedup.csv')
lit = rc('literature.csv')
src = rc('sources.csv')
search = rc('search-log.csv')
scope = rc('branch-scope.csv')
delta = rc('image-delta.csv')
people = list(csv.DictReader((HERE / 'people.tsv').open(encoding='utf-8'), delimiter='\t'))
pubs = rc('publishable-candidates.csv')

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
    rr = dict(r)
    rr['_fig'] = i
    rr['_cid'] = r.get('cid') or sha_to_cid.get(r['sha256'], path_to_cid.get(r['local_path'], ''))
    rr['_esh'] = hashlib.sha256(b).hexdigest()
    rr['_px'] = f'{w}×{h}'
    rr['_uri'] = 'data:image/jpeg;base64,' + base64.b64encode(b).decode()
    figs.append(rr)

map_cols = ['figure_index','record_id','cid','family_id','caption','original_sha256','embedded_sha256','display_px','local_path','source_url']
with (HERE / 'report-image-map.csv').open('w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=map_cols, lineterminator='\n'); w.writeheader()
    for r in figs:
        w.writerow(dict(figure_index=r['_fig'], record_id=r['record_id'], cid=r['_cid'], family_id=r['family_id'],
                        caption=r['caption'], original_sha256=r['sha256'], embedded_sha256=r['_esh'],
                        display_px=r['_px'], local_path=r['local_path'], source_url=r['source_url']))

e = html.escape

def card(r):
    tags = []
    for label, key in [('机构','institution'),('馆藏/编号','collection_id'),('摄影者','photographer'),('年代','date_created'),
                       ('分类','kind'),('支系','branch'),('地点','locality'),('部件','parts'),('视角','view'),
                       ('性别原注','gender'),('年龄原注','age'),('婚况原注','marital_status'),('民族原注','ethnicity_attested'),
                       ('许可','license'),('许可类别','license_class'),('可发布候选','publishable_delta'),('严格','strict_delta'),
                       ('肖像复核','portrait_review')]:
        v = r.get(key, '')
        if v:
            if key == 'publishable_delta':
                v = '是（许可证+出处达标；非最终发布批准）' if v == '1' else '否（仅研究）'
            if key == 'branch' and not v:
                v = '未归支系（空）'
            tags.append(f'<span class="tag">{label}：{e(v)}</span>')
    return f'''<figure id="fig-{r['_fig']}">
<img src="{r['_uri']}" alt="{e(r['caption'])}">
<figcaption>
<div class="fighead"><b>图 {r['_fig']:03d}</b> <code>{e(r['record_id'])}</code> <span class="fam">{e(r['cid'])}</span></div>
<div class="cap">{e(r['caption'])}</div>
<div class="meta">{' '.join(tags)}</div>
<div class="limit"><b>原图注：</b>{e(r['original_caption'][:420])}</div>
<div class="limit"><b>许可依据：</b>{e(r['license_basis'][:420])}</div>
<div class="limit"><b>署名：</b>{e(r['attribution'][:260])}</div>
<div class="limit"><b>边界：</b>{e(r['limits'][:420])}</div>
<div class="src">来源页（纯文本）：<span class="url">{e(r['source_url'])}</span> ｜ 媒体：<span class="url">{e(r['source_media_url'])}</span> ｜ 原件：<span class="url">{e(r['local_path'])}</span>（{e(r['pixel_size'])}，{e(r['bytes'])} 字节，SHA-256 {e(r['sha256'])}）</div>
</figcaption></figure>'''

fam_names = {r['family_id']: r['family_name'] for r in src}
fam_notes = {r['family_id']: r['notes'] for r in src}
fams = []
for r in figs:
    if r['family_id'] not in fams:
        fams.append(r['family_id'])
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

n_net = len(ev)
n_fam_net = len(set(r['family_id'] for r in ev))
n_fam_all = len(src)
n_lit = len(lit)
n_olddup = sum(1 for r in ded if r['decision'] == 'excluded-dup-old')
n_scope = sum(1 for r in ded if r['decision'] == 'excluded-scope')
n_cdup = sum(1 for r in ded if r['decision'] == 'excluded-dup-candidate')
stricts = sum(int(r['strict_delta']) for r in ev)
pubs_n = sum(int(r['publishable_delta']) for r in ev)
research_n = n_net - pubs_n
uniq_sha = len(set(r['sha256'] for r in ev))
uniq_dh = len(set(r['sha_dhash'] for r in ev))
portrait_counts = Counter(r['portrait_review'] for r in ev)
lic_counts = Counter(r['license'] for r in ev)
kind_counts = Counter(r['kind'] for r in ev)

# license summary table
lic_rows = []
for lic, n in lic_counts.most_common():
    sub = [r for r in ev if r['license'] == lic]
    pub = sum(1 for r in sub if r['publishable_delta'] == '1')
    lclass = ', '.join(sorted(set(r['license_class'] for r in sub)))
    insts = ', '.join(sorted(set(r['institution'].split('（')[0].split(' / ')[0] for r in sub)))
    lic_rows.append({'license': lic, 'count': n, 'license_class': lclass, 'publishable': pub, 'institutions': insts})
lic_table = table(lic_rows, ['license','count','license_class','publishable','institutions'], ['许可（来源标注）','图数','license_class','可发布候选','机构'])

# publishable candidate table (abbreviated basis)
pub_rows = []
for r in ev:
    if r['publishable_delta'] == '1':
        pub_rows.append({'record_id': r['record_id'], 'cid': r['cid'], 'institution': r['institution'].split('（')[0],
                         'license': r['license'], 'portrait_review': r['portrait_review'],
                         'license_basis': r['license_basis'][:220]})
pub_table = table(pub_rows, ['record_id','cid','institution','license','portrait_review','license_basis'], ['记录ID','候选','机构','许可','肖像复核','许可依据（节选，完整见 publishable-candidates.csv / evidence.csv）'])
research_rows = []
for r in ev:
    if r['publishable_delta'] == '0':
        research_rows.append({'record_id': r['record_id'], 'cid': r['cid'], 'institution': r['institution'].split('（')[0],
                              'license': r['license'], 'limits': r['limits'][:260]})
research_table = table(research_rows, ['record_id','cid','institution','license','limits'], ['记录ID','候选','机构','许可','仅研究原因/边界'])

olddup_rows = [d for d in ded if d['decision'] in ('excluded-dup-old','excluded-dup-candidate')]
olddup_table = table(olddup_rows, ['cid','family','decision','nearest_old_dhash_distance','nearest_old_file','reason'], ['候选','家族','决定','旧库dHash最近','最近旧文件','说明'])
scope_rows = [d for d in ded if d['decision'] == 'excluded-scope']
scope_table = table(scope_rows, ['cid','family','width','height','nearest_old_dhash_distance','reason'], ['候选','家族','宽','高','旧库dHash最近','排除说明'])
lit_table = table(lit, ['record_id','author','title','publisher','published_at','source_url','quote'], ['编号','作者/机构','题名','出版/站点','日期','URL（纯文本）','原文摘录'])
search_table = table(search, ['seq','route','public_status','candidates_or_pages','net_new','stop_or_switch','notes'], ['#','路线','公开状态','候选/页','净增','换路/止点','备注'])
src_table = table(src, ['family_id','family_name','channel','net_new_images','dedup_old_or_alias','literature_rows','strict','publishable','license_summary','notes'], ['家族','名称','通道','净新图','旧图/去重','文献行','严格','可发布','许可摘要','备注'])
scope_br = table(scope, ['branch','name','r8_scope','net_new_images','literature_rows','strict_delta','publishable_delta','note'], ['支系','名称','本轮范围','净新图','文献行','严格','可发布','说明'])
people_table = table(people, list(people[0].keys()), ['人物ID','姓名','角色','性别原注','年龄原注','原注事实','图-人绑定边界'])
dedup_table = table(ded, ['cid','family','decision','include','width','height','sha256','nearest_old_dhash_distance','reason'], ['候选','家族','决定','纳入','宽','高','SHA-256','旧库dHash最近','说明'])

offline_note = '离线验收未运行或未通过，见 verification.md。'
oqa = CACHE / 'offline-qa.json'
if oqa.exists():
    try:
        q = json.loads(oqa.read_text())
        c = q['checks'][0]
        offline_note = (f"离线验收：空目录副本、断网并禁用缓存；视口 1280/390 下解码 {c['decoded']}/{c['images']} 幅，"
                        f"全部 data:image 内嵌，外部链接 {c['externalLinks']}、外部资源 {c['externalResources']}、无横向溢出（详见 verification.md）。")
    except Exception:
        offline_note = '离线验收文件存在但未解析。'

extra_table = table([{'k': k, 'v': v} for k, v in OrderedDict([
    ('候选总行（dedup）', len(ded)), ('净新画面（纳入）', n_net), ('唯一 SHA-256', uniq_sha), ('唯一 dHash', uniq_dh),
    ('旧库同图/同字节去重', n_olddup), ('候选内部重复/别名', n_cdup), ('范围/低相关排除', n_scope),
    ('可发布候选（许可+出处达标）', pubs_n), ('仅研究（NC/ND/全权利/出处弱）', research_n),
    ('严格准入净增', stricts), ('文献行', n_lit), ('来源家族', n_fam_all),
    ('旧库基线', '7,028 SHA / 1,924 URL / 4,585 图像 dHash（扫描 11,075 图像文件）')]).items()], ['k','v'], ['口径','数值'])

html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>海外开放馆藏第八轮 · 白族/大理/云南民族服饰历史影像与图录 · 单文件嵌图报告</title>
<style>
*{{box-sizing:border-box}}
body{{font-family:-apple-system,"PingFang SC","Songti SC",serif;margin:0;background:#f6f1e7;color:#2f2a24;line-height:1.55;max-width:100%;overflow-x:hidden;overflow-wrap:anywhere;word-break:break-word}}
header{{padding:28px 22px;background:#24506b;color:#f4fbff}}
header h1{{margin:0 0 6px;font-size:25px}} header p{{margin:2px 0;font-size:13px;opacity:.92}}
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
figure img{{width:100%;height:230px;object-fit:contain;background:#f3efe6;display:block}}
figcaption{{padding:8px;font-size:11px;line-height:1.45}}
.fighead{{font-size:11px;color:#1f4760;word-break:break-all}}
.cap{{font-size:12px;margin:4px 0;color:#2f2a24}}
.meta{{margin:3px 0}} .tag{{display:inline-block;background:#eef2e9;border-radius:4px;padding:1px 5px;margin:1px 3px 1px 0;font-size:10px;color:#40523a}}
.limit{{color:#6a5a45;margin-top:3px;font-size:10.5px}}
.src{{color:#87775f;font-size:10px;word-break:break-all;margin-top:3px}}
.url{{font-family:ui-monospace,Menlo,monospace;font-size:9.5px;color:#6d5c46;word-break:break-all}}
table{{border-collapse:collapse;width:100%;table-layout:fixed;font-size:10.5px;margin:8px 0}}
th,td{{border:1px solid #e0d5c1;padding:4px 5px;vertical-align:top;text-align:left;word-break:break-all;overflow-wrap:anywhere}}
th{{background:#f0e7d6}}
nav a{{color:#ffe9c8;margin-right:10px;font-size:12px}}
.note{{font-size:12px;color:#5a4b38}} .warn{{background:#fff1e6;border-left:4px solid #b5532c;padding:8px 10px;font-size:12px;margin:8px 0}}
.ok{{background:#eef6ee;border-left:4px solid #3d7a4a;padding:8px 10px;font-size:12px;margin:8px 0}}
code{{font-family:ui-monospace,Menlo,monospace;font-size:10px;color:#6d5c46}}
.famnote{{font-size:12px;color:#6a5a45;margin:4px 0 10px}}
@media(max-width:640px){{.grid{{grid-template-columns:1fr}} figure img{{height:250px}} table{{font-size:9.5px}} header h1{{font-size:20px}}}}
</style></head><body>
<header>
<h1>海外开放馆藏第八轮 · 白族/大理/云南民族服饰历史影像与图录 · 单文件嵌图报告</h1>
<p>独立工作区 docs/atlas-overseas-r8 ｜ 生成时间 {datetime.now().strftime('%Y-%m-%d %H:%M')} CST ｜ 全部图片 data:image 内嵌，无外部资源/外链</p>
<p><nav><a href="#summary">摘要</a><a href="#license">许可发现</a><a href="#publishable">可发布候选</a><a href="#research">仅研究</a><a href="#gallery">逐图图注</a><a href="#literature">文献与出处</a><a href="#dedup">去重与排除</a><a href="#logs">检索与止点</a><a href="#tables">来源/支系/人物</a></nav></p>
</header>
<main>
<section id="summary"><h2>一 · 摘要</h2>
<div class="metrics">
<div class="metric"><b>{n_net}</b>净新画面（唯一SHA {uniq_sha}；唯一dHash {uniq_dh}）</div>
<div class="metric"><b>{n_fam_net}</b>有净新画面的来源家族（共核 {n_fam_all} 条）</div>
<div class="metric"><b>{pubs_n}</b>可发布候选（PD/CC0/CC BY/CC BY-SA + 可核出处）</div>
<div class="metric"><b>{research_n}</b>仅研究（NC/ND、保留所有权利、出处弱）</div>
<div class="metric"><b>{n_lit}</b>文献/出处行</div>
<div class="metric"><b>{n_olddup}</b>旧库同图去重（不计数）</div>
<div class="metric"><b>{n_cdup}</b>候选内部别名/重复</div>
<div class="metric"><b>{n_scope}</b>范围/低相关排除</div>
<div class="metric"><b>{stricts}</b>严格准入净增</div>
</div>
<div class="warn"><b>口径与严格/可发布单列：</b>本轮 {n_net} 幅净新均来自公开无登录海外/开放数字馆藏（Wikimedia Commons、Wellcome Collection、Historical Photographs of China/University of Bristol、Europeana/SMVK），逐幅保留最高公开分辨率原始响应字节并重算 SHA-256。严格准入净增 <b>0</b>：未建立独立严格审核记录，亦无同人同套正/侧/背与支系级实证链，不把研究/许可候选升格为严格。可发布候选 <b>{pubs_n}</b> 幅为“明确 PD/CC0/CC BY/CC BY-SA（或 PDM）+ 馆藏/文件页出处链可核”单列；其中 <b>{portrait_counts.get('modern-identifiable-portrait-personality-rights-pending',0)}</b> 幅为现代可辨识人像（含/不含 Commons Personality rights warning），许可虽达标，仍须按 00-standards/06 与 ONLINE-SOURCING 做肖像/人格权复核或 ghost 化后方可实际发布；仅研究 <b>{research_n}</b> 幅（HPC CC BY-NC-ND 10、哈佛燕京 all rights reserved 1、Shaping 2005 出处链弱 1）不列入可发布候选。未推送、未联系机构、未登录、未绕限制。</div>
{offline_note and '<div class="ok"><b>离线验收：</b>' + e(offline_note) + '</div>'}
<p class="note">构成：历史图录/明信片/历史照片/插图 55 幅（Commons 历史 26、Wellcome 图册/插图/照片 18、HPC 历史 11）；博物馆/服饰藏品照 6 幅（Musée du quai Branly 展陈 1、SMVK 平铺藏品 5）；现代白族/大理开放照片 31 幅（Bai 2010 六帧、Rod Waddington 十一帧、gill_penney 四帧、其他十帧）。无白族专属历史照片新发现：Wellcome 云南图册无 Minjia/白族图版（“Bai Sharen”=白沙人，非白族；L0020857 白猓猓为彝族支系）；HPC 唯一 Dali/Baizu 命中 Hv08-130 为碧云寺建筑且哈佛燕京保留所有权利，已范围排除。</p>
</section>
<section id="license"><h2>二 · 许可发现（逐图 license_basis 见 evidence.csv / 卡片）</h2>
<p class="note">Commons：58 幅入选图逐文件读取 extmetadata（LicenseShortName/LicenseUrl/Artist/Credit）；历史 PD 模板（PD-US-expired、PD-1996、PD-Japan-oldphoto、PD-Art PD-China-1996、PD-scan PD-China-1996、PD China/US/old、PD-self）与现代 CC BY / CC BY-SA / CC0 并行。Wellcome：Catalogue API work JSON 与 IIIF 许可字段核得 17 幅 CC BY 4.0 + 1 幅 Public Domain Mark（V0041387，F.W. Carey 底片 halftone）。SMVK/Europeana：5 件 edmRights=CC0 1.0、webResourceEdmRights=CC BY 4.0，按最保守 CC BY 4.0 署名列候选。HPC/University of Bristol：条款页明示 CC BY-NC-ND 4.0（非商用/禁演绎）→ 全部仅研究；哈佛燕京 Pickens Hv43-209 明示 all rights reserved → 仅研究。Commons 的 Market day in Shaping 2005 虽标 CC BY 2.5，但页面“Assumed own work / No machine-readable author provided”，出处链弱，保守列仅研究。</p>
{lic_table}
<p class="note">kind 分布：{e(', '.join(f'{k}={v}' for k,v in kind_counts.most_common()))}；portrait_review 分布：{e(', '.join(f'{k}={v}' for k,v in portrait_counts.most_common()))}。</p>
</section>
<section id="publishable"><h2>三 · 可发布候选（{pubs_n} 幅；许可 + 出处达标，非最终发布批准）</h2>
<p class="note">单列依据：① 明确 PD/CC0/CC BY/CC BY-SA/PDM；② 馆藏/文件页/API/IIIF 元数据可核，原件响应字节与 SHA-256 落盘一致；③ 许可依据原文写入 evidence.csv、publishable-candidates.csv 与本报告卡片。现代可辨识人像（{portrait_counts.get('modern-identifiable-portrait-personality-rights-pending',0)} 幅）仍须肖像/人格权复核；无人物/历史图录/藏品（{pubs_n - portrait_counts.get('modern-identifiable-portrait-personality-rights-pending',0)} 幅）无现代肖像障碍。完整字段见 <span class="url">docs/atlas-overseas-r8/publishable-candidates.csv</span>。</p>
{pub_table}
</section>
<section id="research"><h2>四 · 仅研究（{research_n} 幅；不列入可发布候选）</h2>
{research_table}
</section>
{''.join(sections)}
<section id="literature"><h2>文献与公开出处（{n_lit} 行，AC8-L- 稳定编号）</h2>
{lit_table}
</section>
<section id="dedup"><h2>去重与排除（{len(ded)} 行候选全量）</h2>
<p class="note">旧库基线：7,028 个 SHA-256 / 1,924 个 URL / 4,585 个图像 dHash（扫描 11,075 图像文件，含 round3–6 与同级缓存、旧索引 build、主仓）。入选 92 幅唯一 SHA/dHash；旧库同字节命中 0。旧同图 1：Wellcome L0031314（Madeng，旧索引 OS-K01/AX-438775… 已收 800×653 副本，dHash 0）+ 其 Commons 副本。候选内部别名 1：Wellcome L0031303 的 Commons 副本。范围排除 10：旧索引已排除地图 L0031302、HPC Hv08-130 建筑/全权利、HPC FC01-02 域外、FC01-17 驮具、Baiyi/白彝存疑、Nguoi bach 越南/PS、背身清塘、过暗、便装、Dali 540 日常等。FC01-08 dHash 5 命中旧联系表网格图 jiuhe-contact.jpg，人工并排排除。</p>
{extra_table}
<h3>旧库同图 / 候选别名</h3>{olddup_table}
<h3>范围/低相关排除</h3>{scope_table}
<h3>候选全量（dedup.csv）</h3>{dedup_table}
</section>
<section id="logs"><h2>检索路线、换路与止点（{len(search)} 项）</h2>
{search_table}
</section>
<section id="tables"><h2>来源家族 / 支系范围 / 人物署名</h2>
<h3>来源家族 sources.csv</h3>{src_table}
<h3>支系范围 branch-scope.csv</h3>{scope_br}
<h3>人物与摄影/采集者 people.tsv</h3>{people_table}
<h3>逐图增量 image-delta.csv</h3>{table(delta, ['record_id','width','height','bytes','dhash','kind','status','publishable_delta','caption'], ['记录ID','宽','高','字节','dHash','类别','状态','可发布','图注'])}
</section>
<section id="handover"><h2>交接与核验</h2>
<p class="note">交付文本：README.md / evidence.csv / image-delta.csv / dedup.csv / review.csv / sources.csv / literature.csv / search-log.csv / branch-scope.csv / people.tsv / publishable-candidates.csv / report-image-map.csv / offline-qa.json / handover.md / verification.md / build_report.py。图片原件、页面/API/IIIF 快照、联系表、显示副本与单文件报告仅在 Git 忽略目录 evidence/cache/atlas-overseas-r8/。复跑：<code>python3 docs/atlas-overseas-r8/build_report.py</code>，随后按 verification.md 运行离线脚本。</p>
<p class="note">止点：Internet Archive 超时；Library of Congress 403；Gallica 403；Flickr 超时；Te Papa 超时；Auckland Museum 403；Harvard/Michigan/Yale 403；British Museum 超时；AIC 403；Met 410；Finland Finna 403/图像 401；HPC Tali/Dali 搜索子串污染；Wellcome 图册无白族/Minjia 图版；未联系机构、未登录、未绕限制。</p>
</section>
</main></body></html>'''

report_path = OUT / 'atlas-overseas-r8-report.html'
report_path.write_text(html_doc, encoding='utf-8')
print('report', report_path, len(html_doc.encode('utf-8')), hashlib.sha256(html_doc.encode('utf-8')).hexdigest())
print('figs', len(figs), 'publishable', pubs_n, 'research', research_n)
