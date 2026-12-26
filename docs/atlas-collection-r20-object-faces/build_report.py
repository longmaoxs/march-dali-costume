# -*- coding: utf-8 -*-
"""生成 report/index.html —— 自包含、无外链资源，1280/390 双视口可读。"""
import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def rd(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def esc(s):
    return html.escape(str(s))


def table(headers, rows, cls=""):
    th = "".join("<th>%s</th>" % esc(h) for h in headers)
    body = []
    for r in rows:
        body.append("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r))
    return ('<div class="scroll"><table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
            % (cls, th, "".join(body)))


def main():
    stats = __import__("json").load(open(os.path.join(HERE, "stats.json"), encoding="utf-8"))
    faces = rd("object-faces.csv")
    check = rd("faces-check.csv")
    single = rd("single-face.csv")
    mus = rd("no-multiview.csv")

    # 对象概览
    obj_rows = []
    for c in check:
        obj_rows.append([
            c["obj_id"], esc(c["holder"]), "<code>%s</code>" % esc(c["reg_no"]),
            esc(c["object_name_zh"]), esc(c["ethnic"]), esc(c["locality"]), esc(c["era"]),
            c["n_images"], c["faces_distinct"],
            '<b class="ok">是</b>' if c["strict_faces_ge2"] == "yes" else '<span class="no">否</span>',
            esc(c["face_bands"]),
        ])

    # 逐视角
    view_rows = []
    for v in faces:
        cls = "c-face" if v["counts_as_face"] == "1" else "c-no"
        view_rows.append([
            v["obj_id"], "<code>%s</code>" % esc(v["image_id"]), esc(v["view_zh"]),
            esc(v["face_band"]), esc(v["angle_deg"]) or "—",
            '<span class="%s">%s</span>' % (cls, "计面" if v["counts_as_face"] == "1" else "不计"),
        ])

    dim_rows = []
    for c in check:
        if c["dims_hits"] == "0":
            continue
        dim_rows.append([c["obj_id"], "<code>%s</code>" % esc(c["reg_no"]),
                         esc(c["dims_raw_cm"]), c["dims_hits"], esc(c["dims_source"])])

    single_rows = [[esc(s["holder"]), esc(s["object_name_zh"]), esc(s["reg_no"]),
                    esc(s["n_images"]), esc(s["what_page_gives"]), esc(s["why_insufficient"]),
                    "<code>%s</code>" % esc(s["code"])] for s in single]

    mus_rows = []
    badge = {"MULTIVIEW_YES": "b-ok", "NO_MULTIVIEW": "b-no", "NO_OBJECT": "b-mid",
             "BLOCKED": "b-bad", "UNREACHABLE": "b-bad", "NO_PUBLIC_DB": "b-no", "NO_API": "b-mid"}
    label = {"MULTIVIEW_YES": "会多视角", "NO_MULTIVIEW": "不给多视角", "NO_OBJECT": "多视角但无此类藏品",
             "BLOCKED": "拦截/不可核实", "UNREACHABLE": "不可达", "NO_PUBLIC_DB": "无公开藏品库",
             "NO_API": "有库无接口"}
    for m in mus:
        mus_rows.append([esc(m["holder_cn"]), esc(m["site"]), esc(m["reach"]),
                         esc(m["images_per_object"]),
                         '<span class="badge %s">%s</span>' % (badge[m["verdict"]], label[m["verdict"]]),
                         esc(m["evidence"])])

    doc = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 对象面部专项 · 同一馆藏号下的多视角</title>
<style>
:root{--ink:#241f1b;--sub:#6b6157;--line:#e3dccf;--bg:#fbfaf7;--card:#fffdf9;--accent:#8a4a2f;--ok:#2f6b46;--no:#a8503f}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font-family:"Songti SC","Noto Serif CJK SC",Georgia,serif;line-height:1.75}
.wrap{max-width:1040px;margin:0 auto;padding:40px 24px 72px}
header{border-bottom:2px solid var(--ink);padding-bottom:18px;margin-bottom:28px}
.kicker{font-size:12px;letter-spacing:.18em;color:var(--sub);text-transform:uppercase}
h1{font-size:30px;margin:.35em 0 .2em;line-height:1.35}
.lede{color:var(--sub);font-size:15px;margin:0}
h2{font-size:19px;margin:44px 0 10px;padding-left:10px;border-left:4px solid var(--accent)}
h3{font-size:15px;margin:24px 0 8px}
p{margin:.6em 0}
.kpis{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin:24px 0 8px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:9px;padding:12px 10px}
.kpi b{display:block;font-size:24px;line-height:1.2}
.kpi span{font-size:11px;color:var(--sub)}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:12px 0;border:1px solid var(--line);border-radius:9px;background:var(--card)}
table{border-collapse:collapse;width:100%;font-size:12.5px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{background:#f4efe6;font-weight:600;white-space:nowrap;position:sticky;top:0}
tbody tr:last-child td{border-bottom:0}
td:first-child,th:first-child{white-space:nowrap}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;background:#f2ece2;padding:1px 5px;border-radius:4px}
.c-face{color:var(--ok);font-weight:600}.c-no{color:var(--sub)}
.ok{color:var(--ok)}.no{color:var(--no)}
.badge{display:inline-block;font-size:11px;padding:2px 8px;border-radius:99px;white-space:nowrap}
.b-ok{background:#e4f0e7;color:#265c3c}.b-no{background:#f6e6e2;color:#8d4433}
.b-mid{background:#f2ecdd;color:#7a5f22}.b-bad{background:#efe7e4;color:#7a4a3f}
.note{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);
 border-radius:8px;padding:14px 16px;margin:16px 0;font-size:14px}
.note b{color:var(--accent)}
ul{margin:.5em 0 .5em 1.2em;padding:0}li{margin:.3em 0}
footer{margin-top:44px;padding-top:16px;border-top:1px solid var(--line);color:var(--sub);font-size:12px}
@media (max-width:640px){
 .wrap{padding:26px 14px 56px}
 h1{font-size:22px}
 .kpis{grid-template-columns:repeat(2,1fr)}
 .kpi b{font-size:20px}
 table{font-size:11.5px;min-width:760px}
 .scroll{border-radius:8px}
 th,td{padding:6px 8px}
}
</style></head><body><div class="wrap">
<header>
<div class="kicker">大理白族服饰图鉴 · 证据专项 · 2026-12-26</div>
<h1>判据①的另一条路：同一馆藏号下的多视角</h1>
<p class="lede">上一轮复核的结论是「同人未证、同件不成立」——7 项同一性特征全数落空。本轮不再比对两张互不相干的照片，而是直接找天生带同一性锚的对象：博物馆藏品。同一馆藏号下的正视／侧视／背视，本身就是同一件的铁证。</p>
</header>

<div class="kpis">
  <div class="kpi"><b>__OBJ__</b><span>多视角对象（件）</span></div>
  <div class="kpi"><b>__GE2__</b><span>满足 ≥2 严格面</span></div>
  <div class="kpi"><b>__FACES__</b><span>可计严格面（个）</span></div>
  <div class="kpi"><b>__VIEWS__</b><span>逐图判读（张）</span></div>
  <div class="kpi"><b>__DIMS__</b><span>带尺寸对象（件）</span></div>
  <div class="kpi"><b>0</b><span>strict / publishable</span></div>
</div>

<h2>一、结论先看</h2>
<div class="note">
<b>4 件</b>白族头饰满足「≥2 严格面」，全部来自 V&amp;A 2025 年入藏的云南白族头饰（FE.148／149／150／151-2025）。其中 <b>3 件</b>在头模上给出 <b>正 0°／侧 90°／背 180°</b> 三面，是本次唯一能直接支撑三视图的实物证据。
<br><br>
<b>另外 3 件</b>有多图却 <b>0 个严格面</b>：V&amp;A 的彝族男装三件套（六图全是平铺）、SMVK 的两件白族扎染布（整幅平铺＋局部）。这条要写进方法里——<b>「有六张图」和「有六个面」是两件事</b>。
<br><br>
<b>没有产出的馆</b>：大英 403、布鲁克林与凯布朗利超时、大理州博 403、贵州省博与广西民族博域名不可解析、里特贝格无公开藏品库、皮特河有库无接口。云南省博与云南民族博的服饰页<b>一件都只给一张图</b>，Wereldmuseum 莱顿的记录页结构上就只有一个图位。
</div>

<h2>二、判定口径（写死在这里，便于复核）</h2>
<ul>
<li><b>严格面</b>＝可判读立面（人台／头模穿戴，或器物直立正对镜头）<b>且</b>相机轴与对象轴夹角落在 0±10／90±10／180±10。</li>
<li><b>不计面</b>：平铺、俯视、45°／135° 斜角、局部细节。这四类在展陈照里最常见，也最容易被当成「多视角」。</li>
<li><b>同一性依据</b>：同一藏品页、同一馆藏号。页面若把一套多件混在同一号下（如 FE.263:1 to 3-2018），只能锚到「套」，不能锚到「单件」——本轮如实标注。</li>
<li><b>只计净新</b>；<b>strict 与 publishable 一律 0</b>；等级只用 evidence_grade。</li>
</ul>

<h2>三、多视角对象总表</h2>
__OBJTABLE__

<h2>四、逐视角判定</h2>
<p>每一行是一次实际目视判读。同一对象的两个「背面」只算一个面（表中仍分列，供核对）。</p>
__VIEWTABLE__

<h2>五、面不足：可锚不可用</h2>
<p>馆藏号能锚住同一性，但面不够——单图，或有多图却全是平铺／局部。这类<b>不硬凑</b>，单列。</p>
__SINGLETABLE__

<h2>六、逐馆：谁给多视角，谁不给</h2>
<p>14 家逐馆实测。「不给多视角」＝页面结构上每件只有一个图位，不是「没找到」。</p>
__MUSTABLE__

<h2>七、可量参照</h2>
<p>V&amp;A 四件头饰页面同时给出厘米尺寸（<b>单源</b>，仅馆方页；未做任何换算，也未把「Length」自行指派到具体测点）。其中 FE.148 给 5 个量、FE.151 给 4 个量，页面未逐项注明测点，属<b>悬置项</b>，不进比例表。彝族套装与 SMVK 两件扎染布页面均无尺寸。</p>
__DIMTABLE__

<h2>八、局限（明写）</h2>
<ul>
<li>四条严格面全部来自<b>同一个馆、同一批 2025 年入藏</b>。它们是「证据类型」的突破，不是「地域覆盖」的突破——大理以外、白族以外仍为空。</li>
<li>头饰的三面是<b>器物三面</b>，不是<b>穿着三面</b>。头模能证明结构与工艺，证明不了包头时的束扎方式与人体的贴合。</li>
<li>FE.148／150 无 90° 侧视，两个面靠「对置立面」成立；若下游要求三面齐全，这两件应降为两面件。</li>
<li>V&amp;A 页面的产地只到「Yunnan」；FE.148 的周城出自 summaryDescription，其余三件没有村籍——按规约不得升格为村。</li>
<li>未推送、未联系机构、未登录、未绕人机校验、未使用代理；400px 门槛未放宽（本轮判读用 1000px 宽原图）。</li>
</ul>

<footer>数据：object-faces.csv ／ faces-check.csv ／ single-face.csv ／ no-multiview.csv ／ stats.json ·
生成脚本：build_tables.py → build_report.py → shots.py ·
判读日期 2026-12-26 · 分支 longmaoxs/jinhua-lane-overseas</footer>
</div></body></html>"""

    doc = (doc.replace("__OBJ__", str(stats["objects_with_multiview"]))
              .replace("__GE2__", str(stats["objects_ge2_strict_faces"]))
              .replace("__FACES__", str(stats["distinct_strict_faces"]))
              .replace("__VIEWS__", str(stats["views_total"]))
              .replace("__DIMS__", str(stats["dims_objects"])))
    doc = doc.replace("__OBJTABLE__", table(
        ["编号", "馆", "馆藏号", "品名", "族属", "产地", "年代", "图数", "面数", "≥2严格面", "面别"],
        obj_rows))
    doc = doc.replace("__VIEWTABLE__", table(
        ["对象", "图档名", "视角（自判）", "面别", "角度°", "计面"], view_rows))
    doc = doc.replace("__DIMTABLE__", table(
        ["对象", "馆藏号", "页面原文（cm）", "量数", "来源"], dim_rows))
    doc = doc.replace("__SINGLETABLE__", table(
        ["馆", "对象", "馆藏号", "图数", "页面给什么", "为什么不足", "代码"], single_rows))
    doc = doc.replace("__MUSTABLE__", table(
        ["馆", "站点", "可达", "每件图数", "判定", "依据"], mus_rows))

    out = os.path.join(HERE, "report", "index.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)
    print("wrote", out, len(doc.encode("utf-8")), "bytes")


if __name__ == "__main__":
    main()
