#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成离线报告 report/index.html（单文件、无外链、无图片，可直接断网打开）。"""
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
    body = ""
    for r in rows:
        body += "<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>"
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table></div>'


def main():
    s = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    q = rd("qualified.csv")
    by = rd("by-branch.csv")
    mat = rd("criterion3-matrix.csv")
    bl = rd("blacklist.csv")
    el = rd("elements.csv")

    in3 = [r for r in q if r["in_c3"] == "yes"]
    tier_cnt = Counter(r["tier"] for r in q)
    tier3 = Counter(r["tier"] for r in in3)
    elem_cov = {}
    for e in ("部位", "材质", "颜色", "穿法"):
        sub = [x for x in el if x["element"] == e]
        tot = len({x["caption_id"] for x in sub})
        hit = len({x["caption_id"] for x in sub if x["has_word"] == "1"})
        elem_cov[e] = (hit, tot)

    q4 = [r for r in q if r["tier"] == "合格（四要素全）"]
    zero_parts = s["zero_q4_parts"]

    matrix_rows = [m for m in mat if int(m["mentions"]) > 0]
    matrix_rows.sort(key=lambda m: (-int(m["q4_all4"]), -int(m["q3_half"]), m["branch_id"], m["part_id"]))

    branches = sorted(by, key=lambda r: (-int(r["q4_all4"]), -int(r["in_c3_captions"])))

    kpi = f"""
    <div class="kpi">
      <div class="card"><b>{len(q)}</b><span>语料条数（去重后）</span></div>
      <div class="card"><b>{len(in3)}</b><span>过了地名门槛、可进③</span></div>
      <div class="card hot"><b>{tier_cnt.get('合格（四要素全）',0)}</b><span>四要素全（全库）</span></div>
      <div class="card"><b>{tier3.get('合格（四要素全）',0)}</b><span>四要素全且进③</span></div>
      <div class="card"><b>{tier_cnt.get('半合格（部位+材质+颜色）',0)}</b><span>半合格</span></div>
      <div class="card"><b>{tier_cnt.get('不合格',0)}</b><span>不合格</span></div>
      <div class="card"><b>{len(zero_parts)}/37</b><span>至今零合格句的部件</span></div>
    </div>"""

    elem_rows = [[k, f"{v[0]} / {v[1]}", f"{v[0]/v[1]*100:.1f}%" if v[1] else "—"] for k, v in elem_cov.items()]

    tier_rows = []
    for k in ["合格（四要素全）", "半合格（部位+材质+颜色）", "近合格（部位+另二项，缺一项）", "不合格"]:
        tier_rows.append([k, tier_cnt.get(k, 0), round(tier_cnt.get(k, 0) / len(q) * 100, 1),
                          tier3.get(k, 0)])

    by_rows = [[r["branch_id"], r["unit_type"], r["county"], r["in_c3_captions"],
                r["q4_all4"], r["q3_half"], r["q3_near"], r["fail"],
                r["parts_with_q4"] or "—"] for r in branches]

    q4_rows = [[r["caption_id"], r["county"] or "未注", r["branch_id"] or "—",
                r["parts_terms"], r["materials_matched"], r["colors_matched"],
                (r["wear_actions"] + "/" + r["wear_closures"]).strip("/"),
                r["caption_origin"], r["in_c3"],
                r["caption_text"][:120] + ("…" if len(r["caption_text"]) > 120 else "")] for r in q4]

    m_rows = [[m["branch_id"], m["part_id"] + " " + m["part_name"], m["mentions"],
               m["q4_all4"], m["q3_half"], m["q3_near"], m["judgeable"]] for m in matrix_rows[:120]]

    bl_rows = [[b["phrase"], b["kind"], b["caption_count"], b["example_caption_id"],
                b["example_text"][:56] + ("…" if len(b["example_text"]) > 56 else "")] for b in bl[:40]]

    html_doc = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>全库图注语料库 · 判据③可判性</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;padding:20px;font:15px/1.65 -apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif;
