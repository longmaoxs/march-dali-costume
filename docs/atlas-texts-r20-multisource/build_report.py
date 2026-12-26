#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 report/index.html（自包含、可离线、1280/390 双视口验收）。"""
import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
import build_tables as B

PARTS_ORDER = ["头帕宽", "围腰长宽", "袖长", "裤长裤脚", "孝布", "银饰件数", "层数", "鞋通长",
               "上衣衣长/摆宽", "背被", "袖套"]

LIMIT = {"头帕宽": ("只能给『方巾 1 尺 2 寸』这一档；四地四型互不可比", "甸南/剑川/云龙都缺实物"),
         "围腰长宽": ("周城型有 2＋ 可作量级区间（46—98 cm）；甸南新娘围腰仍 1 源", "甸南 72/72/96 只一条腿"),
         "袖长": ("喜洲 31 与下关 149 是两个口径，各自 1 源；甸南无绝对袖长", "量法未说明，不可互推"),
         "裤长裤脚": ("裤长仅省博卡 98 cm；甸南只有束口位置", "束口位置≠裤长"),
         "孝布": ("三地各 1 源且互相矛盾（3.5 尺 / 6—8 尺 / 117—150 cm）", "同县不能互校"),
         "银饰件数": ("甸南 12 条×40 cm 单源；新华手镯 80 g 是另一件", "不可混为一件"),
         "层数": ("帽 2 层/60 褶、帽花 4 层、鞋底 3 层、上衣 3 部分全在同一文本族", "知乎访谈未复核"),
         "鞋通长": ("仅沙坪 22 cm 一条；甸南无通长", "缺甸南鞋长"),
         "上衣衣长/摆宽": ("周城型 2＋（71.5—122.8）；喜洲/沙坪 1 源", "两口径（衣长/通袖）混用"),
         "背被": ("三机构三件，2＋；但品类不同", "192 是否含背带未说明"),
         "袖套": ("甸南 22×25、11 道花边，单源", "—")}


def tier_by_part():
    d = {}
    for r in B.INDEP:
        d.setdefault(r["part"], []).append(r)
    out = []
    for p in PARTS_ORDER:
        rows = d.get(p, [])
        if not rows:
            continue
        tiers = [r["tier"] for r in rows]
        best = "2＋" if "2＋" in tiers else ("1" if "1" in tiers else "0")
        lim = LIMIT.get(p, ("", ""))
        out.append(dict(part=p, best=best, n=len(rows), limit=lim[0], gap=lim[1]))
    return out


