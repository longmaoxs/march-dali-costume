#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r20-republican 校验 + 离线报告生成（可复跑）。
用法：cd docs/atlas-texts-r20-republican && python3 build_report.py
产物：report.html、qa.json（同目录），并打印核验摘要。
"""
import csv, json, hashlib, html, re, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
RAW = REPO / "evidence/cache/atlas-texts-r20-republican/raw"

def rows(name):
    with open(HERE / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))

def norm(s):
    return re.sub(r"\s+", "", s or "")

def raw_text(path):
    b = Path(path).read_bytes()
    for enc in ("utf-8", "gb18030", "utf-16"):
        try:
            return b.decode(enc)
        except Exception:
            continue
    return b.decode("utf-8", "ignore")

RAW_MAP = {
    "RP01": ["snow_kmgov.html"],
    "RP02": [],
    "RP03": ["laoshe_plain.txt"],
    "RP04": ["laoshe_plain.txt"],
    "RP05": ["hsu_via_sachina_snapshot.txt"],
    "RP06": ["hsu_via_sachina_snapshot.txt"],
    "RP07": ["fei_slzhongdu.html"],
    "RP08": ["fei_slzhongdu.html"],
    "RP09": ["dali_two_snapshots.txt"],
    "RP10": ["dali_two_snapshots.txt"],
    "RP11": ["jiang_1934_snapshot.txt"],
    "RP12": ["laoshe_plain.txt"],
}

src = rows("sources.csv"); art = rows("articles.csv"); pas = rows("passages.csv")
c3 = rows("criterion3.csv"); pm = rows("place-mapping.csv")
ill = rows("illustrated.csv"); cv = rows("republican-vs-now.csv")

issues = []
def check(cond, msg):
    if not cond: issues.append(msg)

# 主外键
sids = {r["source_id"] for r in src}
for r in art: check(r["source_id"] in sids, f"articles {r['article_id']} source 不存在")
pids = {r["passage_id"] for r in pas}
for r in c3: check(r["passage_id"] in pids, f"criterion3 {r['c3_id']} passage 不存在")
for r in pm: check(r["passage_id"] in pids, f"place {r['pm_id']} passage 不存在")
for r in ill: check(r["source_id"] in sids, f"illustrated {r['ill_id']} source 不存在")

# 硬约束
for r in pas:
    check(r["strict"] == "0" and r["publishable"] == "0", f"{r['passage_id']} strict/publishable 非 0")
net_new = sum(int(r["net_new"]) for r in pas)

# 原文回查
checks = {}
for r in pas:
    pid = r["passage_id"]; parts = r["quote_verbatim"].split("……")
    files = RAW_MAP.get(pid, [])
    if not files:
        checks[pid] = "no-raw"
        continue
    ok = False
    for fn in files:
        t = norm(raw_text(RAW / fn))
        if all(norm(p) in t for p in parts if norm(p)):
            ok = True; break
    checks[pid] = "pass" if ok else "FAIL"
    check(ok, f"{pid} 原文回查失败（{files}）")

# 去重（对 r16）
r16p = REPO / "docs/atlas-texts-r16-text-corpus/passages.csv"
dup = []
if r16p.exists():
    with open(r16p, encoding="utf-8") as f:
        old = [norm(x.get("quote_verbatim", "")) for x in csv.DictReader(f)]
    for r in pas:
        q = norm(r["quote_verbatim"])
        if any(q and q in o for o in old if o):
            dup.append(r["passage_id"])
dup_new = [r["passage_id"] for r in pas if r["passage_id"] in dup and r["net_new"] == "1"]
check(not dup_new, f"净新段落与 r16 重复：{dup_new}")

# 统计
def cnt(field, rs):
    d = {}
    for r in rs: d[r[field]] = d.get(r[field], 0) + 1
    return d
stats = {
    "sources": len(src),
    "articles": len(art),
    "passages": len(pas),
    "net_new": net_new,
    "criterion3_pass": sum(1 for r in c3 if r["verdict"].startswith("合格")),
    "criterion3_partial": sum(1 for r in c3 if r["verdict"].startswith("部分")),
    "criterion3_counter": sum(1 for r in c3 if r["verdict"].startswith("反证")),
    "places": len(pm),
    "places_unknown": sum(1 for r in pm if r["confidence"] == "unknown"),
    "illustrated": len(ill),
    "compare": len(cv),
    "grade": cnt("evidence_grade", pas),
    "access": cnt("access", art),
    "verbatim": checks,
    "issues": issues,
    "dup_with_r16": dup,
    "dup_with_r16_but_net_new": dup_new,
}
qa = {"status": "PASS" if not issues else "FAIL", **stats}
(HERE / "qa.json").write_text(json.dumps(qa, ensure_ascii=False, indent=1), encoding="utf-8")

def sha(p):
    h = hashlib.sha256(); h.update(Path(p).read_bytes()); return h.hexdigest()[:16], Path(p).stat().st_size

raws = []
for p in sorted(RAW.glob("*")):
    if p.is_file():
        h, sz = sha(p); raws.append((p.name, sz, h))

# ---------- HTML ----------
def esc(s): return html.escape(str(s or ""))

def chip(v):
    v = str(v)
    cls = "ok" if v.startswith(("合格", "一致", "有")) else ("warn" if v.startswith(("部分", "无法比", "反证", "medium")) else ("bad" if v.startswith(("不可用", "FAIL", "no-raw")) else "mut"))
    return f'<span class="chip {cls}">{esc(v)}</span>'

def table(cols, rs, cell=None, cls=""):
    out = [f'<table class="{cls}"><thead><tr>' + "".join(f"<th>{esc(c)}</th>" for c in cols) + "</tr></thead><tbody>"]
    for r in rs:
        tds = []
        for c in cols:
            v = r.get(c, "")
            tds.append(f"<td>{cell(r,c,v) if cell else esc(v)}</td>")
        out.append("<tr>" + "".join(tds) + "</tr>")
    out.append("</tbody></table>")
    return "".join(out)

A_COLS = ["article_id","journal","issue","date","title","author","pages","bai_related","costume_related","access"]
P_COLS = ["passage_id","work","author","locus","page","quote_verbatim","evidence_grade","net_new"]
C_COLS = ["c3_id","passage_id","part_f1","material_f2","color_f3","wear_f4","count4","verdict","hit_fragment"]
PM_COLS = ["pm_id","text_place","text_ethnic_name","modern_county","modern_town_village","confidence"]
CV_COLS = ["cmp_id","component","rep_quote","now_quote","verdict"]

def pcell(r,c,v):
    if c in ("bai_related","costume_related"):
        return chip(v)
    if c == "access":
        return f'<span class="acc">{esc(v)}</span>'
    return esc(v)

def ccell(r,c,v):
    if c in ("part_f1","material_f2","color_f3","wear_f4"):
        return f'<b class="{"has" if v=="有" else "nohas"}">{esc(v)}</b>'
    if c == "verdict": return chip(v)
    if c == "count4": return f'<b>{esc(v)}/4</b>'
    return esc(v)

html_doc = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>民国文献层 · 白族服饰文字考古报告（atlas-texts-r20-republican）</title>
<style>
:root{{--ink:#14181d;--mut:#6a7480;--line:#e3e7ec;--bg:#f6f7f9;--card:#fff;--acc:#8a5a2b;--ok:#1f7a4d;--warn:#a8720f;--bad:#a33a2a}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"PingFang SC","Noto Sans SC",system-ui,sans-serif}}
.wrap{{max-width:1180px;margin:0 auto;padding:34px 22px 70px}}
h1{{font-size:27px;line-height:1.25;margin:0 0 6px;letter-spacing:-.2px}} h2{{font-size:19px;margin:34px 0 10px;padding-top:6px}}
.sub{{color:var(--mut);font-size:13.5px}} .lede{{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--acc);padding:16px 18px;margin:20px 0;border-radius:6px}}
.lede p{{margin:6px 0}} .cards{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:18px 0}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:13px 14px}} .card .n{{font-size:24px;font-weight:650;letter-spacing:-.5px}}
.card .k{{color:var(--mut);font-size:12.5px}}
table{{width:100%;min-width:660px;border-collapse:collapse;background:var(--card);font-size:12.8px;border:1px solid var(--line);border-radius:8px;overflow:hidden}}
th{{background:#eff2f5;text-align:left;font-weight:600;padding:8px;border-bottom:1px solid var(--line);white-space:nowrap}}
td{{padding:8px;border-bottom:1px solid var(--line);vertical-align:top}}
tr:last-child td{{border-bottom:0}}
.chip{{display:inline-block;padding:1px 7px;border-radius:999px;font-size:11.5px;border:1px solid;white-space:nowrap}}
.chip.ok{{color:var(--ok);border-color:#b7dfc9;background:#effaf4}} .chip.warn{{color:var(--warn);border-color:#ecd9a8;background:#fdf7e8}}
.chip.bad{{color:var(--bad);border-color:#e8c1ba;background:#fdf1ef}} .chip.mut{{color:var(--mut);border-color:var(--line);background:#f4f6f8}}
.has{{color:var(--ok)}} .nohas{{color:#b8bfc7;font-weight:400}} .acc{{color:#4a5563}}
.q{{font-family:"Songti SC",Georgia,serif;font-size:13.5px;line-height:1.75}}
.scroll{{overflow-x:auto;-webkit-overflow-scrolling:touch}} .note{{color:var(--mut);font-size:12.5px;margin:8px 0 0}}
.twocol{{display:grid;grid-template-columns:1fr 1fr;gap:14px}} .box{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px 16px}}
ul{{margin:6px 0 0 18px;padding:0}} li{{margin:4px 0}}
footer{{margin-top:38px;color:var(--mut);font-size:12px;border-top:1px solid var(--line);padding-top:12px}}
@media (max-width:760px){{ .cards{{grid-template-columns:repeat(2,1fr)}} .twocol{{grid-template-columns:1fr}} h1{{font-size:22px}} table{{font-size:12px}} td,th{{padding:6px}} }}
</style></head><body><div class="wrap">
<p class="sub">march-dali-costume · atlas-texts-r8 · 文字层第 20 支 · 生成于离线单文件，断网可读</p>
<h1>民国文献层：民家／白族服饰的“同代原文”到底给了什么</h1>
<p class="sub">检索 10 种民国刊报 ＋ 4 种专著／调查；抄 12 段；四要素全中 2 段；补村籍 1 条（喜洲）；需机构权限 6 处。</p>

<div class="lede"><p><b>一句话结论：</b>民国这一层的服饰写作是“整体称谓多于部件”，能供判据③的只有 2 段（斯诺 1931、老舍 1941），覆盖 1 个支系（大理坝区—喜洲），村籍只补到镇级 1 条；期刊全文九成需机构权限，公开可读的多是重印本与转引。</p>
<p><b>但这一层另给了两件当代志书给不了的东西：</b>一是缠足／天足的三方矛盾（许烺光 × 老舍 ×《云南大理风俗谈》），二是族称的四代写法（民家／闵家人／民家子／民家族）。</p></div>

<div class="cards">
<div class="card"><div class="n">{stats['articles']}</div><div class="k">篇目级检索记录（跨 10 刊报）</div></div>
<div class="card"><div class="n">{stats['passages']}</div><div class="k">逐字段落（净新 {stats['net_new']}）</div></div>
<div class="card"><div class="n">{stats['criterion3_pass']}</div><div class="k">判据③四条全中</div></div>
<div class="card"><div class="n">{stats['places_unknown']}</div><div class="k">地名对应“unknown／不硬套”</div></div>
</div>

<h2>一、逐刊检索结果：有篇目、无服饰专文</h2>
<div class="scroll">{table(A_COLS, art, pcell)}</div>
<p class="note">“篇目级”指本轮核到刊名、卷期、题名、作者、页码（或页次待核）；除老舍《滇行短记》外，均未读全文。<b>十种刊报里没有一篇以“白族／民家服饰”为题</b>——这是本轮最硬的阴性结论。</p>

<h2>二、抄录的 12 段：谁真的在写衣服</h2>
<div class="scroll">{table(P_COLS, pas, lambda r,c,v: f'<span class="q">“{esc(v)}”</span>' if c=="quote_verbatim" else (chip(v) if c=="evidence_grade" else esc(v)))}</div>
<p class="note">逐字回查结果：{esc(json.dumps(checks, ensure_ascii=False))}。<b>RP02 无原件可查</b>（原页已 404，仅存检索快照），已降 D 并注明，不作为缠足判据。</p>

<h2>三、判据③：部位／材质／颜色／穿法逐项打勾</h2>
<div class="scroll">{table(C_COLS, c3, ccell)}</div>
<p class="note">四条全中 <b>{stats['criterion3_pass']}</b> 段（RP01 斯诺、RP03 老舍）；部分命中 <b>{stats['criterion3_partial']}</b> 段；反证 <b>{stats['criterion3_counter']}</b> 段。<b>“民族服饰”这种整体称谓一段部件词都没有</b>，正是民国民族志的通病。</p>

<h2>四、民国地名 → 今属：能对的对到镇，对不上的写 unknown</h2>
<div class="scroll">{table(PM_COLS, pm, lambda r,c,v: chip(v) if c=="confidence" else esc(v))}</div>
<p class="note">{stats["places"]} 行里 {stats["places_unknown"]} 行 unknown：九村未列名、蒙化／浪穹原文未出现、只到县不到村。<b>凡“同名不同级”（邓川州→邓川镇、凤仪县→凤仪镇）一律标注层级变化。</b></p>

<h2>五、民国怎么说 vs 当代怎么说（矛盾处并列，不裁）</h2>
<div class="scroll">{table(CV_COLS, cv, lambda r,c,v: chip(v) if c=="verdict" else f'<span class="q">“{esc(v)}”</span>' if c in ("rep_quote","now_quote") else esc(v))}</div>
<p class="note">一致 6 项（上衣汉装式、裤镶边＋护腿、尖头绣鞋、手镯、族称、村籍镇级）；无法比 4 项；<b>缠足一项三方并存、无解</b>。</p>

<h2>六、附照片／插图的篇目：11 条图注，0 条新图幅</h2>
<div class="scroll">{table(["ill_id","item","figure_no","caption_verbatim","has_village","online_readable","net_new"], ill, lambda r,c,v: chip(v) if c in ("has_village","net_new") else f'<span class="q">“{esc(v)}”</span>' if c=="caption_verbatim" else esc(v))}</div>
<p class="note">亚东印画辑“「明家」の娘”是唯一直接标族称与性别的民国图版，但为 r14/r15 重复件；费子智照片的图注是转载者所加、非原书图注；<b>没有一条图注带村名</b>。</p>

<h2>七、平台限制：六处需机构权限，一处不可达</h2>
<div class="twocol">
<div class="box"><b>需机构权限／登录（一律停手，不绕）</b><ul>
<li>大成老旧刊（dachengdata）——检索跳登录</li>
<li>全国报刊索引（cnbksy）——412 拦截</li>
<li>CADAL——302 跳登录</li>
<li>国家图书馆民国期刊／数字方志——读者卡</li>
<li>云南省图书馆馆藏期刊（西南边疆 15 册、语史所周刊 1 册）——到馆</li>
<li>CNKI／万方／读秀 民国期刊库——机构 IP</li>
</ul></div>
<div class="box"><b>公开可读（本轮实际用的）</b><ul>
<li>昆明市文联网页（斯诺中译）</li>
<li>搜狐／豆瓣／QQ阅读（老舍重印本，四版一致）</li>
<li>三联中读（费子智 2006 中译转引＋照片）</li>
<li>社会学人类学中国网 PDF（许烺光引文快照）</li>
<li>国图社《民俗》周刊影印总目（博客转录）</li>
<li>省图《云南地方期刊目录》（公开 PDF 转录）</li>
</ul>
<p class="note" style="margin-top:8px">不可达：archive.org（本机网络超时）、sachina PDF 直下超时（仅得快照）、维基百科 API 超时。</p></div>
</div>

<h2>八、方法自检</h2>
<div class="box">
<ul>
<li>只计净新：12 段中 11 段净新，亚东印画辑为 r14/r15 重复件（net_new=0，未列入段落表）。</li>
<li>strict／publishable 全 0：{sum(1 for r in pas if r['strict']=='0' and r['publishable']=='0')}/{len(pas)}。</li>
<li>原文逐字：{sum(1 for v in checks.values() if v=='pass')}/{len(pas)} 段回查到 raw 子串；{sum(1 for v in checks.values() if v=='no-raw')} 段无原件（标 no-raw）。</li>
<li>不推送、不联系机构、不登录、不绕墙：全程只读公开页与检索快照。</li>
<li>图幅净新：0（本轮是文字层，11 条图注均标 net_new=0）。</li>
</ul></div>

<footer>数据文件：sources.csv · articles.csv · passages.csv · criterion3.csv · place-mapping.csv · illustrated.csv · republican-vs-now.csv · qa.json · verification.md<br>
校验状态：<b>{qa['status']}</b>　问题数：{len(issues)}　复跑：python3 build_report.py</footer>
</div></body></html>"""

(HERE / "report.html").write_text(html_doc, encoding="utf-8")
print(json.dumps({k: v for k, v in qa.items() if k != "verbatim"}, ensure_ascii=False, indent=1))
print("verbatim:", checks)
print("raw files:", len(raws))
if issues:
    print("ISSUES:", issues)
