#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把四张 CSV ＋ 结论写成单文件离线报告（无图片、无外链、无脚本）。

输出：
    build/atlas-form-criteria-proposal/report.html
    docs/atlas-form-criteria-proposal/report.html
"""
import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(ROOT, "build", "atlas-form-criteria-proposal")


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))



LABELS = {
    "branch_cn": "支系", "photos_n": "登记照", "redistributable_n": "可分发",
    "c1_same_item": "① 同件两面", "c2_number": "② 可量", "c3_text": "③ 四要素",
    "closest_cell": "最接近的一格", "missing_one_thing": "只差这一件事",
    "scenario_id": "方案", "name": "口径", "branches_openable": "可开画支系",
    "parts_openable": "可开画格数", "cost": "代价", "risk": "风险", "verdict": "结论",
    "A_open": "A", "B_open": "B", "C_open": "C",
    "B_level": "B 层级", "B_parts": "B 格数", "C_level": "C 层级", "C_parts": "C 格数",
    "recommended": "建议", "gap_id": "#", "part": "部件", "gap_kind": "缺口性质",
    "priority": "优先级", "minimal_action": "最小动作",
}

def table(caption, fields, rs, cls=""):
    head = "".join("<th>%s</th>" % html.escape(LABELS.get(f, f)) for f in fields)
    body = []
    for r in rs:
        cells = []
        for f in fields:
            v = r.get(f, "")
            mark = ""
            if f in ("A_open", "B_open", "C_open", "verdict", "ready_now"):
                if v == "是" or v == "推荐":
                    mark = " class=ok"
                elif v == "否":
                    mark = " class=no"
            cells.append("<td%s data-label=\"%s\">%s</td>" % (mark, html.escape(LABELS.get(f, f)),
                                                                html.escape(v).replace("\n", "<br>")))
        body.append("<tr>%s</tr>" % "".join(cells))
    return ('<div class="tw"><table class="%s"><caption>%s</caption><thead><tr>%s</tr></thead>'
            "<tbody>%s</tbody></table></div>" % (cls, caption, head, "".join(body)))


def main():
    cs = rows("current-state.csv")
    sc = rows("scenario-compare.csv")
    bv = rows("by-branch-verdict.csv")
    gp = rows("mandatory-gaps.csv")

    b_open = sum(1 for r in bv if r["B_open"] == "是")
    c_open = sum(1 for r in bv if r["C_open"] == "是")
    b_parts = sum(int(r["B_parts"]) for r in bv)
    c_parts = sum(int(r["C_parts"]) for r in bv)
    p0 = sum(1 for r in gp if r["priority"] == "P0")

    summary = [
        {"k": "全库 ready（现口径 A）", "v": "0 支 / 0 格"},
        {"k": "① 同件两面达标的器物格", "v": "1（周城新娘冠）"},
        {"k": "② 真独立源 2＋", "v": "3 处（含周城冠第 4 处不互证）"},
        {"k": "③ 四要素齐的部件格", "v": "13 / 2,105 条图注（上游口径，0.62%；可复算分母 2,139）"},
        {"k": "④ 支系专属可再分发件", "v": "0 支（91 张里 10 张可分发，全在州域层）"},
        {"k": "A 可开画支系", "v": "0"},
        {"k": "B 分层制可开画", "v": "%d 支 / %d 格（周城 器物级；甸南、鹤庆 部件级）" % (b_open, b_parts)},
        {"k": "C 区间制可开画", "v": "%d 支 / %d 格（比 B 只多 1 格）" % (c_open, c_parts)},
        {"k": "推荐", "v": "B 分层制"},
        {"k": "必须先补的口子", "v": "%d 处（P0 %d 处）" % (len(gp), p0)},
    ]

    body = []
    body.append("<h1>形制判据口径方案</h1>")
    body.append('<p class="lead">2026-12-26 · 只写方案，不采集、不改既有结论。'
                '净新 0 幅；strict／publishable 一律 0；只用 evidence_grade；不推送、不联系机构；不绘图。</p>')

    body.append("<h2>0 · 一页结论</h2>")
    body.append("<ol>"
                "<li><b>按现口径全库 ready 会长期为 0</b>：四判据交集是空集。① 只有 1 格、② 只有 3 处、③ 13/2,105（上游口径）、④ 0 支。</li>"
                "<li><b>A → 0 支；B → 3 支 4 格；C → 3 支 5 格。</b>换口径能救的只有周城／甸南／鹤庆，其余 6 支缺的是素材本身。</li>"
                "<li><b>推荐 B 分层制</b>：把「可画」拆成器物级／部件级／整套级，④ 从绘图前置移到发布前置。</li>"
                "<li><b>A 被否</b>：算术上恒 0，且 ④ 管的是分发、不是认知，放错位置即死锁。</li>"
                "<li><b>C 被否</b>：只多 1 格，却要放下「同件」判据；区间宽度 ±20% 画不出形制。</li>"
                "<li><b>22 处口子必须先补</b>，其中 6 处是整支连图带数都没有，换口径救不了。</li>"
                "</ol>")

    body.append("<h2>1 · 关键数</h2>")
    body.append("<table><thead><tr><th>项</th><th>值</th></tr></thead><tbody>" +
                "".join("<tr><td>%s</td><td><b>%s</b></td></tr>" % (html.escape(r["k"]), html.escape(r["v"]))
                        for r in summary) + "</tbody></table>")

    body.append('<h2>2 · 现状：九支系</h2>')
    body.append('<p>一行一支。<b>①</b> 同件两面／<b>②</b> 可量／<b>③</b> 四要素／<b>④</b> 可分发。'
                '九支 ④ 全为 0；只有 3 支亮过灯。</p>')
    body.append(table("九支系现状（current-state.csv，9 行）",
                      ["branch_cn", "photos_n", "redistributable_n", "c1_same_item", "c2_number",
                       "c3_text", "closest_cell", "missing_one_thing"],
                      cs))

    body.append("<h2>3 · 三套口径对比</h2>")
    body.append(table("三套口径（scenario-compare.csv，3 行）",
                      ["scenario_id", "name", "branches_openable", "parts_openable", "cost", "risk", "verdict"],
                      sc))

    body.append("<h2>4 · 逐支系三案判定</h2>")
    body.append('<p>A 九支全否；B 与 C 都是 3 支，C 只多 1 格。</p>')
    body.append(table("逐支系 × A／B／C（by-branch-verdict.csv，9 行）",
                      ["branch_cn", "A_open", "B_open", "B_level", "B_parts", "C_open", "C_level", "C_parts",
                       "recommended"],
                      bv))

    body.append("<h2>5 · 必须先补的口子</h2>")
    body.append('<p>%d 处，P0 %d 处。缺"数值"的格子换口径也变不成区间。</p>' % (len(gp), p0))
    body.append(table("必补口子（mandatory-gaps.csv，%d 行）" % len(gp),
                      ["gap_id", "branch_cn", "part", "gap_kind", "priority", "minimal_action"],
                      gp))

    body.append("<h2>6 · 自证教训清单</h2>")
    body.append('<p>全文见 <code>self-cert-checklist.md</code>；这里只列 12 条的名字。</p>')
    body.append("<table><caption>开跑前 12 条</caption><thead><tr><th>#</th><th>手法</th><th>一句话自查</th></tr></thead><tbody>"
                "<tr><td>1</td><td>结论比材料满</td><td>结论强度 ≤ 最弱那条材料？</td></tr>"
                "<tr><td>2</td><td>循环论证</td><td>结论为假时，这条论据还成立吗？</td></tr>"
                "<tr><td>3</td><td>伪约束／伪几何</td><td>是器物不允许，还是这次没拍？</td></tr>"
                "<tr><td>4</td><td>精度虚报</td><td>写得出 u 值吗？写不出就不写 ±X。</td></tr>"
                "<tr><td>5</td><td>限定词挂错位</td><td>approx. 原文挂在哪个数上？</td></tr>"
                "<tr><td>6</td><td>合号当单件</td><td>页面写没写 consists of N parts？</td></tr>"
                "<tr><td>7</td><td>自我加冕</td><td>我是不是在说「第一次」？</td></tr>"
                "<tr><td>8</td><td>漏读帧当已读</td><td>一共几帧，我打开了几帧？</td></tr>"
                "<tr><td>9</td><td>同模板当互证</td><td>这几句是同一段话的复用吗？</td></tr>"
                "<tr><td>10</td><td>出处错挂</td><td>这个数真出自我写的那一页？</td></tr>"
                "<tr><td>11</td><td>把「可能」写成「是」</td><td>结论句里有「可能」吗？</td></tr>"
                "<tr><td>12</td><td>未判完就发结论</td><td>四栏全填了吗？</td></tr>"
                "</tbody></table>")

    body.append("<h2>7 · 待办</h2>")
    body.append("<ol>"
                "<li>拍板口径（推荐 B），并确认三条硬规矩：器物级不打折、部件级必标 composite、发布闸不放松。</li>"
                "<li>落规矩：新增开工判据（建议 19-ready-levels.md）与 qc 闸（建议 G1.9.yaml）；回改两处档案错误（只改记录）。</li>"
                "<li>先开 3 支：周城冠（器物级）、甸南盘盘帽（部件级）、鹤庆头帕与扇面包头（部件级）；整套级仍是 0。</li>"
                "<li>并行补 P0：素材类 6 处、复核类 2 处、文本类 1 处、授权类 1 处。</li>"
                "<li>每路开跑前对照 12 条打勾；每表落盘即提交。</li>"
                "</ol>")

    body.append('<h2>8 · 边界</h2>')
    body.append('<p>净新 0 幅；strict／publishable 一律 0；只用 evidence_grade（A/B/C/D）；不推送、不联系机构、不登录、不绕墙；不绘图。'
                '③ 的 2,105 条图注与 21 条合格文本行是两个分母，不可互换；② 的 3 处与 4 处之差是周城冠的「1 文本＋1 影像（不同件、不互证）」。</p>')

    doc = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width, initial-scale=1">'
           '<title>形制判据口径方案</title><style>'
           'body{margin:0;padding:24px 20px 64px;font:16px/1.7 -apple-system,"PingFang SC","Hiragino Sans GB",'
           '"Microsoft YaHei",sans-serif;color:#1a1a1a;background:#faf8f5;max-width:1180px;margin:0 auto}'
           'h1{font-size:26px;margin:0 0 8px}h2{font-size:19px;margin:34px 0 10px;padding-bottom:6px;'
           'border-bottom:1px solid #e0d8cc}p.lead{color:#666;margin:0 0 24px}'
           'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-size:13.5px;background:#fff;'
           'table-layout:auto}caption{caption-side:top;text-align:left;font-size:12.5px;color:#777;padding:4px 0 6px}'
           'th,td{border:1px solid #e3ddd3;padding:6px 8px;text-align:left;vertical-align:top;'
           'word-break:break-word;overflow-wrap:anywhere;min-width:52px}'
           '.tw{max-width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch}'
           'th{background:#f2eee7;font-weight:600}'
           'td.ok{color:#1d6b3f;font-weight:700}td.no{color:#8a3a2a}'
           'ol{padding-left:22px}li{margin:4px 0}code{background:#f1ede6;padding:0 4px;border-radius:3px}'
           '@media (max-width:520px){body{padding:16px 12px 48px;font-size:15px}'
           'h1{font-size:21px}h2{font-size:17px}table{font-size:12px}'
           'th,td{padding:5px 5px}'
           '.tw{overflow-x:visible}'
           'thead{display:none}'
           'table{display:block;background:transparent}'
           'tbody{display:block}'
           'tr{display:block;background:#fff;border:1px solid #e3ddd3;border-radius:6px;margin:0 0 10px;padding:2px 0}'
           'td{display:block;border:0;border-bottom:1px dashed #ece6dc;padding:6px 10px}'
           'td:last-child{border-bottom:0}'
           'td::before{content:attr(data-label);display:block;font-size:11px;color:#8a7f70;font-weight:600;margin-bottom:2px}'
           'td.ok,td.no{font-weight:700}}'
           '</style></head><body>' + "".join(body) + "</body></html>")

    os.makedirs(BUILD, exist_ok=True)
    for path in (os.path.join(BUILD, "report.html"), os.path.join(HERE, "report.html")):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(doc)
    print("OK report.html：%d 张表 / %d 字节" % (doc.count("<table"), len(doc.encode("utf-8"))))
    print("  表格期望：6（关键数 1、现状 1、方案 1、逐支 1、口子 1、清单 1）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
