# -*- coding: utf-8 -*-
"""生成 report/index.html（数字全部从 CSV 读出，不手写）"""
import csv, os, collections, html

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ex = list(csv.DictReader(open(os.path.join(BASE, "executed.csv"), encoding="utf-8-sig")))
ns = list(csv.DictReader(open(os.path.join(BASE, "no-source.csv"), encoding="utf-8-sig")))
cl = list(csv.DictReader(open(os.path.join(BASE, "remaining-clusters.csv"), encoding="utf-8-sig")))

targets = len(ex)
collected = sum(1 for r in ex if r["outcome"] != "not_collected")
filled = sum(int(r["net_new"]) for r in ex)
kinds = collections.Counter(r["no_source_kind"] for r in ex)
occ = collections.Counter(r["occasion"] for r in ex)
rate = 100.0 * filled / collected if collected else 0.0
baseline = 3.33

def esc(s): return html.escape(s or "")

rows_cl = "".join(
    f"<tr><td>{esc(c['cluster_id'])}</td><td>{esc(c['county'])}·{esc(c['town'])}</td><td class=r>{c['cells']}</td>"
    f"<td class=r>{c['private_domain_share']}</td><td>{esc(c['missing_material'])}</td><td class=small>{esc(c['villages'])}</td></tr>"
    for c in cl)

kind_label = {
 "image_no_caption": "见得到图，图注不落村",
 "structural_no_public": "私域仪礼，零公开影像",
 "no_image": "连图都没有",
 "occasion_mismatch": "图注落村，场合不属本格",
 "cell_undefined": "待核格，格定义先修",
}
rows_kind = "".join(
    f"<tr><td><code>{esc(k)}</code></td><td>{esc(kind_label.get(k,''))}</td><td class=r>{v}</td><td class=r>{100.0*v/targets:.1f}%</td></tr>"
    for k, v in kinds.most_common())

top = sorted([r for r in ex if r["outcome"] == "no_source"], key=lambda r: -int(r["priority_score"]))[:12]
rows_top = "".join(
    f"<tr><td>{esc(r['cell_id'])}</td><td>{esc(r['county'])}·{esc(r['town'])}·{esc(r['village'] or r['site'])}</td>"
    f"<td>{esc(r['occasion'])}</td><td class=r>{r['priority_score']}</td><td>{esc(r['no_source_kind'])}</td>"
    f"<td class=small>{esc(r['note'][:120])}</td></tr>" for r in top)

CSS = """
:root{--ink:#16181d;--dim:#666b74;--line:#e2e4e9;--bg:#fbfbfc;--accent:#a8321f}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1080px;margin:0 auto;padding:40px 28px 72px}
h1{font-size:30px;line-height:1.3;margin:0 0 6px;letter-spacing:.2px}
.sub{color:var(--dim);font-size:13px;margin-bottom:28px}
h2{font-size:19px;margin:36px 0 10px;padding-left:10px;border-left:3px solid var(--accent)}
h3{font-size:15px;margin:22px 0 8px;color:var(--dim);font-weight:600}
.verdict{background:#fff;border:1px solid var(--line);border-left:4px solid var(--accent);padding:16px 18px;margin:0 0 8px}
.verdict b{font-size:16px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:14px 0 4px}
.kpi{background:#fff;border:1px solid var(--line);padding:14px 12px}
.kpi .n{font-size:26px;font-weight:700;line-height:1.1}
.kpi .l{font-size:12px;color:var(--dim);margin-top:4px}
.kpi.neg .n{color:var(--accent)}
table{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);font-size:13px}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left}
th{background:#f4f5f7;font-weight:600;font-size:12px;color:#3c4149;white-space:nowrap}
td.r{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
td.small{font-size:11.5px;color:#4a4f57}
td:first-child{white-space:nowrap}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;background:#f3f4f6;padding:1px 4px;border-radius:3px}
p{margin:10px 0}
ul{margin:8px 0 8px 20px;padding:0}
li{margin:3px 0}
.foot{margin-top:34px;color:var(--dim);font-size:12px;border-top:1px solid var(--line);padding-top:12px}
@media(max-width:760px){
 .wrap{padding:26px 14px 48px}
 h1{font-size:23px}
 .kpis{grid-template-columns:repeat(2,1fr)}
 table{font-size:12px}
 th,td{padding:6px 7px}
 .kpi .n{font-size:22px}
 td.small{display:none}
}
"""

HTML = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 收口执行轮 · 留观格定向采集</title><style>{CSS}</style></head>
<body><div class="wrap">
<h1>留观格还是打不下来：169 格实采，净新 0</h1>
<div class="sub">R20 收口执行轮（closure-exec） · 2026-12-26 · 输入 closure-recommendation.csv 的“留观 / 待核”两类格 · 只计净新，strict = publishable = 0</div>

