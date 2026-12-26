#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成自包含复核报告 report/index.html（无外链资源，1280/390 双视口可读）。"""

import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "report", "index.html")


def rows(name):
    with open(os.path.join(HERE, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def esc(s):
    return html.escape(str(s or ""))


def table(headers, body, cls=""):
    th = "".join(f"<th>{esc(h)}</th>" for h in headers)
    trs = []
    for r in body:
        tds = []
        for c in r:
            v = esc(c)
            if v in ("支持",):
                v = '<span class="v ok">支持</span>'
            elif v in ("推翻",):
                v = '<span class="v no">推翻</span>'
            elif v in ("不可判",):
                v = '<span class="v unk">不可判</span>'
            tds.append(f"<td>{v}</td>")
        trs.append("<tr>" + "".join(tds) + "</tr>")
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'


CSS = """
:root{--ink:#1c1a17;--sub:#5d574f;--line:#ddd6c9;--bg:#faf7f1;--card:#fff;--ok:#1f6f43;--no:#a3271f;--unk:#7a5c12}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:16px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:32px 20px 64px}
h1{font-size:26px;line-height:1.3;margin:0 0 6px}
.kicker{color:var(--sub);font-size:13px;letter-spacing:.08em;text-transform:uppercase;margin-bottom:14px}
h2{font-size:19px;margin:38px 0 10px;padding-bottom:6px;border-bottom:2px solid var(--line)}
h3{font-size:16px;margin:22px 0 8px}
p{margin:8px 0}
.lead{font-size:17px;background:var(--card);border-left:4px solid var(--ink);padding:14px 16px;border-radius:4px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 4px}
.chip{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:4px 12px;font-size:13px}
.chip b{font-weight:700}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px}
.card .n{font-size:24px;font-weight:700;line-height:1.1}
.card .l{font-size:12px;color:var(--sub);margin-top:4px}
.tw{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:8px;margin:10px 0}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid #efe9dd}
th{background:#f3eee4;font-weight:600;white-space:nowrap;position:sticky;top:0}
tbody tr:last-child td{border-bottom:none}
.v{font-weight:600;white-space:nowrap}
.ok{color:var(--ok)}.no{color:var(--no)}.unk{color:var(--unk)}
.verdict{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:14px 0}
.vcard{background:var(--card);border:1px solid var(--line);border-left:5px solid #999;border-radius:8px;padding:12px 14px}
.vcard.hard{border-left-color:var(--no)}.vcard.soft{border-left-color:var(--unk)}.vcard.off{border-left-color:#333}
.vcard .t{font-weight:700;font-size:15px}
.vcard .s{font-size:12px;color:var(--sub);margin-top:2px}
ol,ul{margin:8px 0 8px 22px;padding:0}
li{margin:5px 0}
blockquote{margin:14px 0;padding:10px 14px;background:#fff6e0;border-left:4px solid #d9a72a;border-radius:4px}
.small{font-size:12px;color:var(--sub)}
@media(max-width:760px){
 .grid{grid-template-columns:repeat(2,1fr)}
 .verdict{grid-template-columns:1fr}
 body{font-size:15px}
 h1{font-size:22px}
 .wrap{padding:20px 14px 48px}
}
"""


def main():
    mx = rows("recheck-matrix.csv")
    fa = rows("frame-audit.csv")
    dm = rows("dims-audit.csv")
    ss = rows("second-source-log.csv")
    lc = rows("license.csv")
    br = rows("branch-origin.csv")

    n_ok = sum(1 for r in mx if r["verdict"] == "支持")
    n_no = sum(1 for r in mx if r["verdict"] == "推翻")
    n_un = sum(1 for r in mx if r["verdict"] == "不可判")
    faces = {}
    for r in fa:
        faces[r["obj_id"]] = faces.get(r["obj_id"], 0) + int(r["my_counts_as_face"])

    parts = []
    parts.append(f"""
<div class="kicker">atlas-form-pilot · docs/atlas-recheck-r20-va-hats · 2026-12-26</div>
<h1>V&amp;A 四件白族头饰：独立复核</h1>
<p class="lead">上游判「148／149／151 三条齐」。本轮由不看结论的人重打：<b>0 件齐</b>——
148／149 材料不足（同卡在 ② 单源），151 <b>不可判</b>（两部件合号、部件层级不明），150 否决（③ 仅 2/4）。</p>
<div class="grid">
  <div class="card"><div class="n">{len(mx)}</div><div class="l">逐格判定</div></div>
  <div class="card"><div class="n">{n_ok}</div><div class="l">支持</div></div>
  <div class="card"><div class="n">{n_no}</div><div class="l">推翻</div></div>
  <div class="card"><div class="n">{n_un}</div><div class="l">不可判</div></div>
</div>
<div class="chips">
  <span class="chip">逐帧 <b>{len(fa)}</b> 帧 · 严格面 <b>{sum(faces.values())}</b> 帧</span>
  <span class="chip">面数 <b>2 / 3 / 2 / 3</b></span>
  <span class="chip">尺寸 <b>{len(dm)}</b> 量 · 限定词错挂 <b>1</b> 处</span>
  <span class="chip">第二源 <b>7 路全落空</b></span>
  <span class="chip">许可 <b>非 CC · internal-only</b></span>
  <span class="chip">支系 <b>周城·叙述层 3 件（合并 1 份）／大理市 1 件</b></span>
  <span class="chip">净新 <b>0</b> · strict/publishable <b>0/0</b></span>
</div>

<h2>三态结论</h2>
<div class="verdict">
  <div class="vcard soft"><div class="t">FE.148-2025 · 不足</div><div class="s">② 单源（厚度带 approx.）＋ ① 无侧立面</div></div>
  <div class="vcard soft"><div class="t">FE.149-2025 · 不足（最接近）</div><div class="s">② 单源、缺内弧长；口径放开即可转候选</div></div>
  <div class="vcard hard"><div class="t">FE.150-2025 · 否决</div><div class="s">③ 2/4：颜色只有配饰色，穿法全页无</div></div>
  <div class="vcard off"><div class="t">FE.151:1, 2-2025 · 不可判</div><div class="s">① 两部件合号，7861 面料与其余五帧不同</div></div>
</div>

<h2>① 同件：四问</h2>
<h3>1 同号能否替代同件判据</h3>
<p><b>归属能，免证不能。</b>20 帧的 image_id 全部落在各自 item 页图片集内，<b>四页 ID 集合互不交集</b>（实测）。
但同号证明的是「编目为此件」，不是「物理同一」；本批自带的 <code>FE.151:1, 2-2025</code>（consists of 2 parts）
就是反例：合号只能推到「同属这一组」。</p>
<h3>2 对置面论证</h3>
<p>1191 外绣／1190 反向面、1200 正面／1199 反向面，<b>镜像一致成立</b>。但「内衬与外绣不可能来自两件器物」
<b>没有鉴别力</b>——同作坊同款另一件的正反面各拍一张，产出完全相同的两帧。而且 148 著录称 reverse 为
「红绿条纹棉布」，1190 的宽面却是粉红花缎、条纹只见于内腔：这一格把握只到中等。</p>
<h3>3 角度：带可判，±10 不可判</h3>
<p>20 帧逐帧目视，带与面数与上游一致（2／3／2／3）。但无同框尺、无转台刻度、无角度基准、镜头畸变未校正，
不确定度 ±12–15°：只能判<b>落在哪个带</b>，不能判「是否 ±10」。</p>
<h3>4 「平置结构上永远没有 90°」</h3>
<p><b>伪几何。</b>平放器物绕竖轴转 90° 即可拍侧立面，看清厚度与弓高。缺的是这次拍摄没拍。
上游把 <code>01-evidence</code> 的「平放器物/人台不能冒充<b>穿戴</b>侧面」读成了「器物拍不出侧面」，一句话把「该补拍」改成了「不必补拍」。</p>
""")

    parts.append("<h2>② 尺寸：18 量重抄，1 处限定词挂错</h2>")
    parts.append("<p>数值 18/18 复现。<b>但 <code>(approx.)</code> 在页面上挂在 <code>Thickness: 5cm</code> 这一条之后</b>，"
                 "上游挂到了 <code>Outer curve length: 55cm</code>。软的是厚度（正是判「未婚/日用 vs 节庆」最硬的那处结构差），"
                 "硬的是弧长——抄反了，且方向危险。</p>")
    parts.append(table(
        ["量", "件", "原文值", "限定词（原文）", "限定词实际挂在", "上游值", "上游限定词", "相符"],
        [[r["label_raw"], r["reg_no"], r["value_raw"], r["qualifier_raw"] or "—",
          r["qualifier_attached_to_in_page"], r["upstream_value"], r["upstream_qualifier"] or "—",
          r["match"]] for r in dm]))

    parts.append("<h3>第二独立源：七路检索</h3>")
    parts.append("<p class='small'>结论：<b>仍为单源</b>。不是没查，是查到的地方都没有。</p>")
    parts.append(table(["检索路", "目标", "结果", "计为第二源"],
                       [[r["try_id"], r["target"], r["result"], r["counts_as_second_source"]] for r in ss]))

    parts.append("<blockquote><b>交用户拍板：</b>「单源是否足以让 ② 过」是口径选择，不是材料事实。"
                 "口径放开 → 149 当场具备 ready 材料；口径收紧 → 四件全不过。<b>复核方不给终裁。</b></blockquote>")

    parts.append("<h2>③ 四项逐句：150 掉到 2/4</h2>")
    parts.append(table(["件", "部位", "材质", "颜色", "穿法", "本轮", "上游"],
        [["FE.148-2025", "✓ 弱", "✓", "✓", "✓", "4/4", "4/4"],
         ["FE.149-2025", "✓ 弱", "✓", "✓", "✓", "4/4", "4/4"],
         ["FE.150-2025", "✓ 弱", "✓", "<b>✗ 推翻</b>", "<b>✗</b>", "<b>2/4</b>", "3/4"],
         ["FE.151:1, 2-2025", "✓", "✓", "✓", "✓ 弱", "4/4", "4/4"]]))
    parts.append("<ul>"
                 "<li><b>部位</b>：四件都只到 front／upper edge／top／reverse 这类<b>方位词</b>，无一处写到冠体、侧翼、内腔、穗根、系带。判支持但降级注明。</li>"
                 "<li><b>150 颜色</b>：正面只说「stylised plum blossoms worked in cotton yarn」，<b>主体色全篇未著录</b>；上游填的引句是珠、穗、衬里——三条全是附属色。</li>"
                 "<li><b>150 穿法</b>：全页仅「wear… as part of their everyday dress」，是场合不是固着；无 secured、无发辫、无线绳、无别针，逐句核过补不上。</li>"
                 "<li><b>151 穿法</b>：发藏于内＋别针固定＝有手段；<b>但别针固定在何处未写</b>，判支持偏弱。</li>"
                 "</ul>")

    parts.append("<h2>⑤ 支系归属：产地与支系分两栏记账</h2>")
    parts.append("<p>村名<b>不在任何著录字段里</b>。<code>Place of origin</code> 是受控词条（<code>id_place=x29911</code>＝Yunnan）；"
                 "<code>Brief description</code> 只到 <code>Dali City</code>；<code>Zhou Cheng village</code> 只出现在详情表 "
                 "<code>&lt;/table&gt;</code> 之后的 <code>object-page__summary</code> 策展叙述块里（148/149/150 各 2 次，151 为 0 次）。"
                 "三级分开记，<b>不许用叙述段村名去补字段级空缺</b>。</p>")
    parts.append(table(["件", "Place 字段", "Brief description", "叙述段", "支系三态", "conf"],
        [[r["reg_no"], r["place_field_raw"], r["brief_desc_place"],
          "Zhou Cheng village（summary 块）" if "Zhou Cheng" in r["place_prose_raw"] else "无",
          r["branch_state"], r["branch_conf"]] for r in br]))
    parts.append("<p><b>三件不是三份互证。</b>148/149/150 的村名出自同一句式模板，按 <code>01-evidence</code> 独立性原则"
                 "<b>合并计 1 份</b>A 级叙述证据。升到字段级还差：征集地、采集人/捐赠人、制作者作坊地址（页面只给 <code>Duan Piyong, Dali City</code>）、"
                 "地方志或田野互证。151 三层全止于市，<b>不得用前三件的周城反推</b>。</p>")
    parts.append("<p class='small'>151 的帧数自数 <b>6 帧</b>（1201／1202／1203／1204／1205／7861），与页面 images 计数一致；"
                 "补读 7861 <b>不改变面数</b>（仍 3 面：1204=0／1202=90／1203=180）。7861 的归属两种读法并存（内层主体／第二部件），页面裁不了。</p>")

    parts.append("<h2>④ 许可：四件都不是 CC</h2>")
    parts.append("<p>manifest 的 <code>license</code> 指向 V&amp;A 网站条款（<b>非 CC BY、非 CC0</b>），"
                 "attribution 为 <code>©Victoria and Albert Museum, London</code>。图片下载条款：非商业研究/私学、教学、"
                 "<b>非商业出版 ≤A5 且印数 ≤4000</b>、<b>非商业在线 ≤768px 且 ≤5 年</b>；展览图录、展示、广告、书籍封面、"
                 "商业包装一律走商业条款。</p>")
    parts.append(table(["件", "CC 许可", "可否再分发", "能否作图鉴图版", "license_class"],
        [[r["reg_no"], r["cc_license"], r["redistribution"], r["atlas_plate_use"], r["license_class"]] for r in lc]))
    parts.append("<p class='small'>图鉴整页图版超出 A5，且发行量与渠道不可控 → 须 commercial terms 逐图授权；当前无任何书面许可。"
                 "结论只记「许可状态」，<b>不把 publishable 置 1</b>。</p>")

    parts.append("<h2>上一路自证的痕迹（十条）</h2>")
    parts.append("""<ol>
<li>「登录号即铁证／同一性不再是待证事项」——归属≠物理同一，而本批恰有一件两部件合号。</li>
<li>「内衬与外绣不可能来自两件器物」——循环论证，同作坊同款使其零鉴别力。</li>
<li>「平置结构上永远没有 90°」——伪几何，并把「该补拍」变成「不必补拍」。</li>
<li><code>dims.csv</code> 把 <code>approx.</code> 从厚度挪到外弧长——抄反且方向危险。</li>
<li>150 颜色判 1（引句全是配饰与衬里色）——把双缺口写成单缺口。</li>
<li>「全库第一次／第一批可以对着建模」——未复核先加冕；且全批为人台与平置，正是 <code>01-evidence</code> 点名要慎用的一类。</li>
<li>「-25°」这类度级精度——无标定却给到 5° 粒度；1205 的降级实际只是同带去重。</li>
<li>7861 只当「漏读帧判 0 面」——没看出面料不同（绿绒 vs 藏青扎染毛巾），也没接到「2 部件」上。</li>
<li>在 ④ 完全没判的情况下发「3 件可进 ready 候选」——四个判据只做三个就下结论。</li>
<li>三件的「周城」各记一次 medium，等于当成三份互证——三句是同一叙述模板，按独立性只能计 1 份。</li>
</ol>
<blockquote>这十条的共同形状：<b>把「记录说了什么」当成「器物是什么」，再把「器物是什么」当成「可以画了」。</b></blockquote>""")

    parts.append(f"<h2>逐格判定（{len(mx)} 条）</h2>")
    parts.append(table(["#", "件", "判据", "子项", "上游", "本轮读数", "判定"],
        [[r["row_id"], r["reg_no"], r["criterion"], r["sub_item"], r["upstream_claim"],
          r["recheck_read"], r["verdict"]] for r in mx]))

    parts.append("<h2>逐帧（20 帧）</h2>")
    parts.append(table(["帧", "件", "内容", "我估角度", "不确定度", "带", "计面", "上游角度", "上游计面"],
        [[r["frame_id"], r["reg_no"], r["subject_zh"], r["my_angle_deg_est"] or "—",
          f"±{r['angle_unc_deg']}°", r["my_band"], r["my_counts_as_face"],
          r["upstream_angle_deg_est"] or "—", r["upstream_counts_as_face"]] for r in fa]))

    parts.append("""<h2>归口</h2>
<blockquote><b>ready 的终裁权在用户。</b>复核只回答「材料够不够」，不给「可以开画」，不给「可以出版」，不给「可进比例表」。
② 的单源口径、① 的两面是否够用、151 的部件粒度，以及「叙述层村名能否算村籍」，四件都停在「需要用户拍板」的位置。</blockquote>
<p class="small">净新 0 件 / 0 幅；strict / publishable = 0 / 0；只用 evidence_grade；不推送、不联系机构、不登录、不绕墙；不绘图。</p>
""")

    doc = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>V&amp;A 四件白族头饰 · 独立复核</title>
<style>{CSS}</style></head>
<body><div class="wrap">
{''.join(parts)}
</div></body></html>
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(doc)
    print("wrote report/index.html", len(doc), "bytes")


if __name__ == "__main__":
    main()
