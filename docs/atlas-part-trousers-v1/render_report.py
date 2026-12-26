# -*- coding: utf-8 -*-
"""把四张表渲染成 report/index.html（1280 / 390 双视口验收用）。"""
import csv
import html
import os

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "report")
os.makedirs(OUT, exist_ok=True)

SECTIONS = [
    ("trousers-evidence.csv", "一 · 下装证据集中册", [
        ("te_id", "号"), ("branch_zh", "支系／地点"), ("item", "对象"),
        ("evidence_kind", "类型"), ("shape", "形制"), ("size_text", "尺寸原文"),
        ("size_kind", "尺寸类"), ("wearing", "穿法"), ("source_id", "记录"),
        ("evidence_grade", "级"), ("quote_verbatim", "原文原句"), ("note", "备注"),
    ]),
    ("variants.csv", "二 · 形制变体谱系", [
        ("variant_id", "号"), ("variant_name", "变体"), ("structural_feature", "可观察结构特征"),
        ("branches_present", "见于支系"), ("evidence_n", "条数"), ("source_n", "源数"),
        ("status", "证据状态"), ("note", "备注"),
    ]),
    ("by-branch.csv", "三 · 逐支系一行核", [
        ("branch", "支系 id"), ("branch_zh", "支系"), ("trouser_evidence", "有无证据"),
        ("text_n", "文"), ("photo_n", "照"), ("object_n", "物"), ("size_kind", "尺寸"),
        ("j1_form", "J1 形制"), ("j2_measure", "J2 可量"), ("j3_image", "J3 图像"),
        ("lower_state", "下装定性"), ("note", "备注"),
    ]),
    ("size-ranges.csv", "四 · 尺寸三栏（束口位置与裤长严格分栏）", [
        ("sr_id", "号"), ("branch_zh", "支系"), ("item_part", "量什么"),
        ("lo_cm", "低"), ("hi_cm", "高"), ("unit", "单位"), ("basis_kind", "数值类别"),
        ("source_id", "出处"), ("merge_policy", "合并纪律"), ("note", "备注"),
    ]),
]

COUNTS = {}
for fn, *_ in SECTIONS:
    with open(os.path.join(D, fn), encoding="utf-8-sig") as f:
        COUNTS[fn] = len(list(csv.DictReader(f)))
with open(os.path.join(D, "trousers-evidence.csv"), encoding="utf-8-sig") as _f:
    SOURCES = len({r["source_group"] for r in csv.DictReader(_f)})


def esc(s):
    return html.escape(str(s if s is not None else ""))


CSS = """
:root{--ink:#1b1b1f;--mid:#5b5b66;--line:#dcd8d0;--paper:#faf8f4;--accent:#2f5d50;--zero:#a8261a;--soft:#eef1ee;}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);
 font:15px/1.75 -apple-system,"PingFang SC","Songti SC",serif;}
.wrap{max-width:1180px;margin:0 auto;padding:40px 26px 80px;}
h1{font-size:27px;line-height:1.35;margin:0 0 6px;letter-spacing:.02em;}
.sub{color:var(--mid);font-size:13.5px;margin-bottom:22px;}
.rule{height:2px;background:var(--accent);width:64px;margin:0 0 26px;}
.meta{border:1px solid var(--line);background:#fff;padding:16px 18px;margin-bottom:26px;font-size:13.5px;color:#3d3d45;}
.meta b{color:var(--accent);}
.kpi{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 30px;}
.kpi div{background:#fff;border:1px solid var(--line);padding:10px 14px;font-size:13px;color:var(--mid);}
.kpi span{display:block;font-size:22px;color:var(--ink);font-weight:600;line-height:1.2;}
h2{font-size:19px;margin:40px 0 4px;letter-spacing:.02em;}
h2 em{font-style:normal;color:var(--accent);font-size:13px;margin-left:8px;}
.count{color:var(--mid);font-size:12.5px;margin:0 0 12px;}
table{width:100%;border-collapse:collapse;background:#fff;font-size:12.5px;line-height:1.6;}
th,td{border-bottom:1px solid var(--line);padding:7px 8px;text-align:left;vertical-align:top;}
th{background:var(--soft);font-weight:600;font-size:12px;color:#4a4a52;position:sticky;top:0;}
tr:hover td{background:#fdfbf7;}
td.q{min-width:260px;color:#3a3a42;}
.zero{color:var(--zero);font-weight:600;}
.note{background:#fff;border-left:3px solid var(--accent);padding:12px 16px;margin:18px 0;font-size:13.5px;color:#3d3d45;}
footer{margin-top:46px;border-top:1px solid var(--line);padding-top:14px;color:var(--mid);font-size:12px;}
@media (max-width:640px){
 .wrap{padding:24px 14px 56px;}
 body{font-size:14px;}
 h1{font-size:21px;}
 h2{font-size:16.5px;}
 table{display:block;overflow-x:auto;white-space:nowrap;font-size:12px;}
 td.q{min-width:320px;white-space:normal;}
 .kpi div{flex:1 1 46%;}
}
"""


