#!/usr/bin/env python3
"""Build one offline, self-contained report (images inlined as data URIs)."""
import base64, csv, html, io, json, os
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = "/Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2/docs/atlas-collection-r19-benzhu"
OUT = os.path.join(BASE, "report")
os.makedirs(OUT, exist_ok=True)

ev = list(csv.DictReader(open(os.path.join(DOCS, "evidence.csv"), encoding="utf-8")))
dl = {r["record_id"]: r for r in csv.DictReader(open(os.path.join(DOCS, "image-delta.csv"), encoding="utf-8"))}
lit = list(csv.DictReader(open(os.path.join(DOCS, "literature.csv"), encoding="utf-8")))

ORDER = ["binchuan", "dali", "eryuan", "heqing", "jianchuan", "midu", "weishan", "yangbi", "yunlong"]
CN = {"binchuan": "宾川县", "dali": "大理市", "eryuan": "洱源县", "heqing": "鹤庆县", "jianchuan": "剑川县",
      "midu": "弥渡县", "weishan": "巍山县", "yangbi": "漾濞县", "yunlong": "云龙县"}


def data_uri(path, width=900):
    with Image.open(os.path.join(BASE, path)) as im:
        im = im.convert("RGB")
        if im.width > width:
            im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=82, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


groups = {}
for r in ev:
    groups.setdefault((r["county"], r["township"], r["village"]), []).append(r)

net = sum(int(dl[r["record_id"]]["net_new"]) for r in ev)
net_rows = [r for r in ev if dl[r["record_id"]]["net_new"] == "1"]
cc = {}
for r in net_rows:
    cc[r["county_cn"]] = cc.get(r["county_cn"], 0) + 1

cards = []
for county in ORDER:
    gs = {k: v for k, v in groups.items() if k[0] == county}
    if not gs:
        continue
    cards.append(f'<h2>{CN[county]}<span class="c-n">{sum(1 for r in net_rows if r["county"] == county)} 幅净新</span></h2>')
    for (c, tw, vil), rows in sorted(gs.items()):
        parts_ = [x for x in (tw, vil) if not x.startswith("未注")]
        head = "·".join(parts_) if parts_ else "村籍未注"
        if len(parts_) < 2:
            head += "（村籍仅到此级）"
        cards.append('<section class="grp">')
        cards.append(f'<h3>{html.escape(head)}<span class="occ">{html.escape(rows[0]["occasion"])}</span></h3>')
        cards.append(f'<p class="meta">{html.escape(rows[0]["channel"])}｜{html.escape(rows[0]["author"])}｜'
                     f'{html.escape(rows[0]["date"])}｜族属：{html.escape(rows[0]["ethnicity"])}</p>')
        cards.append(f'<p class="basis"><b>村籍依据</b>　{html.escape(rows[0]["village_basis"])}</p>')
        for r in rows:
            d = dl[r["record_id"]]
            new = d["net_new"] == "1"
            badge = "净新" if new else "判重"
            uri = data_uri(r["local_file"])
            eth_tag = "" if r["ethnicity"] == "白族" else f'<span class="tag g">{r["ethnicity"]}</span>'
            cards.append('<figure class="card">')
            cards.append(f'<img src="{uri}" alt="{html.escape(r["caption"])}" loading="lazy">')
            cards.append(f'<figcaption><div class="cap"><span class="rid">{r["record_id"]}</span>'
                         f'<span class="tag {badge}">{badge}</span><span class="tag g">证据档 {r["evidence_grade"]}</span>'
                         f'{eth_tag}</div>'
                         f'<p>{html.escape(r["caption"])}</p>'
                         f'<p class="sub">视角 {html.escape(r["view"])}　部位 {html.escape(r["parts"])}　主体 {html.escape(r["person_or_object"])}　'
                         f'{r["width"]}×{r["height"]}</p>'
                         f'<p class="sub">图注依据 {html.escape(r["caption_basis"])}｜去重 {html.escape(d["dedup_decision"])}（旧账 dHash 最近距离 {d["old_dhash64_nearest_distance"]}）</p>'
                         f'<p class="sub">来源 <a href="{html.escape(r["source_url"])}">{html.escape(r["source_url"])}</a></p>'
                         f'<p class="sub">权利：{html.escape(r["rights"])} — {html.escape(r["rights_note"])}</p>'
                         f'</figcaption></figure>')
        cards.append('</section>')

