#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 R19 离线报告（单页 + 本地缩图），供 1280/390 双视口验收。"""
import csv
import json
from collections import Counter, OrderedDict
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BUILD = REPO / "build" / "atlas-collection-r20-male-craft"
OUT = BUILD / "offline-report"
THUMB = OUT / "thumbs"

CSS = """
:root{--ink:#1c1c1e;--sub:#5b5f66;--line:#e3e5e9;--brand:#7a3b2e;--bg:#faf9f7}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:32px 28px 64px}
h1{font-size:26px;margin:0 0 6px;letter-spacing:.01em}
.sub{color:var(--sub);font-size:13px;margin-bottom:26px}
h2{font-size:18px;margin:34px 0 12px;padding-bottom:7px;border-bottom:1px solid var(--line)}
h3{font-size:15px;margin:20px 0 8px;color:var(--brand)}
p{margin:8px 0}
.lead{background:#fff;border:1px solid var(--line);border-left:3px solid var(--brand);
padding:14px 16px;margin:14px 0 6px;border-radius:2px}
table{width:100%;border-collapse:collapse;font-size:13px;background:#fff;margin:10px 0 4px}
th,td{border:1px solid var(--line);padding:6px 9px;text-align:left;vertical-align:top}
th{background:#f2efea;font-weight:600}
.kpi{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}
.kpi div{flex:1 1 150px;background:#fff;border:1px solid var(--line);padding:12px 14px;border-radius:3px}
.kpi b{display:block;font-size:24px;line-height:1.2;color:var(--brand)}
.kpi span{font-size:12px;color:var(--sub)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(212px,1fr));gap:14px;margin-top:12px}
figure{margin:0;background:#fff;border:1px solid var(--line);border-radius:3px;overflow:hidden}
figure img{width:100%;height:158px;object-fit:cover;display:block;background:#eee}
figcaption{padding:8px 9px;font-size:12px;line-height:1.45}
figcaption b{color:var(--brand)}
.tg{display:inline-block;font-size:11px;border:1px solid var(--line);border-radius:9px;
padding:0 7px;color:var(--sub);margin-left:4px}
.note{color:var(--sub);font-size:12.5px}
ul{padding-left:20px}li{margin:4px 0}
@media (max-width:700px){
 .wrap{padding:20px 14px 40px}
 h1{font-size:21px}
 table{font-size:12px}
 th,td{padding:5px 6px}
 .grid{grid-template-columns:1fr 1fr;gap:10px}
 figure img{height:120px}
 td,th{word-break:break-word}
}
@media (max-width:420px){.grid{grid-template-columns:1fr}}
"""


def main():
    THUMB.mkdir(parents=True, exist_ok=True)
    ev = list(csv.DictReader(open(HERE / "evidence.csv", encoding="utf-8")))
    cov = list(csv.DictReader(open(HERE / "coverage.csv", encoding="utf-8")))
    src = list(csv.DictReader(open(HERE / "sources.csv", encoding="utf-8")))
    ded = list(csv.DictReader(open(HERE / "dedup.csv", encoding="utf-8")))
    gap = list(csv.DictReader(open(HERE / "gap-fill-report.csv", encoding="utf-8")))

    grades = Counter(r["evidence_grade"] for r in ev)
    counties = Counter(r["locality"].split("|")[0] for r in ev)
    n_county = len([k for k in counties if "未注" not in k])
    villages = sorted({r["locality"] for r in ev if not r["locality"].endswith("未注")})
    dup = sum(1 for d in ded if d["decision"] == "exclude_dup")
    inround = sum(1 for d in ded if "本轮内重复" in d["exclude_reason"])
    older = dup - inround

    figs = []
    for r in ev:
        p = HERE / r["local_path"]
        t = THUMB / (r["record_id"] + ".jpg")
        im = Image.open(p).convert("RGB")
        im.thumbnail((520, 520))
        im.save(t, quality=82)
        loc = r["locality"].replace("|", " · ")
        figs.append(
            f'<figure><img src="thumbs/{t.name}" alt="{r["record_id"]}">'
            f'<figcaption><b>{r["record_id"]}</b> <span class="tg">{r["evidence_grade"]}</span><br>'
            f'{loc}<br>{r["occasion"]}<br>'
            f'<span class="note">{r["caption"][:64]}</span></figcaption></figure>')

    cov_rows = "".join(
        f'<tr><td>{c["county"]}</td><td>{c["township"]}</td><td>{c["village"]}</td>'
        f'<td>{c["records"]}</td><td>{c["occasions"]}</td></tr>' for c in cov)
    src_rows = "".join(
        f'<tr><td>{s["family_id"]}</td><td>{s["name"]}</td><td>{s["publisher"]}</td>'
        f'<td>{s["published"]}</td><td>{s["admitted_count"]}</td></tr>' for s in src)
    gap_rows = "".join(
        f'<tr><td>{g["county"]}</td><td>{g["town"]}</td><td>{g["village"]}</td>'
        f'<td>{g["occasion"]}</td><td>{g["net_new_added"]}</td><td>{g["reason"]}</td></tr>'
        for g in gap)

    html = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 · 白族男性劳作 · 证据采集</title><style>{CSS}</style></head><body><div class="wrap">
<h1>R20 · 大理州白族男性劳作·技艺·渔牧·老年男性服饰证据采集</h1>
<div class="sub">2026-12-26 收工 · 只采集证据，不判形制、不绘图 · strict / publishable 一律 0</div>

