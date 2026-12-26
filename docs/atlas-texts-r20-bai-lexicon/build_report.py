# -*- coding: utf-8 -*-
"""把四张 CSV 渲染成单文件 report/index.html（无外链、可离线看）。"""
import csv, html, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "report")
os.makedirs(OUT, exist_ok=True)


def read(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


lex = read("lexicon.csv")
var = read("variant-spellings.csv")
parts = read("by-part.csv")
rej = read("rejects.csv")
src = read("sources.csv")

by_part = {}
for r in lex:
    by_part.setdefault(r["部位"], []).append(r)

grade_color = {"A": "#1b5e20", "B": "#8a5a00", "C": "#8a2b00"}


def esc(s):
    return html.escape(s or "")


rows_part = "\n".join(
    f"<tr><td class=nw>{esc(p['部位'])}</td><td class=nw>{esc(p['是否查到白语词'])}</td>"
    f"<td class='num nw'>{esc(p['词条数'])}</td><td class=mono>{esc(p['白语词（列举例）'])}</td>"
    f"<td>{esc(p['结论说明'])}</td></tr>"
    for p in parts)

rows_lex = "\n".join(
    f"<tr><td class=mono>{esc(r['entry_id'])}</td><td class=nw>{esc(r['汉语名'])}</td>"
    f"<td class=mono>{esc(r['白语词（原文写法）'])}</td><td class=nw>{esc(r['记音方式'])}</td>"
    f"<td>{esc(r['释义（原文）'])}</td><td class=nw>{esc(r['出处'])}</td>"
    f"<td class=small>{esc(r['出处定位（页/网址）'])}</td><td>{esc(r['地区'])}</td>"
    f"<td class=num style=\"color:{grade_color.get(r['evidence_grade'], '#000')};font-weight:600\">{esc(r['evidence_grade'])}</td>"
    f"<td class=small>{esc(r['备注'])}</td></tr>"
    for r in lex)

groups = {}
for r in var:
    groups.setdefault(r["group_id"], []).append(r)
var_html = []
for gid, items in groups.items():
    head = items[0]
    body = "\n".join(
        f"<tr><td class=mono>{esc(i['写法'])}</td><td class=nw>{esc(i['记音方式'])}</td>"
        f"<td class=nw>{esc(i['出处'])}</td><td class=small>{esc(i['出处定位'])}</td>"
        f"<td class=nw>{esc(i['地区'])}</td><td class=nw>{esc(i['判定'])}</td>"
        f"<td class=small>{esc(i['依据与说明'])}</td></tr>" for i in items)
    var_html.append(
        f"<div class=g><h4>{esc(gid)} · {esc(head['汉语名'])}<span class=tag>{len(items)} 种写法</span></h4>"
        f"<div class=scroll><table><thead><tr><th>写法（原文）</th><th>记音方式</th><th class=nowrap>出处</th>"
        f"<th>出处定位</th><th>地区</th><th>判定</th><th>依据与说明</th></tr></thead><tbody>{body}</tbody></table></div>"
        f"<p class=concl>{esc(head['组结论'])}</p></div>")

rows_rej = "\n".join(
    f"<tr><td class=mono>{esc(r['reject_id'])}</td><td class=nw>{esc(r['条目'])}</td>"
    f"<td class=nw>{esc(r['来源'])}</td><td class=small>{esc(r['原文'])}</td><td>{esc(r['拒收理由'])}</td></tr>"
    for r in rej)

rows_src = "\n".join(
    f"<tr><td class=mono>{esc(r['source_id'])}</td><td>{esc(r['名称'])}</td>"
    f"<td class=nw>{esc(r['类型'])}</td><td class=nw>{esc(r['层级'])}</td>"
    f"<td class=num>{esc(r['evidence_grade'])}</td><td class=small>{esc(r['说明'])}</td></tr>"
    for r in src)

html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>白语服饰词表 · r20</title>
<style>
:root{{--ink:#1c1a17;--mid:#5a544c;--line:#ddd6cc;--bg:#faf8f4;--acc:#8c2f1f}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.65 "Songti SC","Source Han Serif SC",Georgia,serif}}
.wrap{{max-width:1240px;margin:0 auto;padding:28px 22px 56px}}
h1{{font-size:30px;line-height:1.25;margin:0 0 6px;letter-spacing:.5px}}
.sub{{color:var(--mid);font-size:14px;margin-bottom:22px}}
h2{{font-size:20px;margin:34px 0 10px;padding-bottom:6px;border-bottom:2px solid var(--ink)}}
h3{{font-size:16px;margin:20px 0 8px}}
h4{{font-size:15px;margin:0 0 8px}}
.kpi{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0 8px}}
.kpi div{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:12px 14px}}
.kpi b{{display:block;font-size:26px;line-height:1.2}}
.kpi span{{font-size:12px;color:var(--mid)}}
p{{margin:8px 0}}
.lead{{background:#fff;border-left:3px solid var(--acc);padding:12px 16px;border-radius:0 8px 8px 0}}
table{{width:100%;border-collapse:collapse;background:#fff;font-size:13px}}
table.fixed{{table-layout:fixed;min-width:1174px}}
.scroll>table{{min-width:880px}}
.scroll>table.fixed{{min-width:1174px}}
table.fixed td,table.fixed th{{word-break:break-word}}
.lex td,.lex th{{font-size:12px;padding:6px 7px}}
th.nowrap{{white-space:nowrap}}
th,td{{border-bottom:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}}
th{{background:#f2eee7;font-weight:600;font-size:12px;color:var(--mid)}}
.scroll{{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);border-radius:8px}}
.mono{{font-family:"SF Mono",Menlo,Consolas,monospace;font-size:12.5px}}
.nw{{white-space:nowrap}}
.num{{text-align:right;font-variant-numeric:tabular-nums}}
.small{{font-size:12px;color:var(--mid)}}
.g{{margin:14px 0 22px}}
.tag{{font-size:11px;color:#fff;background:var(--acc);border-radius:10px;padding:1px 8px;margin-left:8px;vertical-align:2px}}
.concl{{font-size:13px;color:var(--mid);margin-top:6px}}
code{{background:#efeae1;padding:1px 4px;border-radius:3px;font-size:12.5px}}
.foot{{margin-top:36px;font-size:12px;color:var(--mid);border-top:1px solid var(--line);padding-top:10px}}
@media (max-width:640px){{
 .wrap{{padding:18px 14px 40px}} h1{{font-size:23px}} h2{{font-size:17px}}
 .kpi{{grid-template-columns:1fr 1fr}}
 table{{font-size:12px}}
}}
</style></head><body><div class="wrap">
<h1>白语服饰词表 · 逐部位收词</h1>
<p class="sub">大理白族服饰图鉴 · v4 缺口补齐第 20 轮 · 词表专项 ｜ 采集日 2026-12-26 ｜ 全部 <code>evidence_grade</code>，不用 strict／publishable（一律 0）</p>

<div class="kpi">
  <div><b>{len(lex)}</b><span>词条（逐条回查原文）</span></div>
  <div><b>{len(parts)}</b><span>部位组（含 1 组附加）</span></div>
  <div><b>{len(groups)} / {len(var)}</b><span>同词异写组 / 写法条目</span></div>
  <div><b>{len(rej)}</b><span>被拒条目</span></div>
</div>

<p class="lead">上一轮在火把节文本里拿到白语“夫旺舞”“立灰锥”，说明白语词在公开文本里查得到。这一轮把它推到服饰部位：
<strong>90 条词条里 85 条直接来自《白汉词典》正式词条</strong>，个别部位（头帕、背被）只有工序名或旁证，就照实写“未见白语词记录”。
最要紧的一条结论写在 <a href="#sec-key">第三节</a>：<em>汉语按“坎肩／领褂／背心”分三件，白语只有一个 <code>bit jial</code></em>——汉名相同不等于同一个物，反过来，汉名不同也不等于不是同一个物。</p>

<h2 id="sec-part">一、逐部位结论</h2>
<div class="scroll"><table><thead><tr><th>部位</th><th class=nowrap>是否查到</th><th class=nowrap>词条数</th><th>白语词（举例）</th><th>结论说明</th></tr></thead>
<tbody>{rows_part}</tbody></table></div>

<h2 id="sec-key">二、三条可以直接用的判断</h2>
<p><strong>1. “头帕”没有对等的物件名词，只有“包头一端缝合的工序”。</strong>
词典有 <code>zua* denp zix ga*</code>（白族妇女包头一端缝合的工序），却没有“头帕”这个物件的词条；成品名只能从量词例句里看到 <code>sei* jil</code>，等级只到 C。
这说明白语对包头的命名落在“怎么弄”上，而不是“是什么”——恰好反证了头帕在剑川是<em>一块布现缠</em>，不是做好的成品帽。</p>
<p><strong>2. “背被”确实没有词。</strong>全词典只有背带 <code>zal dei*</code>（背带、扎带，背小孩用），量词 <code>dond</code> 的例句里出现“一套背带抱被”，但“抱被”本身没有白语词形。
背着孩子的那块布/被，在白语里没有被独立命名——这是本轮最干净的一条“未见”。</p>
<p><strong>3. 白语把“后摆”“衣襟背面布块”“鞋后跟菱形鞋饰”都单独立了词。</strong>
<code>yil ngvx dvnl neid</code>（后摆，白族妇女衣服）、<code>bonx zix kol</code>（衣襟背面的布块，即里侧结构）、<code>ngeid bied</code>（白族妇女鞋后跟上的绣花菱形鞋饰）——
能被单独命名的部件，才是这套衣服里“被看见、被讲究”的部位。这三条可以直接用来决定图鉴的细部分解画到哪一级。</p>

<h2 id="sec-var">三、同词异写对照（{len(groups)} 组 · {len(var)} 种写法）</h2>
<p class="small">同一白语词在不同文献里的不同写法逐条并列，<strong>不合并成一词</strong>。判定分四档：基准形／疑似同词／同词异写／方言对应形。</p>
{''.join(var_html)}

<h2 id="sec-lex">四、词表全表（{len(lex)} 条）</h2>
<div class="scroll"><table class="fixed lex"><colgroup>
<col style="width:50px"><col style="width:140px"><col style="width:140px"><col style="width:74px">
<col style="width:230px"><col style="width:44px"><col style="width:170px"><col style="width:96px">
<col style="width:40px"><col style="width:190px"></colgroup>
<thead><tr><th>ID</th><th>汉语名</th><th>白语词</th><th>记音</th><th>释义（原文）</th><th>出处</th><th>定位</th><th>地区</th><th>等级</th><th>备注</th></tr></thead>
<tbody>{rows_lex}</tbody></table></div>

<h2 id="sec-rej">五、被拒条目（{len(rej)} 条）</h2>
<p class="small">凡疑似自造、疑似非白语、或无法核的，一律留在此表，不进词表。</p>
<div class="scroll"><table><thead><tr><th>ID</th><th>条目</th><th>来源</th><th>原文</th><th>拒收理由</th></tr></thead>
<tbody>{rows_rej}</tbody></table></div>

<h2 id="sec-src">六、来源与等级</h2>
<div class="scroll"><table><thead><tr><th>ID</th><th>名称</th><th>类型</th><th>层级</th><th>等级</th><th>说明</th></tr></thead>
<tbody>{rows_src}</tbody></table></div>

<p class="foot">口径：只用 <code>evidence_grade</code>；<code>strict=0</code>、<code>publishable=0</code>。不推送、不联系机构、不登录、不绕墙。
白文照录原书写法，未做正字法归一；词典的 <code>*</code> 为其修编时的省略调标记。<br>
复算：<code>records.py</code>（人工核过的底账）→ <code>build_lexicon.py</code>（校验并出四表）→ <code>build_report.py</code>（本页）。</p>
</div></body></html>
"""

with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write(html_doc)
print("wrote report/index.html", len(html_doc), "bytes")