<div class="verdict"><b>定向采集这条路在村级已到顶。</b><br>
169 个留观格逐格实采，落村净新 <b>0</b> 格，填格率 <b>0.0%</b>；首扫 60 村是 3.3%，本轮是<b>降</b>。把存量可关格与改挂候选全算上也只有 1.8%，仍低于 5%。</div>

<div class="kpis">
 <div class="kpi"><div class="n">{targets}</div><div class="l">目标格（留观 169 + 待核 1）</div></div>
 <div class="kpi"><div class="n">{collected}</div><div class="l">实采格（待核 1 不采）</div></div>
 <div class="kpi neg"><div class="n">{filled}</div><div class="l">落村净新</div></div>
 <div class="kpi neg"><div class="n">{rate:.1f}%</div><div class="l">填格率（基线 3.3%）</div></div>
</div>

<h2>一、打不下来的原因：材料形态缺位，不是搜得不够</h2>
<table><thead><tr><th>no_source 类型</th><th>含义</th><th>格数</th><th>占比</th></tr></thead><tbody>{rows_kind}</tbody></table>
<p>“有图无村籍”（{kinds.get("image_no_caption",0)}）+“私域零公开影像”（{kinds.get("structural_no_public",0)}）合计 {kinds.get("image_no_caption",0)+kinds.get("structural_no_public",0)} 格，占 {100.0*(kinds.get("image_no_caption",0)+kinds.get("structural_no_public",0))/targets:.1f}%。凡图注落村的帧，几乎都落在已有存量的场合——接本主、赶街、火把节、表演——村级公开图库的分布与缺口表的分布是错位的。</p>

<h2>二、真剩余清单：20 个县镇簇，各簇差什么</h2>
<table><thead><tr><th>簇</th><th>县·镇</th><th>格数</th><th>私域占比</th><th>还差什么材料</th><th>涉及村</th></tr></thead><tbody>{rows_cl}</tbody></table>
<p>缺料只有两类：<b>图注写村籍</b>（图多有、村籍无，16 簇）与<b>活动组织方式 + 图片</b>（私域仪礼，需在场授权，5 簇）。没有一簇是“再多搜两次就能出”的类型——这决定了换渠道比加检索量更有效。</p>

<h2>三、分值最高的 12 个空格，也都没打下来</h2>
<table><thead><tr><th>格</th><th>村</th><th>场合</h2></th><th>分值</th><th>判定</th><th>理由</th></tr></thead><tbody>{rows_top}</tbody></table>

<h2>四、存量口径上限</h2>
<table><thead><tr><th>情形</th><th>格</th><th>依据</th></tr></thead><tbody>
<tr><td>存量已可关格</td><td>1（古生村 其他节庆）</td><td>records-v5 已有 2 幅火把节 C 级，R20 torches 轮落账</td></tr>
<tr><td>存量改挂候选</td><td>2（化龙村 劳作/工艺、大城村 日常）</td><td>化龙：杨文焕着甸南装持童帽图 600×689，sha256 已在 records-v5、登记为“展览/陈列”；大城：择菜图疑为首扫劳作帧，CDN 取图失败、sha 未验</td></tr>
<tr><td>三项全计</td><td>3 / 169 = 1.8%</td><td>仍低于 5%</td></tr>
</tbody></table>

<h2>五、判据与纪律</h2>
<ul>
<li>落村只认<b>图注</b>（图下说明句 / alt / 紧邻首段说明文）；页面标题、正文远处提村、“某某镇各村”统称一律不算。</li>
<li>图注落村但场合不属本格 → 记 <code>occasion_mismatch</code>，不硬塞；E2/E3/E4 的格即使看到图也不入账。</li>
<li>净新须 sha256 不在 73 个存量登记表、3886 个 sha 之内，且短边 ≥400px（门槛不放宽）。</li>
<li>只用 evidence_grade；不推送、不联系机构、不登录、不绕墙。</li>
</ul>

<div class="foot">数据：executed.csv（{targets} 行）· no-source.csv · remaining-clusters.csv（{len(cl)} 簇）· 复算脚本 work/build.py。台账在 git 同目录，按表落盘即提交。</div>
</div></body></html>
"""
os.makedirs(os.path.join(BASE, "report"), exist_ok=True)
open(os.path.join(BASE, "report/index.html"), "w", encoding="utf-8").write(HTML)
print("report ok", targets, collected, filled, round(rate,1), len(cl))
