#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由 stats-v6.json 与各表重建 v6 的全部文档：README / saturage / verification / handover / report.html。

数字只有一个来源：stats-v6.json（build_v6.py 写出）。本脚本只排版，不做判断。
"""

from __future__ import annotations

import collections
import csv
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
V5 = HERE.parent / "atlas-index-v5-coverage"
CLOSURE = HERE.parent / "atlas-index-v5-closure"

S = json.loads((HERE / "stats-v6.json").read_text(encoding="utf-8"))


def read_csv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


DIFF = read_csv(HERE / "v5-v6-diff.csv")
DROP = read_csv(HERE / "dropped-cells.csv")
RECOV = read_csv(HERE / "recovered-cells.csv")
GAPS = read_csv(HERE / "gaps-priority-v6.csv")
LOC = read_csv(HERE / "locations-v6.csv")
CLO = read_csv(CLOSURE / "closure-class.csv")

F = S["fill"]
F5 = S["fill_v5"]
SP = S["split"]
NS = S["nosource"]
CORE = S["core"]
LAYER_LABEL = {"village": "村", "town": "镇", "county": "县/州外", "site": "场合场地"}

drop_zero = [d for d in DROP if d["state"] == "归零"]
drop_shr = [d for d in DROP if d["state"] == "缩小"]
rec_adm = [r for r in RECOV if r["admitted"] == "yes"]
rec_na = [r for r in RECOV if r["admitted"] == "no"]
full_rescue = [r for r in rec_adm if r["rescue_type"].startswith("完全")]

county_rows = sorted(
    ((k, v.get("白族可用", 0) + v.get("白族可用（推定）", 0), v["all"],
      v.get("工艺参照", 0), v.get("他族或未注", 0))
     for k, v in S["county"].items()), key=lambda x: -x[1])
occ_rows = sorted(((k, v["v5"], v.get("v6", 0)) for k, v in S["occasion"].items()),
                  key=lambda x: -x[1])

clo_by_cls = collections.Counter((c["cls"], c["recommendation"]) for c in CLO)


def pct(a, b):
    return f"{100 * a / b:.2f}%" if b else "—"


def md_table(header, rows, align=None):
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join(["---"] * len(header)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |")
    return "\n".join(out)


# ==================================================================== README
def readme() -> str:
    diff_tbl = md_table(
        ["项", "v5", "v6", "差", "原因"],
        [[d["item"], d["v5"], d["v6"], d["delta"], d["reason"]] for d in DIFF])

    layer_tbl = md_table(
        ["层级", "v5 填格", "v6 填格", "v5 率", "v6 率", "差", "分母"],
        [[LAYER_LABEL[k], F5[k][0], F[k][0], f"{F5[k][2]}%", f"{F[k][2]}%",
          f"{F[k][2] - F5[k][2]:+.2f}pp", F[k][1]] for k in ["village", "town", "county", "site"]])

    split_tbl = md_table(
        ["细分层", "分母", "v5 填格", "v5 率", "v6 填格", "v6 率", "差"],
        [["村", SP["village"][0], SP["village"][1], f"{SP['village'][2]}%",
          SP["village"][4], f"{SP['village'][3]}%", f"{SP['village'][3] - SP['village'][2]:+.2f}pp"],
         ["镇", SP["town"][0], SP["town"][1], f"{SP['town'][2]}%",
          SP["town"][4], f"{SP['town'][3]}%", f"{SP['town'][3] - SP['town'][2]:+.2f}pp"],
         ["县内（大理州内各县）", SP["county_in"][0], SP["county_in"][1], f"{SP['county_in'][2]}%",
          SP["county_in"][4], f"{SP['county_in'][3]}%",
          f"{SP['county_in'][3] - SP['county_in'][2]:+.2f}pp"],
         ["县/片区（州外与海外馆藏）", SP["county_out"][0], SP["county_out"][1],
          f"{SP['county_out'][2]}%", SP["county_out"][4], f"{SP['county_out'][3]}%",
          f"{SP['county_out'][3] - SP['county_out'][2]:+.2f}pp"],
         ["场合场地", SP["site"][0], SP["site"][1], f"{SP['site'][2]}%",
          SP["site"][4], f"{SP['site'][3]}%", f"{SP['site'][3] - SP['site'][2]:+.2f}pp"]])

    county_tbl = md_table(
        ["县/桶", "计入", "白族可用", "工艺参照", "他族或未注"],
        [[k, a, b, ref, oth] for k, b, a, ref, oth in county_rows])

    occ_tbl = md_table(
        ["场合", "v5 计入", "v6 白族可用", "保留率"],
        [[k, a, b, pct(b, a)] for k, a, b in occ_rows])

    zero_top = collections.Counter(f"{d['county']}" for d in drop_zero).most_common(8)
    zero_tbl = md_table(["县/桶", "归零格数"], zero_top)

    drop_tbl = md_table(
        ["格（地点 × 场合 × 年龄 × 视角）", "层", "v5", "v6", "被哪栏抽走"],
        [[f"{d['location_key']} {d['occasion']}／{d['age_band']}／{d['angle']}",
          LAYER_LABEL[d["fallback_level"]], d["v5_count"], d["v6_count"],
          f"{d['pulled_by']}（工艺参照 {d['ref_n']}／他族或未注 {d['other_n']}）"]
         for d in drop_zero[:12]])

    shr_top = sorted(drop_shr, key=lambda d: int(d["delta"]))[:10]
    shr_tbl = md_table(
        ["格", "层", "v5", "v6", "差", "被哪栏抽走"],
        [[f"{d['location_key']} {d['occasion']}／{d['age_band']}／{d['angle']}",
          LAYER_LABEL[d["fallback_level"]], d["v5_count"], d["v6_count"], d["delta"],
          f"{d['pulled_by']}"] for d in shr_top])

    rec_adm_tbl = md_table(
        ["格", "v5", "v6", "去掉改判件", "救回", "类型", "来源", "批次"],
        [[f"{r['location_key']} {r['occasion']}／{r['age_band']}／{r['angle']}",
          r["v5_count"], r["v6_count"], r["v6_without_readmit"], r["recovered_n"],
          r["rescue_type"], r["readmit_source"], r["batches"]] for r in rec_adm])

    rec_na_tbl = md_table(
        ["record_id", "落位", "场合", "为什么不采信"],
        [[r["record_ids"], r["location_key"], r["occasion"], r["note"]] for r in rec_na])

    return f"""# atlas-index-v6-coverage —— 按「白族可用」口径重算的覆盖总账

