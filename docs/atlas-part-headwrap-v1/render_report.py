# -*- coding: utf-8 -*-
"""把六张表渲染成 report/index.html（1280 / 390 双视口验收用）。"""
import csv
import html
import os
import re

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "report")
os.makedirs(OUT, exist_ok=True)

SECTIONS = [
    ("headwrap-evidence.csv", "一 · 头帕证据集中册", [
        ("ew_id", "号"), ("aspect", "面貌"), ("branch_zh", "支系／地点"), ("gender", "性别"),
        ("record_type", "类型"), ("quote_kind", "句源"), ("quote_verbatim", "原句／观测"),
        ("locator", "位置"), ("source_id", "记录"), ("evidence_grade", "级"),
        ("variant_id", "变体"), ("note", "备注"),
    ]),
    ("variants.csv", "二 · 变体谱系（五类，按可观察结构分）", [
        ("variant_id", "号"), ("variant_name", "变体"), ("structural_feature", "可观察结构特征"),
        ("branches_present", "见于支系"), ("evidence_n", "条数"), ("source_n", "源数"),
        ("evidence_kinds", "证据类型"), ("status", "状态"),
    ]),
    ("by-branch.csv", "三 · 逐支系一行核 J1／J2／J3", [
        ("branch", "支系 id"), ("branch_zh", "支系"), ("county", "县"), ("headwrap_evidence", "有无"),
        ("text_n", "文"), ("photo_n", "照"), ("object_n", "物"), ("source_n", "源"),
        ("j1_form", "J1 形制"), ("j2_measure", "J2 可量"), ("j3_image", "J3 图像"),
    ]),
    ("age-marital.csv", "四 · 缠法—年龄—婚况 三元表", [
        ("am_id", "号"), ("branch_zh", "支系"), ("age_band", "年龄档"), ("marital", "婚况"),
        ("wrap_or_color", "缠法／颜色"), ("binding", "绑定性质"),
        ("quote_verbatim", "原句"), ("evidence_grade", "级"), ("note", "备注"),
    ]),
    ("cross-place.csv", "五 · 跨地对照", [
        ("cp_id", "号"), ("axis", "对照项"), ("place_a", "甲"), ("place_b", "乙"),
        ("quote_a", "甲原文"), ("quote_b", "乙原文"), ("verdict", "判定"), ("note", "说明"),
    ]),
    ("size-ranges.csv", "六 · 尺寸三栏（实物量／文本值／照片估算，永不合并）", [
        ("sr_id", "号"), ("branch_zh", "支系"), ("item_part", "量什么"),
        ("lo", "低"), ("hi", "高"), ("unit", "单位"), ("basis_kind", "数值类别"),
        ("sample_n", "样本"), ("source_ref", "出处"), ("merge_policy", "合并纪律"),
    ]),
]

COUNTS = {}
for fn, *_ in SECTIONS:
    with open(os.path.join(D, fn), encoding="utf-8-sig") as f:
        COUNTS[fn] = len(list(csv.DictReader(f)))

with open(os.path.join(D, "headwrap-evidence.csv"), encoding="utf-8-sig") as _f:
    _rows = list(csv.DictReader(_f))
# 口径 R24-01：无来源行（N/A／—／空）不计来源组
SOURCES = len({r["source_group"] for r in _rows if r["source_group"] not in ("N/A", "—", "")})
N_BRANCH = COUNTS["by-branch.csv"]
N_ZERO = len([r for r in csv.DictReader(open(os.path.join(D, "by-branch.csv"), encoding="utf-8-sig"))
              if r["text_n"] == "0" and r["photo_n"] == "0" and r["object_n"] == "0"])


def esc(s):
    return html.escape(str(s if s is not None else ""))


