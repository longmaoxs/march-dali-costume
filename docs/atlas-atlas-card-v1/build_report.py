#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 atlas-atlas-card-v1 的离线报告 report/index.html。

只读本目录下的 cards-index.csv / gaps-priority.csv；不联网、不嵌图、不引外部 CSS/JS。
"""
import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "report", "index.html")


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def esc(s):
    return html.escape(str(s), quote=True)


def table(head, body, cls=""):
    th = "".join("<th>%s</th>" % esc(h) for h in head)
    trs = []
    for r in body:
        tds = "".join(
            '<td class="%s" data-lab="%s">%s</td>'
            % (("k" if i == 0 else ""), esc(head[i]), esc(c))
            for i, c in enumerate(r)
        )
        trs.append("<tr>%s</tr>" % tds)
    return (
        '<div class="tw"><table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
        % (cls, th, "".join(trs))
    )


IDX = rows("cards-index.csv")
GAP = rows("gaps-priority.csv")

CARDS = [
    ("dali-zhoucheng", "周城", ["①证据强度", "②形制可定 5 项", "③形制不可定 8 项", "④固定句全套", "⑤红线 10 条", "⑥仅内部"]),
    ("dali-xizhou", "喜洲", ["①0 行/两说", "②无可定", "③五格零证据", "④无开画格", "⑤红线 5 条", "⑥无开画格"]),
    ("heqing-diannan", "甸南", ["①53 行/单源", "②围腰/上衣/帽/裤/鞋", "③8 项", "④固定句全套＋7 组", "⑤红线 11 条", "⑥可画不可印"]),
    ("heqing-dianbei", "甸北", ["①55 行/两说", "②14 项", "③8 项", "④固定句全套＋同源两格", "⑤红线 8 条", "⑥可画不可印"]),
    ("heqing-liuhe", "六合", ["①0 行", "②无可定", "③五格未查", "④无开画格", "⑤红线 6 条", "⑥无开画格"]),
    ("jianchuan-jinhua", "金华", ["①19 行/B", "②7 项", "③7 项", "④仅枚举形", "⑤红线 7 条", "⑥无开画格"]),
    ("eryuan-fengyu", "凤羽", ["①22 行/A", "②8 项", "③6 项", "④仅枚举形", "⑤红线 8 条", "⑥无开画格"]),
    ("yunlong", "云龙", ["①39 行/A", "②14 项", "③5 项", "④仅枚举形", "⑤红线 8 条", "⑥无开画格"]),
    ("eryuan-xishan-qiaohou", "西山", ["①8 行/A", "②7 项", "③5 项", "④仅枚举形", "⑤红线 7 条", "⑥无开画格"]),
    ("eryuan-dengchuan", "邓川", ["①7 行/B", "②7 项", "③6 项", "④仅枚举形", "⑤红线 6 条", "⑥无开画格"]),
    ("lanping", "兰坪", ["①2 行/B", "②无可定", "③5 项", "④无开画格", "⑤红线 5 条", "⑥无开画格"]),
]

CELLS = [
    ("b-zhoucheng-head-crown", "周城·新娘冠", "①band／②影像估算／③齐", "部件级", "仅内部"),
    ("b-diannan-head-cap", "甸南·盘盘帽", "①band／②单源回忆值／③齐", "部件级", "可画不可印"),
    ("b-heqing-head-scarf", "鹤庆·头帕", "①band／②单源／③头饰格成立", "部件级（同源两格）", "可画不可印"),
    ("b-heqing-head-fan", "鹤庆·扇面包头", "①band／②单源／③齐", "部件级（同源两格）", "可画不可印"),
]

DUAL = [
    ("X1", "周城 ①", "b-cell-matrix 判 band（正/侧/背齐、同件只到同场婚礼）", "maturity-v3 记 c1「是」（R20 冠补格）"),
    ("X2", "周城 真双源", "b-cell-matrix 记 2 格「真双源」（IC08 围腰、IC22 上衣）", "maturity-v3 记「1 文本＋1 影像（不同件，不互证）」"),
    ("X3", "喜洲 ②", "b-xizhou-top 判 ② pass（IC09/IC21：衣长 111／袖长 31／后襟 92）", "maturity-v3 记 c2「否」、c2_source_count 0"),
    ("X4", "甸南 ①", "b-cell-matrix 判 band", "maturity-v3 记「同件正面 25–40°，不成立」"),
    ("X5", "甸南 真双源", "J-007 行内自注「同值双源独立（期刊／政府门户），全库上衣唯一双源对上的数」", "支系级记单源：一套 10 件＝1 组（WS-H03），四份文本同一祖本不另计"),
    ("X6", "甸北 真双源", "EW09 行内自注「与原句 EW08 独立同值（1 尺 2 寸），两源一致」", "b-cell-matrix：IC01 两文同一象征公式，只计 1 份"),
    ("X7", "甸北 围腰轮廓", "文献「扇形」", "实拍「整幅矩形」（C-03 三态未定：不同实物／同物两述／同支变体）"),
    ("X8", "凤羽 鞋 FE75", "行 branch = eryuan-fengyu（本卡按行归属登记，并写自带 note）", "同一行 note 自注「支系未注，不能记到凤羽」；C-06 与 determinable §5 又记作凤羽可定（SH-1）；footwear 摘要词「弱（只到绣色）」"),
]

CALIB = [
    ("K1", "周城 索引帧 vs 五册行", "索引 77 帧（A24/B38/C15）", "五册 28 行"),
    ("K2", "喜洲 索引帧 vs 形制端", "索引 32 帧（A31/C1，多为喜洲镇城北村）", "形制端 0 条独立合格、五册 0 行"),
    ("K3", "甸北 索引帧", "branch_id=heqing-dianbei 仅 2 帧", "branch_id=heqing 通层 82 帧；五册 55 行"),
    ("K4", "云龙 索引帧 vs 五册行", "索引 yunlong* 69 帧（A7/C62）", "五册 39 行；且五册拆三个 sub-scope、无单一 yunlong 行"),
    ("K5", "邓川 索引帧 vs 五册行", "索引 32 帧（A6/B17/C9）", "五册 7 行"),
    ("K6", "兰坪 索引帧 vs 五册行", "索引 lanping* 86 帧（A6/B9/C71）", "五册 2 行、其中 1 行不可引、1 行为州外对照"),
    ("K7", "喜洲 上衣著录字段", "b-xizhou-top：衣长 111／袖长 31／后襟 92", "determinable §4：前襟 50／后襟 92／单袖 31／衣长 111（前襟 50 只在后者）"),
]

RULES = [
    ("strict＝0、publishable＝0", "全部卡片与全部表格都不写「通过」；可印范围一律 0。"),
    ("不判 ready", "status_v3 只照抄上游（not-ready／partial），本目录不新增任何 ready 判定。"),
    ("不绘图、不出比例表、不出图注成品", "④ 栏只引用 caption-fixed.md 的固定句，不新写图注、不写比例。"),
    ("不推断族属／性别／村籍／年代", "只认原文；无依据写「未注」。"),
    ("一套 10 件≠10 条证据", "甸南围腰三数按一套 10 件＝1 来源组计，件数不入条数。"),
    ("同源两格≠两源", "甸北头帕／扇面两格各写同一句同源说明，不得当互证。"),
    ("两处不一致照抄标两说", "见上「两说登记」与「口径差登记」两表；不取中、不取严、不取宽。"),
    ("零证据要分「未查／确认无」", "甸南头帕＝确认无（有硬否定）；六合、喜洲、兰坪＝未查。"),
]


def main():
    idx_body = [
        [r["branch_id"], r["branch_cn"], r["status_c3"], r["status_c2"], r["status_c1"], r["open_cells"], r["license_tier"]]
        for r in IDX
    ]
    cnt_body = [
        [r["branch_id"], r["records_5vol"], r["records_index"], r["source_groups"], r["max_grade_5vol"], r["has_measure"], r["has_true_dual_source"]]
        for r in IDX
    ]
    gap_body = [[r["priority_rank"], r["branch_cn"], r["blocking_item"], r["cheapest_fix"], r["open_cells_gained"]] for r in GAP]
    card_body = [[cid, cn, "／".join(cols)] for cid, cn, cols in CARDS]

    parts = []
    parts.append(
        "<header><h1>图鉴卡片骨架 v1 · R21-W3</h1>"
        "<p class='sub'>11 张支系卡片（9 主支系＋2 扩支）｜六栏但只有文字｜不绘图、不出比例表、不出图注成品</p>"
        "<div class='kpis'>"
        "<div class='kpi'><b>11</b><span>卡片</span></div>"
        "<div class='kpi'><b>4</b><span>可画格（全部部件级）</span></div>"
        "<div class='kpi'><b>0</b><span>器物级格</span></div>"
        "<div class='kpi'><b>0</b><span>可印（publishable）</span></div>"
        "<div class='kpi'><b>8</b><span>两说登记</span></div>"
        "</div></header>"
    )

    parts.append("<section><h2>1 三判据状态（①②③）与许可档位</h2>"
                 "<p class='note'>① 同件两面／② 可用量目／③ 同代原文。11 支里只有 3 支留下可画格（周城 1、甸南 1、甸北 2），合计 4 格，全部停在「部件级」；4 格里没有一格到「可印范围」。</p>"
                 + table(["支系", "支系名", "③", "②", "①", "可画格数", "许可"], idx_body) + "</section>")

    parts.append("<section><h2>2 证据计数（两个来源层并列，不裁）</h2>"
                 "<p class='note'>records 数（五册）＝证据行；records 数（索引 v6）＝图像帧。两者不是同一计量层，差额见第 5 节。</p>"
                 + table(["支系", "五册行数", "索引帧数", "来源组", "最高档", "量目", "真双源"], cnt_body) + "</section>")

    parts.append("<section><h2>3 四个可画格</h2>"
                 "<p class='note'>四格全部部件级；鹤庆两格是同源两格（同一数值源、同一组照片），分列只因 ③ 文本与形态不同。</p>"
                 + table(["格 id", "格名", "三判据", "级别", "许可"], [[a, b, c, d, e] for a, b, c, d, e in CELLS]) + "</section>")

    parts.append("<section><h2>4 缺口优先级（最省的一条补法）</h2>"
                 "<p class='note'>排序规则：先排一次动作能解两格的，再排能绑定量目与照片的，最后才排「补第一条」。</p>"
                 + table(["#", "支系", "卡在哪", "最省的补法", "解开的格"], gap_body) + "</section>")

    parts.append("<section><h2>5 两说登记（照抄不裁）</h2>"
                 + table(["编号", "位置", "此处记", "彼处记"], [[a, b, c, d] for a, b, c, d in DUAL]) + "</section>")

    parts.append("<section><h2>6 口径差登记（不是矛盾，是两层计数）</h2>"
                 + table(["编号", "位置", "一端", "另一端"], [[a, b, c, d] for a, b, c, d in CALIB]) + "</section>")

    parts.append("<section><h2>7 每卡六栏一览</h2>"
                 + table(["支系 id", "支系", "六栏内容"], card_body) + "</section>")

    parts.append("<section><h2>8 纪律清单（全库同一条）</h2>"
                 + table(["纪律", "本目录怎么执行"], [[a, b] for a, b in RULES]) + "</section>")

    parts.append("<footer><p>本报告离线、单文件、无外链、无图片、无脚本。数据源为本目录 cards-index.csv 与 gaps-priority.csv，"
                 "上层出处为 atlas-index-v6-coverage／atlas-form-register-v1／atlas-form-scenario-b-exec／atlas-branch-dossiers-v3／五册部件专档。</p></footer>")

    doc = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>图鉴卡片骨架 v1 · R21-W3</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:#f6f5f2;color:#1d1d1b;
 font-family:-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
 font-size:15px;line-height:1.6;-webkit-text-size-adjust:100%}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 48px}
header{border-bottom:2px solid #1d1d1b;padding-bottom:14px;margin-bottom:6px}
h1{font-size:22px;margin:0 0 6px;letter-spacing:.02em}
.sub{margin:0;color:#5b5b57;font-size:13px}
.kpis{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
.kpi{flex:1 1 120px;min-width:0;background:#fff;border:1px solid #ddd9d0;border-radius:4px;padding:10px 12px}
.kpi b{display:block;font-size:20px;line-height:1.2}
.kpi span{display:block;font-size:12px;color:#5b5b57}
section{margin-top:26px}
h2{font-size:16px;margin:0 0 6px;padding-left:8px;border-left:4px solid #8a1f1f}
.note{font-size:12.5px;color:#5b5b57;margin:0 0 10px}
.tw{width:100%;overflow-x:hidden}
table{width:100%;border-collapse:collapse;table-layout:fixed;background:#fff;
 border:1px solid #ddd9d0;font-size:12.5px}
th,td{border-bottom:1px solid #eee9df;padding:7px 8px;text-align:left;vertical-align:top;
 overflow-wrap:anywhere;word-break:break-word;hyphens:auto}
th{background:#efece5;font-weight:600;font-size:12px;color:#333}
td.k{font-weight:600}
@media (max-width:760px){
 .wrap{padding:18px 12px 36px}
 h1{font-size:18px}
 table{font-size:12px;border:0;background:transparent}
 thead{display:none}
 tbody tr{display:block;background:#fff;border:1px solid #ddd9d0;border-radius:4px;
  margin-bottom:10px;padding:4px 2px}
 tbody td{display:block;border-bottom:1px dotted #eee9df;padding:4px 10px;white-space:normal}
 tbody td.k{padding-top:7px;border-bottom:0}
 tbody td:not(.k)::before{content:attr(data-lab) " · ";color:#8a8a84;font-size:11px}
}
</style></head><body><div class="wrap">
__BODY__
</div></body></html>
""".replace("__BODY__", "\n".join(parts))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    print("wrote", os.path.relpath(OUT, HERE))
    print("tables: 8（总表 %d 行／计数 %d／四格 %d／缺口 %d／两说 %d／口径差 %d／纪律 %d）" % (
        len(idx_body), len(cnt_body), len(CELLS), len(gap_body), len(DUAL), len(CALIB), len(RULES)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
