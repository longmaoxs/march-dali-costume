# -*- coding: utf-8 -*-
"""合并两张缺口表（形制总表 24 条 + 图鉴卡片 11 条）为一张可排序的下一步动作表。
只读两张源表，不改任何数；输出 next-actions-v2.csv / next-actions-v2.md。"""
import csv, io, os, sys

ROOT = "/Users/louis/orca/workspaces/march-dali-costume"
G_MASTER = f"{ROOT}/jinhua-lane-academic/docs/atlas-form-master-v1/master-gaps.csv"
G_CARDS  = f"{ROOT}/atlas-overseas-r8/docs/atlas-atlas-card-v1/gaps-priority.csv"
OUT_CSV  = "next-actions-v2.csv"
OUT_MD   = "next-actions-v2.md"

LANE = [
    # 路级（不属于某一支系，属整库决策）
    ("库级·同件证据", "全库 4 个开画格", "开画格 ① 一律 band，无一件有缝线/破损/编号/同框尺硬据",
     "补一帧同框尺或一处藏品编号（任一格即可试）", "1 采集", "0—1 格（① band→pass 不增格，只把 band 变实）", "等 RP-03 或公开源",
     "协调方"),
    ("库级·内部找回", "邓川右所 围腰＋上衣", "卡片路记『E-L055 摘录缺失只存 locator』",
     "已核：文件在 15 个工作树 01-evidence/excerpts/，非缺失", "0（已结）", "0 格（原句只给颜色与年龄，无外廓无尺寸）", "已结",
     "协调方 2026-12-27"),
    ("库级·借阅", "全库（村籍句＋4 村村志＋5 部不可读图录＋6 篇县级文史正文）",
     "馆内 1—2 天可读，公开源到不了", "州图书馆／大理大学／云南民大馆内借阅", "0 元·需你点头",
     "0—1 格（主要是村籍与原文层，不直接抬可判率）", "RP-02", "协调方"),
    ("库级·购书", "3 件悬案原句＋7 处节位正文", "孔夫子丛刊二辑1987/一辑1983/三辑1991", "下单购回",
     "¥7—800·需你点头", "0 格（表内无可推格数）", "RP-01", "协调方"),
]

def clean(s):
    return (s or "").replace("\n", " ").strip()

rows = []
for r in csv.DictReader(open(G_MASTER, encoding="utf-8-sig")):
    rows.append([
        "形制判据", clean(r["支系"]), clean(r["最缺哪件"]), clean(r["补什么最快"]),
        clean(r["成本"]), clean(r["补一件能到"]), "", "master-gaps 排名 " + clean(r["排名"]),
    ])
for r in csv.DictReader(open(G_CARDS, encoding="utf-8-sig")):
    rows.append([
        "开画门槛", clean(r["branch_cn"]), clean(r["blocking_item"]), clean(r["cheapest_fix"]),
        clean(r["fix_cost_class"]), "开画格 +" + clean(r["open_cells_gained"]), clean(r["dependency"]),
        "gaps-priority 排名 " + clean(r["priority_rank"]),
    ])
for l in LANE:
    rows.append(list(l))

HDR = ["层", "支系／对象", "缺什么", "补什么最快", "成本", "预期增量", "依赖", "来源"]

with io.open(OUT_CSV, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(HDR)
    for r in rows:
        assert len(r) == len(HDR), (len(r), r)
        w.writerow(r)

# 排序：先按成本类（0 元/"低：一句话"在前），再按层
order = {"0（已结）": 0, "低：一句话": 1, "0 采集·一次拍摄": 2, "0 采集·一次拍摄或一次实量": 2,
         "0 元·需你点头": 3, "1 采集（授权核）＋0 采集（补拍）": 3, "¥7—800·需你点头": 4, "1 采集": 4}
def key(r):
    c = r[4]
    if c.startswith("低"): g = 1
    elif c.startswith("中"): g = 2
    elif c.startswith("高"): g = 3
    else: g = order.get(c, 5)
    return (g, 0 if r[0] == "形制判据" else 1, r[1])

rows_sorted = sorted(rows, key=key)
with io.open(OUT_MD, "w", encoding="utf-8") as f:
    f.write("# next-actions-v2 —— 下一步动作表（形制缺口 24 ＋ 开画缺口 11 ＋ 路级 4，共 %d 行）\n\n" % len(rows))
    f.write("> 合并自 `master-gaps.csv`（形制判据层）与 `gaps-priority.csv`（开画门槛层），**只排序不改数**。\n")
    f.write("> 两层不是一回事：形制判据决定“能不能定型”，开画门槛决定“能不能画”，同一支系可能一层有缺另一层满足。\n\n")
    f.write("| # | 层 | 支系／对象 | 缺什么 | 补什么最快 | 成本 | 预期增量 |\n|---|---|---|---|---|---|---|\n")
    for i, r in enumerate(rows_sorted, 1):
        f.write("| %d | %s | %s | %s | %s | %s | %s |\n" % (i, r[0], r[1], r[2], r[3], r[4], r[5]))
    f.write("\n## 计数\n\n")
    f.write("- 形制判据层：%d 条\n- 开画门槛层：%d 条\n- 路级：%d 条\n" % (
        sum(1 for r in rows if r[0] == "形制判据"), sum(1 for r in rows if r[0] == "开画门槛"),
        sum(1 for r in rows if r[0].startswith("库级"))))
print("rows", len(rows), "->", OUT_CSV, OUT_MD)
