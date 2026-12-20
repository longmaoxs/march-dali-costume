# -*- coding: utf-8 -*-
"""生成第八轮定向公开补证单文件嵌图报告与逐图映射。
运行：python3 docs/atlas-collection-round8/build_report.py
原件在忽略目录 evidence/cache/atlas-collection-round8/originals/；报告内嵌等比显示副本（非原件字节）。
"""
import base64, csv, hashlib, html, io, json
from datetime import datetime
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-round8'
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
                       ('年龄原注','age'),('性别原注','gender'),('婚况原注','marital_status'),('民族原注','ethnicity')]:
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
scope_table = table(scope_rows, ['cid','family','reason','decision'], ['候选','家族','说明','决定'])
lit_table = table(lit, ['record_id','author','title','publisher','published_at','source_url','quote'], ['编号','作者/机构','题名','出版/站点','日期','URL（纯文本）','原文摘录'])
search_table = table(search, ['seq','route','public_status','candidates_or_pages','net_new','stop_or_switch','notes'], ['#','路线','公开状态','候选/页','净增','换路/止点','备注'])
src_table = table(src, ['family_id','family_name','channel','net_new_images','dedup_old_or_alias','literature_rows','strict','publishable','notes'], ['家族','名称','通道','净新图','旧图/去重','文献行','严格','可发布','备注'])
scope_br = table(scope, ['branch','name','r8_scope','net_new_images','literature_rows','strict_delta','publishable_delta','note'], ['支系','名称','本轮范围','净新图','文献行','严格','可发布','说明'])
people_table = table(people, list(people[0].keys()), ['人物ID','姓名','性别原注','年龄原注','婚姻原注','村籍原注','原注事实','图-人绑定边界'])
extra_table = table([{'k': k, 'v': v} for k, v in {
    '候选总数': len(ded), '纳入研究(净新画面)': n_net, '旧库同图/同字节去重': n_olddup, '候选内部重复': n_cdup,
    '范围/低相关排除': n_scope, '未归支系': sum(1 for r in ev if not r['branch']), '归支系': sum(1 for r in ev if r['branch']),
    '严格净增': stricts, '可发布净增': pubs, '文献行': n_lit, '来源路线/家族': n_fam_all,
    '旧库基线': '6,275 SHA / 1,718 URL / 2,808 dHash（扫描5,989图像文件）'}.items()], ['k', 'v'], ['口径','数值'])
rev_new = [r for r in rev.values() if r['decision'] == 'new-research']
review_table = table(rev_new, ['cid','decision','age_attested','gender_attested','marital_attested','ethnicity_attested','branch_attested','review_note'], ['候选','决定','年龄原注','性别原注','婚况原注','民族原注','支系归属','复核备注'])
delta_table = table(delta, ['record_id','width','height','bytes','dhash','caption'], ['记录ID','宽','高','字节','dHash','图注'])

