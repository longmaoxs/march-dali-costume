# -*- coding: utf-8 -*-
"""由四张表生成 report/index.html（1280 / 390 双视口可读）"""
import csv, os, html, collections

D = os.path.dirname(os.path.abspath(__file__))
def rd(n):
    return list(csv.DictReader(open(os.path.join(D, n), encoding="utf-8-sig")))

dim, uni, fab, obj, rev = (rd("dimensions.csv"), rd("units.csv"),
                           rd("fabric-yards.csv"), rd("object-vs-text.csv"), rd("review.csv"))
e = html.escape
tier = collections.Counter(r["tier"] for r in dim)
grade = collections.Counter(r["evidence_grade"] for r in dim)
parts = ["头帕","帽","围腰","腰饰","腰带","上衣","领褂","坎肩","裤","鞋","背被","绣饰单元","首饰","挎包"]

CSS = """
:root{--ink:#1b2430;--sub:#5b6675;--line:#e3e7ed;--bg:#f6f7f9;--acc:#2b5c8a;--warn:#8a5a2b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.72 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 64px}
h1{font-size:22px;margin:0 0 6px}
.sub{color:var(--sub);font-size:13px;margin:0 0 18px}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 20px;padding:0;list-style:none}
.stats li{background:#fff;border:1px solid var(--line);border-radius:10px;padding:8px 12px;font-size:13px}
.stats b{font-size:17px;color:var(--acc);margin-right:4px}
h2{font-size:16px;margin:28px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h2 span{color:var(--sub);font-weight:400;font-size:13px;margin-left:8px}
.scroll{overflow-x:auto;border:1px solid var(--line);border-radius:10px;background:#fff}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:#f0f3f7;font-weight:600;white-space:nowrap}
td.num{white-space:nowrap;font-variant-numeric:tabular-nums}
.t{display:inline-block;font-size:11px;padding:1px 7px;border-radius:20px;border:1px solid var(--line)}
.t1{border-color:#9dc0a0;color:#2f6b3a}.t2{border-color:#d9c3a3;color:#8a5a2b}.t3{border-color:#c9b6c9;color:#6b4a6b}
.note{background:#fff;border:1px solid var(--line);border-left:3px solid var(--warn);border-radius:8px;
 padding:12px 14px;font-size:13px;color:var(--sub);margin:14px 0}
ul.gap{margin:8px 0 0;padding-left:20px;font-size:13.5px;color:var(--sub)}
.bar{display:flex;height:10px;border-radius:6px;overflow:hidden;margin:6px 0 2px}
.bar i{display:block}
@media (max-width:520px){
 .wrap{padding:18px 14px 46px}
 h1{font-size:19px}
 .scroll table{min-width:620px}
 th,td{padding:7px 8px;font-size:12.5px}
}
"""

H = ["<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>",
     "<meta name='viewport' content='width=device-width, initial-scale=1'>",
     "<title>R20 尺寸与量制原文台账</title><style>", CSS, "</style></head><body><div class='wrap'>",
     "<h1>R20 尺寸与量制原文台账</h1>",
     "<p class='sub'>只摘原文，不解释、不换算（原文自带换算者照录）。strict=0，publishable=0，仅用 evidence_grade。</p>",
     "<ul class='stats'>",
     f"<li><b>{len(dim)}</b>条尺寸</li>",
     f"<li><b>{len(uni)}</b>条量制</li>",
     f"<li><b>{len(fab)}</b>条衣料</li>",
     f"<li><b>{len(obj)}</b>条同物对照</li>",
     f"<li><b>{len({r['source_id'] for r in dim}|{r['source_id'] for r in uni}|{r['source_id'] for r in fab})}</b>种出处</li>",
     "</ul>"]

H.append("<div class='note'>本轮只解决一件事：形制判据“可量比例参照”缺原文尺寸。三档分开统计，<b>约数不得当准数</b>。</div>")

H.append("<h2>三档分布<span>原文明确数值 / 约数 / 只有相对描述</span></h2>")
tot = len(dim)
H.append("<div class='scroll'><table><thead><tr><th>档</th><th>条数</th><th>占比</th><th>判据</th></tr></thead><tbody>")
for k, cls, desc in [("明确数值","t1","原文给出确定数字，无“约／左右／上下／余”"),
                     ("约数","t2","带“约／左右／上下／几／至”，或原文给区间"),
                     ("相对描述","t3","及腰／过膝／及胫／齐踝／长及小腿肚，无数字")]:
    n = tier[k]
    H.append(f"<tr><td><span class='t {cls}'>{k}</span></td><td class='num'>{n}</td>"
             f"<td class='num'>{n*100//tot}%</td><td>{e(desc)}</td></tr>")
H.append("</tbody></table></div>")
H.append("<div class='bar'><i style='width:{:.0f}%;background:#7fb488'></i>"
         "<i style='width:{:.0f}%;background:#d2ab6f'></i>"
         "<i style='width:{:.0f}%;background:#b493b4'></i></div>".format(
             tier["明确数值"]*100/tot, tier["约数"]*100/tot, tier["相对描述"]*100/tot))

