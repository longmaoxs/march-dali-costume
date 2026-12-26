#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 report.html：离线可开、无外链 CSS/JS，1280 与 390 双视口可读。"""
import csv, html, os

HERE = os.path.dirname(os.path.abspath(__file__))


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


W = rows("wenshi.csv")
M = rows("village-museums.csv")
G = rows("genealogy.csv")
E = rows("evidence.csv")
D = rows("image-delta.csv")
S = rows("srcs.csv") if os.path.exists(os.path.join(HERE, "srcs.csv")) else rows("sources.csv")
C = rows("candidates.csv")

e = lambda s: html.escape(str(s or ""))
vol = [r for r in W if r["level"] == "volume"]
items = [r for r in W if r["level"] == "item"]
direct = [r for r in items if r["relevance"] in ("direct", "index")]


def county_block():
    counties = ["剑川县", "洱源县", "鹤庆县", "云龙县", "宾川县", "祥云县", "弥渡县", "大理州（州级）"]
    out = []
    for c in counties:
        vs = [r for r in vol if r["county"] == c]
        its = [r for r in items if r["county"] == c]
        out.append("<tr><th>%s</th><td>%d</td><td>%d</td><td>%s</td></tr>" % (
            e(c), len(vs), len(its),
            e("、".join(r["vol"] for r in vs)) or "—"))
    return "\n".join(out)


def wenshi_rows():
    out = []
    for r in sorted(items, key=lambda x: (x["wit_id"])):
        cls = "rel-direct" if r["relevance"] == "direct" else ""
        out.append(
            "<tr class='%s'><td class='mono'>%s</td><td>%s</td><td>%s %s</td><td><b>%s</b></td><td>%s</td>"
            "<td class='num'>%s</td><td class='num'>%s</td><td>%s</td></tr>" % (
                cls, e(r["wit_id"]), e(r["county"]), e(r["series"]), e(r["vol"]), e(r["title"]),
                e(r["author"]), e(r["has_plate"]), e(r["pages"]), e(r["summary"])))
    return "\n".join(out)


def museum_rows():
    out = []
    for r in M:
        out.append("<tr><td class='mono'>%s</td><td><b>%s</b><br><span class='dim'>%s</span></td>"
                   "<td>%s<br><span class='dim'>%s</span></td><td>%s</td><td>%s</td>"
                   "<td class='num'>%s</td><td class='num'>%s</td></tr>" % (
                       e(r["vm_id"]), e(r["name"]), e(r["type"]),
                       e("%s %s %s" % (r["county"], r["town"], r["village"])), e(r["address"]),
                       e(r["exhibits"]), e(r["dress_related"]),
                       e(r["photos_in_report"]), e(r["photo_usable"])))
    return "\n".join(out)


def gene_rows():
    out = []
    for r in G:
        out.append("<tr><td class='mono'>%s</td><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td>"
                   "<td>%s</td><td class='num'>%s</td></tr>" % (
                       e(r["gen_id"]), e(r["title"]), e(r["county"]), e(r["edition"]), e(r["holder"]),
                       e(r["dress_relevant"]), e(r["quote_status"])))
    return "\n".join(out)


def evid_cards():
    out = []
    for r in E:
        d = next((x for x in D if x["record_id"] == r["record_id"]), {})
        out.append("""
<figure class="card">
  <img src="evidence/%(rid)s.jpg" alt="%(title)s">
  <figcaption>
    <div class="cap-head"><span class="rid">%(rid)s</span><span class="grade g%(g)s">%(g)s</span>
      <span class="loc">%(loc)s</span></div>
    <div class="cap-title">%(title)s</div>
    <p class="quote">图注原文：%(cap)s</p>
    <dl>
      <dt>构成</dt><dd>%(parts)s</dd>
      <dt>村籍依据</dt><dd>%(vbasis)s</dd>
      <dt>限制</dt><dd>%(limits)s</dd>
      <dt>判旧</dt><dd>dHash 距基线 %(dist)s（最近邻 %(near)s）；sha256 %(sha8)s…</dd>
      <dt>权利</dt><dd>%(rights)s</dd>
    </dl>
  </figcaption>
</figure>""" % dict(rid=e(r["record_id"]), title=e(r["item_title"]), g=e(r["evidence_grade"]),
                    loc=e(r["locality"]).replace("|", " · "), cap=e(r["caption_verbatim"]),
                    parts=e(r["parts"]), vbasis=e(d.get("village_basis_verbatim", "")),
                    limits=e(r["limits"]), rights=e(r["rights"]),
                    dist=e(d.get("dhash_dist_to_baseline")), near=e(d.get("nearest_baseline", "")),
                    sha8=e(r["sha256"])[:12]))
    return "\n".join(out)