def table(fn, cols):
    with open(os.path.join(D, fn), encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    th = "".join(f"<th>{esc(c[1])}</th>" for c in cols)
    body = []
    for r in rows:
        tds = []
        for key, _ in cols:
            v = r.get(key, "")
            cls = ""
            if key == "quote_verbatim":
                cls = ' class="q"'
            if key in ("text_n", "photo_n", "object_n", "evidence_n", "source_n") and v in ("", "0"):
                cls = ' class="zero"'
            if key in ("lo_cm", "hi_cm") and v == "":
                cls = ' class="zero"'
                v = "—（0）"
            tds.append(f"<td{cls}>{esc(v)}</td>")
        body.append("<tr>" + "".join(tds) + "</tr>")
    return f'<table><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table>'


parts = [f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>下装（裤／裙）专档 v1</title><style>{CSS}</style></head><body><div class="wrap">
<h1>下装（裤／裙）专档 v1</h1>
<p class="sub">大理白族服饰图鉴 · 单部件专档第四册 · 只整理不新采 · 2026-12-26</p>
<div class="rule"></div>
<div class="meta">
<b>净新 = 0 幅。</b>本轮没有新采集、没有新照片，只把全库既有下装条目重新编目、分类、对账。
strict／publishable 一律 0，只用 evidence_grade。
<b>束口位置与裤长严格分栏</b>；照片估算与文本值分列（本轮照片估算如实为 0 条）；
裙类单列，不并入裤；「裤料尺数」不倒推裤长。
</div>
<div class="kpi">
<div><span>{COUNTS['trousers-evidence.csv']}</span>证据条</div>
<div><span>{COUNTS['variants.csv']}</span>形制变体</div>
<div><span>{COUNTS['by-branch.csv']}</span>逐支系行</div>
<div><span>{COUNTS['size-ranges.csv']}</span>尺寸行</div>
<div><span>{SOURCES}</span>独立来源组</div>
<div><span class="zero">0</span>净新幅数</div>
</div>
<div class="note"><b>这一册查出来的五件事：</b>
① 下装「同质化 + 零尺寸」同时成立：结构词高度重复，而裤长只有 1 个真数（省博 98 cm，支系未标）、裤脚宽 0、裙长 0；
② 「有裤」≠「有裤形」：凤羽、鹤庆型、洱源型只有组件清单；
③ 甸南「下口 8—10 cm／10 cm」量的是<b>扎带离裤脚多远</b>，不是裤长——本册为此单设「束口位置」栏；
④ 裙只有两处实体（关坪黑裙＝照片有、文字无原句；L1 黑百褶裙＝实物 PD、支系未著录）；
⑤ 16 个支系（L3）在库里是「未注」，其中 15 支连「裤」「裙」二字都没出现过。</div>
"""]

for i, (fn, title, cols) in enumerate(SECTIONS):
    parts.append(f'<h2>{esc(title)}<em>{COUNTS[fn]} 条</em></h2>')
    parts.append(f'<p class="count">{esc(fn)}</p>')
    parts.append(table(fn, cols))

parts.append("""<div class="note">
<b>专题三份（不在本页展开）：</b>
<code>gaps.md</code>——五处缺口逐条写清能算什么／不能算什么（甸南裤长 0、沙坪鞋路 22 cm、
「裤 3 尺＋衣 4 尺＝7 尺」未入库口径、周城孝布 widths、关坪／L1 裙无原句）；
<code>skirt.md</code>——白族有没有裙：8 条逐条原文，节庆／丧礼一格为空（未注）；
<code>readiness.md</code>——下装能不能先定：4 支够到「形制可定」，0 支够到「可出图」。
</div>
<footer>docs/atlas-part-trousers-v1 · 本表由 build_tables.py 生成、render_report.py 渲染 ·
1280／390 双视口验收见 verification.md</footer>
</div></body></html>""")

with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write("".join(parts))
print("report/index.html written; tables:", COUNTS)
