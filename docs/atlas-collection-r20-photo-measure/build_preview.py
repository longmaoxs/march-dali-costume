#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把本目录四张 CSV 渲染成离线单页 report/index.html（不联网、不引外部资源）。"""
import csv, html, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "report", "index.html")


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def esc(s):
    return html.escape(str(s or ""))


M = rows("measurements.csv")
REF = rows("references.csv")
U = rows("unmeasurable.csv")
T = rows("triangulation.csv")

conf_cnt = collections.Counter(r["conf"] for r in M)
part_cnt = collections.Counter(r["part"] for r in M)
ref_kind = collections.Counter(r["kind"] for r in REF)
verdict_cnt = collections.Counter(r["verdict"] for r in T)
reason_cnt = collections.Counter(r["reason_code"] for r in U)

CSS = """
:root{--ink:#1b1b1f;--dim:#6b6b76;--line:#e3e3e8;--bg:#fbfbfc;--accent:#2f5d8a;--warn:#a4593a}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.65 -apple-system,"PingFang SC","Helvetica Neue",Arial,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:40px 24px 80px}
h1{font-size:26px;line-height:1.35;margin:0 0 6px;letter-spacing:.2px}
.sub{color:var(--dim);font-size:13px;margin:0 0 26px}
h2{font-size:18px;margin:38px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:15px;margin:22px 0 6px;color:var(--accent)}
p{color:#33333a}
.kpi{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0 6px}
.kpi div{flex:1 1 150px;border:1px solid var(--line);border-radius:10px;padding:12px 14px;background:#fff}
.kpi b{display:block;font-size:22px;line-height:1.2}
.kpi span{font-size:12px;color:var(--dim)}
table{width:100%;border-collapse:collapse;font-size:13px;margin:10px 0 4px;background:#fff}
th,td{border-bottom:1px solid var(--line);padding:7px 8px;text-align:left;vertical-align:top}
th{background:#f4f5f7;font-weight:600;font-size:12px;color:#4a4a55;white-space:nowrap}
td.num{white-space:nowrap;font-variant-numeric:tabular-nums}
.chip{display:inline-block;padding:1px 7px;border-radius:9px;font-size:11px;border:1px solid var(--line);background:#f7f7f9}
.hi{border-color:#9dbf9d;background:#eef6ee}
.mid{border-color:#c9c2a8;background:#f8f6ee}
.lo{border-color:#d8b8ae;background:#fbf1ee}
.ok{color:#2f6b3a}.bad{color:var(--warn)}.na{color:var(--dim)}
.note{font-size:12px;color:var(--dim);margin-top:6px}
.box{border-left:3px solid var(--accent);padding:8px 0 8px 14px;margin:14px 0;background:#fff}
ul{margin:6px 0 6px 20px;padding:0}
li{margin:3px 0}
.tar{white-space:nowrap}
@media (max-width:640px){
 .wrap{padding:22px 14px 60px}
 h1{font-size:20px}
 table{font-size:12px}
 th,td{padding:6px 6px}
 .scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
}
"""


def conf_chip(c):
    k = "hi" if c == "高" else ("mid" if c == "中" else "lo")
    return f'<span class="chip {k}">{esc(c)}</span>'


def verdict_span(v):
    cls = {"一致": "ok", "矛盾": "bad"}.get(v, "na")
    return f'<span class="{cls}">{esc(v)}</span>'


def table(head, body, scroll=True):
    h = "".join(f"<th>{esc(x)}</th>" for x in head)
    b = "".join(body)
    t = f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"
    return f'<div class="scroll">{t}</div>' if scroll else t


mrows = []
for r in M:
    mrows.append(
        "<tr>"
        f'<td class="num">{esc(r["mid"])}</td>'
        f'<td class="num">{esc(r["record_id"])}</td>'
        f'<td>{esc(r["part"])}</td>'
        f'<td class="num">{esc(r["lo"])}–{esc(r["hi"])}</td>'
        f'<td class="num">{esc(r["err_pct"])}%</td>'
        f'<td>{conf_chip(r["conf"])}</td>'
        f'<td class="num">{esc(r["ref_kind"])}</td>'
        f'<td class="num">{esc(r["ref_id"])}</td>'
        f'<td>{esc(r["pose"])}</td>'
        "</tr>"
    )

rrows = []
for r in REF:
    rrows.append(
        "<tr>"
        f'<td class="num">{esc(r["ref_id"])}</td>'
        f'<td>{esc(r["kind"])}</td>'
        f'<td>{esc(r["object"])}</td>'
        f'<td class="num">{esc(r["cm_lo"])}–{esc(r["cm_hi"])}</td>'
        f'<td class="num">{esc(r["ref_grade"])}</td>'
        f'<td class="num">{esc(r["n_targets"])}</td>'
        f'<td>{esc(r["basis"])}</td>'
        "</tr>"
    )

