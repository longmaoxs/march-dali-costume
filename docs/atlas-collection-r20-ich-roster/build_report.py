#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 report/index.html（自包含，无外链资源）。"""

import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "report", "index.html")


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def esc(s):
    return html.escape(s or "")


def table(headers, rows, wide=False, cls=""):
    th = "".join("<th>%s</th>" % esc(h) for h in headers)
    body = []
    for r in rows:
        body.append("<tr>%s</tr>" % "".join("<td>%s</td>" % esc(c) for c in r))
    t = '<table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (
        cls, th, "".join(body))
    if wide:
        return ('<div class="tw"><p class="hint">表较宽：左右滑动查看全部列</p>%s</div>' % t)
    return t


projects = load("projects.csv")
inhers = load("inheritors.csv")
forms = load("form-descriptions.csv")
gran = load("granularity.csv")
county = load("county-matrix.csv")
sources = load("sources.csv")

n_forms_yes = sum(1 for r in forms if r["usable_for_c3"] == "yes")
n_forms_partial = sum(1 for r in forms if r["usable_for_c3"] == "partial")
n_forms_no = sum(1 for r in forms if r["usable_for_c3"] == "no")
n_county_has = sum(1 for r in county if r["official_recognition"].startswith("有"))

PROJ_ROWS = [[r["pid"], r["project_name"], r["level"], r["batch"], r["published_date"],
              r["applicant_region"], r["county_scope"], r["protecting_unit"],
              r["project_code"] or "—", r["evidence_grade"]] for r in projects]

GRAN_ROWS = [[r["pid"], r["project"], r["level"], r["l1_name_only"], r["l2_distribution"],
              r["l3_form"], r["l4_process"], r["l5_lineage"], r["highest_level"],
              r["usable_sentences"]] for r in gran]

INH_ROWS = [[r["iid"], r["name"], r["sex"], r["ethnic"], r["level"], r["batch"],
             r["recognized_year"], r["project"], r["county"], r["village"],
             r["evidence_grade"]] for r in inhers]

CTY_ROWS = [[r["county"], r["prefecture"], r["dress_project"], r["dye_project"],
             r["embroidery_project"], r["silver_project"], r["other_craft"],
             r["project_count"], r["highest_level"], r["official_recognition"],
             r["usable_form_sentences"]] for r in county]

SRC_ROWS = [[r["sid"], r["name"], r["publisher"], r["published_at"] or "—", r["type"]]
            for r in sources]


def form_card(r):
    cls = {"yes": "ok", "partial": "mid", "no": "bad"}[r["usable_for_c3"]]
    tpl = """
    <article class="card @@CLS@@">
      <header><b>@@FID@@</b>　@@PROJECT@@　<span class="tag">@@TAG@@</span>
        <span class="badge">@@USE@@</span></header>
      <blockquote>@@TEXT@@</blockquote>
      <p class="meta">出处：@@SRC@@　·　locator：@@LOC@@　·　判定：@@WHY@@</p>
    </article>"""
    vals = dict(
        CLS=cls, FID=esc(r["fid"]), PROJECT=esc(r["project"]),
        TAG=esc(r["granularity_tag"]),
        USE={"yes": "可供判据③", "partial": "部分可用", "no": "不可用"}[r["usable_for_c3"]],
        TEXT=esc(r["verbatim"]), SRC=esc(r["source_sid"]), LOC=esc(r["locator"]),
        WHY=esc(r["why"]))
    for k, v in vals.items():
        tpl = tpl.replace("@@" + k + "@@", v)
    return tpl


CARDS = "\n".join(form_card(r) for r in forms)

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>白族服饰的非遗名册 · R20 专路</title>
<style>
:root{--ink:#1c1c1e;--mid:#5b5b60;--line:#e3e3e6;--bg:#fbfbfa;--accent:#8c2f39}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:16px/1.75 -apple-system,"PingFang SC","Helvetica Neue",Arial,sans-serif;
 -webkit-font-smoothing:antialiased}
