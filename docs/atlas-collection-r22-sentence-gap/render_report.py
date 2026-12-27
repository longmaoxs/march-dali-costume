# -*- coding: utf-8 -*-
"""把 sentences / not-found / sources 三张表渲染成离线报告 report/index.html。"""
import csv, html, os

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "report")
os.makedirs(OUT, exist_ok=True)


def load(fn):
    with open(os.path.join(D, fn), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


SENT = load("sentences.csv")
NF = load("not-found.csv")
SRC = load("sources.csv")

HIT = [r for r in SENT if r["grade"]]
ZERO = [r for r in SENT if not r["grade"]]
GRADES = {}
for r in HIT:
    GRADES[r["grade"]] = GRADES.get(r["grade"], 0) + 1


def esc(s):
    return html.escape(s or "", quote=False)


def table(hdr, rows, keys):
    th = "".join(f"<th>{esc(h)}</th>" for h in hdr)
    body = []
    for i, r in enumerate(rows, 1):
        tds = []
        for k in keys:
            v = r.get(k, "")
            cls = ""
            if k == "grade" and v:
                cls = f' class="g g-{v}"'
            if k == "原句逐字":
                cls = ' class="q"'
            tds.append(f"<td{cls}>{esc(v) if v else '—'}</td>")
        body.append("<tr>" + "".join(tds) + "</tr>")
    return f'<div class="tw"><table><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


KPI = [
    ("12", "要补的格"),
    (str(len(HIT)), "成格"),
    (str(len(ZERO)), "仍为 0"),
    ("4", "来源条数"),
    ("0", "strict／publishable"),
]

kpi_html = "".join(
    f'<div class="kpi"><div class="n">{n}</div><div class="l">{esc(l)}</div></div>' for n, l in KPI)

sections = []

for r in SENT:
    r["结论"] = "成格（1 句）" if r["grade"] else "仍为 0"
    r["级display"] = r["grade"] if r["grade"] else "—"

sections.append(("一 · 12 格总表（成／0 一屏可判）", "按 master-parts.csv 的行序；「结论」列只写 成格 或 仍为 0，不写推测。",
                 table(["格号", "支系", "部件", "要补的轴", "结论", "级"],
                       SENT, ["cell_no", "branch", "部件", "要补的轴", "结论", "级display"])))

sections.append(("二 · 成格的 4 句（逐字，含命中要素与所缺）",
                 "四要素尺子：部位／材质／颜色／穿法。本任务允许「部位＋穿法」两要素成立即记，缺的要素必须在此表写清。",
                 table(["格号", "支系", "原句逐字", "来源", "级", "命中要素", "缺的要素"],
                       HIT, ["cell_no", "branch", "原句逐字", "source_id", "grade", "命中要素", "缺的要素"])))

sections.append(("二之二 · 抬级建议（仅建议，不改底册）",
                 "按 C-07 轴型规则判抬格，是协调方合并时的事；此表只给建议与理由。",
                 table(["格号", "支系", "级", "缺的要素", "可抬到哪级（建议）", "补充句（同源，不入引）"],
                       HIT, ["cell_no", "branch", "grade", "缺的要素", "可抬到哪级（建议，仅建议）", "补充句（同源，不入引）"])))

sections.append(("三 · 仍为 0 的 8 格：试过什么、为什么还是 0",
                 "检索式照录，未做的检索不写。",
                 table(["格号", "支系", "试过检索式", "试过站点", "为什么仍为 0"],
                       [r for r in NF if r["结论"] == "仍为 0"],
                       ["cell_no", "branch", "试过检索式（原文照录）", "试过站点", "为什么仍为 0"])))

sections.append(("四 · 来源清单", "「是否一手」指该页是否原始发布者；转载页另有备注。",
                 table(["号", "站点", "类型", "一手", "标题", "抓取日", "许可"],
                       SRC, ["source_id", "站点", "类型", "是否一手", "标题", "抓取日", "许可状态"])))

sec_html = []
for t, sub, tbl in sections:
    sec_html.append(f'<section><h2>{esc(t)}</h2><p class="sub">{esc(sub)}</p>{tbl}</section>')

HTML = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>R22 一句话专项 · 12 格</title>
<style>
:root{{--ink:#1c1a17;--dim:#6b655c;--line:#e2ddd3;--bg:#faf8f4;--accent:#8c3b2e}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.65 -apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif}}
.wrap{{max-width:1180px;margin:0 auto;padding:28px 20px 64px}}
header{{border-bottom:2px solid var(--ink);padding-bottom:14px;margin-bottom:22px}}
h1{{font-size:24px;line-height:1.35;margin:0 0 6px}}
.lede{{color:var(--dim);font-size:13.5px;margin:0}}
.kpis{{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:20px 0 26px}}
.kpi{{background:#fff;border:1px solid var(--line);border-radius:6px;padding:12px 10px}}
.kpi .n{{font-size:26px;font-weight:700;line-height:1.1}}
.kpi .l{{font-size:12px;color:var(--dim);margin-top:4px}}
section{{margin:0 0 34px}}
h2{{font-size:17px;margin:0 0 6px;padding-left:9px;border-left:4px solid var(--accent)}}
.sub{{color:var(--dim);font-size:13px;margin:0 0 10px}}
.tw{{overflow-x:auto;background:#fff;border:1px solid var(--line);border-radius:6px}}
table{{width:100%;border-collapse:collapse;font-size:12.5px}}
th,td{{padding:8px 9px;border-bottom:1px solid var(--line);vertical-align:top;
text-align:left;word-break:break-word;overflow-wrap:anywhere}}
th{{background:#f4f1ea;font-weight:600;white-space:nowrap;font-size:12px}}
tr:last-child td{{border-bottom:0}}
td:first-child,th:first-child{{white-space:nowrap}}
td.q{{min-width:220px;font-family:inherit}}
td.g{{white-space:nowrap;font-weight:700;text-align:center;width:44px}}
.g-B{{color:#1f5f3a}}.g-C{{color:#8a5a10}}
footer{{color:var(--dim);font-size:12px;border-top:1px solid var(--line);padding-top:12px}}
@media (max-width:640px){{
.wrap{{padding:18px 12px 44px}}
h1{{font-size:19px}}
.kpis{{grid-template-columns:repeat(2,1fr)}}
.kpi .n{{font-size:21px}}
table{{font-size:12px;min-width:640px}}
th,td{{padding:6px 7px}}
td.q{{min-width:200px}}
}}
</style></head><body><div class="wrap">
<header>
<h1>R22 一句话专项：12 个「只有名」格的可引句</h1>
<p class="lede">头帕缠法 7 格 ＋ 鞋履头形／底结构 5 格 ｜ 只出「句」，抬格由协调方按 C-07 判 ｜ 抓取日 2026-12-27 ｜ 数据源：sentences.csv、not-found.csv、sources.csv</p>
</header>
<div class="kpis">{kpi_html}</div>
{''.join(sec_html)}
<footer>本报告为离线单文件，无外部依赖。原句均为逐字摘录，未做改写；未取得的格一律记 0，不以邻支顶替、不以推断补形。</footer>
</div></body></html>
"""

with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write(HTML)
print("wrote report/index.html", len(HTML), "bytes")
print("hit", len(HIT), "zero", len(ZERO), "grades", GRADES)
