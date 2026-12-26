# -*- coding: utf-8 -*-
"""由五张 CSV 生成 report/index.html（单页，无外部资源，可离线看）。"""
import csv, os, html
from collections import OrderedDict, Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "report", "index.html")


def rd(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


verbs = rd("verbs.csv")
chain = rd("chain.csv")
vs = rd("vs-craft-chain.csv")
bo = rd("bai-only.csv")
rj = rd("rejects.csv")
src = rd("sources.csv")

esc = lambda s: html.escape(str(s), quote=False)
grade_color = {"A": "#2f6b3a", "B": "#8a6a1f", "C": "#8c2f1f", "—": "#8a8278"}

ORDER = list(OrderedDict.fromkeys(v["工序相位"] for v in verbs))
by_phase = OrderedDict((p, [v for v in verbs if v["工序相位"] == p]) for p in ORDER)

tier = Counter(r["白语对应档位"] for r in vs)
n_ordered = sum(1 for c in chain if c["序位"].isdigit())
n_chain_known = len({c["chain_id"] for c in chain if c["序位"].isdigit()})
n_ex = sum(1 for v in verbs if v["例句（原文）"])
n_pages = len({v["出处定位"] for v in verbs})
n_gradeA = sum(1 for v in verbs if v["evidence_grade"] == "A")

PHASE_NOTE = OrderedDict([
    ("备料", "纺、搓、弹、絮、织——在裁之前"),
    ("量", "只有「拈量（掂重）」和「定做」；量衣动词缺失"),
    ("裁", "gaip 兼裁衣；hhaip 只用于裁纸"),
    ("剪", "剪断为动补式，与裁共用 gaip"),
    ("缝", "最大的一簇：缝、补、针法、合缝、锁眼、镶边"),
    ("刺绣", "总称三个词根并存；挑花独有专名"),
    ("制鞋", "全目录唯一有完整手工链的门类"),
    ("缠", "缠与系同词（konl）"),
    ("裹", "包与裹同词（baol／gox）"),
    ("扎", "扎与捆同一簇，扎染的「扎」用此"),
    ("系", "系、打结、穿围腰"),
    ("扣", "扣上、扣眼"),
    ("解", "解扣、解结、解辫"),
    ("脱", "脱衣、捋掉手镯"),
    ("穿", "yip 穿衣／zo* 穿鞋戴饰，分工明确"),
    ("洗", "洗、搓洗、漂洗、浣、擦洗、干洗、拆洗"),
    ("浸", "三个「浸」义词并存"),
    ("染", "只一个 seinx，不分冷热"),
    ("晾晒", "晾与晒分属两词"),
    ("捶", "只有「用拳捶」；捶衣无动词"),
    ("蒸", "只用于炊事"),
    ("翻", "无衣饰专用例"),
    ("叠", "折叠与叠被"),
    ("拆", "一般「拆」，拆线无专词"),
    ("试", "五个说法，全部指试做而非试穿"),
    ("錾", "对应银饰錾花"),
    ("熔", "泛用熔化"),
])


def kpi(n, label):
    return f'<div class="kpi"><b>{n}</b><span>{label}</span></div>'


def verb_table(rows):
    out = ['<table class="lex"><thead><tr><th style="width:52px">编号</th>'
           '<th style="width:118px">白语词形</th><th style="width:132px">汉语动词</th>'
           '<th>释义（原文照录）</th><th style="width:200px">出处定位</th>'
           '<th style="width:44px">等级</th></tr></thead><tbody>']
    for v in rows:
        g = v["evidence_grade"]
        out.append(
            f'<tr><td class="mono small">{esc(v["verb_id"])}</td>'
            f'<td class="mono"><b>{esc(v["白语词形"])}</b></td>'
            f'<td>{esc(v["汉语动词"])}</td>'
            f'<td>{esc(v["释义（原文）"])}</td>'
            f'<td class="small">{esc(v["出处定位"])}</td>'
            f'<td class="num" style="color:{grade_color.get(g, "#000")};font-weight:600">{esc(g)}</td></tr>')
    out.append("</tbody></table>")
    return "".join(out)


def chain_block():
    out = []
    for cid, rows in _group(chain, "chain_id").items():
        sec = rows[0]["段"]
        out.append(f'<h3>{cid}　{esc(sec)}</h3>')
        out.append('<table><thead><tr><th style="width:56px">序位</th><th style="width:150px">工序</th>'
                   '<th style="width:150px">白语词形</th><th style="width:96px">依据类型</th>'
                   '<th>依据原文／判据</th><th style="width:80px">verbs 编号</th></tr></thead><tbody>')
        for r in rows:
            o = r["序位"]
            cls = ' style="font-weight:700;color:#8c2f1f"' if o.isdigit() else ' class="small"'
            out.append(
                f'<tr><td{cls}>{esc(o)}</td><td>{esc(r["工序"])}</td>'
                f'<td class="mono">{esc(r["白语首选词形"])}</td>'
                f'<td class="small">{esc(r["依据类型"]) or "—"}</td>'
                f'<td class="small">{esc(r["依据原文"])}</td>'
                f'<td class="mono small">{esc(r["verbs_ref"])}</td></tr>')
        out.append("</tbody></table>")
    return "".join(out)


def _group(rows, key):
    d = OrderedDict()
    for r in rows:
        d.setdefault(r[key], []).append(r)
    return d


def tier_table():
    out = ['<table><thead><tr><th style="width:64px">编号</th><th style="width:150px">汉文工艺环节</th>'
           '<th style="width:74px">档位</th><th style="width:190px">白语词（动词／名词）</th>'
           '<th>判定说明</th></tr></thead><tbody>']
    col = {"动词": "#2f6b3a", "只有名词": "#8a6a1f", "无": "#8c2f1f"}
    for r in vs:
        t = r["白语对应档位"]
        out.append(
            f'<tr><td class="mono small">{esc(r["step_id"])}</td><td>{esc(r["汉文工艺环节"])}</td>'
            f'<td style="color:{col[t]};font-weight:600;font-size:12px">{esc(t)}</td>'
            f'<td class="mono small">{esc(r["白语词（动词／名词）"])}</td>'
            f'<td class="small">{esc(r["判定说明"])}</td></tr>')
    out.append("</tbody></table>")
    return "".join(out)


def simple_table(rows, cols, widths=None):
    w = widths or [""] * len(cols)
    out = ["<table><thead><tr>"]
    for c, ww in zip(cols, w):
        st = f' style="width:{ww}"' if ww else ""
        out.append(f"<th{st}>{esc(c)}</th>")
    out.append("</tr></thead><tbody>")
    for r in rows:
        out.append("<tr>" + "".join(f"<td>{esc(r[c])}</td>" for c in cols) + "</tr>")
    out.append("</tbody></table>")
    return "".join(out)


CSS = """
:root{--ink:#1c1a17;--mid:#5a544c;--line:#ddd6cc;--bg:#faf8f4;--acc:#8c2f1f}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.65 "Songti SC","Source Han Serif SC",Georgia,serif}
.wrap{max-width:1080px;margin:0 auto;padding:44px 34px 70px}
h1{font-size:30px;line-height:1.25;margin:0 0 6px;letter-spacing:.5px}
.sub{color:var(--mid);font-size:14px;margin-bottom:22px}
h2{font-size:20px;margin:36px 0 12px;padding-bottom:6px;border-bottom:2px solid var(--ink)}
h3{font-size:16px;margin:22px 0 8px}
h4{font-size:15px;margin:0 0 8px}
.kpis{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 6px}
.kpi{background:#fff;border:1px solid var(--line);border-radius:6px;padding:10px 14px;min-width:104px}
.kpi b{display:block;font-size:26px;line-height:1.2}
.kpi span{font-size:12px;color:var(--mid)}
table{width:100%;border-collapse:collapse;background:#fff;font-size:13px;margin:8px 0 4px}
th,td{border:1px solid var(--line);padding:8px 9px;text-align:left;vertical-align:top;
word-break:break-word;overflow-wrap:anywhere}
.lex td,.lex th{font-size:12px;padding:6px 7px}
th{background:#f2eee7;font-weight:600;font-size:12px;color:var(--mid)}
.mono{font-family:"SF Mono",Menlo,Consolas,monospace;font-size:12.5px;word-break:break-all}
.num{text-align:right;font-variant-numeric:tabular-nums}
.small{font-size:12px;color:var(--mid)}
.concl{font-size:14px;color:var(--ink);background:#fff;border-left:3px solid var(--acc);
padding:10px 14px;margin:12px 0}
.foot{margin-top:36px;font-size:12px;color:var(--mid);border-top:1px solid var(--line);padding-top:10px}
ul.tight{margin:8px 0;padding-left:22px}
ul.tight li{margin:4px 0}
@media(max-width:520px){
 .wrap{padding:18px 14px 40px} h1{font-size:23px} h2{font-size:17px}
 table{font-size:12px} th,td{padding:5px 6px}
 .lex td,.lex th{font-size:11px} .kpi{min-width:88px;padding:8px 10px}
 .wrap{padding-left:12px;padding-right:12px}
 th{width:auto!important} .lex{table-layout:fixed}
 .lex th:nth-child(1),.lex td:nth-child(1){width:42px}
 .lex th:nth-child(2),.lex td:nth-child(2){width:64px}
 .lex th:nth-child(3),.lex td:nth-child(3){width:56px}
 .lex th:nth-child(5),.lex td:nth-child(5){width:84px}
 .lex th:nth-child(6),.lex td:nth-child(6){width:24px}
 .lex th:nth-child(4),.lex td:nth-child(4){width:auto}
}
"""

H = []
H.append('<!doctype html><html lang="zh-CN"><meta charset="utf-8">')
H.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
H.append("<title>白语服饰动词与工序链 · r20 附卷</title>")
H.append(f"<style>{CSS}</style><div class=wrap>")
H.append("<h1>白语服饰动词底账与工序链</h1>")
H.append('<div class="sub">大理白族服饰图鉴 · r20 附卷 · 语料卷第二册 ｜ '
         f'{len(verbs)} 条动词，全部回查《白汉词典》原文 ｜ 2026-12-26</div>')

H.append('<div class="kpis">')
H.append(kpi(len(verbs), "动词条目"))
H.append(kpi(len(ORDER), "工序相位"))
H.append(kpi(f"{n_gradeA}/{len(verbs)}", "A 级／全部"))
H.append(kpi(len(chain), "链行"))
H.append(kpi(n_ordered, "可定序环节"))
H.append(kpi(f'{tier["动词"]}/34', "与 34 环节对上"))
H.append(kpi(len(bo), "仅白语可证"))
H.append(kpi("0", "strict／publishable"))
H.append("</div>")

H.append('<div class="concl"><b>一句话结论：</b>白语给服饰动作造的词，密在「缝」与「鞋」，'
         '疏在「量」与「熨」，而「扎染」四步（扎／浸／晒／拆）各有专词、却都不载先后——'
         '词能定名，不能定序。真正被词序固定的先后只有两段：<b>线结→折叠→缝→补</b>（C3）与'
         '<b>纳底→绱鞋</b>（C4）。</div>')

# ---------------- 1 做法
H.append("<h2>一、这一轮做了什么</h2>")
H.append("<p>上一册（r20 白语词表）留下一条硬发现：L002「zua* denp zix ga*」不是物件名，"
         "而是「包头一端缝合」这道工序——白语给包头命名的落点常在动作上。本册据此专做动词，"
         "从《白汉词典》逐条抄出与服饰有关的动词，按动作先后排链，再与既有 34 个工艺环节逐环节对照。</p>")
H.append("<ul class=tight>"
         "<li><b>取词口径</b>：只取词典的正式词条，词形、释义、例句由脚本从原文自动抄回，"
         "人工层只写「词条头＋定位串」，不做手打转写。</li>"
         "<li><b>定序口径</b>：只有例句里出现先后标记、复合词语序、或语义预设时才算「可定序」；"
         "其余一律写「序未知」，不按常识硬排。</li>"
         "<li><b>对照口径</b>：34 个工艺环节分三档标注——有对应动词／只有名词／完全没有。</li>"
         "</ul>")
H.append(f'<p class="small">校验：{len(verbs)} 条全部命中「词条头＋定位串＋例句串」三元组，'
         f'覆盖 {n_pages} 个不同页面定位；无一条例外。strict 与 publishable 计数恒为 0，本册只用 evidence_grade。</p>')

# ---------------- 2 动词总表
H.append("<h2>二、动词总表（按工序相位分组）</h2>")
H.append('<p class="small">释义与例句照录词典原文（含原有标点与「～」「*」记号）；'
         '「*」是词典修编时的省略调标记，不是本文所加。页码为印刷页，括号内为 PDF 页。</p>')
for p in ORDER:
    rows = by_phase[p]
    H.append(f"<h3>{esc(p)}　<span class=small>{len(rows)} 条 · {esc(PHASE_NOTE.get(p, ''))}</span></h3>")
    H.append(verb_table(rows))

# ---------------- 3 工序链
H.append("<h2>三、工序链（能定序的只有两段）</h2>")
H.append(f'<p>{len(chain)} 个链行里，只有 <b>{n_ordered}</b> 个能定出序位，分属 <b>{n_chain_known}</b> 段：'
         '缝制段四步、制鞋段两步。其余全部标「序未知」——这不是偷懒，是词典确实没给线索：'
         '扎染五步各有专词，但没有一条例句把它们放进同一句话。</p>')
H.append(chain_block())
H.append('<div class="concl">★ 唯一的「先」字来自线结：「Zeind zeind bux bux zil xinl dei* hex dei* zix」'
         '——缝缝补补之前先得打个线结。这是整部词典里唯一把两个服饰动作明文排出先后的句子。</div>')

# ---------------- 4 对照
H.append("<h2>四、与 34 个工艺环节逐环节对照</h2>")
H.append(f'<p>既有制作链来自工艺环节图解索引（T1 扎染 10／T2 织布麻毡 7／T3 刺绣 7／T4 布扎 3／T5 银饰 7，共 34 条）。'
         f'对照结果：<b>有对应动词 {tier["动词"]} 条</b>、<b>只有名词 {tier["只有名词"]} 条</b>、'
         f'<b>完全没有 {tier["无"]} 条</b>。</p>')
H.append(tier_table())
H.append('<p class="small">「只有名词」三条最能说明问题：白语有「靛蓝」「染缸」「碾子」这些物件名，'
         '却没有「发缸配料」「碾布」的动作名。物有名而事无名，正是上一册那条发现的镜像。</p>')

# ---------------- 5 扎染
H.append("<h2>五、扎染（板蓝根）一段：四步是否各有专词</h2>")
H.append("<table><thead><tr><th style='width:70px'>步骤</th><th style='width:180px'>白语词</th>"
         "<th style='width:80px'>有无专词</th><th>原文与判据</th></tr></thead><tbody>")
zt = [
    ("扎", "zal（扎，用绳子扎住）<br>ce*／ge*／ce* fvp／fvp ce*（捆扎）", "有",
     "「Yonp so* yenp zal kex」＝用绳子扎住；另有五个「捆扎」义词可替换"),
    ("浸", "jien*（浸）／zed（浸在水里）／tonl（浸泡）", "有（三个）",
     "「J- yin* xuixhet」浸入水中、「Yonp mot zed yin* xuix yap het」把它浸泡在水里；另 jien* tet＝泡透"),
    ("晒", "hot（晒）／sonl（晾）", "有（两个）",
     "「H-yil beip」晒衣服、「S-yil beip」晾衣服；晒与晾分工清楚"),
    ("拆", "cail（拆）／cail keil cel（拆开）", "有",
     "「Hot gainl cail cel mot」把房子拆了——「拆线」用同一 cail，无专词，但动词确实独立存在"),
]
for a, b, c, d in zt:
    H.append(f"<tr><td><b>{a}</b></td><td class=mono>{b}</td><td style='color:#2f6b3a;font-weight:600'>{c}</td>"
             f"<td class=small>{d}</td></tr>")
H.append("</tbody></table>")
H.append('<div class="concl"><b>结论（对第 5 问）：</b>四步<b>确实各有专词</b>，扎与浸甚至不止一个。'
         '<b>但由词仍定不出序</b>——五条例句彼此不相遇，没有任何一条把「扎—浸—染—晒—拆」排进同一句话，'
         '也没有「先扎后浸」这类标记。白语在词汇层面把四步区分得很清楚，在句法层面却没有把它们的次序说出来。'
         '换句话说：<b>词的丰富度支持「这是四道独立工序」，不支持「这是这个次序」</b>。'
         '工序次序仍要靠工艺志与实物（既有 34 环节表）来定，语言只能作旁证。</div>')
H.append('<p class="small">附带一条：扎染的「染」只有一个 seinx，词典只给「染黑」一例，'
         '不含「反复浸染多次」的意思；而「蒸煮」在词典里只有炊事的 zenl（蒸饭），没有染事用法。'
         '「碾布」则只有碾子、碾轴等名词。这三处是本段白语词证的空档。</p>')

# ---------------- 6 仅白语可证
H.append("<h2>六、仅白语可证（34 环节表里没有的环节）</h2>")
H.append(f'<p>{len(bo)} 条。每条的判据都是同一句：34 环节表里找不到对应项，而白语有正式词条。</p>')
H.append(simple_table(bo, ["id", "环节", "白语词", "词类", "verbs_ref／定位",
                           "为何算「仅白语可证」", "对形制或工艺判断的意义"],
                      ["44px", "150px", "150px", "90px", "110px", "", ""]))

# ---------------- 7 拒收
H.append("<h2>七、拒收</h2>")
H.append('<p class="small">两类：一是词典里确有词条但对象不是服饰的（R01—R11），二是本轮未采信的网络转写与未取到的书（R12—R13）。</p>')
H.append(simple_table(rj, ["reject_id", "条目", "来源", "原文", "拒收理由"],
                      ["60px", "190px", "120px", "", ""]))

# ---------------- 8 来源与限度
H.append("<h2>八、来源与限度</h2>")
H.append(simple_table(src, ["source_id", "名称", "类型", "evidence_grade", "说明"],
                      ["56px", "220px", "150px", "80px", ""]))
H.append('<div class="concl"><b>必须说清的三件事：</b>'
         '①《白语简志》只核到书目、未取得正文，0 条采自该书；'
         '②《白语方言研究》连可核的书目页都没找到，0 条；'
         '③另一份《白语南部方言大理土语调查报告》需登录才能读正文，按「不登录不绕墙」停止，0 条。'
         f'全部 {len(verbs)} 条动词都出自《白汉词典》一部书，方言点一律记剑川（中部方言代表点）——'
         '词典本身没有逐条标注方言点，这一点无法从本书补出。</div>')

H.append('<div class="foot">大理白族服饰图鉴 · r20 附卷 · 语料卷第二册 ｜ '
         '五表见同目录 verbs.csv／chain.csv／vs-craft-chain.csv／bai-only.csv／rejects.csv ｜ '
         '核验方法与失败项见 verification.md ｜ 本页为本地静态页，不联网、无外部资源。</div>')
H.append("</div></html>")

os.makedirs(os.path.join(HERE, "report"), exist_ok=True)
open(OUT, "w", encoding="utf-8").write("".join(H))
print("wrote", OUT, os.path.getsize(OUT), "bytes")
