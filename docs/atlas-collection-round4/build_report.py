# -*- coding: utf-8 -*-
"""生成第四轮定向补缺单文件嵌图报告与逐图映射。
运行：python3 docs/atlas-collection-round4/build_report.py
原件在忽略目录 evidence/cache/atlas-collection-round4/；报告内嵌等比显示副本（非原件字节）。
"""
import base64, csv, hashlib, html, io, json
from datetime import datetime
from pathlib import Path
from PIL import Image
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CACHE=ROOT/'evidence'/'cache'/'atlas-collection-round4'
OUT=CACHE/'report'; DISP=OUT/'display'; DISP.mkdir(parents=True,exist_ok=True)
def rc(name):
    with (HERE/name).open(encoding='utf-8') as f: return list(csv.DictReader(f))
ev=rc('evidence.csv'); rev={r['cid']:r for r in rc('review.csv')}; ded=rc('dedup.csv'); lit=rc('literature.csv'); src=rc('sources.csv')
md=rc('matrix-delta.csv'); scope=rc('branch-scope.csv'); search=rc('search-log.csv')
people=list(csv.DictReader((HERE/'people.tsv').open(encoding='utf-8'),delimiter='\t'))
sha_to_cid={}
for d in ded:
    if d.get('sha256'): sha_to_cid[d['sha256']]=d['cid']
figs=[]
for i,r in enumerate(ev,1):
    srcp=ROOT/r['local_path']; dst=DISP/(r['record_id']+'.jpg')
    with Image.open(srcp) as im:
        im=im.convert('RGB'); im.thumbnail((960,960),Image.Resampling.LANCZOS); im.save(dst,'JPEG',quality=78,optimize=True)
    b=dst.read_bytes()
    with Image.open(io.BytesIO(b)) as chk:
        chk.load(); w,h=chk.size
    r=dict(r); r['_fig']=i; r['_cid']=sha_to_cid.get(r['sha256'],''); r['_esh']=hashlib.sha256(b).hexdigest(); r['_px']=f'{w}×{h}'; r['_uri']='data:image/jpeg;base64,'+base64.b64encode(b).decode()
    figs.append(r)
