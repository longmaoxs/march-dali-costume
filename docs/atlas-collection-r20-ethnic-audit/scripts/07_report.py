#!/usr/bin/env python3
"""Stage 7: render report.html from the CSVs (single self-contained page)."""
import csv
import html
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rows(name):
    with open(os.path.join(ROOT, name)) as fh:
        return list(csv.DictReader(fh))


def esc(s):
    return html.escape(str(s or ""))


def main():
    A = rows("ethnic-audit.csv")
    Q = rows("questionable.csv")
    I = rows("lesing-itinerary.csv")
    vc = Counter(r["verdict"] for r in A)
    gc = Counter(r["evidence_grade"] for r in A)
    netnew = sum(1 for r in A if r["net_new"] == "yes")
    withimg = sum(1 for r in A if r["image_file"])

    def verdict_class(v):
        return {"可判白族": "v-bai", "可判非白族": "v-not", "两属皆像": "v-both",
                "无法判": "v-none"}.get(v, "")

    out = []
    out.append("""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 族属校正 · SMVK 1935.50.3714–3847</title>
<style>
:root{--ink:#1b1b1f;--muted:#5f6470;--line:#dcdfe6;--bg:#fbfaf7;--card:#fff;
--bai:#0a6b60;--not:#8a3b2e;--both:#8a6d1f;--none:#4a4f5c}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font:16px/1.7 "Songti SC","Noto Serif SC",Georgia,serif}
.wrap{max-width:1180px;margin:0 auto;padding:40px 24px 80px}
h1{font-size:30px;line-height:1.35;margin:0 0 8px;letter-spacing:.2px}
.sub{color:var(--muted);font-size:14px;margin-bottom:28px}
h2{font-size:20px;margin:44px 0 12px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:16px;margin:24px 0 8px}
p,li{font-size:15px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:20px 0 8px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.kpi b{display:block;font-size:26px;line-height:1.2}
.kpi span{color:var(--muted);font-size:13px}
.warn{background:#fff8e8;border:1px solid #e8d8a8;border-radius:10px;padding:14px 18px;margin:18px 0}
table{width:100%;border-collapse:collapse;background:var(--card);font-size:13px;
border:1px solid var(--line);margin:10px 0 4px}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left}
th{background:#f2efe9;font-weight:600;position:sticky;top:0}
tr:last-child td{border-bottom:none}
td.no{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;white-space:nowrap}
.tag{display:inline-block;padding:1px 8px;border-radius:20px;font-size:12px;
border:1px solid currentColor;white-space:nowrap}
.v-bai{color:var(--bai)}.v-not{color:var(--not)}.v-both{color:var(--both)}.v-none{color:var(--none)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:16px;margin:14px 0}
figure{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px}
figure img{width:100%;height:220px;object-fit:contain;background:#f6f5f1;border-radius:6px}
figcaption{font-size:12px;color:var(--muted);margin-top:8px;line-height:1.5}
.scroll{overflow-x:auto;border-radius:10px}
code{background:#f2efe9;padding:1px 5px;border-radius:4px;font-size:12.5px}
.method{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px 22px}
.footnote{color:var(--muted);font-size:13px;margin-top:10px}
@media(max-width:720px){.wrap{padding:24px 14px 56px}h1{font-size:23px}}
</style></head><body><div class="wrap">""")

    out.append("<h1>族属校正：斯德哥尔摩国立民族学博物馆 Lessing 1933 年云南／印度支那批次</h1>")
    out.append('<p class="sub">藏品号段 1935.50.3714–3847（Hedin-Bendix 藏品）｜本轮只做族属校正，不做归属扩张｜'
               'strict 与 publishable 一律 0，只用 evidence_grade</p>')

    out.append('<div class="kpis">')
    for big, small in [(len(A), "审了（贴身服饰件）"), ("134", "段内全部记录"),
                       (vc.get("可判白族", 0), "可判白族"), (vc.get("可判非白族", 0), "可判非白族"),
                       (vc.get("两属皆像", 0), "两属皆像"), (vc.get("无法判", 0), "无法判"),
                       (len(Q), "馆标存疑"), (netnew, "净新影像")]:
        out.append(f'<div class="kpi"><b>{big}</b><span>{small}</span></div>')
    out.append("</div>")

    out.append("""<div class="warn"><b>结论先说：这批不是“彝族服饰”，也不是大理白族的东西。</b>
采集人自己写在目录卡上的族名是 <code>Hsi-o Lo-lo</code>、<code>Tai la</code>、<code>Tai Kaw</code>、<code>Muong</code> 与
<code>annamitisk</code>，地名是 <code>Da-ming-an (Damian)</code> 与 <code>Yuan-djiang</code>——后两者都指向今天的
<b>玉溪市元江县</b>（大明庵村、元江坝），不是大理与楚雄交界。70 件里没有一件能判为白族，也没有一件的题注出现
白族旧称（民家／Min-chia／Bai）。</div>""")

    out.append("<h2>一、怎么判：三条判据与四个结论</h2>")
    out.append("""<div class="method">
<p><b>判据（只用三条，可核的）：</b></p>
<ol>
<li><b>①题注原文有无族名或村名。</b>以采集人自写的目录卡（katalogkort）与馆方原始著录为准，逐条抄录原文。</li>
<li><b>②采集地与已知白族聚居区的空间关系。</b>只作参考，不作为判据。</li>
<li><b>③形制与大理白族同期器物的部件级相似处。</b>看领型、镶边、银饰、绣法，逐项写“像”与“不像”，不用族属倒推形制。</li>
</ol>
<p><b>结论只有四种：</b>可判白族／可判非白族／两属皆像（并列保留）／无法判。每件都写“靠哪一条判”。
<b>没有一条过硬证据的一律进“无法判”，不许因“看着像”就归白族。</b></p>
<p><b>evidence_grade：</b>A＝有原文族名或村名、且影像 ≥400px；B＝两者只有其一（有原文无影像，或有影像无原文）；C＝两者皆无。</p>
<p><b>方法声明：</b>本表<b>不改变任何既有归属</b>，只提供校正候选。最终归属需村籍或原文族名，
否则仍记“未注”。</p>
</div>""")

    out.append("<h2>二、这批东西到底是什么</h2>")
    import collections
    cl = collections.Counter((r["ethnic_card_original_sv"], r["place_card_original"]) for r in A)
    def n(k):
        return cl.get(k, 0)
    lo = n(("Hsi-o Lo-lo", "未注"))
    dam = n(("未注", "Da-ming-an (Damian)"))
    taila = n(("Tai la", "Yüan-djiang"))
    taikaw = n(("Tai Kaw", "未注"))
    indo = sum(v for k, v in cl.items() if k[1] == "Indochina")
    unlab = n(("未注", "未注"))
    out.append("""<p>段内 134 件并非同族同地：采集人按来源分成几簇，卡上各自有族名或村名，现代网页记录把大部分族名丢掉了，
只剩“Yunnan／Indokina”与空白的族属字段——这就是“大量未注”的来由。逐簇如下（括号内为藏品号末四位，件数为本轮 70 件中的分布）：</p>
<table><thead><tr><th>簇</th><th>卡上原文</th><th>件数</th><th>卡上还写了什么</th></tr></thead><tbody>""")
    out.append(f'<tr><td>Hsi-o Lo-lo</td><td><code>Hsi-o Lo-lo</code></td><td>{lo}</td>'
               '<td>3714–3726 及 3843–3846（银饰）；童鞋、腰带、围腰、少女帽、立领、裤、上衣、镯、胸饰；3718 卡上自注“此类亦为汉人所戴”</td></tr>')
    out.append(f'<tr><td>元江大明庵</td><td><code>Da-ming-an (Damian)</code></td><td>{dam}</td>'
               '<td>3729–3736，一套女装：鞋、腰带、耳坠、外套、坎肩、额带、裤、裙（同簇 3738 猪颌骨不在服饰范围内）</td></tr>')
    out.append(f'<tr><td>元江傣</td><td><code>Tai la. Yuan-djiang</code></td><td>{taila}</td>'
               '<td>3739、3740、3742–3750、3763、3764、3771，挎包、裙、头帕、腰带、男上衣、裤</td></tr>')
    out.append(f'<tr><td>傣（Tai Kaw）</td><td><code>Tai Kaw</code></td><td>{taikaw}</td>'
               '<td>3751–3762，坎肩、短上衣、围腰、护耳、发网、裙、头帕、耳坠、绑腿</td></tr>')
    out.append(f'<tr><td>印度支那·芒／安南</td><td><code>Indochina</code>、<code>Muong</code>、<code>annamitisk</code></td><td>{indo}</td>'
               '<td>3795–3804、3829–3842，染齿漆盒、芒族裙带、安南农妇整套 14 件（含 áo dài、yếm 胸兜、木屐）</td></tr>')
    out.append(f'<tr><td>无标注</td><td>—</td><td>{unlab}</td>'
               '<td>3726（3725 的内衣）、3847（镯，卡上明写“无更详细来源”）</td></tr>')
    out.append("</tbody></table>")
    out.append('<p class="footnote">合计 70 件贴身服饰（另 2 件染齿漆盒属体饰，已单独注明）；'
               '段内其余 64 件为工具、乐器、武器、织物样本、竹木器，不在族属校正范围内。</p>')

    out.append("<h2>三、逐件校正</h2>")
    out.append('<p>共 70 行，字段：馆方族属原文（含瑞典语原词）｜采集地与年代原文｜形制判断（部件与工艺）｜三条判据｜结论与依据。</p>')
    out.append('<div class="scroll"><table><thead><tr><th>号</th><th>藏品号</th><th>名称</th>'
               '<th>馆方族属原文</th><th>卡上原文（族名／村名）</th><th>采集地与年代</th>'
               '<th>形制判断</th><th>①题注</th><th>③形制比白族</th><th>结论</th><th>依据</th><th>级</th></tr></thead><tbody>')
    for r in A:
        out.append(
            f'<tr><td class="no">{esc(r["audit_id"])}</td>'
            f'<td class="no">{esc(r["collection_no"])}</td>'
            f'<td>{esc(r["object_name_zh"])}<br><span class="footnote">{esc(r["object_term_sv"])}</span></td>'
            f'<td>{esc(r["ethnic_museum_sv"])}</td>'
            f'<td>{esc(r["ethnic_card_original_sv"])}<br><span class="footnote">{esc(r["place_card_original"])}</span></td>'
            f'<td>{esc(r["place_museum_sv"])}<br><span class="footnote">{esc(r["place_year_original"])}</span></td>'
            f'<td>{esc(r["form_note"])}</td>'
            f'<td>{esc(r["c1_caption"])}</td>'
            f'<td>{esc(r["c3_form_vs_bai"])}</td>'
            f'<td><span class="tag {verdict_class(r["verdict"])}">{esc(r["verdict"])}</span></td>'
            f'<td class="no">{esc(r["verdict_basis"])}</td><td class="no">{esc(r["evidence_grade"])}</td></tr>')
    out.append("</tbody></table></div>")

    out.append("<h2>四、馆标存疑清单</h2>")
    out.append("""<p>定义：馆方（或其旧卡）标为彝族／其他族，但形制部件强烈指向白族的件。共 5 件，
其中 3 件严格符合“馆标彝族（Lo-lo）”的口径；另 2 件分属傣标与村名标注，一并列出以便追踪。</p>""")
    out.append('<div class="scroll"><table><thead><tr><th>号</th><th>藏品号</th><th>名称</th><th>馆方／卡上标的</th>'
               '<th>形制指向白族之处</th><th>反证</th><th>结论</th></tr></thead><tbody>')
    for r in Q:
        out.append(f'<tr><td class="no">{esc(r["audit_id"])}</td><td class="no">{esc(r["collection_no"])}</td>'
                   f'<td>{esc(r["object_name_zh"])}</td><td>{esc(r["museum_label"])}</td>'
                   f'<td>{esc(r["form_points_to_bai"])}</td><td>{esc(r["counter_evidence"])}</td>'
                   f'<td><span class="tag {verdict_class(r["verdict"])}">{esc(r["verdict"])}</span></td></tr>')
    out.append("</tbody></table></div>")
    out.append("<p>这 5 件的共同点：<b>部件级相似成立，但部件在滇中是多族共用的</b>——围腰的挂钩、立领的领扣、额带的银泡，"
               "白族用，彝族也用，汉人也用（3718 卡上就写了“此类亦为汉人所戴”）。所以只能并列保留，不能改判。</p>")

    out.append("<h2>五、影像与净新</h2>")
    out.append(f'<p>70 件中 {withimg} 件有 ≥400px 的馆方影像（门槛未放宽），净新 {netnew} 幅（按 sha256 与仓库内既有影像去重）。'
               '影像授权均为馆方 CC BY-NC-ND，仅作本项目证据留存，不再分发。</p>')
    out.append('<div class="grid">')
    for r in A:
        if r["image_file"] and r["verdict"] in ("两属皆像", "无法判"):
            out.append(f'<figure><img src="images/{esc(r["image_file"])}" alt="{esc(r["collection_no"])}">'
                       f'<figcaption><b>{esc(r["collection_no"])}</b> {esc(r["object_name_zh"])}<br>'
                       f'{esc(r["verdict"])}｜{esc(r["evidence_grade"])} 级<br>{esc(r["form_note"])[:90]}</figcaption></figure>')
    out.append("</div>")

    out.append("<h2>六、能追到的采集点（行程表）</h2>")
    out.append("""<p>采集人日记与逐日行程<b>不在公开可读范围内</b>：馆方明言“考察团成员各时点所在位置记在馆内档案 Hedinpärmen”，
需到馆或函询。下表只列能从公开著录核到的采集点，以及地点对应的现代行政区，不重建路线。</p>""")
    out.append('<div class="scroll"><table><thead><tr><th>#</th><th>时期</th><th>原文地名</th><th>今地</th>'
               '<th>依据</th><th>原文引文</th><th>可信度</th></tr></thead><tbody>')
    for r in I:
        out.append(f'<tr><td class="no">{esc(r["seq"])}</td><td class="no">{esc(r["period"])}</td>'
                   f'<td>{esc(r["place_original"])}</td><td>{esc(r["place_zh"])}</td>'
                   f'<td>{esc(r["evidence"])}</td><td>{esc(r["source_quote"])}</td>'
                   f'<td class="no">{esc(r["confidence"])}</td></tr>')
    out.append("</tbody></table></div>")
    out.append('<p class="footnote">第 3 行是本轮最有价值的一条：<code>Da-ming-an (Damian)</code> 对应元江县城南 3 km 的大明庵村'
               '（澧江街道那整社区），旧称“大明安”；同批的 <code>Yuan-djiang</code> 就是元江坝。两地相距不足 10 km，'
               '整批云南材料因此在元江一县之内落位，与大理相距约 200 km。</p>')

    out.append("<h2>七、记录质量问题（顺带发现）</h2>")
    out.append("""<ul>
<li><b>族属字段被丢过一次。</b>现代网页记录里 70 件有 64 件族属为空（其余 6 件是 Lolo 4、tai-kaw 1、误填“man”1），而采集人卡上写明了族名或村名。本轮以卡为准，逐条抄录。</li>
<li><b>3735 号的地名与族属双错。</b>卡上写 <code>Da-ming-an (Damian)</code>（云南元江），现代记录记作 Tonkin（越南北部）；
族属字段填的是 <code>man</code>，这是瑞典语“男性”，不是族名。</li>
<li><b>3715 号的族名与地域冲突。</b>卡上 <code>Hsi-o Lo-lo</code>，现代记录地域记作 Indokina。两者都不指向白族，故不影响结论。</li>
<li><b>3798 号器类不牢。</b>馆员自注“更像书皮（liknar snarare bokomslag）”，形制不可据以比族。</li>
<li><b>“彝族”这个标签本身的来路要说清。</b>本段卡上写的是 <code>Lo-lo</code>（旧称），现代记录转写为 <code>Lolo</code> 并置于
“Etnisk grupp / tidigare benämning”（族属旧称）字段；<b>没有一条现代记录写“彝族／Yi”</b>。把它当“彝族服饰”引用，是把旧称当族名、把一批多族材料当成一族。</li>
</ul>""")

    out.append("<h2>八、下一步怎么定案</h2>")
    out.append("""<ol>
<li><b>村籍</b>：<code>Hsi-o Lo-lo</code> 这一组（13 件）卡上无地名，是唯一还悬着的簇。需 Hedinpärmen、Lessing 采集清单或 1933 年云南行程记录中的村名。</li>
<li><b>大明庵村的族属构成</b>：该村庵堂据元江县政府页记载由“本地彝族先民募资修建”，村名源于明末永历帝驻跸之说；但 1933 年该村住户族属仍需村籍原文或当地志书确认，不能据今推昔。</li>
<li><b>不做的事</b>：不据形制改判、不据“看着像白族”入白族谱系、不把这批材料并入大理白族图鉴的形制样本。</li>
</ol>""")
    out.append('<p class="footnote">数据文件：ethnic-audit.csv（70 行）、questionable.csv（5 行）、lesing-itinerary.csv（8 行）；'
               '复现脚本见 scripts/；验收见 verification.md。</p>')
    out.append("</div></body></html>")

    with open(os.path.join(ROOT, "report.html"), "w") as fh:
        fh.write("\n".join(out))
    print("report.html", os.path.getsize(os.path.join(ROOT, "report.html")), "bytes",
          "| A", len(A), "Q", len(Q), "I", len(I))


if __name__ == "__main__":
    main()
