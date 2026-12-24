# -*- coding: utf-8 -*-
"""生成 docs/atlas-bookplates 单文件嵌图报告与逐图映射。
运行：python3 docs/atlas-bookplates/build_report.py
原件在忽略目录 evidence/cache/atlas-bookplates/originals/；报告内嵌等比显示副本（非原件字节）。
"""
import base64, csv, hashlib, html, io, json
from datetime import datetime
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-bookplates'
OUT = CACHE / 'report'
DISP = OUT / 'display'
DISP.mkdir(parents=True, exist_ok=True)

def rc(name):
    with (HERE / name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

ev = rc('evidence.csv')
ded = rc('dedup.csv')
rev = {r['cid']: r for r in rc('review.csv')}
lit = rc('literature.csv')
src = rc('sources.csv')
search = rc('search-log.csv')
scope = rc('branch-scope.csv')
delta = rc('image-delta.csv')
records = {r['record_id']: r for r in rc('bookplates-records.csv')}
blocked = rc('blocked-urls-retry.csv')
summary = json.loads((CACHE / 'dataset_summary.json').read_text())

sha_to_cid = {d['sha256']: d['cid'] for d in ded if d.get('sha256') and d.get('include') == 'yes'}
path_to_cid = {d['local_file']: d['cid'] for d in ded if d.get('local_file') and d.get('include') == 'yes'}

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
    rr['_cid'] = sha_to_cid.get(r['sha256'], path_to_cid.get(r['local_path'], ''))
    rr['_esh'] = hashlib.sha256(b).hexdigest()
    rr['_px'] = f'{w}×{h}'
    rr['_uri'] = 'data:image/jpeg;base64,' + base64.b64encode(b).decode()
    rr['_rec'] = records.get(r['record_id'], {})
    figs.append(rr)

with (HERE / 'report-image-map.csv').open('w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['figure_index','record_id','cid','family_id','caption','page_or_plate','original_sha256','embedded_sha256','display_px','local_path','source_url','source_media_url'], lineterminator='\n')
    w.writeheader()
    for r in figs:
        w.writerow(dict(figure_index=r['_fig'], record_id=r['record_id'], cid=r['_cid'], family_id=r['family_id'],
                        caption=r['caption'], page_or_plate=r['locator'], original_sha256=r['sha256'],
                        embedded_sha256=r['_esh'], display_px=r['_px'], local_path=r['local_path'],
                        source_url=r['source_url'], source_media_url=r['source_media_url']))

e = html.escape

def card(r):
    rec = r['_rec']
    tags = []
    for label, key in [('支系', 'branch'), ('地点', 'locality'), ('出版年', 'published_at'),
                       ('类别', 'kind'), ('部件', 'parts'), ('视角', 'view'), ('状态', 'wear_state'),
                       ('角色', 'role'), ('场合', 'occasion')]:
        v = r.get(key, '')
        if v:
            tags.append(f'<span class="tag">{label}：{e(v)}</span>')
    return f'''<figure id="fig-{r['_fig']}">
<img src="{r['_uri']}" alt="{e(r['caption'])}">
<figcaption>
<div class="fighead"><b>图 {r['_fig']:03d}</b> <code>{e(r['record_id'])}</code> <span class="fam">{e(r['family_id'])}</span></div>
<div class="cap">{e(r['caption'])}</div>
<div class="meta">{' '.join(tags)}</div>
<div class="limit"><b>书刊：</b>{e(rec.get('book_title',''))} ｜ <b>著者/编者：</b>{e(rec.get('author_editor',''))} ｜ <b>出版：</b>{e(rec.get('publisher',''))}，{e(rec.get('year',''))} ｜ <b>ISBN/书号：</b>{e(rec.get('isbn_or_bn',''))}</div>
<div class="limit"><b>页码/图版：</b>{e(r['locator'])} ｜ <b>可核出处：</b>{e(rec.get('verifiable_provenance',''))}</div>
<div class="limit"><b>版权：</b>{e(r['rights'])}</div>
<div class="limit"><b>边界：</b>{e(r['limits'])}</div>
<div class="src">原页（列表/详情）：<span class="url">{e(r['source_url'])}</span></div>
<div class="src">原图：<span class="url">{e(r['source_media_url'])}</span></div>
<div class="src">SHA-256：<code>{e(r['sha256'])}</code> ｜ dHash：<code>{e(r['sha_dhash'])}</code> ｜ {e(r['pixel_size'])} ｜ {e(r['bytes'])} 字节</div>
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
n_cand = len(ded)
n_acc = sum(1 for r in ded if r['decision'] == 'accepted-research-new')
n_olddup = sum(1 for r in ded if r['decision'] == 'excluded-dup-old')
n_selfdup = sum(1 for r in ded if r['decision'] == 'excluded-dup-self')
n_scope = sum(1 for r in ded if r['decision'] == 'excluded-scope')
n_lowmeta = sum(1 for r in ded if r['decision'] == 'excluded-low-metadata')
stricts = sum(int(r['strict_delta']) for r in ev)
pubs = sum(int(r['publishable_delta']) for r in ev)
uniq_sha = len(set(r['sha256'] for r in ev))
uniq_dh = len(set(r['sha_dhash'] for r in ev))
n_blocked = len(blocked)
rst = summary.get('retry_final_status', {})

offline_note = '离线验收未运行或未通过，见 verification.md。'
oqa = CACHE / 'offline-qa.json'
if oqa.exists():
    try:
        q = json.loads(oqa.read_text())
        c = q['checks'][0]
        offline_note = (f"离线验收：空目录副本、断网并禁用缓存；视口1280/390下解码 {c['decoded']}/{c['images']} 幅，"
                        f"全部 data:image 内嵌，外部链接 {c['externalLinks']}、外部资源 {c['externalResources']}、无横向溢出（详见 verification.md）。")
    except Exception:
        offline_note = '离线验收文件存在但未解析。'

olddup_rows = [d for d in ded if d['decision'] == 'excluded-dup-old']
scope_rows = [d for d in ded if d['decision'] == 'excluded-scope']
selfdup_rows = [d for d in ded if d['decision'] == 'excluded-dup-self']
lowmeta_rows = [d for d in ded if d['decision'] == 'excluded-low-metadata']
retry_focus = [b for b in blocked if b['final_status'] != 'archive-r8-resolved-not-retried']
rec_rows = list(records.values())

lit_table = table(lit, ['record_id','author','title','publisher','published_at','source_url','quote'], ['编号','作者/机构','题名','出版/站点','日期','原页（纯文本）','原文摘录/图注'])
search_table = table(search, ['seq','route','method','public_status','candidates_or_pages','net_new','stop_or_switch'], ['#','路线','方式','公开状态','候选/页','净新','换路/停点'])
src_table = table(src, ['family_id','family_name','channel','net_new_images','dedup_old_or_alias','literature_rows','strict','publishable','notes'], ['家族','名称','通道','净新图','旧图/去重','文献行','严格','可发布','备注'])
scope_br = table(scope, ['branch','name','scope_basis','net_new_images','literature_rows','strict_delta','publishable_delta','note'], ['支系/语境','名称','口径依据','净新图','文献行','严格','可发布','说明'])
rec_table = table(rec_rows, ['record_id','book_title','author_editor','publisher','year','isbn_or_bn','page_or_plate','source_url','copyright_status'], ['记录ID','书名','著者/编者','出版社/机构','年份','ISBN/书号','页码/图版','来源URL（纯文本）','版权状态'])
dedup_table = table(ded, ['cid','family','source_title','sha256','dhash','nearest_old_dhash_distance','decision','include','reason'], ['候选','家族','书名/来源','SHA-256','dHash','旧库dHash最近','决定','纳入','说明'])
selfdup_table = table(selfdup_rows, ['cid','family','source_title','sha256','nearest_old_dhash_distance','reason'], ['候选','家族','书名/来源','SHA-256','旧库dHash最近','内部重复/别名说明'])
scope_table = table(scope_rows, ['cid','family','source_title','sha256','reason'], ['候选','家族','书名/来源','SHA-256','范围/载体排除说明'])
lowmeta_table = table(lowmeta_rows, ['cid','family','source_title','sha256','reason'], ['候选','家族','书名/来源','SHA-256','低元数据排除说明'])
delta_table = table(delta, ['record_id','book_title','page_or_plate','width','height','bytes','dhash','caption'], ['记录ID','书名','页码/图版','宽','高','字节','dHash','题注'])
blocked_table = table(retry_focus, ['row_no','url','archive_r8_wayback_result','still_dead_in_r8','retried','variants_tried','outcome','final_status','notes'], ['#','URL（纯文本）','archive r8 Wayback','仍止点','重试','变体数','结果','最终状态','备注'])
extra_table = table([{'k': k, 'v': v} for k, v in {
    '书刊/图录书影家族': f'{n_fam_net} 家有图像（共核 {n_fam_all} 条来源路线）',
    '研究级候选图（高清下载）': n_cand,
    '纳入研究级净增': f'{n_net}（唯一SHA-256 {uniq_sha}、唯一dHash {uniq_dh}）',
    '旧库同图/同字节去重': n_olddup,
    '本轮内部同画面/别册重复排除': n_selfdup,
    '范围/载体排除（非白族专属/非图版/误标）': n_scope,
    '低元数据排除（页码/题注不全）': n_lowmeta,
    '严格准入净增': stricts,
    '可发布净增': pubs,
    '文献/出处行': n_lit,
    '旧库基线': f"{summary.get('baseline_sha_count')} SHA-256 / {summary.get('baseline_dhash_count')} dHash键（扫描11,423图像文件；含1–9轮、r7、archive r8、overseas/texts r8、索引/form-pilot/主仓缓存）",
    '受阻URL变体再试（blocked-urls.csv）': f"{n_blocked} 行：archive r8已恢复/处理不重试 {rst.get('archive-r8-resolved-not-retried',0)}；截断合并 {rst.get('duplicate-truncated-url',0)}；无快照 {rst.get('final-dead-end-no-snapshot',0)}；仅原快照/门户 {rst.get('final-dead-end-same-snapshot-only',0)}；通用壳页 {rst.get('final-dead-end-generic-shell',0)}；仅栏目/上级目录 {rst.get('final-dead-end-column-only',0)}；变体恢复文字页（无服饰图） {rst.get('variant-recovered-text-only-out-of-scope',0)}",
    '版权/发布口径': '全部图像仅内部研究（internal-only）；版权与肖像同意均未核；严格0/可发布0',
}.items()], ['k', 'v'], ['口径', '数值'])

html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>公开书刊图录白族服饰图版/书影采集 · 单文件嵌图报告</title>
<style>
*{{box-sizing:border-box}}
body{{font-family:-apple-system,"PingFang SC","Songti SC",serif;margin:0;background:#f6f1e7;color:#2f2a24;line-height:1.55;max-width:100%;overflow-x:hidden;overflow-wrap:anywhere;word-break:break-word}}
header{{padding:28px 22px;background:#5b3b24;color:#fff8ec}}
header h1{{margin:0 0 6px;font-size:25px}} header p{{margin:2px 0;font-size:13px;opacity:.92}}
main{{max-width:1280px;width:100%;margin:0 auto;padding:18px}}
section,.panel{{background:#fffdf7;border:1px solid #e4d9c4;border-radius:8px;padding:16px;margin:14px 0;max-width:100%;overflow:hidden}}
h2{{margin:0 0 8px;font-size:20px;color:#5b3b24;border-bottom:1px solid #eadfca;padding-bottom:6px}}
h2 small{{font-weight:400;color:#7c6c56;font-size:12px}}
h3{{margin:14px 0 6px;font-size:15px;color:#6b4a2f}}
.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:10px 0}}
.metric{{background:#fbf6eb;border:1px solid #e4d9c4;border-radius:8px;padding:10px}}
.metric b{{display:block;font-size:24px;color:#5b3b24}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px;min-width:0}}
figure{{margin:0;background:#fff;border:1px solid #e7dcc8;border-radius:6px;overflow:hidden;display:flex;flex-direction:column;min-width:0}}
figure img{{width:100%;height:230px;object-fit:contain;background:#f3efe6;display:block}}
figcaption{{padding:8px;font-size:11px;line-height:1.45}}
.fighead{{font-size:11px;color:#5b3b24;word-break:break-all}}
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
@media(max-width:640px){{.grid{{grid-template-columns:1fr}} figure img{{height:240px}} table{{font-size:10px}} section,.panel{{padding:10px}} main{{padding:10px}}}}
</style></head><body>
<header>
<h1>公开书刊图录白族服饰图版/书影采集 · 单文件嵌图报告</h1>
<p>独立目录 docs/atlas-bookplates ｜ 生成时间 {datetime.now().strftime('%Y-%m-%d %H:%M')} CST ｜ 全部图片内嵌，无外部资源</p>
<p><nav><a href="#summary">摘要</a><a href="#method">方法与去重</a><a href="#sources">来源与书刊</a><a href="#gallery">逐图图注</a><a href="#literature">文献</a><a href="#dedup">去重与排除</a><a href="#blocked">范围B URL变体再试</a><a href="#logs">检索与止点</a><a href="#handover">交接断点</a></nav></p>
</header>
<main>
<section id="summary"><h2>一 · 摘要</h2>
<div class="metrics">
<div class="metric"><b>{n_net}</b>研究级图版/书影（唯一SHA {uniq_sha}；唯一dHash {uniq_dh}）</div>
<div class="metric"><b>{n_fam_net}</b>有图像的书刊/图录家族（共核 {n_fam_all} 条来源路线）</div>
<div class="metric"><b>{n_cand}</b>高清候选全量（旧库同图 0）</div>
<div class="metric"><b>{n_selfdup}</b>本轮内部同画面/别册重复排除</div>
<div class="metric"><b>{n_scope}</b>范围/载体排除（非白族/非图版/误标）</div>
<div class="metric"><b>{n_lowmeta}</b>低元数据排除（页码/题注不全）</div>
<div class="metric"><b>{stricts}</b>严格准入净增</div>
<div class="metric"><b>{pubs}</b>可发布净增</div>
<div class="metric"><b>{n_blocked}</b>受阻URL变体再试行（1个文字页变体恢复，0图）</div>
</div>
<div class="warn"><b>口径：</b>本轮 {n_net} 幅全部为内部研究级（internal-only），书刊/封面/图版翻拍的版权与肖像同意均未核，严格与可发布净增均为 0；仅本地研究，不发布、不创建正式验收记录、不改旧账。逐图记录书名、作者/编者、出版社、年份、页码/图版号、来源URL、版权状态与可核出处。仅使用公开无登录页面：孔夫子旧书网公开书影、豆瓣读书公开书影、公共图书馆书目与馆藏展示页、公开图录/展览折页、Internet Archive公开数字化图书；未登录、未绕访问限制、未联系机构、未上传图片。原件、预览联系表、显示副本与报告均在Git忽略目录 evidence/cache/atlas-bookplates/，本目录仅安全文本。</div>
<p class="note"><b>分别计数：</b>研究级净增 {n_net}（孔网公开书影 51 + Internet Archive 公开数字化图书 1）；严格准入 0；可发布 0。范围B：blocked-urls.csv 93行中10行archive r8已恢复/处理不重试、1行截断URL合并、82行逐条尝试URL变体；仅1行（tcmap.com.cn瓦窑镇 www 桌面版）恢复地名文字页（含白族村寨文字、无服饰图，不计图）；其余均为最终止点（无快照59、仅原快照/门户9、通用壳页7、仅栏目/上级目录6）。</p>
</section>
<section id="method"><h2>二 · 方法、口径与去重</h2>
<p class="note">先读 docs/atlas-collection-archive/blocked-urls.csv 与 README、只读参照 atlas-collection 各轮台账（round1–9、binchuan、r7、archive r8）及 atlas-overseas-r8/atlas-texts-r8 缓存，重建旧库：扫描 11,423 个图像文件，旧库 <b>{summary.get('baseline_sha_count')} 个SHA-256、{summary.get('baseline_dhash_count')} 个dHash键</b>（另含docs表内哈希与2,589旧URL；不含本轮）。本轮按A/B两范围执行：<b>A</b> 从孔夫子旧书网公开书影（46条listing/515幅预览通览→138幅高清候选逐图目检）、豆瓣读书公开书影（11幅封面）、公共图书馆OPAC/馆藏展示页（8家，书目核验）、公开图录/展览折页（1种4幅）、Internet Archive公开数字化图书（1部29幅图版→白族1幅）采集；<b>B</b> 对 blocked-urls.csv 仍止点项逐条用公开存档URL变体再试（web.archive.org availability API + CDX）。</p>
<p class="note"><b>去重：</b>SHA-256优先（138幅候选与旧库8612 SHA无一相同），64位dHash提示：旧库最近距离≤10者5组及≤14者若干已逐组并排目检（qa/near_dhash_pairs.jpg），均非同画面；本轮内部SHA/dHash均唯一，另按页面内容人工识别并排除同画面/别册重复{n_selfdup}幅（如双页跨页与单页翻拍重复、别册封面/内页同内容重复）。<b>统计：</b>纳入 {n_acc} + 内部重复 {n_selfdup} + 范围/载体排除 {n_scope} + 低元数据排除 {n_lowmeta} = {n_cand} 候选全量。</p>
<p class="note"><b>边界：</b>人物/支系只录图注原文：如“新娘/新郎/已婚青年用”为服式用途类别，不作人物实际婚况；题注被遮挡或未注者只按书题/章节上下文归“白族（未落实到具体村寨）”，不据外观推断；卖家实拍水印/反光/裁切均在 limits 如实登记。</p>
</section>
<section id="sources"><h2>三 · 来源路线与书刊清单</h2>
{src_table}
<h3>书刊/折页书目与逐图可核出处（精简表，完整见 bookplates-records.csv）</h3>
{rec_table}
</section>
{sections}
<section id="literature"><h2>四 · 文献与出处</h2>
{lit_table}
</section>
<section id="dedup"><h2>五 · 去重、范围排除与逐图清单</h2>
<div class="panel">{extra_table}</div>
<h3>本轮内部同画面/别册重复排除（{n_selfdup}幅，不计数）</h3>
{selfdup_table}
<h3>范围/载体排除（{n_scope}幅，不计数）</h3>
{scope_table}
<h3>低元数据排除（{n_lowmeta}幅，不计数）</h3>
{lowmeta_table}
<h3>{n_cand}候选全量去重表</h3>
{dedup_table}
<h3>逐图元数据</h3>
{delta_table}
<h3>支系/语境口径</h3>
{scope_br}
</section>
<section id="blocked"><h2>六 · 范围B：blocked-urls.csv URL变体再试与最终止点</h2>
<p class="note">对 blocked-urls.csv 93行逐条判定仍止点项，生成并查询公开存档URL变体：http/https、www/去www、m/wap/mobile子域、尾斜杠、去参数、微信参数顺序/编码（含同__biz CDX过滤）、栏目/上级目录页、不同时间CDX全量查询等；每行记录变体数、命中变体、存档时间、页面核对与最终状态。archive r8已恢复/已处理10行不重试；1行截断URL合并至同页完整行；82行重试。仅#10（wap.tcmap.com.cn→www.tcmap.com.cn，20240625164139）恢复可读地名页（瓦窑镇，含白族村寨文字11处、无服饰内容/无服饰图，不计图）；#5-9/26/36仅命中通用壳/首页（微信“参数错误”页/中心首页/中读“该文章已被下架”）；#14/31/40/54/68/69仅命中上级目录/栏目页（无目标文章正文）；#4/18/19/22/25/35/58/73/75仅归一并命中archive r8已记录的原页/门户快照；其余59行全部变体无快照。全表见 blocked-urls-retry.csv。</p>
{blocked_table}
</section>
<section id="logs"><h2>七 · 检索日志与换路止点</h2>
{search_table}
</section>
<section id="handover"><h2>八 · 交接断点与复跑</h2>
<p class="note">全部新增为内部研究级；无版权/肖像同意，严格与可发布0；不得据本轮图开正式四视图/卡面/发布。后续最小路径：①补齐《中国白族服饰文化》（2014，大理地矿绘图印刷有限责任公司）正式版权页/ISBN或馆藏记录（本轮仅孔网著录）；②《元江县白族地区文物普查征集收藏展示》出版年/册次核对；③《兄弟民族形象服饰资料4》无题注页（p17/p27等）需借阅实体核对目录；④《大理白族服饰》3幅纹样图（dHash无页码/题注）需实体书补页码；⑤《白族服饰图案》1985/1986版次差异（NPM 1985 vs 版权页1986）；⑥公共图书馆OPAC可补馆藏号/封面；但封面/图版再分发许可与肖像同意均未核，严格/可发布仍为0。原件、预览、显示副本与单文件报告均在忽略目录 evidence/cache/atlas-bookplates/，不入库、不推送、不改旧账。</p>
<p class="note">{e(offline_note)}</p>
<p class="note"><b>复跑：</b><code>python3 docs/atlas-bookplates/build_report.py</code> 重建报告与 report-image-map.csv；离线验收脚本命令见 verification.md；重建后需重跑离线脚本并核对内嵌哈希。</p>
</section>
</main></body></html>'''

(OUT / 'atlas-bookplates-report.html').write_text(html_doc, encoding='utf-8')
b = (OUT / 'atlas-bookplates-report.html').read_bytes()
print('report', OUT / 'atlas-bookplates-report.html', len(b), hashlib.sha256(b).hexdigest())
print('figures', len(figs), 'dedup', len(ded), 'blocked rows', len(blocked), 'literature', len(lit))
