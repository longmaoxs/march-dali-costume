#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r20-ethnographic-survey 校验 + 离线报告生成（可复跑）。
用法：cd docs/atlas-texts-r20-ethnographic-survey && python3 build_report.py
产物：report.html、qa.json（同目录）。
"""
import csv, json, html, re, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"

def rows(name):
    with open(HERE / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))

src = rows("survey-sources.csv")
pas = rows("passages.csv")
sec = rows("by-county-section.csv")
vs  = rows("vs-modern.csv")
na  = rows("no-access.csv")

issues = []
def check(cond, msg):
    if not cond: issues.append(msg)

# ---- 结构 ----
sids = {r["source_id"] for r in src}
check(len(sids) == len(src), "survey-sources source_id 不唯一")
for r in sec: check(r["source_id"] in sids, f"by-county-section {r['sec_id']} source 不存在")
def expand(spec):
    out=[]
    for tok in re.split(r"[+/]", spec):
        tok=tok.strip()
        m=re.fullmatch(r"(ES\d{2})–(ES\d{2})", tok)
        if m:
            a,b=int(m.group(1)[2:]),int(m.group(2)[2:])
            out += [f"ES{i:02d}" for i in range(a,b+1)]
        elif tok: out.append(tok)
    return out
for r in na:
    for tok in expand(r["source_id"]):
        if tok not in sids: issues.append(f"no-access {r['na_id']} source {tok} 不存在")
for r in vs:
    refs = re.findall(r"BS\d{2}", r["vintage_side_ref"])
    bsids = {x["sec_id"] for x in sec}
    for b in refs: check(b in bsids, f"vs-modern {r['cmp_id']} 引用 {b} 不在 by-county-section")

# ---- 纪律闸门 ----
for r in src:
    check(r["access_status"] in {"只有目录","无","付费","需注册","能读正文"}, f"{r['source_id']} access_status 非法：{r['access_status']}")
    if r["access_status"] != "能读正文":
        check(not any(s["source_id"] == r["source_id"] and s["body_status"] == "已读" for s in sec),
              f"{r['source_id']} 标为不可读正文，却存在已读小节")
for s in sec: check(s["body_status"] == "未读", f"{s['sec_id']} body_status 应为未读（本轮无正文）")
for p in pas: check(p["strict"] == "0" and p["publishable"] == "0", "strict/publishable 必须为 0")
for r in vs: check(r["verdict"] in {"一致","不一致","一方未提","未能比对"}, f"{r['cmp_id']} verdict 非法")
for r in vs: check(r["verdict"] != "一致" and r["verdict"] != "不一致", f"{r['cmp_id']} 无正文却裁了一致/不一致")

# ---- 数字 ----
readable = [r for r in src if r["access_status"] == "能读正文"]
toc_only = [r for r in src if r["access_status"] == "只有目录"]
n_na = len(na)
n_hot = len([s for s in sec if s["costume_relevance"] == "高"])
n_village_title = len([s for s in sec if s["village_name_in_title"] not in ("未注", "—", "")])
county_terms = set()
for s in sec:
    for m in re.findall(r"(洱源|剑川|鹤庆|云龙|兰坪|维西|泸水|碧江|大理市|漾濞|祥云|巍山|弥渡|巍山)", s["admin_unit_in_title"]):
        county_terms.add(m)

def sha16(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]

raws = sorted(RAW.glob("*")) if RAW.exists() else []

# ---- 报告 ----
def esc(x): return html.escape(str(x))

def table(head, body, cls=""):
    h = "".join(f"<th>{esc(c)}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in body)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

kpi = [
    ("盘点种数", len(src), "含初版四辑、修订本三册、州卷两本、州志卷九、丛刊总目"),
    ("能读正文", len(readable), "本轮为 0 — 正文全部不可达"),
    ("只有目录", len(toc_only), "含州志卷九（目录+每节目码）"),
    ("无 / 付费 / 需注册", f"{len([r for r in src if r['access_status']=='无'])} / {len([r for r in src if r['access_status']=='付费'])} / {len([r for r in src if r['access_status']=='需注册'])}", "按种计"),
    ("正文段落", len(pas), "passages.csv 为空：没有一句读到原书正文"),
    ("服饰节位（高相关）", n_hot, "目录级定位，正文状态一律“未读”"),
    ("篇名含村名", n_village_title, "下沐邑/周城/挖色/河涘城/顺荡/金圭寺/喜洲/十六村/西厢西中/六库"),
    ("县名（目录级）", len(county_terms), "、".join(sorted(county_terms))),
    ("受阻渠道", n_na, "no-access.csv 逐条带 HTTP 结果"),
    ("净新幅数", 0, "本轮无新增图版"),
]

sec_body = [[s["sec_id"], s["volume"], s["piece_title"], s["section"], s["admin_unit_in_title"],
             s["place_level"], s["village_name_in_title"], s["costume_relevance"], s["page"], s["body_status"]]
            for s in sec]
src_body = [[r["source_id"], r["title_name"], r["volume"], r["year"], r["publisher"], r["access_status"], r["visible_depth"], r["evidence_grade_max"]]
            for r in src]
na_body = [[r["na_id"], r["channel"], r["http_result"], r["verdict"]] for r in na]
vs_body = [[r["cmp_id"], r["item"], r["vintage_side_status"], r["modern_side_status"], r["verdict"]] for r in vs]

hot = [s for s in sec if s["costume_relevance"] == "高"]
hot_body = [[s["sec_id"], s["volume"], s["piece_title"], s["section"], s["place_level"], s["page"]] for s in hot]

html_doc = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>r20 · 1950–60 年代民族调查丛刊的可达性与节位</title>
<style>
:root{{--ink:#1b1b1f;--mut:#666;--line:#e3e3e8;--bg:#f7f7f9;--hot:#b3261e}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif}}
.wrap{{max-width:1100px;margin:0 auto;padding:32px 20px 64px}}
h1{{font-size:30px;line-height:1.25;margin:0 0 6px}}
h2{{font-size:20px;margin:36px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}}
h3{{font-size:16px;margin:22px 0 8px;color:#333}}
.sub{{color:var(--mut);font-size:14px;margin-bottom:24px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:20px 0 8px}}
.kpi{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px}}
.kpi .n{{font-size:26px;font-weight:700;letter-spacing:-.02em}}
.kpi .l{{font-size:13px;color:var(--mut);margin-top:2px}}
.kpi .d{{font-size:12px;color:#8a8a93;margin-top:8px;line-height:1.45}}
.tw{{overflow-x:auto;background:#fff;border:1px solid var(--line);border-radius:10px;margin:10px 0 6px;-webkit-overflow-scrolling:touch}}
table{{border-collapse:collapse;width:100%;font-size:13.5px;min-width:760px}}
th,td{{padding:8px 10px;border-bottom:1px solid #eee;text-align:left;vertical-align:top}}
th{{background:#fafafb;font-weight:600;white-space:nowrap}}
td.mono{{font-variant-numeric:tabular-nums}}
.note{{background:#fff;border-left:3px solid var(--hot);padding:12px 16px;margin:14px 0;border-radius:0 8px 8px 0}}
ul{{margin:8px 0 8px 20px}} li{{margin:4px 0}}
.tag{{display:inline-block;font-size:12px;padding:1px 7px;border-radius:999px;background:#f0f0f4;color:#555;margin-left:6px}}
.hot{{color:var(--hot);font-weight:600}}
footer{{color:var(--mut);font-size:12.5px;margin-top:40px;border-top:1px solid var(--line);padding-top:14px}}
@media (max-width:520px){{h1{{font-size:24px}} .wrap{{padding:20px 14px 48px}} table{{min-width:620px}}}}
</style></head><body><div class="wrap">
<h1>1950–60 年代民族调查丛刊：可达性盘点与服饰节位</h1>
<div class="sub">r20-ethnographic-survey · 《白族社会历史调查》（一–四辑，1983/1987/1991/1991）＋修订本＋《大理白族自治州概况》＋《大理白族自治州志·卷九》 · 2026-12-26</div>

<div class="note"><b>一句话结论：</b>这套丛刊在公开网络上<b>没有可读正文</b>——能核到的最深一层是“篇目＋小节”，其中 <b>二辑《洱源县西山地区白族习俗调查》第三小节“服饰和婚姻”</b> 是全丛刊唯一把“服饰”写进节名的地方。本轮 0 段原句、0 段带村名，三件悬案全部停在“待读正文”，不做任何裁定。</div>

<div class="kpis">
{''.join(f'<div class="kpi"><div class="n">{esc(v)}</div><div class="l">{esc(k)}</div><div class="d">{esc(d)}</div></div>' for k,v,d in kpi)}
</div>

<h2>一、按种盘点</h2>
{table(["source_id","书名","辑次/卷","年份","出版方","可达状态","可见深度","最高证据级"], src_body)}
<p class="sub">11 种里没有一种能读正文；{len(toc_only)} 种到“目录”，其余为“无/付费/需注册”。辑次与年份用国学大师丛刊书目页与四家 OPAC 交叉校验一致。</p>

<h2>二、无 access 逐条（带 HTTP 结果）</h2>
{table(["na_id","渠道","结果","判定"], na_body)}
<p class="sub">豆丁、道客巴巴、原创力、文库四家在“白族社会历史调查”上均为 0 命中或已下架；dfz 只收方志/年鉴，丛刊不在其库内；州志卷九虽在 dfz，正文页图存于私有 OSS（403），阅读接口要登录（500）。</p>

<h2>三、服饰节位图（本轮的真正产出）</h2>
<p>丛刊的价值不在“写没写服饰”，而在“<b>哪个小节写</b>”。把四辑＋州志的篇目逐条拆到小节，就能看出哪些篇天然带村籍：</p>
{table(["sec_id","辑/卷","篇名","节","层级","页码"], hot_body, "hot-table")}
<p class="sub">高相关 7 处；其中 <b>BS02 剑川下沐邑、BS13 大理周城、BS14 大理挖色、BS15 喜洲河涘城</b> 是“单村专篇”——只要正文里出现服饰段，村籍就自动落在这一村，不需要再从县名推。另 <b>BS23 州志卷九 白族·一服饰</b> 只有 2 页（p.91–92），说明州级志书本身不给分县细目。</p>

{table(["sec_id","辑/卷","篇名","节/小节","行政单位","层级","题内村名","服饰相关","页码","正文"], sec_body)}

<h2>四、三件悬案的现状</h2>
<h3>① 白族是否有裙</h3>
<p>最可能的落点是 <b>BS12 勒墨人（白族支系）·四 物质生活</b> 与 <b>BS07 洱源西山·三 服饰和婚姻</b>：前者是支系专篇，后者是全丛刊唯一“服饰”入节名的篇。两处正文都读不到，<b>本轮不能判定裙的有无</b>；只能说这套 1950s 记录里有“可能写裙”的两个节，位置已定位到篇。</p>
<h3>② 头帕的缠法层级</h3>
<p>“层数/系法”是散句式描述，目录级材料完全无判别力。若要在 1950s 层找文字，最该先读的仍是 <b>BS07</b>——洱源西山妇女的多层包头正是这套调查的对象区。</p>
<h3>③ 围腰“上窄下扇形”的最早出处</h3>
<p>项目现有依据 E-L002 是 2010s 期刊论文，属“转述层”。<b>若 BS07 正文已有此形描述，源头就应下移到 1987 年二辑</b>；本轮无原句，故“文献源头”一栏仍挂着，不下移也不否定。</p>

<h2>五、与当代志书的对照（未成立）</h2>
{table(["cmp_id","部件/项","1950s 侧","当代侧","结论"], vs_body)}
<p class="sub">7 行全部“未能比对”：两侧都只有节名与页码。按纪律不裁，也不把“目录里出现‘服饰’二字”当成“写了什么”。</p>

<h2>六、纪律与净新</h2>
<ul>
<li>未登录、未绕墙、未购书、未联系任何机构或卖家；403/429/验证码如实记录在 <code>raw/probe-log.txt</code> 后停手。</li>
<li>没把目录当正文：<code>passages.csv</code> 0 行，<code>by-county-section.csv</code> 的 <code>body_status</code> 全为“未读”。</li>
<li>没由县名推村名：题内村名只抄篇名里出现的字，其余一律 <code>未注</code>。</li>
<li>未改任何上游表。<code>strict</code> 与 <code>publishable</code> 在本轮无对象（0 段），规则保持为 0。</li>
<li><b>净新幅数 = 0</b>：本轮是文字层可达性盘点，没有新增任何图版。</li>
</ul>

<footer>bulid: build_report.py · qa: qa.json · 原件：raw/dfz_bookinfo_new100182.json（{sha16(RAW/'dfz_bookinfo_new100182.json') if (RAW/'dfz_bookinfo_new100182.json').exists() else 'n/a'}）、raw/dfz_read_new100182.json（{sha16(RAW/'dfz_read_new100182.json') if (RAW/'dfz_read_new100182.json').exists() else 'n/a'}）</footer>
</div></body></html>"""

(HERE / "report.html").write_text(html_doc, encoding="utf-8")
qa = {"status": "PASS" if not issues else "FAIL", "issues": issues,
      "counts": {"sources": len(src), "readable_body": len(readable), "toc_only": len(toc_only),
                 "passages": len(pas), "sections": len(sec), "hot_sections": n_hot,
                 "no_access": n_na, "vs_modern": len(vs), "net_new_plates": 0}}
(HERE / "qa.json").write_text(json.dumps(qa, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(qa, ensure_ascii=False, indent=2))
