# -*- coding: utf-8 -*-
"""生成第十轮传承人名单与支系公开图文补充单文件嵌图报告与逐图映射。
运行：python3 docs/atlas-collection-round10/build_report.py
原件在忽略目录 evidence/cache/atlas-collection-round10/originals/；报告内嵌等比显示副本（非原件字节）。
"""
import base64, csv, hashlib, html, io, json
from datetime import datetime
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-round10'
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
        im.thumbnail((960, 960), Image.Resampling.LANCZOS)
        im.save(dst, 'JPEG', quality=78, optimize=True)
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
    for label, key in [('支系','branch'),('地点','locality'),('部件','parts'),('视角','view'),('状态','wear_state'),
                       ('类别','person_or_object'),('身份/角色','role'),('场合','occasion'),('年代','era'),
                       ('年龄原注','age'),('性别原注','gender'),('婚况原注','marital_status'),('民族原注','ethnicity')]:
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
scope_br = table(scope, ['branch','name','r10_scope','net_new_images','literature_rows','strict_delta','publishable_delta','note'], ['支系','名称','本轮范围','净新图','文献行','严格','可发布','说明'])
people_cols = ['person_id','name','gender_attested','age_attested','marriage_attested','village_attested','village_basis','level','batch','project','photo_search_status','same_outfit_clue','image_binding_limit','authorization_status','source_refs']
people_table = table(people, people_cols, ['人物ID','姓名','性别原注','年龄原注','婚姻原注','村籍原注','村籍原文依据','级别','批次','项目','公开图检索结果','同人同套线索','图-人绑定边界','授权状态','出处'])
people_facts = table(people, ['name','attested_facts'], ['姓名','原注事实（逐人登记）'])
extra_table = table([{'k': k, 'v': v} for k, v in {
    '候选总数': len(ded), '纳入研究(净新画面)': n_net, '旧库同图/同字节去重': n_olddup, '候选内部重复': n_cdup,
    '范围/低相关/排除': n_scope, '未归支系': sum(1 for r in ev if not r['branch']), '归支系': sum(1 for r in ev if r['branch']),
    '严格净增': stricts, '可发布净增': pubs, '文献行': n_lit, '来源路线/家族': n_fam_all, '人物登记': len(people),
    '旧库基线': '8,558 SHA / 2,538 URL / 5,968 dHash（扫描11,427图像文件，dHash成功11,359）'}.items()], ['k', 'v'], ['口径','数值'])
delta_table = table(delta, ['record_id','width','height','bytes','dhash','caption'], ['记录ID','宽','高','字节','dHash','图注'])

