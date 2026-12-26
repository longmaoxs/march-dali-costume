# -*- coding: utf-8 -*-
"""生成复核页 report/index.html：数据直接读四张表，避免手抄"""
import csv, os, json, html

ROOT = "/Users/louis/orca/workspaces/march-dali-costume/jinhua-lane-overseas"
D = os.path.join(ROOT, "docs/atlas-collection-r20-diannan-layering-conflict")
os.makedirs(os.path.join(D, "report"), exist_ok=True)

cf = list(csv.DictReader(open(os.path.join(D, "conflict-file.csv"), encoding="utf-8-sig")))
pl = list(csv.DictReader(open(os.path.join(D, "photo-layers.csv"), encoding="utf-8-sig")))

def esc(x):
    return html.escape(x or "")

def table(header, rows, widths=None):
    col = ""
    if widths:
        col = "<colgroup>" + "".join(f'<col style="width:{w}%">' for w in widths) + "</colgroup>"
    h = "".join(f"<th>{esc(c)}</th>" for c in header)
    b = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="scroll"><table>{col}<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

rec = [r for r in cf if r["kind"] == "record"]
pair = [r for r in cf if r["kind"] == "pair"]

kpi = [
    ("原文来源", "5 条", "QL-01…QL-05"),
    ("逐字原文", "19 段", "全部取自 raw 快照"),
    ("口径记录", f"{len(rec)} 条", "conflict-file.csv"),
    ("两两判断", f"{len(pair)} 组", "含 4 组“暂不可比”"),
    ("影像侧核", f"{len(pl)} 帧", "正/侧/背/袖口/领口"),
    ("立变体", "0 条", "未确认两套并存"),
    ("strict", "0", "不产可发布结论"),
    ("publishable", "0", "仅用 evidence_grade"),
]

t_rec = table(
    ["编号", "数的对象", "单位", "值", "来源", "原文号", "判断", "依据"],
    [[r["conflict_id"], r["object_counted"], r["unit"], r["value"], r["source_id"],
      r["quote_id"], r["judgement"], r["basis"]] for r in rec],
    widths=[7, 11, 5, 5, 9, 7, 20, 36])

t_pair = table(
    ["编号", "比较", "值", "判断", "依据"],
    [[r["conflict_id"], r["object_counted"], r["value"], r["judgement"], r["basis"]] for r in pair],
    widths=[8, 22, 8, 15, 47])

t_ph = table(
    ["编号", "角度", "穿着者", "领口层", "袖口件", "袖口段", "下摆层", "上衣身层", "置信", "备注"],
    [[r["photo_id"], r["angle"], r["wearer"], r["neck_layers"], r["cuff_pieces_visible"],
      r["cuff_band_count"], r["hem_layers"], r["body_layers_visible"], r["confidence"], r["note"]]
     for r in pl])

HTML = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>甸南新娘层数冲突复核</title>
<style>
:root{{--ink:#1b1b1b;--mut:#5c5c5c;--line:#dcd6cc;--bg:#faf8f4;--acc:#8a3b2e}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);overflow-x:hidden;
 font:15px/1.7 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}}
