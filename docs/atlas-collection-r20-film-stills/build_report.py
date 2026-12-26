#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 影像采集离线报告生成器。

从同目录五张 CSV 直接生成单文件 HTML（无外部依赖、无 CDN、可离线打开）。
输出：build/atlas-collection-r20-film-stills/report/index.html
用法：python3 build_report.py
"""
import csv, html, os, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # atlas-r20-film/
SRC = ROOT / "docs" / "atlas-collection-r20-film-stills"
OUT = ROOT / "build" / "atlas-collection-r20-film-stills" / "report"
TITLE = "R20 影像采集 · 白族服饰的动作与层次"

def rows(name):
    p = SRC / name
    if not p.exists():
        return []
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def esc(v):
    return html.escape(str(v or ""))

def table(data, cols, cls=""):
    if not data:
        return '<p class="empty">（无记录）</p>'
    head = "".join(f"<th>{esc(c)}</th>" for c in cols)
    body = []
    for r in data:
        tds = "".join(f'<td data-label="{esc(c)}">{esc(r.get(c))}</td>' for c in cols)
        body.append(f"<tr>{tds}</tr>")
    return f'<div class="tw"><table class="{cls}"><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'

def main():
    films, stills, actions = rows("films.csv"), rows("stills.csv"), rows("actions.csv")
    sources, review = rows("sources.csv"), rows("review.csv")
    n_frame = sum(1 for s in stills if s.get("frame_confirmed") == "yes")
    n_old = sum(1 for f in films if (f.get("year") or "9999") < "2000")
    n_action_grade = {g: sum(1 for a in actions if a.get("evidence_grade") == g) for g in "ABC"}

    kpi = [
        ("影片条目", len(films), "央视 14 · 州融媒 11 · B站 2 · 云南广电 1 · 腾讯 1"),
        ("画面记录", len(stills), f"画面已核 {n_frame} · 待播放核 {len(stills) - n_frame}"),
        ("动作步骤", len(actions), f"画面支撑 A {n_action_grade['A']} · 混合 B {n_action_grade['B']} · 仅文献 C {n_action_grade['C']}"),
        ("老影像（20 世纪活动影像）", n_old, "1959×2 · 1985×1；另 1 条 2012 年纪录片以 1930 年代照片为主"),
    ]
    kpi_html = "".join(
        f'<div class="kpi"><div class="k">{esc(k)}</div><div class="v">{v}</div><div class="d">{esc(d)}</div></div>'
        for k, v, d in kpi)

    action_groups = {}
    for a in actions:
        action_groups.setdefault(a["action_type"], []).append(a)
    ag_html = []
    for t, items in action_groups.items():
        lis = "".join(
            f'<li><b>{esc(i["step_no"])}.</b> {esc(i["step_desc"])}'
            f'<span class="meta">时间点 {esc(i["tc"])} · 依据 {esc(i["basis"])} · {esc(i["evidence_grade"])}'
            f'{"｜" + esc(i["note"]) if i["note"] else ""}</span></li>'
            for i in sorted(items, key=lambda x: int(x["step_no"]))
        )
        ag_html.append(f'<h3>{esc(t)}</h3><ul class="steps">{lis}</ul>')

    film_rows = [{
        "片名": f["title"], "出品/栏目": f["series"], "发布": f["publish_date"],
        "主题": f["topic"], "地址": f["url"], "评级": f["evidence_grade"], "备注": f["note"],
    } for f in films]

    still_rows = [{
        "编号": s["still_id"], "影片": s["film_id"], "时间点": s["tc"],
        "画面已核": s["frame_confirmed"], "画面": s["shot_desc"],
        "服饰构件": s["dress_elements"], "动作": s["action"], "评级": s["evidence_grade"],
    } for s in stills]

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(TITLE)}</title>
<style>
:root{{--ink:#1b2430;--sub:#5b6775;--line:#dfe4ea;--bg:#f7f8fa;--acc:#1d4f8c;--warm:#b4442c}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}}
header{{background:#12233b;color:#fff;padding:28px 20px 22px}}
.wrap{{max-width:1180px;margin:0 auto}}
header h1{{margin:0 0 6px;font-size:22px;letter-spacing:.5px}}
header p{{margin:0;color:#a9bdd6;font-size:13px}}
main{{max-width:1180px;margin:0 auto;padding:18px 20px 60px}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0 6px}}
.kpi{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px}}
.kpi .k{{font-size:12px;color:var(--sub);letter-spacing:.5px}}
.kpi .v{{font-size:30px;font-weight:700;color:var(--acc);line-height:1.2}}
.kpi .d{{font-size:12px;color:var(--sub);margin-top:4px}}
section{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:18px 18px 10px;margin:16px 0}}
h2{{font-size:16px;margin:4px 0 12px;padding-left:10px;border-left:3px solid var(--acc)}}
h3{{font-size:14px;margin:16px 0 6px;color:var(--acc)}}
.tw{{overflow-x:auto;-webkit-overflow-scrolling:touch}}
table{{border-collapse:collapse;width:100%;font-size:13px;table-layout:fixed}}
th,td{{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top;word-break:break-word;overflow-wrap:anywhere}}
th{{background:#f1f4f8;font-weight:600;white-space:normal}}
ul.steps{{margin:6px 0 10px;padding-left:0;list-style:none}}
ul.steps li{{margin:6px 0;padding-left:2px}}
.meta{{display:block;color:var(--sub);font-size:12px;margin-top:2px}}
.warn{{border-left:3px solid var(--warm);background:#fdf6f4;padding:10px 14px;border-radius:6px;font-size:13px;color:#6b3a30}}
footer{{color:var(--sub);font-size:12px;text-align:center;padding:8px 0 0}}
@media (max-width:720px){{
 table,tbody,tr,td{{display:block;width:100%}}
 thead{{display:none}}
 table{{table-layout:auto}}
 tr{{border:1px solid var(--line);border-radius:8px;margin:0 0 10px;padding:6px 8px;background:#fff}}
 td{{display:block;border:0;padding:4px 2px;font-size:13px}}
 td::before{{content:attr(data-label);display:block;color:var(--sub);font-size:11px;letter-spacing:.4px;margin-bottom:1px}}
 .kpis{{grid-template-columns:repeat(2,1fr)}}
 header{{padding:20px 14px 16px}} header h1{{font-size:18px}}
 main{{padding:12px 12px 40px}}
 section{{padding:14px 12px 8px}}
 table{{font-size:12px}}
 th,td{{padding:6px 8px}}
}}
</style></head><body>
<header><div class="wrap">
<h1>{esc(TITLE)}</h1>
<p>采集日 2026-12-26 · 只收公开可访问影像 · 不下载、不转录、不推送 · strict / publishable = 0</p>
</div></header>
<main>
<div class="kpis">{kpi_html}</div>
<section><h2>说明：时间点怎么读</h2>
<p><code>cover-frame</code> 指站方随视频发布的封面帧／缩略帧——可核，但不是片内秒数；<code>unknown</code> 指片内时间点未核，画面依据节目简介或标题推定。本轮未播放任何视频，表中<strong>没有虚构秒数</strong>。</p>
<div class="warn">围腰系法、背被（裹背）背法两组步骤目前只有文字依据（grade C），公开视频未定位到；抖音／视频号上的融媒短视频因缺少稳定可核地址，一律未入册。</div>
</section>
<section><h2>影片条目（{len(films)}）</h2>{table(film_rows, ["片名","出品/栏目","发布","主题","评级","地址","备注"])}</section>
<section><h2>动作分解（{len(actions)} 步）</h2>{"".join(ag_html)}</section>
<section><h2>画面记录（{len(stills)}）</h2>{table(still_rows, ["编号","影片","时间点","画面已核","画面","服饰构件","动作","评级"])}</section>
<section><h2>来源台账（{len(sources)}）</h2>{table([{"编号":s["source_id"],"来源":s["name"],"发布方":s["publisher"],"日期":s["published"],"地址":s["url"],"用途":s["used_for"]} for s in sources], ["编号","来源","发布方","日期","地址","用途"])}</section>
<section><h2>复核（{len(review)}）</h2>{table([{"编号":r["review_id"],"对象":r["target_id"],"地址有效":r["url_ok"],"画面":r["frame_ok"],"时间点":r["tc_ok"],"结论":r["verdict"],"问题":r["issue"]} for r in review], ["编号","对象","地址有效","画面","时间点","结论","问题"])}</section>
<footer>离线报告 · 由 build_report.py 从五张 CSV 生成 · 仅内部研究使用</footer>
</main></body></html>
"""
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(doc, encoding="utf-8")
    print(OUT / "index.html")

if __name__ == "__main__":
    main()
