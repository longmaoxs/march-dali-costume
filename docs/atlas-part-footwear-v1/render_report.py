# -*- coding: utf-8 -*-
"""把四张表渲染成 report/index.html（1280 / 390 双视口验收用）。"""
import csv
import html
import os

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "report")
os.makedirs(OUT, exist_ok=True)

SECTIONS = [
    ("footwear-evidence.csv", "一 · 鞋履证据集中册", "按类别分栏；腿绑与附件单列，不入鞋计数", [
        ("fe_id", "号"), ("place_all", "支系"), ("item", "对象"),
        ("cat_age", "类别·年龄"), ("evidence_kind", "类型"), ("struct", "六轴结构"),
        ("size_text", "尺寸原文"), ("variant_id", "变体"), ("source_id", "记录"),
        ("evidence_grade", "级"), ("quote_verbatim", "原文原句／观测"), ("note", "备注"),
    ]),
    ("variants.csv", "二 · 六轴变体谱系", "鞋头形状／鞋底厚／鞋帮高／纹样位置／是否翘头／系带方式", [
        ("variant_id", "号"), ("variant_name", "变体"), ("head_shape", "鞋头形状"),
        ("sole_thickness", "鞋底厚"), ("shaft_height", "鞋帮高"), ("motif_position", "纹样位置"),
        ("upturned", "是否翘头"), ("fastening", "系带方式"), ("branches", "见于支系"),
        ("evidence_n", "条数"), ("source_n", "源数"), ("status", "状态"), ("note", "备注"),
    ]),
    ("by-branch.csv", "三 · 逐支系一行核", "鞋本体／腿绑／附件／负面分计；J1 形制 · J2 可量 · J3 图像", [
        ("branch_zh", "支系"), ("footwear_evidence", "有无证据"),
        ("text_n", "文"), ("photo_n", "照"), ("object_n", "物"), ("legwear_n", "腿绑"),
        ("aux_n", "附件"), ("neg_n", "负面"), ("size_kind", "尺寸"),
        ("judge", "三判据 J1／J2／J3"),
        ("footwear_state", "鞋履定性"), ("note", "备注"),
    ]),
    ("size-ranges.csv", "四 · 尺寸三栏（鞋长与鞋宽严格分栏）", "实物量／文本值／零证据；量法必须写明是底长还是帮长", [
        ("sr_id", "号"), ("branch_zh", "支系"), ("item_part", "条目"), ("dim", "量哪一维"),
        ("lo_cm", "低"), ("hi_cm", "高"), ("unit", "单位"), ("basis_kind", "数值类别"),
        ("sample_n", "件"), ("measure_method", "量法"), ("source_id", "出处"),
        ("merge_policy", "合并纪律"), ("note", "备注"),
    ]),
]