trows = []
for r in T:
    trows.append(
        "<tr>"
        f'<td class="num">{esc(r["t_id"])}</td>'
        f'<td>{esc(r["part"])}</td>'
        f'<td>{esc(r["branch_scope"])}</td>'
        f'<td class="num">{esc(r["photo_range"])}</td>'
        f'<td class="num">{esc(r["text_range"])}</td>'
        f'<td class="tar">{verdict_span(r["verdict"])}</td>'
        f'<td>{esc(r["gap_note"])}</td>'
        "</tr>"
    )

urows = []
for r in U:
    urows.append(
        "<tr>"
        f'<td class="num">{esc(r["record_id"])}</td>'
        f'<td>{esc(r["branch"])}</td>'
        f'<td>{esc(r["reason_code"])}</td>'
        f'<td>{esc(r["reason"])}</td>'
        "</tr>"
    )

reason_line = "、".join(f"{k} {v}" for k, v in reason_cnt.most_common())
conf_line = " / ".join(f"{k} {conf_cnt.get(k,0)}" for k in ["高", "中", "低"])

html_doc = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>R20 照片比例测量 · 大理白族服饰图鉴</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">

<h1>R20 照片比例测量：判据二"可量比例参照"的照片侧补证</h1>
<p class="sub">大理白族服饰图鉴 · 分支 atlas-r20-measure · 只给区间不给点值 · strict=0 / publishable=0 · 证据等级仅用 evidence_grade</p>

<div class="kpi">
  <div><b>{len(M)}</b><span>测量条数（每条一个区间）</span></div>
  <div><b>{len(set(r["record_id"] for r in M))}</b><span>被测照片（均已入账，注 record_id）</span></div>
  <div><b>{len(REF)}</b><span>参照物（逐条记尺寸来源）</span></div>
  <div><b>{len(U)}</b><span>判为不可测（占库内 89 条的其余全部）</span></div>
  <div><b>{len(T)}</b><span>三方对照组（一致 2 / 矛盾 1 / 无法比对 8）</span></div>
</div>

<h2>一、方法：只承认"同图内的已知量"，且只报区间</h2>
<div class="box">
<p>每张照片先确立一个比例尺 s = L_ref_cm / L_ref_px（参照物在同一画面内、且与目标大致同平面），再乘目标像素长度。误差按五项平方和合成：<br>
u = √(u_ref² + u_land² + u_proj² + u_lens² + u_depth²)，其中 u_land=3px/min(L_ref,L_t)，u_proj 按姿态 0.03/0.06/0.12/0.20，u_lens 按是否在画面边缘 0/0.05，u_depth 按是否共面 0/0.08/0.15。<br>
区间取 ±u·L_t，半宽不小于 5%；取整 &lt;20cm 到 0.5、20–50 到 1、&gt;50 到 2。<b>不出单点值，不做镜头畸变校正，不跨照片外推。</b></p>
</div>

<h3>参照物类型（本轮实际用到的）</h3>
<p>R-A 面部解剖（瞳距 6.0–6.5 cm）：{ref_kind.get("R-A", 0)} 条；R-E 已知身高（含头饰 146–168 cm）：{ref_kind.get("R-E", 0)} 条；R-B 已知器物、R-C 已知成衣部件、R-D 建筑构件、R-F 图中量尺：<b>0 条</b>。R-D 在本库零合格样本（砖、门槛、窗格、村道均无成文尺寸），故整类弃用。</p>
<p class="note">R-A 与 R-E 都是"人群先验"，不是该件衣服的实测，因此所有条目证据等级最高只到 C；照片登记等级（B/C）另记在 references.csv 的 basis 里。</p>

<h2>二、测量结果（{len(M)} 条 / {len(set(r["record_id"] for r in M))} 张照片）</h2>
<p>区间是"该方法在该图上能保证的范围"，不是商品参数。可信度三档：<b>高</b> u≤8% 且跨度≥150px；<b>中</b> 8%&lt;u≤15%；<b>低</b> u&gt;15% 或跨度&lt;100px 或姿态&gt;30°。本轮 {conf_line}。</p>
{table(["mid","照片","部位","区间","误差","可信度","参照类","参照编号","姿态"], mrows)}

