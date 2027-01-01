# -*- coding: utf-8 -*-
"""把三张表渲染成 report/index.html（离线、无外链、无 CDN、无图床）。"""
import csv
import html
import os
import re

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "report")
os.makedirs(OUT, exist_ok=True)

BID = ["yunlong", "diannan", "zhoucheng", "xizhou", "fengyu",
       "dengchuan", "heqing", "lanping", "jinhua"]
BZH = {"yunlong": "云龙", "diannan": "甸南", "zhoucheng": "周城", "xizhou": "喜洲",
       "fengyu": "凤羽", "dengchuan": "邓川右所", "heqing": "鹤庆", "lanping": "兰坪",
       "jinhua": "金华"}
PARTS = [("apron", "围腰"), ("jacket", "上衣"), ("headwrap", "头帕"),
         ("trousers", "下装"), ("shoes", "鞋履")]

VALUE_ZH = {"text": "文", "object": "物", "photo": "照", "text+photo": "文＋照",
            "object+text": "物＋文", "none": "—"}


def load(fn):
    with open(os.path.join(D, fn), encoding="utf-8") as f:
        return list(csv.DictReader(f))


AX = load("part-axis-register.csv")
MX = load("branch-part-matrix.csv")
CF = load("conflicts.csv")

COUNTS = {}
RC = {}
for r in MX:
    for p, _ in PARTS:
        COUNTS[r[p + "_state"]] = COUNTS.get(r[p + "_state"], 0) + 1
    RC[r["register"]] = RC.get(r["register"], 0) + 1


def esc(s):
    return html.escape(str(s if s is not None else ""))


def md(s):
    """把表里的 **粗体** 转成 <strong>，其余照 HTML 转义。"""
    t = html.escape(str(s if s is not None else ""))
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)


cls = {"可定": "s-a", "半可定": "s-b", "只有名无可核形": "s-c", "零证据": "s-d", "缺册": "s-x"}

CSS = """
:root{--ink:#1b1b1f;--mid:#5b5b66;--line:#dcd8d0;--paper:#faf8f4;--accent:#7a3b2e;
--a:#2f6b4f;--b:#8a6a1f;--c:#6b6b7a;--d:#a8261a;--x:#a9a39b;--soft:#f2ede4;}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);
 font:15px/1.75 -apple-system,"PingFang SC","Songti SC",serif;}
.wrap{max-width:1180px;margin:0 auto;padding:40px 26px 80px;}
h1{font-size:26px;line-height:1.35;margin:0 0 6px;}
.sub{color:var(--mid);font-size:13.5px;margin-bottom:22px;}
.rule{height:2px;background:var(--accent);width:64px;margin:0 0 26px;}
.meta{border:1px solid var(--line);background:#fff;padding:14px 18px;margin-bottom:22px;font-size:13.5px;color:#3d3d45;}
.kpi{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:0 0 26px;}
.kpi div{background:#fff;border:1px solid var(--line);padding:12px 14px;}
.kpi b{display:block;font-size:24px;line-height:1.2;color:var(--accent);}
.kpi span{font-size:12.5px;color:var(--mid);}
h2{font-size:19px;margin:34px 0 10px;padding-top:8px;border-top:1px solid var(--line);}
h3{font-size:15px;margin:18px 0 6px;color:var(--accent);}
.note{font-size:13px;color:var(--mid);margin:6px 0 14px;}
table{width:100%;border-collapse:collapse;background:#fff;font-size:13px;}
th,td{border:1px solid var(--line);padding:7px 9px;vertical-align:top;text-align:left;}
th{background:var(--soft);font-weight:600;font-size:12.5px;}
td.st{font-weight:600;}
td.st .ref{font-weight:400;font-size:11px;color:#6d6d78;margin-top:2px;line-height:1.5;}
.s-a{color:var(--a);background:#eef5f0;} .s-b{color:var(--b);background:#fbf5e6;}
.s-c{color:var(--c);background:#f1f1f4;} .s-d{color:var(--d);background:#fbeeed;}
.s-x{color:var(--x);background:#f4f2ee;} .s-x{color:#8d867d;}
.axis{background:#fff;border:1px solid var(--line);padding:14px 16px;margin:0 0 12px;}
.axis .hd{font-weight:600;font-size:14.5px;}
.axis .hd em{font-style:normal;color:var(--mid);font-weight:400;font-size:12.5px;margin-left:8px;}
.axis .def{font-size:13.5px;margin:6px 0 10px;}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 8px;}
.chip{border:1px solid var(--line);background:var(--paper);font-size:12px;padding:2px 7px;}
.chip b{font-weight:600;}
.chip.on{background:#eef5f0;border-color:#bcd6c7;}
.chip.off{color:#a9a39b;}
.kv{font-size:12.5px;color:#3d3d45;margin:2px 0;}
.kv i{font-style:normal;color:var(--mid);}
.cf{background:#fff;border:1px solid var(--line);border-left:4px solid var(--accent);padding:14px 16px;margin:0 0 14px;}
.cf table{font-size:12.5px;}
.cf .two{display:grid;grid-template-columns:1fr 1fr;gap:0;}
.pill{display:inline-block;font-size:11.5px;border:1px solid var(--line);padding:1px 7px;margin-right:6px;background:var(--paper);}
.foot{margin-top:40px;font-size:12px;color:var(--mid);border-top:1px solid var(--line);padding-top:14px;}
@media(max-width:760px){
 .wrap{padding:26px 14px 60px;}
 .kpi{grid-template-columns:1fr 1fr;}
 table{display:block;overflow-x:auto;-webkit-overflow-scrolling:touch;}
 .cf .two{display:block;}
 h1{font-size:21px;}
}
"""


