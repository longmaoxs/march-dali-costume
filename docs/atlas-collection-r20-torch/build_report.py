# -*- coding: utf-8 -*-
import csv, os, html, collections, json
ROOT = os.path.dirname(os.path.abspath(__file__))
R = lambda p: list(csv.DictReader(open(os.path.join(ROOT, p), encoding="utf-8")))
rows = R("evidence.csv")
tp = R("text-passages.csv")
cov = R("coverage.csv")
gap = R("gap-fill-report.csv")
src = R("sources.csv")
ded = R("dedup.csv")

E = html.escape
g = collections.Counter(r["evidence_grade"] for r in rows)
county = collections.OrderedDict()
for r in rows:
    c = r["branch"].split("·")[2] if r["branch"].count("·") >= 2 else r["branch"]
    county.setdefault(c, []).append(r)

ROLE_GROUP = [
    ("点火／引火者", ["引火者", "点火者", "拉索固定者"]),
    ("竖火把者（含扛杆）", ["竖火把者"]),
    ("扎火把者", ["扎火把者"]),
    ("运料／备料者", ["运料者", "备木香者"]),
    ("持小火把者", ["持小火把者", "撒松香者"]),
    ("绕火把／打歌者", ["绕火把者", "打歌者"]),
    ("祭火把者（焚香／供桌）", ["祭火把者", "焚香者"]),
    ("抢果者", ["抢果者"]),
    ("演出者（火把舞／队列）", ["演出者"]),
    ("泛舟／放灯者", ["泛舟", "放灯者"]),
    ("围观者", ["围观者", "给人围观"]),
]
rg = collections.Counter()
for r in rows:
    role = r["role"].split("（")[0]
    for label, keys in ROLE_GROUP:
        if any(role.startswith(k) for k in keys):
            rg[label] += 1
            break
obj_n = sum(1 for r in rows if "器物" in r["occasion"] or r["role"].startswith("—"))

CSS = """
:root{--ink:#1b1b1b;--mute:#6b6259;--line:#ddd5c9;--bg:#fbf9f5;--accent:#8c3a1e;--card:#fff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.7 -apple-system,"PingFang SC","Hiragino Sans GB","Source Han Sans SC",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 60px}
header.top{border-bottom:2px solid var(--ink);padding-bottom:14px;margin-bottom:22px}
h1{font-size:24px;margin:0 0 6px;letter-spacing:.02em}
.sub{color:var(--mute);font-size:13px}
h2{font-size:18px;margin:34px 0 10px;padding-left:10px;border-left:4px solid var(--accent)}
h3{font-size:15px;margin:20px 0 8px;color:var(--accent)}
p,li{font-size:14px}
.kpi{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:18px 0}
.kpi div{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px}
.kpi b{display:block;font-size:22px;line-height:1.2}
.kpi span{font-size:12px;color:var(--mute)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));gap:14px;margin-top:10px}
figure{margin:0;background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden;display:flex;flex-direction:column}
figure img{width:100%;height:170px;object-fit:cover;display:block;background:#eee}
figcaption{padding:8px 10px 10px;font-size:12.5px;line-height:1.55}
figcaption .rid{font-family:ui-monospace,Menlo,monospace;font-size:11px;color:var(--mute)}
figcaption .loc{color:var(--accent);font-weight:600}
.tag{display:inline-block;font-size:11px;padding:0 6px;border-radius:9px;border:1px solid var(--line);color:var(--mute);margin-right:4px}
.gA{background:#e8f3ea;border-color:#7aa982;color:#2f6b3c}
.gB{background:#fdf3e3;border-color:#d8b271;color:#8a5c14}
.gC{background:#eef0f3;border-color:#a9b2bd;color:#556}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:8px;background:var(--card)}
th,td{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}
th{background:#f1ece3;font-weight:600}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
blockquote{margin:8px 0;padding:8px 12px;border-left:3px solid var(--accent);background:#fff;font-size:13px;color:#333}
.note{background:#fff8ec;border:1px solid #e6d3b3;border-radius:8px;padding:10px 12px;font-size:13px}
ul{padding-left:20px}
@media(max-width:640px){
 .wrap{padding:16px 12px 40px}
 h1{font-size:19px}
 .kpi{grid-template-columns:repeat(2,1fr)}
 .grid{grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}
 figure img{height:132px}
 figcaption{font-size:11.5px;padding:6px 8px 8px}
 h2{font-size:16px}
}
"""


def card(r):
    cls = "g" + r["evidence_grade"]
    return f"""<figure>
<img src="thumbs/{r['record_id']}.jpg" alt="{E(r['item_title'])}" loading="lazy">
<figcaption>
<span class="rid">{r['record_id']} · {E(r['family_id'])}</span><br>
<span class="loc">{E(r['locality'])}</span><br>
{E(r['caption'])}<br>
<span class="tag {cls}">{r['evidence_grade']}</span><span class="tag">{E(r['occasion'].replace('节庆·火把节','火把节'))}</span>
</figcaption></figure>"""


