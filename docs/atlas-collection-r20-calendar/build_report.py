#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 月令日历离线报告生成器。

从同目录 CSV 直接生成单文件 HTML（无外部依赖、无 CDN、可离线打开）。
输出：build/atlas-collection-r20-calendar/report/index.html
用法：python3 build_report.py
"""
import csv, html, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / "docs" / "atlas-collection-r20-calendar"
OUT = ROOT / "build" / "atlas-collection-r20-calendar" / "report"
TITLE = "R20 月令日历 · 白族服饰的十二个月"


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
    cal = rows("calendar.csv")
    shift = rows("shift-nodes.csv")
    unc = rows("dates-uncertain.csv")
    dedup = rows("dedup-r19.csv")
    srcs = rows("sources.csv")

    shift_by_id = {s["shift_id"]: s for s in shift}
    def _to_day(r):
        b = r["lunar_date_basis"]
        return b.startswith("原文") and not any(k in b for k in ("不足", "只到月", "只记", "明言无固定日"))

    n_date_origin = sum(1 for r in cal if _to_day(r))
    n_month_only = sum(1 for r in cal if any(k in r["lunar_date_basis"] for k in ("不足", "只到月", "只记", "明言无固定日")))
    n_jieqi = sum(1 for r in cal if "节气" in r["lunar_date_basis"] and not any(k in r["lunar_date_basis"] for k in ("只到月", "只记")))
    n_var = sum(1 for r in cal if r["certainty"] != "确定")
    n_img_ref = sum(1 for r in cal if r["image_refs"] and r["image_refs"] != "—")
    n_shift_src = sum(1 for s in shift if "原文" in s["basis_type"])

    kpi = [
        ("日历条目", len(cal), "正月—十二月，逐节令一条"),
        ("换装节点", len(shift), f"原文直证 {n_shift_src} · 纯气候推断 {len(shift) - n_shift_src}"),
        ("农历日期原文写到日", n_date_origin,
         f"另 {n_month_only} 条只到月／无固定日 · {n_jieqi} 条为节气日"),
        ("日期不确定单列", len(unc), "只记月／无固定日／各村不一／异说"),
    ]
    kpi_html = "".join(
        f'<div class="kpi"><div class="k">{esc(k)}</div><div class="v">{v}</div><div class="d">{esc(d)}</div></div>'
        for k, v, d in kpi)

    months = []
    for m in range(1, 13):
        items = [r for r in cal if int(r["month_no"]) == m]
        if not items:
            continue
        label = items[0]["month_label"]
        cards = []
        for r in items:
            badge = ""
            if r["shift_id"]:
                s = shift_by_id.get(r["shift_id"], {})
                badge = f'<span class="badge">换装 · {esc(s.get("node_name", r["shift_id"]))}</span>'
            cert = "" if r["certainty"] == "确定" else f'<span class="cert">{esc(r["certainty"])}</span>'
            cards.append(
                f'<article class="ev"><header class="evhead"><b>{esc(r["festival"])}</b>{badge}{cert}</header>'
                f'<div class="date">{esc(r["lunar_date"])}｜2026 公历 {esc(r["solar_2026"])}</div>'
                f'<p class="dress">{esc(r["dress_points"])}</p>'
                f'<p class="loc">地点：{esc(r["locality"])}<span class="meta">（{esc(r["locality_admin"])}）</span></p>'
                f'<blockquote>{esc(r["source_quote"])}<span class="meta">{esc(r["source_id"])}</span></blockquote>'
                f'<p class="meta">影像 {esc(r["image_refs"]) or "—"}{"｜" + esc(r["note"]) if r["note"] else ""}</p>'
                f'</article>')
        months.append(f'<div class="month"><h3>{m:02d} · {esc(label)}<span class="cnt">{len(items)} 条</span></h3>{"".join(cards)}</div>')

    shift_cards = []
    for s in shift:
        shift_cards.append(
            f'<article class="shift"><header><b>{esc(s["shift_id"])} · {esc(s["node_name"])}</b>'
            f'<span class="badge">{esc(s["basis_type"])}</span></header>'
            f'<p class="flow"><span>{esc(s["from_state"])}</span><i>→</i><span>{esc(s["to_state"])}</span></p>'
            f'<p>{esc(s["change_desc"])}</p>'
            f'<blockquote>{esc(s["source_quote"])}<span class="meta">{esc(s["source_id"])}</span></blockquote>'
            f'<p class="meta">对应条目 {esc(s["calendar_entries"])}｜影像 {esc(s["image_refs"])}｜{esc(s["confidence_note"])}</p>'
            f'</article>')

    cal_rows = [{
        "月份": f'{r["month_no"]}·{r["month_label"]}', "节令": r["festival"],
        "农历日期": r["lunar_date"], "2026 公历": r["solar_2026"],
        "地点": r["locality"], "着装要点": r["dress_points"],
        "影像": r["image_refs"], "换装": r["shift_id"], "确定性": r["certainty"],
    } for r in cal]

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(TITLE)}</title>
<style>
:root{{--ink:#1b2430;--sub:#5b6775;--line:#dfe4ea;--bg:#f7f8fa;--acc:#1d4f8c;--warm:#b4442c;--leaf:#2f6b4f}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}}
header.top{{background:#12233b;color:#fff;padding:28px 20px 22px}}
.wrap{{max-width:1180px;margin:0 auto}}
header.top h1{{margin:0 0 6px;font-size:22px;letter-spacing:.5px}}
header.top p{{margin:0;color:#a9bdd6;font-size:13px}}
main{{max-width:1180px;margin:0 auto;padding:18px 20px 60px}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0 6px}}
.kpi{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px}}
.kpi .k{{font-size:12px;color:var(--sub);letter-spacing:.5px}}
.kpi .v{{font-size:30px;font-weight:700;color:var(--acc);line-height:1.2}}
.kpi .d{{font-size:12px;color:var(--sub);margin-top:4px}}
section{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:18px 18px 10px;margin:16px 0}}
h2{{font-size:16px;margin:4px 0 12px;padding-left:10px;border-left:3px solid var(--acc)}}
h3{{font-size:14px;margin:16px 0 8px;color:var(--acc)}}
.months{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;align-items:start}}
.month{{border:1px solid var(--line);border-radius:10px;padding:10px 12px;background:#fcfdfe}}
.month h3{{margin:2px 0 8px;display:flex;justify-content:space-between;align-items:baseline}}
.cnt{{font-size:11px;color:var(--sub);font-weight:400}}
.ev{{border-top:1px dashed var(--line);padding:9px 0 4px}}
.ev:first-of-type{{border-top:0}}
.evhead{{display:flex;flex-wrap:wrap;gap:6px;align-items:baseline;font-size:13.5px}}
.badge{{background:#e8f0ea;color:var(--leaf);border:1px solid #cfe0d5;border-radius:999px;font-size:11px;padding:1px 8px;font-weight:400}}
.cert{{background:#fdf1ee;color:var(--warm);border:1px solid #f2d7d0;border-radius:999px;font-size:11px;padding:1px 8px;font-weight:400}}
.date{{font-size:12px;color:var(--sub);margin:3px 0 4px}}
.dress{{margin:0 0 4px;font-size:13px}}
.loc{{margin:0;font-size:12px;color:var(--sub)}}
blockquote{{margin:6px 0;padding:6px 10px;border-left:2px solid #cfd8e3;background:#f7f9fb;font-size:12px;color:#3c4653}}
.meta{{display:block;color:var(--sub);font-size:11px;margin-top:2px}}
.shift{{border:1px solid var(--line);border-left:3px solid var(--leaf);border-radius:8px;padding:10px 14px;margin:0 0 10px;background:#fcfdfc}}
.shift header{{display:flex;flex-wrap:wrap;gap:8px;align-items:baseline}}
.flow{{display:flex;align-items:center;gap:8px;font-size:12px;color:var(--sub);margin:6px 0}}
.flow span{{background:#eef2f7;border-radius:6px;padding:2px 8px;color:var(--ink)}}
.flow i{{font-style:normal;color:var(--acc)}}
.tw{{overflow-x:auto;-webkit-overflow-scrolling:touch}}
table{{border-collapse:collapse;width:100%;font-size:12.5px;table-layout:fixed}}
th,td{{border-bottom:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top;word-break:break-word;overflow-wrap:anywhere}}
th{{background:#f1f4f8;font-weight:600}}
.meta-block{{font-size:13px;color:var(--sub)}}
.warn{{border-left:3px solid var(--warm);background:#fdf6f4;padding:10px 14px;border-radius:6px;font-size:13px;color:#6b3a30}}
footer{{color:var(--sub);font-size:12px;text-align:center;padding:8px 0 0}}
@media (max-width:1024px){{.months{{grid-template-columns:repeat(2,1fr)}}}}
@media (max-width:720px){{
 .months{{grid-template-columns:1fr}}
 table,tbody,tr,td{{display:block;width:100%}}
 thead{{display:none}}
 table{{table-layout:auto}}
 tr{{border:1px solid var(--line);border-radius:8px;margin:0 0 10px;padding:6px 8px;background:#fff}}
 td{{display:block;border:0;padding:3px 2px;font-size:13px;line-height:1.45}}
 td::before{{content:attr(data-label);display:block;color:var(--sub);font-size:11px;letter-spacing:.4px;margin-bottom:0}}
 .kpis{{grid-template-columns:repeat(2,1fr)}}
 header.top{{padding:20px 14px 16px}} header.top h1{{font-size:18px}}
 main{{padding:12px 12px 40px}}
 section{{padding:14px 12px 8px}}
 .month{{padding:10px 10px}}
}}
</style></head><body>
<header class="top"><div class="wrap">
<h1>{esc(TITLE)}</h1>
<p>编成日 2026-12-26 · 只做时间与着装的对应 · 影像不重计（r19 70 幅另账）· strict / publishable = 0 · internal-only</p>
</div></header>
<main>
<div class="kpis">{kpi_html}</div>

<section>
<h2>怎么读这张年历</h2>
<p class="meta-block">每一节令给七件事：农历日期（<b>只有原文写明才写</b>）、近三年公历、地点（<b>只有原文点名的县乡村才下村</b>）、当日着装要点、原文依据、影像编号、是否换装节点。农历日期与公历对应由 <code>lunardate</code>／<code>sxtwl</code> 离线重算，未手写。</p>
<div class="warn">凡原文只写「某月」未写日、或各族各村的节期本就不统一的，一律不补日期，另入「日期不确定」一栏（{len(unc)} 条）。换装节点中标注「气候推断」者，是据气温与原文节名推的，不是原文直证——文中已逐条标明。</div>
</section>

<section><h2>十二个月（{len(cal)} 条）</h2><div class="months">{"".join(months)}</div></section>

<section><h2>换装节点（{len(shift)}）</h2>{"".join(shift_cards)}</section>

<section><h2>日期不确定（{len(unc)} 条）</h2>
{table([{"编号":u["id"],"节令":u["item"],"月":u["month_no"],"类型":u["kind"],"为什么不定":u["why"],"原文":u["source_quote"],"来源":u["source_id"],"条目":u["calendar_entry"]} for u in unc], ["编号","节令","月","类型","为什么不定","原文","来源","条目"])}
</section>

<section><h2>与 r19 去重（不重计影像）</h2>
{table([{"日历条目":d["calendar_entry"],"r19 节点":d["r19_node"],"r19 幅数":d["r19_images"],"处理":d["handling"]} for d in dedup], ["日历条目","r19 节点","r19 幅数","处理"])}
</section>

<section><h2>全表（{len(cal)} 条）</h2>
{table(cal_rows, ["月份","节令","农历日期","2026 公历","地点","着装要点","影像","换装","确定性"])}
<p class="meta-block">（农历日期依据、原文、来源编号、2024／2025 公历，见上方月份卡与 <code>calendar.csv</code>；此处只作横向对照。）</p>
</section>

<section><h2>来源台账（{len(srcs)}）</h2>
{table([{"编号":s["source_id"],"来源":s["name"],"发布方":s["publisher"],"日期":s["published"],"级别":s["grade"],"地址":s["url"],"状态":s["status"]} for s in srcs], ["编号","来源","发布方","日期","级别","地址","状态"])}
</section>

<footer>离线报告 · 由 build_report.py 从五张 CSV 生成 · 仅内部研究使用 · 不推送、不转载、不商用</footer>
</main></body></html>
"""
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(doc, encoding="utf-8")
    print(OUT / "index.html")


if __name__ == "__main__":
    main()
