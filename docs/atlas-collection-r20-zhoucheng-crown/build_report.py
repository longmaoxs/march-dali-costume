#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 report/index.html（自包含、离线可看、1280/390 双视口验收）。"""
import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


E = html.escape
dims = rows("crown-dims.csv")
srcs = rows("sources-check.csv")
ests = rows("photo-estimate.csv")
poms = rows("pompom-counts.csv")

num_rows = [r for r in dims if r["val"]]
silent = [r for r in dims if not r["val"]]
text_src = [r for r in srcs if r["h"].startswith("是（40")]
img_src = [r for r in srcs if r["verdict"].startswith("独立")]


def table(headers, body, cls=""):
    th = "".join(f"<th>{E(h)}</th>" for h in headers)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in body)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


num_tbl = table(
    ["记录", "来源", "原句里的数字", "量", "值", "采用", "级别"],
    [[E(r["rec"]), E(r["src"]), E(r["num"]), E(r["qty"]), E(r["val"]) + E(r["unit"]),
      ("<b>是</b>" if r["adopted"] == "是" else "否（划界）"), E(r["grade"])] for r in dims if r["adopted"] == "是" and r["val"]],
    "tight pom")

silent_tbl = table(
    ["记录", "来源", "原句", "为何不是数"],
    [[E(r["rec"]), E(r["src"]), E(r["quote"]), E(r["note"])] for r in silent],
    "tight pom")

src_tbl = table(
    ["#", "候选源", "类型", "给冠高", "给冠围", "给球数", "判定"],
    [[E(r["cand"]), E(r["title"]), E(r["kind"]), E(r["h"]), E(r["g"]), E(r["n"]), E(r["verdict"])] for r in srcs],
    "tight pom")

est_tbl = table(
    ["项", "定义", "像素", "估算", "区间", "u", "级别"],
    [[E(r["pid"]), E(r["part"] + "：" + r["definition"]), E(r["target_px"]), f'<b>{E(r["est"])} cm</b>',
      f'{E(r["lo"])}—{E(r["hi"])} cm', E(r["u"]), E(r["grade"])] for r in ests],
    "tight pom")

pom_tbl = table(
    ["帧", "尺寸", "状态", "全露", "部分", "颜色构成", "原因"],
    [[E(r["fid"]), E(r["size"]), ("<b>unknown</b>" if r["status"] == "unknown" else E(r["status"])),
      E(r["full"]), E(r["part_"]), E(r["colors"]), E(r["note"])] for r in poms],
    "tight pom")

