# -*- coding: utf-8 -*-
"""生成第六轮第4–10项定向补证单文件嵌图报告与逐图映射。
运行：python3 docs/atlas-collection-round6/build_report.py
原件在忽略目录 evidence/cache/atlas-collection-round6/originals/；报告内嵌等比显示副本（非原件字节）。
"""
import base64, csv, hashlib, html, io, json
from datetime import datetime
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-round6'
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

# map cid via sha -> dedup cid, and via local_path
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
    rr['_cid'] = sha_to_cid.get(r['sha256'], path_to_cid.get(r['local_path'], ''))
    rr['_esh'] = hashlib.sha256(b).hexdigest()
    rr['_px'] = f'{w}×{h}'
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
                       ('年龄原注','age'),('性别原注','gender'),('婚况原注','marital_status')]:
        v = r.get(key, '')
        if v:
            tags.append(f'<span class="tag">{label}：{e(v)}</span>')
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
pubs = sum(int(r['publishable_delta']) for r in ev)
uniq_sha = len(set(r['sha256'] for r in ev))
uniq_dh = len(set(r['sha_dhash'] for r in ev))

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
olddup_table = table(olddup_rows, ['cid','family','sha256','nearest_old_dhash_distance','decision','reason'], ['候选','家族','SHA-256','旧库dHash最近','决定','说明'])
scope_rows = [d for d in ded if d['decision'] not in ('new-research','excluded-dup-old')]
scope_table = table(scope_rows, ['cid','family','caption' if False else 'reason','decision'], ['候选','家族','说明','决定'])
lit_table = table(lit, ['record_id','author','title','publisher','published_at','source_url','quote'], ['编号','作者/机构','题名','出版/站点','日期','URL（纯文本）','原文摘录'])
search_table = table(search, ['seq','route','public_status','candidates_or_pages','net_new','stop_or_switch','notes'], ['#','路线','公开状态','候选/页','净增','换路/止点','备注'])
src_table = table(src, ['family_id','family_name','channel','net_new_images','dedup_old_or_alias','literature_rows','strict','publishable','notes'], ['家族','名称','通道','净新图','旧图/去重','文献行','严格','可发布','备注'])
scope_br = table(scope, ['branch','name','r6_scope','net_new_images','literature_rows','strict_delta','publishable_delta','note'], ['支系','名称','本轮范围','净新图','文献行','严格','可发布','说明'])
people_table = table(people, list(people[0].keys()), ['人物ID','姓名','性别原注','年龄原注','婚姻原注','村籍原注','原注事实','图-人绑定边界'])
extra_table = table([{'k': k, 'v': v} for k, v in {
    '候选总数': len(ded), '纳入研究(净新画面)': n_net, '旧库同图/同字节去重': n_olddup, '候选内部重复': n_cdup,
    '范围/低相关排除': n_scope, '未归支系': sum(1 for r in ev if not r['branch']), '归支系': sum(1 for r in ev if r['branch']),
    '严格净增': stricts, '可发布净增': pubs, '文献行': n_lit, '来源路线/家族': n_fam_all,
    '旧库基线': '5,732 SHA / 1,623 URL / 2,327 dHash（扫描3,391图像）'}.items()], ['k', 'v'], ['口径','数值'])
rev_new = [r for r in rev.values() if r['decision'] == 'new-research']
review_table = table(rev_new, ['cid','decision','age_attested','gender_attested','marital_attested','ethnicity_attested','branch_attested','review_note'], ['候选','决定','年龄原注','性别原注','婚况原注','民族原注','支系归属','复核备注'])
delta_table = table(delta, ['record_id','width','height','bytes','dhash','caption'], ['记录ID','宽','高','字节','dHash','图注'])

