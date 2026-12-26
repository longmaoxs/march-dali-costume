# -*- coding: utf-8 -*-
"""把 4 张 CSV 渲染成 report/index.html（1280 / 390 双视口验收）。"""
import csv
import html
import os

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "report")
os.makedirs(OUT, exist_ok=True)

SECTIONS = [
    ("ruler-sources.csv", "一 · 尺制原文（31 条）", "src_id",
     [("category", "类"), ("title", "标题"), ("issuer", "发出者"), ("source_date", "年代"),
      ("region", "地域"), ("doc_type", "文档次"), ("quote_verbatim", "原文"),
      ("chi_stated", "原文所给尺值"), ("locator", "出处位置"), ("evidence_grade", "档")]),
    ("ruler-table.csv", "二 · 折算依据表（17 种尺制）", "ruler_id",
     [("name", "尺制"), ("alias", "别名"), ("y0", "起"), ("y1", "止"), ("region", "适用地域"),
      ("cm", "cm/尺"), ("tier", "档"), ("applies", "可用于哪些原文"), ("usable", "可折条件"),
      ("evidence_grade", "级")]),
    ("recount.csv", "三 · 全库回算（30 条）", "rc_id",
     [("item_id", "原条目"), ("part", "部位"), ("branch_scope", "支系"), ("place", "地点"),
      ("orig_value", "原文值"), ("orig_unit", "原单位"), ("ruler_class", "类"),
      ("conv_lo_cm", "下限 cm"), ("conv_hi_cm", "上限 cm"), ("conv_width_cm", "宽"),
      ("conv_formula", "算式"), ("prior_status", "原判"), ("now_status", "现判")]),
    ("by-branch.csv", "四 · 逐支系收益（9 行）", "branch",
     [("branch", "支系"), ("cells_after", "救回格"), ("parts", "部位·原文"), ("items", "条目"),
      ("status", "状态"), ("need", "还缺什么")]),
]

COUNTS = {}
for fn, *_ in SECTIONS:
    with open(os.path.join(D, fn), encoding="utf-8-sig") as f:
        COUNTS[fn] = len(list(csv.DictReader(f)))


def esc(s):
    return html.escape(str(s or ""))


def table(fn, fields):
    with open(os.path.join(D, fn), encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    th = "".join("<th>%s</th>" % esc(lab) for _, lab in fields)
    body = []
    for r in rows:
        cls = ""
        if "ruler_class" in r:
            cls = " class=cls-%s" % esc(r["ruler_class"])
        tds = "".join("<td>%s</td>" % esc(r.get(k, "")) for k, _ in fields)
        body.append("<tr%s>%s</tr>" % (cls, tds))
    return "<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (th, "".join(body))


CARDS = [
    ("31", "条尺制原文", "有效 30 条 ＋ 未获记录 1 条"),
    ("17", "种尺制", "官定 4 · 本地 3 · 行业 5 · 民间/匠作 3"),
    ("30", "条全库回算", "A 1 · B 21 · C 8"),
    ("9", "个部件格救回", "6 个支系受益"),
    ("0", "strict / publishable", "只用 evidence_grade"),
]

CSS = """
:root{--ink:#1b1b1b;--mute:#6b6b6b;--line:#dcd6cc;--bg:#fbf9f5;--acc:#8c2f24;--acc2:#2f5d50}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.7 "Songti SC","Source Han Serif SC",Georgia,serif;}
.wrap{max-width:1180px;margin:0 auto;padding:40px 28px 72px}
h1{font-size:30px;margin:0 0 6px;letter-spacing:.02em}
.sub{color:var(--mute);font-size:13px;margin-bottom:26px}
.lede{font-size:16px;border-left:3px solid var(--acc);padding:10px 0 10px 14px;margin:22px 0 30px}
.cards{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:34px}
.card{flex:1 1 178px;background:#fff;border:1px solid var(--line);padding:14px 16px;border-radius:4px}
.card b{display:block;font-size:26px;color:var(--acc);line-height:1.2}
.card span{font-size:12px;color:var(--mute)}
h2{font-size:19px;margin:38px 0 8px;padding-bottom:6px;border-bottom:1px solid var(--line)}
.note{color:var(--mute);font-size:12.5px;margin:0 0 12px}
table{width:100%;border-collapse:collapse;background:#fff;font-size:12.5px;font-family:-apple-system,"Helvetica Neue",Arial,sans-serif}
thead th{background:#f2eee6;text-align:left;padding:8px 9px;border-bottom:1px solid var(--line);font-weight:600;white-space:nowrap}
td{padding:7px 9px;border-bottom:1px solid #eee9e0;vertical-align:top}
tr.cls-A td:first-child{box-shadow:inset 3px 0 0 var(--acc2)}
tr.cls-B td:first-child{box-shadow:inset 3px 0 0 #c9902a}
tr.cls-C td:first-child{box-shadow:inset 3px 0 0 #999}
td:nth-child(7),td:nth-child(8){max-width:420px}
.foot{margin-top:44px;color:var(--mute);font-size:12px;border-top:1px solid var(--line);padding-top:14px}
@media(max-width:760px){
 .wrap{padding:24px 14px 56px}
 h1{font-size:22px}
 .lede{font-size:14.5px}
 table{display:block;overflow-x:auto;white-space:nowrap}
 td:nth-child(7),td:nth-child(8){max-width:260px;white-space:normal}
}
"""

HTML = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>尺制专档 v1 · atlas-unit-ruler-v1</title><style>%s</style></head><body><div class="wrap">
<h1>尺制专档 v1</h1>
<div class="sub">atlas-unit-ruler-v1 · 2026-12-26 · 判据②的单位前置件 · 全库 %d 行数据</div>
<div class="lede">全库 30 条带尺数的原文里，<b>1 条可折单值</b>、<b>21 条只能给区间</b>、<b>8 条一律不折</b>；
由此救回 <b>9 个部件格</b>、覆盖 <b>6 个支系</b>。<b>没有一条白族服饰尺数是 A 类</b>——判据②能改善的上限是区间，不是精确值。</div>
<div class="cards">%s</div>
%s
<div class="foot">档位：全部 strict=0、publishable=0，只使用 evidence_grade。区间一律“下限最短尺、上限最长尺，不取中值”；
任何折算结果均与原值原单位同列。数据源：ruler-sources.csv / ruler-table.csv / recount.csv / by-branch.csv。</div>
</div></body></html>"""


def main():
    cards = "".join('<div class="card"><b>%s</b><span>%s</span><em style="font-style:normal;display:block;font-size:12px;color:#8a8a8a">%s</em></div>'
                    % (esc(a), esc(b), esc(c)) for a, b, c in CARDS)
    secs = []
    for fn, title, _key, fields in SECTIONS:
        secs.append('<h2>%s</h2>' % esc(title))
        if fn == "recount.csv":
            secs.append('<p class="note">类：A＝可折单值；B＝只能给区间（按年代选池 P_old/P_new）；C＝一律不折。左缘色条对应三类。</p>')
        secs.append(table(fn, fields))
    path = os.path.join(OUT, "index.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(HTML % (CSS, sum(COUNTS.values()), cards, "\n".join(secs)))
    print("wrote", path, COUNTS)


if __name__ == "__main__":
    main()
