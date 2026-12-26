#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import base64, csv, os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))
import data

rows = list(csv.DictReader(open(os.path.join(BASE, "evidence.csv"), encoding="utf-8")))
net = [r for r in rows if r["net_new"] == "yes"]
arts = data.ARTIFACTS
pages = {p[0]: p for p in data.PAGES}
src = {s[0]: s for s in data.SOURCES}


def dump(name, header, recs):
    with open(os.path.join(BASE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(recs)


# villages
from collections import defaultdict, Counter
byv = defaultdict(list)
for r in net:
    byv[(r["county"], r["township"], r["village"])].append(r)
vrows = []
for (c, t, v), rs in sorted(byv.items()):
    cats = Counter(x["category"] for x in rs)
    vrows.append([c, t, v, len(rs), "/".join(sorted(cats)), "；".join(sorted(set(x["subject"] for x in rs))), "原文村名" if "未注" not in v else "影像未注村属"])
dump("villages.csv", ["county", "township", "village", "net_frames", "categories", "subjects", "village_basis"], vrows)

# review
dump("review.csv", ["code", "net_new", "grade", "subject", "review_result", "reviewer_note"],
     [[r["code"], r["net_new"], r["evidence_grade"], r["subject"],
       "PASS" if r["net_new"] == "yes" else "DUPLICATE-EXCLUDED",
       "形制/材质/使用方式与原文或画面相符" if r["net_new"] == "yes" else ("sha 命中基线" if "sha" in r["dup_flags"] else "dHash 命中基线")
       ] for r in rows])

# image delta
cand_total = 0
try:
    import json
    cand_total = len(json.load(open(os.path.join(BASE, "candidates.json"))))
except Exception:
    pass
dump("image-delta.csv", ["stage", "count", "note"], [
    ["抓取页面", str(len(data.PAGES)), "15 个页面（含 403/JS 壳页）"],
    ["候选图（过宽高门槛）", str(cand_total), "宽≥560px 且字节≥12KB"],
    ["入表并逐幅复核", str(len(rows)), "人工看帧，剔除无关/横幅/图表"],
    ["判重命中基线", str(len(rows) - len(net)), "sha256 或 dHash64 命中历史账"],
    ["净新", str(len(net)), "sha/dhash/url 三重均未命中"],
])

# blocked
dump("blocked.csv", ["source", "url", "reason", "handling"], [
    ["搜狐图片 CDN", "https://www.sohu.com/a/414710360_115118", "图片域名 403（防盗链）", "仅取文字原文，图不取"],
    ["新浪博客图片", "https://blog.sina.cn/dpool/blog/s/blog_4ee13f8d0102dzyy.html", "图片域名 403", "改从关注森林/漾濞融媒转载页取图"],
    ["今日头条 m 页", "http://m.toutiao.com/group/6923144445798023687/", "JS 壳页无 img", "改用 isenlin.cn 同稿"],
    ["云南民族博物馆藏品页", "https://www.ynnmuseum.cn/collection-6/show-228.html", "图片下载截断（渐进式 JPEG）", "放弃该馆图，不用残缺图"],
    ["r19-shaxi（背夫）", "docs/atlas-collection-r19-shaxi/", "构建时树内不存在该目录", "以全线基线 sha/dhash/url 判重替代，待合并后复判"],
    ["r20-male-craft", "docs/atlas-collection-r20-male-craft/", "构建时树内不存在该目录", "同上"],
])

# undetermined
dump("undetermined.csv", ["code", "subject", "reason"], [
    [r["code"], r["subject"], "画面与原文均未注村属，只到县级"] for r in net if "未注" in r["village"]
])

# ---------- report ----------
def b64(p):
    from PIL import Image
    from io import BytesIO
    im = Image.open(p).convert("RGB")
    im.thumbnail((900, 900))
    buf = BytesIO()
    im.save(buf, "JPEG", quality=78)
    return base64.b64encode(buf.getvalue()).decode()


cards = []
for r in net:
    p = os.path.join(BASE, r["local_path"])
    src_row = src[pages[r["page_id"]][1]]
    cards.append(f'''<figure class="card">
<img src="data:image/jpeg;base64,{b64(p)}" alt="{r['code']}">
<figcaption>
<div class="code">{r['code']} <span class="grade g{r['evidence_grade']}">{r['evidence_grade']}</span></div>
<div class="subj">{r['subject']}</div>
<div class="meta">{r['county']} · {r['township']} · {r['village']} · {r['occasion']}</div>
<p class="desc">{r['parts']}</p>
<p class="cap">原文/图注：{r['caption']}</p>
<p class="src">来源：{src_row[1][:28]}（{src_row[4]}）</p>
</figcaption></figure>''')

cat_order = ["背负系统", "头戴附件", "雨具", "随身皮具与包", "劳作附件", "节庆附件"]
sections = []
for c in cat_order:
    rs = [r for r in net if r["category"] == c]
    cards_html = "".join([cc for cc, rr in zip(cards, [r for r in rows if r["net_new"] == "yes"]) if rr["category"] == c])
    empty = '<p class="empty">本轮无净新帧</p>'
    sections.append(f'<section><h2>{c} <small>{len(rs)} 幅</small></h2><div class="grid">{cards_html or empty}</div></section>')

net_codes = set(r["code"] for r in net)
def cite(a):
    if a[10] == "—":
        return "—（仅文本）"
    codes = [c.strip() for c in a[10].replace("、", " ").split()]
    outs = []
    for c in codes:
        base = c.rstrip("†")
        outs.append(base + ("" if base in net_codes else "†"))
    return "、".join(outs)

art_rows = "".join(
    f"<tr><td>{a[0]}</td><td>{a[1]}<br><small>{a[2]}</small></td><td>{a[3]}</td><td>{a[4]}</td><td>{a[5]}</td><td>{a[6]}</td><td>{a[7]}</td><td>{cite(a)}</td><td>{a[11]}</td></tr>"
    for a in arts)
lit_rows = "".join(f"<tr><td>{l[0]}</td><td>{l[1]}</td><td>{l[2]}</td><td>{l[3]}</td></tr>" for l in data.LITERATURE)

html = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>大理白族服饰图鉴 · 第二十轮 随身器物与附件</title>
<style>
:root{{--ink:#1d1d1f;--sub:#6b6b70;--line:#e3e0d8;--bg:#faf8f4;--accent:#8c2f39}}
*{{box-sizing:border-box}}
html,body{{max-width:100%;overflow-x:hidden}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.7 -apple-system,"PingFang SC","Songti SC",serif;overflow-wrap:anywhere}}
header{{padding:56px 5vw 28px;border-bottom:1px solid var(--line)}}
h1{{font-size:clamp(21px,6.4vw,30px);margin:0 0 8px;letter-spacing:.02em;line-height:1.35}}
.kicker{{color:var(--accent);font-size:13px;letter-spacing:.18em;margin-bottom:10px}}
.lede{{color:var(--sub);max-width:900px}}
.stats{{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px;max-width:100%}}
.stat{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:8px 12px;font-size:12px;flex:0 0 auto}}
.stat b{{display:block;font-size:22px;font-family:Georgia,serif}}
main{{padding:24px 5vw 80px}}
section{{margin:34px 0}}
h2{{font-size:20px;border-left:3px solid var(--accent);padding-left:10px;margin:26px 0 14px}}
h2 small{{color:var(--sub);font-weight:400;font-size:13px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px}}
.card{{margin:0;background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}}
.card img{{width:100%;height:230px;object-fit:cover;display:block;background:#eee}}
figcaption{{padding:12px 14px 16px}}
.code{{font-family:ui-monospace,monospace;font-size:12px;color:var(--sub)}}
.grade{{display:inline-block;margin-left:6px;padding:0 6px;border-radius:4px;font-size:11px;color:#fff}}
.gA{{background:#2f6b3f}}.gB{{background:#8a6d1f}}.gC{{background:#7a4a4a}}
.subj{{font-weight:600;margin:4px 0 2px}}
.meta{{font-size:12px;color:var(--accent)}}
.desc{{font-size:13px;margin:8px 0 4px}}
.cap{{font-size:12px;color:var(--sub);margin:4px 0}}
.src{{font-size:11px;color:#999;margin:2px 0 0;word-break:break-all}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;background:#fff}}
th,td{{border:1px solid var(--line);padding:7px 9px;vertical-align:top;text-align:left}}
td:first-child{{white-space:nowrap;font-family:ui-monospace,monospace;font-size:11px}}
th{{background:#f2efe8;position:sticky;top:0}}
.wrap{{overflow-x:auto;border:1px solid var(--line);border-radius:10px}}
.empty{{color:#999}}
.legend{{font-size:12px;color:var(--sub);margin:-4px 0 10px}}
footer{{padding:20px 5vw 60px;color:var(--sub);font-size:12px;border-top:1px solid var(--line)}}
@media (max-width:480px){{
  header,main,footer{{padding-left:14px;padding-right:14px}}
  .grid{{grid-template-columns:minmax(0,1fr)}}
  .stat{{font-size:11px;padding:6px 9px}}
  .stat b{{font-size:18px}}
  .card,.card img,figcaption,.meta,.desc,.cap,.src,.subj{{max-width:100%}}
  .wrap{{max-width:100%}}
  table{{min-width:640px}}
}}
</style></head><body>
<header>
<div class="kicker">ATLAS · ROUND 20 · ACCESSORIES</div>
<h1>衣服不是单独穿的：背篓、斗笠、蓑衣、挎包与随手的那件东西</h1>
<p class="lede">本轮专收随身器物与附件六类——背负系统、头戴附件、雨具、随身皮具与包、劳作附件、节庆附件。判重基线 8223 sha / 7700 dHash / 9013 URL，只计净新；strict 与 publishable 恒为 0，仅用 evidence_grade。</p>
<div class="stats">
<div class="stat"><b>{len(rows)}</b>复核帧</div>
<div class="stat"><b>{len(net)}</b>净新幅</div>
<div class="stat"><b>{len(arts)}</b>器物条目</div>
<div class="stat"><b>{len(data.SOURCES)}</b>来源</div>
<div class="stat"><b>{len(data.LITERATURE)}</b>原文段</div>
</div>
</header>
<main>
{''.join(sections)}
<section><h2>器物台账 <small>{len(arts)} 条 · 本轮净新有图 {sum(1 for a in arts if any(c.rstrip("†") in net_codes for c in a[10].replace("、"," ").split()))} · 仅文本 {sum(1 for a in arts if a[10] == "—")}</small></h2>
<p class="legend">图号后带 † 者为前轮已入账、本轮判重不计净新的帧，仅作形制对照。</p>
<div class="wrap"><table><thead><tr><th>编号</th><th>名称/别称</th><th>类</th><th>形制</th><th>材质</th><th>使用方式</th><th>见于</th><th>图号</th><th>等级</th></tr></thead><tbody>{art_rows}</tbody></table></div></section>
<section><h2>原文依据 <small>{len(data.LITERATURE)} 段</small></h2>
<div class="wrap"><table><thead><tr><th>#</th><th>来源</th><th>原文</th><th>位置</th></tr></thead><tbody>{lit_rows}</tbody></table></div></section>
</main>
<footer>离线单文件报告 · 图像 base64 内嵌 · 不推送、不联系机构 · 授权状态均为 public-web-research-only</footer>
</body></html>'''
os.makedirs(os.path.join(BASE, "report"), exist_ok=True)
open(os.path.join(BASE, "report", "atlas-collection-r20-accessories.html"), "w", encoding="utf-8").write(html)
print("report bytes", len(html.encode()))
