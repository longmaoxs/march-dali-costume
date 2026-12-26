# verification.md —— 对账与验收记录

全部数字均由脚本从落盘表直接算出，不是手抄。每条给出**命令级**复算方式，便于他人重跑。

## 1 格宇宙同键（72352）

```
coverage-v7 行数 = 72352
v6 键集 == v7 键集            → True
v7 内重复键                    → 0
133 地点 × 17 场合 × 8 年龄 × 4 视角 = 72352
```
**结论**：格键与 v6 逐一相同，0 多 0 少。

## 2 图幅复算（records ↔ coverage 双向对得上）

```
用 records-v7 中 counted_bai=1 且 matrix_state=入格、unit_type ∈ {image, image-url} 的行按
(location_key, occasion, age_band, angle) 聚合 → 与 coverage-v7.net_new_count 逐格比较
mismatch = 0 ；合计 1586
文本层：unit_type ∈ {text, object} 聚合 vs coverage-v7.text_count → mismatch = 0 ；合计 150
```
1586 ＋ 150 ＝ **1736** ＝ `bai_matrix`，与 stats 一致。

> 注意 `unit_type` 有四值：`image` 2449、`image-url` 58、`text` 223、`object` 91。
> 复算必须把 `image-url` 算进图像层——它是「只有图片地址、无本地文件」的幅，仍是一幅。

## 3 图像层四层级对账（不许变）

| 层级 | v6 | v7 | 丢失 |
| --- | ---: | ---: | ---: |
| 村 | 176 | 176 | 0 |
| 镇 | 131 | 131 | 0 |
| 县／州外 | 114 | 114 | 0 |
| 场合场地 | 5 | 5 | 0 |
| 合计 | 426 | 426 | 0 |

`cells_lost = 0`：v6 的 426 个有证据格在 v7 中键完全相同、计数完全相同。
**填充率不变**是设计结果，不是漏算：本轮九路无一张新图（见 §4）。

## 4 图像层为何一格未动（可复核）

```
atlas-r20-heqing-benzhu/…/evidence.csv 20 帧 sha256
vs records-v6 的 sha256 集合  → 命中 20/20
```
20 帧全部命中库内 → `counted=0`、`dup_reason=sha_equal`；
另 `unknown-location.csv` 31 幅无村名原文依据 → `counted=0`。
两路合计 51 行不计入，故净新 0，图像层自然不动。

## 5 记录账

| 项 | 值 | 复核方式 |
| --- | ---: | --- |
| records-v7 行数 | 2821 | `wc -l` ＝ 2822 含表头 |
| v6 行数 | 2456 | 未删一行，`round != R21` 行数 ＝ 2456 |
| R21 新行 | 365 | `round == R21` |
| 计入 | 2592 | `counted == 1` |
| 未计入 | 229 | `counted == 0`，且**每条都有 `dup_of` 或 `count_reason`（无理由者 0 条）** |
| 净新 | 296 | `sum(net_new)`；分路合计 12＋57＋0＋33＋80＋38＋28＋0＋21＋27 |

**已知且不修的一点**：`record_id` 与 v6 一样**不唯一**（v6 自身即有 11 个重复 id，同一 id 出现在不同 round／lane 的同一图的不同叙事用途）。
行的唯一标识沿用 v6 的 `row_uid`，本轮不重新编号以免打断既有引用。

## 6 计数器自检

| 检查 | 结果 |
| --- | --- |
| `strict`／`publishable` 非 0 的行 | **0**（dims-inventory-v7 431 行全 0／0） |
| `ready` 列 | **不存在**（不判 ready，不开画） |
| `evidence_grade` 取值 | 仅 A／B／C／D |
| `recall_value=yes` | records 70 行；dims 8 行 |
| 判重行带 `dup_of` | 全部 |
| 未计入行带理由 | 全部 |
| 白族可用合计 | 874 ＋ 916 ＝ 1790 |
| 白族可用未落格 | 54（＝ v6 的 54，新记录无一落空） |

## 7 RB 复核与 53 个归零县级格

