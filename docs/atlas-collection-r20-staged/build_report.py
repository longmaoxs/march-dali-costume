#!/usr/bin/env python3
"""Build one offline, self-contained report (images inlined as data URIs)."""
import base64, csv, html, io, os
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = "/Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2/docs/atlas-collection-r20-staged"
OUT = os.path.join(BASE, "report")
os.makedirs(OUT, exist_ok=True)

ev = list(csv.DictReader(open(os.path.join(DOCS, "evidence.csv"), encoding="utf-8")))
dl = {r["record_id"]: r for r in csv.DictReader(open(os.path.join(DOCS, "dedup.csv"), encoding="utf-8"))}
cmp_rows = list(csv.DictReader(open(os.path.join(DOCS, "staged-vs-daily.csv"), encoding="utf-8")))
src = list(csv.DictReader(open(os.path.join(DOCS, "sources.csv"), encoding="utf-8")))

CATS = [("C1", "三月街民族节开幕式与巡游方阵"), ("C2", "州／县民族服饰展演、服饰大赛、非遗服饰秀与节庆舞台"),
        ("C3", "文旅演出与古城巡演"), ("C4", "设计比赛与『改良白族装』"), ("C5", "官方宣传图文与海报")]


def data_uri(path, width=820):
    with Image.open(os.path.join(BASE, path)) as im:
        im = im.convert("RGB")
        if im.width > width:
            im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=80, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


by_cat = {}
for r in ev:
    by_cat.setdefault(r["cat"], []).append(r)

cards = []
for code, name in CATS:
    rows = by_cat.get(code, [])
    if not rows:
        continue
    fams = []
    for r in rows:
        if r["family_id"] not in fams:
            fams.append(r["family_id"])
    cards.append(f'<h2>{code}　{html.escape(name)}<span class="c-n">{len(rows)} 幅 · {len(fams)} 个来源族</span></h2>')
    for fam in fams:
        grp = [r for r in rows if r["family_id"] == fam]
        head = grp[0]
        cards.append('<section class="grp">')
        cards.append(f'<h3>{html.escape(head["occasion"])}<span class="occ">{html.escape(head["venue"])}</span></h3>')
        cards.append(f'<p class="meta"><b>主办</b> {html.escape(head["organizer"])}　|　<b>年份</b> {html.escape(head["year"])}　|　'
                     f'{html.escape(head["channel"])}｜{html.escape(head["author"])}｜{html.escape(head["date"])}</p>')
        cards.append(f'<p class="basis"><b>来源</b>　{html.escape(head["title"])}　<a href="{html.escape(head["source_url"])}">原文</a></p>')
        for r in grp:
            d = dl.get(r["record_id"], {})
            cards.append('<div class="rec">')
            cards.append(f'<div class="ph"><img src="{data_uri(r["local_file"])}" alt="">'
                         f'<span class="tag">{r["record_id"]}</span></div>')
            cards.append('<div class="tx">')
            cards.append(f'<p class="cap"><b>图注</b>　{html.escape(r["caption"])}</p>')
            cards.append(f'<p class="sm"><b>原文依据</b>　{html.escape(r["caption_basis"])}</p>')
            cards.append(f'<p class="sm"><b>部件</b>　{html.escape(r["parts"])}</p>')
            cards.append(f'<p class="sm"><b>风格标注</b>　{html.escape(r["style_tag"])}（{html.escape(r["style_basis"])}）　'
                         f'<b>档</b> {r["evidence_grade"]}·{html.escape(r["grade_note"])}</p>')
            cards.append(f'<p class="sm"><b>相近已采形制</b>　{html.escape(r["near_form"])}　—　{html.escape(r["near_form_basis"])}</p>')
            cards.append(f'<p class="sm dim">授权：{html.escape(r["rights"])}｜净新 {html.escape(d.get("net_new", "?"))}｜'
                         f'旧账最近 dHash {html.escape(d.get("old_dhash64_nearest_distance", "?"))}</p>')
            cards.append('</div></div>')
        cards.append('</section>')

cmp_html = ['<h2>展演 vs 日常 对照<span class="c-n">12 个部件／维度</span></h2>',
            '<div class="tw"><table><thead><tr><th>部件／维度</th><th>展演样本（本册）</th><th>日常样本（r20-urban）</th>'
            '<th>银饰</th><th>层数</th><th>颜色饱和度</th><th>头饰高度</th></tr></thead><tbody>']
for r in cmp_rows:
    cmp_html.append(f'<tr><td><b>{html.escape(r["part"])}</b><br><span class="ref">{html.escape(r["refs"])}</span></td>'
                    f'<td>{html.escape(r["staged"])}</td><td>{html.escape(r["daily"])}</td>'
                    f'<td>{html.escape(r["silver"])}</td><td>{html.escape(r["layers"])}</td>'
                    f'<td>{html.escape(r["sat"])}</td><td>{html.escape(r["height"])}</td></tr>')
cmp_html.append('</tbody></table></div>')

