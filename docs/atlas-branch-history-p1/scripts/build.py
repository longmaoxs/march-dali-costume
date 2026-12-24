#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建 docs/atlas-branch-history-p1 的全部派生产物。

在 docs/atlas-branch-history-p1 目录执行：
    python3 scripts/build.py

读取：data/entries.py, data/review.py, data/shots.py, data/branches.tsv
以及（Git 忽略）build/atlas-branch-history-p1-shots/jpg/*.jpg
写出：literature.tsv, review.csv, gaps-update.md, offline-report.html, build-manifest.json
离线单文件不引用任何外部资源；可核截图以 data:image/jpeg;base64 内嵌。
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
SHOT_JPG_DIR = WORKSPACE / "build" / "atlas-branch-history-p1-shots" / "jpg"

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


COMPARISON_ROWS = [
    ("头巾/包头", "多层头巾（剑川三河、丽江九河同列）；少幼女童单层红线兔耳形，青少年双层红线环扎翻披，婚后8-10+层，老年3-5层黑线挑花（大理市政府2017）。三河少女：多层布扎兔耳形包头，外缠玫瑰红毛线（州政府2026/p0 BHP0-046）。", "同列多层头巾；婚否/年龄分层同上（大理市政府2017）。九河具体包头层数/缠法未见文字。", "同源依据：大理市政府2017；三河细节：州政府2026；冲突：最上层蓝挑白花（大理市政府）vs 黑挑白花（红河州博2022，索引）。", "颜色冲突待核，暂不择一。"),
    ("上衣/里衣", "淡蓝右衽长袖衣（前短后长至臀下）；红色右衽领褂（黑金绒滚边，前短后长）；黑袖箍两圈、袖口淡蓝（州政府2026/p0 BHP0-046）。", "长袖里衣、带衣尾的短袖里衣（丽江网2026/p0 BHP0-072）。", "共同：里衣前短后长带衣尾；差异：三河有明确袖箍/配色记录，九河仅部件名。", "均缺实物/量体。"),
    ("领褂/坎肩", "红色右衽领褂，黑金绒滚边，领口/衽边黑绒滚边（州政府2026）。", "白语称“妣袈”的坎肩（丽江网2026）；另记领褂多为氆氇、袖脚镶花边（中国文物网2011）。", "共同：外穿坎肩/领褂；差异：九河氆氇领褂为地方材质特征；三河为红领褂+黑绒滚边。", "白语“衣子比袈”与“妣袈”对应待核。"),
    ("方巾/挂巾", "右衽大襟挂三块挑花方巾和绣花方巾（州政府2026）。", "挑花绒边方巾（丽江网2026）。", "共同：挑花方巾；差异：三河“三块”、九河“绒边”；数量/尺寸未详。", "需实物对照。"),
    ("围腰/飘带", "黑围腰蓝镶边，两侧淡蓝布装饰；双扁矛形挑花飘带（一蓝一黑），腰前蓝挑花/腰后黑挑花，另2米蓝布带（州政府2026）。", "围腰+蓝底白线挑花飘带（丽江网2026）。", "共同：围腰+挑花飘带；大理市政府2017：飘带带端扁矛形，青少年白/蓝，中老年黑/蓝，白线挑花，带端绣蝴蝶。", "三河双飘带明确；九河仅蓝底白线；均无尺寸。"),
    ("下装", "灰色或黑色长裤（州政府2026）。", "蓝色长裤（丽江网2026）。", "共同：长裤；颜色记录不同（灰/黑 vs 蓝）。", "现代记录，同一年代不明。"),
    ("背披", "白色七星羊皮褂（州政府2026）。", "背有七星图案的轻软羊皮（中国文物网2011）；大理州博2019丽江展并提“丽江九河和大理三河……身后背的披心戴月”。", "共同：七星羊皮/披心戴月；大理州博明确两者同源互鉴。", "形制/尺寸/七星排列未测。"),
    ("鞋", "布条自编前有绣球的凉鞋或胶底绣花鞋（州政府2026）。", "多色布条编织的凉鞋或绣花鞋（丽江网2026）。", "共同：布条凉鞋/绣花鞋；大理市政府2017：船型绣鞋（海东/下关山区/洱源）、圆口绣鞋、绣花凉鞋（鞋头钉球）。", "三河“前有绣球”与九河未记。"),
    ("文献/传承", "《剑川县民族宗教志》（2003）卷四第四章第二节服饰（目录）；州政府2026；红河州博2022展文；省博2020展剑川金华/三河展品。", "张娟2012硕士论文（丽江/散杂居，目录）；丽江网2026（王四和，龙应村，市级非遗；王志先，中和村）；中国文物网2011。", "共同：已有多条现代记录；均无馆藏实物/档案。", "三河—九河同源结论目前仅有“多层头巾同列”与“披心戴月”两条直接文本。"),
    ("沙溪山花服（附）", "沙溪米子坪婚服：相传茶马古道赶马人赠山花姑娘定情物；红、白两色为主；围腰/飘带/袖口刺绣简洁明快；帽饰白语“等尖等”（两块鱼形布缝合，又称鱼尾帽/凤凰帽，两头两对钢丝绒球）；另一文称“等及等”，帽上银铃。", "—（沙溪为剑川支系，不在九河列）", "p0 BHP0-050/052；本轮 BHP1-039 补银铃细节；搜狐2016展演分类列“沙溪米子坪山花服”（p0）。", "仍无馆藏实物/村别旧照/尺寸，仅文字+传说+展演报道。"),
]


def write_gaps_md(branches):
    tier_counts = Counter(e["evidence_tier"] for e in ENTRIES)
    rel_counts = Counter(e["relation"] for e in ENTRIES)
    branch_rows = branch_coverage(branches)
    covered = [r for r in branch_rows if r["total"] > 0]
    direct_covered = [r for r in branch_rows if r["direct"] > 0]
    prio = [r for r in REVIEW if r["kind"] == "priority"]
    gaz = [r for r in REVIEW if r["kind"] == "gazetteer"]
    rech = [r for r in REVIEW if r["kind"] == "recheck"]

    out = []
    out.append("# 缺口更新、原书对校与差异记录（atlas-branch-history-p1）\n")
    out.append("本文件由 `scripts/build.py` 从 `data/entries.py`、`data/review.py`、`data/branches.tsv` 生成；与 `literature.tsv`、`review.csv` 同源。本轮只补 `docs/atlas-branch-history-p0` 仍缺项，不重复其已完成检索，不改旧账。\n")
    out.append("## 一、本轮补缺总览\n")
    out.append(f"- 新增条目：**{len(ENTRIES)}** 条（直接 {rel_counts['direct']}、语境 {rel_counts['context']}、阴性 {rel_counts['negative']}）。")
    out.append("- 证据层级分布：" + "；".join(f"{t} {tier_counts.get(t,0)}" for t in TIER_ORDER if tier_counts.get(t, 0)) + "。")
    out.append(f"- 覆盖支系：**{len(covered)} / {len(branch_rows)}** 有任一条目；**{len(direct_covered)}** 有直接落点；未覆盖：" + ("、".join(f"`{r['branch_id']}`（{r['label']}）" for r in branch_rows if r["total"] == 0) or "无") + "。")
    out.append(f"- 复核记录：**{len(REVIEW)}** 行 = 9 项定向追查（P0 3 / P1 6）+ 旧志/史料对校 6 条（G-15–G-20）+ 待核/差异 2 条（G-21–G-22）。")
    out.append(f"- 离线内嵌可核截图：**{len(SHOTS)}** 张（含康熙《鹤庆府志》原刻影印3叶、官方/馆方网页截图、桂林博物馆展板原图）。\n")

    out.append("## 二、9 项定向追查：状态与结论\n")
    out.append("| 编号 | 优先级 | 目标 | 状态 | 结论（摘要） | 证据条目 | 仍缺项 |")
    out.append("|---|---|---|---|---|---|---|")
    for r in prio:
        out.append("| {} | {} | {} | {} | {} | {} | {} |".format(
            r["review_id"], r["priority"], r["target"].replace("|", "／"),
            r["status"], r["result"].replace("|", "／"), r["evidence_entries"].replace("|", " / "),
            r["remaining"].replace("|", "／")))
    out.append("")

    out.append("## 三、旧志与史料对校（G-15–G-20）\n")
    out.append("| 编号 | 对校对象 | 结果 | 说明 | 证据条目 | 仍待 |")
    out.append("|---|---|---|---|---|---|")
    for r in gaz:
        out.append("| {} | {} | {} | {} | {} | {} |".format(
            r["review_id"], r["target"].replace("|", "／"), r["status"],
            r["result"].replace("|", "／"), r["evidence_entries"].replace("|", " / "),
            r["remaining"].replace("|", "／")))
    out.append("")

    out.append("## 四、待核/差异记录（G-21–G-22）\n")
    out.append("| 编号 | 对象 | 状态 | 说明 | 证据条目 | 仍待 |")
    out.append("|---|---|---|---|---|---|")
    for r in rech:
        out.append("| {} | {} | {} | {} | {} | {} |".format(
            r["review_id"], r["target"].replace("|", "／"), r["status"],
            r["result"].replace("|", "／"), r["evidence_entries"].replace("|", " / "),
            r["remaining"].replace("|", "／")))
    out.append("")

    out.append("## 五、三河—九河逐项对比（新交付；文本对照，非实物实测）\n")
    out.append("说明：本表只汇总公开可核文本；三河以大理州政府2026（p0 BHP0-046）、红河州博2022（BHP1-029）、大理市政府2017（BHP1-030/031）为主；九河以丽江网2026（p0 BHP0-072）、中国文物网2011（BHP1-023）、大理州博2019丽江展（p0 BHP0-036）、大理市政府2017（BHP1-030/031）为主。两村均未获馆藏实物/量体，故本表是“文献—结构对照”，不能替代田野实测。\n")
    out.append("| 部件/维度 | 三河（剑川） | 九河（丽江） | 证据/层级 | 备注 |")
    out.append("|---|---|---|---|---|")
    for row in COMPARISON_ROWS:
        out.append("| " + " | ".join(x.replace("|", "／") for x in row) + " |")
    out.append("")

    out.append("## 六、本轮主要纠错、新认知与差异（相对 p0）\n")
    corrections = [
        "**康熙《鹤庆府志》原刻已获**：卷十一《风俗》（彝俗附）葉二原文“婦帽三尖（帽以布為之，殊非服飾。知府周贊曲為化導，易以簪髻）”；卷端“風俗 彝俗附”、卷首佟镇康熙五十三年序、《续云南通志稿》卷168提要互证。原刻该叶无《古今图书集成》所引“以上，此军民风俗也。剑川州亦同”句，引用须区分原刻与类书引文。",
        "**剑川“衣同汉制”来源限定**：见嘉庆重修一统志/四库本《大清一统志》丽江府·剑川州风俗引《明通志》/《旧郡志》，不是康熙《剑川州志》原书；“衣同汉制”是概括他述，无具体形制/色制。",
        "**巍山“青布蒙首”族属限定**：道光《云南通志稿》卷30蒙化直隶厅条与《古今图书集成》第1508卷均作“山谷群夷，男妇以青布蒙首，体掩羊皮”，未分白/彝，不能移作巍山白族独有服饰。",
        "**祥云旧志与图版**：道光通志稿云南县条“荞和你三甸，汉僰相兼，务简约”只证汉僰共居与简约，无具体服色；《祥云县民族宗教志》（2007）图片目录新增白族服饰/头饰/童服图版9项（袵襟衣服、绣花围腰、少女勒箍帽、妇女头饰、绣花鞋等），正文付费未读。",
        "**喜洲旧志阴性**：道光通志稿太和县条无一字及服饰/喜洲；《喜洲镇志》（2005）白族服饰节仍付费未读；喜洲仍无独立服饰条目。",
        "**弥渡无独立旧志服饰条**：道光通志稿将弥渡/白崖附于赵州条（p0 BHP0-006已录），本轮无可新增正文。",
        "**云龙黑布帕仍无公开原文**：旧引 E-L010/S010 网易2026-01-13原页复核仍404，索引仅关坪黑底艳色绣花；桂林博物馆2017展“云龙关坪白族少女服饰”实物照片（黑宽大包头+粉花/白流苏+白羊皮）与2026州政府“黑色菱形大包头+串珠/洋红缨须+白羊皮褂”互证，但均无“二丈四尺/露顶/银双尖簪”；《云龙县志》（1992）有白族风俗习惯节（付费未读）。建议仍撤回/降未证旧卡字段。",
        "**兰坪第二村未达**：大理大学民族艺术馆2019-12-02兰坪拉玛人服饰田野（索引）补“新布/老布、两家人做衣、女袖上下两节异色/下袖深色作袖套、男装按年龄”，但村名未见于索引；维西维登“喜鹊花”为跨县对照；清《滇中琐记》/《云南备征志》“男女衣服之饰，杂用古宗么些之制”；云南民族博物馆怒江边白族女服（麻布+怒族麻织+傈僳几何纹）未标支系。",
        "**馆藏藏品号/逐套总目仍缺，数量口径不一**：省博2020展7支仍无藏品号；省博官网《白族女子套装》《白族绣花背被》有规格无藏品号；大理州博巡展数量65（2019丽江）/70余（2019鄂州）/30（2022红河；另说130余件套）/28（2023展演）/26+82（2025保定、廊坊）/109（2026凌家滩）/98（2026阜阳索引）不一；北服馆藏页仍404，但获白族钱纹背扇藏品号 MFB002612。",
        "**凤凰帽/邓川文本层推进**：CNKI工具书《中国民俗文化大观·上》“鸽子尾与凤凰帽”条目（334字，两瓣鱼尾形帽帮、帽后檐二寸翘尾、帽前檐正中银边红花帽花+白银绿玉饰器、白衣/粉蓝上衣+黑红丝绒背心+过膝短裤+绣饰围腰、未婚戴婚后改红毛线圆帽）；洱源县政府《图说洱源·凤凰帽》（两片鱼尾形帽帮、后沿翘起、银饰玉珠/绣花、原名鱼尾帽、别名凤冠帽/姑姑帽/底弟帽/鼓钉帽、凤羽羽化说）；云南民族博物馆藏白族凤凰帽（索引，凤羽/邓川一带未婚，白语鼎吉顶，后翘约8cm，鼓钉/绣花）；中国文物网2011明确邓川未婚鼓钉帽/鱼尾帽、青年也戴鼓钉帽；杨盈川2025邓川/右所色彩明丽；邻近江尾女服（云南省博藏，2020北京展）。邓川征集地实物/藏品号仍无。",
        "**多层头巾颜色冲突**：大理市政府2017“最上边一层定为蓝色，挑制白花” vs 红河州博2022展文（微信索引）“最上边一层定为黑色，挑制白花”；两处公开相反，对比表并列，不择一写入形制参数。",
        "**沙溪山花服仍仅文字**：补“等及等”鱼形帽+帽上银铃细节（BHP1-039），仍无实物/馆藏/旧照。",
    ]
    for i, c in enumerate(corrections, 1):
        out.append(f"{i}. {c}")
    out.append("")

    out.append("## 七、仍缺项（按优先级）\n")
    out.append("- **P0 仍缺**：兰坪第二村（营盘/啦井/中排/河西）具体村名、实物照片与拉玛人馆藏藏品号；云龙黑布帕“二丈四尺/未嫁不露顶/结婚露顶/红绳分盘/黑网布套/银双尖簪挂彩珠”原文与云龙文化馆/大理州博藏品；康熙《鹤庆府志》“三尖”具体形制/戴者族属与周赞系年；鹤庆松桂/六合直接形制；剑川金华日常女装/省博藏品号；《剑川县民族宗教志》正文。")
    out.append("- **P1 仍缺**：省博2020展7支藏品号与大理州博逐套总目（28/26/30/65/70余/109口径待馆方目录）；喜洲镇志正文、弥渡县志正文、祥云志图版与正文、巍山县志正文；邓川/右所村别实物/老照片与藏品号；高子涵2020、杨浩来2012、韵红1999全文；沙溪米子坪山花服实物/旧照；三河—九河实物/量体与最上层颜色冲突；北服馆藏页恢复；凤凰帽与鱼尾帽/鼓钉帽同物异名关系；白语“鼎吉顶”语言学记音。")
    out.append("- **P2 仍缺**：韵红1999《民族工作》正文；BIFT MFB002612 年代/尺寸/征集地；云南民族博物馆凤凰帽与怒江白族女服藏品号/支系；江尾女服藏品号/年代；洱源县民族宗教志邓川头饰图版；《云龙县志》正文；《喜洲镇志》图版。")
    out.append("")

    out.append("## 八、35 支系覆盖速查（本轮条目计数）\n")
    out.append("| 支系 ID | 支系 | 直接 | 语境 | 阴性 | 合计 | 条目 ID |")
    out.append("|---|---|---:|---:|---:|---:|---|")
    for r in branch_rows:
        out.append(f"| `{r['branch_id']}` | {r['label']} | {r['direct']} | {r['context']} | {r['negative']} | {r['total']} | {r['entry_ids'] or '—'} |")
    out.append("")

    out.append("## 九、相对 p0 的差异与边界\n")
    out.append("- **新增原刻**：p0 三尖帽仅类书/通志转引，本轮获康熙原刻卷十一影印（BHP1-001–004）并厘清“剑川州亦同”句的层累。")
    out.append("- **新增旧志**：剑川一统志“衣同汉制”、祥云云南县条、巍山蒙化厅“青布蒙首”、喜洲太和县阴性、祥云志图版目、云龙县志目录（BHP1-005–011）。")
    out.append("- **新增实物/馆藏图**：桂林博物馆2017展“云龙关坪白族少女服饰”等展板原图（BHP1-016/017）；北服藏品号 MFB002612（索引）；省博绣花背被规格（无藏品号）。")
    out.append("- **新增文本**：凤凰帽工具书条目、洱源县政府图文、中国文物网邓川/九河/阿石寨/鹤庆文、杨盈川色彩分区、大理市政府多层头巾/飘带/绣鞋/童帽条目、清《滇中琐记》那马条。")
    out.append("- **仍守边界**：只公开无登录来源；微信验证墙/付费墙/404/TLS 失败即止，不绕过、不联系机构；不复制受版权保护长文；截图仅压缩缩略图以 data URI 内嵌，不新增/不推送独立图片文件；不改 `docs/atlas-branch-history/` 与 p0 旧账。")
    out.append("- 当代记录、检索线索、志书目录不计历史形制硬证；民间说法只证明“地方如何讲述”；索引摘要不补写未读全文。")
    out.append("")
    path = BASE / "gaps-update.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return path


def esc(s):
    return html.escape(str(s), quote=True)


def html_report(branches):
    meta, shot_data = load_shots()
    branch_labels = {b["branch_id"]: b["label"] for b in branches}
    tiers = [t for t in TIER_ORDER if any(e["evidence_tier"] == t for e in ENTRIES)]
    prio = [r for r in REVIEW if r["kind"] == "priority"]
    gaz = [r for r in REVIEW if r["kind"] == "gazetteer"]
    rech = [r for r in REVIEW if r["kind"] == "recheck"]
    shot_available = {k: v for k, v in shot_data.items() if v}
    missing_shots = [s["id"] for s in SHOTS if s["id"] not in shot_available]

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
                f'<img alt="可核截图：{esc(m.get("caption", sid))}" data-shot="{esc(sid)}">'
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

    def row_html(r, kind):
        if kind == "priority":
            return (
                f'<tr><td>{esc(r["review_id"])}</td><td>{esc(r["priority"])}</td><td>{esc(r["target"])}</td>'
                f'<td><span class="status">{esc(r["status"])}</span></td><td>{esc(r["result"])}</td>'
                f'<td>{esc(r["evidence_entries"].replace("|"," / "))}</td><td>{esc(r["remaining"])}</td></tr>'
            )
        return (
            f'<tr><td>{esc(r["review_id"])}</td><td>{esc(r["target"])}</td><td>{esc(r["status"])}</td>'
            f'<td>{esc(r["result"])}</td><td>{esc(r["evidence_entries"].replace("|"," / "))}</td><td>{esc(r["remaining"])}</td></tr>'
        )

    gallery = []
    for s in SHOTS:
        sid = s["id"]
        if sid not in shot_available:
            continue
        m = meta.get(sid, {})
        gallery.append(
            f'<figure class="gallery-item" id="shot-{esc(sid)}">'
            f'<img alt="{esc(m.get("caption", sid))}" data-shot="{esc(sid)}">'
            f'<figcaption><b>{esc(sid)}</b>｜{esc(m.get("kind",""))}｜{esc(m.get("date",""))}<br>{esc(m.get("caption",""))}<br><span class="url">{esc(m.get("url",""))}</span></figcaption></figure>'
        )

    comp_html = []
    for row in COMPARISON_ROWS:
        comp_html.append("<tr>" + "".join(f"<td>{esc(x)}</td>" for x in row) + "</tr>")

    tier_opts = '<option value="">全部证据层级</option>' + "".join(f'<option value="{esc(t)}">{esc(t)}</option>' for t in tiers)
    branch_opts = '<option value="">全部支系</option>' + "".join(
        f'<option value="{esc(b["branch_id"])}">{esc(b["label"])}（{esc(b["branch_id"])}）</option>' for b in branches
    )

    html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>白族服饰史料 P1 定向补缺：旧志原书·馆藏号·凤凰帽·邓川·三河九河（atlas-branch-history-p1）</title>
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
    <h1>白族服饰史料 P1 定向补缺：旧志原书·馆藏号·凤凰帽·邓川·三河九河</h1>
    <p>独立交付目录：<code>docs/atlas-branch-history-p1/</code>　｜　不改动 <code>docs/atlas-branch-history/</code> 与 p0 旧账　｜　仅公开、无登录可核来源</p>
    <div class="chips">
      <span class="chip">条目 {len(ENTRIES)}</span>
      <span class="chip">复核 {len(REVIEW)} 行（9 追查 + 6 对校 + 2 待核）</span>
      <span class="chip">截图 {len(shot_available)} 张（离线内嵌、压缩）</span>
      <span class="chip">外链 0 / 外部资源 0</span>
      <span class="chip">无独立图片文件推送</span>
    </div>
    <nav class="anchors"><a href="#findings">核心结论</a><a href="#priority">9 项进度</a><a href="#compare">三河—九河对比</a><a href="#gazetteer">旧志对校</a><a href="#entries">条目台账</a><a href="#shots">截图索引</a><a href="#method">口径与边界</a></nav>
  </div>
</header>
<main>
<section id="findings" class="panel">
  <h2>核心结论（先看这里）</h2>
  <ul class="tight">
    <li><b>1 康熙《鹤庆府志》原刻已获（核心补缺）</b>：获康熙五十三年（1714）刻本 CADAL 影印（CADAL02037804–809），卷之十一《风俗》（彝俗附）葉二原文“婦帽三尖（帽以布為之，殊非服飾。知府周贊曲為化導，易以簪髻）”；卷端、卷首佟镇序、《续云南通志稿》卷168提要互证。原刻该叶无《古今图书集成》“以上，此军民风俗也，剑川州亦同”句，引用须分层。</li>
    <li><b>2 旧志补到但多为止于语境</b>：剑川得嘉庆一统志/四库一统志“衣同汉制”（引明通志/旧郡志，非康熙州志）；巍山得道光通志稿引《蒙化府志》“山谷群夷，男妇以青布蒙首，体掩羊皮”（群夷族属未分）；祥云得云南县条“汉僰相兼，务简约”+祥云志图版目9项；喜洲太和县条为阴性；弥渡无独立旧志服饰条。</li>
    <li><b>3 兰坪第二村仍未达</b>：大理大学2019-12-02兰坪拉玛人服饰田野（索引）补“新布/老布、仅两家人做衣、衣袖上下两节异色/下袖深色作袖套、男装按年龄”，但村名未见于索引；维西维登“喜鹊花”为跨县对照；清《滇中琐记》/《云南备征志》“男女衣服之饰，杂用古宗么些之制”；云南民族博物馆怒江边白族女服（麻布+怒族麻织+傈僳几何纹）未标支系。</li>
    <li><b>4 云龙黑布帕仍无公开原文，新增实物照片</b>：桂林博物馆2017展“云龙关坪白族少女服饰”展板照片（黑宽大包头+粉花/白流苏+深色绣袖上衣+粉绿绣花围腰+白羊皮）与2026州政府“黑色菱形大包头+串珠/洋红缨须+白羊皮褂”互证；旧引网易2026原页复核仍404；仍无“二丈四尺/未嫁不露顶/结婚露顶/红绳分盘/黑网布套/银双尖簪”。建议撤回/降未证旧卡字段。</li>
    <li><b>5 省博7支藏品号与大理州博逐套总目仍缺</b>：省博官网《白族女子套装》《白族绣花背被》有规格无藏品号；大理州博巡展数量65/70余/30/28/26+82/109/98（阜阳索引）按展次不同；红河展大理州博口径30件套+80余件 vs 红河州博30套+130余件套冲突；北服获白族钱纹背扇藏品号 MFB002612。</li>
    <li><b>6 北服白族页面未恢复</b>：官网根页为“系统维护中”的预约临时页；旧 collection 路径404、https拒绝；检索索引保留“白族黑平绒刺绣拼布钱纹背扇 MFB002612”与“白族绣花鞋”两条描述。</li>
    <li><b>7 凤凰帽文本层大幅推进，学术全文仍缺</b>：CNKI工具书《中国民俗文化大观·上》“鸽子尾与凤凰帽”条目（334字）给出两瓣鱼尾形帽帮、帽后二寸翘尾、帽前银边红花帽花+白银绿玉饰器、婚否分层；洱源县政府《图说洱源·凤凰帽》给别名与凤羽羽化说；云南民族博物馆藏凤凰帽（索引，后翘约8cm、鼓钉/绣花）；韵红1999《民族工作》题录；高子涵/杨浩来全文未获。</li>
    <li><b>8 邓川仍无征集地实物</b>：中国文物网2011明确邓川未婚女子小帽/鼓钉帽/鱼尾帽、青年也戴鼓钉帽；杨盈川2025邓川/右所色彩明丽；中国民俗文化大观与云南民族博物馆凤凰帽均写“凤羽、邓川一带”；邻近江尾女服（云南省博藏）2020年展出但无藏品号。</li>
    <li><b>9 三河—九河对比表已补，沙溪山花服仍仅文字</b>：大理市政府2017多层头巾明确流行剑川三河、丽江九河并按女童/青少年/婚后/老年分层；红河州博2022展文作“最上层黑色挑白花”，与大理市政府“蓝色挑白花”冲突待核；大理州博2019丽江展“丽江九河和大理三河……披心戴月”；九河氆氇领褂+七星羊皮；沙溪山花服补“等及等”鱼形帽+银铃，仍无实物/旧照。</li>
  </ul>
</section>

<section id="priority">
  <h2>9 项定向追查：补缺状态</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>编号</th><th>优先级</th><th>目标</th><th>状态</th><th>结论</th><th>证据条目</th><th>仍缺项</th></tr></thead>
    <tbody>{''.join(row_html(r, "priority") for r in prio)}</tbody>
  </table></div>
</section>

<section id="compare">
  <h2>三河—九河逐项对比（文本对照，非实物实测）</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>部件/维度</th><th>三河（剑川）</th><th>九河（丽江）</th><th>证据/层级</th><th>备注</th></tr></thead>
    <tbody>{''.join(comp_html)}</tbody>
  </table></div>
</section>

<section id="gazetteer">
  <h2>旧志与史料对校（G-15–G-20）与待核/差异（G-21–G-22）</h2>
  <div class="table-wrap"><table>
    <thead><tr><th>编号</th><th>对校对象</th><th>结果</th><th>说明</th><th>证据条目</th><th>仍待</th></tr></thead>
    <tbody>{''.join(row_html(r, "gazetteer") for r in gaz)}</tbody>
  </table></div>
  <div class="table-wrap" style="margin-top:10px"><table>
    <thead><tr><th>编号</th><th>待核对象</th><th>状态</th><th>说明</th><th>证据条目</th><th>仍待</th></tr></thead>
    <tbody>{''.join(row_html(r, "recheck") for r in rech)}</tbody>
  </table></div>
</section>

<section id="entries">
  <h2>条目台账（{len(ENTRIES)} 条）</h2>
  <div class="controls">
    <input id="q" type="search" placeholder="搜索标题、作者、地名、部件、摘录、URL……（如：三尖 / 黑布帕 / 凤凰帽 / 九河 / 馆藏号）" autocomplete="off">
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
  <p class="qtype">共 {len(shot_available)} 张：康熙《鹤庆府志》原刻影印3叶（CADAL/Wikimedia Commons）、官方网页与馆方页面 1280×900 视口截图、原页 404/离线HTML渲染截图、桂林博物馆2017在线展厅展板原图。均压缩为 JPEG 后以 data URI 内嵌本页；原图只存 Git 忽略的 <code>build/</code>，不推送图片。</p>
  <div class="gallery">{''.join(gallery)}</div>
</section>

<section id="method" class="panel">
  <h2>口径、证据层级与边界</h2>
  <ul class="tight">
    <li><b>证据层级</b>：史料（传世文献/笔记）、志书（通志/府州县志）、学术（论文/工具书）、馆藏（馆藏卡/展签/展览/展板）、民间说法；另设当代记录、检索线索、志书目录三个非历史硬证层。</li>
    <li><b>只补缺不重复</b>：p0 已有条目/检索不重复录入；本轮仅新增 p0 未获原刻、未录旧志条、未读馆藏页/论坛/索引、未成对比表的内容；旧账目录未改。</li>
    <li><b>可证 vs 待证</b>：每条明确“可证事实”“待证/不可推断”“形制可用范围”“颜色/材料可用范围”；索引摘要不补写未读内容；工具书/当代记录/官方文化条目不冒充志书原典。</li>
    <li><b>访问边界</b>：只使用公开无登录页面、开放影印/在线展厅、公开馆藏页；微信验证墙、付费志库、404/TLS/超时即止，不绕过、不联系机构；引文均为短摘录，不复制受版权保护长文。</li>
    <li><b>图片边界</b>：截图/影印页仅以压缩缩略图内嵌本单文件 HTML，不新增、不推送任何独立图片文件到仓库或远端。</li>
  </ul>
</section>

<footer>
  <p>atlas-branch-history-p1 · 构建脚本：<code>scripts/build.py</code> · 校验：<code>scripts/verify.py</code> · 断网双视口验收：<code>scripts/run_offline_qa.sh</code> · 本页为单文件离线研究页，无外链/外部字体/外部脚本/网络请求。</p>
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
        "project": "docs/atlas-branch-history-p1",
        "built_for": "P1 定向补缺：旧志原书、馆藏号、凤凰帽、邓川、沙溪与三河—九河对比",
        "files": files,
        "stats": stats,
        "note": "offline-report.html 内嵌压缩可核截图（data URI），不新增独立图片文件；build-manifest.json 不列入自身哈希。",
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
        "recheck_rows": sum(1 for r in REVIEW if r["kind"] == "recheck"),
        "tiers": dict(Counter(e["evidence_tier"] for e in ENTRIES)),
        "relations": dict(Counter(e["relation"] for e in ENTRIES)),
        "branches_covered": sum(1 for r in branch_coverage(branches) if r["total"] > 0),
        "branches_total": len(branches),
        "shots_embedded": len(SHOTS) - len(missing),
        "missing_shots": missing,
    }
    man = manifest([lit, rev, gaps, rep], stats)
    print("built:", lit.name, rev.name, gaps.name, rep.name, man.name)
    print("stats:", json.dumps(stats, ensure_ascii=False, sort_keys=True))
    if missing:
        print("WARN missing shots:", ", ".join(missing), file=sys.stderr)


if __name__ == "__main__":
    main()
