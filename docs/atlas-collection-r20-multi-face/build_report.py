#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a single-file offline report for atlas-collection-r20-multi-face.

Reads the CSVs in this directory and writes report.html (no images, no external
resources). A small self-check script records layout measurements into
<body data-qa="..."> so a headless browser can be used for the 1280/390 check.
"""
import csv, html, json, pathlib

HERE = pathlib.Path(__file__).resolve().parent


def rows(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


FACES = rows("faces.csv")
UNC = rows("uncertain.csv")
UP = rows("branch-upgrade.csv")
SRC = rows("sources.csv")

def table(headers, data, cls="", keys=None):
    keys = keys or headers
    out = [f'<div class="tablewrap"><table class="{cls}"><thead><tr>']
    out += [f"<th>{html.escape(h)}</th>" for h in headers]
    out.append("</tr></thead><tbody>")
    for r in data:
        out.append("<tr>" + "".join(f"<td>{html.escape(str(r.get(k, '')))}</td>" for k in keys) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)

def badge(v):
    m = {"是": "ok", "否": "no", "部分": "mid"}
    return f'<span class="b {m.get(v, "no")}">{html.escape(v)}</span>'

# branch status rows
brows = []
for r in UP:
    brows.append(
        "<tr>"
        f"<td>{html.escape(r['branch_cn'])}</td>"
        f"<td>{html.escape(r['key_part_name'])}</td>"
        f"<td>{badge(r['c1_now'])}</td>"
        f"<td>{badge(r['c2_now'])}</td>"
        f"<td>{badge(r['c3_now'])}</td>"
        f"<td class='num'>{html.escape(r['met_of3_now'])}</td>"
        f"<td class='num'>{html.escape(r['gap_to_ready'])}</td>"
        f"<td>{html.escape(r['ready_prospect'])}</td>"
        f"<td>{html.escape(r['blocking_single_item'])}</td>"
        "</tr>"
    )

FACES_H = ["face_id", "支系", "部件", "角度", "angle_deg", "容差内", "面别", "新增严格面", "garment_key", "grade", "来源"]
FACES_K = ["face_id", "branch_cn", "part_name", "angle_label", "angle_deg", "tolerance_ok", "face_class", "adds_new_strict_face", "garment_key", "evidence_grade", "source_id"]

UNC_H = ["uncertain_id", "支系", "部件", "角度", "估角", "为何判不出", "什么能定案", "grade"]
UNC_K = ["uncertain_id", "branch_cn", "part_name", "candidate_angle", "angle_deg_est", "why_uncertain", "what_would_settle_it", "evidence_grade"]

SRC_H = ["id", "机构", "题名", "发布", "级别", "许可档", "用途"]
SRC_K = ["source_id", "org", "title", "published_at", "grade", "license_class", "role"]

n_strict = sum(1 for r in FACES if r["adds_new_strict_face"] == "是")
n_near = sum(1 for r in FACES if r["face_class"] in ("near", "结构面"))

CSS = """
:root{--ink:#1b1a17;--mute:#6b6760;--line:#d9d4ca;--bg:#faf8f4;--card:#fff;--ok:#2f6b3a;--no:#8c3a2b;--mid:#8a6d1f}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.7 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1240px;margin:0 auto;padding:28px 20px 64px}
h1{font-size:26px;line-height:1.35;margin:0 0 6px}
h2{font-size:19px;margin:34px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:16px;margin:22px 0 8px}
.sub{color:var(--mute);font-size:13px;margin:0 0 18px}
.kpi{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 6px}
.kpi div{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px;min-width:150px}
.kpi b{display:block;font-size:22px;line-height:1.2}
.kpi span{color:var(--mute);font-size:12px}
.tablewrap{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:8px;margin:10px 0 4px}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{padding:7px 9px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}
th{background:#f2eee6;font-weight:600;white-space:nowrap;position:relative}
td.num{font-variant-numeric:tabular-nums}
tr:last-child td{border-bottom:none}
.b{display:inline-block;padding:0 6px;border-radius:4px;font-size:12px;border:1px solid}
.b.ok{color:var(--ok);border-color:#b8cfbc;background:#eef5ef}
.b.no{color:var(--no);border-color:#e0c3bc;background:#faf0ee}
.b.mid{color:var(--mid);border-color:#e2d4a8;background:#fbf6e7}
ul{margin:8px 0 0 18px;padding:0}
li{margin:4px 0}
.note{background:var(--card);border-left:3px solid #c9bda5;padding:10px 14px;margin:12px 0;color:#3d3a34}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.5px}
.foot{margin-top:28px;color:var(--mute);font-size:12px}
@media (max-width:520px){h1{font-size:21px}.wrap{padding:18px 14px 48px}}
"""

QA = """
<script>
window.__qa=function(){
  var d=document.documentElement, b=document.body;
  function inScroll(el){while(el&&el!==b){if(el.classList&&el.classList.contains('tablewrap'))return true;el=el.parentElement;}return false;}
  var wide=[].slice.call(document.querySelectorAll('body *')).filter(function(el){
    if(inScroll(el))return false;
    var r=el.getBoundingClientRect();
    return r.right > d.clientWidth + 1 || r.left < -1;
  }).length;
  var ext=[].slice.call(document.querySelectorAll('link[href],script[src],img[src],iframe[src]')).length;
  var qa={vw:d.clientWidth,docW:d.scrollWidth,bodyW:b.scrollWidth,overflowNodes:wide,images:document.images.length,extRes:ext,rows:document.querySelectorAll('tbody tr').length,tables:document.querySelectorAll('table').length,onLine:navigator.onLine};
  b.setAttribute('data-qa',JSON.stringify(qa));
  return qa;
};
(function(){function run(){window.__qa();}
  if(document.readyState==='complete'){run();}else{window.addEventListener('load',run);}})();
</script>
"""

HTML = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>atlas-collection-r20-multi-face · 同件多面补齐</title>
<style>{CSS}</style></head>
<body><div class="wrap">
<h1>同件多面补齐：九支系判据①专项</h1>
<p class="sub">atlas-collection-r20-multi-face · 2026-12-26 · 九支系成熟度 ready 0 ／ partial 6 ／ not-ready 3 · 本轮只补「同件第二、第三个角度」</p>

<div class="kpi">
  <div><b>{len(FACES)}</b><span>净新帧（faces.csv）</span></div>
  <div><b>{n_strict}</b><span>新增严格面</span></div>
  <div><b>{n_near}</b><span>只到 near／结构面</span></div>
  <div><b>{len(UNC)}</b><span>判不出（不计入）</span></div>
  <div><b>1</b><span>本轮可打勾①的支系</span></div>
  <div><b>0</b><span>本轮可直接进 ready</span></div>
</div>

<h2>一 结论</h2>
<div class="note">
<p><b>甸南</b>是九支里唯一能打勾①的：盘盘帽拿到同一件（<code>DN-HAT-A</code>）正面 8° ＋ 严格侧面 88°，落在 <code>90±10</code> 容差内；配合在册的 ②（帽檐径 30／帽口 15／褶 60 cm，机构记录）与 ③（TX16-28 帽文），三条全绿 —— 2/3 升 3/3，<b>可望进 ready</b>。</p>
<p><b>周城</b>由 1/3 升 <b>2/3</b>：③ 用四条当代逐件文本补齐（省博展签、云南网、大理融媒、孝感市博展签），但②在册的是腰带（CTCCC 94.6×15.5 cm），与①③所在的「新娘冠」不是同一格，冠这一格仍缺一项可量参照。</p>
<p><b>云龙、凤羽、邓川右所、鹤庆</b>①仍未打勾。拿到的只是 55° 前侧低头、25° 3/4 前侧、俯视、平放、同人同角的两帧 —— 按 <code>field-spec</code> 全部不计面。邓川右所本轮零帧可归本支。</p>
</div>

<h2>二 逐支系状态（只给状态，不下结论）</h2>
<div class="tablewrap"><table><thead><tr>
<th>支系</th><th>关键部件</th><th>①面≥2</th><th>②可量</th><th>③同代文</th><th>三条计</th><th>距 ready</th><th>走向</th><th>唯一阻塞项</th>
</tr></thead><tbody>
{''.join(brows)}
</tbody></table></div>
<p class="sub">每支只列最容易补齐的那一件；完整字段见 <code>branch-upgrade.csv</code>。</p>

<h2>三 净新帧（faces.csv，{len(FACES)} 行）</h2>
{table(FACES_H, FACES, keys=FACES_K)}
<p class="sub">容差按 正面 0±10／侧面 90±10／背面 180±10；俯视与平放记作结构面，不计面。所有帧 <code>strict=0</code>、<code>publishable=0</code>。</p>

<h2>四 判不出（uncertain.csv，{len(UNC)} 行，不计入判据）</h2>
{table(UNC_H, UNC, keys=UNC_K)}

<h2>五 同一性判定规则</h2>
<ul>
<li><b>三条同时成立才算同件</b>：衣着细节逐项一致（面料色、边饰、花位、流苏／垂布位置）＋场地与日期可辨识一致（门、楹联、台基、摊位、时间戳）＋同一作者／同一图集／同图并列帧。</li>
<li><b>算</b>：甸南 <code>DN-HAT-A</code> 正面 × 侧面 —— 同雕花门＋红楹联、同日同组四人、黑坎肩＋品红绣袖＋绿流苏＋帽花在左＋蓝箍一致。</li>
<li><b>不算</b>：甸南 2013 影会巡游后侧（135°／145° 出容差且不同人）；云龙蓝箍包头女子侧后（人物与形制都不同）；凤羽蓝帕老人 3/4（非在册同一人）。</li>
<li><b>平放不当穿戴面</b>：甸南绣片领围、云龙挂晾围腰只作形态资料，不进面数。</li>
</ul>

<h2>六 周城 ③：本轮顺手收的四条当代文本</h2>
<div class="tablewrap"><table><thead><tr><th>来源</th><th>原文要点</th><th>级别</th></tr></thead><tbody>
<tr><td>S08 云南省博物馆《蝴蝶泉边好梳妆》展签</td><td>新娘头戴各色绒线球做成的高顶花帽</td><td>A</td></tr>
<tr><td>S09 云南网《大理周城 白族民俗活化石》</td><td>花冠以红色为主，配以黄绿色的许多小绒球，像一座高高的小花山</td><td>B</td></tr>
<tr><td>S10 大理融媒《白族传统婚俗——正喜》</td><td>人们给新娘戴上高高的花冠，这是周城独有的新娘头饰</td><td>B</td></tr>
<tr><td>孝感市博《大理白族服饰之美》展签</td><td>绣球帽由众多花绣球连成，好友各送一朵，绣球越多帽越高</td><td>B</td></tr>
</tbody></table></div>

<h2>七 来源（{len(SRC)} 条，全部 internal-only）</h2>
{table(SRC_H, SRC, keys=SRC_K)}

<div class="foot">单文件离线报告：无图片、无外链、无外部字体；CSV 与报告同目录。生成脚本 build_report.py。</div>
</div>{QA}</body></html>
"""

(HERE / "report.html").write_text(HTML, encoding="utf-8")

summary = f"""atlas-collection-r20-multi-face 摘要（2026-12-26）
净新帧 {len(FACES)}；新增严格面 {n_strict}；只到 near/结构面 {n_near}；判不出（不计入）{len(UNC)}。
①可打勾：甸南（盘盘帽 正面 8° ＋ 严格侧面 88°，同件 DN-HAT-A）。
三条全绿、可望进 ready：甸南 3/3；周城 2/3（③ 补齐，差冠的一项可量）。
未打勾：云龙 1/3、凤羽 1/3、邓川右所 1/3、鹤庆 1/3（③ 只到少女档）。
strict=0、publishable=0；全部 internal-only；未推送、未联系机构、未登录。
"""
(HERE / "report-summary.txt").write_text(summary, encoding="utf-8")
print("report.html bytes:", (HERE / "report.html").stat().st_size)
