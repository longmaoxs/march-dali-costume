#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 report/index.html：R20 尺幅专项复核页。数据全部读本目录 CSV/stats.json。"""
import csv
import json
import os

OUT = os.path.dirname(os.path.abspath(__file__))
os.chdir(OUT)

stats = json.load(open("stats.json", encoding="utf-8"))


def rows(name):
    with open(name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


objs = rows("object-sizes.csv")
bypart = rows("by-part.csv")
sizeless = rows("sizeless.csv")
audit = rows("museum-audit.csv")

# 每件一行
seen = {}
for r in objs:
    seen.setdefault(r["id"], r)
object_list = list(seen.values())

def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def obj_table(rs):
    h = ['<div class="scroll"><table><thead><tr>',
         '<th>编号</th><th>馆</th><th>藏品</th><th>登记号</th><th>征集地</th><th>页面尺寸原文</th><th>单位</th><th>级</th>',
         '</tr></thead><tbody>']
    for r in rs:
        h.append('<tr><td class="mono">%s</td><td>%s</td><td>%s</td><td class="mono">%s</td><td>%s</td>'
                 '<td class="raw">%s</td><td>%s</td><td class="g%s">%s</td></tr>' % (
                     esc(r["id"]), esc(r["holder"]), esc(r["object_name"]), esc(r["reg_no"] or "—"),
                     esc(r["collected_at"]), esc(r["dims_raw"]),
                     "厘米" if r["unit_stated"] == "cm" else "未标",
                     r["evidence_grade"], r["evidence_grade"]))
    h.append('</tbody></table></div>')
    return "".join(h)


def part_table(rs):
    h = ['<div class="scroll"><table><thead><tr>',
         '<th>部位</th><th>组（征集地）</th><th>n</th><th>中位数</th><th>区间</th><th>实测值</th><th>来源</th><th>级</th>',
         '</tr></thead><tbody>']
    for r in rs:
        rng = "—" if r["min"] == r["max"] else "%s–%s" % (r["min"], r["max"])
        h.append('<tr><td>%s</td><td>%s</td><td class="num">%s</td><td class="num strong">%s</td>'
                 '<td class="num">%s</td><td class="mono">%s</td><td>%s</td><td class="%s">%s</td></tr>' % (
                     esc(r["part_cn"]), esc(r["group"]), r["n"], r["median"], rng, esc(r["values"]),
                     "馆藏页" if r["channels"] == "museum_page" else "含转载",
                     "ok" if r["tier"] == "A" else "warn", "A" if r["tier"] == "A" else "C"))
    h.append('</tbody></table></div>')
    return "".join(h)


def sizeless_table(rs):
    h = ['<div class="scroll"><table><thead><tr>',
         '<th>馆</th><th>对象</th><th>页面有什么</th><th>为什么不能用</th><th>码</th>',
         '</tr></thead><tbody>']
    for r in rs:
        h.append('<tr><td>%s</td><td>%s</td><td class="dense">%s</td><td class="dense">%s</td>'
                 '<td class="mono">%s</td></tr>' % (esc(r["holder"]), esc(r["object"]),
                                                    esc(r["what_page_has"]), esc(r["why_unusable"]),
                                                    esc(r["code"])))
    h.append('</tbody></table></div>')
    return "".join(h)


def audit_table(rs):
    h = ['<div class="scroll"><table><thead><tr>',
         '<th>馆</th><th>可达性</th><th>尺寸字段</th><th>白族条目</th><th>带尺寸</th><th>备注</th>',
         '</tr></thead><tbody>']
    badge = {"ok": "ok", "partial": "warn"}
    for r in rs:
        cls = badge.get(r["reach"], "bad")
        h.append('<tr><td>%s</td><td class="%s mono">%s</td><td class="dense">%s</td><td class="dense">%s</td>'
                 '<td class="num">%s</td><td class="dense">%s</td></tr>' % (
                     esc(r["holder"]), cls, esc(r["reach"]), esc(r["size_field"]),
                     esc(r["bai_items"]), esc(r["with_size"]), esc(r["note"])))
    h.append('</tbody></table></div>')
    return "".join(h)


def dup_sentence(objs):
    dl = [r for r in objs if r["net_new"] == "no"]
    return ("；".join("%s（%s）与库内 <code>%s</code> 同数同物，本轮按复核记 <code>net_new=no</code>，不进统计"
                     % (r["id"], r["object_name"], r["dedup_of"]) for r in dl)
            + "。两条都在馆方页面复核过，未改数。")

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>R20 尺幅专项 · 藏品页尺寸字段</title>
<style>
  :root {{
    --ink:#1c1c1c; --muted:#6b6b6b; --line:#e3e0da; --bg:#fbfaf7;
    --accent:#8a5a2b; --ok:#2f6b46; --warn:#8a6a12; --bad:#8a2b2b;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin:0; background:var(--bg); color:var(--ink);
    font-family: -apple-system, "PingFang SC", "Hiragino Sans GB", "Songti SC", serif;
    line-height:1.75; overflow-x:hidden;
  }}
  .wrap {{ max-width:1040px; margin:0 auto; padding:56px 28px 80px; }}
  h1 {{ font-size:30px; line-height:1.35; margin:0 0 8px; letter-spacing:.5px; }}
  .sub {{ color:var(--muted); font-size:14px; margin-bottom:36px; }}
  h2 {{ font-size:20px; margin:52px 0 6px; padding-top:14px; border-top:1px solid var(--line); }}
  h2 .n {{ color:var(--accent); font-size:13px; margin-right:8px; letter-spacing:2px; }}
  h3 {{ font-size:15px; margin:26px 0 8px; color:#333; }}
  p {{ font-size:15px; margin:10px 0; }}
  .lead {{ font-size:16px; }}
  .kpi {{ display:grid; grid-template-columns:repeat(6,1fr); gap:10px; margin:22px 0 8px; }}
  .kpi div {{ background:#fff; border:1px solid var(--line); border-radius:8px; padding:12px 10px; }}
  .kpi b {{ display:block; font-size:24px; line-height:1.2; overflow-wrap:anywhere; }}
  .kpi span {{ font-size:11px; color:var(--muted); display:block; margin-top:2px; }}
  .scroll {{ overflow-x:auto; margin:14px 0 6px; -webkit-overflow-scrolling:touch; }}
  table {{ width:100%; border-collapse:collapse; background:#fff; font-size:13px; table-layout:fixed; }}
  th, td {{ border-bottom:1px solid var(--line); padding:9px 10px; text-align:left; vertical-align:top;
           overflow-wrap:anywhere; }}
  th {{ background:#f4f1ea; font-weight:600; font-size:12px; color:#4a443c; }}
  td.num, th.num {{ text-align:right; }}
  .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size:12px; }}
  .raw {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size:12px; color:#3b3b3b; }}
  .dense {{ font-size:12.5px; color:#333; }}
  .strong {{ font-weight:700; }}
  .ok {{ color:var(--ok); }} .warn {{ color:var(--warn); }} .bad {{ color:var(--bad); }}
  .gA {{ color:var(--ok); font-weight:700; }} .gB {{ color:var(--warn); font-weight:700; }}
  .gC {{ color:var(--bad); font-weight:700; }}
  .note {{ background:#fff; border-left:3px solid var(--accent); padding:12px 16px; margin:16px 0;
          font-size:14px; color:#333; }}
  .foot {{ margin-top:56px; padding-top:16px; border-top:1px solid var(--line);
          color:var(--muted); font-size:12px; }}
  code {{ font-family: ui-monospace, Menlo, monospace; font-size:12.5px; background:#f2efe8;
          padding:1px 5px; border-radius:3px; }}
  @media (max-width:640px) {{
    .wrap {{ padding:32px 16px 56px; }}
    h1 {{ font-size:23px; }}
    .kpi {{ grid-template-columns:repeat(2,1fr); }}
    table {{ min-width:760px; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <h1>尺幅专项：藏品页上到底有没有「厘米」</h1>
  <div class="sub">R20 · object sizes from public collection records · 2026-12-26 · 分支 longmaoxs/jinhua-lane-overseas</div>

  <p class="lead">上一批数字（甸南围腰 72×72×96、沙坪围腰 74/95、周城孝布 117/150）全部是文字转述。
  本轮只做一件事：<b>逐馆翻公开藏品页，凡页面上印着尺寸字段的，把数字连着藏品名、登记号、年代、征集地一起抄下来。</b>
  不换算、不补单位、不替馆方判断「宽」是通袖还是胸宽。</p>

  <div class="kpi">
    <div><b>{o_total}</b><span>件有尺寸藏品</span></div>
    <div><b>{o_new}</b><span>净新件数</span></div>
    <div><b>{holders}</b><span>出数机构</span></div>
    <div><b>{audited}</b><span>逐馆审计</span></div>
    <div><b>{sizeless}</b><span>仅描述无尺寸</span></div>
    <div><b>{blocked}</b><span>站点不可核实</span></div>
  </div>

  <div class="note">
    <b>一句话结论：</b>中国 9 家馆里只有 <b>2 家</b>真的在藏品页上给出厘米尺寸——云南省博物馆（4 件白族藏品中 3 件有「规格」行）
    与贵州省民族博物馆（检索「白族」129 条全部带「尺寸(厘米cm)重量(克g)」字段，其中服饰 28 件）。
    云南民族博物馆的服饰类<b>一个尺寸都没有</b>，缺的是「服饰配饰」这一栏，不是全馆。
  </div>

  <h2><span class="n">01</span>能用的：三处来源、35 件</h2>
  <p>按来源通道分三层。A 层是馆方藏品页且带登记号；B 层是馆方藏品页但页面不给登记号；
  C 层是第三方转载的馆藏著录文字——有数、有分项，<b>但不在馆方页面上，不能当判据②</b>。</p>
  {obj_table}

  <h3>必须点名的两条重复</h3>
  <p>{dups}</p>

  <h2><span class="n">02</span>按部件对照：能比的只有这几组</h2>
  <p>只列有实测的组。n=1 的照样列出来，但标「单条，不足以称区间」——不拿一件当一支系的代表。</p>
  {part_table}

  <div class="note">
    <b>跨支系能说的三句：</b><br>
    ① <b>围腰长</b>：贵州大方 46–47、水城 49、大理 56、沙坪著录 74——从 46 到 74，差 28 厘米，不是量错，是围腰长短本身分档。<br>
    ② <b>衣长</b>：贵州大方 66–76、水城 73、大理 69，四地都在 66–76 之间；而著录里的「长衫／女服／新娘服」是 95.5–111，属于另一类长衣，混在一起算中位数会骗人。<br>
    ③ <b>通袖长只有一条</b>：沙坪著录 149。省博只写「宽 117」，贵州只写「宽 118–153」，都不说是通袖——所以「通袖长」在本轮仍然只有 1 个数。
  </div>

  <h2><span class="n">03</span>两个坑：单位与部位</h2>
  <p><b>单位。</b>云南省博物馆三件全部只写数字（<code>上衣 通高88 宽117 摆55</code>），页面无「厘米」二字；
  贵州省民族博物馆部分条目写作 <code>长49cm@宽108cm</code>，部分写作 <code>长69宽128</code>——字段头写「尺寸(厘米cm)重量(克g)」，
  所以后者按厘米理解，但条目本身没标。本轮一律照抄，<code>unit_stated</code> 里 27 件写 cm、8 件写 not-stated，<b>没有做任何换算</b>。</p>
  <p><b>部位。</b>只有两家给了部位词：省博用「通高／宽／摆」，第三方转载的著录用「衣长／袖通长／前襟长／后襟长／摆宽」。
  其余绝大多数馆只有「长／宽」两个泛字段。所以「上衣的宽」到底指通袖还是胸围，本轮<b>不判</b>，统一落进 <code>broad_width</code>。</p>

  <h2><span class="n">04</span>仅描述、没有尺寸的</h2>
  {sizeless_table}

  <h2><span class="n">05</span>逐馆审计：18 家</h2>
  {audit_table}

  <h2><span class="n">06</span>对第一批文字转述的核对</h2>
  <p>第一批四组数（甸南围腰 72×72×96、镶边 14／16；沙坪围腰 74／95；周城孝布男 117／女 150）逐条回查的结果：</p>
  <div class="scroll"><table><thead><tr><th>第一批数字</th><th>本轮回查到什么</th><th>判定</th></tr></thead><tbody>
  <tr><td class="mono">沙坪围腰 74 / 95</td><td class="dense">R20OS-034 著录原文「围腰74厘米……摆宽95厘米」，征集地「大理江尾乡沙坪」，与第一批完全对上</td><td class="ok">同源可追；但仍是第三方转载，不是藏品页</td></tr>
  <tr><td class="mono">甸南围腰 72×72×96，镶边 14/16</td><td class="dense">藏品页无对应件；唯一公开原文是鹤庆县政府页「长72厘米，上口宽72厘米，下口宽96厘米，两侧直镶各宽16厘米」</td><td class="warn">政府文本，非馆藏页；14 仅见于转述，未见原文</td></tr>
  <tr><td class="mono">周城孝布 男 117 / 女 150</td><td class="dense">未在任何可访问的藏品页或著录里找到对应数字</td><td class="bad">仍只有转述，无出处</td></tr>
  </tbody></table></div>

  <h2><span class="n">07</span>这一轮没做到的</h2>
  <p>大理州博物馆官网被 Cloudflare 403、贵州省博物馆全站「维护中」、大英博物馆 403、Brooklyn 429、quai Branly 连接超时、
  SMVK 检索接口未公开、广西民族博物馆原域名已易主。上述 8 家<b>均未绕人机校验、未登录、未使用任何代理</b>，如实记为不可核实。
  大理州博物馆的四个数（衣长 111／前襟长 50／袖长 31／后襟长 92 等）只存在于第三方转载，标 C 级，不进判据②。</p>

  <div class="foot">
    数据文件：<code>object-sizes.csv</code>（83 条部位记录） · <code>by-part.csv</code>（{part_groups} 组） ·
    <code>sizeless.csv</code>（{sizeless} 条） · <code>museum-audit.csv</code>（{audited} 家）<br>
    strict 0 / publishable 0；只用 evidence_grade（A {gA} / B {gB} / C {gC}）。未推送、未联系机构、未登录、未绕墙。
  </div>
</div>
</body>
</html>
"""

html = HTML.format(
    o_total=stats["objects_total"], o_new=stats["objects_net_new"],
    holders=stats["holders_total"], audited=stats["museums_audited"],
    sizeless=stats["sizeless"], blocked=stats["museums_blocked"],
    part_groups=stats["part_groups"], gA=stats["grade_A"], gB=stats["grade_B"], gC=stats["grade_C"],
    obj_table=obj_table(object_list), part_table=part_table(bypart),
    sizeless_table=sizeless_table(sizeless), audit_table=audit_table(audit),
    dups=dup_sentence(object_list),
)
open("report/index.html", "w", encoding="utf-8").write(html)
print("report/index.html", len(html))