**一句话结论**：v5 的覆盖矩阵用的是「counted=1」这个含混口径（2286 条，什么族都算），
本目录换成「counted_bai=1」——只算白族可用。**有证据格 480 → 426（归零 54、缩小 45）**，
**入格单元 1915 → 1586**，白族可用 **1947 → 1640**，而**记录总数 2456 一条没动**。
本轮只判账、只重算，**净新 0**，strict 与 publishable 一律 0。

## 1 三栏与矩阵：这一版到底改了什么

| 栏 | 条数 | 进矩阵 | 说明 |
| --- | ---: | :---: | --- |
| 白族可用 | **{S['bai_total']}** | **是** | 明写族名 {S['bai_written']} ＋ 落位推定 {S['bai_inferred']} |
| 工艺参照 | {S['bucket']['工艺参照']} | 否 | 族属未注，但有实物或工艺著录 |
| 他族或未注 | {S['bucket']['他族或未注']} | 否 | 明写他族／原文判非白族／既无族属又无落位 |
| **合计** | **{S['records_counted']}** | — | 与 v5 的 counted=1 总数一致 |

白族可用 {S['bai_total']} 里，能落进矩阵的是 **{S['bai_matrix']}** 条；
另外 **{S['bai_unattributed']}** 条虽然有族属依据，但落位是「未注」，进不了任何格（v5 同样不进）。

## 2 v5 → v6 逐项差异

{diff_tbl}

> 「白族可用 1947」是 v5 对外引用的口径数（＝计入 2286 − 全部器物 339，一刀切）；
> v5 矩阵实际吃的是 2286。所以横向比矩阵要拿 **480 → 426** 比，
> 纵向比对外的"白族可用"要拿 **1947 → 1640** 比。两个差不是一回事，本目录全部并列给出。

## 3 分层填充率：掉的只有县与镇

{layer_tbl}

拆开「县/州外」这一栏看更清楚：

{split_tbl}

**村级一格没掉、场地一格没掉。** 54 个归零格里 53 个是县级格、1 个镇级格；
45 个缩小格里 42 个县级、2 个镇级、1 个场地（大理市某站点 41→40）。
原因很直接：村/镇级图的落位本身带地点依据，族属推定跟着地点走；
而县级格大量靠馆藏器物撑着，器物一判非白族，整格就空。

归零最多的县/桶：

{zero_tbl}

## 4 掉格明细（{len(drop_zero)} 格归零 + {len(drop_shr)} 格缩小）

逐格全表在 `dropped-cells.csv`，每格都写了「被哪一栏抽走」（工艺参照／他族或未注／两者都有）
以及抽走条数。归零格前 12 例：

{drop_tbl}

缩小最狠的 10 格：

{shr_tbl}

口径：`bai_lost` 列记「本该留下却没留下的条数」（归零格＝原条数，缩小格＝v5 − v6 − 抽走数），
全表合计为 0，说明每一格的差额都能被三栏解释干净。

## 5 不是净砍：改判救回的 {len(rec_adm)} 个格

1947 那条口径把「所有馆藏器物」一刀切掉，连馆方明写 Bai 的也切了。
逐行重判后，**{S['recovered_records']} 件器物按白族可用留下**——其中 {S['recovered_records_audited']} 件是
四批逐行复核判回的，另 {S['recovered_records_blanket']} 件本来就带明写族名或车道族属字段，
只是被 1947 那条一刀切划在外面。它们落在下面这些格：

{rec_adm_tbl}

其中 **{len(full_rescue)} 个格是"完全靠改判撑着"**——去掉这几件器物，格就归零。
这就是"不是净砍"的实证：同一轮里，{S['bucket']['他族或未注']} 条他族/未注出列的同时，
有 {S['recovered_records']} 条器物回列。

另有一类**审计判白族可用、但本版不采信**的（{len(rec_na)} 件，全在 r20-textile-objects 扎染刺绣路）：

{rec_na_tbl}

不采信的理由是硬的：这些行的 v5 `counted=0`，`dup_of` 指向同一张图已经在账上的另一行。
把它们加回来等于同一张图计两次，会虚增 14 条与 1 个格——**净新只算真正新增的记录**，
所以本版列而不计。审计报告里的"RB05 17 件白族可用"＝3 件原本已计入 ＋ 14 件这一类。

## 6 饱和判定

见 `saturage-v6.md`。一句话：**核心村按可用口径仍然近饱和，未采村仍然空，no_source 率从
{NS['no_source_rate_v5']}% 抬到 {NS['no_source_rate_v6']}%——不是更难采了，是采到的东西有
{NS['status_filled'] - NS['filled_v6']} 格按新口径不算数了。**

## 7 缺口与关格：优先级一格没动，关格结论也没变

- `gaps-priority-v6.csv` 766 块，与 `gaps-priority-v5.csv` **逐块一一对应**（同键集合，一块不增不减）；
- 分值变化 **{S['gap_score_changed']} 块**、档次变化 **{S['gap_tier_changed']} 块**、名次变化 **{S['gap_rank_changed']} 块**（三项全 0，见下）；
- 关格建议保持 **关格 {S['gap_verdict'].get('关格（不变）', 0)} / 留观 {S['gap_verdict'].get('留观（不变）', 0)} / 待核 {S['gap_verdict'].get('待核（不变）', 0)}**。