HTML = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>周城新娘冠 · ②可量参照补格（R20）</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#f7f6f3;color:#1b1b1b;font:16px/1.7 -apple-system,"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC",sans-serif}}
.wrap{{max-width:1180px;margin:0 auto;padding:40px 28px 80px}}
h1{{font-size:30px;line-height:1.3;margin:0 0 6px;letter-spacing:.5px}}
.sub{{color:#6b6b6b;font-size:14px;margin-bottom:28px}}
h2{{font-size:20px;margin:44px 0 12px;padding-top:18px;border-top:1px solid #e2ded6}}
h3{{font-size:16px;margin:26px 0 8px;color:#333}}
p{{margin:10px 0}}
.lead{{background:#fff;border:1px solid #e5e1d8;border-left:4px solid #b23a2e;padding:16px 18px;border-radius:6px}}
.kpis{{display:flex;flex-wrap:wrap;gap:14px;margin:22px 0 6px}}
.kpi{{background:#fff;border:1px solid #e5e1d8;border-radius:8px;padding:14px 16px;min-width:180px;flex:1 1 180px}}
.kpi b{{display:block;font-size:26px;line-height:1.2}}
.kpi span{{display:block;color:#6b6b6b;font-size:12px;margin-top:4px}}
.tw{{overflow-x:auto;-webkit-overflow-scrolling:touch}}
table{{width:100%;border-collapse:collapse;background:#fff;font-size:13px;margin:12px 0;border:1px solid #e5e1d8}}
th,td{{padding:8px 10px;border-bottom:1px solid #eee9e0;text-align:left;vertical-align:top}}
th{{background:#faf8f4;font-weight:600;color:#4a4a4a;font-size:12px;white-space:nowrap}}
tr:last-child td{{border-bottom:none}}
.tight td:first-child,.tight th:first-child{{white-space:nowrap}}
.pom td:nth-child(-n+5){{white-space:nowrap}}
figure{{margin:18px 0;background:#fff;border:1px solid #e5e1d8;border-radius:8px;padding:12px}}
figure img{{max-width:100%;max-height:720px;width:auto;display:block;margin:0 auto;border-radius:4px}}
figcaption{{font-size:12px;color:#6b6b6b;margin-top:8px}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.note{{background:#fdf8ec;border:1px solid #eadfc0;border-radius:6px;padding:12px 14px;font-size:14px}}
.warn{{background:#fbeeee;border:1px solid #e6c9c5;border-radius:6px;padding:12px 14px;font-size:14px}}
code{{background:#efece5;padding:1px 5px;border-radius:3px;font-size:12.5px}}
.pill{{display:inline-block;font-size:12px;padding:1px 8px;border-radius:10px;background:#efe9df;color:#6b5030;margin-right:6px}}
.ok{{background:#e6f2e6;color:#2f6b34}}
.no{{background:#f7e7e5;color:#8d3b33}}
ol,ul{{margin:10px 0 10px 22px}}
li{{margin:5px 0}}
@media (max-width:640px){{
 .wrap{{padding:22px 14px 60px}} .tw table{{min-width:980px}} h1{{font-size:23px}} .two{{grid-template-columns:1fr}}
 .kpi b{{font-size:22px}} table{{font-size:12px}} th,td{{padding:6px 7px}}
}}
</style></head><body><div class="wrap">

<h1>周城新娘冠：②「可量参照」能不能落地</h1>
<div class="sub">R20 补格第 1 支 · 2026-12-26 · atlas-collection-r20-zhoucheng-crown</div>

<div class="lead">
冠的绝对尺寸在<b>文本侧仍只有一条</b>（40 × 15，C 级转录）；影像侧本轮做出一个<b>可复算的区间</b>（冠体高 21.7 cm、冠总高 31.4 cm、冠宽 24.2 cm，u = 17.4%）。
两者<b>不是同一顶冠</b>——文本那件是「塔形帽胎」，影像这顶高宽比 0.90——所以它们既不能互证，也不能互相替换。② 按影像侧成立，周城进 <b>ready 候选</b>，数值一律标注「估算、C 级、须独立复核」。
</div>

<div class="kpis">
  <div class="kpi"><b>2 条</b><span>冠句上下文里能抄到的数字（40 / 15）</span></div>
  <div class="kpi"><b>1 个</b><span>文本侧真独立源（无同文异源）</span></div>
  <div class="kpi"><b>1 帧</b><span>过 400px 与 ≥150px 门槛、可出估算的影像</span></div>
  <div class="kpi"><b>unknown</b><span>绒球总数（只给下界与配色）</span></div>
</div>

<h2>1 原文数字：冠句里到底有几个数</h2>
<p>四句「冠句」逐句过下来，<b>冠句本身一个数字都没有</b>；数字全部集中在一条馆藏著录里，且同句的「衣长 96／通长 124」属上衣，单列划界、不采用。</p>
{num_tbl}
<p class="note">「帽高40厘米，径15厘米」对应的是<b>一件周城征集件（1980 年代）</b>，原文紧接着写「帽以铁丝网成塔形帽胎」——塔形是<b>高大于宽</b>的形。这正是后面与影像对不上的根源。</p>

<h3>没有数字的冠句（抄下来备核，不是漏抄）</h3>
{silent_tbl}

<h2>2 第二个独立源：找过什么，怎么判</h2>
<p>省博／民博藏品卡、画册（《滇之锦绣》一类）、CTCCC 记录都过了一遍。<b>没有第二条给数的文本</b>；能给的只有展签与特写的定性描述。因此「数值 + 至少两个独立源」这条路<b>不成立</b>，也不存在把一条转录拆成两条的空间。</p>
{src_tbl}
<div class="warn"><b>不许把一个来源当两个。</b>SC-01 是全库唯一给数的著录，而它自己就是转录；检索「帽高40厘米 白族 周城」只回本页，说明公开侧只有这一处。它单列为「单源」，不与任何转录互证。</div>

<h2>3 影像侧：一帧过门槛，三帧按规则排除</h2>
<p>门槛不放松：源图 min(w,h) ≥ 400 px；目标与参照各需 ≥150 px／≥40 px；主体小于画幅 1/4 不测。</p>
<ul>
<li><b>p07 入选</b>（600×900，省博 2020 展正面像）：冠顶未出框，冠体 208 px、冠宽 232 px、面宽 110 px。</li>
<li>S34-11 排除：冠顶出框（y=0 处仍是绒球），面部被双手遮挡。</li>
<li>S34-16 排除：冠体仅约 132 px、面部高仅约 24 px，未达门槛；脚未入画，身高参照不可用。</li>
<li>S28-07 排除：560×315，短边 315 &lt; 400。</li>
</ul>

<div class="two">
<figure><img src="../proofs/p07-crown-lines.png" alt="p07 冠体三线">
<figcaption>三线：冠顶 y=130、冠底（额带下缘）y=338、最低侧球 y=431；紫线为冠宽，蓝线为面宽参照。</figcaption></figure>
<figure><img src="../proofs/p07-crown-roi.png" alt="冠区 ROI 与配色">
<figcaption>冠区 ROI（已挖掉面部）：红 56%、深绿 10%、黄绿 8.5%，粉＋米白约 15%。</figcaption></figure>
</div>

<h3>比例尺怎么来的</h3>
<p>用 R-A 面部双锚自校：面宽 110 px ÷ 13.2 cm = <code>0.12000 cm/px</code>；口宽 55 px ÷ 5.0 cm = <code>0.09091 cm/px</code>。两锚相差 <b>1.32×</b>（未过 1.5× 弃用线，但已足以把不确定度抬高），几何平均 <code>s = 0.10445 cm/px</code>，叠加两锚离散、先验、端点 ±2 px、冠体前于面部平面，得 <b>u = 17.4%</b>。</p>

{est_tbl}
<p class="note">只给区间，不给点值。<b>冠围不测</b>：多球堆叠的正投影宽推不出周径，硬乘 π 属外推，不做。</p>

<h2>4 绒球：数不清，记 unknown</h2>
<p>单颗绒球只有 25—35 px，前后堆叠互相压盖，边缘球与红底混叠；8 块 8 倍放大逐块点验后仍无法定案，按规则记 <b>unknown</b>，只给下界与配色构成。</p>
{pom_tbl}
<p class="note">S11「一友一球、球多帽高」解释了球数为何因人而异——这也意味着<b>任何单帧球数都不能当形制常数</b>。</p>

<h2>5 判定</h2>
<p><span class="pill ok">② 成立（影像侧）</span><span class="pill no">40 cm 不可当周城冠尺寸</span></p>
<ol>
<li>文本侧：40／15 只有一条著录（C 级转录），且自带「塔形帽胎」——塔形<b>高大于宽</b>；本轮影像实测<b>宽 232 &gt; 高 208</b>（宽高比 1.12），<b>不是同一顶冠</b>。最可能是「1980 年代征集件（塔形）」与「当代婚礼在用的圆堆花冠」两型并存。</li>
<li>影像侧：一帧达标、可复算、区间有界，满足「一个来源＋一次影像可核估算」的后半句。</li>
<li>因此 <b>② 记成立</b>，依据是影像区间，<b>不是 40 cm</b>；40 cm 属另一件实物，不可互证、不可平均、不可替换。</li>
</ol>

<h2>6 状态变更与下一步</h2>
<table><thead><tr><th>判据</th><th>之前</th><th>本轮后</th><th>依据</th></tr></thead><tbody>
<tr><td>① 同件两面</td><td>是（正＋背）</td><td>是</td><td>上游 multi-face 在册</td></tr>
<tr><td>② 可量参照</td><td>冠格空（本支②靠腰带，不同格）</td><td><b>是（影像区间）</b></td><td>本报告 §3</td></tr>
<tr><td>③ 同代逐部件文本</td><td>否 → 上游已补</td><td>是</td><td>上游 multi-face</td></tr>
<tr><td>支系状态</td><td>partial</td><td><b>ready 候选</b></td><td>3/3</td></tr>
</tbody></table>

<p><b>下一步须独立复核（照甸南的教训，不自证）：</b></p>
<ol>
<li>第二人独立复算 p07（只给坐标，不给本轮结果），比对区间是否重叠；</li>
<li>或取一顶当代周城新娘冠带尺实拍（正面＋侧面，尺贴冠沿）；</li>
<li>或取得省博／民博该件藏品卡原件，确认 40／15 的测量口径（帽胎高？含球高？含垂珠？）；</li>
<li>复核通过前，形制图不得按 21.7 cm 落笔，只能按比例画（冠体高≈冠宽、冠高≈1.0—1.2 倍头宽）。</li>
</ol>

<p class="note">口径：净新影像 <b>0 幅</b>（本轮未采新图，全在既有在册帧上复算）；strict 与 publishable <b>0 / 0</b>；只用 evidence_grade；未推送、未联系机构、未登录不绕墙；400 px 门槛未放宽。</p>

</div></body></html>"""

os.makedirs(os.path.join(HERE, "report"), exist_ok=True)
p = os.path.join(HERE, "report", "index.html")
open(p, "w", encoding="utf-8").write(HTML)
print("written", p, os.path.getsize(p))
