# -*- coding: utf-8 -*-
"""生成 report.html：离线可开、无外链，1280 与 390 双视口可读。"""
import csv, os, html

HERE = os.path.dirname(os.path.abspath(__file__))

def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))

T = rows("texts-read.csv")
NO = rows("not-obtained.csv")
SEC = rows("secondary-echoes.csv")
IP = rows("index-prev4.csv")
V5 = rows("vol5-toc.csv")
EY = rows("ey-3-toc.csv")
PP = rows("page-proof.csv")
SRC = rows("sources.csv")

e = lambda s: html.escape(str(s or ""))

def cards():
    out = []
    for t in T:
        star = "★★" if t["read_status"].startswith("未获正文（仅") else "★"
        out.append(f"""<article class="card">
<div class="cid">{e(t['text_id'])}<span>{e(t['county'])}·{e(t['vol'])}</span></div>
<h3>{e(t['title'])}</h3>
<p class="au">{e(t['author'])}　<span class="sec">{e(t['section'])}</span></p>
<p class="st"><b>{e(t['read_status'])}</b>　原文 {e(t['chars_read'])} 字　抄录 {e(t['quotes_taken'])} 段　
<span class="g">{e(t['evidence_grade'])}</span></p>
<p class="nt">{e(t['note'])}</p></article>""")
    return "\n".join(out)

def trow(t):
    return (f"<tr><td class='mono'>{e(t['text_id'])}</td><td>{e(t['title'])}</td>"
            f"<td>{e(t['author'])}</td><td>{e(t['read_status'])}</td>"
            f"<td class='num'>0</td><td class='num'>{e(t['evidence_grade'])}</td></tr>")

def norow(n):
    return (f"<tr><td class='mono'>{e(n['attempt_id'])}</td><td class='mono'>{e(n['text_id'])}</td>"
            f"<td>{e(n['entry_point'])}</td><td>{e(n['result'])}</td><td>{e(n['block_reason'])}</td></tr>")

def secrow(s):
    return (f"<tr><td class='mono'>{e(s['echo_id'])}</td><td>{e(s['carrier'])}</td>"
            f"<td>{e(s['locator'])}</td><td class='q'>“{e(s['text_as_printed'])}”</td>"
            f"<td>{e(s['why_not_quoted'])}</td></tr>")

def iprow(i):
    return (f"<tr><td class='num'>{e(i['vol'])}</td><td>{e(i['year'])}</td><td>{e(i['status'])}</td>"
            f"<td class='num'>{e(i['items_known'])}</td><td class='num'>{e(i['dress_related_titles_found'])}</td>"
            f"<td>{e(i['dress_related_titles'])}</td></tr>")

def vrow(v):
    fl = e(v["flag"])
    cls = " class='hit'" if v["flag"] else ""
    return (f"<tr{cls}><td class='sec'>{e(v['section'])}</td><td>{e(v['title'])}</td>"
            f"<td>{e(v['author'])}</td><td class='fl'>{fl}</td></tr>")

def eyrow(y):
    cls = " class='hit'" if y["flag"] else ""
    return (f"<tr{cls}><td class='num'>{e(y['no'])}</td><td>{e(y['section'])}</td><td>{e(y['title'])}</td>"
            f"<td>{e(y['author'])}</td><td class='fl'>{e(y['flag'])}</td></tr>")

def srcrow(s):
    return (f"<tr><td class='mono'>{e(s['src_id'])}</td><td>{e(s['name'])}</td><td>{e(s['type'])}</td>"
            f"<td>{e(s['access_level'])}</td><td>{e(s['what_it_gave'])}</td></tr>")

