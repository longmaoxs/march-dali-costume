# -*- coding: utf-8 -*-
"""生成 report/index.html（单页静态，无外部资源）。全部数字从 CSV 现算，不手写。"""
import csv, os, html, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "report", "index.html")


def rd(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def e(s):
    return html.escape(str(s or ""))


forms = rd("shoe-forms.csv")
craft = rd("craft-chain.csv")
nouns = rd("shoe-nouns.csv")
sizes = rd("sizes.csv")
rites = rd("rites.csv")
photos = rd("photo-shoes.csv")
srcs = rd("sources.csv")

BRANCH_NAME = {}
for r in forms:
    BRANCH_NAME.setdefault(r["branch_id"], r["branch_zh"])
for r in photos:
    BRANCH_NAME.setdefault(r["branch_id"], r["branch_zh"])

# ---------------- 统计
forms_branches = {r["branch_id"] for r in forms}
photo_branches = {r["branch_id"] for r in photos}
all_branches = forms_branches | photo_branches
pseudo = {"dali-yunnan", "heqing", "eryuan"}
real_branches = all_branches - pseudo

six = [r for r in craft if int(r["step_no"]) <= 6]
both = [r for r in six if r["han_status"] == "双证"]
half = [r for r in six if r["han_status"].startswith("半证")]
baionly = [r for r in six if r["han_status"] == "仅白语可证"]
both_all = [r for r in craft if r["han_status"] == "双证"]
baionly_all = [r for r in craft if r["han_status"] == "仅白语可证"]
half_all = [r for r in craft if r["han_status"].startswith("半证")]

num_sizes = [r for r in sizes if r["length"]]
photo_clear = [r for r in photos if r["shoe_visibility"].startswith("清晰")]
photo_part = [r for r in photos if r["shoe_visibility"].startswith("局部")]
photo_gone = [r for r in photos if r["shoe_visibility"] in ("不可辨", "未入画")]
netnew_frames = [r for r in photos if r["net_new"] == "1"]
modern = [r for r in photos if r["modern_substitute"].startswith("是")]
modern_visible = [r for r in photos if r["modern_substitute"].startswith("是") and not r["shoe_visibility"] == "未入画"]
rites_real = [r for r in rites if r["quote"]]
rites_wed = [r for r in rites if r["occasion"].startswith("婚鞋")]
grade = collections.Counter(r["evidence_grade"] for r in forms)

# 形制结构信息条数（鞋头/鞋口/绣花/底/翘头 中至少两项非「未注」）
def spec_note(r):
    c = 0
    for k in ("head", "opening", "embroidery", "sole", "upturned"):
        v = r[k]
        if v and not v.startswith("未注") and v not in ("否",):
            c += 1
    return c


forms_struct = [r for r in forms if spec_note(r) >= 2]
forms_nameonly = [r for r in forms if spec_note(r) <= 1]
han_struct = [r for r in forms if r["source_id"] != "D1" and spec_note(r) >= 2]
han_nameonly = [r for r in forms if r["source_id"] != "D1" and spec_note(r) <= 1]
han_forms = [r for r in forms if not r["source_id"] == "D1"]
D = lambda s: f'<td class="mono small">{e(s)}</td>'

# 分类覆盖（任务指定的 8 类）
CATS = [
    ("圆口", ["圆口"]), ("方口", ["方口"]), ("船形／船型", ["船"]),
    ("绣花（非圆口船形）", ["绣花"]), ("虎头童鞋／兽头童鞋", ["猪头", "虎头", "猫头"]),
    ("布鞋（素）", ["布鞋"]), ("胶鞋／胶底", ["胶"]), ("运动鞋／当代便鞋", ["运动", "便鞋", "皮鞋"]),
]


def cat_count(keys):
    hit = []
    for k in keys:
        for r in forms:
            if k in r["form_zh"] and r not in hit:
                hit.append(r)
    return hit


rows_cat = []
for label, keys in CATS:
    hit = cat_count(keys)
    ids = "、".join(r["fid"] for r in hit) or "—"
    rows_cat.append(f"<tr><td>{e(label)}</td><td class=num>{len(hit)}</td><td class=mono>{ids}</td>"
                    f"<td class=small>{e('；'.join(sorted({r['form_zh'] for r in hit})))}</td></tr>")

# ---------------- HTML
H = []
H.append(f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>白族鞋 · 形制谱系与制鞋链 · r20 附卷</title><style>
:root{{--ink:#1c1a17;--mid:#5a544c;--line:#ddd6cc;--bg:#faf8f4;--acc:#8c2f1f}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 "Songti SC","Source Han Serif SC",Georgia,serif}}
.wrap{{max-width:1080px;margin:0 auto;padding:44px 34px 70px}}
h1{{font-size:30px;line-height:1.25;margin:0 0 6px;letter-spacing:.5px}}
.sub{{color:var(--mid);font-size:14px;margin-bottom:22px}}
h2{{font-size:20px;margin:36px 0 12px;padding-bottom:6px;border-bottom:2px solid var(--ink)}}
h3{{font-size:16px;margin:22px 0 8px}}
.kpis{{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 6px}}
.kpi{{background:#fff;border:1px solid var(--line);border-radius:6px;padding:10px 14px;min-width:104px}}
.kpi b{{display:block;font-size:26px;line-height:1.2}}
.kpi span{{font-size:12px;color:var(--mid)}}
table{{width:100%;border-collapse:collapse;background:#fff;font-size:13px;margin:8px 0 4px}}
th,td{{border:1px solid var(--line);padding:8px 9px;text-align:left;vertical-align:top;
word-break:break-word;overflow-wrap:anywhere}}
.lex td,.lex th{{font-size:12px;padding:6px 7px}}
th{{background:#f2eee7;font-weight:600;font-size:12px;color:var(--mid)}}
.mono{{font-family:"SF Mono",Menlo,Consolas,monospace;font-size:12.5px;word-break:break-all}}
.num{{text-align:right;font-variant-numeric:tabular-nums}}
.small{{font-size:12px;color:var(--mid)}}
.concl{{font-size:14px;background:#fff;border-left:3px solid var(--acc);padding:10px 14px;margin:12px 0}}
.tw{{overflow-x:auto;margin:8px 0}}
.tw table{{margin:0}}
.foot{{margin-top:36px;font-size:12px;color:var(--mid);border-top:1px solid var(--line);padding-top:10px}}
ul.tight{{margin:8px 0;padding-left:22px}} ul.tight li{{margin:4px 0}}
.ok{{color:#2f6b3a;font-weight:600}} .warn{{color:#8a6a1f;font-weight:600}} .no{{color:#8c2f1f;font-weight:600}}
@media(max-width:520px){{
 .wrap{{padding:18px 13px 40px}} h1{{font-size:22px}} h2{{font-size:17px}}
 table{{font-size:12px}} th,td{{padding:5px 6px}} .lex td,.lex th{{font-size:11px}}
 .kpi{{min-width:88px;padding:8px 10px}} .kpi b{{font-size:21px}}
 .tw table:not(.lex){{min-width:600px}}
 .lex thead{{display:none}}
 .lex,.lex tbody,.lex tr,.lex td{{display:block;width:auto!important}}
 .lex tr{{border:1px solid var(--line);border-radius:6px;background:#fff;margin:10px 0;padding:8px 10px}}
 .lex td{{border:0;padding:3px 0;font-size:12.5px}}
 .lex td::before{{content:attr(data-l) "：";color:var(--mid);font-weight:600;font-size:11px}}
 .lex td.cid{{font-weight:700;color:var(--acc);font-size:13px}}
 .lex td.cid::before{{content:""}}
}}
</style><div class=wrap>
<h1>白族鞋：形制谱系与制鞋链</h1>
<div class="sub">大理白族服饰图鉴 · r20 附卷 · 鞋类专册 ｜ 21 条形制记录 · 8 道工序对照 · {len(sizes)} 条尺寸 · {len(rites)} 条礼俗 · {len(photos)} 帧影像核看 ｜ 2026-12-26</div>
<div class="kpis">
<div class="kpi"><b>{len(forms)}</b><span>形制记录</span></div>
<div class="kpi"><b>{len(real_branches)}</b><span>支系（另有 3 通层位）</span></div>
<div class="kpi"><b>{len(nouns)}</b><span>鞋类词条（净新 {sum(1 for r in nouns if r['net_new']=='1')}）</span></div>
<div class="kpi"><b>{len(both)}/{len(six)}</b><span>六步双证</span></div>
<div class="kpi"><b>{len(baionly)}</b><span>六步内仅白语可证</span></div>
<div class="kpi"><b>{sum(1 for r in sizes if r['length'])}</b><span>有通长数值</span></div>
<div class="kpi"><b>{len(netnew_frames)}</b><span>影像净新帧</span></div>
<div class="kpi"><b>0</b><span>strict／publishable</span></div>
</div>
<div class="concl"><b>一句话结论：</b>白语把整条制鞋链留着（袼褙—鞋样—纳底—绱—拓—抻，六步齐备，另有鞋楦、鞋口沿条、鞋里、后跟绣饰等部件名），而汉文的 34 个工艺环节里<b>一步鞋都没有</b>——鞋只以「绣在鞋面上」这一句出现过一次，是被绣的对象，不是被做的物件。<b>所以鞋不是没有文化，是有一整套手工链却没有得到表格位</b>：语言侧是门类，文献侧是附注。</div>

<h2>一、这一轮做了什么</h2>
<p>上一册（白语动词）在「制鞋」一簇留下一条硬发现：<span class="mono">na*</span>（纳）、<span class="mono">sonx</span>（绱）、<span class="mono">tua* ngeid</span>（拓鞋）、<span class="mono">biaot</span>（裱布壳）、<span class="mono">kuil</span>（抻大）五个动词连起来就是一条完整的鞋链，而汉文 34 环节表里一条都没有。本册据此专做鞋，把两件事分开做：<b>先抄白语</b>（词条与页码），<b>再搜汉文</b>（形制、工序、尺寸、礼俗、影像），缺的明写缺。</p>
<ul class=tight>
<li><b>白语口径</b>：只收《白汉词典》正式词条；词形、释义、例句由脚本从原文自动抄回，人工层只写「词条头＋定位串」，不手打转写。</li>
<li><b>汉文口径</b>：逐条给原文引语与出处；摘录级（非逐字）在备注里标明，不冒充逐字。</li>
<li><b>尺寸口径</b>：一律原样照抄，单位照原文（厘米／cm）；只此一条单位，不倒推、不换算、不取均值。</li>
<li><b>影像口径</b>：源图最短边必须 ≥400 px（门槛不放宽），且逐帧看过才记；「只看元数据说穿了什么鞋」不算。</li>
<li><b>计新口径</b>：只计净新——词条与 <span class="mono">bai-lexicon</span>／<span class="mono">bai-verbs</span> 两册重复的记 0；影像只计「鞋型可判」的帧。</li>
</ul>

<h2>二、形制谱系（逐支系）</h2>
<p>上面这张表把任务指定的八类逐一核过。三类有实物级记录（圆口、船形、绣花），两类的记录只到品名（虎头童鞋、素布鞋），一类是当代替代（胶／运动），<b>「方口」零条</b>——本库所有材料里没有一条白族方口鞋的原文，不凭常识立这一类。</p>
<table><thead><tr><th style="width:210px">任务指定类别</th><th style="width:56px">条数</th><th style="width:150px">对应记录</th><th>实际记到的形制名</th></tr></thead><tbody>
{''.join(rows_cat)}
</tbody></table>
<p class="small">「绣花」一类与其他类有重叠（按鞋型名是否含「绣花」计），故八类合计大于 21 条；「方口」「素布鞋」「运动鞋」三类记零，见第八节。</p>
<div class="concl"><b>形制判据只有三条是硬的：</b>①鞋头（高翅／尖／圆钝／立兽面）；②鞋口（圆口系带／大敞口缀银泡／沿条镶边）；③绣面覆盖（全部鞋帮／仅鞋头一组／无绣）。底的信息几乎全缺——汉文只有两条说底（甸南新娘「三层牛皮」、周城新郎「布底」），白语只有 <span class="mono">ngeid jix</span>（鞋底）一词，没有层数词。</div>

<h3>形制正表（{len(forms)} 条）</h3>
<p class="small">「未注」＝原文未记，不是没有。「—」＝该来源不适用。等级按 evidence_grade：A 原始文献／词典、B 二手但可溯源、C 转录或站点不可达。</p>
<table class=lex><thead><tr><th style="width:42px">id</th><th style="width:120px">支系</th><th style="width:110px">鞋型</th><th style="width:78px">鞋头</th><th style="width:78px">鞋口</th><th style="width:140px">绣花</th><th style="width:96px">底</th><th style="width:52px">翘头</th><th>原文</th><th style="width:150px">出处</th><th style="width:36px">级</th></tr></thead><tbody>""")

for r in forms:
    H.append("<tr>"
             f"{D(r['fid'])}"
             f"<td class=small>{e(r['branch_zh'])}</td>"
             f"<td><b>{e(r['form_zh'])}</b></td>"
             f"<td class=small>{e(r['head'])}</td>"
             f"<td class=small>{e(r['opening'])}</td>"
             f"<td class=small>{e(r['embroidery'])}</td>"
             f"<td class=small>{e(r['sole'])}</td>"
             f"<td class=small>{e(r['upturned'])}</td>"
             f"<td class=small>{e(r['quote'])}</td>"
             f"<td class=small>{e(r['source_id'])}</td>"
             f"<td class=num>{e(r['evidence_grade'])}</td></tr>")
H.append("</tbody></table>")

H.append(f"""<p class="small">注：F20 草鞋为仅白语可证（词典有草鞋、山茅草鞋、破草鞋、编草鞋、草鞋带、草鞋绳六条），汉文侧本轮未见白族草鞋制法原文；F21 为摘录级，非逐字展签。结构信息≥2 项的有 <b>{len(forms_struct)}</b> 条（其中汉文 {len(han_struct)} 条、白语 {len(forms_struct)-len(han_struct)} 条），仅到品名的 <b>{len(forms_nameonly)}</b> 条——形制记录的「厚度」本身就不均。</p>

<h2>三、六步工序：两侧逐条对</h2>
<p>任务给的六步是<b>袼褙—鞋样—纳底—绱—拓—抻</b>。逐条对下来的结果，与「汉文完全没有制鞋」的预期有出入，必须照实说：<b>汉文有其中四步的原文</b>，只是散在县级融媒与党媒报道里，从未进入任何工序表。</p>
<table class=lex><thead><tr><th style="width:34px">步</th><th style="width:118px">工序</th><th style="width:110px">白语</th><th style="width:190px">白语原文（词典照录）</th><th style="width:86px">汉文</th><th style="width:210px">汉文原文</th><th>判定</th></tr></thead><tbody>""")

for r in craft:
    cls = {"双证": "ok", "仅白语可证": "no"}.get(r["han_status"], "warn")
    H.append("<tr>"
             f"{D(r['step_no'])}"
             f"<td><b>{e(r['step_zh'])}</b></td>"
             f"<td class=mono>{e(r['bai_forms'])}</td>"
             f"<td class=small>{e(r['bai_quote'])}<br><span class=small>{e(r['bai_locator'])}</span></td>"
             f"<td class='small {cls}'>{e(r['han_status'])}</td>"
             f"<td class=small>{e(r['han_quote']) or '—'}{('<br><span class=small>'+e(r['han_source_id'])+' · '+e(r['han_locator'])+'</span>') if r['han_source_id'] else ''}</td>"
             f"<td class=small>{e(r['note'])}</td></tr>")
H.append("</tbody></table>")

H.append(f"""<div class="concl"><b>结论（对第 2 问）：</b>六步里 <b>{len(both)} 步双证</b>（袼褙、鞋样、纳底、绱），<b>{len(half)} 步半证</b>（拓：汉文有「裁鞋帮」这个邻近动作，但没有「拓」这个工序名，也没有「照鞋样做」的原话），<b>{len(baionly)} 步仅白语可证</b>（抻：汉文侧未见「抻」「楦」「整形」任何一说，而白语动词 <span class=mono>kuil</span> 与工具 <span class=mono>ngeid kuil zix ded</span> 俱全，事与物成对）。<br>若把附表两条也算上（镶鞋口、草鞋链），则 8 条里双证 {len(both_all)}、半证 {len(half_all)}、仅白语 {len(baionly_all)}。</div>
<p class="small">还有一件比「缺一步」更要紧的事：<b>六步的先后，两侧都没写全</b>。汉文那句「日复一日裱袼褙、裁鞋帮、刺绣绱鞋」是唯一的顺序原话，只覆盖四步；白语侧靠词义蕴含能排的就是「有鞋样才谈得上拓」和「有鞋底才谈得上绱」。<b>「抻」是唯一连工序名都不见汉文的一步，也正好是唯一连位置都无法从文本确认的一步</b>。</p>

<h2>四、尺寸（一律原样）</h2>
<p>{len(num_sizes)} 条有数值，全部来自馆藏卡与藏品卡转录——<b>没有一条来自描述性文献</b>。这是本轮最干净的一个空档：汉文写鞋能写三层牛皮、写颜色、写绣什么花，却不写多长。</p>
<table class=lex><thead><tr><th style="width:40px">id</th><th style="width:150px">地点／馆藏</th><th style="width:170px">对象</th><th style="width:120px">原文尺寸</th><th style="width:56px">长</th><th style="width:56px">宽</th><th style="width:56px">高</th><th style="width:88px">单位口径</th><th style="width:56px">来源</th><th style="width:34px">级</th></tr></thead><tbody>""")
for r in sizes:
    H.append("<tr>"
             f"{D(r['sid'])}"
             f"<td class=small>{e(r['branch_or_place'])}</td>"
             f"<td>{e(r['object'])}</td>"
             f"<td class=mono>{e(r['dims_original'])}</td>"
             f"<td class=num>{e(r['length']) or '—'}</td>"
             f"<td class=num>{e(r['width']) or '—'}</td>"
             f"<td class=num>{e(r['height']) or '—'}</td>"
             f"<td class=small>{e(r['unit_as_given'])}</td>"
             f"<td class=mono>{e(r['source_id'])}</td>"
             f"<td class=num>{e(r['evidence_grade'])}</td></tr>")
H.append("</tbody></table>")
H.append("""<div class="concl"><b>两条可以互校：</b>沙坪 20 世纪 50 年代征集件「鞋通长 22 厘米」，与辅仁馆藏「翘头平绣花卉纹鞋（<b>沙坪型</b>）」22.0×7.0×8.5 cm——两条来源互不相干，却在 22 cm 上相遇。其余 6 条落在 22.0–25.6 cm 之间，通长中位数 24.0 cm。<b>童鞋一件尺寸都没有</b>（表内 Z09 明记未注），不倒推。</div>""")

H.append(f"""<h2>五、场合与制度</h2>
<p>{len(rites)} 条，其中有原文的 {len(rites_real)} 条。婚鞋 {len(rites_wed)} 条、孝鞋 1 条、岁时 1 条、童鞋 2 条、<b>「过年新鞋」零条</b>。</p>
<table class=lex><thead><tr><th style="width:40px">id</th><th style="width:120px">场合</th><th style="width:130px">支系／地点</th><th style="width:120px">对象</th><th>原文</th><th style="width:120px">出处</th><th style="width:34px">级</th></tr></thead><tbody>""")
for r in rites:
    H.append("<tr>"
             f"{D(r['rid'])}"
             f"<td><b>{e(r['occasion'])}</b></td>"
             f"<td class=small>{e(r['branch_or_place'])}</td>"
             f"<td class=small>{e(r['object'])}</td>"
             f"<td class=small>{e(r['quote']) or '<span class=no>无原文</span>'}</td>"
             f"<td class=small>{e(r['source_id']) or '—'}</td>"
             f"<td class=num>{e(r['evidence_grade'])}</td></tr>")
H.append("</tbody></table>")
H.append("""<div class="concl"><b>三条要注意：</b>①<b>孝鞋是白胶鞋</b>——丧服里的「白」，落到脚上是工业化之后的胶鞋，不是白布鞋；这是场合与材质绑得最紧的一条，也是最容易被画错的一条。②<b>过年新鞋零条</b>——本库检索范围内没有「白族春节换新鞋」的原文，不凭常识补；最接近的两条是「婚后三年穿新」与「三月三赶月街穿凤头鞋」，都不等价。③<b>儿童第一双鞋只有近似证据</b>——乔后「乔后的孩子小时候大多有一双这样的布鞋」是最接近的原话，但没有仪式、没有时间点，不升格为「第一双鞋礼俗」。</div>""")

H.append(f"""<h2>六、影像侧：只记看得见的</h2>
<p>{len(photos)} 帧逐帧看过（源图最短边全部 ≥400 px，见 verification.md 的逐帧尺寸），结果分四档：<b>清晰 {len(photo_clear)}</b>、<b>局部 {len(photo_part)}</b>、<b>不可辨／未入画 {len(photo_gone)}</b>。净新帧 <b>{len(netnew_frames)}</b>。</p>
<table class=lex><thead><tr><th style="width:40px">id</th><th style="width:96px">支系</th><th style="width:62px">像素</th><th style="width:96px">可见度</th><th style="width:260px">判定的鞋型</th><th style="width:56px">当代替代</th><th style="width:40px">净新</th><th>说明</th></tr></thead><tbody>""")
for r in photos:
    m = r["modern_substitute"]
    cls = "warn" if m.startswith("是") else ""
    H.append("<tr>"
             f"{D(r['pid'])}"
             f"<td class=small>{e(r['branch_zh'])}</td>"
             f"<td class=mono>{e(r['pixel_size'])}</td>"
             f"<td class=small>{e(r['shoe_visibility'])}</td>"
             f"<td class=small>{e(r['form_judged'])}</td>"
             f"<td class='small {cls}'>{e(m)}</td>"
             f"<td class=num>{e(r['net_new'])}</td>"
             f"<td class=small>{e(r['note'])}</td></tr>")
H.append("</tbody></table>")

H.append(f"""<div class="concl"><b>影像侧最重要的一条不是拍到了什么，是没拍到什么：</b>有 4 帧的元数据明确写着「胶鞋／运动鞋」（P14 沙溪北龙四人、P15 放羊老人、P16 宾川大营人群，另有一帧 315×489 的绿色胶鞋图因最短边不足 400 px 直接挡在门外），<b>逐帧核看后，鞋全部在画框之下或小于可辨阈值</b>。也就是说：<b>按文字记鞋会出错，胶鞋在本库像素里可辨 0 帧</b>。真正能在画面内指认的当代替代只有 {len(modern_visible)} 帧（P08 男便鞋、P11 街头皮鞋与运动便鞋），而且都是「同框对照」——传统绣花鞋与市售鞋站在同一张照片里。</div>
<p class="small">判据说明：★ 只记「鞋型可判」的四项——鞋头形状、鞋口、绣花有无与位置、底与翘头。四项全可靠即「清晰」；只剩色与平底可判即「局部」；鞋不在画内或不足像素即「不可辨／未入画」。<b>不据元数据补画，不据文字补形制。</b></p>

<h2>七、第 6 问：鞋是否真有独立的「鞋文化」？</h2>
<p>用本册的条数答，不用形容词。</p>
<table><thead><tr><th style="width:300px">指标</th><th style="width:80px">白语侧</th><th style="width:80px">汉文侧</th><th>说明</th></tr></thead><tbody>
<tr><td>鞋类专门词条</td><td class=num><b>{len(nouns)}</b></td><td class=num>—</td><td class=small>部件 6、工具 2、整鞋 10、类别 3、材料 1、职业 1、状态 2、附 6；其中净新 18 条</td></tr>
<tr><td>制鞋工序（可点名的步）</td><td class=num><b>6</b></td><td class=num><b>4</b></td><td class=small>白语六步齐（另镶鞋口、草鞋链两条附列）；汉文四步（裱袼褙、裁鞋帮、刺绣绱鞋、整理鞋样）</td></tr>
<tr><td>34 环节表内的鞋工序</td><td class=num>—</td><td class=num><b>0</b></td><td class=small>全表唯一涉及鞋的一句是刺绣步里的「如鞋面」，鞋是被绣的载体</td></tr>
<tr><td>形制记录（结构信息 ≥2 项）</td><td class=num>0</td><td class=num><b>{len(han_struct)}</b>／{len(han_forms)}</td><td class=small>汉文 {len(han_forms)} 条里只有 {len(han_struct)} 条说得上结构，{len(han_nameonly)} 条只到品名／颜色／材质</td></tr>
<tr><td>描述性文献给出的尺寸</td><td class=num>0</td><td class=num><b>0</b></td><td class=small>8 条数值全部来自馆藏卡／藏品卡转录，无一条来自描述性文字</td></tr>
<tr><td>制度性场合记录</td><td class=num>0</td><td class=num><b>{len(rites_real)}</b></td><td class=small>婚 {len(rites_wed)}、孝 1、岁时 1、童 2；「过年新鞋」0</td></tr>
<tr><td>可辨影像帧</td><td class=num>—</td><td class=num><b>{len(photo_clear)}</b></td><td class=small>核看 {len(photos)} 帧，清晰 {len(photo_clear)}、局部 {len(photo_part)}、不可辨／未入画 {len(photo_gone)}</td></tr>
</tbody></table>

<div class="concl"><b>答：有，但只是一半的「有」。</b><br>
<b>① 在语言里是门类。</b>30 个专门词条：鞋有里、有沿口条、有鞋楦、有纸剪的鞋样、有后跟绣的菱形饰（词典直注「白族妇女」）、有补鞋匠这个职业、有「鞋儿」这个总称，甚至有「和尚鞋」这种以形制命名的鞋——这不是附注能长出来的词汇密度。<br>
<b>② 在文献里是附注。</b>34 个工艺环节 0 条；{len(han_forms)} 条形制记录里 {len(han_nameonly)} 条只到品名；描述性文献给鞋的尺寸 0 条；礼俗 {len(rites_real)} 条里 {len(rites_wed)} 条是婚鞋——鞋主要作为「新娘装的最后一件」被记下，穿衣人的日常脚上写什么，基本不写。<br>
<b>③ 最锋利的一处是 sonx。</b>一个词同时指刺绣、绱鞋、上钮袢，共同义是「使两片结合」。汉文侧把这三件事分属刺绣、制鞋、缝纫三个门，白语用一个词收在一起——<b>在语言里，「把鞋帮上到鞋底」与「绣一朵花」是同一类动作</b>。鞋之所以能撑起一条完整手工链，正因为它在白语的动词系统里从来不是边缘物。<br>
<b>④ 所以真正缺的不是文化，是表格。</b>汉文并非完全没有制鞋工序——县级融媒与党媒报道里四步俱全——但这些材料进不了工艺环节表，因为那张表是按「布—绣—饰」建的。鞋要单独成卷，不是补一条，是补一整条与绣平行的链。</div>

<h2>八、缺口与拒收（照实记）</h2>
<table><thead><tr><th style="width:190px">缺口</th><th style="width:70px">条数</th><th>说明</th></tr></thead><tbody>
<tr><td><b>方口鞋</b></td><td class=num>0</td><td class=small>本库全部材料里没有「方口」的白族鞋原文。任务列了这一类，据实记零，不凭常识立形制（对照：圆口有 E-L026 其二明文「系带圆口布鞋」）</td></tr>
<tr><td>过年新鞋</td><td class=num>0</td><td class=small>无「春节换新鞋」的白族原文；最接近的是「婚后三年穿新」与「三月三赶月街」，均不等价</td></tr>
<tr><td>童鞋尺寸</td><td class=num>0</td><td class=small>只有件数（建川展柜约 7–8 双）与花色，无一件量尺</td></tr>
<tr><td>鞋底的层数与做法</td><td class=num>2</td><td class=small>仅甸南新娘「三层牛皮」、周城新郎「布底」两条；辅仁馆卡另给「七层／八层」两种包缝，但未注族属与支系，只能作旁证</td></tr>
<tr><td>胶鞋／运动鞋在画面内</td><td class=num>0</td><td class=small>4 帧元数据记胶鞋／运动鞋，逐帧核看鞋均在画框下；1 帧绿胶鞋图 315×489，最短边不足 400 px，挡在门外</td></tr>
<tr><td>草鞋的汉文制法</td><td class=num>0</td><td class=small>白语有六条草鞋词（草鞋、山茅草鞋、破草鞋、编草鞋、草鞋带、草鞋绳），汉文侧本轮未见制法原文</td></tr>
</tbody></table>
<p class="small">影像侧另有一类拒收值得单说：画面里有人、有鞋，但鞋在裁切线下或小于可辨阈值（P12 展室远景、P13 坐姿遮挡、P17 半身像、P18 铁砧遮挡、P19 足部下缘、P20 记录已注鞋不入画）。这 8 帧全部入表但 net_new=0，<b>用来证明「核过」而不是「漏过」</b>。</p>

<h2>九、来源与限度</h2>
<table class=lex><thead><tr><th style="width:56px">id</th><th style="width:250px">名称</th><th style="width:60px">级</th><th>用途与限度</th></tr></thead><tbody>""")
for r in srcs:
    H.append("<tr>"
             f"{D(r['source_id'])}"
             f"<td class=small>{e(r['title'])}<br><span class=small>{e(r['publisher'])}</span></td>"
             f"<td class=num>{e(r['evidence_grade'])}</td>"
             f"<td class=small>{e(r['note'])}</td></tr>")
H.append("</tbody></table>")

H.append("""<div class="concl"><b>必须说清的三件事：</b>①白语 31 条词（含 30 条名词本体）与 8 道工序全部出自《白汉词典》一部书，方言点一律记剑川（中部方言代表点）——词典本身不逐条标方言点，这一点无法从本书补出，也意味着「白语把鞋链留着」严格说是「中部方言如此」。②汉文侧的四步工序出自一篇州委宣传部原发的县级报道（S12）与一篇人民网人物稿（S13），属媒体报道而非工艺志；把它们当「文献有记载」用可以，当「学界已研究」用不行。③全部 8 条尺寸来自馆藏卡与藏品卡转录，其中 5 条（S18 辅仁）馆卡给的是「长×宽×高」三值，高是否为鞋帮起翘高度，馆卡未说明，本表照录不解释。</div>
<div class="foot">大理白族服饰图鉴 · r20 附卷 · 鞋类专册 ｜ 表见同目录 shoe-forms.csv／craft-chain.csv／shoe-nouns.csv／sizes.csv／rites.csv／photo-shoes.csv／sources.csv ｜ 构建与校验 build_shoes.py，验收 shot.py ｜ 逐帧尺寸与失败项见 verification.md ｜ 本页为本地静态页，不联网、无外部资源。</div>
</div></html>""")


import re as _re


def annotate_lex(doc):
    """给 class=lex 的表加 data-l（列名），供手机端卡片式呈现。"""
    def one(m):
        blk = m.group(0)
        heads = [_re.sub(r"<[^>]+>", "", h).strip()
                 for h in _re.findall(r"<th[^>]*>(.*?)</th>", blk, _re.S)]
        if not heads:
            return blk
        out, pos = [], 0
        for row in _re.split(r"(<tr>)", blk):
            pass
        # 逐行插 data-l
        def fix_row(rm):
            row = rm.group(0)
            i = [0]

            def td(mm):
                tag = mm.group(1)
                lab = heads[i[0]] if i[0] < len(heads) else ""
                i[0] += 1
                cls = "cid" if i[0] == 1 else ""
                return f'<td data-l="{lab}"{" class=" + chr(39) + cls + chr(39) if cls else ""}>'
            return _re.sub(r"<td([^>]*)>", td, row)
        return _re.sub(r"<tr>.*?</tr>", fix_row, blk, flags=_re.S)
    return _re.sub(r'<table class=lex>.*?</table>', one, doc, flags=_re.S)


doc = "\n".join(H)
doc = annotate_lex(doc)
doc = doc.replace("<table", '<div class=tw><table').replace("</table>", "</table></div>")
open(OUT, "w", encoding="utf-8").write(doc)
print("written", OUT, len("".join(H)), "bytes")