parts = [f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>atlas-collection-r20-torch · 火把节专项图录</title><style>{CSS}</style></head><body><div class="wrap">
<header class="top">
<h1>火把节专项：着装 · 器物 · 角色 · 逐县逐村</h1>
<div class="sub">atlas-collection-r20-torch ｜ 大理白族服饰图鉴 · v4 缺口补齐第 20 轮 ｜ 采集日 2026-12-26 ｜ 全部证据 internal-only</div>
</header>

<div class="kpi">
<div><b>{len(rows)}</b><span>净新幅数（已去重）</span></div>
<div><b>{obj_n}</b><span>器物记录</span></div>
<div><b>{len(rg)}</b><span>角色类别</span></div>
<div><b>{len(tp)}</b><span>文字段落</span></div>
</div>

<div class="note"><b>一句话结论：</b>火把节之所以“拍不出来”，不是没人去，而是<b>没人白天拍穿衣、夜里只拍火</b>——现有图几乎全是夜间火光帧，服饰只能判到“有无／明度”；真正能读出服装结构的 11 帧，全部出自<b>白天</b>（周城盛装、挖色点火与打歌、萂村焚香、西湖放灯）。器物证据反而充裕（扎法、升斗、彩旗、木香都有实物）。角色层面最缺“抱小孩绕火把”与“唱调子”两类，只有文字、没有影像。</div>

<h2 id='sec-grade'>一、证据分级与口径</h2>
<p>strict 与 publishable 一律为 <b>0</b>；只用 evidence_grade。A＝{g['A']} 帧（正文明确“盛装”或角色明确＋日间可辨色＋三件以上组件可逐项指认），B＝{g['B']} 帧（官方来源＋场合明确＋可指认组件，但缺逐图图注或色名受压），C＝{g['C']} 帧（夜间／剪影／人物过小／便装，只记“有无”与明度）。</p>

<h2 id='sec-gallery'>二、逐县图录</h2>"""]
for c, rs in county.items():
    parts.append(f"<h3>{E(c)}（{len(rs)} 帧）</h3><div class='grid'>")
    parts.append("".join(card(r) for r in rs))
    parts.append("</div>")

parts.append("<h2 id='sec-roles'>三、角色清单</h2><div class='scroll'><table><tr><th>角色类别</th><th>帧数</th><th>代表帧</th></tr>")
for label, n in rg.most_common():
    ids = [r["record_id"] for r in rows if any(r["role"].split("（")[0].startswith(k) for k in
           dict(ROLE_GROUP)[label])][:4]
    parts.append(f"<tr><td>{label}</td><td>{n}</td><td>{'、'.join(ids)}</td></tr>")
parts.append("</table></div>")

parts.append("<h2 id='sec-objects'>四、器物：各县扎法与缀饰对照</h2><div class='scroll'><table><tr><th>县／村</th><th>扎法</th><th>升斗</th><th>缀饰</th><th>出处</th></tr>"
             "<tr><td>大理·周城</td><td>树干为心，麦秆与竹子，环捆树枝，全村 100 余人共扎 11 把，4 米多高</td><td>升斗置顶，取“步步高升”</td><td>五彩三角旗、火把梨、李子、水果</td><td>TP-03／TP-19</td></tr>"
             "<tr><td>剑川</td><td>松树为杆，粗铁丝一圈圈捆树枝</td><td>斗写“五谷丰登”，四角挂海棠果；生男扎“金童”、生女扎“斗”</td><td>花红果、海棠果、五彩旗、南瓜花</td><td>TP-08／TP-09／TP-29</td></tr>"
             "<tr><td>鹤庆</td><td>一般 12 台，闰年 13 台，分层捆扎并拉索固定</td><td>顶部扎裱三个斗，题“风调雨顺、五谷丰登、人寿年丰”</td><td>彩色布条</td><td>TP-12</td></tr>"
             "<tr><td>洱源（含西湖）</td><td>广场竖大火把；西湖为舟上耍火把</td><td>升斗＋红流苏</td><td>五彩纸幡、彩旗、红灯笼</td><td>TP-20／TP-16</td></tr>"
             "<tr><td>宾川·萂村</td><td>喜得贵子人家备杆与柴，村中心集中扎制，新婚家庭全员参与，姑娘装饰</td><td>纸篾三层升斗，寓意“连升三级”</td><td>彩旗、火把梨、山楂</td><td>TP-33</td></tr>"
             "<tr><td>大理·大关邑</td><td>城区十余米主火把</td><td>顶端高悬升斗</td><td>火把梨、花红果、海棠果，彩线系挂</td><td>TP-18</td></tr>"
             "</table></div>")

parts.append("<h2 id='sec-light'>五、夜拍对判读的影响（本轮最硬的一条方法学结论）</h2>")
parts.append("<ul><li>57 帧中 <b>36 帧</b>为夜间或黄昏，其中 20 帧为 C 级——服饰只能判“有没有头帕／大身是浅色还是深色”。</li>"
             "<li>火光是橙色单光源，会把白布染成橙、把蓝布压成黑；因此凡夜间帧，<b>色名一律不记</b>，只在与同页日间帧对照后才写色（如 R20T-035 与 R20T-034 互证）。</li>"
             "<li>撒松香、绕火把、打歌这些“最火把节”的动作，恰恰全在夜里，所以<b>器物与角色能拍到，服装结构拍不到</b>——这是 58 格缺口长期填不满的直接原因，不是没人去现场。</li>"
             "<li>反过来，白天的帧几乎都是“准备阶段”（扎火把、搬杆、焚香、放灯），人物多在劳作，穿的是便装。真正的“盛装”只在两处白天出现：周城竖火把观礼、挖色文艺演出与打歌。</li></ul>")

parts.append("<h2 id='sec-text'>六、文字依据（逐段摘原文）</h2>")
parts.append("<div class='scroll'><table><tr><th>TP</th><th>出处</th><th>原文</th><th>支撑</th></tr>")
for t in tp:
    parts.append(f"<tr><td>{t['tp_id']}</td><td>{E(t['source'])}<br><span style='color:#8a8178'>{E(t['locator'])}</span></td>"
                 f"<td>「{E(t['quote'])}」</td><td>{E(t['topic'])}</td></tr>")
parts.append("</table></div>")

parts.append("<h2 id='sec-cov'>七、覆盖与缺口</h2><div class='scroll'><table><tr><th>县</th><th>乡镇</th><th>村</th><th>帧数</th><th>A</th><th>B</th><th>C</th><th>缺口</th></tr>")
for c in cov:
    parts.append(f"<tr><td>{E(c['county'])}</td><td>{E(c['town'])}</td><td>{E(c['village'])}</td><td>{c['records']}</td>"
                 f"<td>{c['grade_A']}</td><td>{c['grade_B']}</td><td>{c['grade_C']}</td><td>{E(c['gap_note'])}</td></tr>")
parts.append("</table></div>")

parts.append("<h2 id='sec-gap'>八、五个问题逐条回答</h2>")
parts.append("<div class='scroll'><table><tr><th>缺口</th><th>问题</th><th>状态</th><th>结论</th><th>下一步</th></tr>")
for x in gap:
    parts.append(f"<tr><td>{x['gap_id']}</td><td>{E(x['question'])}</td><td>{E(x['state'])}</td>"
                 f"<td>{E(x['finding'])}</td><td>{E(x['next_step'])}</td></tr>")
parts.append("</table></div>")

parts.append("<h2 id='sec-dedup'>九、去重与被排除的候选</h2>")
parts.append("<p>基线：atlas-index-v2b 全部历史 evidence.csv（62 份文件去重后 6077 行，3485 个 sha256、1847 个 dhash）。候选 59 帧，剔除 2 帧：</p>"
             "<ul>" + "".join(f"<li>{E(d['cand_id'])}（{E(d['locality'])}，{E(d['occasion'])}）——{E(d['exclude_reason'])}；"
                              f"其中周城女童帧已在前轮 R14-001 计入，剑川火把火头帧已在 r13-jianchuan 计入，本轮不重复计。</li>"
                              for d in ded) + "</ul>")
parts.append("<p>另排除：太邑彝族乡 6 帧、吊草村 5 帧（彝族，非白族）、朋友圈截图 5 帧（来源不明）、航拍与风景 4 帧、"
             "广告与版式图 3 帧、&lt;240px 缩略图 9 帧。云龙团结乡 2 帧与萂村表演队列 1 帧因族属未注，只作 C 级登记，明确写“不作白族服饰样本”。</p>")

parts.append("<h2 id='sec-src'>十、来源清单</h2><div class='scroll'><table><tr><th>ID</th><th>来源</th><th>层级</th><th>发布</th><th>图／用</th><th>说明</th></tr>")
for s in src:
    parts.append(f"<tr><td>{s['family_id']}</td><td><a href='{E(s['url'])}'>{E(s['name'])}</a></td><td>{E(s['level'])}</td>"
                 f"<td>{s['published_at']}</td><td>{s['images_found']}／{s['images_used']}</td><td>{E(s['note'])}</td></tr>")
parts.append("</table></div>")

parts.append("<p class='sub' style='margin-top:26px'>所有影像版权归原媒体／摄影者，本页仅为内部判读用缩略图（≤760px），不对外分发；strict＝0，publishable＝0。</p>")
parts.append("</div></body></html>")

open(os.path.join(ROOT, "report", "index.html"), "w", encoding="utf-8").write("".join(parts))
print("html written", len("".join(parts)))