CSS = """
:root{--ink:#1b1d21;--mut:#6b7079;--line:#dfe2e6;--bg:#fff;--soft:#f6f7f8;--acc:#8a5a2b;--hit:#fdf6ec}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:16px/1.75 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
 -webkit-text-size-adjust:100%}
.wrap{max-width:1120px;margin:0 auto;padding:40px 32px 64px}
header{border-bottom:3px solid var(--ink);padding-bottom:22px;margin-bottom:8px}
.kicker{font-size:12px;letter-spacing:.22em;color:var(--mut);text-transform:uppercase}
h1{font-size:34px;line-height:1.25;margin:12px 0 10px;font-weight:800;letter-spacing:-.4px}
.sub{color:var(--mut);font-size:15px;margin:0}
.meta{margin-top:16px;font-size:13px;color:var(--mut)}
.meta b{color:var(--ink)}
.lede{margin:28px 0 8px;padding:20px 22px;background:var(--soft);border-left:4px solid var(--acc);font-size:16px}
.lede p{margin:0 0 10px}.lede p:last-child{margin:0}
h2{font-size:21px;margin:44px 0 4px;font-weight:800;display:flex;align-items:baseline;gap:12px}
h2 .n{font-size:12px;color:var(--acc);font-weight:700;letter-spacing:.12em}
h3{font-size:16px;margin:0 0 6px}
p.note{color:var(--mut);font-size:14px;margin:6px 0 14px}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);border-radius:6px}
table{border-collapse:collapse;width:100%;font-size:14px;background:#fff}
th,td{padding:9px 11px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:var(--soft);font-weight:700;font-size:13px;white-space:nowrap}
tr.hit{background:var(--hit)}
td.num,th.num{text-align:right;white-space:nowrap}
td.mono{font-variant-numeric:tabular-nums;white-space:nowrap;color:var(--mut)}
td.sec{color:var(--mut);font-size:13px;white-space:nowrap}
td.fl{font-size:13px}
td.q{min-width:340px;color:#333;font-size:13.5px}
.cards{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-top:14px}
.card{border:1px solid var(--line);border-radius:8px;padding:16px 18px;background:#fff}
.cid{font-size:12px;color:var(--acc);font-weight:800;letter-spacing:.1em;display:flex;justify-content:space-between}
.cid span{color:var(--mut);font-weight:500;letter-spacing:0}
.card .au{margin:0 0 8px;font-size:13px;color:var(--mut)}
.card .sec{color:#9aa0a8}
.card .st{margin:0 0 8px;font-size:13px}
.card .st b{color:#a13a2a}
.card .g{background:var(--soft);border:1px solid var(--line);border-radius:4px;padding:1px 6px;font-size:12px}
.card .nt{margin:0;font-size:13.5px;color:#3a3d42;line-height:1.7}
.two{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.big{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0 4px}
.b{border:1px solid var(--line);border-radius:8px;padding:14px 16px}
.b .v{font-size:28px;font-weight:800;line-height:1.1;letter-spacing:-.5px}
.b .k{font-size:12px;color:var(--mut);margin-top:4px}
footer{margin-top:56px;padding-top:18px;border-top:1px solid var(--line);font-size:12px;color:var(--mut);
 display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
@media(max-width:860px){
 .wrap{padding:24px 16px 48px}
 h1{font-size:25px}
 .cards,.two,.big{grid-template-columns:1fr}
 .big{grid-template-columns:1fr 1fr}
 .lede{padding:16px;font-size:15px}
 th,td{padding:8px 10px;font-size:13px}
 table{min-width:600px}
 td.q{min-width:300px}
 td.fl{min-width:120px}
}
"""

HTML = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20T · 县级文史资料正文攻坚（剑川第5辑 / 洱源第3辑）</title>
<style>{CSS}</style></head><body><div class="wrap">
<header>
<div class="kicker">atlas-evidence-index · round 20T · texts</div>
<h1>六篇正文，一篇没打开：县级文史资料的文本边界</h1>
<p class="sub">剑川《文史资料选编》第5辑 4 篇 + 附录 1—4 辑总目录 1 份 + 洱源《文史资料》第3辑民俗栏</p>
<div class="meta">采集日 <b>2026-12-26</b>　分支 <b>longmaoxs/atlas-evidence-index</b>　
工作树 <b>atlas-evidence-index</b>　净新影像 <b>0</b>　净新原文段 <b>0</b>　strict / publishable <b>0 / 0</b></div>
</header>

<div class="lede">
<p><b>结论先说：六篇正文，一段没读到。</b>不是没找，是这六篇在公开网络上只有“身份”，没有“字”。
目标六篇里，五篇的篇名、作者、栏目、所在册全部核到了；第六篇（前四辑总目录）的上位书也核到了——
但正文一个字都拿不到。</p>
<p>所以本轮的产出不是引文，而是三张“摸到底”的图：<b>哪六篇打不打开</b>、<b>为什么打不开</b>（14 个入口逐条记）、
以及<b>打不开的时候能拿到什么级别的东西</b>。我坚持了一条线：<b>不用二手转述冒充原文</b>。
唯一拿到的一段转引（宋伯胤日记 1951-07-03 条），单独放一张表，不混进引文表。</p>
</div>

<div class="big">
<div class="b"><div class="v">0 / 6</div><div class="k">读到正文的篇数</div></div>
<div class="b"><div class="v">0</div><div class="k">抄录原文段数</div></div>
<div class="b"><div class="v">14</div><div class="k">试过的入口（含 2 个主动放弃）</div></div>
<div class="b"><div class="v">0</div><div class="k">前四辑摘出的涉服饰篇名</div></div>
</div>

<h2><span class="n">01</span>六篇的判决</h2>
<p class="note">全部落在 <code>evidence_grade = cat</code>：目次可核、正文未读。cat 是本轮新增的最低档，
专为“只能证明这本书里有这篇”的情况设，避免把目次当内容。</p>
<div class="cards">
{cards()}
</div>

