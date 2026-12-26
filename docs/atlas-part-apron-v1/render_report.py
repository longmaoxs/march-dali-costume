# -*- coding: utf-8 -*-
"""把五张表渲染成 report/index.html（1280 / 390 双视口验收用）。"""
import csv
import html
import os

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "report")
os.makedirs(OUT, exist_ok=True)

SECTIONS = [
    ("apron-evidence.csv", "一 · 围腰证据集中册", [
        ("ae_id", "号"), ("branch_zh", "支系／地点"), ("item", "对象"),
        ("evidence_kind", "类型"), ("shape", "形制"), ("size_text", "尺寸原文"),
        ("size_kind", "尺寸类"), ("source_id", "记录"), ("evidence_grade", "级"),
        ("quote_verbatim", "原文原句"),
    ]),
    ("variants.csv", "二 · 形制变体谱系", [
        ("variant_id", "号"), ("variant_name", "变体"), ("structural_feature", "可观察结构特征"),
        ("branches_present", "见于支系"), ("evidence_n", "条数"), ("source_n", "源数"),
        ("status", "证据状态"), ("note", "备注"),
    ]),
    ("by-branch.csv", "三 · 逐支系一行核", [
        ("branch", "支系 id"), ("branch_zh", "支系"), ("apron_evidence", "有无证据"),
        ("material_form", "实物／文字／照片"), ("text_n", "文"), ("photo_n", "照"),
        ("object_n", "物"), ("size_kind", "尺寸"), ("j1_form", "J1 形制"),
        ("j2_measure", "J2 可量"), ("j3_image", "J3 图像"),
    ]),
    ("size-ranges.csv", "四 · 尺寸可信区间（三类不合并）", [
        ("sr_id", "号"), ("branch_zh", "支系"), ("item_part", "量什么"),
        ("lo_cm", "低"), ("hi_cm", "高"), ("basis_kind", "数值类别"),
        ("source_id", "出处"), ("merge_policy", "合并纪律"), ("note", "备注"),
    ]),
]

SOURCES = None
COUNTS = {}
for fn, *_ in SECTIONS:
    with open(os.path.join(D, fn), encoding="utf-8-sig") as f:
        COUNTS[fn] = len(list(csv.DictReader(f)))
TOTAL = sum(COUNTS.values())
with open(os.path.join(D, "apron-evidence.csv"), encoding="utf-8-sig") as _f:
    SOURCES = len({r["source_group"] for r in csv.DictReader(_f)})


def esc(s):
    return html.escape(str(s if s is not None else ""))


CSS = """
:root{--ink:#1b1b1f;--mid:#5b5b66;--line:#dcd8d0;--paper:#faf8f4;--accent:#7a3b2e;--zero:#a8261a;--soft:#f2ede4;}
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
.g{display:inline-block;padding:0 5px;border:1px solid var(--line);border-radius:3px;font-size:11px;color:#555;}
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
            if v in ("0", "无", "0 条", "") or (key == "evidence_n" and v == "0"):
                if key in ("text_n", "photo_n", "object_n", "evidence_n", "source_n"):
                    cls = ' class="zero"'
            tds.append(f"<td{cls}>{esc(v)}</td>")
        body.append("<tr>" + "".join(tds) + "</tr>")
    return f'<table><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table>'


parts = [f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>围腰专档 v1</title><style>{CSS}</style></head><body><div class="wrap">
<h1>围腰专档 v1</h1>
<p class="sub">大理白族服饰图鉴 · 单部件专档第一册 · 只整理不新采 · 2026-12-26</p>
<div class="rule"></div>
<div class="meta">
<b>净新 = 0 幅。</b>本轮没有新采集、没有新照片，只把全库既有围腰条目重新编目、分类、对账。
strict／publishable 一律 0，只用 evidence_grade；照片估算与文本值一律分列，不互相校验。
同名异物与鹤庆尺寸矛盾两处，均只摆证据、不给结论。
</div>
<div class="kpi">
<div><span>{COUNTS['apron-evidence.csv']}</span>证据条</div>
<div><span>{len(open(os.path.join(D,'variants.csv'),encoding='utf-8-sig').readlines())-1}</span>形制变体</div>
<div><span>{COUNTS['by-branch.csv']}</span>逐支系行</div>
<div><span>{COUNTS['size-ranges.csv']}</span>尺寸区间</div>
<div><span>{SOURCES}</span>独立来源</div>
<div><span class="zero">0</span>净新幅数</div>
</div>
<div class="note"><b>这一册查出来的四件事：</b>
① 78 条证据里六处（甸北 18、甸南 8、云龙山地 8、L1 7、周城 6、关坪 6）占了 53 条，13 个支系 0 条；
② 甸北"12 张照片"只来自 3 个源，照片的"多"是假的多；
③ 同一作者同一篇论文给两支系用了同一句"上窄下宽的扇形"——文字层从未区分两支系；
④ 有长宽成对的只有三处，两处支系未标、一处语义待考。</div>
"""]

for i, (fn, title, cols) in enumerate(SECTIONS):
    parts.append(f'<h2>{esc(title)}<em>{COUNTS[fn]} 条</em></h2>')
    parts.append(f'<p class="count">{esc(fn)}</p>')
    parts.append(table(fn, cols))

parts.append("""<div class="note">
<b>专题两份（不在本页展开）：</b>
<code>same-name-diff-thing.md</code>——甸南扇形 vs 甸北整幅，判为<b>三态未定</b>，
差甸北新娘实拍、甸南平铺俯拍、作者田野底稿三样；
<code>heqing-conflict.md</code>——38–46 照片对 72–80 文本，三种解释各自证据强度，
无一种能同时覆盖三个样本，故不给结论。
</div>
<footer>docs/atlas-part-apron-v1 · 本表由 build_tables.py 生成、render_report.py 渲染 ·
1280／390 双视口验收见 verification.md</footer>
</div></body></html>""")

with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write("".join(parts))
print("report/index.html written; tables:", COUNTS)
