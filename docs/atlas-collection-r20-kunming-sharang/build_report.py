# -*- coding: utf-8 -*-
"""生成 report/index.html 与 report/thumbs/*.jpg（改 CSV 后重跑即同步）"""
import csv
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REP = os.path.join(HERE, 'report')
TH = os.path.join(REP, 'thumbs')
os.makedirs(TH, exist_ok=True)


def rows(name):
    with open(os.path.join(HERE, name), encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


class H(str):
    """已构造好的 HTML 片段，table() 不再转义"""


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


ph = rows('photos.csv')
bp = rows('branch-profile.csv')
pt = rows('parts.csv')
vs = rows('vs-dali.csv')
lx = rows('bai-lexicon-km.csv')
rv = rows('review.csv')
src = rows('sources.csv')

for p in ph:
    if p['net_new'] == '1':
        im = Image.open(os.path.join(HERE, p['file'])).convert('RGB')
        im.thumbnail((760, 760), Image.LANCZOS)
        im.save(os.path.join(TH, p['pid'] + '.jpg'), 'JPEG', quality=86, optimize=True)
im = Image.open(os.path.join(HERE, 'evidence/ev-04-babei-1094.jpg')).convert('RGB')
im.thumbnail((900, 900), Image.LANCZOS)
im.save(os.path.join(TH, 'babei.jpg'), 'JPEG', quality=88, optimize=True)

N_PARTS = len(pt)
N_LEX = sum(1 for r in lx if not r['category'].startswith('地名'))
N_NEW = sum(1 for r in ph if r['net_new'] == '1')
N_UP = sum(1 for r in ph if r['admit'].startswith('升版') or r['admit'].startswith('基线'))
N_FAIL = sum(1 for r in ph if r['gate'] == 'fail')
VILL = 7


def table(headers, body, cls=''):
    o = ['<table class="%s"><thead><tr>' % cls]
    o += ['<th>%s</th>' % esc(h) for h in headers]
    o.append('</tr></thead><tbody>')
    for r in body:
        o.append('<tr>' + ''.join('<td>%s</td>' % (c if isinstance(c, H) else esc(c)) for c in r) + '</tr>')
    o.append('</tbody></table>')
    return '<div class="tw">' + '\n'.join(o) + '</div>'


def bp_table():
    body = []
    for r in bp:
        if r['level'] == '族源说' or r['level'] == '族源说旁证' or r['level'] == '语言':
            body.append([r['row_id'], H('<b>%s</b><br><span class="q">%s</span>' % (esc(r['name_原文']), esc(r['migration_claim_原文']))),
                         H(esc(r['migration_school']) + '<br><span class="note">' + esc(r['evidence_basis']) + '</span>'),
                         esc(r['sid']), r['evidence_grade']])
        else:
            body.append([r['row_id'], H('<b>%s</b><br><span class="note">%s</span>' % (esc(r['name_原文']), esc(r['admin_原文']))),
                         H(esc(r['households_原文']) + '／' + esc(r['population_原文']) + '<br><span class="q">白族：'
                          + esc(r['bai_pop_原文']) + ('（' + esc(r['bai_share_原文']) + '）' if r['bai_share_原文'] not in ('—', '') else '') + '</span>'),
                         esc(r['villages_原文']), esc(r['sid']), r['evidence_grade']])
    return table(['编号', '地名／族源说（原文）', '户口／白族人口（原文）', '村组（原文）', '源', '级'], body)


def parts_table():
    body = []
    for r in pt:
        body.append([r['part_id'], H('<b>%s</b>' % esc(r['part_term_原文'])), esc(r['category']),
                     esc(r['materials_原文']) + '／' + esc(r['colour_原文']),
                     esc(r['embroidery_原文']),
                     esc(r['photo_ids']), r['evidence_grade']])
    return table(['#', '部件（原词）', '类', '材质／色', '绣样', '图', '级'], body)


def vs_table():
    body = []
    for r in vs:
        cls = {'同': 'v-same', '异': 'v-diff', '部分同': 'v-part', '无法比': 'v-na'}.get(r['verdict'], '')
        body.append([r['cmp_id'], H('<b>%s</b>' % esc(r['part_key'])),
                     esc(r['sharang_原文']), esc(r['dali_原文']),
                     H('<span class="%s">%s</span>' % (cls, esc(r['verdict']))),
                     esc(r['diff']), r['evidence_grade']])
    return table(['#', '部件', '沙朗（原文）', '大理（原文／依据）', '判定', '差异／缺口', '级'], body)


def lex_table():
    body = []
    for r in lx:
        body.append([r['lex_id'], H('<b>%s</b>' % esc(r['term_原文'])),
                     esc(r['variant_原文']), esc(r['category']),
                     esc(r['gloss_原文']), H('<span class="unk">%s</span>' % esc(r['ipa'])),
                     esc(r['tone_marking']), r['evidence_grade']])
    return table(['#', '词（原文）', '异写', '类', '原文释义', 'IPA', '标音方式', '级'], body)


def photo_table():
    body = []
    for r in ph:
        body.append([r['pid'], H('<b>%s</b><br><span class="note">%s</span>' % (esc(r['subject']), esc(r['scene_type']))),
                     '%s×%s' % (r['w'], r['h']),
                     (H('<span class="ok">%s</span>' % esc(r['gate'])) if r['gate'] == 'ok' else H('<span class="bad">%s</span>' % esc(r['gate']))),
                     esc(r['net_new']), esc(r['admit']), r['evidence_grade']])
    return table(['#', '内容', '像素', '门槛', '净新', '处置', '级'], body)


def rv_table():
    body = [[r['rv_id'], esc(r['target']), esc(r['claim_原文']), esc(r['finding']), esc(r['action'])] for r in rv]
    return table(['#', '对象', '原说法', '实况', '处置'], body)


def src_list():
    o = ['<ol class="srcl">']
    for r in src:
        o.append('<li><b>%s</b>　%s｜%s<br><span class="note">%s　<a href="%s">%s</a></span></li>' % (
            esc(r['sid']), esc(r['name']), esc(r['publisher']), esc(r['published_at']),
            esc(r['url']), esc(r['url'])))
    o.append('</ol>')
    return '\n'.join(o)


def photo_block():
    o = []
    for p in ph:
        if p['net_new'] == '1':
            o.append(
                '<figure class="ph"><img src="thumbs/%s.jpg" alt="%s">'
                '<figcaption><b>%s</b>　<span class="tag">净新</span>'
                '<div class="meta">%s｜%s×%s px（最短边 %s）｜%s｜%s</div>'
                '<p><b>可见：</b>%s</p><p class="note"><b>限制：</b>%s</p></figcaption></figure>' % (
                    esc(p['pid']), esc(p['subject']), esc(p['subject']), esc(p['scene_type']),
                    p['w'], p['h'], p['min_edge'], esc(p['evidence_grade']), esc(p['admit']),
                    esc(p['visible_structure']), esc(p['limits'])))
    return '\n'.join(o)


CSS = """
:root{--ink:#1a1916;--sub:#6c665c;--line:#d8d1c4;--bg:#faf7ef;--acc:#7d3a2c;--ok:#2f6b46;--bad:#9c3b2e}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.75 "Noto Serif SC","Songti SC",Georgia,serif}
.wrap{max-width:1080px;margin:0 auto;padding:48px 32px 96px}
h1{font-size:30px;line-height:1.35;margin:0 0 6px}
.sub{color:var(--sub);font-size:14px;margin:0 0 26px}
h2{font-size:21px;margin:46px 0 10px;padding-bottom:6px;border-bottom:2px solid var(--ink)}
h3{font-size:17px;margin:26px 0 8px}
p{margin:10px 0}
.lead{font-size:17px}
.kpi{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:22px 0 8px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:6px;padding:10px 12px}
.kpi b{display:block;font-size:23px;line-height:1.2}
.kpi span{font-size:12px;color:var(--sub)}
table{width:100%;border-collapse:collapse;margin:12px 0 6px;background:#fff;font-size:13px}
th,td{border:1px solid var(--line);padding:7px 8px;vertical-align:top;text-align:left}
th{background:#f0e9dc;font-weight:600;font-size:12.5px}
.q{font-size:12.5px;color:#3f3a33}
.note{font-size:12px;color:var(--sub)}
.ok{color:var(--ok);font-weight:700}
.bad{color:var(--bad);font-weight:700}
.unk{color:#8a5a12}
.v-same{color:var(--ok);font-weight:700}
.v-diff{color:var(--bad);font-weight:700}
.v-part{color:#8a5a12;font-weight:700}
.v-na{color:var(--sub);font-weight:700}
.tag{font-size:11px;padding:1px 8px;border-radius:99px;border:1px solid var(--ok);color:var(--ok)}
.ph{display:grid;grid-template-columns:330px 1fr;gap:16px;align-items:start;background:#fff;
 border:1px solid var(--line);border-radius:6px;padding:14px;margin:16px 0}
.ph img{width:100%;height:auto;border-radius:4px;display:block}
.ph p{font-size:13px;margin:6px 0}
.meta{font-size:11.5px;color:var(--sub);margin-top:3px}
.wide{background:#fff;border:1px solid var(--line);border-radius:6px;padding:12px;margin:16px 0}
.wide img{width:100%;height:auto;display:block;border-radius:4px}
.wide figcaption{font-size:12.5px;color:var(--sub);margin-top:8px;line-height:1.7}
blockquote{margin:12px 0;padding:10px 14px;border-left:3px solid var(--acc);background:#fff;font-size:14px}
.key{background:#fff;border:1px solid var(--line);border-left:5px solid var(--acc);padding:14px 16px;margin:16px 0}
ul,ol{padding-left:22px}
li{margin:5px 0}
.srcl{font-size:13px}
.srcl li{margin:8px 0}
.foot{margin-top:44px;border-top:1px solid var(--line);padding-top:14px;font-size:12px;color:var(--sub)}
a{color:var(--acc);word-break:break-all}
.tw{overflow-x:auto}
.tw table td:first-child,.tw table th:first-child{white-space:nowrap}
@media (max-width:640px){
 body{font-size:15px}
 .wrap{padding:26px 14px 64px}
 h1{font-size:22px} h2{font-size:19px}
 .kpi{grid-template-columns:repeat(2,1fr)}
 table{font-size:12.5px}
 th,td{padding:6px 7px;word-break:break-word;overflow-wrap:anywhere}
 .ph{grid-template-columns:1fr}
 .tw{border:1px solid var(--line);border-radius:4px;background:#fff}
 .tw table{min-width:660px;margin:0;border:0}
 .tw table td:first-child,.tw table th:first-child{white-space:nowrap}
 .tw::before{content:"表较宽：左右滑动查看全部列";display:block;font-size:11px;color:var(--sub);padding:5px 8px;background:#f6f1e6;border-bottom:1px solid var(--line)}
 a{word-break:break-all}
}
"""

HTML = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>昆明沙朗白族：域外支系的服饰与“把被”</title>
<style>%(css)s</style></head><body><div class="wrap">

<h1>昆明沙朗白族：一支不在大理的白族，和它用自己的白语命名的背被</h1>
<p class="sub">R20 专路｜docs/atlas-collection-r20-kunming-sharang｜2026-12-26｜范围：昆明市五华区西翥街道沙朗坝子（沙朗、龙庆、陡坡、桃园等）</p>

<p class="lead">上一路（背被与背扇）在核对“背被”词条时，撞出一支<strong>不在大理州内</strong>的白族：昆明西郊沙朗。它把背被叫作<strong>“把被”</strong>，并且用<strong>一整套白语词</strong>命名四段——把被底、把背芯、档头、背带。这是本图鉴首次遇到“域外支系 + 成套白语部件词”。本轮只做这一支，做五件事：定位与人口、服饰逐部件、与大理逐件对照、白语词表、影像。</p>

<div class="kpi">
 <div><b>%(vill)d</b><span>有原文数据的村社级单位</span></div>
 <div><b>%(n_parts)d</b><span>服饰部件条目</span></div>
 <div><b>3 + 1</b><span>与大理“对上”的项（另 1 相连带同源）</span></div>
 <div><b>%(n_lex)d</b><span>白语服饰词（标音全 unknown）</span></div>
 <div><b>%(new)d</b><span>净新可用影像（另 %(up)d 帧同图升版）</span></div>
</div>

<h2>一、它在哪里，有多少人</h2>

<p>沙朗不是行政村，是昆明西北郊一片<strong>坝子</strong>的地名。行政上属五华区西翥街道——原文称“西翥坝子山清水秀，是昆明市唯一一个白族乡”（<span class="note">S-K01 / TP-K35</span>）。2004 年区划调整由西山区划入五华区，2009 年由乡改街道、村改社区，所以老材料里的“沙朗白族乡”与今天的“西翥街道沙朗片区”是同一块地。</p>

<blockquote>东村、大村、陡坡、龙庆、桃园、三多社区共有白族人口9000余人，约占沙朗总人口的46%。<br><span class="note">——五华区政府《71号提案答复的函》，2022-05-10（TP-K16）</span></blockquote>

<p>“近万人”是媒体与文旅口径（TP-K24），与官方的“9000余人”并不冲突，但<strong>两个数字不合并、不前推</strong>：前者是约数，后者带分母（沙朗总人口）却未给绝对值。</p>

%(bp)s

<p class="note">口径提示：陡坡社区 5 个居民小组里，白族占 39.5%（社区级）；单看陡坡村小组则占 90.6%（自然村级）。两个数字都对，混用就会得出“陡坡白族不到一半”或“陡坡几乎全白族”两种相反的印象。</p>

<h3>迁徙：四说并存，全部是“文献说的”</h3>

<p>公开材料给了四种说法，且互相不兼容：南诏 794 年随建拓东城迁来（区融媒与街道文旅口径）、元代以来分期分批（王锋 2001，王俊 2020 综述）、明初随沐英平滇（民国《昆明县乡土教材》）、按姓氏分时的口碑（段姓元代、李姓明初、东村张姓雍正自西村迁）。其中只有“元代分批说”带证据链（明代沙浪里／沙浪哨建置、金石不见元代及以前之物、语言差异）。</p>

<div class="key"><b>纪律：</b>以上四说全部登记在 <code>branch-profile.csv</code> 的 <code>level=族源说</code> 行，<code>evidence_basis</code> 一律写“文献／口碑”，<strong>不得</strong>作为形制证据使用。下文第六节把“文献说的”和“本表证的”分开列。</div>

<h2>二、服饰逐部件</h2>

<p>主文本（区级融媒，S-K02）用一段话把一位沙朗妇女从头到脚写完了，这是本支最完整的一段服饰描述——比大理任何一个支系的公开描述都完整，却几乎没有对应的实物图。逐件拆开如下，<strong>部件名一律照录原词</strong>，地方俗称（如“滚衣”）不改写成通用名。</p>

%(parts)s

<h3>“把被”四段：图—文—位第一次对齐</h3>

<figure class="wide"><img src="thumbs/babei.jpg" alt="沙朗把被平铺">
<figcaption><b>把被平铺（S-K04，1094×730，dHash 与 r19 F05-07 距离 0，同图升版，净新 0）</b>　黑地近方形主幅；中央红缎方片（<b>把背芯</b>）白线滚边，绣双鸟与牡丹折枝；上端横带（<b>档头</b>）绣紫／橙红折枝菊与小花；左右各出蓝地背带（<b>背带</b>），带端见浅色交叉四瓣纹；自四角向心各一道斜缝线，底（<b>把被底</b>）为整幅黑布。</figcaption></figure>

<p>四段里，<strong>“档头”是唯一图、文、位三项都对得上的部件</strong>：原文说“可以折下来，也可以拉上去为孩子挡风，上面多数绣扭瓣菊花、茶花”（TP-K04），实物上端横带正是折枝菊。这一条足以把四段命名从“文本术语”抬到“有实物对应的术语”。</p>

<p>但另有三处必须写明：<br>
① 原文说“把背底一般用蓝色棉布”，实物底是<strong>黑地</strong>——两种可能：该件另选底色，或“底”指里层而非外面。两说并列存疑，不改原文。<br>
② 背带的“白线密密绣出四叶草”，实物只在带端看见浅色交叉／四瓣纹，中段被裁切、看不清，故不写“通体四叶草”。<br>
③ 毛毡夹层完全不可见，只有文本。</p>

<h2>三、与大理逐件对照</h2>

<p>判定只有四档：<b>同</b>／<b>异</b>／<b>部分同</b>／<b>无法比</b>。“无法比”不是“异”——它表示大理侧没有同层级的著录，写“不同”会冤枉大理，写“相同”会冤枉沙朗。</p>

%(vs)s

<h3>四段能不能一一对应？答：三段对得上，一段对不上，还多出一层</h3>

<div class="key">
<p><b>对得上（3 项）：</b>把背芯 ↔ 背扇心（同为中部主幅、同贴护婴儿背）；档头 ↔ 盖帕（同为遮头挡风，但<b>功能对、结构不对</b>：盖帕是可拆的独立附件，档头是同片织物上端的前折段）；背带 ↔ 背扇手（同为两侧系绑长带，且信息互补——沙朗给“前硬后软”，大理给“宽 10–15cm”）。</p>
<p><b>对不上（1 项）：</b>把被底 <b>≠</b> 背扇脚（尾）。大理的“脚”是向下延伸、兜住臀腿的<strong>另一段织物</strong>，“一般长于背扇心”；沙朗的“底”是整幅的<strong>底层衬布</strong>。换句话说：<b>大理多一段、沙朗多一层</b>。</p>
<p><b>另多一项：</b>沙朗明写“内衬毛毡”并与“护脊柱”绑定；大理侧只有“棕毡／毡／布壳”三选的概述，无功能解释。这是本轮最实的一条“同”，但它<strong>只能作同源线索，不能证迁徙</strong>。</p>
</div>

<p>所以把被四段与“心／脚／手／盖帕”<strong>不是一一对应</strong>，是“三对一缺一多”。上一路 README 说沙朗四段“术语最全”，这只在<strong>名称条目数</strong>上成立，结构上并不比大理全——已写入 <code>review.csv</code> RV-04。</p>

<h2>四、白语词表</h2>

<p>本支服饰词能确认的只有 5 条，全部来自同一段文字；<strong>没有任何一条带标音</strong>。原文只说“在沙朗白语中叫”，未给白文、未给拉丁转写、未给声调。因此 5 条的 IPA 全部记 <code>unknown</code>，标音方式记 <code>none</code>——这是结论，不是待办。</p>

%(lex)s

<p>三条要紧的观察：<br>
① <strong>“把被”与“把背”同段并用</strong>（TP-K01 用“把被”，TP-K02 用“把背”），是同一词的两个汉字写法。按上一路的口径，同物异名不合并词条，两个写法都留。<br>
② <strong>“档头”是四段里唯一不带“把”字的</strong>。它是否借自汉语（“裆／当”），原文未说，本轮不判。<br>
③ 王俊综述里那句“各村白语相互之间又有明显区别，可能是各村的先民来自大理的不同地区”，对本表是硬约束：<strong>不能拿大理某一点的白语去给沙朗词补音</strong>。</p>

<h2>五、影像：净新 %(new)d 帧，另有 5 帧同图（其中 3 帧升版）</h2>

<p>这一支的影像情况很反常：<strong>文字极全，图极少，且原始图普遍偏小</strong>。以把被为例，同一张照片在三个落点分别是 1094×730、640×427、547×365——只有昆明信息港（主文本）那一处低于 400px 门槛。判“可否入册”必须按<strong>同一张图能达到的最高分辨率</strong>来判，不能只看手上那一份。</p>

%(photos)s

%(photoblock)s

<p class="note">净新计 3 帧（P-K01／P-K02／P-K03），全部是区级融媒与市级媒体的实拍，人物为传承人张菊芳（沙朗西村，白族）；其余 7 帧或为同图升版、或为基线件、或未达门槛，逐帧写明理由。400px 门槛<strong>未放宽</strong>：P-K05／P-K07 为 365、P-K10 为 300，一律不入册。</p>

<h2>六、谱系：“文献说的”与“本表证的”，分开记</h2>

<h3>文献说的（不入形制，只作背景）</h3>
<ul>
<li>794 年自大理迁来（南诏异牟寻归唐、建拓东城）；地名“沙朗”是白语“三浪（浪穹诏、施浪诏、邓赕诏）”的汉字记音；祖先“河蛮”主体为大理太和城人，从“剑浪”（今剑川等）转徙。— S-K13／S-K14</li>
<li>元代以来分期分批迁入，明代已定居沙朗（沙浪里、沙浪哨）。— S-K15（王锋 2001）／S-K16（王俊 2020）</li>
<li>明初随沐英平滇自大理、鹤庆、丽江诸县迁来。— 民国《昆明县乡土教材》转引（S-K15）</li>
<li>分姓时间表：段姓元代、李姓明初、东村张姓雍正自西村迁。— 村内口碑（S-K15）</li>
</ul>

<h3>本表证的（只到“同源线索”为止）</h3>
<ul>
<li><b>器类同：</b>同为背负婴幼儿的器具，同在“外婆送竹米／娘家贺生”的礼俗位置上（TP-K01）。</li>
<li><b>结构部分同：</b>主幅＋两侧长带＋上端遮护段＋内衬硬层，四要素齐备（K-V10／K-V11／K-V12／K-V15）。</li>
<li><b>差别也在结构里：</b>无“脚（尾）”、无流苏、无铜钱、无绣球凸钉；把被是“底—芯—档头—带”的层叠，不是“心—脚—手—盖帕”的分段（K-V13／K-V14）。</li>
<li><b>语言学证据只有一层：</b>“把被”及其三段子词是<strong>成套白语命名</strong>，说明这套器物在本支是<strong>用白语思维分类的</strong>——这是文化归属的强证据，但它证明的是“这套词属于白语”，<strong>不证明</strong>“这些人从大理哪一支来、哪一年来”。</li>
</ul>

<div class="key">结论口径：沙朗白族是白族（官方与学术口径一致），其把被与大理背扇<strong>同源</strong>（结构四要素齐备、硬衬同用毡），但<strong>“同源”不等于“同型”</strong>，更不等于“可据形制反推迁徙路线”。凡是“794 年”“元代”“明初”这类年代句，一律标注为文献说，不得写在形制段里。</div>

<h2>七、复核（对 r19／r20 兄弟轮）</h2>

%(review)s

<h2>八、纪律与复算</h2>

<ul>
<li>strict＝0、publishable＝0；全表只用 <code>evidence_grade</code>（A／B／C／D）；本轮无 A 级（无国家级通讯社原发＋逐图图注齐备的组稿）。</li>
<li>只计净新：%(new)d 帧；同图 5 帧（含 3 帧升版）、未达门槛 %(fail)d 帧均计 0。</li>
<li>400px 门槛未放宽；族属／村籍凡原文未注一律“未注”，不推断；P-K10 的村籍按“依页面主题推定”单列，不入册。</li>
<li>未推送、未联系机构、未登录、未绕墙；全部素材为公开页面与公开图库预览图，许可一律 internal-only。</li>
<li>表内 <code>sid</code>→sources.csv；<code>tp</code>→text-passages.csv；<code>pid</code>→photos.csv；<code>part_id</code>→parts.csv；<code>cmp_id</code>→vs-dali.csv。</li>
</ul>

<h3>来源</h3>
%(srcl)s

<div class="foot">复算：<code>python3 build_tables.py &amp;&amp; python3 build_report.py &amp;&amp; python3 shots.py</code>　｜　1280／390 双视口 scrollWidth 均等于视口宽（见 verification.md）</div>

</div></body></html>
"""

_D = dict(css=CSS, vill=VILL, n_parts=N_PARTS, n_lex=N_LEX, new=N_NEW, up=N_UP, fail=N_FAIL,
          bp=bp_table(), parts=parts_table(), vs=vs_table(), lex=lex_table(),
          photos=photo_table(), photoblock=photo_block(), review=rv_table(), srcl=src_list())
import re as _re
HTML = _re.sub(r'%\((\w+)\)[sd]', lambda m: str(_D[m.group(1)]), HTML)

with open(os.path.join(REP, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(HTML)
print('ok report/index.html', len(HTML))
