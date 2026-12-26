#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成自包含复核报告 report/index.html（无外链资源、无 CDN、无图片外链）。

数据全部读同目录的 CSV / stats.json，改表后重跑即可：python3 build_report.py
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def rd(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def table(cols, rows, cls=""):
    """cols: [(字段, 表头, 是否窄屏隐藏, 额外class)]"""
    th = "".join('<th%s>%s</th>' % (' class="m-hide"' if c[2] else "", esc(c[1])) for c in cols)
    body = []
    for r in rows:
        tds = []
        for key, _, hide, extra in cols:
            v = esc(r.get(key, ""))
            klass = " ".join(x for x in [hide and "m-hide" or "", extra] if x)
            tds.append('<td%s>%s</td>' % (' class="%s"' % klass if klass else "", v))
        body.append("<tr>%s</tr>" % "".join(tds))
    return '<table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (
        cls, th, "".join(body))


CSS = """
:root{--ink:#1a1816;--muted:#6b645c;--line:#ddd6cc;--bg:#fbfaf7;--card:#fff;--acc:#8c2f39;--ok:#1f6b45;--bad:#9a2a2a;--warn:#8a5b0b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",system-ui,sans-serif;
line-height:1.7;-webkit-font-smoothing:antialiased}
.wrap{max-width:1100px;margin:0 auto;padding:40px 24px 72px}
h1{font-size:26px;line-height:1.35;margin:0 0 6px;letter-spacing:-.01em}
.sub{color:var(--muted);font-size:13px;margin-bottom:26px}
h2{font-size:17px;margin:38px 0 12px;padding-bottom:7px;border-bottom:1px solid var(--line)}
h2 span{color:var(--muted);font-weight:400;font-size:12px;margin-left:8px}
p{font-size:14px}
.lead{font-size:14px;background:var(--card);border:1px solid var(--line);border-left:3px solid var(--acc);
padding:14px 16px;border-radius:3px;margin:0 0 22px}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(132px,1fr));gap:10px;margin:18px 0 4px}
.kpi div{background:var(--card);border:1px solid var(--line);border-radius:4px;padding:12px 13px}
.kpi b{display:block;font-size:23px;line-height:1.2;letter-spacing:-.02em}
.kpi em{display:block;font-style:normal;color:var(--muted);font-size:11.5px;margin-top:3px}
table{width:100%;border-collapse:collapse;background:var(--card);font-size:12.5px;margin:10px 0 4px;
border:1px solid var(--line);border-radius:4px;overflow:hidden}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{background:#f3efe8;font-weight:600;font-size:11.5px;letter-spacing:.02em}
tbody tr:last-child td{border-bottom:0}
td.c{text-align:center;white-space:nowrap}
.ok{color:var(--ok);font-weight:600}
.bad{color:var(--bad);font-weight:600}
.warn{color:var(--warn);font-weight:600}
.mono{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px}
.note{color:var(--muted);font-size:12px;margin:6px 0 0}
.box{background:var(--card);border:1px solid var(--line);border-radius:4px;padding:14px 16px;margin:12px 0}
.box h3{margin:0 0 8px;font-size:13.5px}
ul{margin:6px 0 0;padding-left:20px;font-size:13.5px}
li{margin:4px 0}
.tag{display:inline-block;font-size:11px;padding:1px 7px;border-radius:10px;border:1px solid var(--line);
background:#f3efe8;color:var(--muted);margin-right:4px}
.foot{margin-top:40px;padding-top:14px;border-top:1px solid var(--line);color:var(--muted);font-size:11.5px}
@media(max-width:640px){
 .wrap{padding:24px 14px 52px}h1{font-size:20px}
 h2{font-size:15.5px}
 table{font-size:11.5px}
 th,td{padding:5px 6px;word-break:break-word;overflow-wrap:anywhere}
 .m-hide{display:none}
 table.t-vest{table-layout:fixed}
 table.t-vest th:nth-child(3),table.t-vest td:nth-child(3){width:46%}
 table.t-vest th:nth-child(10),table.t-vest td:nth-child(10){width:42%}
 .kpi b{font-size:19px}
}
"""