color:#1c1c1e;background:#f7f7f5}}
h1{{font-size:22px;margin:0 0 6px}}
h2{{font-size:17px;margin:30px 0 10px;padding-bottom:6px;border-bottom:1px solid #dcdcd6}}
.sub{{color:#6b6b6b;font-size:13px;margin-bottom:18px}}
.kpi{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:14px 0}}
.card{{background:#fff;border:1px solid #e3e3dd;border-radius:8px;padding:12px}}
.card b{{display:block;font-size:26px;line-height:1.2}}
.card span{{font-size:12px;color:#6b6b6b}}
.card.hot{{border-color:#c8442e;background:#fdf3f1}}
.card.hot b{{color:#c8442e}}
.box{{background:#fff;border:1px solid #e3e3dd;border-radius:8px;padding:12px 14px;margin:10px 0}}
.box p{{margin:6px 0}}
.tw{{overflow-x:auto;-webkit-overflow-scrolling:touch;background:#fff;border:1px solid #e3e3dd;border-radius:8px}}
table{{border-collapse:collapse;width:100%;font-size:13px;min-width:520px}}
table.tight td{{white-space:nowrap}}
table.tight td:last-child{{white-space:normal;min-width:150px}}
table.tight{{min-width:640px}}
th,td{{text-align:left;padding:7px 9px;border-bottom:1px solid #eee}}
th{{background:#efefe9;font-weight:600;white-space:nowrap;position:sticky;top:0}}
td{{word-break:break-word}}
tr:last-child td{{border-bottom:none}}
.mono{{font-variant-numeric:tabular-nums}}
.note{{font-size:12px;color:#6b6b6b}}
ul{{margin:6px 0 6px 18px;padding:0}}
li{{margin:3px 0}}
@media (max-width:640px){{
  body{{padding:12px}}
  h1{{font-size:19px}}
  .card b{{font-size:21px}}
  table{{font-size:12px;min-width:480px}}
  table.tight{{min-width:600px}}
}}
</style></head><body>
<h1>全库图注语料库 · 判据③「四要素全」可判性</h1>
<div class="sub">大理白族服饰图鉴 · R20 文字线 · 语料底账 ｜ 生成源：caption-corpus.csv / elements.csv / qualified.csv / by-branch.csv / criterion3-matrix.csv / blacklist.csv</div>

{kpi}

<div class="box">
<p><b>判据③是什么。</b>同代原文要把一件衣裳写到「部位＋材质＋颜色＋穿法」四样俱全，才算一条可用的形制依据。此前的判定靠人眼看，本轮把全库图注做成语料库，让这个判据可数。</p>
<p><b>四要素怎么算「有」。</b>部位对齐既有 37 部件表（含 141 条别名）；材质、颜色按本轮词表（颜色表来自 37 部件表 colors 列与 R19 材料与颜色证据的色名条）；穿法含动作类（缠／围／系／缀／挂／叠穿）与扣合类（右衽／对襟／系带／盘扣）；每条都给出命中词的原文片段。</p>
<p><b>为什么先遮蔽。</b>「白族」的「白」不是颜色，「金花帽」的「金」不是材质，「绕三灵」的「绕」不是穿法，「点缀」的「缀」也不是。族名、地名、专名与件名先遮蔽再匹配，避免把字面当证据。</p>
<p><b>地名门槛。</b>只有原文带村／镇／县／族名，或账内已落到村／镇／到场，才进③；只到县或州的不进。</p>
</div>

<h2>一、四要素覆盖率（语料 {len(q)} 条）</h2>
{table(["要素", "命中条数 / 语料条数", "覆盖率"], elem_rows, "tight")}
<p class="note">要素各自独立统计：一条图注可以只有部位没有材质，也可以只给泛述。</p>

<h2>二、合格 / 半合格 / 不合格</h2>
{table(["档位", "条数", "占比 %", "其中进③"], tier_rows, "tight")}
<div class="box"><p><b>判法。</b>四要素全＝合格；「部位+材质+颜色」而缺穿法＝半合格（任务定义）；「部位+另二项」缺一项＝近合格，单列不并入合格；其余＝不合格。等于只给件名与只给泛述（如「漂亮的三道花边」），都不合格。</p></div>

<h2>三、按支系 / 县的合格句</h2>
{table(["支系或县", "口径", "县", "进③语料", "四要素全", "半合格", "近合格", "不合格", "有合格句的部件"], by_rows, "tight")}
<p class="note">未挂支系的图注按县归桶（口径写「县（未挂支系）」），不硬凑到支系上；连县都没有的归「未注」。</p>

<h2>四、③可判性矩阵（支系 × 部件，只列有图注提及的格）</h2>
{table(["支系/县", "部件", "提及", "四要素全", "半合格", "近合格", "可判"], m_rows, "tight")}
<p class="note">全矩阵 {len(mat)} 行在 criterion3-matrix.csv；此处按「四要素全」降序取前 120 行。</p>

<h2>五、全库四要素全的图注（{len(q4)} 条）</h2>
{table(["编号", "县", "支系", "部位", "材质", "颜色", "穿法", "来源性质", "进③", "原文（截断）"], q4_rows)}

<h2>六、泛述黑名单（{len(bl)} 条，取前 40）</h2>
{table(["套话", "类型", "出现条数", "示例编号", "示例原文"], bl_rows, "tight")}
<p class="note">这些词反复出现在图注里，但不指向任何部位、材质、颜色或穿法，后续运动见到即排除，不再当证据。</p>

<h2>七、结论</h2>
<div class="box">
<p><b>全库能撑③的句子只有 {tier_cnt.get('合格（四要素全）',0)} 条</b>（占语料 {tier_cnt.get('合格（四要素全）',0)/len(q)*100:.1f}%），其中过了地名门槛、真正进③的 {tier3.get('合格（四要素全）',0)} 条；这 {tier_cnt.get('合格（四要素全）',0)} 条里 9 条是原文题注、4 条是库内摘述（转述报道），引用时须回原页核。</p>
<p><b>集中在少数几支：</b>{'、'.join(f"{r['branch_id']}（{r['q4_all4']} 条）" for r in branches if int(r['q4_all4'])>0) or '无'}；其余支系一条四要素全都没有。</p>
<p><b>至今零合格句的部件 {len(zero_parts)} 件：</b>{'、'.join(z.split(' ')[1] for z in zero_parts)}。这 {len(zero_parts)} 件不是没有图，是没有一句原文把它们写到材质与穿法；用它们定形制，只能靠照片观测，不能称「有原文依据」。</p>
<p><b>半合格 {tier_cnt.get('半合格（部位+材质+颜色）',0)} 条、近合格 {tier_cnt.get('近合格（部位+另二项，缺一项）',0)} 条</b>是最省力的补证池：差的那一项通常是穿法（怎么缠、怎么系、系在哪）。补一句工序描述，就能把一条半合格推成合格。</p>
</div>

<p class="note">本页离线单文件，无外链、无脚本；数据与 CSV 同源，由 build_report.py 生成。strict=0、publishable=0，本轮不产生任何可发布形制。</p>
</body></html>"""
    (OUT / "index.html").write_text(html_doc, encoding="utf-8")
    print("wrote", OUT / "index.html", len(html_doc), "bytes")


if __name__ == "__main__":
    main()