priority_html = '''
<h3>1) 官方名录与逐人登记（26人）</h3>
<p class="note">国家级：中国非物质文化遗产网核到白族扎染技艺（Ⅷ-26，2006第一批，云南省大理市；项目页）与传承人张仕绅（第一批，1941.08.22，男，白族，云南大理白族自治州人）、段银开（第五批，1975.04，女，白族，云南省大理市人，第九代传人）。省级：第六批（2019-11-11，347人）PDFKit提取核对段树坤（男/白/1973.12/白族扎染技艺/大理市）、杨文焕（女/白/1959.10/白族服饰/大理州）；第七批（2024-09-13，508人）核对杨明祥（07-1641）、杨加爱（07-1642）（白族刺绣/云龙县）、刘茂菲（07-1865，白族服饰/大理市）、赵焕珍（07-1866，白族服饰/鹤庆县）。州级：大理州第六批（2024-10-29，大政发〔2024〕21号，164人）杨美池（1976.06，白族刺绣技艺）、杨志瑞（1993.06，白族扎染技艺）；县级：鹤庆县第八批（2020-10-10证书）施达（白族服饰/甸南白族刺绣/邑头村/2000年生）、鹤庆县第十批（2025-12-29推荐名单）杨芝雄（云鹤镇/白族服饰/甸南新娘装）、宾川县张鸿林（2001-01生/下新村/6岁绣/2023-06拜杨文焕）、杨艺华（1980生/邑尾村/县级）、兰坪县2003年张岳芳（金顶镇文兴社区永安小区/母亲杨秀兰）、大理市级杨富芬（69岁/凤仪镇锦阜村）、2014年省级李红桃（挖色镇挖色村5组/红桃非遗艺术馆）。项目批次：白族扎染技艺2006第一批国家级；白族刺绣2009第二批省级；白族服饰2022第五批省级（云政发〔2022〕55号，扩展项目）；甸南新娘装2005-09第一批州级、2017-07-22第四批省级（合并白族服饰申报）。</p>
<p class="note">未列级别/非目标项目者明确标注：杨桃应（55岁/辛屯街/刺绣小店，未见非遗传承人级别公开原文）；王秉秀（93岁/伙山村/白族农民画社，非传承人）；赵新莲（63岁/伙山村/白族农民画社）；杨会芬（元里场组/村民小组长/乡人大代表/刺绣能手，报道未称传承人级别）；赵八团（1969.06/海东镇向阳村/报道称白族刺绣代表性传承人，级别未载）；杨慧英（省非遗代表性传承人/大理州民间艺术大师，项目未载）；赵天娥（绣缘合作社社长/第一届金花绣娘一等奖）；张恩兰（白族刺绣非遗项目传承人，级别未载）；刘丽琼（施达学员/干妈/45岁，2024年着手申请传承人）。</p>

<h3>2) 本轮净新画面 49 幅（按家族）</h3>
<p class="note">①<b>大理州政府2024-08-01施达稿17新</b>：图注直接绑定施达3图（施达/施达在使用花边机/施达 右）与作品署名“施达 绣”3图（绣花鞋/衣领/虎头帽）、刘丽琼 绣1图；另过程/教学/作品图无逐题注不绑定；证书图按文书排除；正文补2000年生/邑头村/县级第八批2020-10/13岁自学/走访田野调查/剪纸刺绣协会。②<b>宾川融媒2026-05-26杨艺华稿8新</b>：萂村妇女群像/教孙子/持“福”绣片/绣架双人/长条花边绣片/户外绣娘/教孙子近景/花丛群像；正文1980生/43岁/邑尾村/县级/50余针法/收徒10余人；图07同图另页（云南乡土文化能人2026-06-05）图注直接绑定“杨艺华在家中教孙子刺绣技艺基础知识”；其余无逐图题注不绑定。③<b>中国新闻报2026-11-29扎染稿4新</b>：图注直接绑定段银开在晒扎染品/在绞扎/与丈夫段树坤讨论扎花技巧，及“段树坤（左）”指导游客体验；正文周城村/国家级/省级/夫妻/白族扎染文化博物馆；3幅游客/博物馆场景按非目标服饰主体排除。④<b>大理融媒2025-02-12云龙嫁衣稿6新</b>：关坪妇女肖像/山地白族新娘装围腰腰带喜糖包局部/双人盛装全身/老妇肖像/校园非遗课堂/妇女舞蹈群像；正文58岁杨明祥（龙棚组/省级）、杨会芬（元里场组/村民小组长/乡人大代表/新娘装太阳花/双鸟腰带/喜糖包）；逐图无题注不绑定。⑤<b>云南网2024-06-21白族刺绣专题5新</b>：绣绷牡丹/圆形绣片/绣花围腰部件/绣衣缘局部/妇女围桌刺绣群像；无逐图题注。⑥<b>大理融媒2026-03-24刘茂菲稿补3新</b>：同页第13-15图（绣娘群像/工作室女性与访客/盛装女性坐姿全身）；round9已收12图位；逐图无题注不绑刘茂菲本人。⑦<b>人民网2023-12-11杨桃应稿2新</b>：逐图图注“杨桃应在手工刺绣”“工作人员指导杨桃应使用手机”；正文55岁/辛屯街/与丈夫商量；两图头饰服装不同套。⑧<b>云南网2026-06-05王秉秀稿赵新莲2新</b>：图注“赵新莲在自家画画”“赵新莲在画画”；63岁/伙山村/与丈夫捕鱼近10年/与王秉秀同年学画；王秉秀3图与round6同画面旧图不重计。⑨<b>赵焕珍2新</b>：2018《云鹤楼》图注“图为赵焕珍和她的刺绣作品‘云鹤楼’”（71岁/上曲江自然村）；2022云南网图注“省级非遗传承人赵焕珍向徒弟传授刺绣工艺”。</p>

<h3>3) 优先人物同人同套与场合结果</h3>
<p class="note">①<b>杨文焕</b>：本轮0净新（2026-08-02大理融媒18图全为round6/8旧画面；2026-09-15云南网稿0图）；级别沿革2012县级/2013州级/2019第六批省级；村籍“金墩乡化龙村”（2026两稿）与“金墩乡上曲罗邑人”（2019鹤庆微旅游）并存未调和；同人同套仅旧藏人民网2025-05-12图3/4图注直接绑定（穿戴新娘装/刺绣教学）与多帧甸南妇女装，<b>仍无正/侧/背全身；全套甸南新娘装同人侧/背0</b>。②<b>张岳芳</b>：本轮0净新（2025-01-03云南网4图全为round8旧画面）；2003兰坪县级/金顶镇文兴社区永安小区/母亲杨秀兰；旧藏蓝色高头饰同套多帧半身/教学/绣绷，无背面全身。③<b>杨桃应</b>：补2新（见上），头饰服装不同套，无背面全身；2024新华网4图为round8旧藏。④<b>王秉秀</b>：本轮0净新（2026-06-05王秉秀3图为round6旧画面异字节）；新2图为同文赵新莲；王秉秀旧藏作图多帧无同人正/侧/背全身；其《白族服装》为画作非实穿。⑤<b>段银开/段树坤</b>：4新图注直接绑定，同人同套蓝白服饰/头巾/马甲多帧，仍无正/侧/背全身。⑥<b>赵新莲</b>：2新图注直接绑定，深色上衣+花围腰+头帕坐姿正面/侧前同套两帧，无背面全身。⑦<b>杨艺华</b>：8新，图07/15同场景（教孙子）两构图，儿童未题名/年龄未注/监护人同意未注，无正/侧/背全身。⑧<b>施达</b>：17新（2000年生，2024年24岁，非未成年人）；图注直接绑定3图+作品署名3图；无正/侧/背全身。⑨<b>赵焕珍</b>：2新图注直接绑定（2018/2022），无正/侧/背全身。</p>

<h3>4) 仍缺与止点</h3>
<p class="note">①<b>同人同套正/侧/背全身</b>：本轮仍0（仅多帧同套/近景/坐姿，无实名正+侧+背三视全身）。②<b>少年男/少女</b>：实名未成年人同人正/侧/背与监护人同意0；施达2000年生2024年24岁非未成年；杨艺华稿儿童未题名/年龄未注/监护人同意未注；杨桃应孙女仅2024新华网旧藏图注“杨桃应与她的孙女”。③<b>婚礼双方实名新人+回门</b>：本轮0净新；未获实名新人实穿与回门原图。④<b>丧葬</b>：本轮0净新。⑤<b>0净新人物/路线</b>：杨文焕、张岳芳、王秉秀、杨芝雄（2026-10-07两图round9旧）、杨美池（央广网7图round6旧）、杨志瑞（仅报纸版面）、杨富芬（2026-06-08 12图round8旧）、李红桃（CNR无人物图/微信验证/小红书登录）、杨加爱（云南台JS壳+微信验证仅索引）、赵八团（微信验证仅索引）、张鸿林（2026-06-01/01-14无绑定人物图，round8 8图旧藏）、王秉秀旧图。⑥<b>官方名单止点</b>：大理州第八批省级拟推荐公示（2026-09-02）名单表未随腾讯正文渲染、微信验证；鹤庆县第十批县级名单微信验证（表行据索引摘要+新华网互证）；大理州第六批州级名单政府公报PDF直链404（表行据公开转载检索）；云南台云龙融媒杨加爱详情页JS空壳“内容正在更新”；微信委员风采/社会实践/赵八团/海东宣传返回验证页；小红书登录/社交墙；鹤庆县政府2018赵焕珍同文链接空壳已换路镜像；大理日报2026-06-02杨艺华稿旧图round2已收。均按规则停止，未绕、未登录、未付费、未联系机构。</p>

<h3>5) 授权与严格/可发布口径</h3>
<p class="note">全部49图仅内部研究：政府/融媒/电子报页面未见开放许可；人物照无肖像同意；严格准入净增0、可发布净增0；逐图授权状态、身份依据、图注原文与边界见下。原件/页面快照/联系表/报告均在Git忽略目录 evidence/cache/atlas-collection-round10/；docs/atlas-collection-round10/仅安全文本。</p>
'''

