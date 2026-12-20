# -*- coding: utf-8 -*-
"""生成第8轮网页存档补采单文件嵌图报告与逐图映射。
运行：python3 docs/atlas-collection-archive/build_report.py
原件在忽略目录 evidence/cache/atlas-collection-archive/originals/；报告内嵌等比显示副本（非原件字节）。
"""
import base64, csv, hashlib, html, io, json
from datetime import datetime
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-archive'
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
blocked = rc('blocked-urls.csv')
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
    rr = dict(r)
    rr['_fig'] = i
    rr['_cid'] = sha_to_cid.get(r['sha256'], path_to_cid.get(r['local_path'], ''))
    rr['_esh'] = hashlib.sha256(b).hexdigest()
    rr['_px'] = f'{w}×{h}'
    rr['_uri'] = 'data:image/jpeg;base64,' + base64.b64encode(b).decode()
    figs.append(rr)

with (HERE / 'report-image-map.csv').open('w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['figure_index','record_id','cid','family_id','caption','original_sha256','embedded_sha256','display_px','local_path','source_url','page_archive_url','page_archive_time','media_archive_url','media_archive_time'], lineterminator='\n')
    w.writeheader()
    for r in figs:
        w.writerow(dict(figure_index=r['_fig'], record_id=r['record_id'], cid=r['_cid'], family_id=r['family_id'],
                        caption=r['caption'], original_sha256=r['sha256'], embedded_sha256=r['_esh'],
                        display_px=r['_px'], local_path=r['local_path'], source_url=r['source_url'],
                        page_archive_url=r['page_archive_url'], page_archive_time=r['page_archive_time'],
                        media_archive_url=r['media_archive_url'], media_archive_time=r['media_archive_time']))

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
<div class="limit"><b>人物/场合依据：</b>{e(r['identity_basis'])}</div>
<div class="limit"><b>授权：</b>{e(r['rights'])}</div>
<div class="limit"><b>边界：</b>{e(r['limits'])}</div>
<div class="src">存档页：<span class="url">{e(r['page_archive_url'])}</span>（存档时间 {e(r['page_archive_time'])}）</div>
<div class="src">原页：<span class="url">{e(r['source_url'])}</span></div>
<div class="src">原图：<span class="url">{e(r['source_media_url'])}</span> ｜ 存档图：<span class="url">{e(r['media_archive_url'])}</span>（存档时间 {e(r['media_archive_time'])}）</div>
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
n_cand = len(ded)
stricts = sum(int(r['strict_delta']) for r in ev)
pubs = sum(int(r['publishable_delta']) for r in ev)
uniq_sha = len(set(r['sha256'] for r in ev))
uniq_dh = len(set(r['sha_dhash'] for r in ev))
n_blocked = len(blocked)
n_snap_hit = sum(1 for r in blocked if r['wayback_result'] == 'yes')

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
blocked_focus = [b for b in blocked if b['wayback_result'] == 'yes' or b['outcome'] not in ('Wayback无快照',)]
lit_table = table(lit, ['record_id','author','title','publisher','published_at','source_url','quote'], ['编号','作者/机构','题名','出版/站点','日期','原页（纯文本）','原文摘录/图注'])
search_table = table(search, ['seq','route','public_status','candidates_or_pages','net_new','stop_or_switch'], ['#','路线','公开状态','候选/页','净新','换路/停点'])
src_table = table(src, ['family_id','family_name','channel','net_new_images','dedup_old_or_alias','literature_rows','strict','publishable','notes'], ['家族','名称','通道','净新图','旧图/去重','文献行','严格','可发布','备注'])
scope_br = table(scope, ['branch','name','r8_scope','net_new_images','literature_rows','strict_delta','publishable_delta','note'], ['支系','名称','本轮范围','净新图','文献行','严格','可发布','说明'])
people_table = table(people, list(people[0].keys()), ['人物ID','姓名','性别原注','年龄原注','婚姻原注','村籍原注','原注事实','图-人绑定边界'])
blocked_table = table(blocked_focus, ['url','rounds','recorded_status','wayback_result','wayback_timestamp','outcome','notes'], ['URL','轮次','轮次记录状态（节选）','Wayback','存档时间','结果','备注'])
olddup_table = table(olddup_rows, ['cid','family','sha256','nearest_old_dhash_distance','decision','reason','exclusion_reason'], ['候选','家族','SHA-256','旧库dHash最近','决定','原因','旧库对应/排除说明'])
scope_table = table(scope_rows, ['cid','family','caption' if False else 'reason','decision','exclusion_reason'], ['候选','家族','原因','决定','排除说明'])
dedup_table = table(ded, ['cid','family','sha256','dhash','nearest_old_dhash_distance','decision','include','reason'], ['候选','家族','SHA-256','dHash','旧库dHash最近','决定','纳入','说明'])
extra_table = table([{'k': k, 'v': v} for k, v in {
    '受阻/失效URL汇总': f'{n_blocked} 条（Wayback有快照 {n_snap_hit} 条，含门户/已处理页；新增可读内容页5+文字页6）',
    '本轮候选（下载存档图）': n_cand, '纳入研究(净新画面)': n_net, '旧库同图/同字节去重': n_olddup,
    '范围/载体排除': n_scope, '未归支系': sum(1 for r in ev if not r['branch']), '归支系': sum(1 for r in ev if r['branch']),
    '严格净增': stricts, '可发布净增': pubs, '文献行': n_lit, '来源家族/路线': n_fam_all,
    '旧库基线': '7,102 SHA / 1,793 URL / 4,738 dHash（扫描6,335图像；round1–6+索引+form-pilot+主仓01-evidence）',
    '存档服务': 'Wayback Machine (web.archive.org) 公开快照；archive.today 5镜像验证码页停止',
    '净新来源': '文旅头条云龙梨花节9；红河州政府展讯4；云南网省博展2020 3；云南网转新华宾川刺绣2；人民网周城扎染6'}.items()],
    ['k','v'], ['口径','数值'])
delta_table = table(delta, ['record_id','width','height','bytes','dhash','caption'], ['记录ID','宽','高','字节','dHash','图注'])

html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>第8轮网页存档补采 · 单文件嵌图报告</title>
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
@media(max-width:640px){{.grid{{grid-template-columns:1fr}} figure img{{height:240px}} table{{font-size:10px}} section,.panel{{padding:10px}} main{{padding:10px}}}}
</style></head><body>
<header>
<h1>第8轮网页存档补采 · 单文件嵌图报告</h1>
<p>独立目录 docs/atlas-collection-archive ｜ 生成时间 {datetime.now().strftime('%Y-%m-%d %H:%M')} CST ｜ 全部图片内嵌，无外部资源</p>
<p><nav><a href="#summary">摘要</a><a href="#method">方法与去重</a><a href="#restored">找回来源</a><a href="#gallery">逐图图注与存档信息</a><a href="#literature">文献</a><a href="#dedup">去重与排除</a><a href="#blocked">受阻URL汇总</a><a href="#logs">检索与止点</a><a href="#handover">交接断点</a></nav></p>
</header>
<main>
<section id="summary"><h2>一 · 摘要</h2>
<div class="metrics">
<div class="metric"><b>{n_net}</b>净新画面（唯一SHA {uniq_sha}；唯一dHash {uniq_dh}）</div>
<div class="metric"><b>{n_fam_net}</b>有净新画面的来源家族（共核 {n_fam_all} 条来源路线）</div>
<div class="metric"><b>{n_lit}</b>文献/出处行</div>
<div class="metric"><b>{n_olddup}</b>旧库同图/同字节去重（不计数）</div>
<div class="metric"><b>{n_scope}</b>范围/载体排除（不计数）</div>
<div class="metric"><b>{stricts}</b>严格准入净增</div>
<div class="metric"><b>{pubs}</b>可发布净增</div>
<div class="metric"><b>{n_blocked}</b>受阻/失效URL汇总行（Wayback有快照 {n_snap_hit}）</div>
</div>
<div class="warn"><b>口径：</b>本轮 {n_net} 幅全部为内部研究级（internal-only），未取得可分发许可与肖像同意，严格与可发布净增均为 0；不创建正式验收记录、不改旧账。人物年龄、性别、婚姻、民族、支系只录原注或报道明文；不据外观推断。仅使用公开无登录的网页存档服务（web.archive.org 公开快照；archive.today 返回验证码页即停），未登录、未绕访问限制、未联系任何机构、未访问原站补图、未上传图片。原件、页面快照、联系表与图报均在 Git 忽略目录 evidence/cache/atlas-collection-archive/，本目录仅提交安全文本。</div>
<p class="note"><b>分别计数：</b>严格准入净增 0；可发布净增 0；研究级净新 24（云龙县9、大理州展陈语境4、周城7、海东1、上关1、宾川2）。<b>找回来源：</b>文旅头条云龙梨花节2023（首轮TLS失败，9图）、红河州政府白族服饰精品展讯2022（首轮TLS失败，4图）、云南网省博白族服饰精品展2020（首轮17图403，3图净新）、云南网转新华网宾川刺绣2021（round2两图403/未取，2图净新）、人民网云南白族扎染2024（首轮TLS主机名不匹配，6图净新）；另恢复5篇仅文字历史页（张胜温画卷展演/新浪博客/王秉秀2021/中国国家地理白族/杨芝雄2022）及1篇范围外页（开远民族服饰展）。<b>止点：</b>云南网凤羽页、洱源县政府凤凰帽页、微信公开文章5篇、今日头条、丽江融媒九河两域名、大理日报数字报及附件、搜狐/360doc/天眼查/小红书等均无Wayback快照或仅门户快照；archive.today 5镜像验证码页停止。详见 blocked-urls.csv 与 search-log.csv。</p>
</section>
<section id="method"><h2>二 · 方法、基线与去重</h2>
<p class="note">先读本区规范（00-standards/01-evidence、05-output、06-ethics-consent、17-storage）与只读参照 atlas-collection 第一至六轮 search-log.csv/README/handover.md、atlas-evidence-index 既有索引；汇总1–6轮受阻/403/超时/验证页/登录墙/失效URL <b>93 条</b>（blocked-urls.csv；含81条关键词命中与12条示例变体）。以round1–6 docs/cache、atlas-evidence-index build、atlas-form-pilot 与主仓01-evidence重建旧库：<b>7,102个旧SHA-256、1,793个旧URL、4,738个旧图64位dHash</b>（扫描6,335个图像文件；排除并行未提交round8/9与本轮archive缓存）。本轮通过 web.archive.org availability API 逐条查询，对<b>有快照的历史页</b>用 <code>web.archive.org/web/&lt;ts&gt;</code> 读取页面、用 <code>im_</code> 取原图；共提取并下载37幅候选存档图，逐图计算SHA-256与64位dHash。SHA-256优先：3幅与旧库同字节；dHash提示≤6者并排目检：5幅为旧库同画面（异字节/异压缩），均排除；另5幅按范围/载体排除（页尾小图、展讯海报、扎染玩具、扎染壁画、巨幅扎染作品）；<b>纳入研究24幅（SHA/dHash均唯一）</b>。旧库同图/同字节8 + 范围排除5 + 纳入24 = 37。候选、存档URL与dHash见 dedup.csv；逐条复核见 review.csv。</p>
<p class="note"><b>存档限制：</b>Wayback仅能读取已公开存档页与存档图，不绕过原站TLS/403/验证码/登录；archive.today 及 archive.ph/is/vn/md 均返回“One more step/Please complete the security check”验证码页，按规则停止；图片请求404/未存档时只保留正文文献，不访问原站补图。</p>
</section>
<section id="restored"><h2>三 · 找回来源与止点</h2>
<h3>1) 文旅头条《云龙梨花节万亩梨园上演民族服饰大秀》2023-03-18（首轮TLS失败）</h3>
<p class="note">Wayback存档页2025-10-23可读；正文述云龙梨花节梨园民族服饰走秀，文末署“兰庆枫、孙兵 图”，正文记云龙山地白族服饰（包头、上衣、围腰、绣花鞋、挂包；长围腰层次）。取9幅正文配图（第10幅为764×73页尾小图排除），无逐图题注，归云龙县层级（村寨未注）。净新9。</p>
<h3>2) 红河州人民政府/红河州博物馆《蝴蝶泉边好梳妆——白族服饰精品展》展讯 2022-07-13（首轮TLS失败）</h3>
<p class="note">存档页2026-01-24可读，5幅配图中第1幅为展讯海报（排除），取展柜头饰围腰绣件、展柜人台多套服饰、绣花围腰局部、室外白族服饰人群共4幅；无逐图题注；图片带“红河州博物馆”水印；仅展陈/活动语境，归白族服饰精品展语境，净新4。</p>
<h3>3) 云南网《白族服饰精品展将于6月13日在云南省博物馆启幕》2020-06-10（首轮17图403）</h3>
<p class="note">存档页2026-02-16可读；7幅“云南省博物馆 供图”逐幅有展品名图注。周城新郎服/剑川金华新娘服/白族绕三灵服装3幅与旧库同字节；洱源腊坪白族新娘服与旧库culture.yunnan.cn 2020-06-10同画面（dHash 5，并排目检同幅）排除；净新3：<b>周城白族新娘服</b>（dali-zhoucheng）、<b>海东老年赶会服</b>（dali-haidong）、<b>上关鱼尾帽金花服</b>（dali-shangguan）。图注只到展品名/展签地名；穿戴者身份、年龄、婚况未注；“老年/金花”为展签服式用途类别。</p>
<h3>4) 新华网（云南网转）《云南宾川：白族刺绣 指尖上的幸福传承》2021-07-09（round2两图403/未取）</h3>
<p class="note">存档页2021-07-12可读；6幅配图无逐图题注、带新华网水印。4幅与round3宾川融媒binchuan-04/10/11/14同画面（dHash 0–3，并排目检同帧异压缩）排除；净新2：绣花鞋一对、拱形绣花件一对（原图未注明童帽或挂饰，未确认）。归宾川鸡足山镇沙址村委会报道语境。</p>
<h3>5) 人民网云南《蓝白之间 在大理见证白族扎染之美》2024-06-08（首轮TLS主机名不匹配）</h3>
<p class="note">存档页分页1–9（2026-11-26）均200，9幅图注逐页可读。取6幅：晒扎染布料（工艺语境）、扎染店扎染服饰与提包、段银开晾晒2幅、段银开（左）与作坊师傅1幅、作坊教学体验1幅；玩具/壁画/巨幅扎染作品3幅范围排除。正文述大理市喜洲镇周城村与国家级非遗传承人段银开；图注绑定段银开姓名（图04/05/06）；年龄/婚况未注。净新6。</p>
<h3>6) 仅恢复文字、配图未存档的历史页（净新0图）</h3>
<p class="note">文旅头条《张胜温画卷中的白族服饰研究成果展演》2023-02-05（存档页2026-07-18，9幅配图404）；新浪博客《风花雪月云南篇》2008-01-18（存档页2026-11-01，图注文字可读，配图无存档）；云南网转人民日报《苍山洱海入画来》2021-11-30（存档页2022-01-24，唯一版面图无存档；round6已另取原刊图）；中国国家地理《白族》2011年第02期（存档页2024-12-14，4幅配图无存档）；鹤庆县政府《醉美鹤庆》2022-12-22（存档页2026-03-02无配图，文字与round6一致）；开远市政府《开远民族服饰线上展》2026-07-02（存档页2026-08-17为彝族/苗族/壮族服饰，无白族，按范围排除）。</p>
<h3>7) 主要止点</h3>
<p class="note">云南网/中华网凤羽白族服饰2024（_all/_1/无_all/m.china.com均无快照；原轮次多次超时）；洱源县政府凤凰帽页（无快照；原页live可读且3图旧库同字节）；微信公开文章5篇（无快照；原轮次验证页）；今日头条鹤庆甸南新娘装（无快照；原轮次JS壳）；丽江融媒九河（ljw.e.lijiang.cn与www.lijiang.cn均无快照；原轮次403）；大理日报14条URL中仅3条live可读页有快照（round1/2已处理），数字报dlzrm.cn及附件无快照；搜狐受阻文章、360doc、天眼查登录墙、小红书登录/JS壳、武汉长江网/保山网/大理州政府页等均无快照。archive.today 5镜像均验证码页，未绕过。</p>
</section>
{sections}
<section id="literature"><h2>四 · 文献与出处</h2>
{lit_table}
</section>
<section id="dedup"><h2>五 · 去重、范围排除与逐图清单</h2>
<div class="panel">{extra_table}</div>
<h3>旧库同图/同字节去重（{n_olddup}幅，不计数）</h3>
{olddup_table}
<h3>范围/载体排除（{n_scope}幅，不计数）</h3>
{scope_table}
<h3>37候选全量去重表</h3>
{dedup_table}
<h3>逐图元数据</h3>
{delta_table}
<h3>来源路线汇总</h3>
{src_table}
<h3>支系范围（36档）</h3>
{scope_br}
<h3>人物原注与图-人绑定边界</h3>
{people_table}
</section>
<section id="blocked"><h2>六 · 第一至六轮受阻/失效URL汇总与Wayback结果</h2>
<p class="note">共 {n_blocked} 行（blocked-urls.csv）；下表列Wayback有快照或非“无快照”结论的记录（含仅门户/已处理页面）。其余无快照记录已逐行保留在CSV：微信具体文章5篇、今日头条、丽江融媒、云南网凤羽页各变体、洱源县政府凤凰帽页、搜狐/360doc/天眼查/小红书等。archive.today 5镜像（archive.today/ph/is/vn/md）均返回验证码页，无内容可取，未绕。</p>
{blocked_table}
</section>
<section id="logs"><h2>七 · 检索日志与换路止点</h2>
{search_table}
</section>
<section id="handover"><h2>八 · 交接断点与复跑</h2>
<p class="note">全部新增为内部研究级；无许可/肖像同意，严格与可发布0；不得据本轮图开正式四视图/卡面/发布。人物姓名/年龄/婚况/支系只录原注：段银开（女，国家级非遗传承人，周城村；图注绑定图04/05/06）；杨雅莉、杨菊梅仅正文引语无逐图绑定；董孟良为摄影署名非人物。云龙9图归云龙县层级（村寨未注）；红河展讯4图归白族服饰精品展语境（dali-yunnan）；省博3图按图注展签归周城/海东/上关；宾川2图归宾川鸡足山镇沙址村委会报道语境；周城6图扎染包含布料工艺/教学语境（图01/07）与服饰/人物（图03/04/05/06）。原件、页面快照、联系表、显示副本与单文件报告均在忽略目录 evidence/cache/atlas-collection-archive/，不入库、不推送、不改旧账。未重算研究矩阵格；索引侧如需并入，按evidence/review字段重算。</p>
<p class="note">{e(offline_note)}</p>
<p class="note"><b>复跑：</b><code>python3 docs/atlas-collection-archive/build_report.py</code> 重建报告与 report-image-map.csv；离线验收脚本命令见 verification.md；重建后需重跑离线脚本并核对内嵌哈希。</p>
</section>
</main></body></html>'''

(OUT / 'atlas-collection-archive-report.html').write_text(html_doc, encoding='utf-8')
b = (OUT / 'atlas-collection-archive-report.html').read_bytes()
print('report', OUT / 'atlas-collection-archive-report.html', len(b), hashlib.sha256(b).hexdigest())
print('figures', len(figs), 'dedup', len(ded), 'blocked rows', len(blocked))
