#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 R18 离线报告（单页 + 本地缩图），供 1280/390 双视口验收。"""
import csv
import json
from collections import Counter
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BUILD = REPO.parent / "atlas-evidence-index" / "build" / "atlas-collection-r18-eyuan-hills"
OUT = BUILD / "offline-report"
THUMB = OUT / "thumbs"

CSS = """
:root{--ink:#1c1c1e;--sub:#5b5f66;--line:#e3e5e9;--brand:#8a2f2f;--bg:#faf9f7}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.65 -apple-system,"PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:36px 28px 64px}
h1{font-size:26px;line-height:1.35;margin:0 0 6px}
.sub{color:var(--sub);font-size:13.5px;margin:0 0 22px}
.cards{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin:22px 0 30px}
.card{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.card b{display:block;font-size:26px;line-height:1.2;color:var(--brand)}
.card span{overflow-wrap:anywhere}
.card span{font-size:12.5px;color:var(--sub)}
h2{font-size:17px;margin:32px 0 10px;padding-bottom:7px;border-bottom:1px solid var(--line)}
p{margin:8px 0}
table{width:100%;border-collapse:collapse;table-layout:fixed;font-size:13px;background:#fff}
th,td{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top;
 overflow-wrap:anywhere}
th{background:#f2f0ec;font-weight:600}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
figure{margin:0;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden}
figure img{width:100%;height:150px;object-fit:cover;display:block;background:#eee}
figcaption{padding:8px 9px;font-size:12px;line-height:1.5;color:var(--sub)}
figcaption b{display:block;color:var(--ink);font-size:12.5px;margin-bottom:2px}
.gA{border-left:3px solid #2f7a4f}.gB{border-left:3px solid #b8860b}.gC{border-left:3px solid #8a8f98}
.note{background:#fff;border:1px solid var(--line);border-left:3px solid var(--brand);
 border-radius:8px;padding:12px 14px;font-size:13px;color:var(--sub)}
ul{margin:8px 0 8px 20px;padding:0}li{margin:4px 0}
@media (max-width:640px){
 .wrap{padding:22px 14px 48px}
 h1{font-size:20px;overflow-wrap:anywhere}
 .sub{overflow-wrap:anywhere}
 .cards{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}
 .card{padding:11px 12px}
 .card b{font-size:21px}
 .card span{font-size:11.5px}
 .grid{grid-template-columns:1fr}
 table{font-size:11.5px}
 th,td{padding:5px 6px}
}
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    THUMB.mkdir(exist_ok=True)
    ev = list(csv.DictReader(open(HERE / "evidence.csv", encoding="utf-8-sig")))
    cov = list(csv.DictReader(open(HERE / "coverage.csv", encoding="utf-8-sig")))
    gap = list(csv.DictReader(open(HERE / "gap-fill-report.csv", encoding="utf-8-sig")))
    grades = Counter(r["evidence_grade"] for r in ev)
    ded = list(csv.DictReader(open(HERE / "dedup.csv", encoding="utf-8-sig")))
    dup_n = sum(1 for d in ded if d["admitted"] == "no")
    zero_n = sum(1 for g in gap if g["status"] == "still_zero")
    villages = {r["locality"].split("|")[2] for r in ev if r["locality"].split("|")[2] != "未注"}
    towns = Counter(r["locality"].split("|")[1] for r in ev)
    occ = Counter()
    for r in ev:
        for o in r["occasion"].split("/"):
            occ[o] += 1

    figs = []
    for r in ev:
        src = HERE / r["local_path"]
        dst = THUMB / (r["record_id"] + ".jpg")
        im = Image.open(src).convert("RGB")
        im.thumbnail((560, 560))
        im.save(dst, quality=82)
        figs.append(f"""<figure class="g{r['evidence_grade']}">