.wrap{max-width:1080px;margin:0 auto;padding:56px 24px 96px}
h1{font-size:clamp(26px,4.4vw,40px);line-height:1.28;margin:0 0 10px;letter-spacing:-.5px}
.sub{color:var(--mid);font-size:15px;margin:0 0 34px}
h2{font-size:clamp(19px,2.4vw,24px);margin:52px 0 8px;padding-top:22px;border-top:1px solid var(--line)}
h3{font-size:17px;margin:30px 0 10px;color:var(--accent)}
p{margin:10px 0}
.lead{font-size:17px}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin:26px 0 8px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.kpi b{display:block;font-size:26px;line-height:1.2;color:var(--accent)}
.kpi span{font-size:13px;color:var(--mid)}
.tw{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:14px 0;border:1px solid var(--line);
 border-radius:12px;background:#fff}
.hint{font-size:12.5px;color:var(--mid);margin:8px 12px 0}
table{border-collapse:collapse;width:100%;font-size:13.5px;min-width:620px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{background:#f4f4f2;font-weight:600;white-space:nowrap;position:sticky;top:0}
tbody tr:nth-child(even){background:#fcfcfb}
.card{background:#fff;border:1px solid var(--line);border-left:4px solid var(--line);
 border-radius:12px;padding:14px 16px;margin:12px 0}
.card.ok{border-left-color:#2f7d4f}
.card.mid{border-left-color:#b8860b}
.card.bad{border-left-color:#a33}
.card header{font-size:13.5px;color:var(--mid);margin-bottom:8px;display:flex;flex-wrap:wrap;gap:6px}
.card header b{color:var(--ink)}
.tag{background:#f0efec;border-radius:999px;padding:1px 8px;font-size:12px}
.badge{background:#eef3ee;color:#2f7d4f;border-radius:999px;padding:1px 8px;font-size:12px}
.card.bad .badge{background:#f7ecec;color:#a33}
.card.mid .badge{background:#faf3e2;color:#8a6400}
blockquote{margin:0;padding:10px 14px;background:#faf9f7;border-radius:8px;
 font-size:14px;line-height:1.85;color:#2a2a2c}
.meta{font-size:12.5px;color:var(--mid);margin:8px 0 0}
.note{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin:16px 0}
ul,ol{padding-left:22px}
li{margin:6px 0}
footer{margin-top:64px;padding-top:18px;border-top:1px solid var(--line);color:var(--mid);font-size:13px}
@media (max-width:560px){
 .wrap{padding:32px 16px 64px}
 table{min-width:560px}
 blockquote{font-size:13.5px}
}
</style>
</head>
<body>
<div class="wrap">
<h1>白族服饰的非遗名册<br><span style="font-size:.62em;color:#5b5b60">四级名录逐县过一遍，看官方到底写了多少形制</span></h1>
<p class="sub">R20 专路｜调研与制表日 2026-12-26｜<code>docs/atlas-collection-r20-ich-roster/</code></p>

<p class="lead">上一轮传承人口述只捞到 26 人，靠的是媒体报道。这一轮换更硬的一条线：<b>官方非遗名录</b>。凡列入名录的项目，申报文本通常附形制描述、分布区域与代表性传承人，且名录本身可核。</p>

<div class="kpi">
  <div><b>@@N_PROJ@@</b><span>立项条目<br>国2 省9 州2 市1 县4</span></div>
  <div><b>@@N_INH@@</b><span>代表性传承人<br>国4 省6 州1 市1 县3 未注1</span></div>
  <div><b>@@N_FORMS@@</b><span>形制描述段<br>可用@@YES@@ 部分@@PART@@ 不可用@@NO@@</span></div>
  <div><b>@@N_COUNTY_HAS@@/@@N_COUNTY@@</b><span>有认定的县/区<br>（含技艺类）</span></div>
</div>

<h2>一、结论先给</h2>
<ol>
<li><b>白族服饰只有省、州、县三级立项，没有国家级。</b>省级「白族服饰」为第四批（2017）新增项目，属地只写「大理州」，保护单位是州非遗中心；2022 年第五批把玉龙县作<b>扩展项目</b>纳入。国家级与服饰沾边的只有白族扎染技艺（2006，大理市）与鹤庆银器锻制技艺（2014，鹤庆县）——都是技艺，不是成衣。</li>
<li><b>「甸南新娘装」不是独立省级项目，而是被合并进「白族服饰」的。</b>大理文旅原文：「2017 年 7 月 22 日，甸南新娘装（合并为白族服饰由大理州非遗中心统一申报）成功入选第四批省级非物质文化遗产名录」。省级条目不落县，就是因为它是一个多县合并申报的壳。</li>
<li><b>名录本身几乎不装形制。</b>18 条立项里 11 条只到「项目名＋属地」（L1 3 条、L2 8 条），7 条到 L3／L4；<b>没有一条在名录文本里给出传承谱系（L5）</b>。</li>
<li><b>能供判据③的县是 4 个：大理市、鹤庆、剑川、玉龙（仅 1 句）。</b>洱源、云龙、巍山、祥云、兰坪只有项目名与分布，供不出合格句。</li>
<li><b>至今无任何官方认定（白族服饰类）的 7 处：</b>漾濞、宾川、弥渡、南涧、永平（大理州内 5 县）＋楚雄（南华雨露）＋昆明五华西翥（沙朗）。</li>
</ol>

<h2>二、立项：四级 @@N_PROJ@@ 条</h2>
<p>两个国家级都落在「技艺」侧：扎染管布、银器管饰，成衣（上衣、围腰、头巾、鞋）始终停在省州县级。</p>
@@T_PROJ@@

<div class="note"><b>两条结构性发现。</b><br>
① 名录的「属地」栏一落县，项目就变小；一写州，项目就变大。省级「白族服饰」写「大理州」，等于把甸南新娘装、洱源妇女服饰、鹤庆甸南刺绣收进一个名字里，代价是<b>县一级的形制差异在省级文本里消失</b>。<br>
② 白族服饰作为整体，在国家级名录体系中尚未立项。</div>

<h2>三、粒度：五档落在哪</h2>
<p>五档＝L1 只给项目名／L2 给了分布区域／L3 给了形制描述／L4 给了工序／L5 给了传承谱系。逐项判定见 <code>granularity.csv</code>。</p>
@@T_GRAN@@

<h2>四、形制：@@N_FORMS@@ 段，可用 @@YES@@ 段</h2>
<p>最细的三段是<b>盘盘帽</b>（面料三选一、两层连体、下层 60 道褶、篾环作衬、双黑辫镶边、帽花偏左、链条 8 厘米、帽口直径 15 厘米）、<b>甸南新娘装</b>（从里到外多达十层；帽子／上衣／围腰／方巾／扎脚带／绣花鞋／首饰六部件；上衣分衬衣、长衣、坎肩三段）、<b>多层头巾</b>（层数即年龄：少幼单层红线兔耳形、青少年双层、婚后八至十余层、老年三五层；最上一层必为蓝底挑白花）。</p>
@@CARDS@@

<div class="note"><b>一个反例留在表里：</b>F19「九河白族服饰有自己的结构和风格，款式、纹样都是祖辈传下来的」——典型的「有话说、无内容」，一个部件都没有，明确标 <code>usable_for_c3=no</code>。这类句子最容易被误当形制证据。</div>

<h2>五、传承人：@@N_INH@@ 人</h2>
<p>级别越高越集中在「技艺」：国家级 4 人全部是扎染与银器，<b>没有一个以「白族服饰」立项</b>；服饰本体最高的传承人级别是省级（杨文焕，鹤庆甸南刺绣）。</p>
@@T_INH@@

<h2>六、县 × 项目矩阵</h2>
<p>16 行＝大理州 12 个县级行政区＋域外 4 处。「11 县市」是口语，实为 1 市 11 县共 12 个。</p>
@@T_CTY@@

<div class="note"><b>读法。</b>「有服饰本体项目」只有 4 处：大理市、鹤庆、洱源、玉龙。云龙（刺绣）、剑川（布扎）、巍山（扎染）、祥云（银器）是技艺与配件。<b>弥渡、南涧、永平、漾濞有兄弟民族的服饰项目，不能充白族</b>；宾川一个服饰类项目都没有。</div>

<h2>七、这一轮改了什么认识</h2>
<ul>
<li><b>名录不能替代形制证据，但能替代「有没有」的判断。</b>之前对某县「有没有官方认定」只能靠印象，现在有 16 行矩阵与 18 条立项可逐条回链。</li>
<li><b>省级「白族服饰」是个合并壳。</b>不弄清甸南新娘装并入统一申报，就会把它当独立省级项目，在县矩阵里重复计数。</li>
<li><b>形制句的真正产地是「政府词条页」，不是「申报文本」。</b>最可用的 6 段全部来自大理市人民政府《大理白族服饰》词条页（飘带／首饰／童帽／头巾／头饰／绣鞋六条）；它好找好引，但属概括性词条，不是某村某支系的实测记录。</li>
<li><b>洱源是唯一的「妇女服饰」命名。</b>县级第五批第 14 项「白族妇女服饰」，属地「全县」——用「妇女」限定，等于官方承认男性服饰已不成项目，可与鹤庆「男装基本汉化」并读。</li>
</ul>

<h2>八、仍是缺口</h2>
<ol>
<li><b>省级「白族服饰」申报文本未公开。</b>第四批只有名单 PDF，没有申报书；若能取得，形制粒度可能整体上移一档。</li>
<li><b>州级 1–5 批原文未见公开全文。</b>本轮州级两条（2005 年第一批）靠市政府词条页与市非遗所供稿互证，缺公报原文；第 2–5 批是否另有服饰类项目无法排除。</li>
<li><b>县级名录只有洱源第五批、鹤庆第八／十批有据</b>，其余 9 县未见公开文本——矩阵里「无」的判定以「公开可检索范围内未见」为限。</li>
<li><b>丽江九河的形制仍是空白</b>：省级扩展落在玉龙，但只有一句「有自己的结构和风格」。</li>
<li><b>勒墨人（阿才妞）与拉玛人（兰坪）两条支系线只有人名</b>，没有形制句，是下一轮最值得补的两处。</li>
</ol>

<h2>九、来源</h2>
<p>共 @@N_SRC@@ 条，全文见 <code>sources.csv</code>。</p>
@@T_SRC@@

<footer>严格计数：strict＝0、publishable＝0；只用 evidence_grade。净新影像 0 幅（本轮不采图）。未推送远端、未联系机构、未登录、未绕墙。</footer>
</div>
</body>
</html>
"""

os.makedirs(os.path.join(HERE, "report"), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    out = HTML
    for k, v in dict(
        n_proj=len(projects), n_inh=len(inhers), n_forms=len(forms),
        yes=n_forms_yes, part=n_forms_partial, no=n_forms_no,
        n_county=len(county), n_county_has=n_county_has, n_src=len(sources),
        t_proj=table(["pid", "项目名", "级别", "批次", "公布", "申报地区/单位", "县域范围",
                      "保护单位", "编号", "级"], PROJ_ROWS, wide=True),
        t_gran=table(["pid", "项目", "级别", "L1名", "L2分布", "L3形制", "L4工序",
                      "L5谱系", "最高档", "可用句"], GRAN_ROWS, wide=True),
        t_inh=table(["iid", "姓名", "性别", "民族", "级别", "批次", "认定年", "所属项目",
                     "县", "村", "级"], INH_ROWS, wide=True),
        t_cty=table(["县/区", "州/市", "服饰", "扎染", "刺绣", "银饰", "其他工艺",
                     "项目数", "最高级", "官方认定", "可用句"], CTY_ROWS, wide=True),
        t_src=table(["sid", "名称", "发布方", "日期", "类型"], SRC_ROWS, wide=True),
        cards=CARDS,
    ).items():
        out = out.replace("@@" + k.upper() + "@@", str(v))
    f.write(out)
print("report/index.html", os.path.getsize(OUT), "bytes")
