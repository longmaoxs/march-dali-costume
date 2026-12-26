#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 report/index.html（复核页）与 stats.json。
数据源只读本目录四张 CSV + rule.md，无外链、无图片依赖。
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "report", "index.html")


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


parts = load("sleeve-parts.csv")
nomen = load("nomenclature.csv")
ranges = load("ranges.csv")
photos = load("photo-segments.csv")


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def table(headers, rows, widths):
    col = "".join(f'<col style="width:{w}%">' for w in widths)
    th = "".join(f"<th>{h}</th>" for h in headers)
    body = []
    for r in rows:
        tds = "".join(
            f'<td data-label="{esc(h)}">{esc(c)}</td>' for h, c in zip(headers, r)
        )
        body.append(f"<tr>{tds}</tr>")
    return (
        '<div class="scroll"><table><colgroup>'
        + col
        + "</colgroup><thead><tr>"
        + th
        + "</tr></thead><tbody>"
        + "".join(body)
        + "</tbody></table></div>"
    )


stats = {
    "records_total": len(parts) + len(nomen) + len(ranges) + len(photos),
    "sleeve_parts": len(parts),
    "nomenclature": len(nomen),
    "ranges": len(ranges),
    "photo_frames": len(photos),
    "photo_usable_yes": sum(1 for r in photos if r["usable_for_count"] == "yes"),
    "photo_usable_limited": sum(1 for r in photos if r["usable_for_count"].startswith("限")),
    "photo_usable_no": sum(1 for r in photos if r["usable_for_count"] == "no"),
    "px_ok": sum(1 for r in photos if r["px_ok_400"] == "yes"),
    "branches_yes": 4,
    "branches_no": 1,
    "branches_unknown": 4,
    "strict_delta": 0,
    "publishable_delta": 0,
    "images_ingested": 0,
    "new_sources": 2,
}
with open(os.path.join(HERE, "stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

kpi = [
    ("净新记录", stats["records_total"]),
    ("袖件", stats["sleeve_parts"]),
    ("名称", stats["nomenclature"]),
    ("花边记录", stats["ranges"]),
    ("影像帧", stats["photo_frames"]),
    ("可计数帧", stats["photo_usable_yes"]),
    ("支系 有/无/未知", "4 / 1 / 4"),
    ("strict / publishable", "0 / 0"),
]
kpi_html = "".join(
    f'<div class="k"><div class="kv">{v}</div><div class="kl">{k}</div></div>' for k, v in kpi
)

part_rows = [
    [r["part_id"], r["branch"], r["layer_pos"], r["part_name"], r["fixed_or_removable"],
     r["dim_cm"], r["evidence_grade"], r["unknown_fields"]]
    for r in parts
]
nom_rows = [
    [r["term_id"], r["term"], r["verdict"], r["same_as"], r["differs_from"], r["evidence_grade"]]
    for r in nomen
]
range_rows = [
    [r["rec_id"], r["source"], r["count"], r["width_seq_cm"], r["width_sum_cm"],
     r["color_order_status"], r["fixed_or_removable"], r["evidence_grade"]]
    for r in ranges
]
photo_rows = [
    [r["frame_id"], r["branch"], r["px"], r["px_ok_400"], r["body_layers_visible"],
     r["segments_counted"], r["segments_conf"], r["usable_for_count"]]
    for r in photos
]

HTML = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>甸南袖结构复核 · R20 sleeve</title>
<style>
:root{{--bg:#faf8f4;--ink:#22201d;--sub:#6b6357;--line:#ddd6c9;--acc:#8c2f2f;}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.75 "Songti SC","Noto Serif CJK SC",Georgia,serif;overflow-x:hidden}}
.wrap{{max-width:1200px;margin:0 auto;padding:48px 32px 64px}}
h1{{font-size:26px;line-height:1.35;margin:0 0 6px;font-weight:700}}
.sub{{color:var(--sub);font-size:13.5px;margin-bottom:28px}}
h2{{font-size:18px;margin:38px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}}
p{{margin:8px 0}}
.lead{{font-size:16px;background:#fff;border-left:3px solid var(--acc);padding:14px 18px;margin:18px 0 0}}
.kpis{{display:flex;flex-wrap:wrap;gap:10px;margin:26px 0 4px}}
.k{{flex:1 1 120px;background:#fff;border:1px solid var(--line);padding:12px 14px}}
.kv{{font-size:20px;font-weight:700;line-height:1.2}}
.kl{{font-size:12px;color:var(--sub);margin-top:4px}}
.scroll{{overflow-x:auto;background:#fff;border:1px solid var(--line);margin:10px 0 0}}
table{{width:100%;min-width:820px;border-collapse:collapse;table-layout:fixed;font-size:13px}}
th,td{{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;
vertical-align:top;word-break:break-word}}
th{{background:#f2eee6;font-weight:600;font-size:12.5px;color:#3a352d}}
tbody tr:last-child td{{border-bottom:none}}
.note{{background:#fff;border:1px solid var(--line);padding:14px 18px;margin:14px 0 0;font-size:14px}}
ol,ul{{margin:8px 0 8px 22px;padding:0}}
li{{margin:4px 0}}
code{{background:#f0ece3;padding:1px 4px;font-size:13px}}
.foot{{margin-top:38px;padding-top:14px;border-top:1px solid var(--line);
color:var(--sub);font-size:12.5px}}
@media(max-width:520px){{
.wrap{{padding:28px 14px 44px}}
h1{{font-size:21px}}
.k{{flex:1 1 44%}}
.scroll{{overflow-x:visible;border:none;background:transparent}}
table{{min-width:0;width:100%;display:block;table-layout:auto}}
colgroup,col{{display:none}}
thead{{display:none}}
tbody{{display:block}}
tbody tr{{display:block;background:#fff;border:1px solid var(--line);
margin:0 0 10px;padding:6px 0 8px}}
tbody td{{display:flex;gap:10px;border-bottom:none;padding:3px 12px;font-size:13px;
text-align:left}}
tbody td::before{{content:attr(data-label);flex:0 0 70px;color:var(--sub);font-size:12px;
line-height:1.7}}
tbody td:first-child{{background:#f7f3ea;margin-bottom:4px;padding-top:6px;padding-bottom:6px}}
}}
</style></head><body><div class="wrap">

<h1>甸南袖结构复核 · 袖是白族女装里最复杂、却最少被单独记录的部件</h1>
<div class="sub">jinhua-lane-overseas ｜ 本轮只做袖 ｜ 净新记录 {stats["records_total"]} 条 ｜ strict / publishable 均为 0 ｜ 入库图 0 幅</div>

<div class="lead">所谓「多层」其实全在袖上：衬衣袖自带三段、长衣袖口短 15 厘米故意露出、一条 22 厘米的活动袖套上镶 11 道花边、再套一件半截袖箍。一只手腕能同时出现 8—10 道边缘。本轮把袖拆成「件—名—道—帧」四张表，并立下一条判读规则：<b>袖段数 ≠ 衣层数</b>。</div>

<div class="kpis">{kpi_html}</div>

<h2>一、三个名：抄到什么，抄不到什么</h2>
<p>S018N 原句只有一句，三名并列：「衬衣的袖子主要由“呈祥子”和“小袖”“掸袖”叠接而成，其中“呈祥子”“掸袖”主要为各种不同花色的碎花布构成，而“小袖”则由绿底黑滚条镶滚而成」。</p>
<p>本轮新增 S-R20SL-01 第 36 问，把「呈祥子」从「只知名」推到「知构成」：「“呈祥子”的制作由镶滾、锁花、花边构成」。</p>
<p><b>叠接顺序没有定。</b>原文只说「叠接」，未给先后；三名各在袖上的位置、是否绕袖一圈，全部记 <code>unknown</code>。可以说的只有：呈祥子与掸袖同料（碎花布）、小袖异料（绿底黑滚条）——同料的两段大概率相邻，但这是推测，不入表。</p>

<h2>二、11 道花边：道数稳、宽度互歧、色序缺</h2>
<p>三源独立给出「11」；两源给出彼此矛盾的宽度序——结构完全同构（1 宽 ＋ 5 窄 ＋ 1 中 ＋ 4 窄），数值全不同。这说明是同一工艺的两套量法，不是两套工艺。</p>
{table(["编号", "来源", "道数", "宽度序 (cm)", "宽度合计", "色序", "固定/活动", "级"],
       range_rows, [7, 17, 6, 20, 8, 11, 14, 5])}
<div class="note"><b>色序：原文一条都没有。</b>能拿到的颜色只有两处间接信息——袖套底色为蓝缎、绣纹为金／粉／桃红；花边本身无任何颜色记载。故色序一律记为 <code>unknown</code>；影像侧可读的 8 段色序另记于 <code>photo-segments.csv</code>，不与文献 11 道混算。</div>

<h2>三、名称比对：16 条，几组同物异名</h2>
<p>「轴套」在库内与公开检索中都没有指衣袖的用例，判为「袖套」的形近误写，不立异名条目。真正的同物异名候选只有一组：<b>袖套 ＝ 半截袖箍</b>（同位、同为追加件、同带刺绣），但因展签另起一名，判「疑同物异名·未定」，不合并。</p>
{table(["编号", "名", "判定", "同于", "异于", "级"],
       nom_rows, [7, 12, 30, 16, 22, 5])}

<h2>四、袖件清单：11 件</h2>
<p>同一层序号里出现多个 <code>unknown</code> 是刻意的——三名在袖上谁先谁后，原文没给，就不填。</p>
{table(["编号", "支系", "层位", "件名", "固定/活动", "尺寸 cm", "级", "unknown 栏"],
       part_rows, [7, 16, 14, 17, 11, 11, 5, 19])}

<h2>五、影像侧：12 帧，只认 4 帧</h2>
<p>400 px 门槛不放宽：省博展品帧原图宽仅 334 px，直接判不可计数（其放大图同判）。可计数 4 帧、有限 4 帧、不可用 4 帧。</p>
{table(["帧", "支系", "像素", "≥400", "可见衣层", "段数", "置信", "可计数"],
       photo_rows, [7, 17, 13, 15, 17, 10, 6, 13])}

<h2>六、规则与反例</h2>
<p>六条反例，段与层全部不同步：宾川 7 段／1 层、周城 6 段／1 层、者么 27 道／2 层、甸南老年 8 段／2—3 层；反过来甸北 0 段（素袖）、甸南背面 2 层（第三层被遮）。</p>
<div class="note">量纲旁证：11 道花边在 22 厘米长的袖套上宽合计 10.1 厘米（另一源 7.6 厘米）——一条 22 厘米的袖，光花边就占去三分之一到近一半。这个长度只可能是一条袖上的排布，不可能是四五件衣服的袖口叠在手腕上。</div>

<h2>七、九支系覆盖</h2>
<ul>
<li><b>有（4）</b>：甸南（三段＋活动袖套＋11 道＋半截袖箍）、周城（单层 6 段多层滚边）、剑川三河（袖臂带＋袖口带）、宾川（单层 7 段条带镶拼）</li>
<li><b>无（1）</b>：云龙关坪（素袖）</li>
<li><b>unknown（4）</b>：喜洲、凤羽、鹤庆（甸北）、兰坪</li>
</ul>
<p>三处须分列、不要压成单一答案：<b>鹤庆</b>（甸南有／甸北 unknown，本帧只是现代婚礼装的白衬衫）·<b>剑川</b>（三河有／金华 unknown）·<b>喜洲</b>（周城属喜洲镇，但周城是独立村点，其「有」不得代填到喜洲）。</p>

<h2>八、对账：层数表要改哪里</h2>
<ol>
<li><code>R20LY-001</code> 的 3 是<b>部件数</b>，改列 <code>upper_parts</code>。</li>
<li><code>R20LY-002</code> 的 6 是<b>件数相加</b>，原文无「六层」，移出层栏。</li>
<li><code>R20LY-003</code> 的 3 是<b>配色／穿着做法</b>，不入层栏；「长短依次」才是「依次露出」的机制。</li>
<li><code>S-R20LC-01</code>「六层绣花袖」应移入<b>袖段</b>栏，并标「与 11 道不符，待核」。</li>
<li>影像 8—10 段改写为「段」，并注明为下限。</li>
</ol>

<div class="foot">
数据源：本目录 <code>sleeve-parts.csv</code>、<code>nomenclature.csv</code>、<code>ranges.csv</code>、<code>photo-segments.csv</code>、<code>rule.md</code>。<br>
复核页不嵌图：所引影像为媒体转载或既有库内图（internal-only），只以路径与逐帧计数入表。<br>
未推送、未联系机构、未登录、未绕墙；strict_delta = 0、publishable_delta = 0，等级只用 evidence_grade。
</div>
</div></body></html>
"""

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(HTML)
print("wrote", OUT, len(HTML))
print(json.dumps(stats, ensure_ascii=False))
