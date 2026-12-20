#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建 docs/atlas-branch-history-p0 的全部派生产物。

在 docs/atlas-branch-history-p0 目录执行：
    python3 scripts/build.py

读取：data/entries.py, data/review.py, data/shots.py, data/branches.tsv
以及（可选，Git 忽略）build/atlas-branch-history-p0-shots/jpg/*.jpg
写出：literature.tsv, review.csv, gaps-update.md, offline-report.html, build-manifest.json
离线单文件不引用任何外部资源；来源页面截图以 data:image/jpeg;base64 内嵌。
"""

from __future__ import annotations

import base64
import csv
import hashlib
import html
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
WORKSPACE = BASE.parents[1]
SHOT_JPG_DIR = WORKSPACE / "build" / "atlas-branch-history-p0-shots" / "jpg"

sys.path.insert(0, str(DATA))
from entries import ENTRIES, COLS  # noqa: E402
from review import REVIEW, REVIEW_COLS  # noqa: E402
from shots import SHOTS  # noqa: E402

TIER_ORDER = ["史料", "志书", "学术", "馆藏", "民间说法", "当代记录", "检索线索", "志书目录"]


def clean(v) -> str:
    if isinstance(v, list):
        v = "|".join(str(x) for x in v)
    return str(v).replace("\t", " ").replace("\r", " ").replace("\n", " ").strip()


def read_branches():
    rows = []
    with open(DATA / "branches.tsv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            rows.append(r)
    return rows


def load_shots():
    meta = {s["id"]: s for s in SHOTS}
    data = {}
    for sid, s in meta.items():
        p = SHOT_JPG_DIR / f"{sid}.jpg"
        if p.exists():
            b = p.read_bytes()
            data[sid] = "data:image/jpeg;base64," + base64.b64encode(b).decode("ascii")
        else:
            data[sid] = None
    return meta, data


def write_literature_tsv():
    path = BASE / "literature.tsv"
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(COLS)
        for e in ENTRIES:
            w.writerow([clean(e.get(c, "")) for c in COLS])
    return path


def write_review_csv():
    path = BASE / "review.csv"
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=REVIEW_COLS, lineterminator="\n")
        w.writeheader()
        for r in REVIEW:
            w.writerow({c: clean(r.get(c, "")) for c in REVIEW_COLS})
    return path


def branch_coverage(branches):
    by = defaultdict(lambda: {"direct": 0, "context": 0, "negative": 0, "ids": []})
    for e in ENTRIES:
        for b in e["branch_ids"]:
            by[b][e["relation"]] += 1
            by[b]["ids"].append(e["entry_id"])
    rows = []
    for br in branches:
        bid = br["branch_id"]
        d = by.get(bid, {"direct": 0, "context": 0, "negative": 0, "ids": []})
        total = d["direct"] + d["context"] + d["negative"]
        rows.append({
            "branch_id": bid, "label": br["label"], "direct": d["direct"],
            "context": d["context"], "negative": d["negative"], "total": total,
            "entry_ids": "|".join(dict.fromkeys(d["ids"])),
        })
    return rows


def write_gaps_md(branches):
    tier_counts = Counter(e["evidence_tier"] for e in ENTRIES)
    rel_counts = Counter(e["relation"] for e in ENTRIES)
    branch_rows = branch_coverage(branches)
    covered = [r for r in branch_rows if r["total"] > 0]
    direct_covered = [r for r in branch_rows if r["direct"] > 0]

    out = []
    out.append("# 缺口更新与旧志对校结果（atlas-branch-history-p0）\n")
    out.append("本文件由 `scripts/build.py` 从 `data/entries.py`、`data/review.py`、`data/branches.tsv` 生成；与 `literature.tsv`、`review.csv` 同源。\n")
    out.append("## 一、本轮补缺总览\n")
    out.append(f"- 新增条目：**{len(ENTRIES)}** 条（直接 {rel_counts['direct']}、语境 {rel_counts['context']}、阴性 {rel_counts['negative']}），其中历史/学术/馆藏/志书/民间说法等核心层级占主体，另设当代记录、检索线索与志书目录层。")
    out.append("- 证据层级分布：" + "；".join(f"{t} {tier_counts.get(t,0)}" for t in TIER_ORDER if tier_counts.get(t, 0)) + "。")
    out.append(f"- 覆盖支系：**{len(covered)} / {len(branch_rows)}** 有任一条目；**{len(direct_covered)}** 有直接落点（`relation=direct`）；未覆盖：" + ("、".join(f"`{r['branch_id']}`（{r['label']}）" for r in branch_rows if r["total"] == 0) or "无") + "。")
    out.append("- 复核记录：**35** 行 = 21 项优先清单（P0 4 / P1 11 / P2 6）+ 旧志与史料对校 14 条（G-01–G-14）。\n")

    out.append("## 二、21 项优先清单：状态与结论\n")
    out.append("| 编号 | 优先级 | 目标 | 状态 | 结论（摘要） | 证据条目 | 仍缺项 |")
    out.append("|---|---|---|---|---|---|---|")
    for r in REVIEW:
        if r["kind"] != "priority":
            continue
        out.append("| {} | {} | {} | {} | {} | {} | {} |".format(
            r["review_id"], r["priority"], r["target"].replace("|", "／"),
            r["status"], r["result"].replace("|", "／"), r["evidence_entries"].replace("|", " / "),
            r["remaining"].replace("|", "／")))
    out.append("")

    out.append("## 三、旧志与史料原书/原刻对校（G-01–G-14）\n")
    out.append("| 编号 | 对校对象 | 结果 | 说明 | 证据条目 | 仍待 |")
    out.append("|---|---|---|---|---|---|")
    for r in REVIEW:
        if r["kind"] != "gazetteer":
            continue
        out.append("| {} | {} | {} | {} | {} | {} |".format(
            r["review_id"], r["target"].replace("|", "／"), r["status"],
            r["result"].replace("|", "／"), r["evidence_entries"].replace("|", " / "),
            r["remaining"].replace("|", "／")))
    out.append("")

    out.append("## 四、本轮主要纠错（写入 review.csv 与条目 unverified/notes）\n")
    corrections = [
        "正德《云南志》卷六/景泰《云南图经志书》卷五：旧引“服色略摹于汉”应为郭松年《大理行记》“规模、服色、动作、云为略本于汉”；“摹”应作“本”，且属引文。",
        "万历《云南通志》卷二：“葬祭冠婚，悉从家礼，不同土习”属**云南府**风俗，不是大理府条；大理府只作“俗本于汉/与列部同”概述。",
        "《邓川州志》卷四：原文只作“冥衣昔用布……今用纸矣”，无“千余匹”；“千余匹”见道光《云南通志稿》卷三十；“衣服半蓝缕”的“蓝缕”是褴褛（破旧），不是蓝色。",
        "民国《大理县志稿》卷三：“女镶边衣，以银花、银吊为饰”属“白民/民家”条；另有“僰夷”条红绿包头/桶裙绣边，族属存疑，两者不得混引。",
        "民国《大理县志稿》卷六：周城原句作“周城至阁洞榜皆男耕女织”（“榜”非金少萍文所引“塝”）。",
        "《新唐书·南诏传》/《玉海》“唐南诏奉圣乐”：原文无“扎染”，且作“文以八采杂华”非“杂革”，不能证“唐代舞衣即扎染”。",
        "“三道海贝”在《明清文化通史·清前期卷》与民间艺术网均系于“碧江白族妇女/勒墨人”，非保山阿石寨；阿石寨为对襟衣、彩袖、长围腰。",
        "云龙黑布帕“二丈四尺/露顶/银双尖簪”：旧引 E-L010 原页404且其摘记实为关坪；公开检索、康熙《云龙州志》均无此原文，建议撤回构件卡该字段或降为未证。",
        "鹤庆甸北红头绳长度：民间艺术网/中国文物网作“3丈6尺”，王文铭（2005/2012转帖）作“二十四丈”，冲突待原刊与实物核对；松桂北衙“2丈4尺黑布尖头”仅见未署名网络汇编。",
    ]
    for i, c in enumerate(corrections, 1):
        out.append(f"{i}. {c}")
    out.append("")

    out.append("## 五、仍缺项（按优先级）\n")
    out.append("- **P0 仍缺**：兰坪拉玛人第二个村/年龄段实物与营盘、啦井、中排、河西材料；拉玛人馆藏实物（现有兰坪馆藏为勒墨人）；云龙黑布帕“二丈四尺/露顶/银双尖簪”原文；康熙《鹤庆府志》原书卷页与“三尖”形制/戴者族属；鹤庆松桂/六合直接形制；剑川金华日常女装与省博藏品号；《剑川县民族宗教志》正文。")
    out.append("- **P1 仍缺**：周城《杨氏启礼族谱序》原谱；喜洲村独立服饰材料（镇志正文/王柯全文）；湾桥、凤仪直接形制；《萂村》画册28套图版与玄金花1960年代原图；高子涵、杨浩来、王文铭原刊、陈万桃、张娟等全文/图版；邓川鼓钉帽/鱼尾帽实物；《白族社会历史调查》洱源西山原文；沙溪山花服与三河服饰实物/老照片；三河—九河逐项对比表；巍山/祥云/弥渡志书正文与四县实物；阿石寨村别实物；九河“12条布/册首巾/搿角子”关系；省博2020展藏品号、大理州博28套逐套名单、北服藏品页；沙坪型村籍。")
    out.append("- **P2 仍缺**：“三千/四千年前纺织”“南诏大理国定型”原始出处；《徐霞客游记》滇游日记全文检索；《张胜温画卷》高清与研究图录；Gao et al. 2026 色值表、李胤霖等2025款式图等学术全文；《云龙州志》刊年/纂者与《滇系》作者复核；康熙《鹤庆府志》原书影像。")
    out.append("")

    out.append("## 六、35 支系覆盖速查（本轮条目计数）\n")
    out.append("| 支系 ID | 支系 | 直接 | 语境 | 阴性 | 合计 | 条目 ID |")
    out.append("|---|---|---:|---:|---:|---:|---|")
    for r in branch_rows:
        out.append(f"| `{r['branch_id']}` | {r['label']} | {r['direct']} | {r['context']} | {r['negative']} | {r['total']} | {r['entry_ids'] or '—'} |")
    out.append("")
    out.append("## 七、使用边界\n")
    out.append("- 本台账只登记公开、无登录可访问页面/开放PDF/馆藏公开页；微信页面遇验证墙者只记检索索引摘要并明确标注，不绕过。")
    out.append("- 引文均为短摘录；未复制受版权保护长文；来源页面截图仅以压缩缩略图离线内嵌于 `offline-report.html`，不新增、不推送图片文件；截图本体位于 Git 忽略的 `build/atlas-branch-history-p0-shots/`。")
    out.append("- 当代记录、检索线索、志书目录均不计作历史形制硬证；民间说法只证明“地方如何讲述”；未见原书/原谱的转引均保留“转引/待核”标记。")
    path = BASE / "gaps-update.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return path


def esc(s):
    return html.escape(str(s), quote=True)


def html_report(branches):
    meta, shot_data = load_shots()
    branch_labels = {b["branch_id"]: b["label"] for b in branches}
    tiers = [t for t in TIER_ORDER if any(e["evidence_tier"] == t for e in ENTRIES)]
    priority_rows = [r for r in REVIEW if r["kind"] == "priority"]
    gaz_rows = [r for r in REVIEW if r["kind"] == "gazetteer"]
    shot_available = {k: v for k, v in shot_data.items() if v}
    referenced = sorted({e["screenshot_id"] for e in ENTRIES if e["screenshot_id"]})
    missing_shots = [s for s in referenced if s not in shot_available]

    data_json = json.dumps({
        "entries": ENTRIES,
        "review": REVIEW,
        "branches": branches,
        "stats": {
            "entries": len(ENTRIES),
            "review": len(REVIEW),
            "tiers": dict(Counter(e["evidence_tier"] for e in ENTRIES)),
            "shots": len(shot_available),
        },
    }, ensure_ascii=False, sort_keys=True).replace("</", "<\\/")
    shots_json = json.dumps(shot_available, ensure_ascii=False, sort_keys=True).replace("</", "<\\/")

    # cards
    cards = []
    for e in ENTRIES:
        b_labels = "、".join(branch_labels.get(b, b) for b in e["branch_ids"])
        search_blob = " ".join([
            e["entry_id"], e["priority"], e["title"], e["author"], e["publication"],
            e["year"], e["locator"], e["quote"], e["provable"], e["unverified"],
            e["notes"], e["evidence_tier"], e["source_type"], b_labels, e["source_url"],
        ])
        shot_html = ""
        sid = e["screenshot_id"]
        if sid and sid in shot_available:
            m = meta.get(sid, {})
            shot_html = (
                '<figure class="entry-shot">'
                f'<img alt="来源页面截图：{esc(m.get("caption", sid))}" data-shot="{esc(sid)}">'
                f'<figcaption>可核截图（离线内嵌）· {esc(sid)} · {esc(m.get("kind", ""))} · {esc(m.get("date", ""))}</figcaption>'
                '</figure>'
            )
        elif sid:
            shot_html = f'<p class="shot-missing">截图 {esc(sid)} 未在本地 build 目录找到。</p>'
        cards.append(f'''
<article class="entry" id="entry-{esc(e["entry_id"])}" data-branches="{esc(" ".join(e["branch_ids"]))}" data-tier="{esc(e["evidence_tier"])}" data-priority="{esc(e["priority"])}" data-search="{esc(search_blob)}">
  <div class="entry-head">
    <span class="eid">{esc(e["entry_id"])}</span>
    <span class="tier tier-{esc(e["evidence_tier"])}">{esc(e["evidence_tier"])}</span>
    <span class="rel">{esc({"direct":"直接","context":"语境","negative":"阴性"}.get(e["relation"], e["relation"]))}</span>
    <span class="prio">{esc(e["priority"])}</span>
  </div>
  <h3>{esc(e["title"])}</h3>
  <p class="meta"><b>作者/编者：</b>{esc(e["author"])}　<b>刊名/平台：</b>{esc(e["publication"])}　<b>年份：</b>{esc(e["year"])}</p>
  <p class="meta"><b>卷次/页码/定位：</b>{esc(e["locator"])}</p>
  <p class="meta"><b>覆盖支系：</b>{esc(b_labels)}　<b>部件：</b>{esc("、".join(e["parts"]))}</p>
  <p class="meta"><b>证据层级/类型：</b>{esc(e["evidence_tier"])} / {esc(e["source_type"])}　<b>核验状态：</b>{esc(e["verification"])}</p>
  <blockquote>{esc(e["quote"])}</blockquote>
  <p class="qtype"><b>摘录类型：</b>{esc(e["quote_type"])}</p>
  <dl class="facts">
    <dt>可证事实</dt><dd>{esc(e["provable"])}</dd>
    <dt>待证/不可推断</dt><dd>{esc(e["unverified"])}</dd>
    <dt>形制可用范围</dt><dd>{esc(e["form_scope"])}</dd>
    <dt>颜色/材料可用范围</dt><dd>{esc(e["color_scope"])}</dd>
    <dt>出处 URL（纯文本）</dt><dd class="url">{esc(e["source_url"])}</dd>
    <dt>备注</dt><dd>{esc(e["notes"])}</dd>
  </dl>
  {shot_html}
</article>''')

    priority_html = []
    for r in priority_rows:
        priority_html.append(
            f'<tr><td>{esc(r["review_id"])}</td><td>{esc(r["priority"])}</td><td>{esc(r["target"])}</td>'
            f'<td><span class="status">{esc(r["status"])}</span></td><td>{esc(r["result"])}</td>'
            f'<td>{esc(r["evidence_entries"].replace("|"," / "))}</td><td>{esc(r["remaining"])}</td></tr>'
        )
    gaz_html = []
    for r in gaz_rows:
        gaz_html.append(
            f'<tr><td>{esc(r["review_id"])}</td><td>{esc(r["target"])}</td><td>{esc(r["status"])}</td>'
            f'<td>{esc(r["result"])}</td><td>{esc(r["remaining"])}</td></tr>'
        )
    gallery = []
    for sid in referenced:
        if sid not in shot_available:
            continue
        m = meta.get(sid, {})
        gallery.append(
            f'<figure class="gallery-item" id="shot-{esc(sid)}">'
            f'<img alt="{esc(m.get("caption", sid))}" data-shot="{esc(sid)}">'
            f'<figcaption><b>{esc(sid)}</b>｜{esc(m.get("kind",""))}｜{esc(m.get("date",""))}<br>{esc(m.get("caption",""))}<br><span class="url">{esc(m.get("url",""))}</span></figcaption></figure>'
        )

    tier_opts = '<option value="">全部证据层级</option>' + "".join(f'<option value="{esc(t)}">{esc(t)}</option>' for t in tiers)
    branch_opts = '<option value="">全部支系</option>' + "".join(
        f'<option value="{esc(b["branch_id"])}">{esc(b["label"])}（{esc(b["branch_id"])}）</option>' for b in branches
    )

    html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>白族服饰史料 P0/P1 补缺与旧志对校（atlas-branch-history-p0）</title>
<style>
:root{{--ink:#1c1a17;--muted:#5c5750;--paper:#f7f4ee;--card:#fffdf8;--line:#d8d0c3;--accent:#7a2e1d;--accent2:#2f5d50;}}
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0}}
body{{background:var(--paper);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC",sans-serif;line-height:1.65;font-size:15px}}
header{{background:#231f1a;color:#f7f4ee;padding:28px 20px 22px}}
header .wrap,main{{max-width:1240px;margin:0 auto;padding:0 18px}}
header h1{{margin:0 0 6px;font-size:24px;letter-spacing:.5px}}
header p{{margin:4px 0;color:#d9d1c4;font-size:13px}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}}
.chip{{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.25);padding:3px 9px;border-radius:999px;font-size:12px}}
nav.anchors{{margin-top:12px;font-size:12px}}
nav.anchors a{{color:#f0d7b8;margin-right:12px;text-decoration:none;border-bottom:1px dashed #f0d7b8}}
main{{padding:20px 18px 60px}}
section{{margin:22px 0}}
h2{{font-size:19px;margin:0 0 10px;border-left:5px solid var(--accent);padding-left:10px}}
h3{{font-size:16px;margin:0 0 6px}}
.panel{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}}
ul.tight{{margin:6px 0 0;padding-left:20px}}
ul.tight li{{margin:5px 0}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;background:var(--card)}}
th,td{{border:1px solid var(--line);padding:6px 7px;vertical-align:top;text-align:left;word-break:break-word}}
th{{background:#efe9dd;position:sticky;top:0}}
.table-wrap{{overflow-x:auto;border:1px solid var(--line);border-radius:8px}}
.status{{display:inline-block;background:#efe4ce;border:1px solid #cfb98f;border-radius:6px;padding:1px 6px;font-size:12px;white-space:nowrap}}
.controls{{position:sticky;top:0;z-index:5;background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:10px 12px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:12px;box-shadow:0 2px 8px rgba(0,0,0,.04)}}
.controls input,.controls select{{font:inherit;font-size:13px;padding:6px 8px;border:1px solid #bfb6a7;border-radius:7px;background:#fff;color:var(--ink);max-width:100%}}
.controls input{{flex:1 1 220px;min-width:0}}
.controls button{{font:inherit;font-size:13px;padding:6px 12px;border:1px solid var(--accent);background:var(--accent);color:#fff;border-radius:7px;cursor:pointer}}
#visible-count{{font-size:12.5px;color:var(--muted);margin-left:auto;white-space:nowrap}}
.entry{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin:12px 0;scroll-margin-top:80px}}
.entry[hidden]{{display:none}}
.entry-head{{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:4px}}
.eid{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-weight:700;font-size:12.5px;color:var(--accent)}}
.tier{{font-size:11.5px;padding:1px 7px;border-radius:999px;background:#e7e1d6;border:1px solid #c8bfb0}}
.tier-史料{{background:#f3e1cf}}.tier-志书{{background:#e8e0c8}}.tier-学术{{background:#dfe8dc}}.tier-馆藏{{background:#e1e5ef}}.tier-民间说法{{background:#f0e1e8}}.tier-当代记录{{background:#ece8e0}}.tier-检索线索{{background:#f3ecd4}}.tier-志书目录{{background:#eee6d6}}
.rel,.prio{{font-size:11.5px;color:var(--muted)}}
.meta{{margin:2px 0;font-size:12.5px;color:#332f2a;overflow-wrap:anywhere}}
blockquote{{margin:8px 0 4px;padding:8px 12px;border-left:4px solid var(--accent2);background:#f3f0e8;font-size:13.5px;overflow-wrap:anywhere}}
.qtype{{font-size:12px;color:var(--muted);margin:2px 0 6px}}
dl.facts{{display:grid;grid-template-columns:160px 1fr;gap:4px 10px;margin:6px 0 0;font-size:12.5px}}
dl.facts dt{{font-weight:700;color:#4c463e}}
dl.facts dd{{margin:0;overflow-wrap:anywhere}}
.url{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;color:#3b4e63;word-break:break-all}}
.entry-shot{{margin:10px 0 0;border-top:1px dashed var(--line);padding-top:8px}}
.entry-shot img,.gallery-item img{{display:block;width:100%;max-width:820px;height:auto;border:1px solid var(--line);border-radius:6px;background:#fff}}
figcaption{{font-size:11.5px;color:var(--muted);margin-top:4px;overflow-wrap:anywhere}}
.gallery{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}}
.gallery-item{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px;margin:0}}
.shot-missing{{color:#9b2c1c;font-size:12px}}
footer{{color:var(--muted);font-size:12px;border-top:1px solid var(--line);margin-top:26px;padding-top:12px}}
@media (max-width:640px){{
  header h1{{font-size:20px}}
  dl.facts{{grid-template-columns:1fr}}
  dl.facts dt{{margin-top:4px}}
  .panel{{padding:12px}}
  main{{padding:14px 12px 48px}}
}}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <h1>白族服饰史料 P0/P1 专项补缺与旧志对校</h1>
    <p>独立交付目录：<code>docs/atlas-branch-history-p0/</code>　｜　不改动 <code>docs/atlas-branch-history/</code> 旧账　｜　仅公开、无登录可核来源</p>
    <div class="chips">
      <span class="chip">条目 {len(ENTRIES)}</span>
      <span class="chip">复核 {len(REVIEW)} 行（21 项 + 对校 14）</span>
      <span class="chip">截图 {len(shot_available)} 张（离线内嵌、压缩）</span>
      <span class="chip">外链 0 / 外部资源 0</span>
      <span class="chip">无独立图片文件推送</span>
    </div>
    <nav class="anchors"><a href="#findings">核心结论</a><a href="#priority">21 项进度</a><a href="#gazetteer">旧志对校</a><a href="#entries">条目台账</a><a href="#shots">截图索引</a><a href="#method">口径与边界</a></nav>
  </div>
</header>
<main>
<section id="findings" class="panel">
  <h2>核心结论（先看这里）</h2>
  <ul class="tight">
    <li><b>P0-1 兰坪拉玛人</b>：从“只有摘要”推进到<b>全文</b>——赵佳敏文详记石登乡女装黑/藏蓝/天蓝三主色、白鸡心领衬衣、上黑下藏蓝襟衣后长前短、黑裤外加及膝百褶围裙（上黑纱下天蓝粗布）、蓝白小腰带；男装三分年龄段、黑布包头→湖蓝八角帽。但仅石登一个点，且云南民族博物馆兰坪馆藏标“勒墨人”而非“拉玛人”。</li>
    <li><b>P0-2 云龙黑布帕</b>：<b>负面结论</b>。旧引 E-L010 原页404，其摘记实为“关坪”；公开检索、康熙《云龙州志》卷五均无“二丈四尺/未婚不露顶/婚后露顶/银双尖簪”原文；公开材料只有云龙山地白族通层（黑/白棉线大包头绕绿带）与太邑“一丈二尺”黑布包头。建议撤回构件卡该字段或降为未证。</li>
    <li><b>P0-3 剑川金华</b>：2020 省博展“剑川金华白族新娘服”从仅标题补到完整描述：黑色包头、青色右衽衬衫、黑蓝拼接比甲、纯白长方形羊皮披毡、深色长裤、浅蓝镶边挑花大围腰、千层底圆口绣花鞋；仍无藏品号，且兔耳帽属三河/剑川未婚少女，不能混作金华新娘黑包头。</li>
    <li><b>P0-4 鹤庆三尖帽</b>：三条转引互证——《古今图书集成》职方典第1499卷引《府志》“妇帽三尖，帽以布为之……知府周赞曲为化导，易以簪髻……剑川州亦同”；同卷公署考“礼宾亭……明嘉靖四十五年，知府周赞建”坐实周赞嘉靖年间知府；《滇系》卷四十另存歌谣“我周公变夷风，易簪髻，去布幪”；道光《云南通志稿》卷三十再引“妇帽三尖”。康熙《鹤庆府志》原书仍未获；松桂/六合仍缺直接形制。</li>
    <li><b>P1-1 周城扎染年代分层</b>：《杨氏启礼族谱序》转引句（中国丝绸博物馆2019）＋金少萍2003开放PDF全文（扎染约始于明末清初、族谱序称“清朝道光年间”、明代纺织已闻名、民国二十年以后300多户染坊、德信和等6商号）＋民国《大理县志稿》卷六原句“周城至阁洞榜皆男耕女织”。原谱未见。</li>
    <li><b>P1-2 南诏舞衣</b>：《新唐书·南诏传》/《玉海》“唐南诏奉圣乐”原文只记贞元十六年乐舞服饰“绛裙襦、黑头囊、裙襦画鸟兽草木，文以八采杂华”，<b>无“扎染”</b>，且“杂华”非“杂革”；“风花雪月”最早文本仍未找到，2020省博官方藏品页可作当前可核文本。</li>
    <li><b>P1-11 馆藏总目</b>：省博2020展7支（周城/上关/腊坪/甸南/金华/宾川/海东）全部补到完整描述（另绕三灵/大理坝区/新郎共9组）；省博官网白族女子套装页有厘米规格；大理州博28套获地域构成（州内6县市+州外4州市）但无逐套清单；2022红河巡展记“30套/130余件套”；藏品号、逐套总目仍缺。</li>
    <li><b>旧志对校共14条</b>，纠错9处（见下表与 <code>gaps-update.md</code>）：如“服色略摹于汉”应为“略本于汉”且系郭松年《大理行记》引文；“悉从家礼，不同土习”属云南府非大理府；《邓川州志》无“冥衣用布千余匹”；“镶边衣”属白民条；“阁洞榜”非“阁洞塝”。</li>
  </ul>
</section>

<section id="priority">
  <h2>21 项优先清单：补缺状态</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>编号</th><th>优先级</th><th>目标</th><th>状态</th><th>结论</th><th>证据条目</th><th>仍缺项</th></tr></thead>
    <tbody>{''.join(priority_html)}</tbody>
  </table></div>
</section>

<section id="gazetteer">
  <h2>旧志与史料对校（G-01–G-14）</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>编号</th><th>对校对象</th><th>结果</th><th>说明</th><th>仍待</th></tr></thead>
    <tbody>{''.join(gaz_html)}</tbody>
  </table></div>
</section>

<section id="entries">
  <h2>条目台账（{len(ENTRIES)} 条）</h2>
  <div class="controls">
    <input id="q" type="search" placeholder="搜索标题、作者、地名、部件、摘录、URL……（如：凤凰帽 / 黑布帕 / 二丈四尺 / 金少萍）" autocomplete="off">
    <select id="tier" aria-label="证据层级">{tier_opts}</select>
    <select id="branch" aria-label="支系">{branch_opts}</select>
    <button id="reset" type="button">重置</button>
    <span id="visible-count">显示 {len(ENTRIES)} / {len(ENTRIES)} 条</span>
  </div>
  <div id="entries-list">{''.join(cards)}</div>
  <p id="empty" hidden class="panel">没有匹配的条目，请调整搜索或筛选。</p>
</section>

<section id="shots">
  <h2>可核截图索引（离线内嵌；仅压缩缩略图，无外部图片文件）</h2>
  <p class="qtype">共 {len(shot_available)} 张来源页面/PDF页截图，均为 2026-12-20 采集或渲染；JPEG 长边 800px 压缩后以 data URI 内嵌本页。原始 PNG 与截图生成脚本说明见 <code>scripts/</code>，原图仅存 Git 忽略的 <code>build/</code>，不推送图片。</p>
  <div class="gallery">{''.join(gallery)}</div>
</section>

<section id="method" class="panel">
  <h2>口径、证据层级与边界</h2>
  <ul class="tight">
    <li><b>证据层级</b>：史料（传世文献/图志引文）、志书（通志/府州县志）、学术（论文/学位论文/教材）、馆藏（馆藏卡/展签/展览报道）、民间说法（传说/口述）；另设当代记录、检索线索、志书目录三个非历史硬证层。</li>
    <li><b>可证 vs 待证</b>：每条明确“可证事实”“待证/不可推断”“形制可用范围”“颜色/材料可用范围”；转引未见原书/原谱者标注“转引”，摘要/目录/检索索引不补写未读内容。</li>
    <li><b>访问边界</b>：只使用公开无登录页面、开放PDF、公开馆藏页；遇微信验证墙、付费墙、站点TLS/超时即止，不绕过、不联系机构。截图仅作版式/原文核对，不替代原书/实物。</li>
    <li><b>截图与图片</b>：来源页面截图以离线内嵌缩略图保存于本单文件 HTML；未新增或推送任何独立图片文件到仓库或远端。</li>
    <li><b>旧账不改</b>：<code>docs/atlas-branch-history/</code> 原文件未改动；本目录只读参照其支系表、既有索引与 atlas-collection 各轮 literature.csv。</li>
  </ul>
</section>

<footer>
  <p>atlas-branch-history-p0 · 构建脚本：<code>scripts/build.py</code> · 校验：<code>scripts/verify.py</code> · 断网双视口验收：<code>scripts/run_offline_qa.sh</code> · 本页为单文件离线研究页，无外链/外部字体/外部脚本/网络请求。</p>
</footer>
</main>
<script id="ledger-data" type="application/json">{data_json}</script>
<script id="shots-data" type="application/json">{shots_json}</script>
<script>
(function(){{
  var DATA = JSON.parse(document.getElementById('ledger-data').textContent.split('\\\\/').join('/'));
  var SHOTS = JSON.parse(document.getElementById('shots-data').textContent.split('\\\\/').join('/'));
  document.querySelectorAll('[data-shot]').forEach(function(el){{
    var id = el.getAttribute('data-shot');
    var img = el.tagName === 'IMG' ? el : el.querySelector('img');
    if (img && SHOTS[id]) {{ img.src = SHOTS[id]; }}
  }});
  var q = document.getElementById('q');
  var tier = document.getElementById('tier');
  var branch = document.getElementById('branch');
  var reset = document.getElementById('reset');
  var countEl = document.getElementById('visible-count');
  var empty = document.getElementById('empty');
  var cards = Array.prototype.slice.call(document.querySelectorAll('.entry'));
  function apply(){{
    var term = (q.value || '').trim().toLowerCase();
    var t = tier.value, b = branch.value, n = 0;
    cards.forEach(function(c){{
      var ok = true;
      if (t && c.getAttribute('data-tier') !== t) ok = false;
      if (b && (c.getAttribute('data-branches') || '').split(' ').indexOf(b) === -1) ok = false;
      if (term && (c.getAttribute('data-search') || '').toLowerCase().indexOf(term) === -1) ok = false;
      c.hidden = !ok;
      if (ok) n++;
    }});
    countEl.textContent = '显示 ' + n + ' / ' + cards.length + ' 条';
    empty.hidden = n !== 0;
  }}
  q.addEventListener('input', apply);
  tier.addEventListener('input', apply);
  tier.addEventListener('change', apply);
  branch.addEventListener('input', apply);
  branch.addEventListener('change', apply);
  reset.addEventListener('click', function(){{ q.value=''; tier.value=''; branch.value=''; apply(); }});
  if (location.hash && location.hash.indexOf('#entry-') === 0) {{
    var el = document.querySelector(location.hash);
    if (el) el.scrollIntoView({{block:'start'}});
  }}
  apply();
}})();
</script>
</body>
</html>
'''
    path = BASE / "offline-report.html"
    path.write_text(html_doc, encoding="utf-8")
    return path, missing_shots


def manifest(paths, stats):
    files = []
    for p in paths:
        p = Path(p)
        b = p.read_bytes()
        files.append({
            "file": p.name,
            "bytes": len(b),
            "sha256": hashlib.sha256(b).hexdigest(),
        })
    data = {
        "project": "docs/atlas-branch-history-p0",
        "built_for": "P0/P1 专项补缺与旧志原书对校",
        "files": files,
        "stats": stats,
        "note": "offline-report.html 内嵌压缩截图（data URI），不新增独立图片文件；build-manifest.json 不列入自身哈希。",
    }
    path = BASE / "build-manifest.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def main():
    branches = read_branches()
    lit = write_literature_tsv()
    rev = write_review_csv()
    gaps = write_gaps_md(branches)
    rep, missing = html_report(branches)
    stats = {
        "entries": len(ENTRIES),
        "review_rows": len(REVIEW),
        "priority_rows": sum(1 for r in REVIEW if r["kind"] == "priority"),
        "gazetteer_rows": sum(1 for r in REVIEW if r["kind"] == "gazetteer"),
        "tiers": dict(Counter(e["evidence_tier"] for e in ENTRIES)),
        "relations": dict(Counter(e["relation"] for e in ENTRIES)),
        "branches_covered": sum(1 for r in branch_coverage(branches) if r["total"] > 0),
        "branches_total": len(branches),
        "shots_embedded": len({e["screenshot_id"] for e in ENTRIES if e["screenshot_id"]} - set(missing)),
        "missing_shots": missing,
    }
    man = manifest([lit, rev, gaps, rep], stats)
    print("built:", lit.name, rev.name, gaps.name, rep.name, man.name)
    print("stats:", json.dumps(stats, ensure_ascii=False, sort_keys=True))
    if missing:
        print("WARN missing shots:", ", ".join(missing), file=sys.stderr)


if __name__ == "__main__":
    main()