src_html = ['<h2>来源<span class="c-n">%d 个来源族</span></h2>' % len(src),
            '<div class="tw"><table><thead><tr><th>编号</th><th>类别</th><th>主办方</th><th>年份</th><th>场合</th>'
            '<th>站点</th><th>净新</th></tr></thead><tbody>']
for r in src:
    src_html.append(f'<tr><td class="ref">{html.escape(r["source_id"])}</td><td>{r["cat"]}</td>'
                    f'<td>{html.escape(r["organizer"])}</td><td>{html.escape(r["year"])}</td>'
                    f'<td>{html.escape(r["occasion"])}</td><td>{html.escape(r["channel"])}</td>'
                    f'<td>{r["images_net_new"]}</td></tr>')
src_html.append('</tbody></table></div>')

net = sum(1 for r in ev)
cnt = {c: sum(1 for r in ev if r["cat"] == c) for c, _ in CATS}
organizers = sorted({(r["organizer"], r["year"]) for r in ev})

HTML = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>r20-staged 展演／赛事类白族服饰样本</title>
<style>
:root{{--ink:#1b1b1b;--dim:#6b6b6b;--line:#e2ded6;--bg:#faf8f4;--acc:#7a1f1f}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"PingFang SC","Songti SC",serif}}
header{{padding:28px 20px 10px;border-bottom:1px solid var(--line)}}
h1{{font-size:24px;margin:0 0 6px;letter-spacing:.5px}}
.sub{{color:var(--dim);font-size:13px}}
main{{padding:8px 20px 60px;max-width:1180px;margin:0 auto}}
h2{{font-size:18px;margin:34px 0 12px;padding-bottom:6px;border-bottom:2px solid var(--acc)}}
h2 .c-n{{font-size:12px;color:var(--dim);font-weight:400;margin-left:10px}}
h3{{font-size:15px;margin:20px 0 4px}}
h3 .occ{{font-size:12px;color:var(--dim);font-weight:400;margin-left:8px}}
.meta,.basis{{font-size:12.5px;color:var(--dim);margin:2px 0}}
.kpi{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}}
.kpi div{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px 14px;min-width:120px}}
.kpi b{{display:block;font-size:20px}}
.kpi span{{font-size:11.5px;color:var(--dim)}}
.grp{{margin:10px 0 26px}}
.rec{{display:grid;grid-template-columns:300px 1fr;gap:14px;background:#fff;border:1px solid var(--line);
border-radius:10px;padding:10px;margin:10px 0}}
.ph{{position:relative}}
.ph img{{width:100%;border-radius:6px;display:block}}
.tag{{position:absolute;left:6px;bottom:6px;background:rgba(0,0,0,.62);color:#fff;font-size:11px;padding:2px 6px;border-radius:4px}}
.cap{{margin:0 0 6px;font-size:14px}}
.sm{{margin:2px 0;font-size:12.5px;color:#3a3a3a}}
.dim{{color:var(--dim);font-size:11.5px}}
table{{border-collapse:collapse;width:100%;background:#fff;font-size:12.5px}}
th,td{{border:1px solid var(--line);padding:7px 8px;vertical-align:top;text-align:left}}
th{{background:#f2ede4;font-weight:600;white-space:nowrap}}
.tw{{overflow-x:auto}}
.ref{{color:var(--dim);font-size:11px}}
footer{{border-top:1px solid var(--line);padding:14px 20px;color:var(--dim);font-size:12px}}
@media(max-width:700px){{
 .rec{{grid-template-columns:1fr}}
 h1{{font-size:19px}}
 main{{padding:8px 12px 40px}}
}}
</style></head><body>
<header>
<h1>展演／赛事类白族服饰样本（r20-staged）</h1>
<div class="sub">机构化展演样本作为一个对照层：同一条「头帕—领褂—围腰—长裤」序列，在展演里被加高、加宽、加银、加层。</div>
</header>
<main>
<div class="kpi">
<div><b>{net}</b><span>净新登记（幅）</span></div>
<div><b>{cnt['C1']}</b><span>C1 开幕式／巡游</span></div>
<div><b>{cnt['C2']}</b><span>C2 展演／赛事／村晚</span></div>
<div><b>{cnt['C3']}</b><span>C3 文旅演出／巡演</span></div>
<div><b>{cnt['C4']}</b><span>C4 设计比赛／改良</span></div>
<div><b>{cnt['C5']}</b><span>C5 官方图文／海报</span></div>
<div><b>0 / 0</b><span>strict / publishable</span></div>
</div>
<p class="sub">判重口径：sha256 与媒体 URL 均不在旧账全集内，且与旧账 dHash64 最近 Hamming 距离 &gt; 4。旧账含 atlas-index-v2b 与各 worktree 的 r13–r20 台账（含 r20-urban-dali 日常那路，未重计）。</p>
{''.join(cards)}
{''.join(cmp_html)}
{''.join(src_html)}
</main>
<footer>仅登记公开网页可访问的展演图像；无著作权人书面授权，strict / publishable 一律 0，不作分发。</footer>
</body></html>"""

p = os.path.join(OUT, "index.html")
open(p, "w", encoding="utf-8").write(HTML)
print(p, len(HTML))