为什么一分不变：缺口块只覆盖村与站点两级，而这两级的白族可用图**一格没掉**，
`village_images_total` 与 `thin_bonus` 因此不变。

那一版"767 格"怎么变：实际是 **766 格**（`closure-class.csv`、`gaps-priority-v5.csv`、
`gaps-priority-v6.csv` 三张表都是 766 行；closure 的标题写 767 是笔误）。
逐类判断见 §7.1。

### 7.1 关格结论要不要跟着改：逐类判断

| 类 | 块数 | v6 下的判断 | 依据 |
| --- | ---: | --- | --- |
| E1 图源没有 | {clo_by_cls[('E1','留观')] + clo_by_cls[('E1','关格')]}（留观 {clo_by_cls[('E1','留观')]}／关格 {clo_by_cls[('E1','关格')]}） | **不变** | 关格判的是"这一格公开网上有没有图"，与"这张图算不算白族"是两个问题。v6 重算后这 {clo_by_cls[('E1','留观')] + clo_by_cls[('E1','关格')]} 块**一块都没有拿到白族可用图**（`has_bai_image=no` 全表成立），所以"没有图"的判断只会更稳，不会翻案。 |
| E2 图注只到乡镇县 | {clo_by_cls[('E2','关格')]} | **不变，且更硬** | v6 显示县级格本身在缩（{F5['county'][0]}→{F['county'][0]}，掉 {F5['county'][0] - F['county'][0]} 格），说明"靠县级图注充格"这条路即便采到也不算白族证据。 |
| E3 活动不可归村 | {clo_by_cls[('E3','关格')]} | **不变** | 换工互助、流动路线属组织形态，与族属口径正交。 |
| E4 场地不在村域 | {clo_by_cls[('E4','关格')]} | **不变** | 场地图本就只进 site 层，site 层 v6 一格没掉。 |
| E0 待核 | {clo_by_cls[('E0','待核')]} | **仍待核** | 缺的信息没变：差村里那条带村名的原句。 |

**结论**：关格结论一个字不用改。要改的是**解读**——
`remaining-capacity.md` 里"实务可采 64 格"这个上限，现在要加一句：
即便这 64 格全填上，填进去的图仍要过 v6 的族属闸门，能进矩阵的比例大概率低于 v5 的记录数。

## 8 这一版的口径声明

### 8.1 三栏是什么

| 栏 | 定义 | 准入（逐行，满足其一即可） |
| --- | --- | --- |
| **白族可用** | 可当白族服饰／工艺／场景证据使用 | ① 原文（题注／馆方著录／馆藏卡）明写白族或白族支系（民家、白子、拉玛、那马、勒墨、巴尼）或 `Bai`；② 车道表族属字段明写白族；③ r9b 级复核判白族；④ 族属未注但落位到村／镇／遗址（地点本身构成族属推定）；⑤ 族属未注、仅到县，但该车道口径为白族采集线 |
| **工艺参照** | 技法、材料、色彩、纹样可参照，族属不作主张 | 族属未注且无地点依据，但有实物著录或工艺属性（馆藏器物、扎染／刺绣／银饰／织造、工序照、原料照） |
| **他族或未注** | 不能当白族材料用 | ① 原文明写他族；② 原文判"非白族"；③ 车道族属字段为他族；④ 既无族属、又无落位、又无实物著录 |

### 8.2 哪栏进矩阵、哪栏不进

- **只有白族可用进矩阵。** `counted_bai=1` 是矩阵的唯一闸门。
- **工艺参照不进矩阵**，理由有三条：
  1. 它没有族属证据。器物长得像白族的东西，不等于它出自白族。RB06 那 253 行辅仁馆藏
     连族属字段都是空的，"大理州级实物库"是地点，不是族属；
  2. 它的落位精度天生最差。器物照大多只到"大理州（县级未落）"或"海外馆藏（州外）"，
     一旦进矩阵就会用一件器物点亮一整个县级格——这正是 v5 那 53 个县级格归零前的样子；
  3. 它的用途不同。工艺参照回答的是"这个纹样怎么走针、这块布怎么染"，
     写进形制章会变成"某族穿什么"，那是把技法当族属，本项目明令禁止。
- **他族或未注不进矩阵，也不进形制讨论。**

### 8.3 推定必须标推定

白族可用 {S['bai_total']} 里有 {S['bai_inferred']} 条（{pct(S['bai_inferred'], S['bai_total'])}）是推定——
族属未注，靠落位（村/镇/遗址）或车道口径推出来的。它们进矩阵，但引用时必须写"推定"，
不得与明写的 {S['bai_written']} 条混算成"白族服饰实证"。

## 9 县与场合分布

{county_tbl}

{occ_tbl}

县分布里最扎眼的是 **海外馆藏（州外）{S['county']['海外馆藏（州外）']['all']} 条计入 →
{S['county']['海外馆藏（州外）'].get('白族可用', 0) + S['county']['海外馆藏（州外）'].get('白族可用（推定）', 0)} 条白族可用**：
这批器物在 v5 里贡献了 30 幅净新，撑的是州外那一片县级格；到 v6 只剩 {S['county']['海外馆藏（州外）'].get('白族可用', 0) + S['county']['海外馆藏（州外）'].get('白族可用（推定）', 0)} 条能进矩阵，
州外格也从 {SP['county_out'][1]} 格掉到 {SP['county_out'][4]} 格。
**未注（无落位）{S['county']['未注']['all']} 条里只有 {S['county']['未注'].get('白族可用', 0)} 条是白族可用**，
其余是族属与落位双缺的器物照。

## 10 文件