def main():
    st = json.load(open(os.path.join(HERE, "stats.json"), encoding="utf-8"))
    ev = rd("jacket-evidence.csv")
    va = rd("variants.csv")
    bb = rd("by-branch.csv")
    vl = rd("vest-layer.csv")
    sz = rd("size-ranges.csv")

    # 分组
    axis_order = ["襟式", "领式", "袖型", "廓形", "长度", "组合"]
    va_sorted = sorted(va, key=lambda r: (axis_order.index(r["axis"]), r["var_id"]))
    zero = [r for r in bb if r["zero_evidence"] == "yes"]
    has = [r for r in bb if r["zero_evidence"] == "no"]

    kpi = [
        (st["n_evidence"], "上衣证据条"),
        (st["n_sources_distinct"], "独立来源"),
        (st["n_variants"] - st["n_profiles"], "形制变体（6 轴）"),
        (st["n_profiles"], "组合形制"),
        ("%d/%d" % (st["n_L3_with_jacket"], st["n_L3"]), "有证据／L3 支系"),
        (st["n_L3_zero"], "零证据支系"),
        ("0", "够到“可先定”"),
        ("%d/%d" % (st["strict"], st["publishable"]), "strict／publishable"),
    ]

    h = []
    h.append('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">')
    h.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
    h.append("<title>上衣证据专档 v1 · 复核页</title>")
    h.append("<style>%s</style></head><body><div class='wrap'>" % CSS)

    h.append("<h1>上衣（上装）证据专档 v1</h1>")
    h.append('<div class="sub">docs/atlas-part-jacket-v1 ｜ 整理既有证据，不采集、不定案、不绘图 ｜ 2026-12-26 ｜ '
             '净新图片 0 幅</div>')

    h.append('<div class="lead"><b>一句话：</b>上衣今天还不能定——27 个 L3 支系里，三判据全过的是 '
             '<b>0 个</b>。全库集中到 <b>84 条</b>证据（48 源），分出 <b>27 个结构变体＋8 个组合形制</b>，'
             '其中 <b>14 个支系有上衣证据、13 个零证据</b>。最接近可定的是鹤庆·甸南与鹤庆·甸北，'
             '两支差的都是同一个东西：<b>厘米</b>。</div>')

    h.append('<div class="kpi">' + "".join(
        "<div><b>%s</b><em>%s</em></div>" % (esc(str(a)), esc(b)) for a, b in kpi) + "</div>")

    # §1 证据构成
    h.append("<h2>一、证据构成 <span>84 条怎么来的</span></h2>")
    h.append("<p>四条纪律写在表里：每条都带逐字原句（或标明是转述／影像观测）、带来源 id、带等级；"
             "<span class='mono'>verbatim</span> 列分 <b>yes</b>（逐字）／<b>partial</b>（摘录本身是转述）／"
             "<b>no</b>（影像观测或组合推断）。<b>引用本表前先看这一列。</b></p>")
    dims = {}
    for r in ev:
        d = dims.setdefault(r["dim"], [0, set()])
        d[0] += 1
        d[1].add(r["src"])
    h.append('<div class="box"><h3>按维度</h3><ul>' + "".join(
        "<li><b>%s</b> %d 条</li>" % (esc(k), v[0]) for k, v in
        sorted(dims.items(), key=lambda x: -x[1][0])) + "</ul></div>")
    h.append(table([
        ("ev_id", "编号", False, "mono"),
        ("branch_label", "支系", False, ""),
        ("dim", "维度", True, "c"),
        ("value_cn", "内容", False, ""),
        ("quote", "原句／观测", False, ""),
        ("src", "出处", False, "mono"),
        ("evidence_grade", "级", False, "c"),
        ("verbatim", "逐字", True, "c"),
        ("note", "注", True, ""),
    ], ev))
    h.append('<p class="note">共 %d 条。等级分布：A 28／B 27／C 28／A·B 混记 1；'
             '逐字 64／转述 3／影像 17。</p>' % len(ev))

    # §2 变体谱系
    h.append("<h2>二、形制变体谱系 <span>6 轴 27 变体 ＋ 8 组合</span></h2>")
    h.append("<p>按<b>可观察结构特征</b>分类，不按支系分类。每个变体给「见于哪些支系、几条证据、几个源」，"
             "并强制写一列<b>反例或缺口</b>——没有缺口说明这条变体没被认真查。</p>")
    for ax in axis_order:
        rows = [r for r in va_sorted if r["axis"] == ax]
        if not rows:
            continue
        h.append("<h3 style='font-size:14px;margin:20px 0 6px'>%s　<span class='tag'>%d 条</span></h3>"
                 % (esc(ax), len(rows)))
        h.append(table([
            ("var_id", "编号", False, "mono"),
            ("variant", "变体", False, ""),
            ("definition", "界定", True, ""),
            ("branches", "见于", False, ""),
            ("branch_count", "支系数", False, "c"),
            ("n_evidence", "证据", False, "c"),
            ("n_sources", "源", False, "c"),
            ("max_grade", "最高级", False, "c"),
            ("counterexample_or_gap", "反例／缺口", False, ""),
        ], rows))

    # §3 逐支系
    h.append("<h2>三、逐支系三判据 <span>27 个 L3 ＋ 州域＋2 参照</span></h2>")
    h.append("<p>c1 同件可判（≥2 严格面）／c2 尺寸可数（带单位）／c3 著录可画（襟·领·袖·长四项取三）。"
             "三判据<b>同时</b>过才算「可先定」。袖段数与层数<b>都不参与</b>判据。</p>")
    h.append(table([
        ("branch_label", "支系", False, ""),
        ("county", "县／市", True, ""),
        ("n_evidence", "证据", False, "c"),
        ("n_sources", "源", True, "c"),
        ("grades", "级", True, "c"),
        ("c1_same_object", "c1", False, "c"),
        ("c1_note", "c1 说明", True, ""),
        ("c2_sizes", "c2", False, "c"),
        ("c2_note", "c2 说明", True, ""),
        ("c3_structure", "c3", False, "c"),
        ("c3_parts", "覆盖要素", True, ""),
        ("readiness", "判定", False, "c"),
        ("one_line", "一句话理由", False, ""),
        ("zero_evidence", "零证据", True, "c"),
    ], bb))
    h.append('<p class="note">有上衣证据 %d 支；零证据 %d 支。判定：可先定 0（三判据全过）／接近 2（甸南、甸北，'
             '仅差一条）／有骨架 12／零证据 13。</p>' % (len(has), len(zero)))

    # §4 外层无袖件
    h.append("<h2>四、外层无袖件专列 <span>坎肩／比甲／领褂／云肩／披／臂套</span></h2>")
    h.append("<p>这一节只有一个目的：<b>不让它们再被相加成“件数”</b>。逐条判三件事——属于哪一层、"
             "与上衣是否同一件、计不计入层／件。表里刻意留了两条“不是无袖件”的行（云龙右衽黑金绒衣、"
             "阿石寨对襟衣），用来证明<b>“外层”不等于“无袖”</b>。</p>")
    h.append(table([
        ("id", "编号", True, "mono"),
        ("branch_label", "支系", False, ""),
        ("item_raw", "原文名", False, ""),
        ("category", "类别", True, ""),
        ("layer_position", "层位", True, "c"),
        ("same_garment_as_jacket", "与上衣同件", True, "c"),
        ("counts_as_layer", "计层", True, "c"),
        ("counts_as_piece", "计件", True, "c"),
        ("evidence_grade", "级", True, "c"),
        ("judgment", "判定", False, ""),
        ("note", "防错点", True, ""),
    ], vl, cls="t-vest"))

    # §5 尺寸
    h.append("<h2>五、尺寸可信区间 <span>三栏不合并</span></h2>")
    h.append("<p><b>实物量</b>／<b>文本值</b>／<b>照片估算</b>三栏各自独立，不合并、不取中、不插值。"
             "照片估算全栏为「未做」——全库没有一张带标尺的照片，估算的误差界无法界定，"
             "所以宁可空着也不填。</p>")
    h.append(table([
        ("branch_label", "支系", False, ""),
        ("scope", "对象", False, ""),
        ("field_cm", "实物量（cm）", False, ""),
        ("text_cm", "文本值（cm）", False, ""),
        ("photo_cm", "照片估算", False, "c"),
        ("round_range", "区间", False, ""),
        ("grade_mix", "级", True, "c"),
        ("note", "注", True, ""),
    ], sz))
    h.append('<p class="note">口径：实物量＝馆方藏品页／藏品卡的量；文本值＝文献与转载里转述的量；'
             '照片估算＝带标尺或可用比例尺换算的影像量。三栏各自计数（n_field／n_text／n_photo），不合并。</p>')

    # §6 争议
    h.append("<h2>六、三组争议：并列，不裁 <span>详见 conflicts.md</span></h2>")
    h.append('<div class="box"><h3>① 层数 3 vs 6</h3><p>3（E-L002「上衣由衬衣、长衣和坎肩三部分组成」）'
             '数的是<b>部件数</b>；6（省博展签「四件衬衫…两件比甲」）是<b>件数相加</b>，展签全文<b>没有「六层」二字</b>。'
             '按 ERR-01／02／03 与总则读：<b>6＝4 件衬衫＋2 件比甲的件数相加，不得读作穿了 6 层</b>；'
             '「6 层」这一档在本库里其实不存在。本档照抄，不重判。</p></div>')
    h.append('<div class="box"><h3>② 通袖长 149 与单袖长 31</h3><p>「袖通长」是<b>两袖连量、其中含衣身宽</b>；'
             '单袖是肩缝到袖口。<b>两者不同量纲，不可相减。</b>149 − 31 = 118 不对应任何一件的部位；'
             '要用 149 反推单袖须先知身宽，而全库没有一条上衣身宽（117／107／153 都只写「宽」，部位未注）。'
             '两数还不同器、不同年代、不同支系。</p></div>')
    h.append('<div class="box"><h3>③ 袖段数 ≠ 衣层数</h3><p>宾川 7 段／1 层、周城 6 段／1 层、者么 27 道／2 层、'
             '甸南老年 8 段／2—3 层；反向：甸北 0 段／1 层。<b>背面只数到 2 层是遮挡（第三层被外层完全盖住），'
             '不是证据。</b>数袖口数出的是<b>段</b>，段数是<b>下限</b>；要数层先指出是哪一件衣服。</p></div>')

    # §7 判定
    h.append("<h2>七、上衣能不能先定 <span>逐支系一句话</span></h2>")
    h.append("<p><b>0 个支系够到可先定。</b>c2（尺寸可数）是最紧的一关：全库关于上衣的厘米数，"
             "没有一条同时满足「村级归属明确＋量法注明」。c2 不过，c1 再厚也定不下来。</p>")
    h.append("<h3 style='font-size:14px;margin:20px 0 6px'>零证据的 13 支 <span class='tag'>不是“形制不明”，是连一句话都没有</span></h3>")
    h.append(table([
        ("branch_label", "支系", False, ""),
        ("county", "县／市", False, ""),
        ("c1_note", "为什么是零", False, ""),
        ("one_line", "说明", False, ""),
    ], zero))

    h.append('<div class="foot">数据源：01-evidence/literature（62 条）＋ 01-evidence/photos ＋ '
             'docs/atlas-collection-r20-{object-sizes,sleeve,layering,diannan-layering-conflict} ＋ 02-form。'
             '本页由 build_report.py 生成，无外链资源。strict / publishable = 0 / 0；净新图片 0 幅。</div>')
    h.append("</div></body></html>")

    out = os.path.join(HERE, "report", "index.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write("".join(h))
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