def cand_rows():
    return "\n".join(
        "<tr><td class='mono'>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            e(r["cand_id"]), e(r["channel"]), e(r["title"]), e(r["why_unverifiable"]), e(r["decision"]))
        for r in C)


def src_rows():
    return "\n".join(
        "<tr><td class='mono'>%s</td><td>%s</td><td>%s</td><td>%s</td><td class='num'>%s</td></tr>" % (
            e(r["family_id"]), e(r["name"]), e(r["media"]), e(r["published"]), e(r["admitted_count"]))
        for r in S)


HTML = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20W · 文史资料、村史馆、族谱、报刊旧影</title>
<style>
:root{--ink:#1b1a17;--dim:#6b6659;--line:#ddd6c7;--paper:#faf7f0;--accent:#8c2f2f;--tint:#f2ece0}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);
 font:16px/1.75 "Songti SC","Source Han Serif SC",Georgia,"Noto Serif CJK SC",serif;
 -webkit-font-smoothing:antialiased}
.wrap{max-width:1120px;margin:0 auto;padding:64px 40px 96px}
header{border-bottom:3px double var(--ink);padding-bottom:28px;margin-bottom:36px}
.kicker{font:600 12px/1 ui-monospace,Menlo,monospace;letter-spacing:.22em;color:var(--accent);
 text-transform:uppercase}
h1{font-size:40px;line-height:1.25;margin:14px 0 10px;font-weight:700;letter-spacing:-.01em}
.sub{color:var(--dim);font-size:15px;max-width:760px}
h2{font-size:22px;margin:56px 0 6px;padding-top:22px;border-top:1px solid var(--line);letter-spacing:.01em}
h2 .n{font:600 12px/1 ui-monospace,monospace;color:var(--accent);letter-spacing:.18em;
 display:block;margin-bottom:10px}
h3{font-size:16px;margin:30px 0 8px}
p{margin:12px 0}
.lead{font-size:17px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--line);
 border:1px solid var(--line);margin:26px 0 8px}