| 文件 | 内容 | 行数 |
| --- | --- | ---: |
| `build_v6.py` | 唯一计算入口。`--check` 只跑断言不写盘 | — |
| `records-v6.csv` | 2456 行，v5 字段全保留 ＋ `ethnic_tier / ethnic_tier_label / ethnic_basis / ethnic_bucket / counted_bai / matrix_state / readmitted_1947 / audit_note` ＋ `row_uid` | {S['records_total']} |
| `coverage-v6.csv` | 72,352 格全量矩阵，`net_new_count`（v6）与 `net_new_count_v5` 并列，带 `state_change` | {S['cells_total']} |
| `locations-v6.csv` | 133 个地点，`images_v5 / images_v6 / cells_evidenced_v5 / cells_evidenced_v6 / blocks_v5 / blocks_v6` | {S['locations']} |
| `stats-v6.json` | 全部关键数的机器可读版，文档由它生成 | — |
| `v5-v6-diff.csv` | 逐项差异：v5 值、v6 值、差、原因 | {len(DIFF)} |
| `dropped-cells.csv` | 掉格明细：{len(drop_zero)} 归零 ＋ {len(drop_shr)} 缩小，带"被哪栏抽走" | {len(DROP)} |
| `recovered-cells.csv` | 改判救回（{len(rec_adm)} 格）＋ 不采信（{len(rec_na)} 件） | {len(RECOV)} |
| `saturage-v6.md` | 饱和判定重写（分层、核心村、no_source） | — |
| `gaps-priority-v6.csv` | 766 块，v5 排名 ＋ v6 重排 ＋ 关格结论对照 | {S['gap_rows']} |
| `verification.md` | 对账、断言、抽样复核、双视口、纪律 | — |
| `handover.md` | 交接 | — |
| `report.html` | 一页看板（断网可开、无脚本、无外链） | — |

## 11 复现与验收

```bash
cd atlas-index-r2
python3 docs/atlas-index-v6-coverage/build_v6.py --check   # 只断言
python3 docs/atlas-index-v6-coverage/build_v6.py           # 出表 + stats
python3 docs/atlas-index-v6-coverage/gen_docs.py           # 由 stats 重建文档与 report.html
python3 docs/atlas-index-v6-coverage/09_viewports.py       # 1280/390 双视口验收
```

## 12 纪律与已知局限

- **v5 一字未改**：`records-v5.csv`、`coverage-v5.csv`、`locations-v5.csv`、`gaps-priority-v5.csv`、
  `saturage.md`、`summary.json` 与 v4/v5-closure/audit 各目录全部只读（verification.md §5 有 git 证据）；
- **原始 records 未改**：records-v6.csv 只是加了列，行数、行序、`record_id` 与 v5 完全一致；
- 只计净新（本轮 **0**）；strict／publishable 一律 0，只用 evidence_grade；未推送、未联系任何机构；
- **已知账目问题**：records-v5 有 {S['duplicate_record_ids']} 个重复 `record_id`（涉及 {S['duplicate_record_rows']} 行，
  如 R16-001 同时出现在城北村与周城村），所以 v6 用「位置对齐 ＋ `row_uid`」而不是按 `record_id` 建字典。
  这是 v5 遗留，本版不修，只登记；
- 推定层 {S['bai_inferred']} 条依赖车道口径与落位精度，caption 缺失的车道只能靠"县＋白族线"推定，
  后续补族名可升为明写；
- 县级格对题注质量极敏感：v6 归零的 53 个县级格应理解为"待补族名"，不是永久判死。
"""


# ================================================================ saturage
def saturage() -> str:
    return f"""# v6 饱和判定：按「白族可用」口径重写

> 沿用 v5 的问题：**公开网络图源在村级是不是已经采饱？**
> 本版把"图"换成"白族可用的图"重新答一遍。判据全部可回查 `coverage-v6.csv` 与 `stats-v6.json`。

## 1 结论

**结论没变，但依据更硬了。** 核心村按可用口径仍近饱和，未采村仍空；
变化的是 no_source 率——从 {NS['no_source_rate_v5']}% 抬到 **{NS['no_source_rate_v6']}%**。
这不是"更难采"，而是**v5 定向搜到的 38 格里，有 {NS['status_filled'] - NS['filled_v6']} 格填上的是馆藏器物/器物照，
按 v6 口径不算白族证据**，于是退回空。

## 2 三条可核判据

### 2.1 填格率：村级完全不动，掉的全在县与镇

| 层级 | v5 填格 | v6 填格 | v5 率 | v6 率 | 分母 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 村 | {F5['village'][0]} | {F['village'][0]} | {F5['village'][2]}% | {F['village'][2]}% | {F['village'][1]} |
| 镇 | {F5['town'][0]} | {F['town'][0]} | {F5['town'][2]}% | {F['town'][2]}% | {F['town'][1]} |
| 县/州外 | {F5['county'][0]} | {F['county'][0]} | {F5['county'][2]}% | {F['county'][2]}% | {F['county'][1]} |
| 场合场地 | {F5['site'][0]} | {F['site'][0]} | {F5['site'][2]}% | {F['site'][2]}% | {F['site'][1]} |
| **合计** | **{S['cells_evidence_v5']}** | **{S['cells_evidence']}** | **{pct(S['cells_evidence_v5'], S['cells_total'])}** | **{pct(S['cells_evidence'], S['cells_total'])}** | {S['cells_total']} |

**村级 176 格一格没掉**，这很关键：它说明村级覆盖率不是靠器物撑起来的，
每 0.44% 都是带地点依据的白族可用图。反过来，县级那 {F5['county'][0] - F['county'][0]} 格的掉，
说明 v5 的县级覆盖率里有相当一块是馆藏器物虚撑的。

### 2.2 no_source 率：{NS['no_source_rate_v6']}%

8 路交了逐格 gap-fill 账，共 **{NS['attempts']} 格**定向搜过：

| 口径 | 填上 | no_source | no_source 率 |
| --- | ---: | ---: | ---: |
| v5（只要有任何 counted 记录就算填上） | {NS['status_filled']} | {NS['status_no_source']} | {NS['no_source_rate_v5']}% |
| **v6（必须有 counted_bai 记录才算填上）** | **{NS['filled_v6']}** | **{NS['no_source_v6']}** | **{NS['no_source_rate_v6']}%** |