def main():
    inv = list(csv.DictReader(open(os.path.join(HERE, "numeric-inventory.csv"), encoding="utf-8-sig")))
    same = list(csv.DictReader(open(os.path.join(HERE, "same-source.csv"), encoding="utf-8-sig")))
    indep = list(csv.DictReader(open(os.path.join(HERE, "independent-count.csv"), encoding="utf-8-sig")))
    single = list(csv.DictReader(open(os.path.join(HERE, "single-source.csv"), encoding="utf-8-sig")))
    prov = list(csv.DictReader(open(os.path.join(HERE, "provenance.csv"), encoding="utf-8-sig")))

    fams = {}
    for r in inv:
        fams.setdefault(r["family"], 0)
        fams[r["family"]] += 1
    n_ach = sum(1 for r in inv if r["state"] == "achieved")
    n_cand = len(inv) - n_ach
    dn_rows = [r for r in inv if r["family"] == "FAM-DN"]
    n_tongyuan = sum(1 for g in same if g["verdict"].startswith("同源"))
    parts = tier_by_part()
    n2 = sum(1 for p in parts if p["best"] == "2＋")

    def esc(s):
        return html.escape(str(s))

    # —— 谱系图
    lineage = """
    <div class="lin">
      <div class="lin-root"><b>祖本</b>　陈萍《鹤庆甸南白族新娘服赏析》<span class="mut">（大理州博物馆·2014；豆丁 05-16／新浪 11-13）</span><br>
        <span class="num">围腰 72／72／96　把手 35×3　腰带 58×3.5　方巾 43　袖差 15　袖口 24　袖套 22×25　肩窝 35　帽檐 30／帽口 15／60 褶　银链 12×40</span></div>
      <div class="lin-branch">
        <div class="node"><b>逐字转录</b><br>州政府页 2026<br><span class="mut">含 l4／l5 错字；银丝 0.1 脱落</span></div>
        <div class="node"><b>再转录</b><br>民族文化资源库<br><span class="mut">保留 0.1；自注『来源：州政府网』</span></div>
        <div class="node"><b>逐字转录</b><br>大理旅游网 2019<br><span class="mut">连『在是』错字一并保留</span></div>
        <div class="node edit"><b>编辑改写 8 处</b><br>鹤庆县政府 2020<br><span class="mut">14→16　35→33　3→3.5　4→3<br>0.6→0.4　1.5→1　8-10→10　2-3→2</span></div>
        <div class="node edit"><b>剪切拼接</b><br>文旅头条／网易 2022<br><span class="mut">帽段逐字抄祖本＋数值取县页</span></div>
      </div>
      <div class="lin-foot">五个页面、两种数值版本，<b>只有一个原始调查</b>。复核前被当作「州页 vs 县页互证」的 8 组数，全部落在这一条链上。</div>
    </div>"""

    def same_rows():
        out = []
        for g in same:
            cls = "ty" if g["verdict"].startswith("同源") else "ind"
            out.append(
                f"<tr class='{cls}'><td class='mono' data-l='组'>{esc(g['gid'])}</td><td data-l='部件'>{esc(g['part'])}</td>"
                f"<td class='num' data-l='值'>{esc(g['value'])}</td>"
                f"<td class='mono' data-l='成员'>{esc(g['members'])}</td>"
                f"<td data-l='判定'>{esc(g['verdict'])}</td>"
                f"<td class='sm' data-l='证据'>{esc(g['proof'])}</td></tr>")
        return "\n".join(out)

    def indep_rows():
        out = []
        for r in indep:
            cls = {"2＋": "t2", "1": "t1", "0": "t0"}[r["tier"]]
            out.append(
                f"<tr><td class='mono' data-l='编号'>{esc(r['cid'])}</td><td data-l='部件'>{esc(r['part'])}</td>"
                f"<td data-l='支系／类型'>{esc(r['scope'])}</td>"
                f"<td class='num' data-l='数值'>{esc(r['claim'])}</td>"
                f"<td class='tier {cls}' data-l='档'>{esc(r['tier'])}</td>"
                f"<td class='sm' data-l='依据'>{esc(r['basis'])}</td></tr>")
        return "\n".join(out)

    def single_rows():
        out = []
        for r in single:
            out.append(
                f"<tr><td class='mono' data-l='编号'>{esc(r['sid'])}</td><td data-l='部件'>{esc(r['part'])}</td>"
                f"<td class='num' data-l='数值'>{esc(r['claim'])}</td>"
                f"<td class='mono sm' data-l='涉及记录'>{esc(r['records'])}</td>"
                f"<td data-l='为什么单源'>{esc(r['why'])}</td>"
                f"<td class='sm no' data-l='禁止用法'>{esc(r['forbid'])}</td></tr>")
        return "\n".join(out)

    def part_rows():
        out = []
        for p in parts:
            cls = {"2＋": "t2", "1": "t1", "0": "t0"}[p["best"]]
            out.append(f"<tr><td data-l='部件'><b>{esc(p['part'])}</b></td>"
                       f"<td class='tier {cls}' data-l='独立源档位'>{esc(p['best'])}</td>"
                       f"<td data-l='能支撑到哪一步'>{esc(p['limit'])}</td>"
                       f"<td class='sm mut' data-l='缺口'>{esc(p['gap'])}</td></tr>")
        return "\n".join(out)

    css = """
:root{--ink:#1b1b18;--ink2:#4a4a44;--mut:#7d7d74;--line:#dcd9cf;--bg:#faf9f4;--card:#fffef9;
--ty:#8c3f2f;--ind:#2f5d50;--acc:#a8752a}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font-family:"Songti SC","Source Han Serif SC",Georgia,serif;line-height:1.72;-webkit-font-smoothing:antialiased}
.wrap{max-width:1120px;margin:0 auto;padding:56px 40px 80px}
header{border-bottom:2px solid var(--ink);padding-bottom:20px;margin-bottom:8px}
.kicker{font-family:"PingFang SC",sans-serif;font-size:11px;letter-spacing:.28em;color:var(--acc);text-transform:uppercase}
h1{font-size:32px;line-height:1.28;margin:10px 0 8px;font-weight:700;letter-spacing:.01em}
.sub{color:var(--ink2);font-size:14px;font-family:"PingFang SC",sans-serif}
.meta{margin-top:14px;font-family:"PingFang SC",sans-serif;font-size:12px;color:var(--mut);display:flex;gap:18px;flex-wrap:wrap}
h2{font-size:20px;margin:44px 0 6px;font-weight:700;letter-spacing:.02em}
h2 .no{font-family:"PingFang SC",sans-serif;font-size:12px;color:var(--acc);letter-spacing:.2em;margin-right:10px}
h3{font-size:15px;margin:26px 0 6px;color:var(--ink2);font-family:"PingFang SC",sans-serif;font-weight:600}
p{margin:10px 0;font-size:15px}
.lede{font-size:16px;color:var(--ink2)}
.kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:2px;margin:22px 0 6px;border:1px solid var(--line);background:var(--line)}
.kpi{background:var(--card);padding:16px 14px}
.kpi b{display:block;font-size:30px;line-height:1.1;font-family:"PingFang SC",sans-serif;font-weight:600;letter-spacing:-.02em}
.kpi span{display:block;font-size:11.5px;color:var(--mut);margin-top:6px;font-family:"PingFang SC",sans-serif;letter-spacing:.03em}
.kpi .warn{color:var(--ty)}
.lin{border:1px solid var(--line);background:var(--card);padding:20px 22px;margin:18px 0}
.lin-root{font-size:14.5px;border-left:3px solid var(--ty);padding-left:12px}
.lin-branch{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin:16px 0 4px;padding-top:16px;border-top:1px dashed var(--line)}
.node{font-size:12.5px;font-family:"PingFang SC",sans-serif;background:#f4f1e8;padding:9px 10px;border-left:2px solid var(--mut)}
.node.edit{border-left-color:var(--acc);background:#f8f1e4}
.node .mut{display:block;margin-top:4px;font-size:11px;line-height:1.5}
.lin-foot{font-size:13px;color:var(--ink2);padding-top:12px;border-top:1px dashed var(--line);font-family:"PingFang SC",sans-serif}
.num{font-family:"PingFang SC",sans-serif;font-size:12.5px;color:var(--acc)}
.mut{color:var(--mut)}
table{width:100%;border-collapse:collapse;margin:14px 0 4px;font-size:13px;background:var(--card)}
th{background:#f1eee4;text-align:left;font-family:"PingFang SC",sans-serif;font-weight:600;font-size:11.5px;
letter-spacing:.06em;padding:8px 10px;border-bottom:1px solid var(--ink);white-space:nowrap}
td{padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
tbody tr.ty td:first-child{border-left:3px solid var(--ty)}
tbody tr.ind td:first-child{border-left:3px solid var(--ind)}
tr.ty{background:#fdf8f6}
.mono{font-family:"SF Mono",Menlo,monospace;font-size:11.5px;letter-spacing:-.02em}
td.mono{white-space:nowrap}
.sm{font-size:12px;line-height:1.6}
.no{color:var(--ty)}
.tier{font-family:"PingFang SC",sans-serif;font-weight:600;text-align:center;white-space:nowrap}
.t2{color:var(--ind)} .t1{color:var(--acc)} .t0{color:var(--ty)}
.note{border-left:3px solid var(--acc);background:#f8f1e4;padding:12px 16px;font-size:13.5px;margin:16px 0;
font-family:"PingFang SC",sans-serif;line-height:1.7}
ul{margin:8px 0 8px 0;padding-left:20px;font-size:14.5px}
li{margin:5px 0}
footer{margin-top:52px;padding-top:16px;border-top:1px solid var(--line);font-size:12px;color:var(--mut);font-family:"PingFang SC",sans-serif}
.two{display:grid;grid-template-columns:1fr 1fr;gap:26px}
@media(max-width:900px){.wrap{padding:36px 20px 60px}h1{font-size:24px}
.kpis{grid-template-columns:repeat(2,1fr)}.lin-branch{grid-template-columns:1fr}
.two{grid-template-columns:1fr}table{font-size:12.5px}th,td{padding:7px 8px}}
@media(max-width:520px){.wrap{padding:24px 14px 48px}h1{font-size:21px}h2{font-size:17px}
.kpi b{font-size:24px}.kpis{grid-template-columns:1fr 1fr}
.kpi:last-child{grid-column:1 / -1}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
table,tbody,tr,td{display:block;width:100%}
thead{display:none}
tr{border-bottom:1px solid var(--line);padding:7px 0 8px;margin:0}
td{border:0;padding:2px 0;font-size:12.5px;line-height:1.6}
td::before{content:attr(data-l);display:inline-block;min-width:6.6em;padding-right:4px;color:var(--mut);
font-family:"PingFang SC",sans-serif;font-size:10.5px;letter-spacing:.04em;vertical-align:top}
td.mono{white-space:normal}
tbody tr.ty td:first-child{border-left:0}
td.tier{text-align:left}}
"""

    doc = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 多源同源核验｜甸南数值的可追溯性</title><style>{css}</style></head><body><div class="wrap">