REF = re.compile("(?:AE|J|EW|TE|SR|PS|VL|R20OS)[-\u2013]?[0-9]+(?:[-\u2013][0-9]+)?")


def refs(text, n=6):
    got = REF.findall(text)
    return " · ".join(got[:n])


def matrix_table():
    head = "".join("<th>%s</th>" % esc(pz) for _, pz in PARTS)
    rows = []
    for r in MX:
        cells = "".join(
            '<td class="st %s"><div>%s</div><div class="ref">%s</div></td>'
            % (cls[r[p + "_state"]], esc(r[p + "_state"]),
               esc(refs(r[p + "_basis"])) or "（见下节 basis）")
            for p, _ in PARTS)
        tag = "" if r["register"] == "九支合册" else " · 扩支"
        rows.append("<tr><th>%s<br><span style='font-weight:400;color:#5b5b66;font-size:11.5px'>%s%s｜%s</span></th>%s</tr>"
                    % (esc(r["branch_zh"]), esc(r["group"]), tag, esc(r["county"]), cells))
    return ('<table><thead><tr><th>支系（口径｜县）</th>%s</tr></thead><tbody>%s</tbody></table>'
            % (head, "".join(rows)))


def matrix_basis():
    out = []
    for r in MX:
        for p, pz in PARTS:
            out.append('<div class="kv"><b>%s · %s</b> <span class="pill %s">%s</span>%s</div>'
                       % (esc(r["branch_zh"]), esc(pz), cls[r[p + "_state"]],
                          esc(r[p + "_state"]), md(r[p + "_basis"])))
    return "".join(out)