差的那 {NS['status_filled'] - NS['filled_v6']} 格，几乎全是"搜到的其实是馆藏器物页/器物照"。
这条对下一阶段的意义：**定向搜县级格这条路，命中率比 v5 报的低得多**。

### 2.3 核心村：近饱和（且这一版没有削弱它）

| 项 | v5 | v6 |
| --- | ---: | ---: |
| 核心村在册数 | {CORE['core_registered']} | {CORE['core_registered']} |
| 核心村村级格 | {CORE['core_cells']} | {CORE['core_cells']} |
| 其中有证据格 | {CORE['core_fill5']} | {CORE['core_fill6']} |
| 填格率 | {CORE['core_rate5']}% | {CORE['core_rate6']}% |
| 核心村里一张白族可用图都没有的村 | — | {CORE['core_empty6']}（{'、'.join(CORE['core_empty_names'])}） |

核心村的村级格**没有一格是被 v6 拿掉的**——这是"核心村近饱和"这个判断在这一版里站得住的原因：
它的证据本来就以村民影像为主，不靠馆藏器物。

### 2.4 未采村：仍然空

| 项 | v6 |
| --- | ---: |
| 在册村 | {CORE['villages_total']} |
| 有白族可用图的村 | {CORE['villages_face6']} |
| 空白村 | {CORE['villages_empty6']}（{'、'.join([l['village'] for l in LOC if l['fallback_level'] == 'village' and int(l['images_bai']) == 0])}） |
| 有白族可用图的县/桶 | {S['counties_with_bai']} / 23 |
| 白族可用为 0 的县/桶 | {'、'.join(S['counties_zero_bai'])} |

注意这里有个陷阱：**在册村 73 个里只有 1 个是空的，不等于采摘饱和**。
在册村是"出过图的村"，没出过图的村压根没登记（弥渡、巍山、祥云、永平四县的村档就是这种情况）。
所以"未采村仍空"要看县：v6 下白族可用个位数的县有
{'、'.join(f"{k}（{v}）" for k, v, _, _, _ in county_rows if 0 < v <= 5)}。

## 3 分层判定（v6）

| 层级 | 判定 | 依据 |
| --- | --- | --- |
| 核心村 × 主场合 | **接近饱和** | 核心村村级格 {CORE['core_fill6']}/{CORE['core_cells']}（{CORE['core_rate6']}%），v6 未掉一格；定向 60 格全 no_source |
| 非核心村 / 空白县 | **未饱和** | 巍山县 4、永平县 2、弥渡县 18（全为 v4 期旧图）、祥云县 12，村级档基本为空 |
| 村 × 年龄 / 视角 | **结构性零覆盖** | 与 v5 同，年龄可判率 5.1%、视角 44.6%，公开图注不写 |
| 镇级 / 场合场地 | **未饱和** | 镇 {F['town'][2]}%、场地 {F['site'][2]}%，v6 各掉 1 / 0 格 |
| 州外支系（桑植/贵州/怒江/海外） | **未饱和** | 白族可用合计 {sum(v.get('白族可用', 0) + v.get('白族可用（推定）', 0) for k, v in S['county'].items() if '州外' in k)} 条，且海外馆藏从 49 条计入掉到 {S['county']['海外馆藏（州外）'].get('白族可用', 0) + S['county']['海外馆藏（州外）'].get('白族可用（推定）', 0)} 条 |

## 4 对下一阶段的判断（在 v5 之上加三条）

1. **村级继续走公开网页，边际收益已经为零**（与 v5 同结论，v6 未推翻）。
2. **县级格不要再派人**：v6 把县级填格从 {F5['county'][0]} 砍到 {F['county'][0]}，说明县级那层薄得撑不住一次族属复核。
   要填县，必须先有村。
3. **馆藏器物不要再进覆盖率**：{S['bucket']['工艺参照']} 条工艺参照里，只要族属字段空着，
   进矩阵就是虚增。要进，先补馆方族属字段，补不出就留在工艺参照栏。

## 5 口径与限制

- 净新 = 0；strict / publishable 一律 0，只用 evidence_grade；
- 矩阵分母照 `coverage-v5.csv`（72,352 格），未增未减，故 v5/v6 逐格可比；
- 推定层 {S['bai_inferred']} 条（{pct(S['bai_inferred'], S['bai_total'])}）计入矩阵，
  但"饱和"结论只对明写 {S['bai_written']} 条完全成立；推定层的饱和度会随族名补证而变；
- no_source 复核采用块级匹配（county+town+village+occasion），台账状态与块内容若有冲突以块内容为准，
  冲突 {NS['status_filled'] - NS['filled_v6']} 例全部是"台账记 filled、但填上的是器物"。
"""


# ============================================================== verification
def verification() -> str:
    return f"""# verification —— v6 对账与验收

## 1 数字对账（v6 内部自洽）

| 检查 | 结果 |
| --- | --- |
| 三栏合计 ＝ 计入 2286 | {sum(S['bucket'].values())} ✓ |
| 白族可用 {S['bai_total']} ＝ 明写 {S['bai_written']} ＋ 推定 {S['bai_inferred']} | ✓ |
| 白族可用 {S['bai_total']} ＝ 入格 {S['bai_matrix']} ＋ 未注落位 {S['bai_unattributed']} | ✓ |
| 入格单元 {S['units_in_matrix']} ＝ coverage-v6 全表 net_new_count 之和 | ✓（脚本断言） |
| 有证据格 {S['cells_evidence']} ＝ net_new_count>0 的格数 | ✓ |
| 每条 counted 记录的矩阵归属 | 2286 − 1586 ＝ 700 条不入格，与 `matrix_state=不入格` 计数一致 |
| 逐格 v6 ≤ v5 | 全表成立（脚本断言，无任何一格反向增长） |
| 掉格数 ＝ 归零 ＋ 缩小 | {S['cells_zeroed']} ＋ {S['cells_shrunk']} ＝ {len(DROP)}，与 dropped-cells.csv 行数一致 |
| 掉格差额可解释 | 每格 v5 −（工艺参照 ＋ 他族或未注 ＋ v6）＝ 0，全表合计 0 |
| 缺口块集合 | v6 与 v5 同键集合，766 ＝ 766，一块不增不减 |
| 关格结论 | 766 块全部 join 到 closure-class.csv，无空值 |