# Priority results text
priority_html = '''
<h3>4) 洱源·邓川/右所支系</h3>
<p class="note">本轮在 <b>右所镇</b> 取得净新 4 图：2016-10-30 云南日报（多彩贵州网转载）《大理保护传统技艺》1 图，图注明确“洱源右所镇团结村，白族妇女在白族刺绣传承人阿吉慧家相互交流手工刺绣技艺”（记者黄剑锋 通讯员罗帮义摄）；霓裳民族服饰网《少数民族服饰之白族刺绣》右所镇城西村/阿杰慧配图4张，取3新（城西村刺绣妇女2图、花卉绣片1图），第3图儿童绣帽与旧库同画面（dHash 2）排除。邓川镇净新 0：补《洱源县民族宗教志》（史志库目录）图片条目“流行于20世纪60年代的邓川地区白族少女头饰”（原书付费未取内页图）、CNKI《云南白族的“鸽子尾”与“凤凰帽”》摘要（“洱源县凤羽、邓川一带还发展为凤凰帽”）及民间艺术网文本（“邓川一带未婚女子戴小鼓钉帽/鱼尾帽”）。2025 梅花季梅林走秀同稿 4 图与 round4 SHA 完全同字节、且正文无逐图队伍题注，未据外观归邓川。360doc 同题镜像连接超时；微信团结村/大理绣娘稿返回验证页，均按规则止步。</p>
<h3>5) 双廊·王秉秀同人同套与原刊图</h3>
<p class="note">补得 2021-11-30 《人民日报》《苍山洱海入画来（百姓影像）》原刊图（中青网转载，图注“王秉秀在家中作画。本报记者 李茂颖摄”；人民日报电子版版面为同帧扫描，计候选内部重复），打破 round4 该稿配图 404 的止点。另在同人线取得 6 新帧：大理融媒 2025-10-29（网易号，武文雯摄，92岁）王秉秀段配图1与配图3（配图1户外作画、配图3院中背侧不确认身份；配图2画作排除）；人民日报客户端云南频道 2025-11-10（符皓摄/制，92岁）“王秉秀正在画画”1图；云南日报-云新闻 2026-06-05 预览页（秦蒙琳摄，页面提示未发布、48小时预览）3图（“今年93岁的‘老外婆’王秉秀”2图、“王秉秀和她的画”1图；另1画作排除）。共净新 7 帧（2021 原刊 1 + 2025/2026 同人 6）。年龄按各文并存原文：2021 年 88 岁、2025 年 92 岁、2026-06 预览页 93 岁（与 2026-07-10 round4 另稿 92 岁不一致，未调和）；“18岁嫁到双廊”只沿 2021 原文。所有新帧均为绘画日常装/半身场景，<b>未获新娘装/盛装全套，亦未形成同人同套正/侧/背</b>；2021 云南网旧图 URL 仍 404，未找到更高清原刊照片入口。</p>
<h3>6) 鹤庆·六合/中江（待考）</h3>
<p class="note">白族六合/中江净新 0。可读王文铭《鹤庆白族服饰》（《大理文化》2005(1)；大理白族网 2012 转帖全文，无配图）四类分区原文：“从北向南……朴实醒目的松桂六合姑娘妇女装”；另补民间艺术网文本“松桂、北衙妇女用2丈4尺黑布包成尖尖头，象征一年24个节令”。六合乡 2025/2026 云南网公开服饰影像均为 <b>鹤庆县六合彝族乡彝族支系白依人</b> 火草衣（2026-11-04 稿 8 图：7 图按支系范围排除、1 图旧库同画面；2025-09-01 稿纯文字），明确不混入白族六合妇女装。中江乡仅检索到百度百科人口摘要（白族3725人占31.6%），无服饰图文；360doc 同题镜像连接超时；原刊《大理文化》2005(1)全文/图未获。</p>
<h3>7) 鹤庆·甸南杨芝雄全套新娘装与同人侧背</h3>
<p class="note"><b>杨芝雄净新 0 图</b>：重读新华网 2026-10-07 稿仍为 round4 已取 2 图（工作室/绣鞋面）；鹤庆县政府 2022-12-22 转鹤庆通讯《醉美鹤庆：一针一线绣出精彩人生》可读全文但转载无配图（原文配图在微信稿，链接返回“环境异常/完成验证”验证页，按规则止步）；补得杨芝雄 2022 年 67 岁、金墩乡银河村赵家登自然村人、现居云鹤镇振兴小区、十二三岁学针线、擅长绣花鞋与“新娘妆（衣服、方巾、披肩、围腰、飘带）”等原文。公开页仍未见其着全套甸南新娘装或同人正/侧/背原图。换路补 <b>杨文焕</b>（另一名甸南刺绣省级传承人，金墩乡化龙村，年过七旬）2026-09-15 云南网/大理发布稿 9 图，取 8 新（同人正面/侧面/侧背/手部与群体绣娘；1 门内场景范围排除）：<b>非杨芝雄、非新娘装全套</b>，仅作甸南支系同人多视角与群体补充。另 2025 伦敦工艺周“甸南新娘装”人台正/背面 7 图（云南网 5 + 大理日报版面/图 2）与旧库同画面（dHash 0–3）不重复计；文本补齐新娘装完整构成（帽子/长衣/衬衣/坎肩/围腰/裤/鞋/袜 + 胸链/领花/玉片耳环）、面料/结构/针法/配饰/形制等原文。全套新娘装同人侧背仍未获。</p>
<h3>8) 保山·阿石寨支系</h3>
<p class="note">支系归属净新 0。云南网-云南扶贫热线 2019-10-17《瓦窑“三寨”换新颜，村美日子甜》5 图，取 3 新（“致富产业”2 图、“笑开颜”1 图）保留<b>未归支系</b>区域语境：正文明确“三寨，是指保山市隆阳区瓦窑镇的阿石寨、阿依寨和旧寨，这三个传统的白族聚居村落”，但逐图仅注“致富产业/笑开颜”，未注具体村寨、人物姓名/民族，不据外观归阿石寨支系；2 图村貌/道路无服饰主体排除。仍未见阿石寨实地服饰单图与“7米多长白布或黑布包头”实物图；补地名释义（博雅地名网：1990 年设瓦窑白族彝族乡；阿石寨为白族语“石多沙厚+寨子”，语言与大理白族大体相同）与民间艺术网文本（阿石寨妇女对襟衣前襟齐腰、后襟过膝、臂套彩色袖筒、前系长可及地围腰）。微信《瓦窑旧“三寨”》返回验证页；dscz 域名解析超时；百科/快懂仅村貌无服饰图注。</p>
<h3>9) 大理·喜洲本村与芸作银绣坊归属</h3>
<p class="note"><b>归属核清：</b>央广网 2026-02-04《针尖起落间，老手艺绣出新图景》明确“大理市喜洲镇周城村……芸作银绣工作坊……9 位绣娘都是周城村村民”，并取 5 新图（图注：杨美池带领白族绣娘们赶制春节前的订货／精美的手工绣花鞋／展示白族刺绣针法和花样／杨美池在绣花／白族刺绣技艺传习所里展示的刺绣成品；另匾牌与扎染 2 图排除），归 <b>周城档</b>。round4 云南网 2026-07-01 稿“坐落于喜洲的芸作银绣坊”与“喜洲镇周城村绣娘”并见，重读确认不构成喜洲本村独立归属。天眼查企业页 302 跳登录页（登录墙，未绕）；<b>喜洲本村净新 0</b>：未找到可定位“喜洲村”本村的公开白族服饰单图；蝴蝶泉景区官网转大理州政府文本仅泛述洱滨区“周城、喜洲、挖色”共享风格，其 6 图与旧库同画面（dHash 0）。喜洲/周城分记维持。</p>
<h3>10) 大理·银桥茶厂少男少女8图逐人身份与龙下登仪式儿童3图</h3>
<p class="note">两项净新 0，身份原注未获。重取网易·大理融媒 2022-05-05《白族采茶少年，四月天里的一幅画》全文与 12 图，仍只有群体表述“迎来数名白族少男少女”，无逐图题注、姓名、年龄或性别；8 图与 round4 同画面（未重复计数）。重取腾讯新闻 2024-08-16《大理风物丨龙下登村“耍香龙”》与微信原文链接，腾讯稿仍仅“灯笼队由几个 5 至 7 岁的小女孩组成”“‘龙丫头’队由小男孩担任”群体表述；微信原文返回“环境异常/完成验证”验证页，按规则止步；无逐图姓名/年龄/监护人肖像同意。维持 round4 边界：不作“少年男/少女”逐人身份格，不据外观分配性别年龄，仪式角色服装不作日常服式；未创建正式验收记录。</p>
'''