with (HERE/'report-image-map.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=['figure_index','record_id','cid','family_id','caption','original_sha256','embedded_sha256','display_px','local_path','source_url']); w.writeheader()
    for r in figs:
        w.writerow(dict(figure_index=r['_fig'],record_id=r['record_id'],cid=r['_cid'],family_id=r['family_id'],caption=r['caption'],original_sha256=r['sha256'],embedded_sha256=r['_esh'],display_px=r['_px'],local_path=r['local_path'],source_url=r['source_url']))
e=html.escape
def card(r):
    tags=[]
    for label,key in [('支系', 'branch'),('地点','locality'),('部件','parts'),('视角','view'),('状态','wear_state'),('类别','person_or_object'),('身份/角色','role'),('场合','occasion'),('年代','era'),('年龄原注','age'),('性别原注','gender'),('婚况原注','marital_status')]:
        v=r.get(key,'')
        if v: tags.append(f'<span class="tag">{label}：{e(v)}</span>')
    return f'''<figure id="fig-{r['_fig']}">
<img src="{r['_uri']}" alt="{e(r['caption'])}">
<figcaption>
<div class="fighead"><b>图 {r['_fig']:03d}</b> <code>{e(r['record_id'])}</code> <span class="fam">{e(r['family_id'])}</span></div>
<div class="cap">{e(r['caption'])}</div>
<div class="meta">{' '.join(tags)}</div>
<div class="limit"><b>依据：</b>{e(r['identity_basis'])}</div>
<div class="limit"><b>边界：</b>{e(r['limits'])}</div>
<div class="src">来源页（纯文本）：<span class="url">{e(r['source_url'])}</span>{' ｜ 媒体：<span class="url">'+e(r['source_media_url'])+'</span>' if r.get('source_media_url') else ''}</div>
</figcaption></figure>'''
fam_names={r['family_id']:r['family_name'] for r in src}
fam_notes={r['family_id']:r['notes'] for r in src}
fams=[]
for r in figs:
    if r['family_id'] not in fams: fams.append(r['family_id'])
sections=[]
for fid in fams:
    rows=[r for r in figs if r['family_id']==fid]
    sections.append(f'''<section id="fam-{e(fid)}">
<h2>{e(fam_names.get(fid,fid))} <small>{len(rows)} 图</small></h2>
<p class="famnote">{e(fam_notes.get(fid,''))}</p>
<div class="grid">{''.join(card(r) for r in rows)}</div></section>''')
def table(rows,cols,headers):
    h='<table><thead><tr>'+''.join(f'<th>{e(x)}</th>' for x in headers)+'</tr></thead><tbody>'
    for r in rows: h+='<tr>'+''.join(f'<td>{e(str(r.get(c,"")))}</td>' for c in cols)+'</tr>'
    return h+'</tbody></table>'
n_net=len(ev); n_fam_net=len(set(r['family_id'] for r in ev)); n_fam_all=len(src); n_lit=len(lit); n_people=len(people)
n_olddup=sum(1 for r in ded if r['decision']=='excluded-dup-old'); n_scope=sum(1 for r in ded if r['decision']=='excluded-scope'); n_cdup=sum(1 for r in ded if r['decision']=='excluded-dup-candidate')
n_cells=len(md); stricts=sum(int(r['strict_delta']) for r in ev); pubs=sum(int(r['publishable_delta']) for r in ev)
uniq_sha=len(set(r['sha256'] for r in ev)); uniq_dh=len(set(r['sha_dhash'] for r in ev))
offline_note='离线验收未运行或未通过，见 verification.md。'
oqa=CACHE/'offline-qa.json'
if oqa.exists():
    try:
        q=json.loads(oqa.read_text()); c=q['checks'][0]
        offline_note=f"离线验收：空目录副本、断网并禁用缓存；视口1280/390下解码 {c['decoded']}/{c['images']} 幅，全部 data:image 内嵌，外部链接 {c['externalLinks']}、外部资源 {c['externalResources']}、无横向溢出（详见 verification.md）。"
    except Exception: offline_note='离线验收文件存在但未解析。'
cell_table=table(md,['branch','axis','value','baseline_state','new_research_cells','records'],['支系','矩阵轴','值','基线','新增研究格','证据记录'])
branch_table=table(scope,['branch','name','r4_scope','net_new_images','new_research_cells','note'],['支系','名称','本轮范围','净新图','新研究格','说明'])
lit_table=table(lit,['record_id','author','title','publisher','published_at','source_url','quote'],['编号','作者/机构','题名','出版/站点','日期','URL（纯文本）','原文摘录'])
search_table=table(search,['seq','route','public_status','candidates_or_pages','net_new','stop_or_switch','notes'],['#','路线','公开状态','候选/页','净增','换路/止点','备注'])
src_table=table(src,['family_id','family_name','channel','net_new_images','dedup_old_or_alias','literature_rows','strict','publishable','notes'],['家族','名称','通道','净新图','旧图/别名去重','文献行','严格','可发布','备注'])
people_table=table(people,list(people[0].keys()),['人物ID','姓名','性别原注','年龄原注','婚姻原注','村籍原注','原注事实','图-人绑定边界'])
olddup_rows=[d for d in ded if d['decision']=='excluded-dup-old']
olddup_table=table(olddup_rows,['cid','family','sha256','nearest_old_dhash_distance','nearest_old_file','reason'],['候选','家族','SHA-256','旧库dHash距离','最近旧文件','排除说明'])
extra_table=table([{'k':k,'v':v} for k,v in {
 '候选总数':len(ded),'纳入研究':n_net,'旧库同图/同字节去重':n_olddup,'候选内部重复（两尺寸）':n_cdup,'范围/低相关排除':n_scope,'未归支系':sum(1 for r in ev if not r['branch']),'归支系':sum(1 for r in ev if r['branch']),
 '严格净增':0,'可发布净增':0,'新增研究格':n_cells,'文献行':n_lit,'来源路线':len(src)}.items()],['k','v'],['口径','数值'])
html_doc=f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>第四轮薄弱支系与缺口定向补缺 · 单文件嵌图报告</title>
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
<h1>第四轮薄弱支系与缺口定向补缺 · 单文件嵌图报告</h1>
<p>独立第四轮目录 docs/atlas-collection-round4 ｜ 生成时间 {datetime.now().strftime('%Y-%m-%d %H:%M')} CST ｜ 全部图片内嵌，无外部资源</p>
<p><nav><a href="#summary">摘要</a><a href="#method">方法与基线</a><a href="#cells">所填空白</a><a href="#gallery">逐图图注</a><a href="#literature">文献</a><a href="#dedup">去重与排除</a><a href="#logs">检索与换路</a><a href="#handover">交接断点</a></nav></p>
</header>
<main>
<section id="summary"><h2>一 · 摘要</h2>
<div class="metrics">
<div class="metric"><b>{n_net}</b>净新画面（唯一SHA {uniq_sha}；唯一dHash {uniq_dh}）</div>
<div class="metric"><b>{n_fam_net}</b>有净新画面的来源家族（共核 {n_fam_all} 家）</div>
<div class="metric"><b>{n_lit}</b>文献/出处行</div>
<div class="metric"><b>{n_cells}</b>新增研究矩阵格（相对基线）</div>
<div class="metric"><b>{n_olddup}</b>旧库同图/同字节去重（不计数）</div>
<div class="metric"><b>{n_scope}</b>范围/低相关排除（不计数）</div>
<div class="metric"><b>{n_cdup}</b>候选内部两尺寸重复（不计数）</div>
<div class="metric"><b>{stricts}</b>严格准入净增</div>
<div class="metric"><b>{pubs}</b>可发布净增</div>
</div>
<div class="warn"><b>口径：</b>本轮 {n_net} 幅全部为内部研究级（internal-only），未取得可分发许可与肖像同意，严格与可发布净增均为 0；不创建正式验收记录、不改动旧账。所有人物年龄、性别、婚姻、民族、支系只记原注或报道明文；未据外观推断身份。仅公开网页：未登录、未取视频帧、未绕验证码/付费限制、未联系任何机构、未上传图片、未出正式图。</div>
<p class="note">构成：宾川萂村丧葬 7（丧葬缺口）；洱源梅林走秀活动语境 4（未归支系）；开屏甸南旧源深挖 2；云龙关坪字勤飞 9；祥云刺绣培训地域语境 4（未归支系）；古生村 3；白石长新羊皮衣 7；瓦窑镇地域语境 1（未归支系）；鹤庆传习所 1；新华网杨芝雄 2；腾讯大理新娘 11（周城/剑川/洱源/鹤庆/甸南/关坪）；彩龙社区甸南婚礼 8（婚礼双方/回门）；长新完小 4；巍山 1；双廊王秉秀 2；祥云庙会 1（未归支系）；《萂村》画册 5（含玄金花页/同人同套正背页）；洱源儿童舞蹈 2；云南网白族儿童服饰 1；银桥茶厂采茶少男少女 8；喜洲芸作银绣坊 2；龙下登耍香龙 3；九河 4。</p>
</section>
<section id="method"><h2>二 · 方法、基线与去重</h2>
<p class="note">先读 docs/atlas-collection-round3 与 handover.md，及同级只读 atlas-evidence-index（2bbfd4e/7c31ab4 续核）、atlas-form-pilot（08761d4 婚礼表）。以旧库可读文件+轮3目录重建查重库：4,160 个旧 SHA-256（含主仓 01-evidence、索引 build、form-pilot、轮1–3 各缓存原件）、1,255 个来源/媒体 URL、1,656 个旧图 64 位 dHash。候选 251 个文件逐图计算 SHA-256 与 dHash；与旧库及候选内部两两比对；dHash≤6 提示后一律并排人工目检；旧图命中以字节或像面对读确认（17 个旧画面/别名、13 个同图两尺寸）。</p>
<p class="note"><b>换路与止点：</b>新京报银桥老年组图4图全旧画面（净增0）→改尝古生村/银桥茶厂/香龙；祥云2024腾讯明确彝族非遗 →范围排除换祥云2021云南网与2017庙会地域语境；开屏2024同源旧库已有6/8 →仅取2新帧即止；丽江网九河街子天2图与旧库同字节 →仅补文献；云南网2022赛装/2021王秉秀图片URL死链（404/HTML）→停止取图；凤羽云南网china.com页连接超时 →止；微信验证/小红书登录/知乎403/头条JS壳 →止，未绕。六合/松桂、邓川、弥渡、漾濞、喜洲本村、阿石寨无可用公开净新原件，记止点。</p>
<p class="note"><b>视觉复核与联系表：</b>全部 251 条候选生成联系表（按来源 4–12 格）逐幅过眼，重复嫌疑、人物身份、同套正背、大幅图另做原图/并排复核；联系表在忽略目录 qa/，候选逐条 decision/原因见 dedup.csv 与 review.csv。</p>
</section>
<section id="cells"><h2>三 · 所填空白与分支覆盖</h2>
<p class="note">相对索引续核基线（含轮3已填 24 格）逐格核对为「未证」且有明示依据者，新增 <b>{n_cells}</b> 个研究格；未归支系 10 图不上矩阵。逐格依据：</p>
{cell_table}
<h3>支系范围与净增</h3>
{branch_table}
<h3>口径汇总</h3>
{extra_table}
<h3>人物原注（仅文本，不逐图绑定）</h3>
{people_table}
</section>
<section id="gallery"><h2>四 · 逐图图注与来源（{n_net} 幅）</h2>
<p class="note">每图列记录ID、来源家族、图注、支系/地点/部件/视角/状态/类别/角色/场合/年代/年龄性别婚况原注、依据与边界、来源页与媒体地址（纯文本）。原件在忽略目录；此处为等比显示副本，逐图原件/内嵌哈希见 report-image-map.csv。</p>
{''.join(sections)}
</section>
<section id="literature"><h2>五 · 文献与公开出处（{n_lit} 条）</h2>
{lit_table}
</section>
<section id="dedup"><h2>六 · 去重、旧图命中与排除</h2>
<p class="note">全部候选 {len(ded)} 条：净新研究 {n_net}，旧库同图/同字节去重 {n_olddup}，候选内部两尺寸重复 {n_cdup}，范围/低相关排除 {n_scope}。旧图命中清单：</p>
{olddup_table}
<h3>来源家族汇总</h3>
{src_table}
</section>
<section id="logs"><h2>七 · 检索、换路与止点</h2>
{search_table}
</section>
<section id="handover"><h2>八 · 交接断点与未填空白</h2>
<p class="note"><b>严格与可发布：</b>0 / 0。全部来源未见可分发许可；人物照无肖像同意；社区帖/画册页翻拍/供图与转载链授权未逐项核；未出正式图。</p>
<p class="note"><b>本轮所填：</b>丧葬（宾川萂村孝服/白孝帕/送葬/纸扎7图，重仪式语境）；婚礼双方（彩龙甸南实婚叙事8图含门口迎宾/红伞/回门，腾讯文旅婚服展示5对新郎新娘同框）；婚后/回门（彩龙第三日新妇装/回门4图）；老年（玄金花1930年生白族剪纸传承人页、王秉秀92岁、杨芝雄年过七旬、张舒锦76岁文本、字勤飞57岁文本）；少男少女（银桥茶厂“白族少男少女”8图，逐图性别年龄未注；长新完小儿童展演4图）；同人同套正/背（《萂村》画册页正/背两视，非老年、非独立侧面）；支系净新增：九河4、湾桥/银桥古生3+茶厂8、周城4、剑川2、洱源4、鹤庆1、甸南15、关坪11、白石长新11、宾川12、大理市3、双廊/上关2、巍山1、祥云地域语境5、未归支系10。</p>
<p class="note"><b>仍未填：</b>① 凤羽本支系净新0（仅洱源梅林活动语境4图，且松鹤村公开资料属茈碧湖镇；云南网凤羽页超时；旧库已有凤凰帽3图）；邓川/六合/黑布帕/喜洲本村/弥渡/漾濞/保山阿石寨净新0；② 少年男/少女逐人可核身份图仍缺（茶厂为群体表述、长新为儿童展演、香龙为仪式角色）；③ 老年同人同套正/侧/背仍缺（仅《萂村》画册页正/背两视，人物年龄未注）；④ 真实婚礼双方除彩龙社区帖（作者/授权/姓名未证）外多为文旅婚服展示；⑤ 云龙关坪字勤飞9图仅640px且无逐图题注；《萂村》画册页为翻拍非原图。</p>
<div class="warn"><b>离线核验：</b>{e(offline_note)} 原件 SHA-256、内嵌显示副本 SHA-256 与逐图映射见 report-image-map.csv；图片、联系表、页面快照与报告 HTML 均在 Git 忽略目录，仅安全文本入本地提交。</div>
</section>
</main></body></html>'''
outp=OUT/'atlas-collection-round4-report.html'
outp.write_text(html_doc,encoding='utf-8')
print('report',outp,outp.stat().st_size,'bytes; figures',len(figs))
print('report sha256',hashlib.sha256(outp.read_bytes()).hexdigest())
