# -*- coding: utf-8 -*-
"""r20-carrier 报告页与缩略图：输出 report/index.html 与 report/thumbs/*.jpg"""
import csv, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REP = os.path.join(HERE, 'report')
TH = os.path.join(REP, 'thumbs')
os.makedirs(TH, exist_ok=True)


def rows(name):
    with open(os.path.join(HERE, name), encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


ph = rows('photos.csv')
for p in ph:
    if p['net_new'] == '1':
        src = os.path.join(HERE, p['file'])
        dst = os.path.join(TH, p['pid'] + '.jpg')
        im = Image.open(src).convert('RGB')
        im.thumbnail((620, 620), Image.LANCZOS)
        im.save(dst, 'JPEG', quality=84, optimize=True)

cs = rows('carrier-structure.csv')
ty = rows('tying.csv')
bb = rows('by-branch.csv')
ce = rows('catalog-entries.csv')
un = rows('unusable.csv')
rv = rows('review.csv')


def struct_table():
    o = ['<table><thead><tr><th>部件（原词）</th><th>命名体系</th><th>位置／功能</th>'
         '<th>原文依据</th><th>级</th></tr></thead><tbody>']
    for r in cs:
        o.append('<tr><td><b>%s</b><br><span class="rid">%s</span></td><td>%s</td>'
                 '<td>%s<br><span class="fn">%s</span></td><td class="q">%s<br><span class="src">%s</span></td>'
                 '<td class="g %s">%s</td></tr>' % (
                     esc(r['part_term_原文']), esc(r['part_id']), esc(r['term_set']),
                     esc(r['position']), esc(r['note']), esc(r['function_原文']), esc(r['sid']),
                     'd' if r['evidence_grade'] == 'D' else '', esc(r['evidence_grade'])))
    o.append('</tbody></table>')
    return '\n'.join(o)


def tying_table():
    o = ['<table><thead><tr><th>问</th><th>答（原文）</th><th>对象</th><th>定性</th><th>级</th></tr></thead><tbody>']
    for r in ty:
        o.append('<tr><td><b>%s</b><br><span class="rid">%s</span></td>'
                 '<td>%s<br><span class="q">“%s”</span></td><td>%s</td>'
                 '<td class="%s">%s</td><td class="g %s">%s</td></tr>' % (
                     esc(r['aspect']), esc(r['tie_id']), esc(r['statement']), esc(r['quote_原文']),
                     esc(r['applies_to']),
                     'unk' if 'unknown' in r['verdict'] else '',
                     esc(r['verdict']), 'd' if r['evidence_grade'] == 'D' else '',
                     esc(r['evidence_grade'])))
    o.append('</tbody></table>')
    return '\n'.join(o)


def branch_table():
    o = ['<table><thead><tr><th>支系</th><th>形制</th><th>绣面</th><th>铜钱</th>'
         '<th>流苏</th><th>尺寸（原文）</th><th>判定</th></tr></thead><tbody>']
    for r in bb:
        o.append('<tr><td><b>%s</b><br><span class="rid">%s</span></td><td>%s</td><td>%s</td>'
                 '<td>%s</td><td>%s</td><td>%s</td><td class="%s">%s</td></tr>' % (
                     esc(r['branch']), esc(r['county']), esc(r['shape']),
                     esc(r['face_embroidery']), esc(r['copper_coin']), esc(r['tassel']),
                     esc(r['size_原文']),
                     'unk' if r['admit'] in ('未取得', '仅间接', '仅名目', '仅对照') else '',
                     esc(r['admit'])))
    o.append('</tbody></table>')
    return '\n'.join(o)


def ce_table():
    o = ['<table><thead><tr><th>件</th><th>收藏</th><th>尺寸（原文·不倒推）</th>'
         '<th>口径</th><th>级</th></tr></thead><tbody>']
    for r in ce:
        o.append('<tr><td><b>%s</b><br><span class="rid">%s</span></td><td>%s</td>'
                 '<td class="size">%s</td><td class="note">%s</td><td class="g">%s</td></tr>' % (
                     esc(r['name_原文']), esc(r['obj_id']), esc(r['holder']),
                     esc(r['size_原文']), esc(r['size_note']), esc(r['evidence_grade'])))
    o.append('</tbody></table>')
    return '\n'.join(o)


def photo_block():
    o = []
    for p in ph:
        if p['net_new'] == '1':
            o.append(
                '<div class="ph"><img src="thumbs/%s.jpg" alt="%s">'
                '<div class="phb"><div class="ch"><b>%s</b><span class="tag ok">净新</span></div>'
                '<div class="meta">%s｜%s×%s px（最短边 %s）｜%s</div>'
                '<p><b>可见结构：</b>%s</p><p class="note"><b>限制：</b>%s</p></div></div>' % (
                    esc(p['pid']), esc(p['subject']), esc(p['subject']), esc(p['scene_type']),
                    esc(p['w']), esc(p['h']), esc(p['min_edge']), esc(p['evidence_grade']),
                    esc(p['visible_structure']), esc(p['limits'])))
    return '\n'.join(o)


def un_table():
    o = ['<table><thead><tr><th>影像</th><th>像素</th><th>不可用原因</th><th>处置</th></tr></thead><tbody>']
    for r in un:
        o.append('<tr><td>%s<br><span class="rid">%s</span></td><td class="num">%s×%s</td>'
                 '<td>%s<br><span class="note">%s</span></td><td>%s</td></tr>' % (
                     esc(r['subject']), esc(r['uid']), esc(r['w']), esc(r['h']),
                     esc(r['reason_class']), esc(r['reason_原文']), esc(r['decision'])))
    o.append('</tbody></table>')
    return '\n'.join(o)


def rv_table():
    o = ['<table><thead><tr><th>复核</th><th>原说法</th><th>实况</th><th>处置</th></tr></thead><tbody>']
    for r in rv:
        o.append('<tr><td>%s<br><span class="rid">%s</span></td><td class="q">%s</td>'
                 '<td>%s</td><td>%s</td></tr>' % (
                     esc(r['target']), esc(r['rv_id']), esc(r['claim_原文']),
                     esc(r['finding']), esc(r['action'])))
    o.append('</tbody></table>')
    return '\n'.join(o)


HTML = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>R20 背被与背扇专路 · 结构、系法、谱系</title>
<style>
:root{--ink:#1b1a17;--sub:#6b655c;--line:#d9d2c6;--bg:#faf7f0;--acc:#8a3b2e;--ok:#2f6b46;--dn:#9a9384}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.72 "Noto Serif SC","Songti SC",Georgia,serif}
.wrap{max-width:1080px;margin:0 auto;padding:48px 32px 96px}
h1{font-size:30px;line-height:1.35;margin:0 0 6px}
.sub{color:var(--sub);font-size:14px;margin:0 0 28px}
h2{font-size:21px;margin:44px 0 10px;padding-bottom:6px;border-bottom:2px solid var(--ink)}
h3{font-size:17px;margin:24px 0 8px}
p{margin:10px 0}
.lead{font-size:17px}
.kpi{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:22px 0 8px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:6px;padding:10px 12px}
.kpi b{display:block;font-size:24px;line-height:1.2}
.kpi span{font-size:12px;color:var(--sub)}
table{width:100%;border-collapse:collapse;margin:12px 0 6px;background:#fff;font-size:13.5px}
th,td{border:1px solid var(--line);padding:8px 9px;vertical-align:top;text-align:left}
th{background:#f1ebdf;font-weight:600;font-size:13px}
.rid{font:11px/1.4 ui-monospace,Menlo,monospace;color:var(--dn)}
.fn{font-size:12px;color:var(--sub)}
.q{color:#3f3a33;font-size:12.5px}
.src{font-size:11.5px;color:var(--dn)}
.note{font-size:12px;color:var(--sub)}
.size{font-size:13px;font-weight:600}
.g{text-align:center;font-weight:700}
.g.d{color:var(--dn)}
.unk{color:#8a5a12}
.ph{display:grid;grid-template-columns:300px 1fr;gap:16px;align-items:start;background:#fff;
 border:1px solid var(--line);border-radius:6px;padding:14px;margin:14px 0}
.ph img{width:100%;height:auto;border-radius:4px;display:block}
.ph p{font-size:13px;margin:6px 0}
.ch{display:flex;gap:8px;align-items:center;margin-bottom:4px}
.tag{font-size:11px;padding:2px 8px;border-radius:99px;border:1px solid var(--ok);color:var(--ok)}
.meta{font-size:11.5px;color:var(--sub)}
blockquote{margin:10px 0;padding:10px 14px;border-left:3px solid var(--acc);background:#fff;
 font-size:14px;color:#3f3a33}
.verdict{background:#fff;border:1px solid var(--line);border-left:5px solid var(--acc);
 padding:14px 16px;margin:16px 0;border-radius:4px}
ul,ol{padding-left:22px}
li{margin:5px 0}
.foot{margin-top:40px;border-top:1px solid var(--line);padding-top:14px;font-size:12px;color:var(--sub)}
@media (max-width:640px){
 body{font-size:15px}
 .wrap{padding:28px 16px 64px}
 h1{font-size:23px} h2{font-size:19px}
 .kpi{grid-template-columns:repeat(2,1fr)}
 table{font-size:13px}
 th,td{padding:6px 7px;word-break:break-word;overflow-wrap:anywhere}
 table{table-layout:auto}
 .ph{grid-template-columns:1fr}
}
</style></head><body><div class="wrap">

<h1>背被与背扇：部件、系法、谱系与归属</h1>
<p class="sub">R20 专路 · docs/atlas-collection-r20-carrier ｜ 2026-12-26 ｜ 支系：大理／洱源／剑川／鹤庆／云龙／宾川／兰坪（＋昆明沙朗对照）</p>

<p class="lead">照片测量 v2 把 18,712 个文件筛到 2,080 个候选，最后只有 18 张可测——而“背被”这一项是<strong>三方全缺</strong>：没有一张穿戴照，也没有一张可用的平铺照。童帽背被路虽拿到 18 件器物、含中国美术馆“凝爱于绣”展的白族花鸟铜钱背扇（68×192，叠绣／破线绣），<strong>形制与系法却从未拆过</strong>。本轮只做两件事：把背扇拆成部件，把系法读成条目，再用支系、馆藏、影像三类证据压住结论。</p>

<div class="kpi">
 <div><b>25</b><span>部件词条（照录原词）</span></div>
 <div><b>20</b><span>系法问答（8 条白族）</span></div>
 <div><b>7＋1</b><span>支系／沙朗对照</span></div>
 <div><b>5</b><span>白族馆藏尺寸（3 条已知＋2 新）</span></div>
 <div><b>2</b><span>净新影像（C 级）</span></div>
</div>

<h2>一、一句话结论</h2>
<div class="verdict">
<p><b>背被是“背孩子的器具”，不是“服饰配件”。</b>馆方定义作“背负、系绑和包裹婴幼儿的<strong>宽带与被子</strong>”，中央民族大学著录的原名是“背被”、标签是“<strong>生活用具</strong>”；《白族童帽》《白族头巾》《白族绣鞋》这类“服饰工艺品”辞条里没有一个字提到它。但它在礼俗上确有一层“配件性”：外婆送竹米必送、娘家贺生必备、与童帽同属外婆预备的那一套。因此<strong>建议图鉴单列一章（育儿器物章），不并入服饰配件章</strong>；理由与反例都写在第七节。</p>
<p><b>形制不是一个型，而是至少三个型</b>：横长带状（68×192，带手全长展开）／梯形包面＋黑布盖＋三角荷包流苏（46×66，喜洲）／山字形头部＋挑花菱格（无尺寸，云博与沙朗）。上一轮把“山字形帽头＋菱格身部＋绣花背带”写成“背被三段式”，只能算其中一型，<a href="#rv">第八节</a>已作更正。</p>
</div>

<h2>二、结构拆解：背扇由哪几部分组成</h2>
<p>部件名<strong>一律照录原词</strong>，不做统一化。现有两套完整命名（心／脚／手／盖帕，芯／脚／带／盖帕）、一套四段（盖／手／心／尾）、一套白语四段（把被底／把背芯／档头／背带），另有馆方对白族实物的描述性用词（包面、包口沿、黑布盖、流苏）。同指不同名的，分条并列，不合并词条——因为合并会抹掉“谁在什么语境下怎么叫”。</p>
__STRUCT__
<p class="note">两条“未见”必须留在表里：<b>系绳</b>与<b>响铃</b>。白族背被的系缚一律用“背带”，没有另设独立系绳的著录；铃铛只见于童帽（帽顶银铃、帽后银坠、“背后垂吊铃铛”），不得移植到背被。CSP-22 的“铜钱”按<strong>纹样</strong>记：中国美术馆件名“花鸟铜钱背扇”、纹样栏作“圆钱纹地”，展签与图像都没有实物铜钱缀缝。</p>

<h3>三套命名对照（同物异名，不合并）</h3>
<table><thead><tr><th>部件位置</th><th>中国美术馆／光明日报</th><th>中央民族大学</th><th>中国工艺美术馆</th><th>白语（沙朗）</th></tr></thead>
<tbody>
<tr><td>主幅（裹背）</td><td>背扇心</td><td>背扇芯</td><td>背扇心</td><td>把背芯</td></tr>
<tr><td>下段（兜臀腿）</td><td>背扇脚＝背扇尾</td><td>背扇脚（背扇尾）</td><td>背扇尾</td><td>—（未分此层）</td></tr>
<tr><td>两侧长带</td><td>背扇手（10—15cm 宽，二三米至十余米）</td><td>背扇带（约 10cm 宽）</td><td>背扇手</td><td>背带（前端增硬／后端软布条）</td></tr>
<tr><td>头部遮蔽</td><td>盖帕</td><td>盖帕</td><td>背扇盖</td><td>档头（可折下／可拉上）</td></tr>
<tr><td>底层</td><td>—</td><td>—</td><td>—</td><td>把被底</td></tr>
</tbody></table>

<h2>三、系法：怎么背</h2>
<p>白族一侧能站住的只有三件事：<b>两根带</b>（“两根背带上也绣着各种花卉”）、<b>胸前交叉</b>（“The ties are crisscrossed in front”）＋<b>绕腰打结</b>（“tied around the mother’s waist”）、<b>带的前后端分工</b>（前端白线绣四叶草增硬、后端软布条 “把孩子紧贴背部绑好打结”）。孩子朝向、单肩双肩、带长、腿部处置，文本侧一律 unknown——唯一能判的都是影像，且只到 C 级。</p>
__TY__
<div class="verdict"><p><b>系法这一项的关键判断：</b>“绕腰打结”是白族唯一成句的描述，但它出自一条英文二手（未注原始出处），因此只到 C；本土文本只说“绑好打结”，不说位置；影像两帧只见<strong>一条带过右肩</strong>，另一侧被幼儿遮挡，<strong>不能据此判为单肩系法</strong>。宁可留 unknown，也不用布依／侗／苗的步骤补白族。</p></div>

<h2>四、形制谱系：逐支系</h2>
<p>七支系里只有<strong>大理（喜洲／挖色／周城一带）</strong>有实物、有尺寸、有图；宾川、兰坪只有“裹背”这个词出现在绣品清单里；剑川、鹤庆、云龙连词都没有出现——而剑川的童品证据恰恰集中在布扎、鹤庆甸南的童品清单里恰恰没有背被。这不是“没有”，是<strong>未见</strong>。</p>
__BB__
<p class="note">沙朗（昆明五华西翥）单列且标“仅对照”：白语“把被”与四段术语最完整，但它不在大理州，不得并入州内支系形制。</p>

<h2>五、馆藏与展陈：凡公开页给尺寸的逐件抄</h2>
<p>单位与口径<strong>原样照录，不倒推</strong>。三条已知尺寸（68×192、53×36、46×66）本轮全部复核到原文，另补两条：云南省博物馆 64×43、中国妇女儿童博物馆 66×64。四条跨族件单独列出，因为它们恰好证明“背扇心”“盖帕”“背扇”都是可以<strong>单件流通</strong>的部件，且“花鸟铜钱”不是白族专属名目。</p>
__CE__
<div class="verdict"><p><b>口径警告（写进图鉴图注）：</b>“长×宽”“通高×幅宽”“高×宽”三种口径混用。中国美术馆 68×192 的 192 是与背扇手展开相容的横向量级；中央民族大学 46×66 是幅宽×通高；云南民族博物馆 53×36 是<strong>纸质底样</strong>，不是成衣尺幅。三者不能直接比大小，也不得用 192 去倒推带长——苗族件另有“背带带长 465cm”的单列量法，说明带长本来就是单独量的。</p></div>

<h2>六、影像侧：能看清背部结构的只有两张</h2>
<p>门槛不放宽：最短边 ≥400px，器物／结构须可读，族属须有原文或机构著录支撑。结果<strong>净新 2 帧</strong>，都是白族田间背孩子的实景（Minden Pictures，图库水印，器物非画面主体 → C 级）。两张都只解决一个问题：<b>孩子与母亲同向、一条宽带过肩、田间未拉盖</b>。</p>
__PH__
<p>不可用的十一路，逐条记理由——其中两条是“尺寸够但零净新”的重复（云南省博物馆平铺件、沙朗把被），一条是“尺寸够但器物是竹背篓”，一条是“尺寸够但族属未注”（云南网通用裹背照）。这一类最容易被当成战果，本轮全部剔除。</p>
__UN__

<h2>七、背被是“器具”还是“配件”</h2>
<h3>支持“器具”（育儿用具）</h3>
<ul>
<li>馆方定义：“用来背负、系绑和包裹婴幼儿的<strong>宽带与被子</strong>”——落点是带与被，不是衣与饰。</li>
<li>中央民族大学著录：原名“背被”，标签“<strong>生活用具</strong>”，学科“人文艺术”，用途“生活用途”，现存地点“库房”。</li>
<li>辞条体系：《白族童帽》《白族头巾》《白族绣鞋》《白族首饰》都立了条，<strong>背被没有条</strong>。分类系统自己把它放在服饰之外。</li>
<li>形制参数是器物参数：夹层衬棕毡／毛毡／竹编／布壳、“保护婴儿脊柱”、双带长二三米、可剪“背扇手”断亲——这些描述在讲一件<strong>装备</strong>，不在讲穿着。</li>
<li>使用场景是劳作：随母亲上山砍柴、下田插秧；两帧实景都在田里。</li>
</ul>
<h3>支持“配件”（礼俗与绣艺载体）</h3>
<ul>
<li>馈赠制度：外婆家送“竹米”必送（沙朗）、“娘家祝贺孩子出生的礼物”（云音）、“自古生命外婆传”（中国美术馆前言）。礼俗身份与童帽同构。</li>
<li>绣艺密度：满绣、叠绣＋破线绣、68 个绣球＋68 颗凸钉、钉泡／铝泡、彩色光片、流苏——工艺规格与服饰件同级，进的是美术馆而不是民俗器物库。</li>
<li>与童帽同属“外婆预备的那一套”，功能上成套（详见下一节）。</li>
</ul>
<div class="verdict"><p><b>结论与建议：</b>主定位写“<strong>育儿器具（背负具）</strong>”，副定位写“礼俗赠品＋绣艺载体”；图鉴<strong>单列一章</strong>，排在童帽之后、成衣之前，章名建议“背被与育儿器物”。不并入服饰配件章的理由是形制变量的性质不同：服饰按穿用部位分（头／身／腰／足），背被按<strong>承重与系缚</strong>分（心／脚／手／盖），两者无法共用一张分类表。反例也要写进去：它确实被当作外婆赠礼与绣艺竞技场，所以不能只当“筐”处理。</p></div>

<h2>八、与童帽对账：成套还是不成套</h2>
<table><thead><tr><th>判据</th><th>童帽</th><th>背被</th><th>是否成套</th></tr></thead><tbody>
<tr><td>同批征集</td><td>带馆藏号者 0 件（前轮 G07：仅背被带号）</td><td>中央民族大学 20032723，2003 年文物征集组征集</td><td><b>否</b>——无同批号可对</td></tr>
<tr><td>同村</td><td>萂村（挖色）11 种；凤羽凤翔村；沙朗（西翥）状元及第帽</td><td>喜洲（中民大）；“云南大理”（中国美术馆／云博）；沙朗把被</td><td><b>仅沙朗一组同村</b>，其余不重叠</td></tr>
<tr><td>同一展柜</td><td>孝感市博物馆“白族绣花帽”柜</td><td>同展“刺绣饰品”柜（含裹背）</td><td><b>否</b>——同展不同柜</td></tr>
<tr><td>礼俗成套（外婆预备／贺生）</td><td>凤羽白兔帽“出生之前外婆就已精心准备”；沙朗童帽为家中自绣</td><td>沙朗把被“外婆家来送竹米时必送”；云音“娘家祝贺孩子出生的礼物”</td><td><b>是（礼俗层）</b></td></tr>
<tr><td>形制呼应</td><td>山字形帽头、银片一排、绒球立杆</td><td>山字形头部、钉泡／铝泡、流苏</td><td><b>同构但不连体</b></td></tr>
</tbody></table>
<p class="note">判据口径：只记“有原文或馆方著录可对”的四项（同批／同村／同展柜／礼俗），不作“应该是一套”的推断。结论：<b>实物不成套，礼俗成套</b>。</p>

<h2 id="rv">九、复核上一轮三处</h2>
__RV__

<h2>十、纪律与口径</h2>
<ul>
<li>strict＝0、publishable＝0；全表只用 evidence_grade（A／B／C／D）。</li>
<li>只计净新：2 帧；其余 4 帧明标“重复／低清／题材无效／族属未注”。</li>
<li>族属：跨族对照件（苗族、侗族、布依族）在两表中以 admit 或 scope 标“跨族／不入白族”，不得并入白族形制。</li>
<li>尺寸：单位与口径照录，不倒推；unknown 一律写 unknown。</li>
<li>未推送、未联系机构、未登录、未绕墙；全部为公开页与公开图库预览图，许可一律 internal-only。</li>
</ul>

<p class="foot">表：carrier-structure.csv（25）· tying.csv（20）· by-branch.csv（8）· catalog-entries.csv（9）· photos.csv（6）· unusable.csv（11）· sources.csv（26）· text-passages.csv（25）· review.csv（3）｜复算：<code>python3 build_r20car.py</code> 与 <code>python3 build_report.py</code></p>
</div></body></html>
"""

HTML = (HTML.replace('__STRUCT__', struct_table())
            .replace('__TY__', tying_table())
            .replace('__BB__', branch_table())
            .replace('__CE__', ce_table())
            .replace('__PH__', photo_block())
            .replace('__UN__', un_table())
            .replace('__RV__', rv_table()))

with open(os.path.join(REP, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(HTML)
print('report/index.html written', len(HTML))
