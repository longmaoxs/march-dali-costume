#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 recount.csv / by-branch-delta.csv / lexicon-gap.csv / color-check.csv / summary.json
渲染成 report.md 与 report/index.html（离线自足：无外链、无脚本、无远程字体）。
"""
import csv
import html
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REP = HERE / "report"


def load():
    rec = list(csv.DictReader((HERE / "recount.csv").open(encoding="utf-8")))
    br = list(csv.DictReader((HERE / "by-branch-delta.csv").open(encoding="utf-8")))
    gap = list(csv.DictReader((HERE / "lexicon-gap.csv").open(encoding="utf-8")))
    col = list(csv.DictReader((HERE / "color-check.csv").open(encoding="utf-8")))
    summ = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    return rec, br, gap, col, summ


def rows_md(head, body):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in body:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def main():
    rec, br, gap, col, summ = load()
    REP.mkdir(exist_ok=True)
    tr = Counter((r["before_tier"], r["after_tier"]) for r in rec)
    short = {"不合格": "不合格", "近合格（部位+另二项，缺一项）": "近合格",
             "半合格（部位+材质+颜色）": "半合格", "合格（四要素全）": "合格"}
    order_short = ["合格", "半合格", "近合格", "不合格"]
    order = [k for k, v in short.items() if v in order_short]
    order = sorted(order, key=lambda k: order_short.index(short[k]))
    tr_rows = []
    for b in order:
        row = [short[b]]
        for a in order:
            n = sum(v for (bb, aa), v in tr.items()
                    if short.get(bb) == short[b] and short.get(aa) == short[a])
            row.append(str(n))
        tr_rows.append(row)
    newq = [r for r in rec if r["caption_id"] in summ["new_qualified_ids"]]
    nq_rows = []
    from build_docs import DECISIONS
    dec = {}
    for g in gap:
        dec[g["caption_id"]] = g
    for r in sorted(newq, key=lambda x: x["caption_id"]):
        g = dec.get(r["caption_id"], {})
        d = DECISIONS.get(r["caption_id"], {})
        sem = d.get("semantic_ok") or g.get("semantic_ok", "")
        ev = d.get("evidence") or g.get("evidence_level", "")
        vd = d.get("verdict") or g.get("verdict", "")
        nq_rows.append([r["caption_id"], r["after_mat_terms"], short[r["before_tier"]],
                        short[r["after_tier"]],
                        "**否**" if sem == "no" else ("是" if sem == "yes" else ""),
                        ev, vd,
                        (r["caption_text"][:34] + "…") if len(r["caption_text"]) > 34 else r["caption_text"]])
    br_rows = []
    for r in br:
        if int(r["q4_delta"]) or r["zero_to_qualified"] == "yes":
            br_rows.append([r["branch_id"], r["unit_type"], r["county"], r["captions"],
                            r["q4_before"], r["q4_after"],
                            r["half_before"], r["half_after"],
                            r["near_before"], r["near_after"],
                            r["new_q4_ids"] or "—", r["zero_to_qualified"]])
    gap_rows = [[g["caption_id"], g["cause_class"], g["word_in_text"], g["word_type"],
                 short.get(g["before_tier"], g["before_tier"]),
                 short.get(g["after_tier"], g["after_tier"]),
                 g["semantic_ok"], g["verdict"]] for g in gap]
    col_rows = [[c["word"], c["kind"], c["in_table_before"],
                 c["occurrences"], c["captions"], c["verdict"]]
                for c in col if c["kind"] != "单字色" or c["word"] in ("青", "蓝", "白", "黑")]

    md = f"""# 词表缺口与全库复算（R20 lexicon gap）

**一句话**：5 条「假缺」里 1 条是抄录截短、4 条是材质表不收泛称「布」；本轮定 4 条泛称规则，
全库 2,105 条图注重算后合格 **13 → 18**（现行账 **14 → 19**）；但增量里**真提升 0 条**、
全是口径变化（4 条语义成立但证据只到账内摘述，1 条是放宽后的误命中）；
颜色栏查过，**单字色没有漏收**（17 个早已在表内），补 3 个色名只改了 1 条档位、合格数不动。

口径：判据③＝部位＋材质＋颜色＋穿法四项全；地名门槛未动；`strict=0`、`publishable=0`；
只用 `evidence_grade`；**本轮不采新句、不新增图幅（净新 0）**，只改词表识别与重算。

## 一、5 条假缺：逐条定性

