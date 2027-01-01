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

R22 = {
 ("兰坪（含拉玛/那马）", "头帕"): "已抬：只有名→半可定（R22-S01，男装句）",
 ("宾川（含萂村）", "头帕"): "已试仍 0：萂村材料是『帽』不是『帕』",
 ("大理海东", "头帕"): "已试仍 0：结构句在县级/类型级",
 ("大理上关／双廊", "头帕"): "已得句不抬：单动词『扎』无材质色",
 ("大理挖色", "头帕"): "已得句不抬：『作头帕』是用途判断不是缠法",
 ("洱源腊坪", "头帕"): "已试仍 0：洱源型通层句不下沉",
 ("鹤庆（松桂六合，含甸北）", "鞋履"): "已试仍 0：甸南极厚但六合 0，邻村不挪村",
 ("洱源西山／乔后", "鞋履"): "已试仍 0：只有工序（密纳鞋底）",
 ("祥云（禾甸／米甸）", "鞋履"): "已试仍 0：无鞋头形/底结构句",
 ("甸南（鹤庆·金墩）", "头帕"): "已试仍 0：零证据格",
}

# R23（2027-01-01）：W2 抬上关／双廊头帕 1 格；金华不可下沉、宾川无候选句
R23_BY_BRANCH = {
 ("大理上关／双廊"): "头帕：已抬半可定（C 级单源，双廊原文自限句 R23-SG-01，V02 一块…包，仅 HW-1 单轴）",
 ("宾川（含萂村）"): "头帕：R23 无候选句（萂村材料是『帽』不是『帕』；维持只有名）",
}


def r22_status(layer, branch, what):
    if layer != "形制判据":
        return ""
    s = ""
    for (b, w), v in R22.items():
        if branch == b and w in what:
            s = v
            break
    r23 = R23_BY_BRANCH.get(branch, "")
    if r23:
        s = (s + "；" if s else "") + r23
    return s


rows = []
for r in csv.DictReader(open(G_MASTER, encoding="utf-8-sig")):
    rows.append([
        "形制判据", clean(r["支系"]), clean(r["最缺哪件"]), clean(r["补什么最快"]),
        clean(r["成本"]), clean(r["补一件能到"]), "", "master-gaps 排名 " + clean(r["排名"]),
        r22_status("形制判据", clean(r["支系"]), clean(r["最缺哪件"])),
    ])
for r in csv.DictReader(open(G_CARDS, encoding="utf-8-sig")):
    rows.append([
        "开画门槛", clean(r["branch_cn"]), clean(r["blocking_item"]), clean(r["cheapest_fix"]),
        clean(r["fix_cost_class"]), "开画格 +" + clean(r["open_cells_gained"]), clean(r["dependency"]),
        "gaps-priority 排名 " + clean(r["priority_rank"]), "",
    ])
for l in LANE:
    rows.append(list(l) + [""])

assert len(rows) == 39, len(rows)
HDR = ["层", "支系／对象", "缺什么", "补什么最快", "成本", "预期增量", "依赖", "来源", "R22/R23 进展（2027-01-01）"]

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
    f.write("| # | 层 | 支系／对象 | 缺什么 | 补什么最快 | 成本 | 预期增量 | R22/R23 进展 |\n|---|---|---|---|---|---|---|---|\n")
    for i, r in enumerate(rows_sorted, 1):
        f.write("| %d | %s | %s | %s | %s | %s | %s | %s |\n" % (i, r[0], r[1], r[2], r[3], r[4], r[5], r[8]))
    f.write("\n## 计数\n\n")
    f.write("- 形制判据层：%d 条\n- 开画门槛层：%d 条\n- 路级：%d 条\n" % (
        sum(1 for r in rows if r[0] == "形制判据"), sum(1 for r in rows if r[0] == "开画门槛"),
        sum(1 for r in rows if r[0].startswith("库级"))))
    f.write("\n## R22 已试的 12 格（2026-12-27，`atlas-collection-r22-sentence-gap/verdict.md`）\n\n")
    f.write("- **抬级 1 格**：兰坪头帕 只有名→半可定（`R22-S01`，男装「头顶包长条黑布帕子」）。底册 v4.2：可定 25／半可定 29／只有名 18／零 48。\n")
    f.write("- **得句不抬 3 格**：邓川右所童鞋（童鞋不撑成人鞋格）、挖色「作头帕」（用途判断非缠法）、上关双廊「扎块头巾」（单动词无材质色）。\n")
    f.write("- **仍 0 共 8 格**：金华／腊坪／海东／宾川（头帕）、鹤庆六合／西山乔后／祥云／上关双廊（鞋履）——结构性原因：结构句写在县级/类型级，格在镇/村级，不得下沉。\n")
    f.write("- **对最大缺口的修正**：『缠法句』缺口由 7 格降为 **6 格**；下一步应改做『县级句可下沉性核验』，而非继续镇村检索。\n")
    f.write("\n## R23 裁决（2027-01-01，`atlas-collection-r23-county-sentence/verdict.md`）\n\n")
    f.write("- **W1 四行 0 格**：海东／腊坪／挖色／兰坪均不抬（EW32 挂 S004 串源留档不改数；海东附行仅登记）。\n")
    f.write("- **W2 抬 1 格**：上关／双廊 头帕 只有名→半可定（`R23-SG-01`，EW85，S037，C 级单源，原文自限「双廊女人」，包＋一块＋深蓝＋扎染＋头巾，V02「一块…包」，仅 HW-1 单轴）；金华不可下沉、宾川无候选句，均维持只有名。\n")
    f.write("- **底册 v4.3**：全表 25／30／17／48；九支 16／11／8／10 不变；扩支 9／19／9／38；头帕列 7／5／5／7；可定仍 25；4 格部件级／0 器物级／0 可印／ready 0 不变。\n")
    f.write("- **注意**：上关／双廊头帕已离「只有名」，`master-gaps.csv` 该支最缺项由头帕切至围腰（只有名、来源组 1），#3 行「缺什么」因此显示围腰；头帕 R23 进展仍记在该行进展列。\n")

print("rows", len(rows), "->", OUT_CSV, OUT_MD)