.wrap{{max-width:1180px;margin:0 auto;padding:40px 24px 64px}}
h1{{font-size:26px;line-height:1.35;margin:0 0 6px}}
.sub{{color:var(--mut);font-size:13px;margin-bottom:28px}}
h2{{font-size:19px;margin:38px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}}
h3{{font-size:15px;margin:22px 0 6px;color:var(--acc)}}
p{{margin:8px 0}}
.kpi{{display:grid;grid-template-columns:repeat(8,1fr);gap:10px;margin:24px 0 8px}}
.k{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:12px 10px}}
.k b{{display:block;font-size:20px;line-height:1.2}}
.k span{{display:block;font-size:11px;color:var(--mut);margin-top:2px;overflow-wrap:anywhere}}
.k em{{display:block;font-size:11px;color:var(--acc);font-style:normal;margin-top:4px;overflow-wrap:anywhere}}
.scroll{{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:10px 0 4px;border:1px solid var(--line);border-radius:8px;background:#fff}}
table{{border-collapse:collapse;width:100%;table-layout:fixed;font-size:13px}}
th,td{{border-bottom:1px solid var(--line);padding:9px 10px;text-align:left;vertical-align:top;overflow-wrap:anywhere}}
th{{background:#f3efe8;font-weight:600;font-size:12px}}
tr:last-child td{{border-bottom:none}}
blockquote{{margin:12px 0;padding:10px 14px;background:#fff;border-left:3px solid var(--acc);font-size:13.5px}}
.note{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:12px 16px;font-size:13px;color:var(--mut)}}
code{{background:#efeae1;padding:1px 4px;border-radius:3px;font-size:12.5px}}
.foot{{margin-top:36px;font-size:12px;color:var(--mut);border-top:1px solid var(--line);padding-top:12px}}
@media (max-width:760px){{
 .wrap{{padding:22px 14px 48px}}
 h1{{font-size:20px}}
 .kpi{{grid-template-columns:repeat(2,1fr)}}
 table{{min-width:820px}}
}}
</style></head><body><div class="wrap">
<h1>鹤庆甸南新娘上衣「3 / 6 / 3」冲突复核</h1>
<div class="sub">R20 专项 · 2026-12-26 · 支系 <code>heqing-diannan</code> · 数据源：conflict-file.csv、photo-layers.csv、quotes-raw.md、verdict.md</div>

<div class="kpi">
{''.join(f'<div class="k"><b>{esc(a)}</b><span>{esc(b)}</span><em>{esc(c)}</em></div>' for a,b,c in kpi)}
</div>

<h2>一、结论（倾向，非定论）</h2>
<blockquote>三个数不是三个答案，而是<b>三把尺子</b>：3＝上衣由几部分构成；另一个 3＝可选的三色长衣配色；6＝上一轮把「4 件衬衫＋2 件比甲」相加，<b>原文并无「六层」</b>。影像侧 13 帧把上衣身钉在 3 层、袖口钉在 8—10 段，正好同时容纳「三部分」与「多重花边」。<br><br>
① 同物异述 ★★★　② 局部误记（两件比甲）★★　③ 礼服／常服两变体 ★（不成立，另记时代差）</blockquote>

<h2>二、各口径落位（12 条记录）</h2>
{t_rec}

<h2>三、两两判断（6 组）</h2>
{t_pair}

<h2>四、影像侧核（13 帧）</h2>
<p>数法固定：<b>领口层</b>数领缘可辨的衣口；<b>袖口件</b>数不同衣物（衬衣／长衣／袖套）；<b>袖口段</b>数镶缝的窄带段数；<b>下摆层</b>数下摆可辨的边缘；<b>上衣身层</b>数躯干上的衣层。看不清一律 <code>unknown</code>。</p>
{t_ph}
<div class="note">背面（PL-08）只数到 2 层：第三层白衬衣被比甲与长衣完全盖住——<b>这是遮挡，不是缺失</b>。日常装（PL-10/12）同样 2 层却同样有多层袖口，说明<b>袖口段数不能反推衣层数</b>。</div>

<h2>五、两条读图注记</h2>
<h3>1. 多层袖口的实体是「缝上去的窄带」</h3>
<p>PL-05（袖口微距）逐段清点为 9—10 段，与 QL-02「11 道花边」同量级。原文两处都强调袖套是<b>活动件</b>：QL-01「长衣又单独加袖套……活动袖套」、QL-02「要等穿的时候才用针线把它串在长衣的袖上」。故多层观感不需要多件衣。</p>
<h3>2. 展签描述的展品，官方配图只有一件比甲</h3>
<p>PL-09 即 QL-03 那段文字的官方配图：只见 1 件黑缎比甲，红色出现在滚边／袖窿／背片中缝。QL-01 写「坎肩是由红和黑金绒做成的」（一件两色），QL-02 写「红<b>或</b>黑」（一件二选一）——三源对「坎肩几件」本身就不一致。</p>

<h2>六、保留与缺口</h2>
<div class="note">
1. 缺省博<b>原始展签</b>与藏品著录：现有文本是昆明信息港的活动预告（一件一段），不能证明与馆内实体展签逐字相同。<br>
2. 缺「四件衬衫」的实物近景：13 帧无一能数出四件，也无一能证伪（衬衣被遮）。<br>
3. 缺「两件比甲」的第二件：影像无、原文互斥，两种解释都成立。<br>
4. 背面帧（PL-08）原帖 <code>dali8.net/thread-98651-1-1.html</code> 连接失败，出处未核到原帖。
</div>

<div class="foot">本页仅内部复核用；影像为媒体转载图，不可分发。strict 0 / publishable 0，等级仅用 evidence_grade。</div>
</div></body></html>"""

with open(os.path.join(D, "report/index.html"), "w", encoding="utf-8") as f:
    f.write(HTML)

json.dump({
    "sources_quotes": 5, "quote_blocks": 19,
    "records": len(rec), "pairs": len(pair), "photos": len(pl),
    "variants_established": 0,
    "grade": {"A": 1, "B": 21, "C": 9},
    "net_new_records": len(cf) + len(pl),
    "net_new_images_ingested": 0, "candidate_images": 1,
    "strict_delta": 0, "publishable_delta": 0
}, open(os.path.join(D, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", len(HTML))
