#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 verify/report.html（离线自包含）与 verify/linkcheck.csv（逐条 curl 复测）。

用法：
    python3 verify/build_report.py --links   # 只跑链接复测
    python3 verify/build_report.py           # 复测 + 生成报告
"""
import csv
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def linkcheck():
    rows = read("sources.csv")
    out = []
    for r in rows:
        url = r["url"]
        try:
            cp = subprocess.run(
                ["curl", "-s", "-o", "/dev/null", "-L", "-m", "45",
                 "-w", "%{http_code}", "-H", f"User-Agent: {UA}", url],
                capture_output=True, text=True, timeout=60)
            code = cp.stdout.strip() or "000"
        except Exception:
            code = "000"
        out.append([r["source_id"], code, r["grade"], url])
        print(r["source_id"], code)
    with open(os.path.join(HERE, "linkcheck.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["source_id", "http_code", "grade", "url"])
        w.writerows(out)
    return out


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def table(headers, rows, cls=""):
    h = "".join(f"<th>{esc(x)}</th>" for x in headers)
    body = ""
    for r in rows:
        body += "<tr>" + "".join(f"<td>{esc(str(c))}</td>" for c in r) + "</tr>"
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table>'


def build():
    chain = read("chain.csv")
    prices = read("prices.csv")
    tickets = read("tickets.csv")
    subs = read("substitution.csv")
    srcs = read("sources.csv")
    rev = read("review.csv")
    lcpath = os.path.join(HERE, "linkcheck.csv")
    lc = []
    if os.path.exists(lcpath):
        with open(lcpath, encoding="utf-8") as f:
            lc = list(csv.DictReader(f))
    ok = sum(1 for x in lc if x["http_code"].startswith("2"))
    bad = [x["source_id"] for x in lc if not x["http_code"].startswith("2")]

    stage_order = ["布料来源", "供给制度", "流通", "染整", "缝制", "变与不变"]
    sections = ""
    for st in stage_order:
        rows = [c for c in chain if c["stage"] == st]
        if not rows:
            continue
        sections += f"<h3>{esc(st)} <span class='n'>{len(rows)}</span></h3>"
        sections += '<div class="scroll">' + table(
            ["编号", "环节", "时间", "地点", "原文", "出处", "级"],
            [[c["chain_id"], c["step"], f'{c["period_from"]}—{c["period_to"]}',
              f'{c["place_text"]}（{c["county"]}）', c["quote"],
              f'{c["source_id"]} · {c["locator"]}', c["evidence_grade"]] for c in rows]) + '</div>'

    p_rows = [[p["price_id"], p["kind"], p["item"], p["price_text"], p["unit_basis"],
               p["year"], p["place"], p["source_id"] + " · " + p["locator"], p["evidence_grade"]]
              for p in prices]
    t_rows = [[t["ticket_id"], t["region"], t["period_from"], t["quota_text"], t["per_capita"],
               t["source_id"], t["evidence_grade"]] for t in tickets]
    s_rows = [[s["sub_id"], s["from_item"], s["to_item"], s["dimension"], s["when_text"],
               s["where_text"], s["source_id"], s["evidence_grade"]] for s in subs]
    src_rows = [[s["source_id"], s["name"], s["type"], s["grade"], s["status"]]
                for s in srcs]

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>R20 制作链 · 交付核对报告</title>
<style>
  :root {{ --ink:#1c1c1e; --mute:#6b6b70; --line:#e3e1dc; --bg:#faf8f4; --accent:#7a4b2a; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
         font:15px/1.7 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif; }}
  .wrap {{ max-width:1100px; margin:0 auto; padding:32px 20px 64px; }}
  h1 {{ font-size:24px; margin:0 0 6px; letter-spacing:.5px; }}
  h2 {{ font-size:17px; margin:34px 0 10px; padding-left:10px; border-left:3px solid var(--accent); }}
  h3 {{ font-size:15px; margin:22px 0 8px; color:var(--accent); }}
  .n {{ display:inline-block; min-width:22px; padding:0 6px; margin-left:6px;
        background:#efe7db; color:var(--accent); border-radius:10px; font-size:12px;
        font-weight:400; text-align:center; }}
  p.lead {{ color:var(--mute); margin:0 0 4px; }}
  .cards {{ display:flex; flex-wrap:wrap; gap:10px; margin:16px 0 4px; }}
  .card {{ flex:1 1 150px; background:#fff; border:1px solid var(--line); border-radius:10px;
           padding:12px 14px; }}
  .card b {{ display:block; font-size:22px; line-height:1.2; }}
  .card span {{ color:var(--mute); font-size:12px; }}
  table {{ width:100%; border-collapse:collapse; background:#fff; font-size:13px;
           border:1px solid var(--line); margin-bottom:10px; }}
  th,td {{ text-align:left; vertical-align:top; padding:7px 9px; border-bottom:1px solid var(--line); }}
  th {{ background:#f2ece2; font-weight:600; font-size:12px; color:#4a4a4e; }}
  tr:last-child td {{ border-bottom:none; }}
  .scroll {{ overflow-x:auto; -webkit-overflow-scrolling:touch; }}
  .warn {{ background:#fff6e8; border:1px solid #ecd9b8; border-radius:10px; padding:12px 14px;
           font-size:13px; }}
  ul {{ padding-left:20px; }}
  code {{ background:#efe7db; padding:1px 4px; border-radius:3px; font-size:12px; }}
  @media (max-width:600px) {{
    .wrap {{ padding:20px 12px 48px; }}
    h1 {{ font-size:20px; }}
    table {{ font-size:12px; }}
    th,td {{ padding:6px; }}
    .scroll table {{ min-width:680px; }}
    .card {{ flex:1 1 44%; }}
  }}
</style></head><body><div class="wrap">
<h1>R20 制作链 · 交付核对报告</h1>
<p class="lead">docs/atlas-texts-r20-production-chain · 2026-12-26 · 净新记录，strict 与 publishable 均为 0</p>

<div class="cards">
  <div class="card"><b>{len(chain)}</b><span>chain 制作链条目</span></div>
  <div class="card"><b>{len(prices)}</b><span>prices 价格/工价</span></div>
  <div class="card"><b>{len(tickets)}</b><span>tickets 布票与定量</span></div>
  <div class="card"><b>{len(subs)}</b><span>substitution 替代</span></div>
  <div class="card"><b>{len(srcs)}</b><span>sources 来源</span></div>
  <div class="card"><b>{len(rev)}</b><span>review 对账行</span></div>
  <div class="card"><b>{ok}/{len(lc)}</b><span>链接直取成功</span></div>
</div>

<h2>一、制作链（chain.csv）</h2>
{sections}

<h2>二、价格与工价（prices.csv）</h2>
<div class="scroll">{table(["编号","类别","项目","原文数字","计价基准","年份","地点","出处","级"], p_rows)}</div>

<h2>三、布票与定量（tickets.csv）</h2>
<div class="scroll">{table(["编号","地区","起始","定量原文","人均","出处","级"], t_rows)}</div>

<h2>四、工艺替代（substitution.csv）</h2>
<div class="scroll">{table(["编号","被替代","替代者","维度","时间","地点","出处","级"], s_rows)}</div>

<h2>五、来源台账（sources.csv）</h2>
<div class="scroll">{table(["编号","名称","类型","级","直取状态"], src_rows)}</div>

<h2>六、链接复测</h2>
<div class="warn">
共 {len(lc)} 条，HTTP 2xx {ok} 条；未通过：{esc("、".join(bad)) if bad else "无"}。<br>
其中 <code>S37</code>/<code>S38</code>/<code>S40</code> 为云南省数字方志馆 SPA 阅读器，<code>curl</code> 返回 404，本轮仅取到目录，未引其任何数字；<code>S22</code> 为 468 反爬，<code>S17</code> 本机不可达，二者引文取自检索快照，已在 review.csv 裁决为 keep-pending。
</div>
</div></body></html>
"""
    path = os.path.join(HERE, "report.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print("report.html:", len(html), "bytes")


if __name__ == "__main__":
    if "--links" in sys.argv:
        linkcheck()
    else:
        if not os.path.exists(os.path.join(HERE, "linkcheck.csv")):
            linkcheck()
        build()