<div class="lead">上一轮男性只到 25 幅且以节庆为主，日常劳作几乎空白。本轮专攻五条线：赶马人与盐帮背夫、木匠石匠银匠陶匠、山区背运砍柴放牧采药、洱海渔民、老年男性的包头与羊皮褂。实际净新集中在赶马人驮运、工匠劳作、渔民开海与云龙羊皮褂四处；盐帮背夫、石匠工序、核桃药材采收与麂皮褂四条仍为 0。</div>

<div class="kpi">
<div><b>{len(ev)}</b><span>净新幅数</span></div>
<div><b>{len(ded)}</b><span>候选幅数</span></div>
<div><b>{dup}</b><span>判旧同图（含本轮内 {inround}）</span></div>
<div><b>{n_county}</b><span>覆盖县市（另 4 条未落县）</span></div>
<div><b>{len(villages)}</b><span>落村／社区落点</span></div>
<div><b>A {grades.get('A',0)} / B {grades.get('B',0)} / C {grades.get('C',0)}</b><span>证据分级</span></div>
</div>

<h2>一、净新的场合分布</h2>
<table><colgroup><col style="width:26%"><col style="width:12%"><col style="width:62%"></colgroup>
<tr><th>场合类</th><th>幅数</th><th>记录</th></tr>
<tr><td>赶马人与驮运（谢阁兰马帮三图、沙溪当代赶马）</td><td>4</td>
<td>R20-001—004</td></tr>
<tr><td>工匠劳作（木雕 5、银匠 1、陶匠 3、石窟石作 1）</td><td>10</td>
<td>R20-005—014</td></tr>
<tr><td>山区劳作（滇缅公路筑路、教堂运木、赶牛过桥）</td><td>3</td>
<td>R20-015—017</td></tr>
<tr><td>渔民（开海下网、双廊拉网、鱼鹰渔夫）</td><td>3</td>
<td>R20-018—020</td></tr>
<tr><td>老年男性与羊皮褂（云顶村 2、集会包头 1、教堂长衫人群 1）</td><td>4</td>
<td>R20-021—024</td></tr>
<tr><td>盐帮背夫／石匠工序／核桃药材采收／麂皮褂</td><td>0</td><td>见第四节：四条线均未取得性别与时地可核的公开图</td></tr>
</table>

<h2>二、落点与覆盖</h2>
<table><colgroup><col style="width:16%"><col style="width:18%"><col style="width:24%"><col style="width:10%"><col style="width:32%"></colgroup>
<tr><th>县市</th><th>乡镇／街道</th><th>村／社区</th><th>幅数</th><th>场合</th></tr>
{cov_rows}
</table>
<p class="note">落村口径：只有正文／图注写出行政村或社区名才记村；乡级一律“未注”，不计入村覆盖。石宝山跨乡，凡只到“石宝山”的一律不落乡；历史照片图注不落村者按“未注”处理，不做推定。</p>

<h2>三、来源族</h2>
<table><colgroup><col style="width:10%"><col style="width:52%"><col style="width:18%"><col style="width:12%"><col style="width:8%"></colgroup>
<tr><th>族</th><th>来源</th><th>发布方</th><th>发布</th><th>入账</th></tr>
{src_rows}
</table>

<h2>四、仍为 0 的格子（缺写缺，不推断）</h2>
<table><colgroup><col style="width:12%"><col style="width:12%"><col style="width:14%"><col style="width:18%"><col style="width:8%"><col style="width:36%"></colgroup>
<tr><th>县</th><th>乡镇</th><th>村</th><th>目标场合</th><th>净新</th><th>原因</th></tr>
{gap_rows}
</table>

<h2>五、图版（{len(ev)} 幅，按记录号）</h2>
<div class="grid">
{''.join(figs)}
</div>

<h2>六、方法与边界</h2>
<ul>
<li>只采公开网页可访问图像；不登录、不绕墙、不推送、不联系机构。未取得著作权人授权，仅限内部研究比对。</li>
<li>去重三层：SHA-256 精确重复、64 位 dHash 汉明距离 ≤4 判近重、URL 归一去重。基线扫全部 worktree 的 docs CSV：{17531:,} 个 SHA、{15498:,} 个 dHash（剔除全零占位）。</li>
<li>分级：A＝服饰结构可辨（多件套、近景或全身）；B＝可辨但受遮挡／远景／局部；C＝仅场合与环境，或演出装与日常关系不明。</li>
<li>性别只在原文或画面明确时记“男”；年龄不推断，只登记原文明确写出的岁数或“老伯／大爷”之类称谓。</li>
<li>strict 与 publishable 恒 0：无授权链、无人像许可，仅登记证据。</li>
</ul>
</div></body></html>"""
    (OUT / "index.html").write_text(html, encoding="utf-8")

    frame = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{margin:0;background:#fff}iframe{width:390px;height:7600px;border:0;display:block}
</style></head><body><iframe src="offline-report/index.html"></iframe></body></html>"""
    (BUILD / "qa-frame390.html").write_text(frame, encoding="utf-8")

    qa = {"admitted": len(ev), "candidates": len(ded), "dup_excluded": dup,
          "villages_covered": villages, "grades": dict(grades),
          "counties": dict(counties), "strict_delta": 0, "publishable_delta": 0,
          "viewports": ["1280", "390"]}
    (OUT / "offline-qa.json").write_text(json.dumps(qa, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(qa, ensure_ascii=False))


if __name__ == "__main__":
    main()
