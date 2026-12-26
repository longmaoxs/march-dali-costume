# -*- coding: utf-8 -*-
"""由 voices.csv / by-craft.csv 生成 report/index.html（1280/390 双视口可读）"""
import csv, os, html, collections

D = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(D, "voices.csv"), encoding="utf-8-sig")))
by = list(csv.DictReader(open(os.path.join(D, "by-craft.csv"), encoding="utf-8-sig")))

crafts = [b["craft"] for b in by]
groups = collections.OrderedDict((c, []) for c in crafts)
for r in rows:
    groups[r["craft"]].append(r)

e = html.escape
parts = []
parts.append("""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>R20 工匠口述原文台账</title>
<style>
:root{--ink:#1b2430;--sub:#5b6675;--line:#e2e6ec;--bg:#f6f7f9;--accent:#2b5c8a;--warn:#8a5a2b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.75 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 64px}
h1{font-size:22px;margin:0 0 6px;letter-spacing:.01em}
.sub{color:var(--sub);font-size:13px;margin:0 0 20px}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 22px;padding:0;list-style:none}
.stats li{background:#fff;border:1px solid var(--line);border-radius:10px;padding:8px 12px;font-size:13px}
.stats b{font-size:17px;color:var(--accent);margin-right:4px}
h2{font-size:16px;margin:30px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h2 span{color:var(--sub);font-weight:400;font-size:13px;margin-left:8px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:12px}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.q{margin:0 0 10px;font-size:15px;line-height:1.8}
.q::before{content:"“";color:#b9c4d2;font-size:20px;margin-right:2px}
.q::after{content:"”";color:#b9c4d2;font-size:20px;margin-left:2px}
.who{font-size:13px;color:var(--ink);font-weight:600}
.meta{font-size:12px;color:var(--sub);margin-top:2px}
.tag{display:inline-block;font-size:11px;line-height:1.6;padding:1px 7px;border-radius:20px;
 border:1px solid var(--line);color:var(--sub);margin-right:6px}
.gA{border-color:#9dc0a0;color:#2f6b3a}.gB{border-color:#b9c4d2}.gC{border-color:#d9c3a3;color:#8a5a2b}
table{width:100%;border-collapse:collapse;background:#fff;font-size:13px}
.scroll{overflow-x:auto;border:1px solid var(--line);border-radius:10px}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:#f0f3f7;font-weight:600;white-space:nowrap}
.note{background:#fff;border:1px solid var(--line);border-left:3px solid var(--warn);
 border-radius:8px;padding:12px 14px;font-size:13px;color:var(--sub)}
@media (max-width:520px){
 .wrap{padding:18px 14px 48px}
 h1{font-size:19px}
 .cards{grid-template-columns:1fr}
 .card{padding:12px 13px}
 .scroll table{min-width:660px}
 .q{font-size:14.5px}
}
</style></head><body><div class="wrap">""")

parts.append("<h1>R20 工匠口述原文台账</h1>")
parts.append("<p class='sub'>只收已公开发表的传承人口述；引号内为原文逐字照录；strict=0、publishable=0，仅用 evidence_grade。</p>")
parts.append("<ul class='stats'>")
parts.append(f"<li><b>{len(rows)}</b>条口述</li>")
parts.append(f"<li><b>{len({r['speaker'] for r in rows})}</b>位说话人</li>")
parts.append(f"<li><b>{len(set(r['source_id'] for r in rows))}</b>种出处</li>")
parts.append(f"<li><b>{sum(1 for r in rows if r['evidence_grade']=='A')}</b>条 A 级</li>")
parts.append("</ul>")

parts.append("<div class='note'>本页为 CSV 台账的只读预览，用于 1280 / 390 两档宽度核对排版；口径与判据以 voices.csv、review.csv、verification.md 为准。</div>")

parts.append("<h2>六类分布</h2><div class='scroll'><table><thead><tr><th>类别</th><th>条数</th><th>说话人</th><th>级别构成</th><th>主要缺口</th></tr></thead><tbody>")
for b in by:
    parts.append("<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
        e(b["craft"]), e(b["quote_count"]), e(b["speaker_count"]), e(b["inheritance_mix"]), e(b["gap"])))
parts.append("</tbody></table></div>")

for c in crafts:
    g = groups[c]
    parts.append(f"<h2>{e(c)}<span>{len(g)} 条 / {len({r['speaker'] for r in g})} 人</span></h2>")
    parts.append("<div class='cards'>")
    for r in g:
        parts.append("<article class='card'>")
        parts.append(f"<p class='q'>{e(r['quote_verbatim'])}</p>")
        parts.append(f"<div class='who'>{e(r['speaker'])}　<span class='tag'>{e(r['inheritance_level'])}</span><span class='tag g{r['evidence_grade']}'>{r['evidence_grade']}</span></div>")
        parts.append(f"<div class='meta'>{e(r['speaker_identity'])}｜{e(r['place'])}</div>")
        parts.append(f"<div class='meta'>{e(r['source_title'])}｜{e(r['source_media'])}｜{e(r['source_date'])}｜{r['voice_id']}</div>")
        parts.append("</article>")
    parts.append("</div>")

parts.append("</div></body></html>")
open(os.path.join(D, "report", "index.html"), "w", encoding="utf-8").write("\n".join(parts))
print("ok")