{rows_md(["caption", "原因类", "句中料名", "类型", "重算前", "重算后", "语义", "判定"], gap_rows)}

- **CP0053 是抄录截短，不是词表问题**：原页写了「粉紅色棉布」，词表也认「棉布」，缺的是把一个
  结构化字段连带抄同页描述段这件事。上一轮已用补句修好，本轮词表改动不涉及它（表中「重算后」
  仍是近合格，因为词表口径里那条补句不在图注文本内）。
- 其余 4 条同一个病：**材质表只收具体料名，「布」落在表外**，于是「蓝布」「白布」「黑布」
  只留下颜色、材质被判成缺。
- 没有一条属于「判据定义过窄」——判据③的四要素定义本身没问题，问题在词表的收词面。

## 二、泛称规则：定 4 条

1. **R1 有实体所指的料类统称算「材质已写到」**：布／布料／布匹（本轮补入）、呢／呢子／呢料
   （本轮补入，全库 0 次）、绸／缎／绒／纱／毡／皮革（上一轮已在表内）。命中记
   「布（泛称）」，**不推断纤维成分**。
2. **R2 无实体所指的形容不算**：料子、好料、细料、上料、面料一律不算。
3. **R3 单字「布」必须做用字消歧**：发布／公布／颁布／分布／散布／布满／密布／布置／布局／布展／
   布景／布告／布防／布设／摆布（公文动词）、布依／布朗（族名馆名）、织布／布扎／布艺／布票／
   南诏布衣／布鞋店（工艺行业名）**全部排除**。本库 96 次「布」里 31 次（32%）属这类。
4. **R4 泛称只给 evidence_grade**，不给 strict、不给 publishable。

详见 `material-rule.md`。

## 三、重算：全库 2,105 条的四要素判定

转移矩阵（行＝重算前档位，列＝重算后档位）：

{rows_md(["重算前／后"] + order, tr_rows)}

- 合格 **13 → 18（+5）**；半合格 18 → 29（+11）；近合格 46 → 43（−3）；不合格 2028 → 2015（−13）。
- 进③口径（有地名或族名）的合格句 **9 → 14**。
- 有合格句的部件 10 → 12（新增 part-09 孝帕、part-21 腰带）；零合格部件 27 → 25。
- 与上一轮 near-miss 的「修词表上界」（18 条 / 12 部件 / 25 零合格）**逐项吻合**：那轮把上界量出来，
  这轮把它算实了。

## 四、新晋合格句逐条（5 条，全部列原句）

{rows_md(["caption", "句中料", "前", "后", "语义成立", "证据等级", "判定", "原句（截断）"], nq_rows)}

- **CP0904 是误命中**：「腰膝布叠起」说的是腰膝处叠着的布，不修饰前面的头巾与上衣；穿法「叠」
  也是从「叠起」借来的。整条图注开头就写着「无逐图图注」。
- 其余 4 条语义成立（布直接修饰该件），但**出处都是账内摘述或编者目视清单**，不是原页原文。

## 五、支系增量：只有 2 个单位动

{rows_md(["支系/单位", "类型", "县", "图注", "合格前", "合格后", "半合格前", "半合格后", "近合格前", "近合格后", "新晋合格", "零→有"], br_rows)}

- **全库只有 dali-wase（大理·挖色）从零合格变成有合格句**：0 → 1，而撑起这个 1 的正是误命中的
  CP0904。**净可用的新晋支系 = 0 个**。
- 另 4 条语义成立的新晋句全部落在**「未注」**桶（无县、无支系），对支系形制判断没有落点。
- 其余 55 个支系纹丝不动。

## 六、颜色栏：没有系统性漏收

{rows_md(["词", "类型", "原在表内", "出现次数", "图注数", "判定"], col_rows)}

- **17 个单字色早已在表内**（白 黑 红 蓝 青 绿 黄 紫 灰 褐 棕 粉 银 金 墨 橙 酱），
  「青帕」「白布」这类写法上一轮就认出了颜色——缺的从来只是材质。
- 补 3 个库内确有、但表内没有的色名：**靛**（CP1089）、**藏蓝**（CP1219）、**卡其**（CP1967）。
  **只改了 1 条档位**（CP1967 不合格 → 半合格），合格数 0 变化。
- 排除 1 个假色名：**豆沙**（月饼馅）。
- 7 个文学单字色（苍 皓 碧 素 翠 朱 乌）逐处核过全部不是衣色（地名／人名／文风／食物），一个不补。