html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>第十轮传承人名单与公开图补充 · 单文件嵌图报告</title>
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
<h1>第十轮传承人名单与公开图补充 · 单文件嵌图报告</h1>
<p>独立第十轮目录 docs/atlas-collection-round10 ｜ 生成时间 {datetime.now().strftime('%Y-%m-%d %H:%M')} CST ｜ 全部图片内嵌，无外部资源</p>
<p><nav><a href="#summary">摘要</a><a href="#method">方法与基线</a><a href="#findings">人员与优先结果</a><a href="#people">人物登记</a><a href="#gallery">逐图图注</a><a href="#literature">文献</a><a href="#dedup">去重与排除</a><a href="#logs">检索与止点</a><a href="#handover">交接与口径</a></nav></p>
</header>
<main>
<section id="summary"><h2>一 · 摘要</h2>
<div class="metrics">
<div class="metric"><b>{n_net}</b>净新画面（唯一SHA {uniq_sha}；唯一dHash {uniq_dh}）</div>
<div class="metric"><b>{n_fam_net}</b>有净新画面的来源家族（含0新增路线共 {n_fam_all} 条）</div>
<div class="metric"><b>{n_lit}</b>文献/出处行</div>
<div class="metric"><b>{len(people)}</b>人物登记（姓名/级别/批次/项目/村籍依据）</div>
<div class="metric"><b>{n_olddup}</b>旧库同图/同字节/同画面去重（不计数）</div>
<div class="metric"><b>{n_scope}</b>范围/低相关/排除（不计数）</div>
<div class="metric"><b>{n_cdup}</b>候选内部重复（不计数）</div>
<div class="metric"><b>{stricts}</b>严格准入净增</div>
<div class="metric"><b>{pubs}</b>可发布净增</div>
</div>
<p class="warn">授权边界：全部照片仅本地研究；来源页未见开放可分发许可，人物照无肖像同意；严格净增0、可发布净增0。图片、页面快照、联系表、显示副本与报告均在 Git 忽略目录 evidence/cache/atlas-collection-round10/；本目录只安全文本。未推送、未联系机构、未改旧账。</p>
<p class="note">{e(offline_note)}</p>
{extra_table}
</section>
<section id="method"><h2>二 · 方法、旧库基线与口径</h2>
<p class="note">先读 docs/atlas-collection-round9 与 round3–8 的 README/evidence/dedup/search-log 口径。查重库只读重建：8,558 个旧 SHA-256、2,538 个旧 URL、5,968 个旧图 dHash（扫描11,427图像文件，dHash成功11,359；含round1–9、r7/r8 worktrees、索引build、form-pilot、主仓01-evidence及同级缓存；排除round10目录自身）。SHA-256 优先，dHash 仅作提示；旧库同图/同字节/目检同画面与候选内部重复均不计数。仅公开无登录网页：未登录、未取视频帧、未绕验证码/付费/登录/403/JS壳/付费墙；未上传图片、未联系机构、未出正式图。源族与逐人登记见 sources.csv / people.tsv；来源原文摘录见 literature.csv；路线与止点见 search-log.csv。</p>
<p class="note">逐图规则：`age/gender/marital_status/ethnicity` 只录原文/图注；逐图无题注者不据外观推断或绑定个人；同图另页有图注时在 identity_basis 注明并保留原图页；作品署名“施达 绣”“刘丽琼 绣”只绑定作品，不绑定未题名人物；证书/版面/广告/图标/游客场景/绘画作品按范围排除；官方名单个人级别/批次/项目/村籍依据逐条落入 people.tsv 并在 literature.csv 记 URL/原文。</p>
</section>
<section id="findings"><h2>三 · 官方名单、净新分布与优先结果</h2>
{priority_html}
</section>
<section id="people"><h2>四 · 人物登记（{len(people)}人）</h2>
<p class="note">逐人登记姓名、性别/年龄/婚姻/村籍原注、村籍原文依据、级别、批次、项目、公开图检索结果、同人同套线索、图-人绑定边界与授权状态。空白表示原文未注，不以外观推断。</p>
{people_table}
<h3>逐人原注事实</h3>
{people_facts}
</section>
<section id="gallery"><h2>五 · 逐图图注与边界（{n_net}幅）</h2>
<p class="note">按来源家族分组；每图登记原文图注（或“原文无逐图独立图注”说明）、身份依据、授权状态、边界、部件/视角/穿戴状态与来源页/媒体URL纯文本。</p>
{''.join(sections)}
</section>
<section id="literature"><h2>六 · 文献与公开出处（{n_lit}条）</h2>
<p class="note">官方名录/传承人名单、项目批次、地名与报道原注；含止点/索引摘要可见说明。</p>
{lit_table}
</section>
<section id="dedup"><h2>七 · 去重与排除</h2>
<p class="note">候选全量 {len(ded)}：纳入研究 {n_net} + 旧库同图/同字节 {n_olddup} + 候选内部重复 {n_cdup} + 范围/低相关/下载失败排除 {n_scope}。SHA-256 优先，dHash 辅助提示，低距不代表同一画面（旧画面复用、重编码、同版式/白底/图标需目检）。</p>
<h3>7.1 候选内部重复/范围排除</h3>
{scope_table}
<h3>7.2 旧库同图/同字节/同画面</h3>
{olddup_table}
</section>
<section id="logs"><h2>八 · 检索路线、换路与止点（{len(search)}项）</h2>
{search_table}
<h3>8.1 来源线路/家族（{len(src)}条）</h3>
{src_table}
<h3>8.2 支系范围与净新（{len(scope)}档）</h3>
{scope_br}
<h3>8.3 逐图尺寸/字节/dHash</h3>
{delta_table}
</section>
<section id="handover"><h2>九 · 交接、边界与复跑</h2>
<p class="warn">审核边界：①全部49图仅内部研究；来源页未见开放许可，人物照无肖像同意；严格0、可发布0。②姓名/年龄/性别/婚况/民族/支系只录原文/图注；无逐图题注者不绑定；不以外观推断。③官方名单表行若页面未渲染/验证/404，已在 literature/search-log 记录止点；未据索引补造完整名单表。④同人同套正/侧/背全身仍0；少年男/少女实名监护人同意0；婚礼双方实名新人+回门0；丧葬0。⑤旧图/同图排除均逐图SHA/目检核对；duplicate candidate 6条不计数。⑥图片、页面快照、联系表与单文件报告只在忽略目录 evidence/cache/atlas-collection-round10/。</p>
<p class="note"><b>优先下一站：</b>①同人同套正/侧/背全身（杨文焕全套甸南新娘装、张岳芳、杨桃应、段银开/段树坤、赵焕珍、赵新莲、杨艺华、施达）；②官方名单公开可读镜像（大理州第八批拟推荐名单表、鹤庆第十批县级、大理州第六批州级PDF、鹤庆县政府2018赵焕珍同文）；③李红桃/杨加爱/赵八团/杨志瑞/张鸿林/杨芝雄的公开人物图（微信验证/JS壳/登录墙外无登录镜像）；④少年男/少女实名与监护人同意；⑤婚礼双方实名新人+回门实穿原图；⑥丧葬逐图身份/授权。复跑见 verification.md。</p>
</section>
</main></body></html>'''

OUT.mkdir(parents=True, exist_ok=True)
rep = OUT / 'atlas-collection-round10-report.html'
rep.write_text(html_doc, encoding='utf-8')
print('report', rep, len(html_doc.encode('utf-8')), hashlib.sha256(rep.read_bytes()).hexdigest())
print('figs', n_net, 'unique sha', uniq_sha, 'unique dhash', uniq_dh)
