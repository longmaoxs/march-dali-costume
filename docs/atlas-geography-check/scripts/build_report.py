# -*- coding: utf-8 -*-
"""生成《白族服饰地名与支系归属公开源核对》单文件离线报告。
运行：python3 docs/atlas-geography-check/scripts/build_report.py
读取同目录上级的 village-branch.tsv / sources.csv / review.csv；只写安全文本。
"""
import csv, html, json, hashlib
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ROOT = BASE.parents[1]

def read_tsv(name):
    with (BASE/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def read_csv(name):
    with (BASE/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

v = read_tsv('village-branch.tsv')
s = read_csv('sources.csv')
r = read_csv('review.csv')
vmap = {x['check_id']: x for x in v}
smap = {x['source_id']: x for x in s}
e = html.escape

def counts(rows, key):
    d = {}
    for x in rows:
        d[x[key]] = d.get(x[key], 0) + 1
    return d

rc = counts(v, 'resolution')
ae = counts(v, 'admin_evidence')
be = counts(v, 'branch_evidence')
re_ = counts(r, 'evidence_level')

# manually authored key findings (safe text, refs to check_ids/source_ids)
FINDINGS = [
 ('甸南不是乡镇，是鹤庆坝子南部的传统片区', '官方《甸南刺绣》明确“主要流传于坝子最南端甸南地区的金墩乡”，金墩乡辖17村委会，含银河村、化龙村。杨文焕（化龙村）与杨芝雄（银河村赵家登自然村）分属两村；彩龙帖标题“鹤庆甸南”不是行政区。', 'GEO-30 / GEO-31 / GEO-32 / S06 / S07 / S46 / S47'),
 ('“六合/中江”把两个不同行政单元并作一个支系档', '六合彝族乡是鹤庆县唯一民族乡（13村委会、距县城70公里）；中江1957年从六合划出设中江乡，今为龙开口镇中江村委会（15村之一）。六合乡公开服饰影像主体是彝族支系白依人火草衣；“松桂六合妇女装”仅见王文铭2005检索摘要/转帖，中江无直接服饰材料。', 'GEO-08 / GEO-09 / S04 / S05 / S33 / S62 / S63'),
 ('“上关”同时指上关镇与喜洲镇上关村，省博“上关鱼尾帽金花服”无法据标签定村', '上关镇=原洱源县江尾镇，2004年1月划归大理市并更名（辖13村，含江尾村）；喜洲镇也有上关村（龙首关、上关花故里，13村之一）。旧账“大理·上关/双廊”未拆分，2020省博展签只写“上关”。', 'GEO-18 / GEO-28 / GEO-29 / S10 / S11 / S14 / S16 / S44'),
 ('“彩龙社区”是网站/互动社区，不是村名', '彩龙社区（clzg.cn）2007年上线、2008年纳入昆明信息港；《鹤庆甸南白族婚礼》帖作者“踏雪轻鸿”，正文只写“大理鹤庆”“甸南”，无村名；作者自述新娘，村籍/摄影者/授权未证。不能把“彩龙社区”写进具体村名单。', 'GEO-33 / S66 / S67 / S07'),
 ('“荛村”公开检索无此村，疑为宾川大营镇“萂（Wō）村”形近误写', '萂村为宾川县大营镇萂村村委会，千年白族古村落，2006年云南省第一批非遗“萂村白族传统文化保护区”、中国传统村落、2007年历史文化名村、2017年中国少数民族特色村寨；“萂”字字典不收、外地书信作“窝/凹/挝”等同音字。旧账round4/5均作“萂村”。未核前只列“疑误”，不写定论。', 'GEO-45 / GEO-46 / S23 / S24'),
 ('松鹤村属茈碧湖镇，不属凤羽/邓川/右所', '洱源县官方县志概述把“松鹤”列入茈碧湖镇13村委会；2025梅花季梅林走秀在松鹤村举办。旧账将4图仅作活动语境、未归支系是对的；不能据“邓川镇/右所镇色彩明丽”的口头分区把松鹤图归邓川/右所。', 'GEO-04 / S01 / S68'),
 ('喜洲本村、周城村、芸作银绣坊三层要分开', '喜洲镇13村委会含喜洲村、周城村、上关村；喜洲镇中心镇区主要为喜洲村。央广网明确芸作银绣工作坊在“喜洲镇周城村”，9位绣娘均周城村村民；云南网“坐落于喜洲的芸作”+“喜洲镇周城村绣娘”。喜洲村本身仍无直接服饰单图/馆藏。', 'GEO-16 / GEO-17 / S10 / S11 / S41 / S42'),
 ('邓川/右所合记档需拆分；城西是团结村委会下自然村', '邓川镇4村委会（新州、旧州、腾龙、中和）；右所镇14村委会（团结、腊坪等）。右所镇团结村委会城西自然村（洱源县政府2020地价表）是“右所镇城西村”简称的来源；阿吉慧/阿杰慧/阿吉会是否同一人未证。腊坪村行政上属右所镇，但旧账单列“洱源·腊坪”支系档。', 'GEO-12 / GEO-13 / GEO-14 / GEO-15 / S01 / S69 / S70 / S71'),
 ('挖色镇与海东镇并列；“海东”另有洱海东岸片区义', '挖色镇辖6村20自然村，北接双廊、南临海东；海东镇辖8村；《大理市国土空间总体规划》“东育：洱海东岸地区主要包括双廊镇、挖色镇和海东镇区等”。州政府图注“大理海东挖色服饰”归挖色正确，勿因“海东”二字改归海东镇。省博“海东老年赶会服”只到标签，无村名。', 'GEO-26 / GEO-27 / GEO-50 / S12 / S13 / S44'),
 ('双廊镇2004年由洱源县划入；王秉秀在伙山村不在双廊村', '双廊镇辖7村（双廊、长育、大建旁、青山、伙山、五星、石块），2004年与上关镇（原江尾镇）同批由洱源县划归大理市。2026云南网/省委统战部报道明确“双廊镇伙山村”白族农民画社、王秉秀（93岁/另一稿92岁/2021年88岁）；2021“18岁嫁到双廊”未注村。', 'GEO-24 / GEO-25 / S10 / S40 / S52 / S65 / S16'),
 ('九河白族乡在玉龙县，辖11村；九河≠剑川三河', '丽江统计年鉴：九河乡11村委会（含龙应、中和、甸头等）；龙应村王四和（市级非遗）、中和村王志先（丽江网2026）；大理市政府2017记“多层头巾流行于剑川三河、丽江九河等地”。旧账三河—九河比较须分县。', 'GEO-05 / GEO-06 / GEO-07 / S15 / S17 / S48'),
 ('云龙关坪：元里场组、龙棚组均属关坪村委会；新荣村大地中组为另一村', '关坪乡在云龙县东部，山区100%，辖5村委会（关坪、新荣、胜利、高明、自新）、118村民小组。大理日报2025明写“关坪乡关坪村委会元里场组（杨会芬）”“关坪村委会龙棚组（杨明祥）”；昆明信息港2019“新荣村大地中村民小组（字勤飞）”。“山地白族”是报道称谓，不是关坪乡专名。', 'GEO-37 / GEO-38 / GEO-39 / GEO-40 / S18 / S29 / S30 / S31 / S32'),
 ('兰坪拉玛人=那马人（白族支系），与“勒墨人”不能混用', '云南少数民族语言文化网/兰坪融媒：“那马”又称“拉玛”，为白族支系，主要分布兰坪县营盘镇、石登乡、中排乡、河西乡、啦井镇及维西县。营盘镇黄梅村委会黄登村为“拉玛民间文化摇篮”；河西乡共兴村有“共兴村拉玛人文化保护区”。而云南民族博物馆4104馆卡写“白族支系‘勒墨人’”+“云南兰坪”，公开民族志/论文记勒墨人主要在碧江、泸水、福贡、维西；二者不可直接等同。', 'GEO-41 / GEO-42 / GEO-43 / GEO-44 / S19 / S34 / S35 / S36 / S37 / S54 / S55 / S56'),
 ('保山阿石寨与瓦窑三寨：行政村/合称分清，缺实地公开图', '瓦窑三寨=保山市隆阳区瓦窑镇阿石寨、阿依寨、旧寨三个行政村，均为传统白族聚居村落；阿石寨村白族占96%以上（百科）。大理市政府2017记“阿石寨用7米多长白布或黑布包头”；中国文物网述对襟衣/彩袖筒/长围裙。旧账瓦窑3图只注“致富产业/笑开颜”，不能当阿石寨实地服饰图。', 'GEO-10 / GEO-11 / S15 / S25 / S26 / S53 / S61 / S64'),
 ('宾川鸡足山：寺前村、白草龙（百草龙）均为沙址村委会下自然村', '宾川融媒2023：沙址村是典型白族村落，辖寺前村、百草龙、萝卜地等11自然村，是鸡足山镇政治经济文化中心；2021/2026作“白草龙”（2026：79户近400人），2023作“百草龙”；万莲（72岁）、李泽芬、乔素珍均为沙址村人。', 'GEO-47 / GEO-48 / GEO-49 / S20 / S21 / S22'),
]

AMBIG_ORDER = {'存疑':0,'未找到':1,'更正':2,'部分确认':3,'确认':4}
amb_rows = [x for x in v if x['resolution'] != '确认']
amb_rows.sort(key=lambda x: (AMBIG_ORDER.get(x['resolution'],9), x['check_id']))

def badge(text, cls=''):
    return f'<span class="badge {cls}">{e(text)}</span>'

def res_cls(res):
    return {'确认':'ok','部分确认':'warn','更正':'fix','存疑':'bad','未找到':'bad'}.get(res,'')

def ev_cls(ev):
    return {'明确记载':'ev-explicit','间接推断':'ev-indirect','存疑':'ev-doubt'}.get(ev,'')

stat_cards = ''.join(f'<div class="stat"><div class="num">{n}</div><div class="lab">{e(lab)}</div></div>' for lab,n in [
    ('核对项', len(v)), ('来源', len(s)), ('复核行', len(r)),
    ('确认', rc.get('确认',0)), ('部分确认', rc.get('部分确认',0)),
    ('更正', rc.get('更正',0)), ('存疑', rc.get('存疑',0)), ('未找到', rc.get('未找到',0)),
])

finding_html = ''.join(
    f'<article class="finding"><h3>{i}. {e(t)}</h3><p>{e(b)}</p><div class="refs">{e(refs)}</div></article>'
    for i,(t,b,refs) in enumerate(FINDINGS,1))

amb_html = ''.join(
    f'''<article class="amb" data-check="{e(x['check_id'])}">
    <div class="ambhead"><code>{e(x['check_id'])}</code> <b>{e(x['place_name'])}</b> {badge(x['resolution'], res_cls(x['resolution']))} {badge('行政：'+x['admin_evidence'], ev_cls(x['admin_evidence']))} {badge('支系：'+x['branch_evidence'], ev_cls(x['branch_evidence']))}</div>
    <p><b>旧账/问题：</b>{e(x['old_ledger_claim'])}</p>
    <p><b>歧义：</b>{e(x['ambiguity'])}</p>
    <p><b>核对后：</b>{e(x['admin_affiliation'])}；{e(x['branch_appellation'])}</p>
    <div class="src">来源（纯文本）：{e(x['source_ids'])}</div></article>'''
    for x in amb_rows)

ledger_cards = ''.join(
    f'''<article class="card" id="{e(x['check_id'])}" data-check="{e(x['check_id'])}" data-res="{e(x['resolution'])}" data-ev="{e(x['branch_evidence'])}" data-text="{e((x['place_name']+' '+x['admin_affiliation']+' '+x['claimed_branch']+' '+x['branch_appellation']+' '+x['ambiguity']+' '+x['notes']).lower())}">
      <div class="cardhead"><code>{e(x['check_id'])}</code><h3>{e(x['place_name'])}</h3><span class="ptype">{e(x['place_type'])}</span></div>
      <div class="tags">{badge(x['resolution'], res_cls(x['resolution']))} {badge('行政：'+x['admin_evidence'], ev_cls(x['admin_evidence']))} {badge('支系：'+x['branch_evidence'], ev_cls(x['branch_evidence']))} <span class="claimed">旧档称谓：{e(x['claimed_branch'])}</span></div>
      <dl>
        <dt>行政隶属</dt><dd>{e(x['admin_affiliation'])}</dd>
        <dt>支系/片区称谓</dt><dd>{e(x['branch_appellation'])}</dd>
        <dt>原文摘录</dt><dd class="quote">{e(x['quote_excerpt'])}</dd>
        <dt>旧账/报道原说法</dt><dd>{e(x['old_ledger_claim'])}</dd>
        <dt>歧义/边界</dt><dd>{e(x['ambiguity'])}</dd>
        <dt>备注</dt><dd>{e(x['notes'])}</dd>
      </dl>
      <div class="src">来源（纯文本）：{e(x['source_ids'])}</div>
    </article>''' for x in v)

def table(rows, cols, headers, cls=''):
    h = f'<div class="tablewrap"><table class="{cls}"><thead><tr>' + ''.join(f'<th>{e(c)}</th>' for c in headers) + '</tr></thead><tbody>'
    for row in rows:
        h += '<tr>' + ''.join(f'<td>{e(str(row.get(c,"")))}</td>' for c in cols) + '</tr>'
    return h + '</tbody></table></div>'

review_table = table(r, ['review_id','check_id','place_name','question','finding','evidence_level','resolution','confirmed','ambiguous_or_unresolved','recommended_action','source_ids','notes'],
                     ['复核ID','核对ID','地名','旧账问题','核对发现','证据层级','结论','已确认','歧义/未决','建议','来源','备注'], 'dense')
sources_table = table(s, ['source_id','title','publisher','published_at','url','page_type','access_status','reliability','quote_excerpt','used_for'],
                      ['ID','题名','发布/作者','日期','URL（纯文本）','页面类型','读取状态','来源等级','原文摘录','用于'], 'dense')

offline_note = '断网验收回执见同目录 offline-qa.json（1280/390 双视口、断网、禁用缓存、外链 0、图片 0）。'

CSS = '''
*{box-sizing:border-box}
html,body{margin:0;padding:0;max-width:100%;overflow-x:hidden}
body{font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Songti SC",serif;background:#f6f1e7;color:#2c2721;line-height:1.65;overflow-wrap:anywhere;word-break:break-word}
a{color:#7a3e22}
.wrap{max-width:1240px;margin:0 auto;padding:0 18px 60px}
header.top{background:linear-gradient(135deg,#3d2a1d,#6e4526 60%,#8a5a34);color:#fdf8ef;padding:34px 18px 26px;border-bottom:4px solid #c79a5b}
header.top .inner{max-width:1240px;margin:0 auto}
header.top h1{font-size:1.75rem;margin:0 0 6px;letter-spacing:.02em}
header.top p{margin:4px 0;color:#f0e2cd;font-size:.95rem}
.meta{font-size:.82rem;color:#e6d4ba;margin-top:8px}
nav.toc{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 6px}
nav.toc a{background:#fffaf1;border:1px solid #d8c3a2;border-radius:999px;padding:5px 12px;text-decoration:none;font-size:.86rem;color:#5c3920}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(96px,1fr));gap:10px;margin:16px 0 8px}
.stat{background:#fffaf1;border:1px solid #e2d1b6;border-radius:12px;padding:12px 10px;text-align:center;box-shadow:0 1px 2px rgba(80,50,20,.05)}
.stat .num{font-size:1.5rem;font-weight:800;color:#6e4526;line-height:1.1}
.stat .lab{font-size:.78rem;color:#6b5a48;margin-top:3px}
h2{font-size:1.28rem;margin:30px 0 10px;padding-left:10px;border-left:5px solid #b0703f;color:#3d2a1d}
h3{font-size:1.02rem;margin:0 0 6px}
.lead{background:#fffaf1;border:1px solid #e2d1b6;border-radius:12px;padding:14px 16px;margin:12px 0}
.lead p{margin:4px 0}
.findings{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}
.finding{background:#fffdf8;border:1px solid #e2d1b6;border-left:4px solid #b0703f;border-radius:10px;padding:12px 14px}
.finding h3{color:#5c3920;font-size:.98rem}
.finding p{margin:4px 0;font-size:.9rem}
.refs{font-size:.78rem;color:#7b6a55;margin-top:6px}
.amb{background:#fffdf8;border:1px solid #e2d1b6;border-radius:10px;padding:11px 13px;margin:10px 0}
.amb p{margin:4px 0;font-size:.9rem}
.ambhead{font-size:.95rem;margin-bottom:4px}
.badge{display:inline-block;border-radius:999px;padding:1px 8px;font-size:.75rem;font-weight:700;margin:1px 2px 1px 0;border:1px solid transparent;white-space:nowrap}
.ok{background:#e3f1e6;color:#225c37;border-color:#b9dcc2}
.warn{background:#fff1d6;color:#7f4e00;border-color:#f0d39d}
.fix{background:#e6eefb;color:#234d87;border-color:#b9cff0}
.bad{background:#f9e4e2;color:#8a2b24;border-color:#eab9b4}
.ev-explicit{background:#edf4ea;color:#2f5a2c;border-color:#c7dfc0}
.ev-indirect{background:#fff4dd;color:#7c4f08;border-color:#f0d5a1}
.ev-doubt{background:#f3e8f3;color:#6a2a63;border-color:#dfc0dc}
.controls{display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:#fffaf1;border:1px solid #e2d1b6;border-radius:12px;padding:10px 12px;margin:10px 0}
.controls input[type=search]{flex:1 1 220px;min-width:0;padding:7px 10px;border:1px solid #cdb79a;border-radius:8px;background:#fff;font-size:.9rem;color:#2c2721}
.controls button{border:1px solid #cdb79a;background:#fff;border-radius:999px;padding:4px 10px;font-size:.8rem;cursor:pointer;color:#5c3920}
.controls button.active{background:#6e4526;color:#fff;border-color:#6e4526}
.count{font-size:.82rem;color:#6b5a48;margin-left:auto}
.cards{display:grid;grid-template-columns:1fr;gap:12px}
.card{background:#fffdf8;border:1px solid #e2d1b6;border-radius:12px;padding:13px 14px;box-shadow:0 1px 2px rgba(80,50,20,.05)}
.card.hidden{display:none}
.cardhead{display:flex;flex-wrap:wrap;gap:6px 8px;align-items:baseline;margin-bottom:5px}
.cardhead h3{margin:0;font-size:1.05rem;color:#3d2a1d}
.ptype{font-size:.78rem;color:#7b6a55;border:1px dashed #cdb79a;border-radius:6px;padding:0 5px}
.tags{margin:4px 0 6px;font-size:.8rem}
.claimed{color:#6b5a48;font-size:.8rem}
dl{margin:0;display:grid;grid-template-columns:110px 1fr;gap:3px 8px;font-size:.88rem}
dt{color:#7b6a55;font-weight:600}
dd{margin:0}
dd.quote{background:#f6efe2;border-left:3px solid #c79a5b;padding:4px 8px;border-radius:4px;font-size:.86rem}
.src{font-size:.78rem;color:#6b5a48;margin-top:7px;border-top:1px dashed #e2d1b6;padding-top:5px}
.tablewrap{max-width:100%;overflow-x:auto;background:#fffdf8;border:1px solid #e2d1b6;border-radius:10px}
table{border-collapse:collapse;width:100%;font-size:.8rem}
th,td{padding:6px 7px;border-bottom:1px solid #eee0ca;vertical-align:top;text-align:left;word-break:break-word;overflow-wrap:anywhere}
th{background:#f0e4d1;color:#4b3522;position:sticky;top:0;white-space:nowrap}
table.dense{min-width:980px}
tbody tr:nth-child(even){background:#fbf6ec}
.url{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.76rem;word-break:break-all}
footer{margin-top:30px;font-size:.8rem;color:#6b5a48;border-top:1px solid #d8c3a2;padding-top:12px}
@media (max-width:560px){
 header.top h1{font-size:1.35rem}
 .wrap{padding:0 11px 44px}
 dl{grid-template-columns:1fr;gap:1px 0}
 dt{margin-top:5px}
 .stat .num{font-size:1.22rem}
}
'''

JS = r'''
(function(){
  var cards = Array.prototype.slice.call(document.querySelectorAll('#ledger .card'));
  var q = document.getElementById('q');
  var btns = Array.prototype.slice.call(document.querySelectorAll('[data-filter-res]'));
  var count = document.getElementById('visible-count');
  var current = 'ALL';
  function apply(){
    var term = (q.value || '').trim().toLowerCase();
    var n = 0;
    cards.forEach(function(c){
      var okRes = current === 'ALL' || c.getAttribute('data-res') === current;
      var okText = !term || (c.getAttribute('data-text') || '').indexOf(term) >= 0;
      var show = okRes && okText;
      c.classList.toggle('hidden', !show);
      if(show) n++;
    });
    count.textContent = '显示 ' + n + ' / ' + cards.length + ' 条';
  }
  if(q) q.addEventListener('input', apply);
  btns.forEach(function(b){
    b.addEventListener('click', function(){
      current = b.getAttribute('data-filter-res');
      btns.forEach(function(x){ x.classList.toggle('active', x === b); });
      apply();
    });
  });
  apply();
})();
'''

html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>白族服饰地名与支系归属公开源核对 · 离线报告</title>
<style>{CSS}</style></head>
<body>
<header class="top"><div class="inner">
<h1>白族服饰地名与支系归属公开源核对</h1>
<p>洱源、大理、鹤庆、剑川、云龙、宾川、保山、兰坪、丽江：乡镇 / 行政村 / 自然村 / 片区与支系称谓逐条核对</p>
<p>只读公开无登录资料（政府公开页、区划/统计/规划 PDF、官方媒体、馆藏卡原文与公开检索摘要）；未登录、未绕验证码/付费、未联系机构、未上传图片。</p>
<div class="meta">生成日期 2026-12-20 ｜ 核对项 {len(v)} ｜ 来源 {len(s)} ｜ 复核 {len(r)} ｜ 旧账只读，未改旧文件 ｜ 本页为单文件离线报告：无外链、无图片、无网络请求</div>
</div></header>
<div class="wrap">
<nav class="toc">
<a href="#summary">摘要</a><a href="#findings">最有价值发现</a><a href="#ambiguities">歧义/更正清单</a>
<a href="#ledger">逐条核对</a><a href="#review">复核表</a><a href="#sources">来源台账</a><a href="#method">口径与边界</a>
</nav>

<section id="summary">
<h2>一、摘要</h2>
<div class="stats">{stat_cards}</div>
<div class="lead">
<p><b>要解决的问题：</b>旧账（atlas-collection 轮3–6、round7、atlas-evidence-index 的 branch-history 与 rounds-r3r4）中，报道/图注常以镇名、片区名或平台名充当“村名/支系名”。本轮把已出现或待补的凤羽、九河、六合/中江、保山阿石寨、邓川/右所、喜洲本村、银桥、双廊、挖色、海东、上关、甸南、周城、沙溪、云龙关坪与山地、兰坪拉玛人，以及报道提到的荛村、彩龙社区、湾桥、瓦窑三寨、关坪元里场组/龙棚组、寺前村、白草龙村等逐条拆到行政层级。</p>
<p><b>结论概览：</b>确认 {rc.get('确认',0)} 项；部分确认 {rc.get('部分确认',0)} 项；更正 {rc.get('更正',0)} 项；存疑 {rc.get('存疑',0)} 项；未找到 {rc.get('未找到',0)} 项。行政证据：明确记载 {ae.get('明确记载',0)} / 间接推断 {ae.get('间接推断',0)} / 存疑 {ae.get('存疑',0)}；支系证据：明确记载 {be.get('明确记载',0)} / 间接推断 {be.get('间接推断',0)} / 存疑 {be.get('存疑',0)}。{e(offline_note)}</p>
<p><b>最需要改写的三处：</b>①“甸南”是传统片区名，主要对应鹤庆县金墩乡，不是乡镇；②“六合/中江”把六合彝族乡与龙开口镇中江村并作一个支系档，且六合公开服饰主体是彝族支系白依人；③“上关”同时可指上关镇（原江尾镇）与喜洲镇上关村，省博“上关鱼尾帽金花服”不能据标签定镇/村。</p>
</div>
</section>

<section id="findings">
<h2>二、最有价值发现（逐条带核对项/来源）</h2>
<div class="findings">{finding_html}</div>
</section>

<section id="ambiguities">
<h2>三、歧义与更正清单（{len(amb_rows)} 项非“确认”）</h2>
{amb_html}
</section>

<section id="ledger">
<h2>四、逐条核对（{len(v)} 项）</h2>
<div class="controls">
<input id="q" type="search" placeholder="搜索地名、乡镇、支系、歧义、备注…" aria-label="搜索">
<button type="button" data-filter-res="ALL" class="active">全部</button>
<button type="button" data-filter-res="确认">确认</button>
<button type="button" data-filter-res="部分确认">部分确认</button>
<button type="button" data-filter-res="更正">更正</button>
<button type="button" data-filter-res="存疑">存疑</button>
<button type="button" data-filter-res="未找到">未找到</button>
<span class="count" id="visible-count"></span>
</div>
<div class="cards" id="ledger-cards">{ledger_cards}</div>
</section>

<section id="review">
<h2>五、逐条复核表（review.csv，{len(r)} 行）</h2>
<p class="refs">证据层级只用“明确记载 / 间接推断 / 存疑”；推断不写成定论。表格可横向滚动查看。</p>
{review_table}
</section>

<section id="sources">
<h2>六、来源台账（sources.csv，{len(s)} 条）</h2>
<p class="refs">URL 以纯文本展示（不可点击），以保持外链 0；访问状态如实标注“直读正文 / 下载PDF抽取 / 检索索引摘要 / 旧账转引”，未绕验证码或付费墙。</p>
{sources_table}
</section>

<section id="method">
<h2>七、口径、方法与边界</h2>
<div class="lead">
<p><b>1. 行政层级：</b>先以官方行政区划/统计/规划页确定“县—乡镇—行政村—自然村/村民小组”，再看报道/图注写到哪一级。镇名（如喜洲、双廊、挖色、海东、上关、银桥、湾桥、周城、沙溪、关坪、九河、凤羽、右所、邓川）不能自动当村名；片区名（甸南、洱海东岸/海东片区、邓川坝子、山地白族）不能当乡镇。</p>
<p><b>2. 支系称谓：</b>只录原文或可核官方页的称谓（如“洱源·凤羽”“鹤庆·甸南”“白族拉玛人/那马人”“山地白族”“喜洲镇周城村”“沙溪米坪山花服”），不把村/镇/片区名强行升级为民族支系定论。</p>
<p><b>3. 证据层级：</b>“明确记载”=官方页/馆藏卡/权威媒体原文直接写出该行政隶属或支系名；“间接推断”=可由上下文/同名/邻接关系推得，但原文未直写；“存疑”=来源冲突、只有标签或只有二手摘要。三者均在 village-branch.tsv 与 review.csv 分列。</p>
<p><b>4. 读取边界：</b>全部公开无登录；社媒/微信/彩龙遇到验证/异常页即停止，不绕；百科/地名库/商业站仅作二手线索并标注；官方PDF以本地文本抽取核对；官方页直链失效（如上关镇卫生院）只引检索索引摘要并注明。未上传图片、未联系机构、未改旧账。</p>
<p><b>5. 不把推断当定论：</b>“荛村”无公开记录，仅列“疑为萂村之误”；“上关鱼尾帽”镇/村未定；4104“勒墨人/云南兰坪”与兰坪拉玛人/那马人冲突，均保持存疑并给出补证路径。</p>
</div>
</section>

<footer>
<p>本报告由 docs/atlas-geography-check/scripts/build_report.py 生成；数据源文件：village-branch.tsv（{len(v)} 行）、sources.csv（{len(s)} 行）、review.csv（{len(r)} 行）。校验脚本 verify.py，断网验收 offline_qa.js / run_offline_qa.sh。仅安全文本；无图片、无外链、无第三方脚本。</p>
</footer>
</div>
<script>{JS}</script>
</body></html>
'''

out = BASE/'offline-report.html'
out.write_text(html_doc, encoding='utf-8')

# build manifest (data + report + scripts + README if exists)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
manifest = {'generated_at': datetime.now().astimezone().isoformat(timespec='seconds'),
            'files': {},
            'stats': {'checks': len(v), 'sources': len(s), 'reviews': len(r),
                      'resolution': rc, 'admin_evidence': ae, 'branch_evidence': be, 'review_evidence': re_}}
for p in [BASE/'village-branch.tsv', BASE/'sources.csv', BASE/'review.csv', out,
          BASE/'scripts'/'build_report.py', BASE/'scripts'/'verify.py', BASE/'scripts'/'offline_qa.js',
          BASE/'scripts'/'run_offline_qa.sh', BASE/'scripts'/'run.sh', BASE/'README.md']:
    if p.exists():
        manifest['files'][str(p.relative_to(BASE))] = {'sha256': sha(p), 'bytes': p.stat().st_size}
(BASE/'build-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print('wrote', out, out.stat().st_size, 'bytes; manifest', len(manifest['files']), 'files')