def load(fn):
    with open(os.path.join(D, fn), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


EV = load("footwear-evidence.csv")
for r in EV:
    r["place_all"] = f'{r["branch_zh"]}｜{r["county_place"]}'
    r["cat_age"] = f'{r["category"]}·{r["age_group"]}'
    def _s(v):
        return "—" if v in ("", "未注", "无") else v
    r["struct"] = "／".join([f'头{_s(r["head_shape"])}', f'底{_s(r["sole"])}',
                             f'帮{_s(r["shaft_height"])}', f'纹{_s(r["motif_pos"])}',
                             f'翘{_s(r["upturned"])}', f'结{_s(r["fastening"])}'])
VA = load("variants.csv")
BR = load("by-branch.csv")
for r in BR:
    r["judge"] = f'J1 {r["j1_form"]}／J2 {r["j2_measure"]}／J3 {r["j3_image"]}'
SR = load("size-ranges.csv")

KPI = [
    ("92", "证据条（鞋本体 67）"), ("33", "来源组"), ("18", "变体（17 有证据）"),
    ("18", "支系有鞋证据"), ("14", "支系零证据"), ("1", "支系有真尺寸"),
    ("0", "支系三判据全过"), ("0", "净新幅数"),
]

CSS = """
:root{--ink:#1b1b1f;--mid:#5b5b66;--line:#dcd8d0;--paper:#faf8f4;--accent:#2f5d50;--zero:#a8261a;--soft:#eef1ee;}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);
 font:15px/1.75 -apple-system,"PingFang SC","Songti SC",serif;}
.wrap{max-width:1236px;margin:0 auto;padding:40px 20px 80px;}
h1{font-size:27px;line-height:1.35;margin:0 0 6px;letter-spacing:.02em;}
.sub{color:var(--mid);font-size:13.5px;margin-bottom:22px;}
.rule{height:2px;background:var(--accent);width:64px;margin:0 0 26px;}
.meta{border:1px solid var(--line);background:#fff;padding:16px 18px;margin-bottom:26px;font-size:13.5px;color:#3d3d45;}
.meta b{color:var(--accent);}
.kpi{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 18px;}
.kpi div{background:#fff;border:1px solid var(--line);padding:10px 14px;font-size:13px;color:var(--mid);}
.kpi span{display:block;font-size:22px;color:var(--ink);font-weight:600;line-height:1.2;}
.kpi .z span{color:var(--zero);}
h2{font-size:19px;margin:40px 0 4px;letter-spacing:.02em;}
h2 em{font-style:normal;color:var(--accent);font-size:13px;margin-left:8px;}
.count{color:var(--mid);font-size:12.5px;margin:0 0 12px;}
table{width:100%;border-collapse:collapse;background:#fff;font-size:11.9px;line-height:1.55;}
th,td{border-bottom:1px solid var(--line);padding:7px 8px;text-align:left;vertical-align:top;}
th{background:var(--soft);font-weight:600;font-size:12px;color:#4a4a52;}
tr:hover td{background:#fdfbf7;}
td.q{min-width:232px;color:#3a3a42;}
td.p{min-width:150px;white-space:normal;}
td.i{min-width:132px;white-space:normal;}
td.s{min-width:128px;white-space:normal;}
td.c{min-width:62px;white-space:normal;}
td.j{min-width:196px;white-space:normal;}
td.k{min-width:92px;white-space:normal;}
td.e{min-width:98px;white-space:normal;}
td.g{min-width:84px;white-space:normal;}
td.b{min-width:92px;white-space:normal;}
.zero-td{color:var(--zero);font-weight:600;}
.note{background:#fff;border-left:3px solid var(--accent);padding:12px 16px;margin:18px 0;font-size:13.5px;color:#3d3d45;}
.warn{background:#fff;border-left:3px solid var(--zero);padding:12px 16px;margin:18px 0;font-size:13.5px;color:#3d3d45;}
footer{margin-top:46px;border-top:1px solid var(--line);padding-top:14px;color:var(--mid);font-size:12px;}
@media (max-width:640px){
 .wrap{padding:22px 12px 56px;}
 body{font-size:14px;}
 h1{font-size:20px;}
 h2{font-size:16px;}
 table{display:block;overflow-x:auto;white-space:nowrap;font-size:11.5px;}
 td.q{min-width:300px;white-space:normal;}
 .kpi div{flex:1 1 46%;}
}
"""


def esc(s):
    return html.escape(str(s if s is not None else ""))


def table(rows, cols):
    th = "".join(f"<th>{esc(c[1])}</th>" for c in cols)
    body = []
    for r in rows:
        tds = []
        for key, _ in cols:
            v = r.get(key, "")
            cls = ""
            if key == "quote_verbatim":
                cls = ' class="q"'
            elif key == "place_all":
                cls = ' class="p"'
            elif key == "item":
                cls = ' class="i"'
            elif key == "struct":
                cls = ' class="s"'
            elif key == "cat_age":
                cls = ' class="c"'
            elif key == "judge":
                cls = ' class="j"'
            elif key == "dim":
                cls = ' class="k"'
            elif key == "size_kind":
                cls = ' class="k"'
            elif key == "branch_zh":
                cls = ' class="b"'
            elif key == "footwear_evidence":
                cls = ' class="e"'
            elif key == "footwear_state":
                cls = ' class="g"'
            elif key in ("text_n", "photo_n", "object_n", "legwear_n", "aux_n", "neg_n",
                         "evidence_n", "source_n") and v in ("", "0"):
                cls = ' class="zero-td"'
            elif key in ("lo_cm", "hi_cm") and v == "":
                cls, v = ' class="zero-td"', "—"
            tds.append(f"<td{cls}>{esc(v)}</td>")
        body.append("<tr>" + "".join(tds) + "</tr>")
    return f'<table><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table>'


kpi = "".join(f'<div class="{"z" if k == "0" else ""}"><span>{esc(k)}</span>{esc(n)}</div>' for k, n in KPI)

parts = [f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>鞋履专册 v1</title><style>{CSS}</style></head><body><div class="wrap">
<h1>鞋履专册 v1 · 白族鞋履能不能先定</h1>
<p class="sub">大理白族服饰图鉴 · 单部件专档第五册 · 只整理不新采 · 2026-12-26</p>
<div class="rule"></div>
<div class="meta">
<b>净新 = 0 幅。</b>本轮没有新采集、没有新照片、没有新检索，只把全库既有鞋履条目（文献／照片／器物著录／上游 r20 鞋类专卷）重新编目、分轴、对账。
strict／publishable 一律 0，只用 evidence_grade。
<b>鞋长、鞋宽、鞋高、鞋头宽、鞋底厚、鞋帮高六栏各走各的</b>；量法逐条写明"通长／底长／帮长／未注"（本册实际只有"通长"与"未注"两种）。
"三层牛皮"记作 3 <b>层</b>，不是 3 厘米；"鞋高"不当鞋帮高；童鞋不进成人区间；裹腿／护腿／绑腿不入鞋。
</div>
<div class="kpi">{kpi}</div>
<div class="warn"><b>一句话结论：</b>州域层能定"白族有哪几种鞋"，支系层一支也定不了——32 行支系里 18 行有鞋类证据、14 行零证据、
<b>0 行三判据全过</b>、只有 1 行（沙坪）有可用的真实长度（鞋通长 22 cm）。</div>
"""]

for fn, title, sub, cols in SECTIONS:
    rows = {"footwear-evidence.csv": EV, "by-branch.csv": BR}.get(fn) or load(fn)
    parts.append(f"<h2>{esc(title)}<em>{len(rows)} 行</em></h2>")
    parts.append(f'<p class="count">{esc(sub)}</p>')
    parts.append(table(rows, cols))

parts.append("""<div class="note"><b>五处坑（详见 gaps.md）：</b>
① 船形鞋——辅仁 CTCCC 五件里 0 件件名带"船形"，3 件带"翘头"：只能写"CTCCC 无此件名"，不能写"整库无此形"；
② "绣花鞋"是本地自有的类名（白语 qiai*／sat 两套说法），但 26 条只到品名，不构成型（V16）；
③ 童鞋 6 条单列，一律不进成人鞋长区间；
④ 绞腿／绑腿布／护腿属 legwear，6 条单列，不进鞋；
⑤ 草鞋有词有做法（gaip／dain* gaip／vup／hex）、汉文 0 条，不立型。</div>
<div class="note"><b>真零两处：</b>"靴"字全库 0 处（白语有"木底雨鞋"却无"靴"）；袜 3 条全是旁证，无一给形制或尺寸。</div>
<footer>docs/atlas-part-footwear-v1 · 四表由 build_tables.py 重出，本页由 render_report.py 生成 · 上游文件一律未改</footer>
</div></body></html>""")

path = os.path.join(OUT, "index.html")
with open(path, "w", encoding="utf-8") as f:
    f.write("".join(parts))
print("written", path, len("".join(parts)), "bytes")