## 七、结论要诚实：真提升 0，口径变化 5

| 口径 | 重算前 | 重算后 | 拆解 |
|---|---|---|---|
| 上游矩阵（词表口径） | 13 | 18 | +5 全部是「布」被认出来 |
| 现行账（含上一轮 CP0053 补句） | 14 | 19 | +5，其中 4 条同上一行 |
| **可当原文证据用（真提升）** | **14** | **14** | **+0** |
| 若允许账内摘述升格（另一口径，未采纳） | 14 | 18 | +4，且须扣掉误命中 1 条 |

- **真提升 = 0**：5 条增量没有一条有原页原文撑腰，全部只到账内摘述。
- **口径变化 = 5**：4 条「词表修对了」（原文确实写了布，只是证据等级跟不上）+ 1 条「放宽后误命中」。
- 想把这 5 条变成真提升，只有一条路：回原页／原书核那 4 条句子的原文，把账内摘述换成原页直证。
  这是采证动作，不是词表动作，本轮不做。

## 八、待用户拍板（4 条，本轮不越线）

1. 泛称（布／绸／缎／绒／毡／皮革统称）**算不算**「材质已写到」？若要求具体料名，合格数回到 13。
2. **账内摘述能否升格为原文证据**？允则合格到 18（扣误命中），不允则停在 14。
3. 「布」**当量词**的 1 处（「一布一鞋皆民」）是否排除？
4. **州外样本** CP1657（湖南白族）是否从大理口径剔除？

拍板之前，`strict` 与 `publishable` 继续按 0 记。
"""
    (HERE / "report.md").write_text(md, encoding="utf-8")

    # ---------- HTML（离线自足）----------
    def tf(head, body):
        h = "".join(f"<th>{html.escape(str(x))}</th>" for x in head)
        bd = "".join(
            "<tr>" + "".join(f"<td>{html.escape(str(x))}</td>" for x in r) + "</tr>"
            for r in body)
        return (f'<div class="tw"><table><thead><tr>{h}</tr></thead>'
                f'<tbody>{bd}</tbody></table></div>')

    css = """