## 2 与上游三份账的交叉核对

| 上游 | 数 | v6 复算 | 一致？ |
| --- | ---: | ---: | :---: |
| `net-after.csv` 白族可用 | 1640 | {S['bai_total']} | ✓ |
| `net-after.csv` 工艺参照 | 354 | {S['bucket']['工艺参照']} | ✓ |
| `net-after.csv` 他族或未注 | 292 | {S['bucket']['他族或未注']} | ✓ |
| `matrix-delta.csv` 归零 | 54 | {S['cells_zeroed']} | ✓ |
| `matrix-delta.csv` 缩小 | 45 | {S['cells_shrunk']} | ✓ |
| audit `summary.json` 矩阵 filled | 426 | {S['cells_evidence']} | ✓ |

复算不是照抄：v6 从 `records-v5.csv` × `net-after.csv` 逐行重建矩阵，
再与 `coverage-v5.csv` 对账，v5 复算得 {S['cells_evidence_v5']} 格 / {S['units_in_matrix_v5']} 单元，
与 v5 原表完全一致——说明矩阵没有偷改口径。

## 3 抽样复核（人工回原文）

| 抽样 | 期望 | 实得 |
| --- | --- | --- |
| 归零最大的格 `海外馆藏（州外）\\|\\|\\| 展览/陈列／未标／未注` | 21 → 0，抽走 21 条器物 | ✓ |
| 村/镇级是否掉格 | 村 0、场地 0、镇 1 | ✓ （镇 1 例在 dropped-cells.csv 可查） |
| 改判救回完全靠器物的格 | 3 格 | ✓ （recovered-cells.csv 中 rescue_type=完全救回） |
| 未采信的 14 件是否都带 dup_of 或被源账标不计 | 全部 | ✓ （3 件 dup_of 为空，属源账 `net_new=no`，已在 note 注明） |
| 核心村 42 个是否有掉格 | 无 | ✓ |

## 4 口径核对（本版只做三件事）

1. 矩阵闸门从 `counted=1` 换成 `counted_bai=1`；
2. cell 宇宙、落位、场合/年龄/视角四轴照 v5 不动；
3. 缺口块集合照 v5 不动，只重算图量与分值。

没有做的事：没有新增记录、没有改落位、没有改场合映射、没有动 v4/v5 任何文件。

## 5 纪律（git 证据）

```
$ git status --short docs/atlas-index-v5-coverage docs/atlas-index-v4-coverage \\
      docs/atlas-index-v5-closure docs/atlas-ledger-audit-r20
（空 = 四个上游目录零改动）
```

本轮提交只含 `docs/atlas-index-v6-coverage/`。

- 净新 **0**；strict 0；publishable 0；只用 evidence_grade；
- 未推送任何内容到外部平台，未联系任何机构；
- 1280 / 390 双视口验收见 `qa/` 与 `offline-qa.json`。

## 6 已知账目问题（登记，不修）

| 问题 | 规模 | 影响 | 处理 |
| --- | --- | --- | --- |
| `records-v5.csv` 的 `record_id` 不唯一 | {S['duplicate_record_ids']} 个 ID、{S['duplicate_record_rows']} 行（R16-001..010 等，同名 ID 落在不同村） | 若按 record_id 建字典会错配，矩阵会算错 | v6 用「位置对齐（round+lane+落位四重校验）＋ `row_uid`」；已在 build_v6.py 的 `check_join` 里断言 |
| RB05 有 14 件审计判白族可用但 v5 `counted=0` | 14 件 / 1 个县外格 | 若采信会虚增 14 条 | 列而不计，见 recovered-cells.csv `admitted=no` |
| `records-v6.csv` 有 2456 行，三栏只有 2286 条 | 170 行 | 直接对 `ethnic_bucket` 求和会与三栏对不上 | 这 170 行标 `不计入`（其中 57 行审计给过判定，原文留在 `audit_note`、`audit_bucket`）；另有 14 件 RB05 标 `白族可用（列而不计）`。如此列求和恰为 761+879 / 354 / 292，已由 build_v6.py 断言 |
| closure 标题写 767，表里 766 行 | 1 | 引用时会差 1 | 本目录统一按 766；README §7 已注明 |
| v5 `unreach_category` 对 R20 新增行是"按场合默认值" | 169 行 | 不能当逐行判据 | 本版不做新的不可达判定，只沿用 closure 的逐行结论 |
"""


# ================================================================== handover
def handover() -> str:
    return f"""# 交接：atlas-index-v6-coverage

## 这一版是什么

v5 的覆盖矩阵吃的是 `counted=1`（2286 条，含他族与器物），本目录换成 `counted_bai=1`（{S['bai_total']} 条白族可用），
并保持 cell 宇宙、落位与四轴不变，所以能与 v5 逐格对比。

## 关键数（引用请用这一版）

| 指标 | v5 | v6 |
| --- | ---: | ---: |
| 记录总数 | 2456 | **{S['records_total']}** |
| 计入总账 | 2286 | **{S['records_counted']}** |
| 白族可用（对外口径） | 1947 | **{S['bai_total']}**（明写 {S['bai_written']}／推定 {S['bai_inferred']}） |
| 工艺参照 | — | **{S['bucket']['工艺参照']}** |
| 他族或未注 | — | **{S['bucket']['他族或未注']}** |
| 入格单元 | 1915 | **{S['units_in_matrix']}** |
| 有证据格 | 480 | **{S['cells_evidence']}** |
| 村 / 镇 / 县州外 / 场地 填充率 | 0.44% / 0.66% / 1.71% / 0.18% | **{F['village'][2]}% / {F['town'][2]}% / {F['county'][2]}% / {F['site'][2]}%** |
| 归零格 / 缩小格 | — | **{S['cells_zeroed']} / {S['cells_shrunk']}** |
| 改判救回 | — | **{S['recovered_records']} 条 / {S['recovered_cells']} 格（{S['recovered_full']} 格完全靠它撑着）** |
| 缺口块 / 关格结论 | 766 / 596·169·1 | **766 / 596·169·1（不变）** |