priority_html = '''
<h3>1) 少年男 / 青年男（实名与逐图题注边界）</h3>
<p class="note">新增可核实名线索与图：①<b>施达</b>（2000年出生，2020年10月20岁，鹤庆县/甸南，白族服饰（鹤庆甸南白族刺绣）县级非遗代表性传承人，师从杨文焕）：新华网/云南文明网2022-11-14图3“施达在指导年轻学徒（视频截图）”直接图注绑定1图（净新1）；云南网2025-09-18“我们是寨子的明星”施达段3新图、大理新闻网2025-02-25施达段图1新图均无逐图题注，只作报道语境，不据外观绑定。②<b>张鸿林</b>（00后白族小伙，宾川县大营镇萂村，2023-02县级刺绣非遗传承人，6岁学绣，师从杨文焕）：开屏新闻2025-10-16取6新图、大理新闻网2025-10-13张鸿林段2图；逐图无题注，不绑定姓名，仅文本实名。③<b>杜宇峰</b>（00后白族小伙，洱源县右所镇西湖村，2024年云南师范大学毕业，霸王鞭）：大理新闻网2025-10-13图17图注“左一为杜宇峰”直接绑定1图。④文本线索：云龙长新完小<b>8岁白族男孩张思阳</b>（金台资讯/大理发布2025-12-25，配图不可公开取源，0图）。仍无具名未成年人“少年男”同人正/侧/背与监护人同意。</p>
<h3>2) 少女 / 婚礼双方 / 婚后回门 / 新娘服饰</h3>
<p class="note">①<b>婚礼双方/新娘服饰</b>：人民网云南频道2025-05-12鹤庆甸南刺绣8页图组取7新，逐页图注含“白族姑娘为同伴佩戴云肩”“白族姑娘展示甸南新娘装”“杨文焕为白族姑娘穿戴新娘装”“杨文焕正在刺绣教学”等，直接绑定杨文焕2图与新娘装展示2图；中国民族文化资源库（来源大理州政府网）图9“（鹤庆甸南新娘装）”与图10“（剑川中年妇女服饰 欧阳子龙 摄影）”直接图注，补新娘装与中年妇女服饰；大理新闻网2025-02-25取10新（含新娘装“甜茶装”说明、盘盘帽/童帽/绣品）。②<b>婚后回门</b>：大理日报2026-05-13《白族婚俗》（母锡鹏）全文补“第三天，回门认亲家”与哭嫁/掐新娘文本，整版版面图不含可用单幅、0新；腾讯新闻·大理融媒2025-09-01《白族婚礼“三天闯关”》补“第三关·后喜：回门祭祖/四手敬茶”文本，但配图inews.qq.com返回403（含Referer重试仍403），按规则停止取图、0图。③<b>新娘服饰分区文字</b>：腾讯新闻·大理融媒2026-01-08《大理新娘服饰》可读全文并下载24组多尺寸图，去重后全部为round4 tencent-bride旧画面（0净新），仅补周城高顶绣球帽/剑川兔耳帽/云龙关坪/鹤庆/甸南/洱源/金花服分区文字与图源（憨憨色色团团/李小张）。④<b>少女</b>：本轮未获具名未成年少女同人图；字龙飞（15岁起学绣，现年龄未注）仅文本；云南日报预览页4位奶奶为老年；未以“姑娘/孙女/女孩”等画面外观推年龄婚况。</p>
<h3>3) 丧葬</h3>
<p class="note">宾川县融媒体中心2026-05-07《【非遗宾川·萂村拾韵】古礼寄哀思 归魂赴心安——萂村白族丧葬习俗》公开可读，图文署《萂村——非物质文化文献档案》，补“披麻戴孝/白孝帕/引魂幡/纸钱纸马/哭丧调/骨灰盒/长子抱灵位”等完整原文；16幅配图经SHA逐一比对全部与旧库同字节（0净新），按同源无净新停止取图、只补文本与来源。仍无逐图人物姓名/辈分/年龄/监护人/授权；未新增丧葬人物图。</p>
<h3>4) 老年（实名、年龄、村籍、民族原注与同人多角度）</h3>
<p class="note">①云南日报-云新闻预览页2025-04-15《4位大理奶奶身怀绝技走红网络》（来源云南老年报；48小时预览页）4图逐图图注实名：<b>杨富花</b>（73岁，洱源邓川人，白族奶奶，大理古城摆摊；杨维琦摄）、<b>何小从</b>（81岁，洱源县右所镇梅和村；金杰摄）、<b>杨来发</b>（88岁，周城村，白族阿奶，手工织布传承人；受访者供图）、<b>杨若前</b>（82岁，凤羽古镇，白族老人，1942年生；董孟良摄）；腾讯新闻·大理融媒2025-03-10稳定镜像补杨来发织布1新帧（并核王秉秀绘画/画作2帧非本轮服饰主体排除）。②新华网2024-08-05《杨桃应》4新（郭康摄，逐图图注；含杨桃应与孙女刺绣；第5图旧库同帧排除）；云南网2026-05-13《杨富芬》10新（69岁，大理市凤仪镇锦阜村，市级非遗刺绣传承人；无逐图题注不绑人）；云南网2025-11-14《凤羽“姑妮姆”合唱团》7新+云南日报-云新闻2025-11-25预览4新（白族奶奶，40人，平均近70岁，团长赵尔顺年近古稀，蓝色凤羽传统服饰/“凤羽蓝”）；云南网怒江频道2025-01-03<b>张岳芳</b>（兰坪县金顶镇文兴社区永安小区，白族刺绣传承人）4新；大理新闻网2025-07-31/08-28《凤羽百位白族女性肖像展》采风18新，补<b>杨润梅78岁、张德贤68岁、段瑞珍88岁（家族五代裁缝/缝制嫁衣）、赵银弟81岁、李红义67岁、杨若前</b>及“段奶奶和闺蜜合影”图注；大理新闻网2026-08-02<b>杨文焕</b>6新帧（1959生与年过七旬并存）。③同人同套多角度：杨文焕（人民网图3/4直接图注+2026稿6新帧+round6旧8帧）为同人多角度最完整者，但均为甸南妇女装/工作教学，非全套新娘装正/侧/背全身；张岳芳（4图同套蓝衣高头饰）为同人同套多角度半身/教学/绣绷，无背面全身；杨桃应（图1/图4等）同店同装但图注仅部分点名；段瑞珍仅图10“段奶奶+闺蜜”。</p>
<h3>5) 实名与图-人绑定边界、去重与授权</h3>
<p class="note">本轮严格区分“逐图图注直接绑定”（如人民网杨文焕2图、新华网杨桃应与孙女、云南日报4奶奶、中国民族文化资源库新娘装/剑川服饰、云南文明网施达指导学徒、大理新闻网“左一为杜宇峰”）与“报道主题/正文点名但逐图无题注”（张鸿林、施达多数图、杨富芬、张岳芳、杨文焕多数图、凤羽奶奶肖像等）；后者在 evidence.csv 的 person_or_object/identity_basis/limits 中明确“未逐图绑定”，不据外观推断年龄/婚况/民族/支系。全部来源均未见可分发许可，人物照无肖像同意；严格与可发布净增均为0。微信（民族画报2013阿华/云南日报原文等）验证页、学习强国JS壳、腾讯婚礼稿配图403、中国民族报旧文镜像超时/403、大理日报白族婚俗仅整版版面等均为止点，未绕、未上传、未联外。</p>
'''

