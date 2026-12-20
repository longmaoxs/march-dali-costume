# -*- coding: utf-8 -*-
"""生成第五轮三项目标定向重查单文件嵌图报告与逐图映射。
运行：python3 docs/atlas-collection-round5/build_report.py
原件在忽略目录 evidence/cache/atlas-collection-round5/；报告内嵌等比显示副本（非原件字节）。
"""
import base64, csv, hashlib, html, io, json
from datetime import datetime
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT/'evidence'/'cache'/'atlas-collection-round5'
OUT = CACHE/'report'; DISP = OUT/'display'; DISP.mkdir(parents=True, exist_ok=True)
def rc(name):
    with (HERE/name).open(encoding='utf-8') as f: return list(csv.DictReader(f))
ev = rc('evidence.csv'); rev = {r['cid']: r for r in rc('review.csv')}; ded = rc('dedup.csv'); lit = rc('literature.csv'); src = rc('sources.csv')
search = rc('search-log.csv'); capup = rc('caption-updates.csv'); pub = rc('publication-info.csv'); scope = rc('branch-scope.csv')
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
    for label, key in [('支系','branch'),('地点','locality'),('部件','parts'),('视角','view'),('状态','wear_state'),('类别','person_or_object'),('身份/角色','role'),('场合','occasion'),('年代','era'),('年龄原注','age'),('性别原注','gender'),('婚况原注','marital_status')]:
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
    h = f'<table class="{cls}"><thead><tr>'+''.join(f'<th>{e(x)}</th>' for x in headers)+'</tr></thead><tbody>'
    for r in rows:
        h += '<tr>'+''.join(f'<td>{e(str(r.get(c, "")))}</td>' for c in cols)+'</tr>'
    return h+'</tbody></table>'
n_net = len(ev); n_fam_net = len(set(r['family_id'] for r in ev)); n_fam_all = len(src); n_lit = len(lit)
n_olddup = sum(1 for r in ded if r['decision']=='excluded-dup-old'); n_scope = sum(1 for r in ded if r['decision']=='excluded-scope'); n_cdup = sum(1 for r in ded if r['decision']=='excluded-dup-candidate')
stricts = sum(int(r['strict_delta']) for r in ev); pubs = sum(int(r['publishable_delta']) for r in ev)
uniq_sha = len(set(r['sha256'] for r in ev)); uniq_dh = len(set(r['sha_dhash'] for r in ev))
offline_note = '离线验收未运行或未通过，见 verification.md。'
oqa = CACHE/'offline-qa.json'
if oqa.exists():
    try:
        q = json.loads(oqa.read_text()); c = q['checks'][0]
        offline_note = f"离线验收：空目录副本、断网并禁用缓存；视口1280/390下解码 {c['decoded']}/{c['images']} 幅，全部 data:image 内嵌，外部链接 {c['externalLinks']}、外部资源 {c['externalResources']}、无横向溢出（详见 verification.md）。"
    except Exception: offline_note = '离线验收文件存在但未解析。'
olddup_rows = [d for d in ded if d['decision']=='excluded-dup-old']
olddup_table = table(olddup_rows, ['cid','short' if False else 'family','sha256','nearest_old_dhash_distance','decision','reason'], ['候选','家族','SHA-256','旧库dHash最近','决定','说明'])
scope_rows = [d for d in ded if d['decision']!='new-research' and d['decision']!='excluded-dup-old']
pub_table = table(pub, ['field','value','source','verification'], ['项目','内容','来源','核验'])
cap_table = table(capup, ['image_index','round4_included','round4_record_id','original_caption_or_context','view_and_same_person_note','rights_status'], ['图序','round4','round4记录','原文题注/上下文','视角/同人/回门线索','授权状态'])
lit_table = table(lit, ['record_id','author','title','publisher','published_at','source_url','quote'], ['编号','作者/机构','题名','出版/站点','日期','URL（纯文本）','原文摘录'])
search_table = table(search, ['seq','route','public_status','candidates_or_pages','net_new','stop_or_switch','notes'], ['#','路线','公开状态','候选/页','净增','换路/止点','备注'])
src_table = table(src, ['family_id','family_name','channel','net_new_images','dedup_old_or_alias','literature_rows','strict','publishable','notes'], ['家族','名称','通道','净新图','旧图/去重','文献行','严格','可发布','备注'])
scope_table = table(scope, ['branch','name','r5_scope','net_new_images','note'], ['支系','名称','本轮范围','净新图','说明'])
people_table = table(people, list(people[0].keys()), ['人物ID','姓名','性别原注','年龄原注','婚姻原注','村籍原注','原注事实','图-人绑定边界'])
extra_table = table([{'k':k,'v':v} for k,v in {
 '候选总数':len(ded),'纳入研究(净新画面)':n_net,'旧库同图/同字节去重':n_olddup,'候选内部重复':n_cdup,'范围/低相关排除':n_scope,
 '未归支系':sum(1 for r in ev if not r['branch']),'归支系':sum(1 for r in ev if r['branch']),
 '严格净增':stricts,'可发布净增':pubs,'文献行':n_lit,'来源路线':n_fam_all}.items()], ['k','v'], ['口径','数值'])
