# -*- coding: utf-8 -*-
"""生成第三轮全支系公开采集单文件嵌图报告与逐图映射。
运行：python3 docs/atlas-collection-round3/build_report.py
原件在忽略目录 evidence/cache/atlas-collection-round3/；报告内嵌等比显示副本（非原件字节）。
"""
import base64, csv, hashlib, html, io, json, re
from datetime import datetime
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # atlas-collection
CACHE = ROOT / 'evidence' / 'cache' / 'atlas-collection-round3'
OUT = CACHE / 'report'
DISPLAY = OUT / 'display'
DISPLAY.mkdir(parents=True, exist_ok=True)

def read_csv(name):
    with (HERE / name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

ev = read_csv('evidence.csv')
rev = {r['cid']: r for r in read_csv('review.csv')}
ded = read_csv('dedup.csv')
lit = read_csv('literature.csv')
src = read_csv('sources.csv')
mdelta = read_csv('matrix-delta.csv')
scope = read_csv('branch-scope.csv')
search = read_csv('search-log.csv')
people = list(csv.DictReader((HERE / 'people.tsv').open(encoding='utf-8'), delimiter='\t'))

# 记录 -> cid 映射（F/M由文件名/字段还原，web由caption/source映射表）
def cid_of(r):
    if r['family_id'] == 'FJU-FUREN':
        # locator contains 图廊 CTCCC-<no><seq>.jpg ; display file key from source_url? use item_no + order in original file
        return None
    return None
# 从 dedup.csv 建立按 (family, sha256) 的 cid 映射
sha_to_cid = {}
for d in ded:
    sha_to_cid[(d['family'], d['sha256'])] = d['cid']

def display_copy(rec):
    srcp = ROOT / rec['local_path']
    dst = DISPLAY / (rec['record_id'] + '.jpg')
    with Image.open(srcp) as im:
        im = im.convert('RGB')
        im.thumbnail((960, 960), Image.Resampling.LANCZOS)
        im.save(dst, 'JPEG', quality=78, optimize=True)
    b = dst.read_bytes()
    with Image.open(io.BytesIO(b)) as chk:
        chk.load()
        w, h = chk.size
    return dst, b, w, h

figs = []
for i, r in enumerate(ev, 1):
    dst, b, w, h = display_copy(r)
    r['_fig'] = i
    r['_cid'] = sha_to_cid.get((r['family_id'], r['sha256']), '')
    r['_embedded_sha'] = hashlib.sha256(b).hexdigest()
    r['_display_px'] = f'{w}×{h}'
    r['_data_uri'] = 'data:image/jpeg;base64,' + base64.b64encode(b).decode()
    figs.append(r)

# report-image-map.csv
with (HERE / 'report-image-map.csv').open('w', newline='', encoding='utf-8') as f:
    fields = ['figure_index', 'record_id', 'cid', 'family_id', 'caption', 'original_sha256', 'embedded_sha256', 'display_px', 'local_path', 'source_url']
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
    for r in figs:
        w.writerow(dict(figure_index=r['_fig'], record_id=r['record_id'], cid=r['_cid'], family_id=r['family_id'], caption=r['caption'], original_sha256=r['sha256'], embedded_sha256=r['_embedded_sha'], display_px=r['_display_px'], local_path=r['local_path'], source_url=r['source_url']))

e = html.escape
def card(r):
    tags = []
    for label, key in [('支系', 'branch'), ('地点', 'locality'), ('部件', 'parts'), ('视角', 'view'), ('状态', 'wear_state'), ('身份类别', 'person_or_object'), ('年代', 'era')]:
        v = r.get(key, '')
        if v:
            tags.append(f'<span class="tag">{label}：{e(v)}</span>')
    return f'''<figure id="fig-{r['_fig']}">
<img src="{r['_data_uri']}" alt="{e(r['caption'])}">
<figcaption>
<div class="fighead"><b>图 {r['_fig']:03d}</b> <code>{e(r['record_id'])}</code> <span class="fam">{e(r['family_id'])}</span></div>
<div class="cap">{e(r['caption'])}</div>
<div class="meta">{' '.join(tags)}</div>
<div class="limit"><b>边界：</b>{e(r['limits'])}</div>
<div class="src">来源页（纯文本）：<span class="url">{e(r['source_url'])}</span>{' ｜ 媒体：<span class="url">'+e(r['source_media_url'])+'</span>' if r['source_media_url'] else ''}</div>
</figcaption></figure>'''

# group Furen by item_no
def group_furen(rows):
    groups = {}
    for r in rows:
        key = (r['item_no'], r['item_title'])
        groups.setdefault(key, []).append(r)
    out = []
    for (no, title), rs in sorted(groups.items()):
        parts = rs[0]['parts']; branch = rs[0]['branch'] or '未归支系'
        loc = rs[0]['locality']
        out.append(f'''<div class="itemgroup">
<h3>馆藏 {e(no)}｜{e(title)} <small>{len(rs)} 图 · {e(parts)} · {e(branch)} · {e(loc)}</small></h3>
<div class="grid">{''.join(card(r) for r in rs)}</div>
</div>''')
    return '\n'.join(out)

def group_by_item(rows):
    groups = {}
    for r in rows:
        key = (r['item_no'], r['item_title'])
        groups.setdefault(key, []).append(r)
    out = []
    for (no, title), rs in sorted(groups.items(), key=lambda x: int(x[0][0])):
        out.append(f'''<div class="itemgroup">
<h3>脉源条目 {e(no)}｜{e(title)} <small>{len(rs)} 图 · {e(rs[0]['parts'])}</small></h3>
<div class="grid">{''.join(card(r) for r in rs)}</div>
</div>''')
    return '\n'.join(out)

fam_order = ['FJU-FUREN','MAIYUAN-GAO','BINCHUAN-JIZUSHAN','YUNLONG-DALI-2025','SHAXI-TAIZI-2016','LIFEWEEK-HISTORY-1903-1952','DALI-GOV-COSTUME','LANPING-LAMA-2026','HEQING-DIANBEI-2026']
fam_names = {r['family_id']: r['family_name'] for r in src}
fam_notes = {r['family_id']: r['notes'] for r in src}
sections = []
for fid in fam_order:
    rows = [r for r in figs if r['family_id'] == fid]
    if not rows: continue
    body = group_furen(rows) if fid == 'FJU-FUREN' else (group_by_item(rows) if fid == 'MAIYUAN-GAO' else '<div class="grid">' + ''.join(card(r) for r in rows) + '</div>')
    sections.append(f'''<section id="fam-{fid}">
<h2>{e(fam_names.get(fid, fid))} <small>{len(rows)} 图 / {len(set(r['item_no'] for r in rows)) if fid in ('FJU-FUREN','MAIYUAN-GAO') else '—'} 组</small></h2>
<p class="famnote">{e(fam_notes.get(fid,''))}</p>
{body}
</section>''')

# tables
def table(rows, cols, headers):
    h = '<table><thead><tr>' + ''.join(f'<th>{e(x)}</th>' for x in headers) + '</tr></thead><tbody>'
    for r in rows:
        h += '<tr>' + ''.join(f'<td>{e(str(r.get(c,"")))}</td>' for c in cols) + '</tr>'
    return h + '</tbody></table>'

# summary numbers
n_net = len(ev)
n_fam_net = len(set(r['family_id'] for r in ev))
n_fam_all = len(src)
n_lit = len(lit)
n_people = len(people)
n_olddup = sum(1 for r in ded if r['decision'] == 'excluded-dup-old')
n_scope = sum(1 for r in ded if r['decision'] == 'excluded-scope')
n_cells = len(mdelta)
stricts = sum(int(r['strict_delta']) for r in ev)
pubs = sum(int(r['publishable_delta']) for r in ev)
unique_sha = len(set(r['sha256'] for r in ev))
unique_dhash = len(set(r['sha_dhash'] for r in ev))
furen_items = len(set(r['item_no'] for r in ev if r['family_id']=='FJU-FUREN'))
furen_frames = sum(1 for r in ev if r['family_id']=='FJU-FUREN')
maiyuan_frames = sum(1 for r in ev if r['family_id']=='MAIYUAN-GAO')

from collections import Counter
part_stats = Counter()
for r in ev:
    if r['family_id'] == 'FJU-FUREN':
        for p in r['parts'].split('|'):
            if p: part_stats[p] += 1
part_table = table([{'part':p,'frames':n} for p,n in part_stats.most_common()], ['part','frames'], ['部件槽位','辅仁净增帧'])
branch_table = table(scope, ['branch','name','r3_scope','net_new_images','new_research_cells','literature_rows','note'], ['支系','名称','本轮范围','净新图','新研究格','文献行','说明'])
cell_table = table(mdelta, ['branch','axis','value','baseline_state','new_research_cells','records'], ['支系','矩阵轴','值','基线','新增研究格','证据记录'])
lit_table = table(lit, ['record_id','author','title','publisher','published_at','source_url','quote'], ['编号','作者/机构','题名','出版/站点','日期','URL（纯文本）','原文摘录'])
search_table = table(search, ['seq','route','public_status','candidates_or_pages','net_new','stop_or_switch','notes'], ['#','路线','公开状态','候选/页','净增','换路/止点','备注'])
src_table = table(src, ['family_id','family_name','channel','net_new_images','dedup_old_or_alias','literature_rows','strict','publishable','notes'], ['家族','名称','通道','净增图','旧图/别名去重','文献行','严格','可发布','备注'])
people_table = table(people, list(people[0].keys()) if people else [], ['人物ID','姓名','性别原注','年龄原注','婚姻原注','村籍原注','原注事实','图-人绑定边界'])
olddup_rows = [d for d in ded if d['decision']=='excluded-dup-old']
olddup_table = table(olddup_rows, ['cid','family','source_title','sha256','nearest_old_dhash_distance','nearest_old_file','reason'], ['候选','家族','来源','SHA-256','旧库dHash距离','最近旧文件','排除说明'])

offline_note = ''
oqa = CACHE / 'offline-qa.json'
if oqa.exists():
    try:
        q = json.loads(oqa.read_text())
        c = q['checks'][0]
        offline_note = f"离线验收：空目录副本、断网并禁用缓存；视口 1280/390 下解码 {c['decoded']}/{c['images']} 幅，全部 data:image 内嵌，外部链接 {c['externalLinks']}、外部资源 {c['externalResources']}、无横向溢出（详见 verification.md）。"
    except Exception:
        offline_note = '离线验收文件存在但未解析。'

html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>全支系第三轮公开图文采集 · 单文件嵌图报告</title>
<style>
*{{box-sizing:border-box}}
body{{font-family:-apple-system,"PingFang SC","Songti SC",serif;margin:0;background:#f6f1e7;color:#2f2a24;line-height:1.55;max-width:100%;overflow-x:hidden;overflow-wrap:anywhere;word-break:break-word}}
header{{padding:28px 22px;background:#8b2e1f;color:#fff8ec}}
header h1{{margin:0 0 6px;font-size:26px}} header p{{margin:2px 0;font-size:13px;opacity:.92}}
main{{max-width:1280px;width:100%;margin:0 auto;padding:18px}}
section, .panel{{background:#fffdf7;border:1px solid #e4d9c4;border-radius:8px;padding:16px;margin:14px 0;max-width:100%;overflow:hidden}}
h2{{margin:0 0 8px;font-size:20px;color:#7a2a1c;border-bottom:1px solid #eadfca;padding-bottom:6px}}
h2 small,h3 small{{font-weight:400;color:#7c6c56;font-size:12px}}
h3{{margin:16px 0 6px;font-size:15px;color:#4a3b2a}}
.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:10px 0}}
.metric{{background:#fbf6eb;border:1px solid #e4d9c4;border-radius:8px;padding:10px}}
.metric b{{display:block;font-size:24px;color:#8b2e1f}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px;min-width:0}}
figure{{margin:0;background:#fff;border:1px solid #e7dcc8;border-radius:6px;overflow:hidden;display:flex;flex-direction:column;min-width:0}}
figure img{{width:100%;height:220px;object-fit:contain;background:#f3efe6;display:block}}
figcaption{{padding:8px;font-size:11px;line-height:1.45}}
.fighead{{font-size:11px;color:#7a2a1c;word-break:break-all}}
.cap{{font-size:12px;margin:4px 0;color:#2f2a24}}
.meta{{margin:3px 0}} .tag{{display:inline-block;background:#f1eadc;border-radius:4px;padding:1px 5px;margin:1px 3px 1px 0;font-size:10px;color:#5a4b38}}
.limit{{color:#6a5a45;margin-top:3px;font-size:10.5px}}
.src{{color:#87775f;font-size:10px;word-break:break-all;margin-top:3px}}
.url{{font-family:ui-monospace,Menlo,monospace;font-size:9.5px;color:#6d5c46}}
table{{border-collapse:collapse;width:100%;table-layout:fixed;font-size:11px;margin:8px 0}}
th,td{{border:1px solid #e0d5c1;padding:4px 5px;vertical-align:top;text-align:left;word-break:break-all;overflow-wrap:anywhere}}
th{{background:#f0e7d6}}
nav a{{color:#ffe9c8;margin-right:10px;font-size:12px}}
.itemgroup{{border-top:1px dashed #e2d7c3;padding-top:8px;margin-top:8px}}
.note{{font-size:12px;color:#5a4b38}} .warn{{background:#fff1e6;border-left:4px solid #b5532c;padding:8px 10px;font-size:12px}}
code{{font-family:ui-monospace,Menlo,monospace;font-size:10px;color:#6d5c46}}
@media(max-width:640px){{.grid{{grid-template-columns:1fr}} figure img{{height:240px}} table{{font-size:10px}}}}
</style></head><body>
<header>
<h1>全支系第三轮公开图文采集 · 单文件嵌图报告</h1>
<p>独立第三轮目录 docs/atlas-collection-round3 ｜ 生成时间 {datetime.now().strftime('%Y-%m-%d %H:%M')} CST ｜ 全部图片内嵌，无外部资源</p>
<p><nav><a href="#summary">摘要</a><a href="#method">方法与基线</a><a href="#cells">所填空白</a><a href="#gallery">逐图图注</a><a href="#literature">历史文献</a><a href="#dedup">去重与排除</a><a href="#logs">检索与换路</a><a href="#handover">交接断点</a></nav></p>
</header>
<main>
<section id="summary"><h2>一 · 摘要</h2>
<div class="metrics">
<div class="metric"><b>{n_net}</b>净新画面（唯一SHA {unique_sha}；唯一dHash {unique_dhash}）</div>
<div class="metric"><b>{n_fam_net}</b>有净新画面的来源家族（共核 {n_fam_all} 家）</div>
<div class="metric"><b>{n_lit}</b>历史/文献记录</div>
<div class="metric"><b>{n_cells}</b>新增研究矩阵格（相对索引基线）</div>
<div class="metric"><b>{n_olddup}</b>旧库同图/同字节去重（不计数）</div>
<div class="metric"><b>{n_scope}</b>范围/低相关排除（不计数）</div>
<div class="metric"><b>{stricts}</b>严格准入净增</div>
<div class="metric"><b>{pubs}</b>可发布净增</div>
</div>
<div class="warn"><b>口径：</b>本轮 322 幅全部为内部研究级（internal-only），未取得可分发许可与肖像同意，严格与可发布净增均为 0；旧库 101 总张/71 人物/30 成衣或部件、实拍比例、授权门禁沿用现行口径，未创建正式验收记录。所有人物年龄、性别、婚姻、民族、支系只记原注或报道明文；未据外观推断身份。仅公开网页，未登录、未取视频帧、未绕限制、未联系外部、未上传图片、未出正式图。</div>
<p class="note">构成：辅仁大学馆藏 177 件 {furen_frames} 帧（含 50 件童帽多角度、老妇/中年/男/小孩用途类别、正反与离体部件）；高建辉公开目录 8 条 {maiyuan_frames} 帧；云龙关坪 2025 报道 10 帧；宾川鸡足山 2021 报道 11 帧；沙溪太子会 2016 组照 7 帧；大理州政府服饰稿 5 帧；三联历史影像 6 帧；兰坪拉玛年猪饭语境 2 帧；鹤庆甸北已婚服饰 1 帧。另有 2 家旧图来源（云龙2026、洱源凤凰帽）经逐图核对 0 净增但补文字，5 家仅作文献/语境记录。</p>
</section>
<section id="method"><h2>二 · 方法与固定基线</h2>
<p class="note">先读本区 00-standards、首轮/复核/二轮/宾川挖色交付，以及同级索引固定提交 <code>2bbfd4e</code>、<code>7c31ab4</code> 的覆盖与差异；另只读 atlas-form-pilot <code>08761d4</code> 婚礼表（38 图）用于排重。未改动原账。以旧库可读文件建查重库：2,381 个 SHA-256（含 observations.csv、四地核对、婚礼表、主仓 01-evidence/photos 与各缓存原件）、1,276 个来源/媒体 URL、1,144 个本地旧图 64 位 dHash。候选逐图计算 SHA-256 与 dHash，与旧库及候选内部两两比对；dHash 仅用于排序提示，旧图命中以字节或人工像面对读确认。Furen 馆藏另有 3 件 6 图旧库已收；云龙2026的10图全部为旧库主仓/索引同图（7同SHA+3同像面），洱源凤凰帽3图、鹤庆甸北2图、剑川1图均为旧库同图异字节，均不重复计数。</p>
<p class="note">筛选与换路：约六成时段用于既有高产渠道未收条目与新跨支系图册/地方媒体广搜；约四分一用于程序去重、解码、联系表视觉初筛与逐图人工式复核；其余追原注文字、人物与年龄婚姻边界。相同来源同一方法连续两轮无有效新增即换路：云龙2026（10/10旧图）转2025关坪稿；洱源凤凰帽（3/3旧图）转其他薄弱支系；未对同一零增路线重复续采。</p>
<p class="note"><b>视觉复核：</b>全部 414 条候选生成联系表逐幅过眼：Furen 8 张（每张 42 图）、新网页/历史/地方媒体 3 张、脉源 1 张；对重复嫌疑、多角度帽、正反衣件与大幅图再做原图/并排复核。联系表与截图在忽略目录 qa/。</p>
</section>
<section id="cells"><h2>三 · 所填空白与分支覆盖</h2>
<p class="note">相对 <code>2bbfd4e</code> 矩阵，逐格核对基线为「未证」（strict/candidate/research/publishable/counterevidence/excluded 全 0）且本轮有明示依据者，新增 <b>{n_cells}</b> 个研究格。以下为逐格依据：</p>
{cell_table}
<h3>支系范围与净增</h3>
{branch_table}
<h3>辅仁馆藏离体部件覆盖（帧数）</h3>
{part_table}
<p class="note">说明：辅仁馆卡多数仅记云南省或大理州使用地，型名有沙坪型/周城型/大理城/白族型，未刊采集村、征集人、征集日期与实物登记号授权；因此 57 帧归 <code>dali-yunnan</code>（大理州层），196 帧保留「未归支系」，1 帧周城型归 <code>dali-zhoucheng</code>；馆卡“老妇盛装/中年妇女盛装/男上衣/小孩”等只作器物用途类别记录，不当作穿戴者身份。旧档 E-M010 同编号 0031680000 围腰带的周城比定属旧推断，未据此归支系。</p>
<h3>人物原注（仅文本，不逐图绑定）</h3>
{people_table}
</section>
<section id="gallery"><h2>四 · 逐图图注与来源（{n_net} 幅）</h2>
<p class="note">每图列：记录ID、来源家族、图注、支系/地点/部件/视角/状态/类别/年代、证据边界、来源页与媒体地址（纯文本）。原件位于忽略目录；此处为等比显示副本，逐图原件与内嵌哈希见 report-image-map.csv。</p>
{''.join(sections)}
</section>
<section id="literature"><h2>五 · 历史文献与公开出处（{n_lit} 条）</h2>
{lit_table}
</section>
<section id="dedup"><h2>六 · 去重、旧图命中与排除</h2>
<p class="note">全部候选 {len(ded)} 条：净新研究 {n_net}，旧库/同图/别名去重 {n_olddup}，范围或低相关排除 {n_scope}。旧图命中清单如下（同画面异字节按 dHash 0–1 与并排目检确认；Furen 馆卡编号 001124/001126/006125 与旧库 AF-121/122/120 对应，计 3 件 6 图，未列入下表逐图项）。</p>
{olddup_table}
<h3>来源家族汇总</h3>
{src_table}
</section>
<section id="logs"><h2>七 · 检索、换路与止点</h2>
{search_table}
</section>
<section id="handover"><h2>八 · 交接断点与未填空白</h2>
<p class="note"><b>严格与可发布：</b>0 / 0。原因：全部来源未见可分发许可；人物照无肖像同意；Furen/脉源仅公开预览；历史影像扫描层级与摄影者未逐一核；未出正式图，未建验收记录。</p>
<p class="note"><b>仍缺：</b>① 真正可核身份的少年男、少女、婚礼双方、婚后、丧葬、老年同人同套正/侧/背——本轮未获；② 辅仁 177 件的采集村、征集人、日期、原图无 watermark 版与右边界；③ 脉源登录原件与展签可读近照；④ 云龙/宾川/沙溪/兰坪照片的逐图摄影署名、人物姓名年龄与村籍原注；⑤ 凤羽、九河、银桥、喜洲、双廊、邓川、六合、白石/长新、黑布帕、祥云/弥渡/巍山/漾濞、保山阿石寨等本轮未获可归净新（检索止点见 search-log）。</p>
<p class="note"><b>下一步最小路径：</b>Furen 按编号写馆方询问采集地与征集卡（仅公开渠道，不联系外部）；脉源条目等公开登录限制解除后的公开原图；云龙关坪/宾川鸡足山向原报道作者求逐图题注与同人侧背；洱源县政府与州文旅局图注可继续追“青山”行政归属；云龙2026/洱源凤凰帽/鹤庆甸北旧图已核，不再重复采集同法。</p>
<div class="warn"><b>核离线解码：</b>{e(offline_note)} 原件 SHA-256、内嵌显示副本 SHA-256 与逐图映射见 report-image-map.csv；图片、联系表、页面快照与报告 HTML 均在 Git 忽略目录，仅安全文本入本地提交。</div>
</section>
</main></body></html>'''

outp = OUT / 'atlas-collection-round3-report.html'
outp.write_text(html_doc, encoding='utf-8')
print('report', outp, outp.stat().st_size, 'bytes; figures', len(figs))
print('report sha256', hashlib.sha256(outp.read_bytes()).hexdigest())