def axis_cards():
    out = []
    for a in AX:
        chips = []
        for b in BID:
            v = a["v_" + b]
            chips.append('<span class="chip %s"><b>%s</b> %s</span>'
                         % ("on" if v != "none" else "off", esc(BZH[b]), esc(VALUE_ZH[v])))
        out.append(
            '<div class="axis"><div class="hd">%s · %s <em>%s</em> <span class="pill">%s</span></div>'
            '<div class="def">%s</div>'
            '<div class="chips">%s</div>'
            '<div class="kv"><i>有值支系（仅九支）</i> %s / 9　<i>量法</i> %s　<i>阻碍</i> %s</div>'
            '<div class="kv"><i>口径</i> %s</div>'
            '<div class="kv"><i>上游叫法</i> %s</div>'
            '<div class="kv"><i>依据行号</i> %s</div>'
            '<div class="kv"><i>说明</i> %s</div></div>'
            % (esc(a["axis_id"]), esc(a["axis_zh"]), esc(a["part_zh"]),
               esc(a.get("axis_type", "")),
               md(a["axis_definition"]), "".join(chips),
               esc(a["n_branch_with_value"]), esc(a["measure_noted"]),
               esc(a["blockers"]), esc(a.get("register_scope", "")),
               esc(a["upstream_axis_terms"]),
               esc(a["evidence_refs"]), md(a["blocker_detail"])))
    return "".join(out)


def conflict_cards():
    out = []
    for c in CF:
        out.append(
            '<div class="cf"><div class="hd"><b>%s</b>　%s　'
            '<span class="pill">%s</span><span class="pill">%s</span></div>'
            '<table><tbody>'
            '<tr><td style="width:92px">A 侧</td><td>%s<br><span style="color:#5b5b66">%s</span><br>%s</td></tr>'
            '<tr><td>B 侧</td><td>%s<br><span style="color:#5b5b66">%s</span><br>%s</td></tr>'
            '<tr><td>是否同件</td><td>%s</td></tr>'
            '<tr><td>归哪册</td><td>%s</td></tr>'
            '<tr><td>矩阵怎么处理</td><td>%s</td></tr>'
            '<tr><td>可复核</td><td>%s</td></tr>'
            '<tr><td>怎么才闭合</td><td>%s</td></tr>'
            '<tr><td>备注</td><td>%s</td></tr>'
            '</tbody></table></div>'
            % (esc(c["conflict_id"]), esc(c["topic"]),
               esc("跨册" if c["cross_volume"] == "yes" else "非跨册"),
               esc(c["parts_involved"]),
               md(c["side_a_claim"]), esc(c["side_a_value"]), esc(c["side_a_source"]),
               md(c["side_b_claim"]), esc(c["side_b_value"]), esc(c["side_b_source"]),
               esc(c["same_object"]), esc(c["volume_owner"]), md(c["matrix_handling"]),
               esc(c["reproducible"]), esc(c["settle_by"]), md(c["note"])))
    return "".join(out)