html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>第五轮三项目标定向重查与补证 · 单文件嵌图报告</title>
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
<h1>第五轮三项目标定向重查与补证 · 单文件嵌图报告</h1>
<p>独立第五轮目录 docs/atlas-collection-round5 ｜ 生成时间 {datetime.now().strftime('%Y-%m-%d %H:%M')} CST ｜ 全部图片内嵌，无外部资源</p>
<p><nav><a href="#summary">摘要</a><a href="#method">方法与基线</a><a href="#findings">三项发现</a><a href="#captions">彩龙逐图题注</a><a href="#publication">画册刊印信息</a><a href="#gallery">逐图图注</a><a href="#literature">文献</a><a href="#dedup">去重与排除</a><a href="#logs">检索与换路</a><a href="#handover">交接断点</a></nav></p>
</header>
<main>
<section id="summary"><h2>一 · 摘要</h2>
<div class="metrics">
<div class="metric"><b>{n_net}</b>净新画面（唯一SHA {uniq_sha}；唯一dHash {uniq_dh}）</div>
<div class="metric"><b>{n_fam_net}</b>有净新画面的来源家族（共核 {n_fam_all} 家）</div>
<div class="metric"><b>{n_lit}</b>文献/出处行</div>
<div class="metric"><b>{n_olddup}</b>旧库同图/同字节去重（不计数）</div>
<div class="metric"><b>{n_scope}</b>范围/低相关排除（不计数）</div>
<div class="metric"><b>{n_cdup}</b>候选内部重复（不计数）</div>
<div class="metric"><b>{stricts}</b>严格准入净增</div>
<div class="metric"><b>{pubs}</b>可发布净增</div>
</div>
<div class="warn"><b>口径：</b>本轮 {n_net} 幅全部为内部研究级（internal-only），未取得可分发许可与肖像同意，严格与可发布净增均为 0；不创建正式验收记录、不改动旧账。所有人物年龄、性别、婚姻、民族、支系只记原注或报道明文；未据外观推断身份。仅公开网页：未登录、未取视频帧、未绕验证码/付费限制、未联系任何机构、未上传图片、未出正式图。</div>
<p class="note">构成：凤羽支系4图（中国妇女网2025-12-10凤凰帽/布扎3图：张灼燕、凤凰帽、赵小会90岁；云南网2025-04-10乡村博物馆“田家乐”展演1图）；宾川萂村13图（2018又凡旧文镜像9图：金花近照88岁/教女裁缝/白族古装长衫坎肩与花边细节；2025-06-03大理日报传承人合影1图；2026-03-03宾川融媒3图：群众服饰合影、玄金花段落后配图、李水玉/赵志鹏段间配图）；鹤庆甸南净新0图，但补录彩龙社区2021帖18图逐图原文题注、作者“新娘子就是我”自述、评论与回门/新妇装线索。</p>
</section>
<section id="method"><h2>二 · 方法、基线与去重</h2>
<p class="note">以全部既有docs/cache（含轮1–4、索引build、form-pilot、主仓01-evidence）重建查重库：5,622个旧SHA-256、1,535个来源/媒体URL、2,252个旧图64位dHash（扫描3,269个图像文件）。本轮候选94个文件逐图计算SHA-256与dHash；先查完整SHA命中，再列dHash最近距离，≤6或人工怀疑者一律原图并排目检；旧库命中以字节或像面对读确认。本轮34个旧库同图/同字节、2个候选内部重复、41个范围/低相关排除、17个纳入研究；纳入图SHA与dHash均唯一。</p>
<p class="note"><b>换路与止点：</b>①凤羽：《大理独具特色的凤羽白族服饰》yunnan.china.com 3个变体与web_fetch均连接超时，WeChat多链接返回验证页，县政府3图重下与旧库同字节，学习强国/七彩云端纯文本无图 → 换路至中国妇女网2025-12-10与云南网2025-04-10，得净新4图；凌峰原刊新帧/授权仍未获。②甸南：彩龙2021帖重取SSR payload/渲染页得18图逐图原文题注与作者自述，18图旧库同字节0净增；作者2023妹妹婚礼帖不同人/未注甸南 → 排除，换路无新增。③玄金花/画册：2026-01-14画册刊印稿31图均旧候选；2026-03-03/03-24高分辨率图与旧库画册页多同画面；换路至2018又凡旧文公开镜像（9新）、2025-06-03大理日报（1新）、2026-03-03宾川融媒（3新）；画册原摄影文件/ISBN/出版社/授权书均未获。</p>
<p class="note"><b>视觉复核：</b>全部候选按来源生成联系表（4–12格）过眼；高风险旧画面（dHash低/同页裁切）逐对并排复核；彩龙2021帖以页面渲染DOM顺序确认“文字在前、图片在后”的逐图题注结构。联系表在忽略目录 qa/。</p>
</section>
<section id="findings"><h2>三 · 三项目标发现</h2>
<h3>1) 凤羽支系与凤凰帽原刊重查</h3>
<p class="note">《大理独具特色的凤羽白族服饰》（云南网2024-10-10，赵春燕/赵会明；中华网云南转载）在本轮多次请求均连接超时，未找到其他可读公开镜像；微信“风花雪月号”等原文返回“环境异常/完成验证”验证页，按规则停止。洱源县人民政府《【图说洱源】凤凰帽》（摄影师凌峰）3图重下后与旧库SHA完全同字节，净增0。学习强国转七彩云端《云南白族凤凰帽》（2026-01-30）公开渲染为纯文本无配图。换路检索“其他公开刊载”：中国妇女网/中国妇女报客户端2025-12-10《白族祖孙三代接力传承布扎手艺》提供3图（张灼燕、凤羽镇独有的凤凰帽、奶奶赵小会），逐图/正文注明姓名、90岁、凤凰帽制作需十余天等；云南网2025-04-10《洱源县乡村博物馆》配图“田家乐”展演1图，为凤羽传统大戏角色服装。共净新4图（仍非凌峰原刊图/原摄影文件）。</p>
<h3>2) 彩龙社区甸南婚礼帖逐图题注与回门线索</h3>
<p class="note">重取原帖（Nuxt SSR payload与渲染页）发现：round4仅取图未读到的逐图原文题注实际存在；18个内容块均为“文字段落+图片”，包括“一身红妆”“这一身是新娘婚礼当日的白族服装，是姑娘装……后一日的服装是新妇装，更加华丽耀眼”“第三日，家中长辈给新娘梳妆打扮，换上新妇装。这一身新娘装至少需要两个人花一个多小时才能穿好”“这一天也叫回门日，新娘子要穿上新妇装回娘家”，以及图18“新娘子就是我，嘻嘻”。作者“踏雪轻鸿”因此为新娘本人（自述），8条评论中作者回复“谢谢😜”回应“新娘真漂亮，祝美满幸福”。同人系列覆盖婚礼日姑娘装（图10、13）与第三日/回门新妇装（图14–18），有正面、半身与图18的3/4侧低头视角，但无完整侧面或背面，未形成同人正/侧/背全套；姓名/年龄/村籍/摄影者未注，社区帖无转载/可分发许可。作者2023年妹妹婚礼帖《山水见证幸福》有1张白族新娘装照，但为不同人物/不同婚礼且未注甸南，排除。</p>
<h3>3) 玄金花与《萂村》画册页原摄影/刊印/授权线索</h3>
<p class="note">画册刊印信息已补：由大营镇党委政府、宾川县文联、宾川县摄协联合编印；30多位摄影师、3000余张选256单图/28套白族特色服装/200幅人物肖像、23个拍摄专题；2025-09-11评审（送审稿）通过、计划2025-11印刷、2026-01-14报道正式刊印；目录页（006序言/011历史渊源/085非遗技艺/143民族日常/173保护传承/202后记）与评审稿七板块表述不同。未检索到该画册ISBN、出版社、定价、印数或准印证号；检索到的《萂村》ISBN 9787536747852（云南民族出版社2010）系董泽清旧书，非本画册。玄金花页逐文：女、白族、1930年8月生、萂村人、州级非遗剪纸传承人，但页上未署肖像摄影者；画册未逐页署名摄影者。公开页中2018又凡旧文镜像提供金花88岁近照与白族古装长衫/坎肩/袖口/后摆/新娘装裤脚/围腰花边等9张新画面（图文/又凡，图片带“大理旅游”水印）；2025-06-03大理日报1张传承人合影净新（图1/2/5已为round2旧图）；2026-03-03宾川融媒3张净新，另见玄金花画册肖像独立网络图1280×1920及四妇女绣制6850×4894均与旧库同画面（非新帧），大幅CMS图最高11520×7680且部分保留EXIF（拍摄日2024-12-26/2025-04-12等）。原始摄影文件/底片、同人正/侧/背以及任何可分发许可或肖像同意均未获。各页版权声明（大理日报“未经授权不得复制转载或建立镜像”、云南网“未经书面特别授权请勿转载”、学习强国“未经书面授权禁止使用”、宾川融媒“版权所有 All rights reserved”）均不支持再利用。</p>
</section>
<section id="captions"><h2>四 · 彩龙社区2021帖逐图原文题注（18图）</h2>
<p class="note">说明：原帖每块为“文字+图片”顺序渲染；下表原文题注/上下文按内容块顺序登记。round4已纳入8图（图09/10/13/14/15/16/17/18），其余10图round4按范围排除；本轮18图均与旧库同字节，不重复计净增。</p>
{cap_table}
</section>
<section id="publication"><h2>五 · 《萂村》画册刊印信息与授权线索</h2>
{pub_table}
</section>
<section id="gallery"><h2>六 · 逐图图注与来源（{n_net} 幅）</h2>
<p class="note">每图列记录ID、来源家族、图注、支系/地点/部件/视角/状态/类别/角色/场合/年代/年龄性别婚况原注、依据、授权与边界、来源页与媒体地址（纯文本）。原件在忽略目录；此处为等比显示副本，逐图原件/内嵌哈希见 report-image-map.csv。</p>
{''.join(sections)}
</section>
<section id="literature"><h2>七 · 文献与公开出处（{n_lit} 条）</h2>
{lit_table}
</section>
<section id="dedup"><h2>八 · 去重、旧图命中与排除</h2>
<p class="note">全部候选 {len(ded)} 条：净新研究 {n_net}，旧库同图/同字节去重 {n_olddup}，候选内部重复 {n_cdup}，范围/低相关排除 {n_scope}。</p>
<h3>旧库同图/同字节命中清单（34条）</h3>
{olddup_table}
<h3>来源家族汇总</h3>
{src_table}
<h3>口径汇总</h3>
{extra_table}
<h3>支系范围与净增</h3>
{scope_table}
<h3>人物原注</h3>
{people_table}
</section>
<section id="logs"><h2>九 · 检索、换路与止点</h2>
{search_table}
</section>
<section id="handover"><h2>十 · 交接断点与未获净新</h2>
<p class="note"><b>严格与可发布：</b>0 / 0。全部来源未见可分发许可；人物照无肖像同意；社区帖/镜像旧文/画册页翻拍/供图与转载链授权未逐项核；未出正式图。</p>
<p class="note"><b>本轮所填：</b>凤羽支系净新4图（中国妇女网凤凰帽/布扎3图+云南网田家乐1图）；宾川玄金花/萂村净新13图（2018又凡镜像9+2025-06-03大理日报1+2026-03-03宾川融媒3）；彩龙2021帖18图逐图原文题注/作者自述/评论/回门新妇装线索补录；《萂村》画册刊印信息与授权声明整理。</p>
<p class="note"><b>未获/止点：</b>①《大理独具特色的凤羽白族服饰》仍无可读公开镜像（china.com超时、微信验证页），凌峰原刊新帧/授权未获；②彩龙2021帖仍无作者姓名/年龄/村籍/摄影者与授权，同人正/侧/背不完整（仅正面/半身/3/4侧，无背面）；③《萂村》画册原摄影文件、同人正/侧/背全套、ISBN/出版社/定价/印数未获；④玄金花页肖像摄影者与单页授权未获；⑤严格/可发布仍为0。</p>
<div class="warn"><b>离线核验：</b>{e(offline_note)} 原件 SHA-256、内嵌显示副本 SHA-256 与逐图映射见 report-image-map.csv；图片、联系表、页面快照与报告 HTML 均在 Git 忽略目录，仅安全文本入本地提交。</div>
</section>
</main></body></html>'''
outp = OUT/'atlas-collection-round5-report.html'
outp.write_text(html_doc, encoding='utf-8')
print('report', outp, outp.stat().st_size, 'bytes; figures', len(figs))
print('report sha256', hashlib.sha256(outp.read_bytes()).hexdigest())