<h2><span class="n">02</span>一张总表</h2>
<div class="scroll"><table>
<thead><tr><th>编号</th><th>篇名</th><th>作者</th><th>状态</th><th class="num">抄录段</th><th class="num">档</th></tr></thead>
<tbody>{''.join(trow(t) for t in T)}</tbody></table></div>

<h2><span class="n">03</span>14 个入口，逐条记失败在哪</h2>
<p class="note">这张表的用途是“下一轮别再走一遍”。凡是付费、需登录、前端渲染、WAF 拦截，都写清是哪一种——
因为它们的解法完全不同：付费的等采购，需登录的等账号，前端渲染的换接口，WAF 的换来源。</p>
<div class="scroll"><table>
<thead><tr><th>号</th><th>目标</th><th>入口</th><th>结果</th><th>卡在哪</th></tr></thead>
<tbody>{''.join(norow(n) for n in NO)}</tbody></table></div>

<h2><span class="n">04</span>唯一读到的一页：不是目标篇，但证了渠道</h2>
<p class="note">孔网 3/4/5 合售那条商品，卖家拍了 13 张，只有 1 张是内页——第5辑第 170—171 页，
盛星辉《赵藩联语摘编》。这一页跟服饰无关，但它把三件事说死了：</p>
<div class="scroll"><table>
<thead><tr><th>号</th><th>册</th><th>页</th><th>可读内容</th><th>证了什么</th></tr></thead>
<tbody>{''.join(f"<tr><td class='mono'>{e(p['proof_id'])}</td><td>{e(p['vol'])}</td><td class='mono'>{e(p['pages'])}</td><td>{e(p['what_is_legible'])}</td><td>{e(p['what_it_proves'])}</td></tr>" for p in PP)}</tbody></table></div>

<h2><span class="n">05</span>转引：两段，都标明不是原文</h2>
<div class="scroll"><table>
<thead><tr><th>号</th><th>载体</th><th>位置</th><th>转引文字</th><th>为什么不入引文表</th></tr></thead>
<tbody>{''.join(secrow(s) for s in SEC)}</tbody></table></div>

<h2><span class="n">06</span>前四辑总目录：没打开，改成按辑重建</h2>
<p class="note">原计划靠第5辑书末附录一次解锁四辑篇目。附录与书同锁，任何试读与书影都不覆盖，
所以退一步：按单册重建册级信息。<b>篇名逐条抄录 = 0 条，涉服饰篇名 = 0 条</b>——这不是“前四辑没有服饰篇”，
是“前四辑篇名一条都还没到手”。</p>
<div class="scroll"><table>
<thead><tr><th class="num">辑</th><th>出版</th><th>状态</th><th class="num">已知篇目</th><th class="num">涉服饰</th><th>涉服饰篇名</th></tr></thead>
<tbody>{''.join(iprow(i) for i in IP)}</tbody></table></div>

<h2><span class="n">07</span>能拿到的那一半：两份全目</h2>
<p class="note">正文打不开，但目次是实的。第5辑 49 条、洱源第3辑 42 条，逐条录下，标★的是本轮目标。</p>
<h3 style="margin-top:18px">剑川《文史资料选编》第5辑（1997，251 页）· 49 条</h3>
<div class="scroll"><table>
<thead><tr><th>栏</th><th>篇名</th><th>作者</th><th>标记</th></tr></thead>
<tbody>{''.join(vrow(v) for v in V5)}</tbody></table></div>

<h3 style="margin-top:26px">洱源《文史资料》第3辑（1993-01）· 42 条</h3>
<div class="scroll"><table>
<thead><tr><th class="num">序</th><th>类</th><th>篇名</th><th>作者</th><th>标记</th></tr></thead>
<tbody>{''.join(eyrow(y) for y in EY)}</tbody></table></div>
<p class="note">民俗／礼制／乡规 6 篇，题名直指服饰制度者只有 <b>1 篇</b>：苏仕代《“五服”小考》。
上一轮写“民俗栏 40 余篇”，实为全书 42 篇——已改正。</p>

<h2><span class="n">08</span>来源清单</h2>
<div class="scroll"><table>
<thead><tr><th>号</th><th>来源</th><th>类型</th><th>可读程度</th><th>给了什么</th></tr></thead>
<tbody>{''.join(srcrow(s) for s in SRC)}</tbody></table></div>

<footer>
<div>R20T · 6 篇 / 0 读 / 0 抄 / 14 入口 · 净新 0 · strict 0 · publishable 0</div>
<div>atlas-evidence-index · longmaoxs/atlas-evidence-index · 2026-12-26</div>
</footer>
</div></body></html>
"""

with open(os.path.join(HERE, "report.html"), "w", encoding="utf-8") as f:
    f.write(HTML)
print("report.html", len(HTML), "bytes")