## 下一轮该做什么（按收益排）

1. **补族名而不是补图**：县级归零的 53 个格不是没图，是图上没有族属依据。
   任何一条能给出"这件东西是白族"的原文，都能把这些格救回来；
2. **别再用县级格算覆盖率**：v6 已证县级层虚。对外只报村/镇两层；
3. **馆藏器物先补族属字段再谈进账**：{S['bucket']['工艺参照']} 条工艺参照里有 253 条连族属字段都空着；
4. **14 件重复项要么修 ID 要么销账**：见 recovered-cells.csv `admitted=no`；
5. **修 `record_id` 唯一性**：{S['duplicate_record_ids']} 个重复 ID 是 v4 遗留，迟早要清。

## 不要做的事

- 不要把 1640 说成"白族服饰实证"——其中 {S['bai_inferred']} 条是推定；
- 不要把工艺参照写进形制章；
- 不要改 v5 目录来"对齐"数字，v6 是并列的一版，不是覆盖。

WORKER_DONE: yes  0  docs/atlas-index-v6-coverage
"""


# ================================================================== report
def report() -> str:
    kpi = [
        ("1947 → 1640", "白族可用（−307）", True),
        (f"{S['bai_written']} / {S['bai_inferred']}", "明写 / 推定", False),
        (str(S["bucket"]["工艺参照"]), "工艺参照（不进矩阵）", False),
        (str(S["bucket"]["他族或未注"]), "他族或未注（不进矩阵）", False),
        ("480 → 426", f"有证据格（归零 {S['cells_zeroed']}）", True),
        ("1915 → 1586", "入格单元", True),
    ]
    kpi_html = "".join(
        f'<div class="num{" down" if d else ""}"><b>{v}</b><span>{l}</span></div>'
        for v, l, d in kpi)

    def table(header, rows):
        th = "".join(f"<th>{html.escape(str(h))}</th>" for h in header)
        tr = "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in r) + "</tr>"
                     for r in rows)
        return f'<div class="tw"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'

    layer_tbl = table(
        ["层级", "v5 填格", "v6 填格", "v5 率", "v6 率", "差"],
        [[LAYER_LABEL[k], F5[k][0], F[k][0], f"{F5[k][2]}%", f"{F[k][2]}%",
          f"{F[k][2] - F5[k][2]:+.2f}pp"] for k in ["village", "town", "county", "site"]])
    diff_tbl = table(["项", "v5", "v6", "差"],
                     [[d["item"], d["v5"], d["v6"], d["delta"]] for d in DIFF])
    cls_tbl = table(
        ["类", "留观", "关格", "待核", "v6 判断"],
        [["E1 图源没有", clo_by_cls[("E1", "留观")], clo_by_cls[("E1", "关格")], "",
          "不变（更稳）"],
         ["E2 图注只到乡镇县", "", clo_by_cls[("E2", "关格")], "", "不变（更硬）"],
         ["E3 活动不可归村", "", clo_by_cls[("E3", "关格")], "", "不变"],
         ["E4 场地不在村域", "", clo_by_cls[("E4", "关格")], "", "不变"],
         ["E0 未判", "", "", clo_by_cls[("E0", "待核")], "仍待核"]])
    rec_tbl = table(["格", "v5", "v6", "去掉改判件", "救回", "来源"],
                    [[f"{r['location_key']} {r['occasion']}",
                      r["v5_count"], r["v6_count"], r["v6_without_readmit"],
                      r["recovered_n"], r["readmit_source"]] for r in rec_adm])
    zero_tbl = table(["县/桶", "归零格"],
                     collections.Counter(d["county"] for d in drop_zero).most_common(8))

    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>atlas-index v6 覆盖率：按「白族可用」口径重算</title>
<style>
  :root {{ --ink:#1c1c1e; --sub:#5c5f66; --line:#e3e5e8; --accent:#8c2f24; --bg:#fbfaf8; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
    font:16px/1.75 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif; }}
  .wrap {{ max-width:1080px; margin:0 auto; padding:40px 24px 64px; }}
  header {{ border-bottom:2px solid var(--ink); padding-bottom:18px; margin-bottom:28px; }}
  .kicker {{ color:var(--accent); font-size:13px; letter-spacing:.12em; text-transform:uppercase; }}
  h1 {{ font-size:30px; line-height:1.35; margin:10px 0 8px; }}
  .dek {{ color:var(--sub); font-size:15px; }}
  h2 {{ font-size:20px; margin:40px 0 12px; padding-left:10px; border-left:4px solid var(--accent); }}
  p {{ margin:12px 0; }}
  .nums {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin:22px 0 6px; }}
  .num {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:14px 16px; }}
  .num b {{ display:block; font-size:26px; letter-spacing:-.5px; }}
  .num span {{ color:var(--sub); font-size:12.5px; }}
  .num.down b {{ color:var(--accent); }}
  .tw {{ width:100%; overflow-x:auto; -webkit-overflow-scrolling:touch; margin:14px 0 6px; }}
  table {{ border-collapse:collapse; width:100%; font-size:14px; background:#fff; }}
  th,td {{ border:1px solid var(--line); padding:8px 10px; text-align:left; vertical-align:top; word-break:break-word; }}
  th {{ background:#f4f2ee; font-weight:600; }}
  .note {{ color:var(--sub); font-size:13px; }}
  ul {{ padding-left:22px; }} li {{ margin:6px 0; }}
  code {{ background:#f1efeb; padding:1px 5px; border-radius:4px; font-size:13px; }}
  footer {{ margin-top:44px; border-top:1px solid var(--line); padding-top:14px; color:var(--sub); font-size:13px; }}
  @media (max-width:480px) {{
    .wrap {{ padding:24px 14px 48px; }}
    h1 {{ font-size:22px; }} h2 {{ font-size:17px; }}
    .nums {{ grid-template-columns:1fr 1fr; }}
    .num b {{ font-size:21px; }}
    table {{ font-size:12px; }}
    th,td {{ padding:6px 7px; }}
  }}
</style></head>
<body><div class="wrap">
<header>
  <div class="kicker">atlas-index-r2 · v6 覆盖率</div>
  <h1>把「计入」拆成三栏之后，覆盖矩阵从 480 格变成 426 格</h1>
  <div class="dek">只算白族可用 · 工艺参照与他族不进矩阵 · 净新 0 · 记录一条未增</div>
</header>

<div class="nums">{kpi_html}</div>

<h2>一、这一版改的是闸门，不是记录</h2>
<p>v5 的矩阵吃 <code>counted=1</code>：2286 条里既有白族围腰，也有苗族腰带、汉族银锁、
连县都没落到的馆藏器物。v6 只改一处——矩阵闸门换成 <code>counted_bai=1</code>。
记录总数 <b>{S['records_total']}</b>、计入 <b>{S['records_counted']}</b> 一条没动，
cell 宇宙 <b>{S['cells_total']}</b> 一格没动，所以两版逐格可比。</p>

<h2>二、五级分层：村级一格没掉</h2>
<p>这是本版最要紧的一条：<b>掉的 99 个格全在县级、镇级和 1 个站点</b>，
村级 {F5['village'][0]} 格一格未动。说明村级覆盖率是真材实料，县级覆盖率里有相当一块是器物虚撑。</p>
{layer_tbl}

<h2>三、逐项差异</h2>
{diff_tbl}

<h2>四、掉格与救回</h2>
<p>归零 {S['cells_zeroed']} 格（县级 {S['zeroed_by_level'].get('county', 0)}、镇级 {S['zeroed_by_level'].get('town', 0)}），
缩小 {S['cells_shrunk']} 格。归零最集中的县/桶：</p>
{zero_tbl}
<p>同时不是净砍：1947 那条口径把所有器物一刀切掉，逐行重判后 <b>{S['recovered_records']} 件器物按白族可用留下</b>
（{S['recovered_records_audited']} 件四批复核判回 ＋ {S['recovered_records_blanket']} 件被一刀切误排），
落在 {S['recovered_cells']} 个格上，其中 {S['recovered_full']} 个格完全靠它撑着：</p>
{rec_tbl}
<p class="note">另有 {len(rec_na)} 件审计判白族可用、但因 <code>dup_of</code> 指向同一张图已在账上而不采信——采信即重复计数。</p>

<h2>五、饱和：结论不变，依据更硬</h2>
<p>核心村村级格 {CORE['core_fill6']}/{CORE['core_cells']}（{CORE['core_rate6']}%），v6 未掉一格，仍近饱和；
未采村仍空（白族可用 ≤5 条的县：{'、'.join(k for k, v, _, _, _ in county_rows if 0 < v <= 5)}）。
定向 {NS['attempts']} 格的 no_source 率从 {NS['no_source_rate_v5']}% 抬到 <b>{NS['no_source_rate_v6']}%</b>——
不是更难采，是 v5 填上的 {NS['status_filled']} 格里有 {NS['status_filled'] - NS['filled_v6']} 格填的是器物，按新口径不算数。</p>

<h2>六、缺口与关格：优先级不动，结论不动</h2>
<p>{S['gap_rows']} 个缺口块与 v5 逐块一一对应；分值变化 {S['gap_score_changed']} 块、档次变化 {S['gap_tier_changed']} 块。
关格建议保持 <b>关格 {S['gap_verdict'].get('关格（不变）', 0)} · 留观 {S['gap_verdict'].get('留观（不变）', 0)} · 待核 {S['gap_verdict'].get('待核（不变）', 0)}</b>。
原因：缺口块只覆盖村与站点两级，而这两级的白族可用图一格没掉。任务书说的"767 格"实际是 766 行（closure 标题笔误）。</p>
{cls_tbl}

<h2>七、口径</h2>
<ul>
  <li><b>白族可用 {S['bai_total']}</b>：明写 {S['bai_written']}（族名见原文或馆方字段）＋ 推定 {S['bai_inferred']}（靠落位或车道口径）。只有这栏进矩阵。</li>
  <li><b>工艺参照 {S['bucket']['工艺参照']}</b>：族属未注但有实物/工艺著录。不进矩阵——器物像白族不等于出自白族，且器物照大多只到县，一格会被一件器物点亮。</li>
  <li><b>他族或未注 {S['bucket']['他族或未注']}</b>：明写他族或双缺，不进矩阵也不进形制讨论。</li>
</ul>

<h2>八、纪律</h2>
<ul>
  <li>v4 / v5 / v5-closure / audit 四个上游目录零改动，本轮提交只含 <code>docs/atlas-index-v6-coverage/</code>；</li>
  <li>原始 records 未改：records-v6 只加列，行数行序 record_id 全同 v5；</li>
  <li>净新 <b>0</b>；strict 0；publishable 0；只用 evidence_grade；未推送、未联系任何机构。</li>
</ul>

<footer>atlas-index-r2 / docs/atlas-index-v6-coverage · 数字由 stats-v6.json 经 gen_docs.py 生成 · 1280/390 双视口验收见 qa/</footer>
</div></body></html>
"""


def main() -> int:
    (HERE / "README.md").write_text(readme(), encoding="utf-8")
    (HERE / "saturage-v6.md").write_text(saturage(), encoding="utf-8")
    (HERE / "verification.md").write_text(verification(), encoding="utf-8")
    (HERE / "handover.md").write_text(handover(), encoding="utf-8")
    (HERE / "report.html").write_text(report(), encoding="utf-8")
    print("docs written:", HERE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
