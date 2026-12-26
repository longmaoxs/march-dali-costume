#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 R20J 剑川格位补采离线报告（单页 + 本地缩图），供 1280/390 双视口验收。

build/ 在 .gitignore 内，报告本体不进仓；只把截图留档到 docs/.../verification/。
"""
import csv
from collections import Counter
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OUT = REPO / "build" / "atlas-collection-r20-jianchuan-gaps" / "offline-report"
THUMB = OUT / "thumbs"

CSS = """
:root{--ink:#1c1c1e;--sub:#5b5f66;--line:#e3e5e9;--brand:#7a3b2e;--bg:#faf9f7}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:32px 28px 64px}
h1{font-size:26px;margin:0 0 6px}
.sub{color:var(--sub);font-size:13px;margin-bottom:26px}
h2{font-size:18px;margin:34px 0 12px;padding-bottom:7px;border-bottom:1px solid var(--line)}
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
.tag{display:inline-block;font-size:11px;padding:0 5px;border-radius:2px;margin-right:5px;
background:#f1ece7;color:#6a4a3c}
@media(max-width:600px){
.wrap{padding:18px 12px 40px}h1{font-size:20px}h2{font-size:16px}
table{font-size:12px;table-layout:fixed;width:100%}
th,td{padding:5px 4px;word-break:break-word;overflow-wrap:anywhere;hyphens:auto}
.grid{grid-template-columns:1fr}.wide{display:none}
figure img{height:190px}
}
"""


def rows(name):
    with open(HERE / name, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main():
    THUMB.mkdir(parents=True, exist_ok=True)
    ev = rows("evidence.csv")
    gap = rows("gap-fill-report.csv")
    cov = rows("coverage.csv")
    src = rows("sources.csv")
    cells = [g for g in gap if g["cell_kind"] == "gap_cell"]

    for r in ev:
        t = THUMB / (r["record_id"] + ".jpg")
        if not t.exists():
            im = Image.open(HERE / r["local_path"])
            im.thumbnail((520, 400))
            im.save(t, quality=88)

    grade = Counter(r["evidence_grade"] for r in ev)
    occ = Counter(r["occasion"] for r in ev)

    def tbl_dyn(head, body):
        h = "".join(f"<th>{x if x.startswith('<') else esc(x)}</th>" for x in head)
        b = ""
        for row in body:
            tds = "".join(f'<td class="wide">{esc(c)}</td>' if i == len(row) - 1 else f"<td>{esc(c)}</td>"
                          for i, c in enumerate(row))
            b += f"<tr>{tds}</tr>"
        return f'<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'

    def tbl(head, body):
        h = "".join(f"<th>{esc(x)}</th>" for x in head)
        b = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in body)
        return f'<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'

    cells_body = [[g["gap_rank"], g["town"], g["village"], g["before_net_new"],
                   g["net_new_added"], g["record_ids"],
                   "已补" if g["status"] == "filled" else "无源"] for g in cells]
    cov_body = [[c["county"], c["township"], c["village"], c["records"], c["occasions"]]
                for c in cov]
    src_body = [[s["family_id"], s["publisher"], s["published"], s["admitted_count"],
                 s["name"][:44]] for s in src]
    src_head = ["族", "出版方", "发布", "入账", '<span class="wide">名称</span>']

    figs = "".join(
        f'<figure><img src="thumbs/{r["record_id"]}.jpg" alt="">'
        f'<figcaption><span class="tag">{r["evidence_grade"]}</span>'
        f'<span class="tag">{r["record_id"]}</span>'
        f'{esc(r["locality"].replace("|", " · "))}<br>{esc(r["item_title"])}</figcaption></figure>'
        for r in ev)

    html = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20J 剑川格位补采</title><style>{CSS}</style></head><body><div class="wrap">
<h1>R20J 剑川格位补采（v4 缺口表剑川 24 格）</h1>
<div class="sub">证据轮 · 2026-12-26 · 目录 docs/atlas-collection-r20-jianchuan-gaps/</div>
<div class="lead">剑川 66 格里按 gaps-priority-v4 的村子逐格打，本轮处理 24 格：<b>filled 5 格、no_source 19 格</b>，
净新 13 幅（另有 1 幅歌会图图注只到县级，单列不入村）。strict 与 publishable 一律 0，只用 evidence_grade（A/B/C）；
侧视背视优先补齐，已有画面一律判旧不重计。</div>

<div class="kpi">
<div><b>24</b><span>处理格数</span></div>
<div><b>5</b><span>filled 格</span></div>
<div><b>19</b><span>no_source 格</span></div>
<div><b>13</b><span>净新幅数</span></div>
<div><b>0</b><span>strict / publishable</span></div>
<div><b>202</b><span>候选去重账</span></div>
</div>

<h2>一、24 格逐格结论</h2>
{tbl(["序", "乡镇", "村", "prior", "净新", "记录", "结论"], cells_body)}

<h2>二、落点覆盖</h2>
{tbl(["县", "乡镇", "村", "幅数", "场合"], cov_body)}

<h2>三、来源族（{len(src)} 族，{sum(1 for s in src if int(s["admitted_count"]) > 0)} 族有入账）</h2>
{tbl_dyn(src_head, src_body)}

<h2>四、图版（13 幅，evidence_grade {"、".join(f"{k}×{v}" for k, v in sorted(grade.items()))}）</h2>
<div class="grid">{figs}</div>

<h2>五、场合分布</h2>
{tbl(["场合", "幅数"], [[k, str(v)] for k, v in occ.most_common()])}

<h2>六、方法与边界</h2>
<p>① 只取公开发布页正文图，不登录、不绕墙、不推送、不联系机构；② 村籍只认原文（图注或正文点名到村），
未点名者落乡镇并注明，县乡之外不留村名；③ 去重按 sha256＋dHash64≤4 判近重，基线 18469 sha／16405 dHash／9825 url，
并逐条反查旧账；④ 与 r19／r20 男性工匠劳作轮严格分开，木雕、制陶等男性匠人图不重复计入；
⑤ 13 幅均为净新，此前各轮未出现。</p>
<p>主要缺口原因：双河、文华、龙凤、新仁、四联、甸头、上河、兴水、发达、新松、六联、大邑
等村的公开页只有行政区划、河长名单、绿美村庄公示一类文本，无任何着装人物图；甸南、马登、象图、老君山
等乡镇的公开人物图或为便装劳作、或为器物与风景。石宝山歌会群众图图注只到县级，按口径不入村。</p>
</div></body></html>"""
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(html, encoding="utf-8")
    print(f"report -> {OUT / 'index.html'}  figures={len(ev)}")


if __name__ == "__main__":
    main()