html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>第八轮定向公开补证 · 单文件嵌图报告</title>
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
<h1>第八轮定向公开补证 · 单文件嵌图报告</h1>
<p>独立第八轮目录 docs/atlas-collection-round8 ｜ 生成时间 {datetime.now().strftime('%Y-%m-%d %H:%M')} CST ｜ 全部图片内嵌，无外部资源</p>
<p><nav><a href="#summary">摘要</a><a href="#method">方法与基线</a><a href="#findings">主题发现</a><a href="#gallery">逐图图注</a><a href="#literature">文献</a><a href="#dedup">去重与排除</a><a href="#logs">检索与止点</a><a href="#handover">交接断点</a></nav></p>
</header>
<main>
<section id="summary"><h2>一 · 摘要</h2>
<div class="metrics">
<div class="metric"><b>{n_net}</b>净新画面（唯一SHA {uniq_sha}；唯一dHash {uniq_dh}）</div>
<div class="metric"><b>{n_fam_net}</b>有净新画面的来源家族（含0新增路线共 {n_fam_all} 条）</div>
<div class="metric"><b>{n_lit}</b>文献/出处行</div>
<div class="metric"><b>{n_olddup}</b>旧库同图/同字节去重（不计数）</div>
<div class="metric"><b>{n_scope}</b>范围/低相关排除（不计数）</div>
<div class="metric"><b>{n_cdup}</b>候选内部重复（不计数）</div>
<div class="metric"><b>{stricts}</b>严格准入净增</div>
<div class="metric"><b>{pubs}</b>可发布净增</div>
</div>
<div class="warn"><b>口径：</b>本轮 {n_net} 幅全部为内部研究级（internal-only），未取得摄影再分发许可与肖像同意，严格与可发布净增均为 0；不创建正式验收记录、不改旧账。人物姓名、年龄、性别、婚姻、民族、支系只录原注或报道明文；不以外观推断；不将报道主题/正文语境强行绑定到无逐图题注的个人。仅公开网页：未登录、不取视频帧、不绕验证码/付费/登录限制、未联系任何机构、未上传图片、未出正式图。原件、页面快照、联系表与图报均在 Git 忽略目录 evidence/cache/atlas-collection-round8/，本目录仅提交安全文本。</div>
<p class="note">构成：洱源·凤羽30（云南网姑妮姆7+云新闻预览4+凤羽肖像展采风11次13+12次5+云南日报4奶奶杨若前1）；鹤庆·甸南28（人民网图组7+大理新闻网施达/甸南10+杨文焕新6+云南网施达段3+民族文化资源库新娘装1+新华网施达视频截图1）；大理市凤仪/银桥10（云南网杨富芬10）；宾川8（开屏张鸿林6+大理新闻网张鸿林段2）；鹤庆县4（新华网杨桃应与孙女4）；兰坪4（云南网张岳芳4）；洱源邓川/右所3（云南日报预览杨富花1+何小从1+大理新闻网杜宇峰1）；周城2（云南日报预览杨来发1+QQ大理融媒织布1）；剑川1（民族文化资源库剑川中年妇女服饰1）；未归支系4（民族文化资源库白族服饰专题4）。</p>
</section>
<section id="method"><h2>二 · 方法、基线与去重</h2>
<p class="note">以全部既有 docs/cache（round1–6、atlas-evidence-index build、atlas-form-pilot、主仓 01-evidence 及同级在制缓存）只读重建查重库：<b>6,275 个旧 SHA-256、1,718 个来源/媒体 URL、2,808 个旧图 64 位 dHash</b>（扫描 5,989 个图像文件）。本轮下载 {len(ded)} 个候选文件逐图计算 SHA-256 与 64 位 dHash；先查完整 SHA 命中，再列 dHash 最近距离；≤6 或人工怀疑者逐对原图并排目检，旧库命中以字节或像面对读确认。结果：{n_net} 纳入研究、{n_olddup} 旧库同图/同字节/旧画面（含多尺寸副本与既有本地缓存）、{n_cdup} 候选内部重复、{n_scope} 范围/低相关排除；纳入图 SHA 与 dHash 均唯一。</p>
<p class="note"><b>去重与换路：</b>①大理日报2026-01-06云龙山地图14、大理日报2026-08-10洱源夫妻图9、大理文旅2022甸南图7、云南网省博展2020图7、宾川融媒2026丧葬图16全部与旧库同字节/同画面（0净新）→只补文献/实名文本；②腾讯新闻2026-01-08大理新娘服饰24组多尺寸图去重后全为round4 tencent-bride旧画面（0净新）→止；③人民网图8、新华网杨桃应图5、开屏张鸿林图2、云南网施达段图2等均与旧库/候选同帧排除；④新华网施达2022图1/2虎头帽旧帧排除，仅取图3施达指导学徒；⑤凤羽肖像展/姑妮姆/杨富芬/张鸿林/施达等无逐图题注者，只在正文/people.tsv 记原注事实，不逐图绑人。</p>
<p class="note"><b>视觉复核：</b>全部候选按来源生成联系表（忽略目录 qa/contact-*.jpg）过眼；旧画面/同帧/疑似重复（borderline pairs 等）逐对并排目检；纳入图逐图核对原文图注/段落位置与摄影署名。所有图片仅本地研究，不公开上传。</p>
</section>
<section id="findings"><h2>三 · 主题定向发现</h2>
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
<p class="note">全部候选 {len(ded)} 条：净新研究 {n_net}，旧库同图/同字节/旧画面 {n_olddup}，候选内部重复 {n_cdup}，范围/低相关排除 {n_scope}。</p>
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
<p class="note"><b>严格与可发布：</b>0 / 0。全部来源未见可分发许可；人物照无肖像同意；微信验证页/学习强国JS壳/腾讯配图403/报纸整版/手机预览页均按规则停止；未出正式图、未创建正式验收记录、未改旧账。</p>
<p class="note"><b>本轮所填：</b>少年男/青年男实名线索（施达图注绑定1图+3新帧、张鸿林6+2新帧文本实名、杜宇峰图注“左一”1图、8岁张思阳仅文本）；婚礼双方/新娘服饰图注（人民网白族姑娘展示甸南新娘装/杨文焕穿戴教学、民族文化资源库鹤庆甸南新娘装/剑川中年妇女服饰）；回门文本（大理日报白族婚俗+腾讯婚礼三天闯关）；丧葬重查（宾川融媒16图全旧、补完整丧葬原文）；老年实名（4位大理奶奶逐图图注、杨桃应与孙女、姑妮姆/凤羽蓝、杨富芬69岁、张岳芳、凤羽肖像展杨润梅78/张德贤68/段瑞珍88/赵银弟81/李红义67/杨若前、杨文焕1959生并存）。</p>
<p class="note"><b>未获/止点：</b>①同人同套正/侧/背全身照仍未形成（杨文焕多角度但非新娘装全套；张岳芳同套多角度半身无背面；其他无逐图绑定）；②少年男/少女具名未成年人同人正侧背与监护人肖像同意仍0；婚礼双方实名新人+回门实穿图0（腾讯婚礼稿配图403、大理日报版面图排除）；③丧葬无净新图且无逐图人物身份；④邓川服饰、六合/中江白族、阿石寨、喜洲本村、黑布帕等旧缺口本轮未获净新（见 search-log.csv 与 branch-scope.csv）；⑤民族画报2013阿华/学习强国鹤庆甸南/中国民族报旧文镜像均止点未绕。</p>
<div class="warn"><b>离线核验：</b>{e(offline_note)} 原件 SHA-256、内嵌显示副本 SHA-256 与逐图映射见 report-image-map.csv；图片、联系表、页面快照与报告 HTML 均在 Git 忽略目录，仅安全文本入本地提交，不推送。</div>
</section>
</main></body></html>'''

outp = OUT / 'atlas-collection-round8-report.html'
outp.write_text(html_doc, encoding='utf-8')
print('report', outp, outp.stat().st_size, 'bytes; figures', len(figs))
print('report sha256', hashlib.sha256(outp.read_bytes()).hexdigest())