<header>
<div class="kicker">march-dali-costume · atlas-form-pilot · R20 multisource</div>
<h1>同一句话，五个网页：<br>判据②的「互证」有多少是转引</h1>
<div class="sub">甸南新娘装、甸北方巾、剑川孝布、周城围腰——把已达成的每一个数追到原始文献，再做同源检测</div>
<div class="meta"><span>2026-12-26</span><span>本表只计净新；strict 与 publishable 一律 0</span><span>evidence_grade 单轨</span></div>
</header>

<h2><span class="no">01</span>结论</h2>
<p class="lede">甸南那三个数（檐 30／口 15／褶 60）确实只有一条腿，而且比预想的更彻底：<b>州政府页、鹤庆县页、文旅头条、大理旅游网、民族文化资源库</b>五个页面，全部可以追到<b>同一篇 2014 年大理州博物馆的调查文</b>（陈萍《鹤庆甸南白族新娘服赏析》）。复核前被当作「两源一致」的 8 组数，全部落在这一条链上。</p>
<div class="kpis">
<div class="kpi"><b>155</b><span>逐条盘点的数值记录</span></div>
<div class="kpi"><b>33</b><span>同源／同值组（判同源 {n_tongyuan} 组）</span></div>
<div class="kpi"><b>{n2}</b><span>部件已达独立源 2＋</span></div>
<div class="kpi"><b>{len(single)}</b><span>仍单源、只能作参考的条目</span></div>
<div class="kpi"><b class="warn">0</b><span>本轮新入账独立源（候选 1 条）</span></div>
</div>
<div class="note"><b>一句话给形制阶段：</b>甸南新娘装的每一处厘米数，目前都只能算「一家之言」；周城型围腰与上衣有 2＋ 独立馆藏卡可支撑量级；孝布三地三说互相矛盾，谁都定不了案。</div>