lit_rows = "".join(f'<tr><td>{l["id"]}</td><td>{html.escape(l["type"])}</td><td>{html.escape(l["claim"])}</td>'
                   f'<td>{html.escape(l["source"])}</td></tr>' for l in lit)

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#f5f3ef;color:#211c17;font:15px/1.62 -apple-system,"PingFang SC","Noto Sans SC",sans-serif}
.wrap{max-width:1140px;margin:0 auto;padding:40px 22px 64px}
h1{font-size:27px;margin:0 0 6px;letter-spacing:.5px}
.sub-t{color:#7a6f63;margin:0 0 26px;font-size:14px}
.kpis{display:flex;flex-wrap:wrap;gap:10px;overflow:hidden;margin:0 0 18px}
.kpi{background:#fff;border:1px solid #e6e0d6;border-radius:10px;padding:10px 14px;min-width:104px}
.kpi b{display:block;font-size:21px;line-height:1.2}
.kpi span{color:#7a6f63;font-size:12px}
h2{font-size:20px;margin:34px 0 10px;padding-bottom:6px;border-bottom:2px solid #d8cfc2;display:flex;justify-content:space-between;align-items:baseline}
.c-n{font-size:12px;font-weight:400;color:#8a7d6d}
.grp{background:#fff;border:1px solid #e6e0d6;border-radius:12px;padding:16px 16px 6px;margin:0 0 16px}
h3{font-size:16px;margin:0 0 4px}
.occ{display:block;font-size:12.5px;font-weight:400;color:#8a5a3b;margin-top:3px}
.meta{margin:2px 0 6px;font-size:12px;color:#8a7d6d}
.basis{font-size:12.5px;color:#4a4139;background:#faf7f2;border-left:3px solid #c9a06a;padding:7px 9px;margin:6px 0 12px}
.card{margin:0 0 18px}
.card img{width:100%;height:auto;border-radius:8px;display:block;background:#eee}
figcaption{margin-top:8px}
.cap{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:5px}
.rid{font-family:ui-monospace,Menlo,monospace;font-size:11.5px;color:#7a6f63}
.tag{font-size:11px;padding:1px 7px;border-radius:99px;border:1px solid #d8cfc2;color:#5c534a}
.tag.净新{background:#eaf3ea;border-color:#bcd6bc;color:#2f5c33}
.tag.判重{background:#f6ecec;border-color:#e0c4c4;color:#7a3b3b}
.tag.g{background:#f2efe9}
figcaption p{margin:0 0 3px;font-size:13.5px}
.sub{font-size:12px;color:#7a6f63;word-break:break-all}
.sub a{color:#8a5a3b}
.tbl{overflow-x:auto;-webkit-overflow-scrolling:touch}
table{width:100%;min-width:520px;border-collapse:collapse;font-size:12.5px;background:#fff}
img{max-width:100%}
th,td{border:1px solid #e6e0d6;padding:6px 8px;text-align:left;vertical-align:top}
th{background:#f0ece4}
@media(max-width:520px){
 .wrap{padding:22px 12px 44px}h1{font-size:21px}h2{font-size:17px}
 .kpi{min-width:calc(50% - 6px)}.grp{padding:12px 12px 4px}
 figcaption p{font-size:13px}.sub{font-size:11.5px}
}
"""

doc = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>r19 本主信仰·接本主 采集账</title><style>{CSS}</style></head><body><div class="wrap">
<h1>r19 · 本主信仰／接本主 图证采集账</h1>
<p class="sub-t">大理州全境 12 县市逐镇逐村检索 ｜ 净新 {net} 幅 ／ 登记 {len(ev)} 幅 ｜ strict 0 · publishable 0（无著作权授权出处）</p>
<div class="kpis"><div class="kpi"><b>{net}</b><span>净新（new-research）</span></div>
<div class="kpi"><b>{len(ev)-net}</b><span>判重（旧账已有）</span></div>
<div class="kpi"><b>{len(cc)} / 12</b><span>有净新的县市</span></div>
<div class="kpi"><b>{sum(1 for r in ev if r['evidence_grade']=='A')}</b><span>证据档 A</span></div>
<div class="kpi"><b>0</b><span>strict / publishable</span></div></div>
<p class="basis"><b>口径</b>　净新＝媒体 URL 未见旧账、sha256 不重复、且与全库 dHash64 最近距离＞4。strict 与 publishable 一律 0：所有图仅“公开网页可访问”，无著作权人书面授权、无可核身份凭据，只作研究登记，不推送、不再分发。村籍只认原文（标题/正文/图注）写明的自然村；原文只到乡镇或寺庙的记“未注”，不计入村。</p>
{''.join(cards)}
<h2>佐证文献（未取得图片者，仅作村籍／会期／仪程旁证）</h2>
<div class="tbl"><table><thead><tr><th>ID</th><th>类型</th><th>要点</th><th>出处</th></tr></thead><tbody>{lit_rows}</tbody></table></div>
<h2>仍为 0 的县与未取到的场合</h2>
<p class="basis">祥云、永平两县净新 0：祥云只检索到禾甸米甸土主庙会（土主≠本主）与彝族哑巴节；永平未见本主场合公开图文。鹤庆仅有六合彝族白依支系密息会（非白族），松桂、金墩、辛屯未取到。洱源邓川、茈碧未取得队伍图；云龙长新未取得。美篇相册、搜狐、今日头条图片均防盗链或需 JS 渲染，未绕墙，已计入 search-log。</p>
</div></body></html>"""

p = os.path.join(OUT, "index.html")
open(p, "w", encoding="utf-8").write(doc)
print(json.dumps({"path": p, "bytes": os.path.getsize(p), "images": len(ev), "net": net}, ensure_ascii=False))