<h3>按部位的区间（同支系并列，不跨支系合并）</h3>
<ul>
<li><b>头帕/包头宽度</b>：鹤庆甸北 18–34 cm（5 条）；云龙关坪 23–37 cm（3 条，含同图双人自检）；云龙山街 21–27；洱源凤羽凤凰帽 16–20.5；剑川金华 17–22；大理周城 14.5–21（斜侧，仅量级）。</li>
<li><b>袖长</b>：甸北 27–45 cm；宾川及肘短袖 25–30 cm；大理型/剑川型长袖 52–68 cm —— 三组量级差异由衣制不同造成，不能并列比较。</li>
<li><b>围腰高度</b>：宾川（人台）40–46 cm，唯一高档（u 7.2%）。</li>
<li><b>裤脚宽</b>：9.5–14 cm（2 条，宾川/大理）。</li>
<li><b>背被长宽</b>：<b>零样本</b>——89 张照片里没有一张可测的背被穿戴或平铺图。</li>
</ul>

<h2>三、参照物台账（{len(REF)} 条）</h2>
<p>每条参照都记：尺寸取自什么（自设常数还是文本/器物著录）、判读跨度多少像素、用在几条测量上。瞳距一律按 6.0–6.5 cm 取区间，不取中点。</p>
{table(["ref_id","类","参照物","cm","参照等级","用于几条","依据"], rrows)}

<h2>四、不可测清单（{len(U)} 条 = 89 − {len(set(r["record_id"] for r in M))}）</h2>
<p>不可测不是"没测"，而是<b>该图不具备可审计的测量条件</b>，逐条给理由。理由分布：{esc(reason_line)}。</p>
{table(["record_id","branch","reason_code","reason"], urows)}

<h3>四条硬反例（最值得记住的）</h3>
<ul>
<li><b>E-P031 同图两法互斥</b>：瞳距法得头帕宽约 19 cm、面宽法约 36 cm，差近一倍 → 该图无法建立单一比例尺，整图弃用。</li>
<li><b>E-P049 先验互斥</b>：按体高得 0.232 cm/px、按肩宽（38 cm 先验）得 0.281 cm/px，差 25%；用体高反算身高 192 cm 不可能，判为俯视压缩。</li>
<li><b>E-P030 解剖自检不过</b>：判读瞳距 335 px、面宽约 1011 px，比值 0.33 低于解剖下限 0.42，说明端点没落在双瞳上 → 整图弃用。</li>
<li><b>E-P016 帽体出画</b>：头部后仰、帽体左缘超出画幅，瞳距法与面宽法互差近一倍，叠图上目标线明显落到空白处 → 弃用。</li>
</ul>

<h2>五、与文字尺寸、实物尺寸的三方对照（{len(T)} 组）</h2>
<p>左：照片区间（本轮）；中：r20-dimensions 的 81 条原文尺寸；右：object-vs-text 的 10 件实物著录。判定只有三档，<b>口径不同一律记"无法比对"，不强行判一致</b>。</p>
{table(["t_id","部位","支系范围","照片区间","文本/实物","判定","为什么"], trows)}
<p class="note">一致 2 组（头帕宽 18–34 vs 文本 20–23.3；短袖 25–30 vs 31）；矛盾 1 组（围腰高度 40–46 vs 72–80，两种解释未排除，原样并列）；无法比对 8 组，其中 5 组的根因是<b>口径不同</b>（平铺边长 / 袖通长 / 整幅布），3 组的根因是<b>文本侧零条目</b>或<b>照片侧零样本</b>。</p>

<h2>六、结论的边界（本轮只到这里）</h2>
<ul>
<li>能说：<b>"该部位在某某支系某某人群上的尺寸区间约为 X ± 误差"</b>，例如"鹤庆甸北成年女性头帕正面投影宽约 18–34 cm（u 11–18%）"。</li>
<li>不能说：形制已定、某件衣物就是多少厘米、某支系比某支系"更宽"、照片测量可替代实物测量或原文尺寸。</li>
<li>判据二"可量比例参照"因此只<b>部分</b>闭合：头帕宽、袖长、围腰高有了可审计的区间；裤脚宽、背被长宽仍无三方闭合，需实物或原文补证。</li>
<li>strict 与 publishable 全部为 0；本页不产出出版物级数字。</li>
</ul>

<p class="note">复现：<code>python3 tools/measure.py</code>（读 landmarks.yaml，出 measurements.csv / references.csv / proofs）→ <code>python3 build_preview.py</code> → <code>python3 shoot.py</code>（1280×900 与 390×844 双视口截图验收）。</p>

</div>
</body>
</html>
"""

os.makedirs(os.path.join(HERE, "report"), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(html_doc)
print("wrote", OUT, len(html_doc), "bytes")
