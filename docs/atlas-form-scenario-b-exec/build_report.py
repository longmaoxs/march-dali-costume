#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把三张 CSV ＋ 结论写成单文件离线报告（无图片、无外链、无脚本）。

输出：
    build/atlas-form-scenario-b-exec/report.html
    docs/atlas-form-scenario-b-exec/report.html
"""
import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(ROOT, "build", "atlas-form-scenario-b-exec")


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


LABELS = {
    "cell_id": "格", "branch_cn": "支系", "part_cn": "部件", "variant": "形制",
    "c1": "①", "c2": "②", "c3": "③", "c1_basis": "① 依据", "c2_basis": "② 依据",
    "c1_prev": "① 原判", "c1_change": "① 变化", "c1_alt": "① alt",
    "level_alt": "级别（alt）", "open_alt": "开画（alt）",
    "reading": "读法", "open_n": "开画格", "lv_qiwu": "器物级", "lv_bujian": "部件级",
    "crown_figure": "周城冠能出的图",
    "c3_basis": "③ 依据", "c2_source": "② 源", "met": "过项", "band": "带项",
    "level": "级别", "open": "开画", "summary": "一句话",
    "source_class": "② 源", "evidence_rows": "证据行（帧／表）", "missing_item": "缺哪一项",
    "figure_type": "出什么图", "draw_allowed": "允许画", "draw_forbidden": "不许画",
    "blocked_at": "卡在第几项", "failed_items": "未过项", "stuck_on_evidence": "卡的是哪条证据",
    "fix_needed": "补什么能过", "fix_feasibility": "可行性", "note": "备注",
    "dn_id": "件号", "component": "部件", "quote_row": "原句行", "book_page": "书页",
    "source": "源", "measures_orig": "原文量目（一字未改）", "quant_kind": "量的是什么",
    "measure_method_note": "量法说明（上游原文）", "main_dim": "是不是主尺寸",
    "usable_in_drawing": "画的时候怎么用", "c2_group": "② 来源组",
}


def table(caption, fields, rs, cls=""):
    head = "".join("<th>%s</th>" % html.escape(LABELS.get(f, f)) for f in fields)
    body = []
    for r in rs:
        cells = []
        for f in fields:
            v = r.get(f, "")
            mark = ""
            if f in ("open", "level"):
                if v == "是" or v in ("器物级", "部件级", "整套级"):
                    mark = " class=ok"
                elif v == "否" or v == "不可画":
                    mark = " class=no"
            if f in ("c1", "c2", "c3"):
                if v == "pass":
                    mark = " class=ok"
                elif v == "band":
                    mark = " class=warn"
                else:
                    mark = " class=no"
            cells.append('<td%s data-label="%s">%s</td>' % (
                mark, html.escape(LABELS.get(f, f)),
                html.escape(v).replace("\n", "<br>")))
        body.append("<tr>%s</tr>" % "".join(cells))
    return ('<div class="tw"><table class="%s"><caption>%s</caption><thead><tr>%s</tr></thead>'
            "<tbody>%s</tbody></table></div>" % (cls, caption, head, "".join(body)))


def main():
    mx = rows("b-cell-matrix.csv")
    op = rows("b-open-list.csv")
    bl = rows("b-blocked.csv")
    two = rows("b-two-readings.csv")
    dn = rows("b-diannan-metrics.csv")

    n_open = len(op)
    n_block = len(bl)
    n_branch_open = len({r["branch_id"] for r in op})
    lv = {k: sum(1 for r in mx if r["level"] == k) for k in ("器物级", "部件级", "整套级")}
    single = sum(1 for r in op if r["source_class"].startswith("单源"))

    summary = [
        {"k": "试算格数", "v": "%d 格（9 支系×5 部件，头饰列按具名形制展开为 15 格）" % len(mx)},
        {"k": "能开画", "v": "%d 格 / %d 支（周城、甸南、鹤庆）" % (n_open, n_branch_open)},
        {"k": "器物级", "v": "0 格（① 补挂后由 1 格变 0 格：周城新娘冠 ① 由 pass 降 band）"},
        {"k": "部件级", "v": "4 格（周城新娘冠、甸南盘盘帽、鹤庆头帕、鹤庆扇面包头）"},
        {"k": "整套级", "v": "0 格（无一支的全部部件同时达部件级）"},
        {"k": "卡住", "v": "%d 格" % n_block},
        {"k": "开画格：单源 / 真双源", "v": "%d / %d" % (single, n_open - single)},
        {"k": "全网格「真双源」格", "v": "2 格（周城上衣 IC22、周城围腰 IC08）——两格都被 ①③ 卡死"},
        {"k": "① 通过 / 区间 / 空白", "v": "%d / %d / %d 格（上一轮 1 / 3 / 47）" % (
            sum(1 for r in mx if r["c1"] == "pass"), sum(1 for r in mx if r["c1"] == "band"),
            sum(1 for r in mx if r["c1"] == "blank"))},
        {"k": "① 变动的格", "v": "4 格：周城冠 pass→band；周城上衣／下装／鞋 blank→band（后三格因 ②③ 仍空而不开）"},
        {"k": "许可门挡住的印", "v": "%d / %d 格（可印范围全 0；3 格可画不可印，周城冠降为仅内部）" % (n_open, n_open)},
        {"k": "第三轮：甸南成套组", "v": "10 件 = 1 个来源组（WS-H03 谢嘉槐 1994，与陈萍 2014 逐字同）→ ② 一格未升；③ 依据增厚但不改级别；格数/级别全未变"},
        {"k": "B-3 下能否多开格", "v": "不能。甸南仍 1 格、全库仍 4 格；这批数只能把「允许画什么」从 1 句细成 7 组结构关系"},
    ]

    criteria = [
        {"k": "器物级可画", "v": "①同件成立＋②有数（单源可用但须标 single_source）＋③三项齐（部位／材质／颜色；穿法可缺但须记 unknown）"},
        {"k": "部件级可画", "v": "①②③中两项齐，且第三项有明确区间（不是空白）"},
        {"k": "整套级可画", "v": "该套全部部件都达部件级（任一件不达即整套不达）"},
        {"k": "④ 的位置", "v": "退出绘图前置，只作发布前置：internal-only 可画、不可印；印刷前逐图换授权或重绘自持版权图"},
    ]

    gate = [
        {"k": "周城·新娘冠（部件级）", "v": "仅内部（比「可画不可印」更严）；可印范围 0；① 所依 Z23-30／27／26 三帧授权与肖像许可均未核，无 license 字段"},
        {"k": "甸南·盘盘帽（部件级）", "v": "可画不可印；可印范围 0（E-P001/E-P002 internal-only，E-P003 带水印弃用）"},
        {"k": "鹤庆·头帕（部件级）", "v": "可画不可印；可印范围 0；仅内部（6 张全 internal-only）"},
        {"k": "鹤庆·扇面包头（部件级）", "v": "可画不可印；可印范围 0；仅内部（与头帕共用 3 张）"},
    ]

    body = []
    body.append("<h1>B 案执行算账：能开几格、卡在哪、印不印得</h1>")
    body.append('<p class="lead">2026-12-26 · 不替用户拍板，只把 B 案「算实」。'
                '净新 0 幅；strict／publishable 一律 0；只用 evidence_grade；不新采、不改 upstream、不判 ready、不启动绘图。</p>')

    body.append("<h2>0 · 四个数</h2>")
    body.append("<ol>"
                "<li><b>试算 51 格</b>：9 支系 × 5 部件；头饰列必须按具名形制展开（15 格），否则开画格会被压成 3 格。</li>"
                "<li><b>能开 4 格 / 3 支</b>：周城新娘冠、甸南盘盘帽、鹤庆头帕、鹤庆扇面包头——<b>四格全是部件级，器物级 0 格</b>，整套级 0。"
                "器物级由 1 格变 0 格，是 ① 补挂后周城冠由 pass 降 band 的直接结果。</li>"
                "<li><b>卡住 47 格</b>：其中 30 格三判据全空；只有 1 格是「两项齐但第三项是空白」（甸南围腰），1 格同型（周城头帕）。</li>"
                "<li><b>单源 4 / 真双源 0</b>：这是本轮最该被看见的一句——能开的 4 格，② 全是单源；"
                "全库唯二的「真双源」格（周城上衣、周城围腰）反而被 ①③ 卡死。</li>"
                "</ol>")

    body.append("<h2>1 · 关键数</h2>")
    body.append("<table><thead><tr><th>项</th><th>值</th></tr></thead><tbody>" +
                "".join("<tr><td>%s</td><td><b>%s</b></td></tr>" % (html.escape(r["k"]), html.escape(r["v"]))
                        for r in summary) + "</tbody></table>")

    body.append("<h2>2 · B 案三级定义（逐字抄自 scenario-compare.csv，一字未改）</h2>")
    body.append("<table><thead><tr><th>项</th><th>原文</th></tr></thead><tbody>" +
                "".join("<tr><td>%s</td><td>%s</td></tr>" % (html.escape(r["k"]), html.escape(r["v"]))
                        for r in criteria) + "</tbody></table>")
    body.append("<p>本轮另把「第三项有明确区间」落成可勾选的动作（<code>b-criteria.md</code> §2）："
                "① 的区间＝<b>正面类帧与侧面类帧同时存在、各有角度估计</b>（同件未证）；"
                "② 的区间＝只有约数／相对描述／尺制未注无折算；"
                "③ 的区间＝三项到两项、缺项有原文可补。此为本轮读法，不是新口径。</p>")

    body.append("<h2>3 · 51 格逐格试算</h2>")
    body.append('<p><b>①</b> 同件两面（pass／band／blank）；<b>②</b> 有数；<b>③</b> 三项齐。'
                'band＝有明确区间，blank＝空白。级别按 B 案：三过为器物级，两过且第三项有区间为部件级。'
                '<b>① 原判</b>＝上一轮的值，<b>① 变化</b>＝上游 <code>one-frame-checklist.csv</code> 给的变化标记；'
                '本轮 ① 逐格取该表的 <code>c1_after</code>，脚本每次重读并逐格断言。</p>')
    body.append(table("逐格试算（b-cell-matrix.csv，%d 行）" % len(mx),
                      ["branch_cn", "part_cn", "variant", "c1_prev", "c1", "c1_change",
                       "c2", "c3", "c2_source", "level", "open", "summary"],
                      mx))

    # ---- 两套读法
    def agg(key_open, key_level):
        o = [r for r in two if r[key_open] == "是"]
        return o
    strict = agg("open_strict", "level_strict")
    alt = agg("open_alt", "level_alt")
    readings = []
    for name, o, lvkey, fig in (
        ("主算：同件需缝线／破损／编号／同框尺", strict, "level_strict", "局部轮廓锚点图（三面只作锚点）"),
        ("alt：同一新人同一场婚礼即同件", alt, "level_alt", "四视图框架（仍缺斜侧一帧，G1.8 卡面不齐）")):
        readings.append({
            "reading": name,
            "open_n": "%d 格 / %d 支" % (len(o), len({r["branch_id"] for r in o})),
            "lv_qiwu": str(sum(1 for r in o if r[lvkey] == "器物级")),
            "lv_bujian": str(sum(1 for r in o if r[lvkey] == "部件级")),
            "crown_figure": fig})

    body.append("<h2>3b · 两套读法并列（① 补挂后的口径差）</h2>")
    body.append('<p>上游 <code>one-frame-checklist.csv</code> 另给了 <code>alt_reading</code>：'
                '「若认定同一新人同一场婚礼算同件可核」。两套都算出来并列，<b>不是二选一之后的结论</b>。'
                '逐格并列见 <code>b-two-readings.csv</code>（51 行），alt 版开画清单见 <code>b-alt-open-list.csv</code>。</p>')
    body.append(table("两套读法对比（%d 行）" % len(readings),
                      ["reading", "open_n", "lv_qiwu", "lv_bujian", "crown_figure"], readings))

    # ---- 3c 甸南成套组
    body.append("<h2>3c · 甸南成套组：一套 10 件 = 1 个来源组（第三轮）</h2>")
    body.append('<p>上游 <code>atlas-r20-film</code> 的 <code>dn-suit.csv</code> 把鹤庆甸南新娘装拆成 '
                '<b>10 个部件、同一篇（WS-H03《鹤庆文史资料》第3辑·谢嘉槐 1994，书页 174–175）、同一时点</b>，'
                '只到片区层。② 这一栏的关键正是：<b>这套只能算 1 个来源组，不是 10 条独立源</b>——'
                '而且它与本族祖本（陈萍 2014）帽段逐字同，也不是第二个源。'
                '所以 <b>② 一格都没升</b>；<b>③ 依据变厚</b>（两层结构／篾环衬／两道辫子宽窄、围腰成套结构句），'
                '但 ③ 本来就是 pass，级别不动；<b>① 只认帧</b>，净新 0 幅，更不会动。'
                '结论：<b>格数、级别一个都没变，4 格 / 3 支、器物级 0</b>；变的是「允许画什么」的颗粒度。</p>')
    body.append('<p>下面这张台账里 <code>原文量目</code> 一列是从上游 <code>dn-suit.csv</code> 的 '
                '<code>measures</code> 列<b>原样搬入、一字未改</b>；本报告只加"量的是什么／量法／是不是主尺寸／画的时候怎么用"四列判断。'
                '注意最后两列的用途差别：<b>是主尺寸≠可以用</b>——回忆值＋量法未注，一律只作结构关系。</p>')
    body.append(table("甸南成套组量目台账（b-diannan-metrics.csv，%d 行）" % len(dn),
                      ["dn_id", "component", "cell_id", "book_page", "measures_orig",
                       "quant_kind", "main_dim", "usable_in_drawing"],
                      dn))

    body.append("<h2>4 · 能开画的 4 格：画什么、不许画什么</h2>")
    body.append('<p>绘图暂停期先把它写清，恢复后直接照此画。<b>「不许画」这一栏和「允许画」一样重要。</b>'
                '注意：<b>四格全是部件级，四视图这一档已经没有了</b>。'
                '甸南盘盘帽这一格的「允许画」在第三轮被细化成 <b>7 组结构关系</b>'
                '（两层连体／檐径与口径的倍数关系／篾环夹层／两道辫子宽窄／葵花与金链位置／固定方式／花位辨方位），'
                '「不许画」加到 6 条——但<b>能画的格数没变，还是这 4 格</b>。</p>')
    body.append(table("开画清单（b-open-list.csv，%d 行）" % len(op),
                      ["branch_cn", "part_cn", "variant", "level", "source_class",
                       "figure_type", "draw_allowed", "draw_forbidden"],
                      op))

    body.append("<h2>5 · 卡住的 47 格：卡第几项、补什么</h2>")
    body.append('<p>「可行性」一栏区分<b>能补</b>（补文本／复算／出门实量／补拍）与<b>结构性缺口</b>；'
                '本轮 47 格全部落在「能补」，没有一格是「结构上补不到」——'
                '但同一批材料在 ② 的「需双源」读法下会整批变成补不到，见 §6。</p>')
    body.append(table("卡住清单（b-blocked.csv，%d 行）" % len(bl),
                      ["branch_cn", "part_cn", "variant", "blocked_at", "failed_items",
                       "stuck_on_evidence", "fix_needed", "fix_feasibility"],
                      bl))

    body.append("<h2>6 · 许可门（④ 从绘图前置降为发布前置）</h2>")
    body.append("<table><thead><tr><th>格</th><th>判定</th></tr></thead><tbody>" +
                "".join("<tr><td>%s</td><td>%s</td></tr>" % (html.escape(r["k"]), html.escape(r["v"]))
                        for r in gate) + "</tbody></table>")
    body.append("<p>V&amp;A 四件的条款逐条挂上：<b>非 CC</b>（自有条款）、<b>无再分发授权</b>、"
                "<b>非商业印刷限 A5／≤4000 册／单次单版／仅内文</b>、<b>封面与整页图版属商业条款</b>（须逐图书面授权）。"
                "本册图鉴是整页图版，幅面超 A5 → 超条款范围。"
                "89 帧登记照里 10 张 redistributable 全在州域通用层，没有一张是支系专属主体件，所以 4 格的「可印范围」都是 0。</p>")

    body.append("<h2>7 · 四件必须由用户拍板的事（我不裁）</h2>")
    body.append("<ol>"
                "<li><b>②「单源可标」与 V&amp;A 复核「单源不足以过 ②」正面冲突。</b>"
                "本轮 4 个开画格的 ② 全是单源。三种读法后果完全不同："
                "B-1 单源可画（4 格开）／B-2 需 ≥2 独立源（4 格全关，B 归零、等于 A）／"
                "B-3 单源可画但只出「量级图」、不出比例表。复核方原文："
                "「单源是否足以让 ② 过——这是口径选择，不是材料事实……这一条交用户拍板，复核方不给终裁。」"
                "<b>第三轮补一句</b>：甸南那 10 件成套没有改变这个格局——它是 1 个来源组，"
                "所以 B-2 读法下甸南盘盘帽同样会关门。但 B-3 下它能把「允许画什么」写细（7 组结构关系），"
                "<b>不改格数</b>。</li>"
                "<li><b>鹤庆两格是不是一格。</b>头帕与扇面包头共用同一组照片与同一个数值源（IC01）。"
                "按「一件一格」是 3 支 3 格，按「一种具名形制一格」是 3 支 4 格（上一轮与本轮按后者）。</li>"
                "<li><b>① 的同件标准：严格 vs alt。</b>严格读法下周城冠 ① 是 band，器物级 0 格；"
                "若认定「同一新人同一场婚礼」算同件可核，① 回到 pass，器物级回到 1 格、可出四视图框架（仍缺斜侧一帧）。"
                "两套的差别只在周城冠这一格，不改变「开 4 格」这个数。</li>"
                "<li><b>B-4：要不要为了 1 格器物级去补采。</b>主算下四格全是局部图，若一定要有器物级/四视图，"
                "只有两条路：接受 alt 读法（等于把①的「同件可核」降级，须明示同意），或补拍一帧 90±10 斜侧／一帧同框尺后重算。</li>"
                "</ol>")

    body.append("<h2>8 · 成本与三条不降</h2>")
    body.append("<p>4 格共 <b>16 张在册底图</b>（可用 14、弃用 1、低清辅助 1），另有 <b>Z23 三帧</b>（正／侧／背，"
                "在 lane 帧表、照片册无 yaml、无 license 字段）。"
                "返工点：周城冠 <b>7 处</b>（原 5 处）、甸南帽 4 处、鹤庆头帕 4 处、扇面包头 3 处。"
                "最硬的一条：<b>器物级归零后，四格全部走「局部有锚点图」这条通道，没有一张四视图卡面</b>；"
                "周城冠虽有三面，但冠细部 &lt;400 px、侧面被手遮基，只能作轮廓与层位锚点。"
                "要四视图只有两条路：alt 读法（仍缺斜侧一帧，卡面不齐）或补拍。</p>")
    body.append("<p><b>B 案不降低 400 px、不放宽量法、不合并同名。</b>"
                "400 px 门槛（min(w,h)≥400）不降：u=17.4% 已经是勉强过门槛的结果。"
                "量法不放宽：未注量法的数只能标 provisional，不进比例表。"
                "同名不合并：盘盘帽≠土锅帽（C06）、格格装是套名（C07）。</p>")

    body.append('<h2>9 · 边界</h2>')
    body.append('<p>净新 0 幅；strict／publishable 一律 0；只用 evidence_grade（A/B/C/D）；'
                '不新采、不改任何 upstream 表、不判 ready、不启动绘图；不推送、不联系机构、不登录、不绕墙。'
                '与并发落盘的 <code>docs/atlas-form-register-v1/</code> 只做交叉核对，不改它一个字。'
                '第三轮读的 <code>atlas-r20-film</code>（dn-suit／passages／recall-caveat）也只读，'
                '那个 worktree 一个字节未改。'
                'Ready 仍是 0——本轮新增的只是「可画」这个状态与「能画到什么颗粒度」，不是 ready。</p>')

    doc = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width, initial-scale=1">'
           '<title>B 案执行算账</title><style>'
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
           'td.ok{color:#1d6b3f;font-weight:700}td.no{color:#8a3a2a}td.warn{color:#8a5a12;font-weight:600}'
           'ol{padding-left:22px}li{margin:6px 0}code{background:#f1ede6;padding:0 4px;border-radius:3px}'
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
           'td.ok,td.no,td.warn{font-weight:700}}'
           '</style></head><body>' + "".join(body) + "</body></html>")

    os.makedirs(BUILD, exist_ok=True)
    for path in (os.path.join(BUILD, "report.html"), os.path.join(HERE, "report.html")):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(doc)
    print("OK report.html：%d 张表 / %d 字节" % (doc.count("<table"), len(doc.encode("utf-8"))))
    print("  表格期望：8（关键数、口径、矩阵、两套读法、甸南量目、开画、卡住、许可门）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