HTML = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>五册形制进度表 · 部件×支系矩阵</title><style>%(css)s</style></head><body><div class="wrap">
<h1>五册形制进度表 · 部件 × 支系矩阵</h1>
<div class="sub">atlas-form-register-v1（v4.3）｜2026-12-26（2027-01-01 v4.3 补录：上关／双廊头帕 半可定）｜只整理不新采｜净新 0 幅｜strict 0 · publishable 0｜只用 evidence_grade</div>
<div class="rule"></div>
<div class="meta"><b>一句话：</b>九支合册 9 行 ＋ 15 个扩支行 ＝ <b>24 行 × 5 部件 ＝ 120 格</b>，其中 <b>%(c_a)s 格可定</b>；
可定的意思是"这句能引、换个人能复述"，<b>不是 ready（全库 ready 仍为 0）</b>，也<b>不是可画</b>。
v4 把「可定」的过关条件按**轴型**钉死：14 轴 = 4 量目型（须写清量目名与量法，**可用膝位／踝位等相对参照，不要求 cm**）＋10 枚举型（只须可引结构描述）。重算结果：**掉格 0 格**、**回格 3 格**（鞋履 周城／凤羽／金华，撤部件门槛所致，非新证据）；v4.1 两格裁决：**周城围腰维持可定**、**宾川头帕降「只有名无可核形」**（无缠法／层数结构词，照片是 J3 不是 J1）。全表可定 **25**。第六源周城村志稿 15 句已逐句登记（够格 3／部分 3／不够格 9）。**v5** 接入第七源政协文史资料的**甸南同源成套**（`DN-01…DN-10`，10 件同源）：写死**「同源成套＝1 个来源组」**（一套 10 件≠10 条独立证据），甸南五格**一格未变**——围腰／上衣／裤／鞋四格的量目出处换成一手成套并写清量法（平铺直线量／以大腿中部为参照／扎脚带位置），头帕仍零证据（**帽不是帕**）；三种量目陷阱只记 band：肩窝 33cm 口径不明、裤「10cm 处」是位置量、鞋「三层」是层数不是厚度。</div>
<div class="meta"><b>v4.3 补录（2027-01-01，R23-SG-01）：</b>上关／双廊头帕（`dali-shangguan` × 头帕）**只有名 → 半可定**——EW85（新浪博客《双廊古镇》2019-05-21，S037，C 级单源）「双廊女人的衣服……包一块深蓝的扎染头巾」，**原文自限「双廊女人」**；包＋一块＋深蓝＋扎染＋头巾，踩 V02「一块…包」判据；仅 HW-1 缠法单轴（枚举型）、无层数／缠后尺寸。全表 **25／30／17／48**（九支 **16／11／8／10** 不变；扩支 **9／19／9／38**；头帕列 **7／5／5／7**）；可定仍 25、冲突仍 9 条；4 格部件级／0 器物级／0 可印／ready 0 不变。</div>
<div class="kpi">
<div><b>%(c_a)s</b><span>可定（120 格中；九支 16＋扩支 9）</span></div>
<div><b>%(c_b)s</b><span>半可定</span></div>
<div><b>%(c_c)s</b><span>只有名无可核形</span></div>
<div><b>%(c_d)s</b><span>零证据</span></div>
<div><b>14</b><span>轴（5 部件：2/5/2/2/3）</span></div>
<div><b>%(c_r)s</b><span>行（九支 9｜扩支 15）</span></div>
</div>

<h2>一 · 支系 × 部件矩阵（24 行 · 120 格）</h2>
<div class="note">每格只此四态（可定／半可定／只有名无可核形／零证据）。依据见下节逐格 basis，全部可回到五册的行号。支系名下小字：组｜口径｜县；非九支的行标"扩支"。</div>
%(matrix)s

<h2>二 · 逐格依据全文（120 格，可复核）</h2>
<div class="note">表内每格下方小字是行号摘录；本节是同一依据的完整句子。</div>
%(basis)s

<h2>三 · 部件 × 轴登记（14 轴）</h2>
<div class="note">九列是「该九支系在这一轴有没有值」：文＝原文原句，物＝器物著录，照＝可判影像，—＝无。扩支 15 支的轴级依据不并入此表，逐格见上节 basis。</div>
%(axes)s

<h2>四 · 冲突台账（9 条：跨册 3 ＋ 非跨册 6）</h2>
%(conflicts)s

<div class="foot">
本页离线自包含：无外链、无 CDN、无图床、无脚本。<br>
数据来源：part-axis-register.csv（14 行）／branch-part-matrix.csv（24 行 × 120 格）／conflicts.csv（9 条）。<br>
第六源补证：atlas-collection-r20-village-gazetteer 的 SP20-01／02／03／06（周城村志稿 1985，A 级，只挂 basis 后段）。<br>
第七源补证：atlas-collection-r20-wenshi-ziliao 的 DN-03／05／06／09（政协《鹤庆文史资料》第3辑·谢嘉槐·1940 年代中期，甸南片区层，A 级；**同源成套＝1 个来源组**，不当双源）。<br>
复现：python3 build_tables.py all → python3 render_report.py → python3 shoot.py
</div>
</div></body></html>
"""

out = HTML % dict(css=CSS, matrix=matrix_table(), basis=matrix_basis(),
                  axes=axis_cards(), conflicts=conflict_cards(),
                  c_a=COUNTS.get("可定", 0), c_b=COUNTS.get("半可定", 0),
                  c_c=COUNTS.get("只有名无可核形", 0), c_d=COUNTS.get("零证据", 0),
                  c_r=len(MX))
with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write(out)
print("written report/index.html", len(out), "bytes")