```
rb-recheck.csv    416 行：维持（无新增证据）339 ／ 维持（同族新证据未改判）75 ／ 维持（他族）2 ／ 翻案 0
county-ethnic-fill.csv 115 行覆盖 53 格：留「未注」109 ／ 确认他族 6 ／ 补「白族」0
```
两表均**只登记**，未改 `docs/atlas-ledger-audit-r20/*` 与 v6 任何记录。
「补白族 0」是修正误匹配后的结论（早前脚本曾报 4，因「非白族确认」含「白族」二字、地点名「贵州白族」自带族名而误判；
现改为：只读上游题注原文、先剔除否定式再判）。

## 8 勘误三处

```
errata-applied.csv 13 行 = E1(3) + E2(7) + E3(3)
dims-inventory-v7.csv 431 行（与上游同键同序），新增 recall_value / status / superseded_by / errata_id
MF01: value_cm 空、n_cm=0、status=no_source、grade=D
D022→superseded_by D023(16)；D055→superseded_by D056(33)；O05=16、O06=33；ODN-VEST-01=33 且 status=transferred_error
```
比对：`dims-inventory.csv`（上游 431 行）与 `dims-inventory-v7.csv` 行数、`rec_id` 序列完全一致，只有上述字段变化。

## 9 双视口验收（report/index.html，离线单文件）

`python3 shots.py` 输出：

| 视口 | scrollWidth | bodyWidth | clientWidth | overflow | 表格被挤压 | 图片 | 外链 | 脚本 | h2 | 缺关键数字 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1280×900 | 1280 | 1280 | 1280 | **0** | 0 | 0 | 0 | 0 | 7 | 无 |
| 390×844 | 390 | 390 | 390 | **0** | 0 | 0 | 0 | 0 | 7 | 无 |

`PASS 1280/390 overflow=0`；截图 `report/view-1280.png`、`report/view-390.png`；机读结果 `report/offline-qa.json`。
关键数字（2821／2456／296／1790／1736／1640／426／72352／176／131／114／53／416／0）在两个视口的正文里都能检索到。

## 10 离线与只读

- 报告无 `<script>`、无 `<img>`、无任何 `href`／`src` 指向外部。
- 九路源表**只读**：`git status` 在兄弟 worktree 上无改动（本轮未写入其目录）。
- 未推送、未联系机构、未登录、未绕墙、未买书；**未检索外网**（仅回读了上一轮已落盘的回查结论作为依据）。

## 11 已知瑕疵（不掩盖）

1. `record_id` 不唯一（继承 v6 的 11 个重复 id），以 `row_uid` 为行键。
2. `stats-v7.json` 的 `net_new_by_lane` 无 `r21-benzhu-frames` 键——该路净新 0，键被省略而非漏算（`new_rows_by_lane` 有该路 51 行）。
3. 「鹤庆县甸南」与 133 地点表「剑川县甸南镇」同名不同县：不据以移县，落鹤庆县（county 级）并在 `placement_note` 记明。
4. 文本层只补 150 单元、21 格，覆盖仍薄（0.45% 量级），不得据此声称覆盖改善。


## 附：协调方补验（2026-12-26，非本路作业，只核不改数）

1. **矩阵自算复核**：`coverage-v7.csv` 72352 行；`net_new_count>0` 的格 **426**，按 `fallback_level` 拆 **村 176／镇 131／县 114／场地 5**，与 v6 逐层一致；`text_count>0` 的格 **21**（其中新填 10），与 README §3 相符。
2. **本主／太子会 20 帧**：sha256 在 v6 库命中 **0/20 新品**，该路原报「净新 20 幅」在索引层应为 **0 幅**，以 sha 对账为准。
3. **器物路帧数对账（本次实测）**：`atlas-collection-r20-accessories/included/` 现有 **33 个 jpg**，`evidence.csv` 只有 **32 行**（编号 R20-AC-01…33，**缺 R20-AC-20 行**）。33 张里 **32 张 sha256 命中 v6 记录**，唯一未命中的 `R20-AC-20.jpg`（38257 B）**既不在 v6 也不在 v7**，属孤立文件、未计入任何一行。故器物路原报「净新 15 帧」同为 **0 张新图**，其价值在 28 条器物记录（文本层已按 28 行计入）。
4. **结论**：v7 的图像层是**真正的 0 增量**，与「采集饱和」判断一致；本轮 +296 条净新全部落在文本／器物记录层。
5. **待器物路处理（本索引不改上游目录）**：`R20-AC-20.jpg` 补齐 evidence 行或移出 `included/`；无论哪种，均不改变本表任何计数。
