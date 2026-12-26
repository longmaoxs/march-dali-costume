#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成离线报告 report/index.html（单文件、无外链、无脚本外链，可断网打开）。"""
import csv
import html
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "report"
OUT.mkdir(exist_ok=True)


def rd(name):
    with (HERE / name).open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def esc(s):
    return html.escape(str(s or ""))


def table(headers, rows, cls=""):
    h = "".join(f"<th>{esc(x)}</th>" for x in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return (f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


CSS = """
:root{--ink:#1c1a17;--sub:#5d574f;--line:#ddd6cb;--bg:#fbf9f5;--accent:#8a3b2e;--accent2:#2f6156}
*{box-sizing:border-box}
body{margin:0;padding:28px 20px 60px;background:var(--bg);color:var(--ink);
font:15px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Source Han Sans SC",sans-serif}
.wrap{max-width:1120px;margin:0 auto}
h1{font-size:26px;line-height:1.3;margin:0 0 6px;letter-spacing:.5px}
h2{font-size:19px;margin:34px 0 10px;padding-left:9px;border-left:4px solid var(--accent)}
h3{font-size:15px;margin:20px 0 8px;color:var(--accent2)}
.meta{color:var(--sub);font-size:13px;margin-bottom:18px}
.lead{background:#fff;border:1px solid var(--line);border-left:4px solid var(--accent);
padding:14px 16px;margin:0 0 22px;border-radius:3px}
.lead b{color:var(--accent)}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:14px 0 6px}
.card{background:#fff;border:1px solid var(--line);border-radius:4px;padding:12px 14px}
.card b{display:block;font-size:22px;line-height:1.2}
.card span{color:var(--sub);font-size:12px}
.tw{overflow-x:auto;margin:10px 0 18px;border:1px solid var(--line);border-radius:4px;background:#fff}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{padding:7px 10px;text-align:left;border-bottom:1px solid #eee9e0;vertical-align:top}
th{background:#f4efe7;font-weight:600;white-space:nowrap;position:sticky;top:0}
tbody tr:last-child td{border-bottom:none}
td:first-child{white-space:nowrap}
.small{font-size:12px;color:var(--sub)}
.dense td{white-space:nowrap}
.dense{min-width:900px}
.tag{display:inline-block;padding:1px 7px;border-radius:10px;font-size:11px;border:1px solid var(--line)}
.a{background:#e8f3ec;border-color:#bcd9c7}
.b{background:#fdf3e2;border-color:#e8cf9f}
.c{background:#f0eee9;border-color:#d8d2c6}
.d{background:#f6e9e7;border-color:#dfbdb6}
.note{background:#fff;border:1px dashed var(--line);padding:12px 14px;border-radius:4px;margin:12px 0}
ul{margin:6px 0 14px;padding-left:22px}
li{margin:3px 0}
code{background:#f1ece4;padding:1px 4px;border-radius:3px;font-size:12px}
@media (max-width:430px){
 body{padding:18px 12px 44px;font-size:14px}
 h1{font-size:20px} h2{font-size:17px}
 th,td{padding:6px 8px;font-size:12px}
 .kpi{grid-template-columns:repeat(2,1fr)}
 .tw{max-width:100%}
}
"""


def main():
    s = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    I = rd("institutions.csv")
    M = rd("supply-matrix.csv")
    INV = rd("dims-inventory.csv")

    reach = Counter(r["reach4"] for r in I)
    usage = Counter((r["usability"] or "")[0] for r in M)
    route = Counter(r["route"] for r in INV)
    route_cm = Counter()
    for r in INV:
        route_cm[r["route"]] += int(r["n_cm"] or 0)

    dn = [r for r in INV if r["family"] == "FAM-DN"]
    dn_holders = Counter(r["holder"] for r in dn)
    dn_trans = sum(1 for r in dn if any(k in r["role"] for k in ("转录", "改写", "别名", "待核", "转载")))

    # 逐馆表（按四态再按可用度）
    inst_rows = []
    for r in I:
        inst_rows.append([r["inst_id"], r["name_cn"], r["tier"], r["reach4"],
                          r["size_field"], {"yes": "厘米", "no": "未标/无", "both": "英寸+厘米",
                                            "": "—"}.get(r["unit_stated"], r["unit_stated"]),
                          r["method_stated"] or "—", r["multiview"] or "—",
                          r["bai_items"], r["with_size"], r["evidence_grade"]])
    us_rows = [[m["inst_id"], m["institution"], m["usability"], m["why"]] for m in M]

    hk = Counter()
    for r in INV:
        hk[(r["holder"], r["unit_kind"])] += 1
    hk_rows = sorted([[k[0] or "（未记发布者）", k[1], v] for k, v in hk.items()],
                     key=lambda x: (-x[2], x[0]))[:26]
    # 抽样：每家机构 / 每种单位类取代表记录
    sample, seen = [], set()
    for r in INV:
        key = (r["holder"], r["unit_kind"])
        if key in seen or r["unit_kind"] == "none":
            continue
        seen.add(key)
        sample.append([r["rec_id"], r["route"], r["holder"], r["part"],
                       r["value_text"][:38], r["unit_kind"], r["value_cm"],
                       r["approx"], r["method_stated"], r["evidence_grade"]])

    kpi = f"""
    <div class="kpi">
      <div class="card"><b>{s['institutions_checked']}</b><span>逐馆清点（国内 15 · 海外 9）</span></div>
      <div class="card"><b>{reach['能读']} / {reach['只给目录']} / {reach['需机构授权']} / {reach['打不开']}</b><span>能读 / 只给目录 / 需授权 / 打不开</span></div>
      <div class="card"><b>{s['inst_with_cm_field']} → {s['inst_with_bai_cm']}</b><span>有厘米字段 → 有白族对象</span></div>
      <div class="card"><b>{s['inventory_rows']}</b><span>厘米著录记录（去重 {s['inventory_unique']}）</span></div>
      <div class="card"><b>{s['cm_values_total']}</b><span>厘米数值（馆方 {s['cm_values_museum']} · 文本 {s['cm_values_text']}）</span></div>
      <div class="card"><b>{dn_trans}/{len(dn)}</b><span>甸南族转写占比</span></div>
      <div class="card"><b>0</b><span>馆方厘米能落到的支系</span></div>
      <div class="card"><b>5 / 22</b><span>27 个 L3 支系：有厘米 / 零厘米</span></div>
    </div>
    """

    branch_tbl = table(
        ["档", "厘米记录", "厘米值", "来源与状态", "上游 2＋"],
        [["鹤庆·甸南（L3）", "48", "38", "全部同一祖本（陈萍 2014）；48 条里 41 条转写", "否（单腿）"],
         ["大理·喜洲（L3）", "11", "11", "丽人服装网转载藏品卡 + 云南民族博背扇底样", "否（1 源）"],
         ["大理·上关/双廊（沙坪，L3）", "7", "7", "同上（沙坪三件）", "否（1 源）"],
         ["大理·周城（L3）", "1", "3", "图录转引（未标馆名藏品卡）", "<b>是</b>（围腰/上衣，靠三源族）"],
         ["鹤庆·甸北（L3）", "1", "3", "学生调研汇编（帽 45/46/48）", "否（1 源）"],
         ["大理州（L1）", "222", "—", "CTCCC 209 件 + 州域文本", "背被达 2＋（3 机构）"],
         ["大理市（L2）", "3", "3", "下关衣长/通袖长", "否"],
         ["「云南大理」无县（不可落档）", "12", "—", "云南省博 + 贵州民博「云南大理」5 件", "否"]],
    )

    routes_tbl = table(
        ["来源路", "记录", "厘米数值"],
        [[k, route[k], route_cm[k]] for k in sorted(route, key=lambda x: -route_cm[x])],
    )

    dn_tbl = table(
        ["发布者", "记录数"],
        [[k, v] for k, v in dn_holders.most_common()],
    )

    body = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 判据②供给侧盘点</title><style>{CSS}</style></head><body><div class="wrap">
<h1>判据②供给侧盘点：公开渠道有多少「厘米著录」可读</h1>
<div class="meta">atlas-dims-supply-r20 · 2026-12-26 · strict 0 / publishable 0 · 净新图像 0 · 只用 evidence_grade</div>

<div class="lead"><b>一句话结论：</b>公开渠道能给厘米的机构有 4 家、厘米值 {s['cm_values_total']} 个，但
<b>没有一条能落到县或村</b>；27 个 L3 支系里 5 个有可抄厘米、22 个零厘米，<b>馆方厘米一个支系也落不到</b>。
②的上限不是「我们没找」，是「公开藏品页的地理层级只到州」。</div>

{kpi}

<h2>一、四态清点（24 馆）</h2>
<p class="small">能读 = 单件页可开且含尺寸字段；只给目录 = 有目录但单件页无尺寸位或前端渲染；需机构授权 = 数据在但原图/档案要申请；打不开 = 403/429/维护/超时/域名易主/无网址。</p>
{table(["态", "馆数", "馆"], [["能读", reach['能读'], "、".join(r["name_cn"] for r in I if r["reach4"]=="能读")],
                             ["只给目录", reach['只给目录'], "、".join(r["name_cn"] for r in I if r["reach4"]=="只给目录")],
                             ["需机构授权", reach['需机构授权'], "、".join(r["name_cn"] for r in I if r["reach4"]=="需机构授权")],
                             ["打不开", reach['打不开'], "、".join(r["name_cn"] for r in I if r["reach4"]=="打不开")]])}

<h2>二、逐馆字段级清点</h2>
{inst_rows and table(["编号","机构","层级","四态","尺寸字段","单位","量法","多视角","白族条目","带尺寸件","级"], inst_rows, "dense")}

<h2>三、②供给矩阵（机构 × 可用度）</h2>
<p class="small">A 可直接抄厘米 · B 仅有英寸（厘米为换算） · C 数在但单位或量法缺 · D 全无。
本轮 A {usage['A']} · B {usage['B']} · C {usage['C']} · D {usage['D']}。</p>
{us_rows and table(["编号","机构","可用度","为什么"], us_rows)}

<h2>四、全库厘米著录逐条（{s['inventory_rows']} 条，按来源路）</h2>
{routes_tbl}

<h3>甸南族（FAM-DN）转写结构</h3>
<p>48 条厘米相关记录、44 条厘米行只承载 38 个不同数值；其中 41 条是同一祖本的转写（85.4%）。发布者分布：</p>
{dn_tbl}

<h2>五、支系覆盖：5 有 / 22 零</h2>
{branch_tbl}

<h2>六、谁在给数：发布者 × 单位类</h2>
<p class="small">完整逐条明细见 <code>dims-inventory.csv</code>（{s['inventory_rows']} 行）。下表按发布者与单位类归并，取前 26 行。</p>
{table(["发布者","单位类","记录"], hk_rows)}

<h3>抽样：每家发布者 × 每种单位类的代表记录</h3>
{table(["记录","来源路","发布者","部位","原文","单位类","cm","约数","量法","级"], sample)}

<div class="note"><b>纪律（不可绕过）：</b>英寸换算进厘米，必须保留原值与原文单位，不得只写换算结果。
MET 的 <code>H. 5 1/8 in. (13 cm)</code> 是英制原值 + 四舍五入换算；照抄「13 cm」等于凭空造出一个"精确的"厘米原值。
本库 <code>value_cm</code> 只填 <code>cm-verbatim</code>；inch / 尺制 / 无单位一律不进比值计算。</div>
</div></body></html>"""

    (OUT / "index.html").write_text(body, encoding="utf-8")
    print("written", (OUT / "index.html").relative_to(HERE), len(body), "bytes")


if __name__ == "__main__":
    main()
