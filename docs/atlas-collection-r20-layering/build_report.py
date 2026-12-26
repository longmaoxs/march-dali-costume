#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 report/index.html（层数专项复核页，1280/390 双视口）。"""
import csv, json, os, collections, html

HERE = os.path.dirname(os.path.abspath(__file__))


def rd(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


layers = rd("layers.csv")
counts = rd("counts.csv")
matrix = rd("layer-matrix.csv")
photos = rd("photo-check.csv")
stats = json.load(open(os.path.join(HERE, "stats.json"), encoding="utf-8"))

pm = collections.Counter(p["match"] for p in photos)
dist = stats["upper_total_dist"]

CSS = """
:root{--ink:#1c1a17;--mut:#6b635a;--line:#d8d0c4;--bg:#faf7f2;--acc:#8c2f2f}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);overflow-x:hidden;
 font:15px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:40px 24px 64px;min-width:0}
h1{font-size:26px;margin:0 0 6px;letter-spacing:.02em}
.sub{color:var(--mut);font-size:13px;margin-bottom:28px}
h2{font-size:18px;margin:36px 0 12px;padding-bottom:6px;border-bottom:1px solid var(--line)}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:18px 0 8px}
.kpi div{background:#fff;border:1px solid var(--line);padding:14px 16px;min-width:0}
.kpi b{display:block;font-size:24px;color:var(--acc)}
.kpi span{font-size:12px;color:var(--mut);overflow-wrap:anywhere}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);background:#fff}
table{width:100%;border-collapse:collapse;background:#fff;table-layout:fixed;font-size:13px;min-width:0}
th,td{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top;
 overflow-wrap:anywhere;word-break:break-word}
th{background:#f2ece2;font-weight:600}
td.n{text-align:right;font-variant-numeric:tabular-nums}
.zero{color:#b9b1a5}
.note{color:var(--mut);font-size:12px;margin-top:8px}
blockquote{margin:10px 0;padding:10px 14px;background:#fff;border-left:3px solid var(--acc);
 font-size:13px;color:#3a352f}
.tag{display:inline-block;padding:1px 7px;border:1px solid var(--line);background:#fff;
 font-size:11px;color:var(--mut);margin-right:4px}
@media(max-width:520px){
 .wrap{padding:22px 14px 48px}
 h1{font-size:20px}
 table{font-size:11.5px}
 th,td{padding:5px 6px}
 .kpi{grid-template-columns:repeat(2,minmax(0,1fr))}
 .scroll{border:0}
 .scroll table{min-width:760px;border:1px solid var(--line)}
}
"""


def tbl(headers, rows, cls=""):
    h = "".join("<th>%s</th>" % c for c in headers)
    body = "".join("<tr>%s</tr>" % "".join(
        '<td class="%s">%s</td>' % ("n" if isinstance(v, (int, float)) else "", v) for v in r) for r in rows)
    return '<div class="scroll"><table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cls, h, body)


def nz(v):
    return '<span class="zero">%s</span>' % v if v in ("0", 0, "") else v


layer_rows = [(r["layer_id"], r["branch_name"], r["wearer"], r["c_inner"], r["c_shirt"], r["c_robe"],
               r["c_vest"], r["c_outer"], r["upper_total"], r["apron_cnt"], r["quote_id"], r["grade"])
              for r in layers]
bname = {r["branch_id"]: r["branch_name"] for r in layers}
count_rows = [(r["count_id"], bname.get(r["branch_id"], r["branch_id"]), r["metric"],
               r["value_num"] or r["value_text"], r["unit"], r["object"], r["quote_id"]) for r in counts]
mrow = [(r["county"], r["branch"], r["n_1layer"], r["n_2layer"], r["n_3layer"], r["n_4layer"],
         r["n_6layer"], r["records"]) for r in matrix]
prow = [(p["check_id"], p["branch"], p["photo_upper_layers"], p["text_layers"], p["match"], p["note"])
        for p in photos]

HTML = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 层数与可数指标复核</title><style>%(css)s</style></head><body><div class="wrap">
<h1>白族服饰层数与可数指标（R20 专项）</h1>
<div class="sub">只记原文写明的件数／层数／道数；只计净新；strict 0 · publishable 0 · 仅 evidence_grade ｜ 2026-12-26</div>

<div class="kpi">
 <div><b>%(lr)d</b><span>层数记录（layers.csv）</span></div>
 <div><b>%(cr)d</b><span>可数指标记录（counts.csv）</span></div>
 <div><b>%(br)d</b><span>涉及支系</span></div>
 <div><b>%(mt)d</b><span>可数指标种类</span></div>
 <div><b>%(zr).1f%%</b><span>矩阵空格占比</span></div>
 <div><b>%(py)d / %(pn)d</b><span>影像一致 / 不一致</span></div>
</div>

<h2>一 上衣总层数分布</h2>
<div class="kpi">%(dist)s</div>
<div class="note">6 层只有一条（甸南省博展签 4 衬衫＋2 比甲）；2 层是最常见的一档，%(p2)d/%(lr)d。</div>

<h2>二 层数记录（layers.csv 摘要）</h2>
%(layer_tbl)s
<div class="note">na＝原文未记该槽位，不是 0；upper_total 为已记槽位之和。</div>

<h2>三 可数指标（counts.csv 摘要）</h2>
%(count_tbl)s

<h2>四 县 × 层数矩阵（layer-matrix.csv）</h2>
%(matrix_tbl)s
<div class="note">单元格是该县／支系落在该层数的记录条数；空单元记 0，空格占比 %(zr).1f%%（%(zeros)d/%(cells)d）。</div>

<h2>五 影像侧核（photo-check.csv）</h2>
%(photo_tbl)s
<div class="note">一致 %(pm_yes)d ／ 不一致 %(pm_no)d ／ 部分 %(pm_part)d ／ unknown %(pm_unk)d。看不清一律写 unknown，不猜。</div>

<h2>六 关键原文（逐字节选，全文见 quotes.md）</h2>
<blockquote>Q03 头戴黑色金绒盘盘帽，身穿四件衬衫，袖口饰多重花边，再加几道精美刺绣的半截袖箍，外套两件比甲，一件黑色缎面、一件红色灯芯绒。—— 云南省博物馆展签（甸南新娘服）</blockquote>
<blockquote>Q01 甸南新娘装服饰的上衣由衬衣、长衣和坎肩三部分组成。—— 期刊《鹤庆甸南与甸北白族服饰的差异》</blockquote>
<blockquote>Q22 俗称“三滴水”，最里的一件穿白色、中间一件穿蓝色、最外一件穿黑色或是藏青色的外衣……外穿一件麂皮或山羊皮的领褂。—— 中国民族文化资源库《白族服饰》</blockquote>
<blockquote>Q41 少幼女童的头巾为单层……青少年女子用红线将双层头巾在头上环扎一周……婚后妇女则戴多层头巾，少则八层，多则十余层。—— 大理市人民政府《大理白族服饰》</blockquote>

<div class="note">边界：不推送、不联系机构、不登录、不绕墙；全部为公开页与库内快照的二次汇读，未新增一张图。strict 0 / publishable 0；仅 evidence_grade。</div>
</div></body></html>"""

dist_html = "".join("<div><b>%s</b><span>%s 层（%d 条）</span></div>" % (k, k, v) for k, v in
                    sorted(dist.items(), key=lambda x: int(x[0])))
p2 = dist.get("2", 0)

out = HTML % dict(
    css=CSS, lr=stats["layer_records"], cr=stats["count_records"], br=stats["branches_layer"],
    mt=stats["metric_types"], zr=stats["matrix_zero_ratio"] * 100, py=pm.get("一致", 0), pn=pm.get("不一致", 0),
    dist=dist_html, p2=p2,
    layer_tbl=tbl(["记录号", "支系", "穿着者", "内褂", "衬衫", "长衣", "比甲/领褂", "外褂/披", "上衣合计", "围腰", "原文", "等级"],
                  layer_rows),
    count_tbl=tbl(["记录号", "支系", "指标", "值", "单位", "对象", "原文"], count_rows),
    matrix_tbl=tbl(["县", "支系", "1 层", "2 层", "3 层", "4 层", "6 层", "记录数"], mrow),
    photo_tbl=tbl(["编号", "支系", "影像层数", "文字层数", "对照", "说明"],
                  [(a, b, c, d, e, f) for a, b, c, d, e, f in prow]),
    zeros=stats["matrix_zeros"], cells=stats["matrix_cells"],
    pm_yes=pm.get("一致", 0), pm_no=pm.get("不一致", 0), pm_part=pm.get("部分", 0), pm_unk=pm.get("unknown", 0),
)

os.makedirs(os.path.join(HERE, "report"), exist_ok=True)
with open(os.path.join(HERE, "report", "index.html"), "w", encoding="utf-8") as f:
    f.write(out)
print("report/index.html", len(out))