<h2><span class="no">02</span>核心发现：甸南是一条链，不是两个源</h2>
{lineage}
<h3>怎么判的（四条硬证据）</h3>
<ul>
<li><b>逐字同句：</b>州政府页「围腰长而大，全长72厘米…使长衣的袖口处露出2－3厘米」，与陈萍原文一字不差，连「l4」「l5」的全角错字都一起过去。</li>
<li><b>脱字可复原：</b>州政府页写「细丝即用较细的银丝（直径厘米）」，缺了数；民族文化资源库版作「(直径0.1厘米)」，且页首自注「来源：大理白族自治州人民政府网」——证明州页是转录，脱漏的是 0.1。</li>
<li><b>改写只动数：</b>鹤庆县页保留「围腰长且大」「肩窝特别大，足有」「帽口下另有一条士林兰布衬子」等原句，只把 8 处数值换掉（14→16、35→33、3→3.5、4→3、0.6→0.4、1.5→1、8-10→10、2-3→2）。这是编辑，不是第二次测量。</li>
<li><b>拼接痕迹：</b>文旅头条 2022 的帽段与陈萍逐字同（「分为平顶和帽口两层连体…篾环作衬…两道黑辫子镶嵌」），但肩窝 33、绦须 10、露出 2、花边「11 道」全部随县页——一份稿子同时踩在两个版本上。</li>
</ul>