.grid div{background:#fff;padding:18px 16px}
.grid .k{font:600 11px/1 ui-monospace,monospace;letter-spacing:.12em;color:var(--dim);
 text-transform:uppercase;margin-bottom:8px}
.grid .v{font-size:30px;font-weight:700;line-height:1;letter-spacing:-.02em}
.grid .u{font-size:12px;color:var(--dim);margin-top:6px}
table{width:100%;border-collapse:collapse;font-size:13.5px;margin:16px 0;background:#fff}
html,body{max-width:100%;overflow-x:hidden}
table.w{table-layout:fixed;min-width:940px}
table.w td,table.w th{overflow-wrap:anywhere}

th,td{text-align:left;vertical-align:top;padding:9px 10px;border-bottom:1px solid var(--line)}
thead th{background:var(--tint);font:600 11.5px/1.3 ui-monospace,monospace;letter-spacing:.06em;
 color:#4a463c;border-bottom:1px solid #c9c0ac}
tbody tr:hover{background:#fdfbf6}
.mono{font-family:ui-monospace,Menlo,monospace;font-size:12px;white-space:nowrap;color:var(--dim)}
.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.dim{color:var(--dim);font-size:12.5px}
.rel-direct{background:#fff8f0}
.rel-direct td{background:#fff8f0}
.card{display:grid;grid-template-columns:minmax(300px,1.05fr) 1fr;gap:0;margin:26px 0;
 border:1px solid var(--line);background:#fff}
.card img{width:100%;height:auto;max-height:560px;object-fit:contain;object-position:top;
 display:block;background:#f4f0e6;border-right:1px solid var(--line)}
.card figcaption{padding:20px 22px}
.cap-head{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:8px}
.rid{font:600 12px/1 ui-monospace,monospace;letter-spacing:.1em;color:var(--accent)}
.grade{font:600 11px/1 ui-monospace,monospace;padding:4px 7px;border-radius:2px;color:#fff}
.gA{background:#2f6b46}.gB{background:#4a6b8c}.gC{background:#8a7b52}
.loc{font-size:12px;color:var(--dim)}
.cap-title{font-size:16px;font-weight:700;margin-bottom:8px}
.quote{margin:10px 0 14px;padding:8px 12px;background:var(--tint);border-left:3px solid var(--accent);
 font-size:13px;color:#3b3830}
dl{margin:0;display:grid;grid-template-columns:74px 1fr;gap:6px 12px;font-size:13px}
dt{color:var(--dim);font-size:12px}
dd{margin:0}
.note{border-left:3px solid var(--accent);padding:2px 0 2px 16px;color:#3b3830;margin:20px 0}
.two{display:grid;grid-template-columns:1fr 1fr;gap:34px}
footer{margin-top:72px;padding-top:20px;border-top:1px solid var(--line);
 font-size:12px;color:var(--dim);display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap}
@media (max-width:760px){
 table.w{table-layout:fixed;min-width:940px}
 table.w col{width:auto!important}
 .scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;max-width:100%}
 .wrap{padding:36px 18px 60px}
 h1{font-size:27px}
 h2{font-size:19px;margin-top:40px}
 .grid{grid-template-columns:1fr 1fr}
 .v{font-size:24px}
 .card{grid-template-columns:1fr}
 .card img{border-right:0;border-bottom:1px solid var(--line)}
 .two{grid-template-columns:1fr;gap:0}
 table{font-size:12px}
 th,td{padding:7px 6px}
 .scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
 dl{grid-template-columns:1fr;gap:2px 0}
 dt{margin-top:6px}
}
</style></head><body><div class="wrap">

<header>
  <div class="kicker">R20W · 采集轮次报告 · 2026-12-26</div>
  <h1>换渠道：县级文史资料、村史馆、族谱、报刊旧影</h1>
  <p class="sub">剑川 66 格逐格补的结果是 24 格里只有 5 格能填、19 格无源——乡级公开资料只剩行政区划与“绿美村庄”公示，
  再往下搜也是空。本轮把渠道整体换到线下重于线上的四条线，只计净新，不判形制、不绘图。</p>
</header>

<section>
  <div class="grid">
    <div><div class="k">净新影像</div><div class="v">3</div><div class="u">B×1 · C×2</div></div>
    <div><div class="k">文史条目</div><div class="v">42</div><div class="u">册级 20 · 篇目 22</div></div>
    <div><div class="k">村史馆</div><div class="v">6</div><div class="u">有可用图 1 处</div></div>
    <div><div class="k">族谱</div><div class="v">12</div><div class="u">原文可摘 0 条</div></div>
  </div>
  <p class="dim">strict_delta = publishable_delta = 0，只用 evidence_grade。覆盖 7 县 + 州级；巍山、大理市未获可核书目。
  确认含图版 0 条——不是没有，是公开网络上只有目录、没有图版信息，不下没有根据的判断。</p>
</section>

<h2><span class="n">01</span>这一轮真正学到的东西</h2>

<h3>目录能拿到，页码和图版拿不到</h3>
<p>七个县的《文史资料》在公开书目站有完整目录：篇名、作者、分栏都在，就是没有页码；“是否含图版”只在纸本上。
所以 42 条里 <code>has_plate</code> 全部为 <code>unk</code>，<code>verify_level</code> 一律 <code>cat</code>（目次可核、正文未读）。
把没读过的正文写成“含图版 3 幅”，就是造假。</p>
<p>能说死的只有两条：<b>洱源第 3 辑苏仕代《“五服”小考》</b>——五服即斩衰、齐衰、大功、小功、缌麻五等丧服，
本轮全部书目里唯一直接落在孝服制度上的篇目；<b>剑川第 5 辑李裕生《解放前的剑川“赶街婆”》</b>——市集女性的装束与营生。
其余 40 条是邻接篇目：本主、乡规碑、民间艺人、火葬墓群、集市、民族识别。它们值得读，但都不能当形制依据。</p>

<h3>村史馆有实物，报道几乎不给实物图</h3>
<p>六处馆里只有洱源凤羽源胜村杨昆河的乡村博物馆配了一张能用的图——而且那张不是展柜，是院坝里的“田家乐”展演。
剑川县民族博物馆 2025 年改造后整馆主题就是“剑川民族服饰”，是全州已知唯一的服饰常设展；
可县政府那篇通稿的 10 张配图全是馆舍、石钟山石窟、书画库房、黑陶、布扎。<b>一座服饰馆，一张服饰图都没有。</b></p>
<p>甸南那条线更干脆：天马村的村级馆是天艺园木雕博物馆，龙门村是革命陈列馆，都不是服饰馆。
这六条记进表的用处是<b>排除</b>，不是凑数——下一轮不必再去查这两处。</p>

<h3>族谱这条路，线上是断的</h3>
<p>谱目一大把：《喜洲赵氏族谱》《阁洞塍段氏族谱》《剑川段氏族谱》《鹤庆高氏族谱》《史城董氏族谱》
《云龙董氏家乘》《鹤庆张氏家谱》《太和段氏族谱》，八种都在《白族档案史料研究》的谱牒清单里列着，谱名可核。
但一种都没有全文在线。能摘到的只有二手转述：《喜洲志》“族内婚丧嫁娶，悉依古礼祖制”，
以及《武陵谷姓白族志》把“服饰”单列成篇这一体例事实（湖南桑植白族，不能当大理证据）。
<b>嫁衣、孝服、寿衣的谱内条文，一条都没拿到。</b>要拿只能到馆。</p>

<h3>报刊旧影有真货，但图注与图对不上</h3>
<p>春城文艺《1985 年前的大理影像记忆》有 124 张林坚拍的 1980 年代大理照片，海东迎亲、本主节、三月街、
“还是传统民族服饰”的白族大妈——题材正对。可是页面是编号图库（<code>alt=1…124</code>），图注是独立段落，
<b>没有和任何一张图绑定</b>，硬配就是编。整族转 <code>candidates.csv</code>，标 <code>exclude</code>。</p>
<p>风花雪月网李志华那批三月街老照片相反：图注紧跟图，成对能取 14 组。但其中 5 组 sha256 与仓里
<code>r13-dali-ba/originals/8a4e734295/</code> 完全一致——r13 那批图就是从这里来的，判旧。剩下 8 组是骡马、拖拉机、
货棚、舞龙，没有服饰细节。只 1985 年那张“两名外国人在赶三月街”里有个白布包头可辨，收作 C。</p>

<h2><span class="n">02</span>净新 3 幅</h2>
__CARDS__

<h2><span class="n">03</span>文史资料：42 条，逐县分布</h2>
<div class="scroll"><table class="w"><colgroup><col style='width:150px'><col style='width:86px'><col style='width:86px'><col style='width:640px'></colgroup>
<thead><tr><th>县</th><th class="num">册级</th><th class="num">篇目级</th><th>在册卷次</th></tr></thead>
<tbody>__COUNTY__</tbody></table></div>
<p class="dim">册级行只记“有这本书、多少页、谁出的”，用于判断哪一辑值得去馆里调；
篇目级行记篇名、作者、分栏、相关性判断与摘要（摘要写明“正文未读”）。页码缺、图版缺，两栏都如实标 <code>unk</code>／“目录未标页”。</p>

<div class="scroll"><table class="w"><colgroup><col style='width:72px'><col style='width:94px'><col style='width:102px'><col style='width:196px'><col style='width:80px'><col style='width:48px'><col style='width:74px'><col style='width:272px'></colgroup>
<thead><tr><th>编号</th><th>县</th><th>辑／题</th><th>篇名</th><th>作者</th>
<th class="num">图版</th><th class="num">页</th><th>为什么记它</th></tr></thead>
<tbody>__WENSHI__</tbody></table></div>
<p class="dim">浅底色两行是本轮真正的靶心（丧服五等、赶街婆）；其余为邻接篇目，读得到正文才可能转正。</p>

<h2><span class="n">04</span>村史馆与乡贤馆：6 处</h2>
<div class="scroll"><table class="w"><colgroup><col style='width:72px'><col style='width:186px'><col style='width:148px'><col style='width:244px'><col style='width:156px'><col style='width:44px'><col style='width:44px'></colgroup>
<thead><tr><th>编号</th><th>馆</th><th>所在</th><th>展陈</th><th>是否涉服饰</th>
<th class="num">报道图</th><th class="num">可用</th></tr></thead>
<tbody>__MUSEUM__</tbody></table></div>

<h2><span class="n">05</span>族谱：12 条谱目，原文 0 条</h2>
<div class="scroll"><table class="w"><colgroup><col style='width:72px'><col style='width:168px'><col style='width:96px'><col style='width:110px'><col style='width:118px'><col style='width:206px'><col style='width:136px'></colgroup>
<thead><tr><th>编号</th><th>谱名</th><th>县</th><th>版本</th><th>藏地</th><th>涉服饰内容</th>
<th class="num">摘录状态</th></tr></thead>
<tbody>__GENE__</tbody></table></div>
<p class="note">《云龙董氏家乘》与《剑川段氏族谱》是本轮最该先去看的两种：家乘体例多附冠婚丧祭仪注，
剑川段氏与本轮剑川线直接咬合。二者谱名均可核，内容一行未读——这就是缺口。</p>

<h2><span class="n">06</span>不入主表的 6 条</h2>
<div class="scroll"><table class="w"><colgroup><col style='width:66px'><col style='width:108px'><col style='width:206px'><col style='width:372px'><col style='width:66px'></colgroup>
<thead><tr><th>编号</th><th>渠道</th><th>对象</th><th>为什么不能核</th><th>处置</th></tr></thead>
<tbody>__CAND__</tbody></table></div>

<h2><span class="n">07</span>来源清单</h2>
<div class="scroll"><table>
<thead><tr><th>族</th><th>来源</th><th>类型</th><th>发布</th><th class="num">入账</th></tr></thead>
<tbody>__SRC__</tbody></table></div>

<h2><span class="n">08</span>口径与下一步</h2>
<div class="two">
<div>
<h3>本轮口径</h3>
<p>只计净新：全仓 399 张图建 sha256 + dHash64 基线，sha256 同或 dHash 距离 ≤4 判旧。
strict 与 publishable 一律 0——无著作权人授权、无肖像许可，只作内部研究比对。
不推送、不联系机构、不登录、不绕墙；lscangku 直连 403 即停，改 web_fetch 取公开页。
族属、性别、婚况、年龄只在原文写时记录：三幅的婚况与年龄均“未述”。
村籍只有图注或正文点到村才入村，R20W-002 只到“三月街街场”，落大理市。</p>
</div>
<div>
<h3>下一轮该做什么</h3>
<p><b>别再在网上搜村级图了。</b>本轮把四条线下线的线上余量摸到底：文史资料只有目录、族谱没有全文、
村史馆报道不给展柜。真正的增量在三个动作上——
（1）到馆调《洱源文史资料》第 3 辑看《“五服”小考》全文，这是孝服线唯一硬口子；
（2）剑川县民族博物馆服饰展厅现场拍或申请图录，这是全州唯一服饰常设展；
（3）《剑川文史资料选编》第 5 辑附录的 1—4 辑总目录，一次可解锁四辑篇目。</p>
</div>
</div>

<footer>
  <div>R20W · 42 文史条 / 6 馆 / 12 谱目 / 净新 3 幅 · strict 0 · publishable 0</div>
  <div>atlas-evidence-index · longmaoxs/atlas-evidence-index · 2026-12-26</div>
</footer>
</div></body></html>
"""

HTML = (HTML.replace("__CARDS__", evid_cards())
            .replace("__COUNTY__", county_block())
            .replace("__WENSHI__", wenshi_rows())
            .replace("__MUSEUM__", museum_rows())
            .replace("__GENE__", gene_rows())
            .replace("__CAND__", cand_rows())
            .replace("__SRC__", src_rows()))

with open(os.path.join(HERE, "report.html"), "w", encoding="utf-8") as f:
    f.write(HTML)
print("report.html", len(HTML), "bytes")