<img src="thumbs/{r['record_id']}.jpg" alt="{r['record_id']}">
<figcaption><b>{r['record_id']} · {r['evidence_grade']} · {r['locality'].replace('|',' / ')}</b>
{r['caption']}<br>场合：{r['occasion']}<br>{r['parts']}</figcaption></figure>""")

    cov_rows = "".join(
        f"<tr><td>{c['township']}</td><td>{c['village']}</td><td>{c['records']}</td>"
        f"<td>{c['occasions']}</td><td>{c['note']}</td></tr>" for c in cov)
    gap_rows = "".join(
        f"<tr><td>{g['town']}</td><td>{g['village']}</td><td>{g['occasion']}</td>"
        f"<td>{ {'still_zero':'0','already_covered_no_net_new':'旧账已有／本轮 0 净新','thin':'偏薄'}.get(g['status'], g['status']) }</td><td>{g['reason']}</td></tr>" for g in sorted(gap, key=lambda g: int(g["gap_rank"])))

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Atlas R18 · 洱源山区与半山区服饰证据采集</title>
<style>{CSS}</style></head><body><div class="wrap">
<h1>Atlas R18 · 洱源县山区与半山区 · 白族服饰证据采集</h1>
<p class="sub">只采集、不绘图 ｜ 净新 {len(ev)} 幅 ｜ 判旧 {dup_n} 幅 ｜ strict 0 / publishable 0 ｜ 8 个来源族 ｜ 2026-12-25</p>

<div class="cards">
 <div class="card"><b>{len(ev)}</b><span>净新图（本轮入账）</span></div>
 <div class="card"><b>{len(villages)}</b><span>落村覆盖（{'·'.join(sorted(villages))}）</span></div>
 <div class="card"><b>{grades['A']}/{grades['B']}/{grades['C']}</b><span>A / B / C 级</span></div>
 <div class="card"><b>{zero_n}</b><span>仍为 0 的目标村/片区</span></div>
 <div class="card"><b>45/{dup_n}</b><span>候选／判旧（不再计新）</span></div>
</div>

<h2>一、按乡镇分布</h2>
<table><colgroup><col style="width:22%"><col style="width:10%"><col style="width:68%"></colgroup>
<tr><th>乡镇</th><th>幅数</th><th>说明</th></tr>
{''.join(f"<tr><td>{k}</td><td>{v}</td><td>{'图注仅到乡级，村籍未注' if v and k in ('西山乡','乔后镇') else '含落村图'}</td></tr>" for k,v in towns.items())}
</table>

<h2>二、覆盖村与场合</h2>
<table><colgroup><col style="width:14%"><col style="width:14%"><col style="width:8%"><col style="width:38%"><col style="width:26%"></colgroup>
<tr><th>乡镇</th><th>村</th><th>幅数</th><th>场合</th><th>备注</th></tr>
{cov_rows}
</table>
<p class="note">落村口径：只有正文／图注写出行政村名才记村；“未注”行只到乡镇，不计入村覆盖。西山乡团结村与右所镇团结村同名，本轮未混用。</p>

<h2>三、仍为 0 的村（缺写缺，不推断）</h2>
<table><colgroup><col style="width:12%"><col style="width:16%"><col style="width:22%"><col style="width:10%"><col style="width:40%"></colgroup>
<tr><th>乡镇</th><th>村</th><th>目标场合</th><th>状态</th><th>原因</th></tr>
{gap_rows}
</table>

<h2>四、图版（{len(ev)} 幅，按记录号排序）</h2>
<div class="grid">
{''.join(figs)}
</div>

<h2>五、方法与边界</h2>
<ul>
<li>只采公开网页可访问图像，不登录、不绕墙、不推送、不联系机构；未取得著作权人授权，仅限内部研究比对。</li>
<li>去重三层：SHA-256 精确重复、64 位 dHash 汉明距离 ≤4 判近重、URL 归一去重；旧账含 8,522 个 SHA、4,261 个 dHash（剔除全零占位）、5,461 条 URL。</li>
<li>分级：A＝服饰结构可辨（多件套、近景或全身）；B＝可辨但受遮挡／远景／局部；C＝仅场合与环境，无服饰结构。</li>
<li>strict 与 publishable 一律 0：本轮无授权链、无人物肖像许可，仅登记证据。</li>
<li>形制暂不判定：西山盛装头饰近彝族支系风格，已按正文“白族服饰”入账并在 limits 中标注待核。</li>
</ul>
</div></body></html>"""
    (OUT / "index.html").write_text(html, encoding="utf-8")

    frame = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{margin:0;background:#fff}iframe{width:390px;height:5000px;border:0;display:block}
</style></head><body><iframe src="offline-report/index.html"></iframe></body></html>"""
    (BUILD / "qa-frame390.html").write_text(frame, encoding="utf-8")

    qa = {"admitted": len(ev), "villages_covered": sorted(villages),
          "grades": dict(grades), "zero_cells": zero_n, "viewports": ["1280", "390"],
          "strict_delta": sum(int(r["strict_delta"]) for r in ev),
          "publishable_delta": sum(int(r["publishable_delta"]) for r in ev)}
    (OUT / "offline-qa.json").write_text(json.dumps(qa, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(qa, ensure_ascii=False))


if __name__ == "__main__":
    main()