body{font-family:-apple-system,"Helvetica Neue","PingFang SC",sans-serif;
 margin:0 auto;max-width:1180px;padding:24px 18px 60px;color:#1f2328;line-height:1.75}
h1{font-size:22px;margin:0 0 6px}h2{font-size:17px;margin:34px 0 10px;
 border-left:4px solid #8c6b4f;padding-left:10px}
p,li{font-size:14px}.tw{overflow-x:auto;-webkit-overflow-scrolling:touch}
table{border-collapse:collapse;width:100%;min-width:600px;margin:10px 0 18px;font-size:13px}
th,td{border:1px solid #d9d2c7;padding:6px 9px;text-align:left;vertical-align:top}
th{background:#f4efe6;font-weight:600}tr:nth-child(even) td{background:#fbf9f5}
.k{background:#f7f3ea;border:1px solid #e0d6c3;padding:12px 14px;border-radius:6px;font-size:14px}
.small{color:#6b6357;font-size:12.5px}
@media(max-width:520px){body{padding:14px 12px}p,li{font-size:13.5px}
 h1{font-size:18px}h2{font-size:15px}table{font-size:12px;min-width:560px}
 th,td{padding:5px 6px}}
"""
    doc = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>词表缺口与全库复算（R20 lexicon gap）</title><style>{css}</style></head><body>
<h1>词表缺口与全库复算（R20 lexicon gap）</h1>
<p class="small">atlas-index-r2 / docs/atlas-texts-r20-lexicon-gap · 全库 2,105 条图注 · 只改词表，不采新句 ·
净新 0 幅 · strict 0 · publishable 0</p>
<div class="k"><b>一句话</b>：5 条假缺＝1 条抄录截短＋4 条材质表不收泛称「布」。定 4 条泛称规则后
全库重算：合格 <b>13 → 18</b>（现行账 <b>14 → 19</b>）。但 <b>真提升 0 条</b>，5 条全是口径变化
（4 条语义成立但证据只到账内摘述，1 条是放宽后的误命中）。颜色栏查过：单字色没有漏收。</div>

<h2>一、5 条假缺：逐条定性</h2>
{tf(["caption", "原因类", "句中料名", "类型", "重算前", "重算后", "语义", "判定"], gap_rows)}
<p>CP0053 是<b>抄录截短</b>（原页写了「粉紅色棉布」，词表也认「棉布」），不是词表问题；
其余 4 条同一个病：材质表只收具体料名，「布」落在表外。没有一条属于判据定义过窄。</p>

<h2>二、泛称规则 4 条</h2>
<ol>
<li><b>R1 有实体所指的料类统称算材质</b>：布／布料／布匹、呢／呢子／呢料（本轮补入）；
绸／缎／绒／纱／毡／皮革（上轮已在表内）。记「布（泛称）」，不推断纤维成分。</li>
<li><b>R2 无实体所指的形容不算</b>：料子、好料、细料、上料、面料。</li>
<li><b>R3 单字「布」必须做用字消歧</b>：公文动词（发布／公布／分布／布满／密布／布置…）、
族名馆名（布依／布朗）、工艺行业名（织布／布扎／布艺／布票／南诏布衣／布鞋店）全部排除。
本库 96 次「布」里 31 次（32%）属这类。</li>
<li><b>R4 泛称只给 evidence_grade</b>：strict=0、publishable=0。</li>
</ol>

<h2>三、重算：全库 2,105 条</h2>
<p class="small">行＝重算前档位，列＝重算后档位。</p>
{tf(["重算前／后"] + order, tr_rows)}
<ul>
<li>合格 13 → <b>18（+5）</b>；半合格 18 → 29（+11）；近合格 46 → 43（−3）；不合格 2028 → 2015（−13）。</li>
<li>进③口径的合格句 9 → 14；有合格句的部件 10 → 12（新增 part-09 孝帕、part-21 腰带）；
零合格部件 27 → 25。</li>
<li>与上一轮 near-miss 的「修词表上界」（18 / 12 / 25）逐项吻合。</li>
</ul>

<h2>四、新晋合格句 5 条（原句）</h2>
{tf(["caption", "句中料", "前", "后", "语义成立", "证据等级", "判定", "原句（截断）"], nq_rows)}
<p>CP0904「腰膝布叠起」的布不修饰头巾/上衣，穿法「叠」也是借来的——<b>误命中，应扣回</b>。
其余 4 条语义成立，但出处都是账内摘述或编者目视清单。</p>

<h2>五、支系增量：只有 2 个单位动</h2>
{tf(["支系/单位", "类型", "县", "图注", "合格前", "合格后", "半合格前", "半合格后",
     "近合格前", "近合格后", "新晋合格", "零→有"], br_rows)}
<p>唯一从零合格变成有合格句的支系是 <b>dali-wase（大理·挖色）0 → 1</b>，而撑起它是误命中的 CP0904；
另 4 条语义成立的落在「未注」桶。<b>净可用的新晋支系 = 0 个</b>。其余 55 个支系纹丝不动。</p>

<h2>六、颜色栏：没有系统性漏收</h2>
{tf(["词", "类型", "原在表内", "出现次数", "图注数", "判定"], col_rows)}
<p>17 个单字色早已在表内；补 3 个库内确有的色名（靛／藏蓝／卡其），只改 1 条档位（CP1967），
合格数 0 变化；7 个文学单字色（苍皓碧素翠朱乌）逐处核过都不是衣色，一个不补。</p>

<h2>七、诚实拆分</h2>
{tf(["口径", "重算前", "重算后", "拆解"], [
    ["上游矩阵（词表口径）", "13", "18", "+5 全部来自「布」被认出"],
    ["现行账（含上轮 CP0053 补句）", "14", "19", "+5，其中 4 条同上"],
    ["可当原文证据用（真提升）", "14", "14", "+0"],
    ["若允许账内摘述升格（未采纳）", "14", "18", "+4，且须扣掉误命中 1 条"],
])}
<p><b>真提升 0，口径变化 5</b>：4 条「词表修对了」＋1 条「放宽后误命中」。</p>

<h2>八、待用户拍板 4 条</h2>
<ul>
<li>泛称（布／绸／缎／绒／毡／皮革统称）算不算「材质已写到」？要求具体料名则回到 13。</li>
<li>账内摘述能否升格为原文证据？允则到 18，不允则停在 14。</li>
<li>「布」当量词的 1 处（「一布一鞋皆民」）是否排除？</li>
<li>州外样本 CP1657（湖南白族）是否从大理口径剔除？</li>
</ul>
<p class="small">拍板之前 strict 与 publishable 继续按 0 记。</p>
</body></html>"""
    (REP / "index.html").write_text(doc, encoding="utf-8")
    print("report.md +", (REP / "index.html").relative_to(HERE), "ok")


if __name__ == "__main__":
    main()
