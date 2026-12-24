#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a single-file offline report for docs/atlas-museum-numbers.

Reads the four safe CSVs, embeds them into one HTML file with inline CSS only.
No images, no external stylesheets, no external scripts, no hyperlinks.
"""
from __future__ import annotations

import csv
import hashlib
import html
import os
import sys
from datetime import datetime, timezone, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.abspath(os.path.join(HERE, "..", "..", "evidence", "cache",
                                       "atlas-museum-numbers", "report"))
OUT_FILE = os.path.join(OUT_DIR, "atlas-museum-numbers-report.html")

TARGETS = {
    "YNM": ("云南省博物馆（2020 展）", 7),
    "DZB": ("大理州博物馆（28 套）", 28),
    "YNMB": ("云南民族博物馆（凤凰帽）", 1),
    "GLM": ("桂林博物馆（2017 云龙关坪）", 1),
}


def read_csv(name: str) -> list[dict]:
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def esc(value: str) -> str:
    return html.escape(value or "", quote=True).replace("\n", "<br>")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def counts(rows: list[dict]) -> dict:
    out = {}
    for short in TARGETS:
        sub = [r for r in rows if r["institution_short"] == short and r["record_type"] == "target"]
        verified_no = len([r for r in sub if r["accession_status"] == "verified"])
        out[short] = {
            "rows": len([r for r in rows if r["institution_short"] == short]),
            "targets": TARGETS[short][1],
            "verified_no": verified_no,
            # 目标口径优先：DZB 的 28 套只在公开来源出现总数，不逐条建行。
            "pending_no": max(TARGETS[short][1] - verified_no, 0),
        }
    return out


CSS = """
:root{--ink:#1f2421;--muted:#65706a;--line:#d9dfda;--bg:#f6f7f4;--card:#ffffff;--accent:#2f6f5e;--warn:#8a5a1f;--pend:#8a2f2f}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:var(--bg);color:var(--ink)}
body{font:16px/1.65 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;-webkit-text-size-adjust:100%}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 64px}
header{border-bottom:2px solid var(--ink);padding-bottom:18px;margin-bottom:24px}
.kicker{font-size:13px;letter-spacing:.14em;color:var(--muted);text-transform:uppercase}
h1{font-size:clamp(24px,4.4vw,38px);line-height:1.25;margin:8px 0 10px;font-weight:800}
.sub{color:var(--muted);font-size:15px;margin:0}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:22px 0 8px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 14px 12px}
.card .n{font-size:clamp(22px,3.4vw,30px);font-weight:800;line-height:1.1}
.card .l{font-size:12.5px;color:var(--muted);margin-top:6px}
.card .s{font-size:12px;margin-top:8px;color:var(--pend);font-weight:700}
h2{font-size:clamp(18px,2.6vw,24px);margin:40px 0 10px;padding-left:10px;border-left:5px solid var(--accent)}
h3{font-size:17px;margin:22px 0 8px}
p{margin:8px 0}
.note{background:#fffdf6;border:1px solid #eadfc4;border-radius:8px;padding:12px 14px;color:#5b4b2a;font-size:14px}
.tw{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);border-radius:8px;background:var(--card);margin:12px 0}
table{border-collapse:collapse;width:100%;min-width:720px;font-size:13.5px}
th,td{border-bottom:1px solid var(--line);padding:9px 10px;vertical-align:top;text-align:left}
th{background:#eef2ee;font-weight:700;white-space:nowrap;position:sticky;top:0}
tr:last-child td{border-bottom:0}
td.mono{font-variant-numeric:tabular-nums;white-space:nowrap}
.tag{display:inline-block;padding:1px 7px;border-radius:999px;font-size:11.5px;font-weight:700;border:1px solid}
.t-pass{color:#1f6b4a;border-color:#b9d9c8;background:#eef7f1}
.t-partial{color:#7a5316;border-color:#e6d3ac;background:#fbf4e5}
.t-fail{color:#8a2f2f;border-color:#e4bcbc;background:#fbeeee}
.t-pending{color:#6b4a7a;border-color:#d9c6e2;background:#f6eef9}
.pend{color:var(--pend);font-weight:700}
.kv{display:grid;grid-template-columns:150px 1fr;gap:6px 14px;font-size:14px}
.kv dt{color:var(--muted)}
.kv dd{margin:0}
ul{margin:8px 0 8px 22px;padding:0}
li{margin:5px 0}
footer{margin-top:48px;padding-top:16px;border-top:1px solid var(--line);font-size:12px;color:var(--muted)}
.nowrap{white-space:nowrap}
@media (max-width:820px){.cards{grid-template-columns:repeat(2,1fr)}}
@media (max-width:420px){
  .wrap{padding:20px 14px 52px}
  .cards{grid-template-columns:1fr;gap:10px}
  .kv{grid-template-columns:1fr;gap:2px}
  .kv dt{margin-top:8px}
  table{min-width:640px;font-size:13px}
  h2{margin-top:32px}
}
@media print{.tw{overflow:visible}table{min-width:0}body{background:#fff}}
"""


def table(headers: list[str], rows: list[list[str]], mono_cols=()) -> str:
    head = "".join(f"<th>{esc(h)}</th>" for h in headers)
    body = []
    for r in rows:
        cells = "".join(
            f'<td class="mono">{c}</td>' if i in mono_cols else f"<td>{c}</td>"
            for i, c in enumerate(r)
        )
        body.append(f"<tr>{cells}</tr>")
    return f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


def verdict_tag(v: str) -> str:
    v = (v or "").strip()
    return f'<span class="tag t-{esc(v) if v in {"pass","partial","fail","pending"} else "partial"}">{esc(v or "—")}</span>'


def main() -> int:
    museum = read_csv("museum-index.csv")
    ex = read_csv("exhibitions.csv")
    sources = read_csv("sources.csv")
    review = read_csv("review.csv")
    cnt = counts(museum)

    total_targets = sum(v["targets"] for v in cnt.values())
    total_verified = sum(v["verified_no"] for v in cnt.values())
    total_pending = sum(v["pending_no"] for v in cnt.values())

    # ---- summary cards
    cards = [
        (str(total_targets), "核查目标（四馆合计）", f"可核编号 {total_verified}"),
        (str(total_verified), "已可核的藏品号/总登记号", "四馆公开来源均为 0"),
        (str(total_pending), "仍缺编号", "全部留空，不推测"),
        (str(len(ex)), "已核展次", f"{len(sources)} 条来源 · {len(review)} 项复核"),
    ]
    card_html = "".join(
        f'<div class="card"><div class="n">{esc(n)}</div><div class="l">{esc(l)}</div><div class="s">{esc(s)}</div></div>'
        for n, l, s in cards
    )

    # ---- per institution rows
    inst_rows = []
    for short, (name, target_n) in TARGETS.items():
        c = cnt[short]
        inst_rows.append([
            esc(name), str(target_n), f'<span class="pend">{c["verified_no"]}</span>',
            str(c["pending_no"]), str(c["rows"]),
        ])

    # ---- YNM target table
    ynm_rows = []
    for r in museum:
        if r["institution_short"] == "YNM" and r["record_type"] == "target":
            ynm_rows.append([
                esc(r["record_id"]), esc(r["object_name"]),
                '<span class="pend">未见（空）</span>',
                esc(r["quote"]), esc(r["evidence_level"]), esc(r["source_ids"]),
            ])

    # ---- DZB table
    dzb_rows = []
    for r in museum:
        if r["institution_short"] == "DZB":
            dzb_rows.append([
                esc(r["record_id"]), esc(r["object_name"]),
                esc(r["place_branch"] or "—"),
                '<span class="pend">未见（空）</span>',
                esc(r["evidence_level"]), esc(r["quote"])[:120] + ("…" if len(r["quote"]) > 120 else ""),
            ])

    # ---- YNMB
    fh_rows = []
    for r in museum:
        if r["institution_short"] == "YNMB":
            fh_rows.append([
                esc(r["record_id"]), esc(r["object_name"]), esc(r["place_branch"]),
                '<span class="pend">未见（空）</span>', esc(r["collection_info"])[:140], esc(r["quote"]),
            ])

    # ---- GLM
    glm_rows = []
    for r in museum:
        if r["institution_short"] == "GLM":
            glm_rows.append([
                esc(r["record_id"]), esc(r["object_name"]), esc(r["record_type"]),
                esc(r["place_branch"]), '<span class="pend">未见（空）</span>',
                esc(r["quote"]), esc(r["evidence_level"]),
            ])

    # ---- exhibitions
    ex_rows = []
    for r in ex:
        period = f'{esc(r["start_date"])} – {esc(r["end_date"] or "闭展日待核")}'
        ex_rows.append([
            esc(r["exhibition_id"]), esc(r["title"]), esc(r["venue"]),
            period, esc(r["object_count_declared"] or "未披露"),
            esc(r["notes"]), esc(r["source_ids"]), esc(r["evidence_level"]),
        ])

    # ---- sources
    src_rows = []
    for r in sources:
        src_rows.append([
            esc(r["source_id"]), esc(r["route"]), esc(r["title"]),
            esc(r["publisher"]), esc(r["publish_date"]), f'<span class="nowrap">{esc(r["url"])}</span>',
            esc(r["evidence_level"]), esc(r["quote"])[:150] + ("…" if len(r["quote"]) > 150 else ""),
        ])

    # ---- review
    rev_rows = []
    for r in review:
        rev_rows.append([
            esc(r["check_id"]), esc(r["record_id"]), esc(r["check_item"]),
            esc(r["question"]), verdict_tag(r["verdict"]), esc(r["finding"]), esc(r["action"]),
        ])

    stamp = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M CST")
    hashes = {n: sha256(os.path.join(HERE, n)) for n in
              ("museum-index.csv", "exhibitions.csv", "sources.csv", "review.csv")}
    hash_rows = [[esc(n), f'<span class="nowrap">{esc(h)}</span>'] for n, h in hashes.items()]

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>馆藏编号核查报告 · 白族服饰四馆</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<header>
  <div class="kicker">atlas-museum-numbers · 安全文本报告</div>
  <h1>白族服饰四馆：馆藏编号核查报告</h1>
  <p class="sub">只追馆藏编号与目录，不改旧账、不推送图片、只用无需登录的公开来源。数据截至 {esc(stamp)}。</p>
</header>

<section>
  <div class="cards">{card_html}</div>
  <div class="note">
    <strong>一句话结论：</strong>四家机构的目标件中，公开可核的藏品号/总登记号为 0 条。可核的是展签名、展次与件数；
    编号一栏全部留空并标 <span class="pend">pending</span>。没有据外观、形制或命名习惯补写任何编号。
  </div>
</section>

<h2>1. 逐馆结论</h2>
  {table(["机构（目标口径）", "目标量", "可核编号", "仍缺", "本目录记录行"], inst_rows, mono_cols=(1,2,3,4))}
  <p class="note">“可核编号”只统计在来源原文里直接出现的藏品号/总登记号；展签名、展次、件数不计入此列。</p>

<h2>2. 云南省博物馆 2020 年展：7 支</h2>
  <dl class="kv">
    <dt>展览</dt><dd>《蝴蝶泉边好梳妆——白族服饰精品展》</dd>
    <dt>展期</dt><dd>2020-06-13 至 2020-08-16</dd>
    <dt>地点</dt><dd>云南省博物馆一楼临展厅</dd>
    <dt>主办 / 协办</dt><dd>云南省博物馆 / 大理州博物馆</dd>
    <dt>件数</dt><dd>白族服饰 52 套、绣件饰品 118 件（大理州博物馆副馆长杨伟林介绍）</dd>
    <dt>编号结论</dt><dd class="pend">7 支均未见藏品号/总登记号（0 可核 / 7 仍缺）</dd>
  </dl>
  {table(["记录号", "展签名", "藏品号", "来源原文摘录", "层级", "来源"], ynm_rows)}
  <p class="note">标 <strong>P</strong> 的两条（海东老年赶会服、上关鱼尾帽金花服）：2026-12-24 复核时该文正文只剩 5 条图注，故不冒充“已可核”，待旧快照或纸本展讯补证。</p>
  <p class="note">图注署“云南省博物馆 供图”，但协办为大理州博物馆、现场介绍人为大理州博物馆副馆长。<strong>“供图”不等于“收藏”</strong>，故未写任何机构前缀；藏品归属待核。</p>

<h2>3. 大理州博物馆：28 套</h2>
  <dl class="kv">
    <dt>28 套出处</dt><dd>2023-01-29 大理古城文庙展演，“精选了28套传统白族服饰参加展演”</dd>
    <dt>地区口径</dt><dd>州内：大理、洱源、鹤庆、剑川、宾川、云龙；州外：楚雄、文山、玉溪、怒江</dd>
    <dt>逐套总目</dt><dd class="pend">公开来源不存在（0/28）；不生成 28 条占位行</dd>
    <dt>征集卡</dt><dd class="pend">未公开；官网无藏品检索接口，鉴赏栏目仅 8 个材质门类</dd>
    <dt>编号结论</dt><dd class="pend">0 可核 / 28 仍缺</dd>
  </dl>
  {table(["记录号", "名称（已见名线索）", "征集地", "藏品号", "层级", "原文摘录"], dzb_rows)}
  <p class="note">DZB-001–004 的“尺寸 + 征集年代/地”来自一篇署“来源：网络”的转载文本，虽为藏品著录体，但无馆名、页码、编号，故只给 C 级，<strong>不入 28 套正式总目</strong>。DZB-005–007 为馆方专栏图注，只能证明馆内有此类命名。</p>

<h2>4. 云南民族博物馆：凤凰帽</h2>
  {table(["记录号", "名称", "产地", "藏品索引号", "著录信息", "馆刊原文"], fh_rows)}
  <p class="note">1999 年《今日民族》第 7 期（韵红，作者单位：云南民族博物馆）明确该帽为“云南民族博物馆服饰工艺品类的精品珍藏”，但全文没有编号。官网可见藏品页字段为名称/族属/产地/材质/描述，同样无编号。</p>

<h2>5. 桂林博物馆 2017：云龙关坪白族少女服饰</h2>
  {table(["记录号", "名称", "类型", "产地", "展品编号", "图内标签/原文", "层级"], glm_rows)}
  <p class="note">馆方线上展厅共 10 幅图，8 条服饰标签 + 2 条演出/合影标签；所有标签只有服饰名，没有编号。2017-08-01 开幕，展品为大理州博物馆藏 60 多件（套）。</p>

<h2>6. 展次与件数口径</h2>
  {table(["展次", "展览", "场馆", "展期", "件数口径", "备注", "来源", "层级"], ex_rows)}

<h2>7. 证据层级与检索止点</h2>
  <ul>
    <li><strong>A</strong>：馆方原始公开记录（官网藏品页、线上展厅图内标签、馆方新闻/临展页）。可回到机构页面逐字核对。</li>
    <li><strong>B</strong>：馆方/政府/党媒公开发布的展讯与报道（图注、展期、件数）。核得到“展过/件数”，核不到编号。</li>
    <li><strong>C</strong>：公开馆刊、公开出版物图录书影、藏品著录体转载。只作线索；转载不升 A。</li>
    <li><strong>P</strong>：待核（旧存档记忆、图片位序、无逐条来源）。不计入“可核”。</li>
  </ul>
  <p><strong>已走完的路线：</strong>四馆官网与公开藏品页、馆方线上展厅、公开年报/馆刊、公开学术检索、文旅局与政府公开信息、公开图录书影。</p>
  <p><strong>止点：</strong>所有公开页面都没有“藏品号/总登记号”字段；国家文物局“全国馆藏文物数据库”接口需页面签名参数，未纳入可核来源，也未用截图猜号。下一步只能走馆方总目/借展点交单/正式函询。</p>

<h2>8. 来源清单</h2>
  {table(["ID", "路线", "标题", "发布者", "日期", "URL（文本）", "层级", "原文摘录"], src_rows)}

<h2>9. 复核表</h2>
  {table(["复核号", "记录", "检查项", "问题", "判定", "发现", "处置"], rev_rows)}

<h2>10. 安全文本哈希</h2>
  {table(["文件", "SHA-256"], hash_rows)}

<footer>
  单文件离线报告；无图片、无外部样式/脚本、无可点击外链。CSS 全部内联，表格在窄屏内横向滚动以保持页面不溢出。
  数据源：<code style="font-family:inherit">docs/atlas-museum-numbers/</code> 下四张 CSV；报告由 <code style="font-family:inherit">build_report.py</code> 生成。
</footer>
</div>
</body>
</html>
"""

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write(doc)
    print(OUT_FILE)
    print(f"bytes={len(doc.encode('utf-8'))} rows={len(museum)}/{len(ex)}/{len(sources)}/{len(review)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