CSS = """
:root{--ink:#1b1b1f;--mid:#5b5b66;--line:#dcd8d0;--paper:#faf8f4;--accent:#5d4a7a;--zero:#a8261a;--soft:#efeaf2;}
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
td.q{min-width:280px;color:#3a3a42;}
.zero{color:var(--zero);font-weight:600;}
.note{background:#fff;border-left:3px solid var(--accent);padding:12px 16px;margin:18px 0;font-size:13.5px;color:#3d3d45;}
.note b{color:var(--accent);}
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
            if key == "quote_verbatim" or key in ("quote_a", "quote_b"):
                cls = ' class="q"'
            if key in ("text_n", "photo_n", "object_n", "evidence_n", "source_n") and v in ("0", ""):
                cls = ' class="zero"'
            if key == "basis_kind" and v == "unknown":
                cls = ' class="zero"'
            cell = esc(v)
            cell = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", cell)
            tds.append(f"<td{cls}>{cell}</td>")
        body.append("<tr>" + "".join(tds) + "</tr>")
    return f'<table><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table>'


parts = [f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>头帕专档 v1</title><style>{CSS}</style></head><body><div class="wrap">
<h1>头帕专档 v1</h1>
<p class="sub">大理白族服饰图鉴 · 单部件专档第二册 · 只整理不新采 · 2026-12-26</p>
<div class="rule"></div>
<div class="meta">
<b>净新 = 0 幅。</b>本轮没有新采集、没有新照片、没有联系任何机构，只把全库既有头帕条目重新编目、分变体、逐支系对账。
strict／publishable 一律 0，只用 evidence_grade；实物量／文本值／照片估算三栏分列，永不合并；原文用尺就记尺，<b>不做尺→cm 折算</b>。
两处同名异物（「白帕」三分、「喜鹊尾／兔耳形」）与五处跨地矛盾，均只摆证据、不给结论。
</div>
<div class="kpi">
<div><span>{COUNTS['headwrap-evidence.csv']}</span>证据条</div>
<div><span>{COUNTS['variants.csv']}</span>结构变体</div>
<div><span>{N_BRANCH}</span>逐支系行</div>
<div><span>{COUNTS['age-marital.csv']}</span>三元条目</div>
<div><span>{COUNTS['cross-place.csv']}</span>跨地对照</div>
<div><span>{COUNTS['size-ranges.csv']}</span>尺寸行</div>
<div><span>{SOURCES}</span>独立来源</div>
<div><span class="zero">0</span>净新幅数</div>
</div>
<div class="note"><b>这一册查出来的五件事：</b>
① {COUNTS['headwrap-evidence.csv']} 条证据只覆盖 24 行（含地点行与通层），<b>{N_ZERO} 行 0 条</b>；甸北一家占 16 条，比州域通层（L1，10 条）还多。
② <b>照片的「多」是假的多</b>：甸北 5 张来自 4 个源、周城 3 张来自 3 个源，全库没有一张头帕的严格侧面。
③ <b>「缠后高」「缠后径」对所有支系都是 unknown</b>——黑布帕有长有宽有须长，唯独没有缠好以后的尺寸。
④ <b>文字层会把冠写成巾</b>：甸北文献写「蓝头巾」，实拍是立式折扇冠；全库唯一能证伪的是那张卸下平放的照片（E-P010）。
⑤ <b>「缠几圈」全库只有桑植一处，且那一句在男帕段里</b>——「7–9 尺×2 尺缠三圈以上」实为两句拼一句。</div>
"""]

for fn, title, cols in SECTIONS:
    parts.append(f'<h2>{esc(title)}<em>{COUNTS[fn]} 条</em></h2>')
    parts.append(f'<p class="count">{esc(fn)}</p>')
    parts.append(table(fn, cols))

parts.append("""<div class="note">
<b>另两份不在此页展开：</b>
<code>bai-naming.md</code>——白语词表里<b>没有头帕的物名</b>，只有量词例句（一条头巾／买了两庹长的布包头）与工序名（包头一端缝合的工序）；三条观察支持「命名落在动作上」，但明写<b>不得据此推断形制</b>。
<code>readiness.md</code>——逐支系一句话：A 可先定 4 支（甸北／周城／三河／甸南，各自定的是不同的事）、B 可定范围 7 支、C 只能登记 13 支、D 不能进册 9 支。总答：能分区定，不能整件定；可写条目，不可开画。
</div>
<footer>docs/atlas-part-headwrap-v1 · 本页由 build_tables.py 生成数据、render_report.py 渲染 ·
1280／390 双视口验收见 verification.md · 只整理不定案</footer>
</div></body></html>""")

with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write("".join(parts))
print("report/index.html written; tables:", COUNTS, "sources:", SOURCES, "zero-branch:", N_ZERO)