html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>第六轮第4–10项定向补证 · 单文件嵌图报告</title>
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
<h1>第六轮第4–10项定向补证 · 单文件嵌图报告</h1>
<p>独立第六轮目录 docs/atlas-collection-round6 ｜ 生成时间 {datetime.now().strftime('%Y-%m-%d %H:%M')} CST ｜ 全部图片内嵌，无外部资源</p>
<p><nav><a href="#summary">摘要</a><a href="#method">方法与基线</a><a href="#findings">第4–10项发现</a><a href="#gallery">逐图图注</a><a href="#literature">文献</a><a href="#dedup">去重与排除</a><a href="#logs">检索与换路</a><a href="#handover">交接断点</a></nav></p>
</header>
<main>
<section id="summary"><h2>一 · 摘要</h2>
<div class="metrics">
<div class="metric"><b>{n_net}</b>净新画面（唯一SHA {uniq_sha}；唯一dHash {uniq_dh}）</div>
<div class="metric"><b>{n_fam_net}</b>有净新画面的来源家族（共核 {n_fam_all} 条来源家族）</div>
<div class="metric"><b>{n_lit}</b>文献/出处行</div>
<div class="metric"><b>{n_olddup}</b>旧库同图/同字节去重（不计数）</div>
<div class="metric"><b>{n_scope}</b>范围/低相关排除（不计数）</div>
<div class="metric"><b>{n_cdup}</b>候选内部重复（不计数）</div>
<div class="metric"><b>{stricts}</b>严格准入净增</div>
<div class="metric"><b>{pubs}</b>可发布净增</div>
</div>
<div class="warn"><b>口径：</b>本轮 {n_net} 幅全部为内部研究级（internal-only），未取得可分发许可与肖像同意，严格与可发布净增均为 0；不创建正式验收记录、不改旧账。人物年龄、性别、婚姻、民族、支系只录原注或报道明文；不据外观推断民族、支系、年龄、婚况。仅公开网页：未登录、不取视频帧、不绕验证码/付费/登录限制、未联系任何机构、未上传图片、未出正式图。原件、页面快照、联系表与图报均在 Git 忽略目录 evidence/cache/atlas-collection-round6/，本目录仅提交安全文本。</div>
<p class="note">构成：洱源·邓川/右所（右所镇）4 图；大理·双廊王秉秀同人/原刊 7 图；鹤庆·甸南杨文焕补充 8 图（非杨芝雄、非新娘装）；保山·瓦窑三寨区域语境 3 图（未归支系）；大理·周城芸作银绣工作坊 5 图（归周城档）。六合/中江白族 0、杨芝雄新帧 0、阿石寨支系 0、喜洲本村 0、银桥茶厂少男少女/龙下登身份原注 0。</p>
</section>
<section id="method"><h2>二 · 方法、基线与去重</h2>
<p class="note">以全部既有 docs/cache（round1–5、atlas-evidence-index build、atlas-form-pilot、主仓 01-evidence）重建查重库：<b>5,732 个旧 SHA-256、1,623 个来源/媒体 URL、2,327 个旧图 64 位 dHash</b>（扫描 3,391 个图像文件）。本轮候选 68 个文件逐图计算 SHA-256 与 64 位 dHash；先查完整 SHA 命中，再列 dHash 最近距离；≤6 或人工怀疑者逐对原图并排目检，旧库命中以字节或像面对读确认。结果：27 纳入研究、19 旧库同图/同字节/版面别名、1 候选内部重复（人民日报版面 vs 中青网原刊图同帧）、21 范围/低相关排除；纳入图 SHA 与 dHash 均唯一。</p>
<p class="note"><b>换路与止点：</b>①邓川/右所：梅林走秀4图与 round4 SHA 同字节且无逐图队伍注 → 换路 2016 云南日报右所团结村与霓裳网右所城西村；史志库原书付费未取内页、360doc 超时、微信验证页止。②王秉秀：2021 云南网旧图 404 → 改取中青网转载人民日报原刊图；2025/2026 补同人日常帧；2026-06 云南日报为未发布 48 小时预览页，93 岁与另稿 92 岁并存不调和；仍无新娘装全套/同人正侧背。③六合/中江：六合乡公开影像为彝族支系白依人火草衣，按支系边界排除；王文铭四类分区转帖无图、360doc 超时、中江仅百科摘要。④杨芝雄：政府 2022 转载无图、微信验证页、新华网无新增 → 止；换路取杨文焕 2026-09 同人 8 图并补新娘装形制文本；2025 伦敦展 7 图旧库同画面。⑤阿石寨：2019 三寨 3 图保留未归支系区域语境；微信验证页、域名超时，未见实地服饰单图/7 米包头实物。⑥喜洲/芸作：央广网明确周城村芸作/9 绣娘周城村民 → 归周城档；天眼查登录墙止；喜洲本村无单图。⑦银桥茶厂/龙下登：重取原稿仍仅群体表述、无逐图姓名年龄，微信验证页止，净新 0。</p>
<p class="note"><b>视觉复核：</b>全部候选按来源生成联系表（见忽略目录 preview/contact-*.jpg 与 qa/）过眼；旧画面/同帧/疑似重复（hh、ynhdq、ywh25、dlrb、baiyi-19、ys-03）逐对并排目检；纳入图逐图核对原文图注/上下文与段落位置。所有图片仅本地研究，不公开上传。</p>
</section>
<section id="findings"><h2>三 · 第4–10项定向发现</h2>
{priority_html}
</section>
<section id="gallery"><h2>四 · 逐图图注与来源（{n_net} 幅）</h2>
<p class="note">每图列记录 ID、来源家族、图注、支系/地点/部件/视角/状态/类别/角色/场合/年代/年龄性别婚况原注、依据、授权与边界、来源页与媒体地址（纯文本）。原件在忽略目录；此处为等比显示副本，逐图原件/内嵌哈希见 report-image-map.csv。</p>
{''.join(sections)}
</section>
<section id="literature"><h2>五 · 文献与公开出处（{n_lit} 条）</h2>
{lit_table}
</section>
<section id="dedup"><h2>六 · 去重、旧图命中与排除</h2>
<p class="note">全部候选 {len(ded)} 条：净新研究 {n_net}，旧库同图/同字节/版面别名 {n_olddup}，候选内部重复 {n_cdup}，范围/低相关排除 {n_scope}。</p>
<h3>旧库同图/同字节/版面别名清单（{n_olddup} 条）</h3>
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
<p class="note"><b>严格与可发布：</b>0 / 0。全部来源未见可分发许可；人物照无肖像同意；社区/商业转载/论坛转帖/预览页/供图与转载链授权未逐项核；未出正式图、未创建正式验收记录、未改旧账。</p>
<p class="note"><b>本轮所填：</b>右所镇（团结村/城西村）净新 4 图；王秉秀同人/2021 原刊净新 7 帧；杨文焕甸南同人补充 8 图；瓦窑三寨未归支系区域语境 3 图；芸作/周城 5 图并核清归周城村（喜洲镇）。文献补杨芝雄 2022 年 67 岁/村籍/新娘妆部件、杨文焕/州政府甸南新娘装完整构成、王文铭四类分区（松桂六合）、洱源县民族宗教志邓川少女头饰目录、CNKI 凤凰帽摘要、阿石寨地名/对襟衣文本。</p>
<p class="note"><b>未获/止点：</b>①邓川镇净新 0（仅右所镇 4 图；史志库付费未取内页、微信验证墙）；②王秉秀仍无新娘装/盛装全套与同人正/侧/背，2021 原刊仅 400×321；③六合/中江白族净新 0（六合公开影像为白族支系之外的彝族白依人；中江无服饰图文）；④杨芝雄全套新娘装同人侧/背仍 0（微信配图验证墙；换路杨文焕非同一人且非新娘装）；⑤阿石寨支系净新 0（三寨 3 图村寨/民族未逐图注；7 米包头实物未获）；⑥喜洲本村净新 0（芸作归周城村；天眼查登录墙）；⑦银桥茶厂少男少女与龙下登儿童逐人姓名/年龄/性别原注 0（微信验证墙；无监护人同意）。</p>
<div class="warn"><b>离线核验：</b>{e(offline_note)} 原件 SHA-256、内嵌显示副本 SHA-256 与逐图映射见 report-image-map.csv；图片、联系表、页面快照与报告 HTML 均在 Git 忽略目录，仅安全文本入本地提交，不推送。</div>
</section>
</main></body></html>'''

outp = OUT / 'atlas-collection-round6-report.html'
outp.write_text(html_doc, encoding='utf-8')
print('report', outp, outp.stat().st_size, 'bytes; figures', len(figs))
print('report sha256', hashlib.sha256(outp.read_bytes()).hexdigest())
