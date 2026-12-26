#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 report/index.html（自包含、无外链、无脚本，1280/390 双视口验收）。"""
import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def esc(s):
    return html.escape(str(s if s is not None else ""))


def table(headers, rows, cls="", widths=None):
    cols = ""
    if widths:
        cols = "<colgroup>" + "".join(f'<col style="width:{w}">' for w in widths) + "</colgroup>"
    th = "".join(f"<th>{esc(h)}</th>" for h in headers)
    body = []
    for r in rows:
        tds = []
        for i, c in enumerate(r):
            cl = ' class="num"' if i == 0 else ""
            tds.append(f"<td{cl}>{c}</td>")
        body.append("<tr>" + "".join(tds) + "</tr>")
    return (f'<div class="tw"><table class="{cls}">{cols}<thead><tr>{th}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div>')


def main():
    albums = load("albums.csv")
    entries = load("entries.csv")
    fuzzy = load("fuzzy.csv")
    prov = load("provenance.csv")
    ranges = load("by-part-ranges.csv")
    upg = load("upgrade-candidates.csv")
    corr = load("corrections.csv")

    n_entries = len(entries)
    n_size = sum(1 for r in entries if r["has_size"] == "是")
    n_trans = sum(1 for r in entries if r["is_transcription"].startswith("是"))
    n_readable = sum(1 for r in albums if r["access"].startswith("可读") or r["access"].startswith("部分可读"))
    n_blocked = len(albums) - n_readable
    n_up = sum(1 for r in upg if r["verdict"].startswith("升") or r["verdict"].startswith("可升"))

    alb_rows = []
    for a in albums:
        alb_rows.append([
            esc(a["album_id"]),
            esc(a["title"]) + "<br><span class='mut'>" + esc(a["author_org"]) + "；" + esc(a["publisher"]) + " " + esc(a["year"]) + "</span>",
            esc(a["kind"]),
            "<b>" + esc(a["access"]) + "</b><br><span class='mut'>" + esc(a["access_note"]) + "</span>",
            esc(a["bai_entries"]),
            esc(a["entries_with_size"]),
        ])

    ent_rows = []
    for e in entries:
        ent_rows.append([
            esc(e["eid"]),
            esc(e["branch_scope"]),
            esc(e["item"]),
            esc(e["part"]),
            "<code>" + esc(e["size_verbatim"]) + "</code>",
            "<b class='hot'>" + esc(e["fuzzy"]) + "</b>" if e["fuzzy"] == "是" else esc(e["fuzzy"]),
            esc(e["is_transcription"].split("（")[0]),
        ])

    rng_rows = []
    for r in ranges:
        rng_rows.append([
            esc(r["part"]),
            esc(r["n_branch_round"]),
            "<code>" + esc(r["range_round"]) + "</code>",
            esc(r["src_round"]),
            esc(r["n_branch_ledger"]),
            "<b>" + esc(r["best_now"]) + "</b>",
            esc(r["gap"]),
        ])

    upg_rows = []
    for u in upg:
        cls = "ok" if u["verdict"].startswith("升") else ""
        upg_rows.append([
            esc(u["name"]),
            esc(u["part"]),
            esc(u["before"]),
            esc(u["offered"]),
            esc(u["after"]),
            f'<b class="{cls}">{esc(u["verdict"])}</b>',
            esc(u["reason"]),
        ])

    prov_rows = []
    for p in prov:
        prov_rows.append([
            esc(p["pid"]),
            esc(p["text"]),
            "<b>" + esc(p["is_trans"]) + "</b>",
            esc(p["urtext"]),
            esc(p["basis"]),
            esc(p["independent"]),
        ])

    fz_rows = [[esc(f["fid"]), esc(f["item"]), "<code>" + esc(f["verbatim"]) + "</code>",
                esc(f["word"]), esc(f["handling"])] for f in fuzzy]

    corr_rows = [[esc(c["cid"]), esc(c["target"]), esc(c["before"]), esc(c["after"]), esc(c["basis"])]
                 for c in corr]

    doc = f"""<!DOCTYPE html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>R20 服饰图录系统提取 · 白族服饰图鉴</title>
<style>
  :root {{ --ink:#1b1a17; --mut:#6f6a60; --line:#d9d3c6; --bg:#fbf9f4; --acc:#8c2f1d; --ok:#2f6b3a; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
    font:16px/1.72 "Songti SC","Source Han Serif SC",Georgia,"Noto Serif CJK SC",serif; }}
  .wrap {{ max-width:1120px; margin:0 auto; padding:44px 26px 80px; }}
  header {{ border-bottom:2px solid var(--ink); padding-bottom:18px; margin-bottom:30px; }}
  .kicker {{ font-size:13px; letter-spacing:.22em; color:var(--mut); text-transform:uppercase; }}
  h1 {{ font-size:30px; line-height:1.3; margin:10px 0 8px; font-weight:700; }}
  .lede {{ font-size:16px; color:#3d3a34; max-width:74ch; }}
  h2 {{ font-size:20px; margin:44px 0 12px; padding-left:10px; border-left:4px solid var(--acc); }}
  h3 {{ font-size:16px; margin:26px 0 8px; }}
  p {{ max-width:78ch; }}
  .mut {{ color:var(--mut); font-size:13px; }}
  .hot {{ color:var(--acc); }}
  .ok {{ color:var(--ok); }}
  .nw {{ white-space:nowrap; }}
  .cards {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin:22px 0 8px; }}
  .card {{ border:1px solid var(--line); background:#fff; padding:14px 16px; }}
  .card b {{ display:block; font-size:28px; line-height:1.2; }}
  .card span {{ font-size:13px; color:var(--mut); }}
  .tw {{ overflow-x:auto; border:1px solid var(--line); background:#fff; margin:14px 0 8px; }}
  table {{ border-collapse:collapse; width:100%; font-size:13.5px; }}
  th, td {{ text-align:left; padding:9px 10px; border-bottom:1px solid #e9e4d9; vertical-align:top; }}
  th {{ background:#f3efe5; font-weight:600; font-size:12.5px; letter-spacing:.04em; white-space:nowrap; }}
  td.num {{ white-space:nowrap; font-variant-numeric:tabular-nums; }}
  code {{ font-family:"SFMono-Regular",Menlo,Consolas,monospace; font-size:12.5px;
          background:#f4f1e8; padding:1px 5px; border-radius:3px; }}
  .callout {{ border-left:4px solid var(--acc); background:#fff; padding:14px 18px; margin:18px 0; }}
  .callout p {{ margin:6px 0; }}
  ul {{ padding-left:22px; }} li {{ margin:6px 0; max-width:78ch; }}
  footer {{ margin-top:56px; border-top:1px solid var(--line); padding-top:16px; color:var(--mut); font-size:13px; }}
  @media (max-width:640px) {{
    .wrap {{ padding:26px 14px 54px; }}
    h1 {{ font-size:23px; }}
    h2 {{ font-size:17px; }}
    body {{ font-size:15px; }}
    table {{ font-size:12.5px; }}
    th, td {{ padding:7px 8px; }}
  }}
</style>
</head>
<body>
<div class="wrap">
<header>
  <div class="kicker">atlas-texts · r20 · costume albums</div>
  <h1>服饰图录系统提取：图录能不能把支系从「② 单源」推到<span class="nw">「② 2＋」</span>？</h1>
  <p class="lede">上一轮把已达成的每个数追到祖本，结论是「能达 2＋ 的部件极少」。本轮换一条路——去翻图录：
  图录逐件给支系、部位、尺寸，而且成批。结果先说：<b>十个来源里能公开读到正文的只有四个，能落到部件尺寸的一条也没有。</b>
  图录不是没价值，是它的价值不在尺寸上。</p>
  <p class="mut">2026-12-26 · 只计净新；strict / publishable 一律 0；只用 evidence_grade；不推送、不联系机构、不登录、不绕墙、不买书</p>
</header>

<div class="cards">
  <div class="card"><b>10</b><span>核查来源（图册 5 · 标准 1 · 在线馆藏 2 · 展签 1 · 著录转录 1）</span></div>
  <div class="card"><b>{n_readable}</b><span>正文可读</span></div>
  <div class="card"><b>{n_blocked}</b><span>不可读（需购/需借/未公开）</span></div>
  <div class="card"><b>{n_entries}</b><span>白族条目</span></div>
  <div class="card"><b>{n_size}</b><span>其中带尺寸</span></div>
  <div class="card"><b>{n_trans}</b><span>其中转引（展签／藏品卡）</span></div>
  <div class="card"><b>{n_up}</b><span>能升到 ② 2＋ 的支系</span></div>
</div>

<div class="callout">
  <p><b>一句话结论：</b>图录这条补源路，对「② 2＋」几乎无效。原因不是我们没翻到，而是图录的体例本身——</p>
  <p>1. <b>它给尺寸的那几页，全是转引馆藏品卡</b>（丽人服装网转录的四件著录，逐条带「20 世纪 50 年代…征集」）。转引不算新独立源，祖本仍是那张没上线的卡。</p>
  <p>2. <b>它给白族的那一章，只到「洱海区域」</b>。《滇之锦绣》白族部分依 DB53/T 776.1 编写，全书只选「最具代表性的一支」，落不到县村，也落不到判据②要的支系粒度。</p>
  <p>3. <b>它给的是版型，不是实物</b>。唯一成体系的数是「女装领褂规格尺寸表」（号型 160/84A），那是裁剪规格，不是量过的一件衣服。</p>
  <p>4. <b>它唯一的「约为」是头帕 20×50 cm</b>——模糊值，按规矩单列，不能并入精确值。</p>
</div>

<h2>一 · 十个来源的可用性</h2>
<p>先看路通不通。<b>六部图录里能公开读到正文的只有一部</b>；两部只在书目层面存在；两部题名本身就未定本。</p>
{table(["编号", "题名与责任者", "类型", "可读状态", "白族条目", "带尺寸"], alb_rows, widths=["8%", "30%", "12%", "34%", "8%", "8%"])}

<h3>三处必须说清的书目陷阱</h3>
<ul>
  <li><b>《中国民族服饰全集》是「同名异书」。</b>检索到至少三个出版主体用这个题名（广东人民出版社、四川美术出版社《…（第一辑）》2023 年度资助项目、邓启耀参与的丛书）。<b>未定本之前不得引用</b>，也不该记成「打不开」——它不是打不开，是我们不知道要开哪一本。</li>
  <li><b>《云南少数民族服饰》同样未定本。</b>相近题名还有邓启耀《云南少数民族服饰艺术》（1994 画册）。多轮检索只回到同一批二手转录页，没有正文本。</li>
  <li><b>《大理白族服饰》出版年两处不一致</b>：豆瓣 2017-3，两家 OPAC 记 2016。88 页、彩图、定价 100 元、ISBN 978-7-5489-2529-3 —— 书目清楚，正文要买，按规则停手。</li>
</ul>

<h2>二 · 图录里到底给了什么（逐条）</h2>
<p>下表是本轮抄到的全部 {n_entries} 条白族条目。<b>尺寸一字不改照抄</b>，包括单位、全角空格与括注；「带尺寸」一栏只统计原文真的给了数的。</p>
{table(["条号", "支系／范围", "件名", "部位", "尺寸原文", "模糊", "转引"], ent_rows, widths=["7%", "17%", "22%", "9%", "33%", "6%", "6%"])}

<h3>读这张表要注意三件事</h3>
<ul>
  <li><b>11 条带尺寸的里面，没有一条是「图录给某支系某件衣服的新实测」。</b>构成是：4 条领褂版型规格（洱海区域，号型 160/84A）、4 条转引藏品著录（下关／沙坪／周城／喜洲）、1 条馆藏纸样（背扇底样）、1 条布料（扎染布）、1 条模糊头帕。</li>
  <li><b>省博 2020 年那场展的展签，六套全部只有部件、没有尺寸。</b>「千层底圆口绣花鞋」「裤脚饰双五节芳草图案滚边」——这是「穿什么」，不是「多大」。展签体例天生不承担量值。</li>
  <li><b>沙坪那一条里有两个「摆宽」</b>（上衣摆宽 61、围腰摆宽 95）。账内 D040／D043 已分开记，但转引页排版连写，极易并成一个数——这是转引最容易出错的地方。</li>
</ul>

<h2>三 · 按部件的区间表</h2>
<p>「有值支系数」按真独立源计：同一祖本的多次转写只算一个。本轮新增列与账内列分开摆，免得把旧账算成本轮战果。</p>
{table(["部件", "本轮有值支系", "本轮区间", "本轮真独立源", "账内有值支系", "账内最好档", "缺口"], rng_rows,
       widths=["9%", "8%", "22%", "8%", "8%", "7%", "38%"])}
<p class="mut">读法：第三列「本轮区间」只有两格有内容，其中头帕那格还带「模糊」；领褂 65 是版型成品尺寸，不是单件实测，因此「本轮有值支系」记 0。八个部件里，账内已到 2＋ 的是上衣衣长／摆宽、围腰长宽、背被——<b>这三处都不是本轮补上的</b>。</p>

<h2>四 · 逐支系：能不能推到 2＋</h2>
<p>十三支逐条判，结论一致：<b>本轮 0 支升级</b>。</p>
{table(["支系", "部件", "原状态", "图录提供", "现状态", "结论", "理由"], upg_rows,
       widths=["13%", "15%", "17%", "13%", "7%", "8%", "27%"])}

<h2>五 · 来源关系：图录 → 馆藏品卡</h2>
<p>这一节是回答「它是不是新的一条腿」。判断标准只有一条：<b>这份图录是量了东西，还是抄了别人的卡片。</b></p>
{table(["编号", "来源", "是否转引", "祖本", "判据", "能否算独立源"], prov_rows,
       widths=["7%", "18%", "9%", "18%", "36%", "12%"])}

<div class="callout">
  <p><b>最容易看错的一处：</b>《滇之锦绣》与 DB53/T 776.1 看起来是「书 + 标准」两条腿，其实是同一条。
  书介原文写「本书依据上述 16 项标准编写」，白族那项就是 DB53/T 776.1《白族服饰 第1部分：洱海区域》；
  项目组是同一个（云南省标准化研究院），实物是同一批（田野 15 县 20 乡镇 24 自然村、1200 余份资料）。
  <b>即使拿到标准全文，也不能与书互证。</b>这一条不改，将来一定会有人拿「书里 20×50 + 标准里 20×50」当成两源。</p>
</div>

<h2>六 · 模糊表述单列</h2>
<p>「约为／足有／约」这类词不改写、不折算，单列在此；它们只能作量级，不能作定值进判据②。</p>
{table(["编号", "对象", "原文", "模糊词", "处置"], fz_rows, widths=["6%", "20%", "34%", "10%", "30%"])}

<h2>七 · 对上游的三条更正</h2>
<p>只提更正，不擅自改他表。第一条是硬错，必须改。</p>
{table(["编号", "位置", "原表述", "本轮判定", "依据"], corr_rows, widths=["6%", "22%", "28%", "28%", "16%"])}

<h2>八 · 未竟与下一步</h2>
<ul>
  <li><b>甸南仍然是一条腿。</b>图录里没有甸南条目；本轮无法改变上一轮的结论（全套数值只在陈萍 2014 一条链上）。</li>
  <li><b>要真补 2＋，图录不是路，拒借的馆藏是路。</b>两条现实路径：① 云南省博物馆／大理州博物馆的藏品卡本体（线上不著录，只能馆内调阅）；② 已有 2＋ 的部件改为「量级区间作图」，并在图上标「区间，非定值」。</li>
  <li><b>《大理白族服饰》（2016/2017，88 页彩图）值得列进待补清单</b>：它是地方非遗部门编的图录，最可能逐件给支系与尺寸。本轮按规则不买，只登记。</li>
  <li><b>同名异书必须先解决。</b>《中国民族服饰全集》三个出版主体，若不先定本，下一轮还会空转。</li>
</ul>

<footer>
  产出：albums.csv · entries.csv · by-part-ranges.csv · fuzzy.csv · provenance.csv · upgrade-candidates.csv · corrections.csv ·
  README.md · handover.md · verification.md · report/index.html<br>
  净新幅数 0（本轮不采集图像）· strict 0 · publishable 0 · 复现：<code>python3 build_tables.py &amp;&amp; python3 build_report.py &amp;&amp; python3 shoot.py</code>
</footer>
</div>
</body>
</html>
"""
    out = os.path.join(HERE, "report")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "index.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)
    print("wrote", path, len(doc), "bytes")


if __name__ == "__main__":
    main()