<h2><span class="no">03</span>逐部件：独立源 0／1／2＋</h2>
<p>「2＋」只给到：作者、机构、年代皆不同，且互不引用、措辞不同的两组以上文本。<b>同一原始的不同转写，一律记 1。</b></p>
<div class="scroll"><table>
<thead><tr><th>部件</th><th>独立源档位</th><th>能支撑到哪一步</th><th>缺口</th></tr></thead>
<tbody>{part_rows()}</tbody></table></div>

<h3>明细（{len(indep)} 条）</h3>
<div class="scroll"><table>
<thead><tr><th>编号</th><th>部件</th><th>支系／类型</th><th>数值</th><th>档</th><th>依据</th></tr></thead>
<tbody>{indep_rows()}</tbody></table></div>

<h2><span class="no">04</span>只靠一条腿的数（{len(single)} 条）</h2>
<p>下列各条在形制阶段<b>只能作参考</b>，不能作为定案依据；也不许在图上标成实测比例。</p>
<div class="scroll"><table>
<thead><tr><th>编号</th><th>部件</th><th>数值</th><th>涉及记录</th><th>为什么单源</th><th>禁止用法</th></tr></thead>
<tbody>{single_rows()}</tbody></table></div>

<h2><span class="no">05</span>同源检测全表（{len(same)} 组）</h2>
<div class="scroll"><table>
<thead><tr><th>组</th><th>部件</th><th>值</th><th>成员</th><th>判定</th><th>证据</th></tr></thead>
<tbody>{same_rows()}</tbody></table></div>

<h2><span class="no">06</span>方法</h2>
<ul>
<li><b>净新口径：</b>只收本轮真正新出现的数与源；重复转载记为「同源」，不重复计数。strict／publishable 一律 0。</li>
<li><b>同源判定：</b>①有引用关系（一方点名另一方）②措辞逐字重合或仅改数 ③同一页面／同一展签／同一县志条目 ④同一作者同文多版。命中任一即判同源。</li>
<li><b>象征数单列：</b>如「1 尺 2 寸＝12 个月」「3 丈 6 尺＝360 天」，即便两文独立，也是同一口传常数，不计为两次测量。</li>
<li><b>口径不混用：</b>袖长≠袖通长；束口位置≠裤长；层数≠件数。凡混用一律拆行。</li>
<li><b>限制：</b>知乎策展人访谈（S-OBJ-DN-04）本次被平台阻断，未复核，按「不计独立」处理；两篇 2025 年期刊论文（《天津纺织科技》李胤霖等；万方编号 tjfzkj202502006）疑为真独立源，全文需付费，未获数据，列候选不入账。</li>
</ul>

<footer>march-dali-costume / atlas-form-pilot · docs/atlas-texts-r20-multisource · 表：numeric-inventory.csv（{len(inv)} 行，含候选 {n_cand}）· provenance.csv（{len(prov)} 源）· same-source.csv（{len(same)} 组）· independent-count.csv（{len(indep)} 行）· single-source.csv（{len(single)} 行）</footer>
</div></body></html>"""

    with open(os.path.join(HERE, "report", "index.html"), "w", encoding="utf-8") as fh:
        fh.write(doc)
    print("report written", len(doc), "bytes")


if __name__ == "__main__":
    main()