H.append("<h2>按部位<span>dimensions.csv</span></h2>")
H.append("<div class='scroll'><table><thead><tr><th>部位</th><th>条</th><th>明确</th><th>约数</th><th>相对</th><th>代表原文</th></tr></thead><tbody>")
for p in parts:
    g = [r for r in dim if r["part"] == p]
    if not g:
        continue
    H.append("<tr><td>{}</td><td class='num'>{}</td><td class='num'>{}</td><td class='num'>{}</td>"
             "<td class='num'>{}</td><td>{}</td></tr>".format(
        e(p), len(g), sum(1 for r in g if r["tier"]=="明确数值"),
        sum(1 for r in g if r["tier"]=="约数"), sum(1 for r in g if r["tier"]=="相对描述"),
        e(g[0]["size_text"][:34])))
H.append("</tbody></table></div>")

H.append("<h2>全部尺寸条目<span>81 条，按 id</span></h2>")
H.append("<div class='scroll'><table><thead><tr><th>id</th><th>部位</th><th>件名／地点</th>"
         "<th>原文数值</th><th>档</th><th>级</th></tr></thead><tbody>")
cls = {"明确数值":"t1","约数":"t2","相对描述":"t3"}
for r in dim:
    H.append(f"<tr><td class='num'>{r['dim_id']}</td><td>{e(r['part'])}</td>"
             f"<td>{e(r['garment'])}<br><span style='color:#5b6675;font-size:12px'>{e(r['place'])}</span></td>"
             f"<td>{e(r['size_text'])}</td>"
             f"<td><span class='t {cls[r['tier']]}'>{r['tier']}</span></td>"
             f"<td class='num'>{e(r['evidence_grade'])}</td></tr>")
H.append("</tbody></table></div>")

H.append("<h2>量制<span>units.csv</span></h2>")
H.append("<div class='scroll'><table><thead><tr><th>id</th><th>单位</th><th>关系</th><th>原文</th></tr></thead><tbody>")
for r in uni:
    H.append(f"<tr><td class='num'>{r['unit_id']}</td><td>{e(r['unit_name'])}</td>"
             f"<td class='num'>{e(r['relation'])}</td><td>{e(r['quote_verbatim'])}</td></tr>")
H.append("</tbody></table></div>")

H.append("<h2>成衣与衣料<span>fabric-yards.csv</span></h2>")
H.append("<div class='scroll'><table><thead><tr><th>id</th><th>地点</th><th>物／件</th><th>原文</th></tr></thead><tbody>")
for r in fab:
    H.append(f"<tr><td class='num'>{r['fab_id']}</td><td>{e(r['place'])}</td>"
             f"<td>{e(r['material_or_garment'])}</td><td>{e(r['quote_verbatim'])}</td></tr>")
H.append("</tbody></table></div>")

H.append("<h2>同物对照<span>object-vs-text.csv</span></h2>")
H.append("<div class='scroll'><table><thead><tr><th>id</th><th>实物／对象</th><th>收藏</th>"
         "<th>已公布尺寸</th><th>对照结论</th></tr></thead><tbody>")
for r in obj:
    H.append(f"<tr><td class='num'>{r['cmp_id']}</td><td>{e(r['object'])}</td><td>{e(r['holder'])}</td>"
             f"<td class='num'>{e(r['published_size'])}</td>"
             f"<td>{e(r['agreement'])}{('，差 '+e(r['delta'])) if r['delta'] not in ('—','0','') else ''}"
             f"<br><span style='color:#5b6675;font-size:12px'>{e(r['note'])}</span></td></tr>")
H.append("</tbody></table></div>")

H.append("<h2>仍是缺口<span>本轮填不上的</span></h2><ul class='gap'>")
for g in ["大理本地旧尺与市尺的实测关系：0 条，只有全国与省级口径",
          "一套新娘装需几丈布：0 条，只有男装（2.4丈）与玉溪河西布（2.8丈）",
          "剑川金华本镇的成衣尺寸：0 条，剑川仅 3 条尺制＋2 条相对描述",
          "孝服／白孝红孝黄孝尺幅：仍只有转述，不录入",
          "传统尺制的“围腰宽几尺几寸”式原文：仅 2 条约数（二尺四左右、五寸左右）"]:
    H.append(f"<li>{e(g)}</li>")
H.append("</ul>")

H.append("<div class='note'>本页为 CSV 台账的只读预览，用于 1280 / 390 两档宽度核对排版；口径与判据以 README、verification.md、review.csv 为准。</div>")
H.append("</div></body></html>")

os.makedirs(os.path.join(D, "report"), exist_ok=True)
open(os.path.join(D, "report", "index.html"), "w", encoding="utf-8").write("\n".join(H))
print("ok", len(dim), len(uni), len(fab), len(obj))
