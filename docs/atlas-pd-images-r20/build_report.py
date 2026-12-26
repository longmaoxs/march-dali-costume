#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从四个 CSV 生成 report.html（可离线打开；每表套 .tw 容器供双视口验收）。"""
import csv, html, os

HERE = os.path.dirname(os.path.abspath(__file__))

def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.reader(f))

def _one(name, cols, cap):
    r = rows(name)
    hdr, body = r[0], r[1:]
    if cols:
        idx = [hdr.index(c) for c in cols]
        hdr = cols
        body = [[row[i] for i in idx] for row in body]
    th = "".join(f"<th>{html.escape(c)}</th>" for c in hdr)
    tb = "".join(
        "<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in row) + "</tr>"
        for row in body
    )
    return f"""<div class="tw"><table><caption>{html.escape(cap)}（{len(body)} 行）</caption>
<thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>"""

def table(name, cols, cap, narrow=None):
    narrow = narrow or cols[:4]
    wide_html = _one(name, cols, cap).replace('class="tw"', 'class="tw wide"')
    narrow_html = _one(name, narrow, cap + "·精简").replace('class="tw"', 'class="tw narrow"')
    return wide_html + narrow_html

DOC = f"""<!DOCTYPE html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>R20-PD｜公有领域影像逐帧核录</title>
<style>
  :root {{ --ink:#1c1c1e; --mut:#5b5b60; --line:#d9d9de; --bg:#faf9f7; --accent:#8a1f2b; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
          font:16px/1.7 -apple-system,"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC",sans-serif; }}
  .wrap {{ max-width:1120px; margin:0 auto; padding:40px 24px 72px; }}
  h1 {{ font-size:30px; line-height:1.3; margin:0 0 6px; }}
  h2 {{ font-size:20px; margin:36px 0 10px; padding-bottom:6px; border-bottom:1px solid var(--line); }}
  .sub {{ color:var(--mut); font-size:14px; margin:0 0 18px; }}
  p {{ margin:10px 0; }}
  .lead {{ background:#fff; border-left:3px solid var(--accent); padding:12px 16px; border-radius:4px; }}
  .tw {{ overflow-x:auto; margin:14px 0 6px; background:#fff; border:1px solid var(--line); border-radius:6px; }}
  table {{ border-collapse:collapse; width:100%; font-size:13px; }}
  caption {{ text-align:left; padding:10px 12px 6px; color:var(--mut); font-size:12px; }}
  th, td {{ border-bottom:1px solid var(--line); padding:7px 10px; text-align:left; vertical-align:top; }}
  th {{ background:#f3f1ee; font-weight:600; white-space:nowrap; }}
  td {{ word-break:break-word; }}
  .k {{ display:inline-block; min-width:2em; color:var(--accent); font-weight:600; }}
  code {{ background:#f1efec; padding:1px 4px; border-radius:3px; font-size:12px; }}
  .tw.narrow {{ display:none; }}
  @media (max-width:560px) {{
    .tw.wide {{ display:none; }}
    .tw.narrow {{ display:block; }}
    table {{ font-size:12px; }}
    th, td {{ padding:6px 7px; word-break:break-word; }}
    th {{ white-space:normal; }}
  }}
  .foot {{ margin-top:36px; color:var(--mut); font-size:12px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>R20-PD｜公有领域影像：亚东印画辑·东亚同文书院调查书逐帧核录</h1>
  <p class="sub">2026-12-26（UTC+8）｜只计净新｜<code>strict = 0</code>、<code>publishable = 0</code>｜只用 <code>evidence_grade</code>（A／B／C）</p>

  <div class="lead">
    <p><span class="k">结论</span>净新 <b>16 帧</b>，全部作品层面公有领域（日／中／美三地）；其中 <b>3 帧</b>部件可辨、<b>2 帧</b>可直读原页图注。<b>判据④ 仍恒为 0</b>——卡在「提供方不许无条件再分发、无多视角、村籍到不了村、原件不写族属」四道关。</p>
    <p><span class="k">最严条款</span>东洋文库：<code>二次利用（出版物やウェブサイトへの掲載、放映等）の際には、下記リンクからお問い合わせ下さい</code>；叠加原件每帧印刷的 <code>（印畫の複製を嚴禁す）</code>。以更严者为准。</p>
  </div>

  <h2>一、大理簇 20 帧逐帧判定</h2>
  <p>云南段 r114–r183（页 116–185，70 帧）中属大理的 20 帧；4 帧已在 <code>atlas-overseas-r8</code> 入账，净新 16 帧。回52 是完整的大理专回。</p>
  {table("azuma-plates.csv", ["plate_no","page","title_ja","title_zh","has_people","comp_visible_1_0","place_level","net_new_1_0","evidence_grade"], "表 1　亚东印画辑第3冊·大理簇逐帧判定", ["plate_no","title_ja","comp_visible_1_0","evidence_grade"])}

  <h2>二、东亚同文书院与并列路线</h2>
  {table("todai-surveys.csv", ["sid","work","vol_zh","pub_year","plates_status","net_new","evidence_grade"], "表 2　调查书与其余路线核录", ["work","vol_zh","pub_year","net_new","evidence_grade"])}

  <h2>三、许可状态逐件</h2>
  <p>作品年限按日／中／美三地分别算；提供方条款逐字抄；<b>只记许可状态，一律不写 publishable=1</b>。</p>
  {table("license-pd.csv", ["lic_id","item","pub_year","jp_term_result","cn_term_result","us_term_result","strictest_clause","publishable","grade"], "表 3　许可状态（8 件，publishable 全 0）", ["item","strictest_clause","publishable","grade"])}

  <h2>四、日文旧地名今属</h2>
  {table("place-mapping.csv", ["raw_ja","level_normalized","today_admin","confidence","warn"], "表 4　地名回填（20 条）", ["raw_ja","level_normalized","today_admin","confidence"])}

  <h2>五、为什么④ 仍是 0</h2>
  <p>①「可再分发」不成立：作品 PD，提供方须先咨询、原件印「複製嚴禁」、部分馆直接禁止再配布。②无多视角：可判 3 帧全部单视角单件。③村籍到不了村：净新 16 帧中 10 帧只到省、6 帧到县、2 帧到镇、<b>0 帧到村</b>。④族属非原件所载：唯一有族称的 r175 写「明家」（调查者分类），r166 只写「雲南女」。</p>

  <p class="foot">证据：东洋文库 Omeka S（item 136440 目录/年份/权利字段）、IIIF 原页直读；费子智《五华楼》(1941) 与《新修支那省別全誌》(1943) 为反向证据；NDL 本轮不可达，条款未核。</p>
</div>
</body>
</html>
"""

with open(os.path.join(HERE, "report.html"), "w", encoding="utf-8") as f:
    f.write(DOC)
print("report.html written")
