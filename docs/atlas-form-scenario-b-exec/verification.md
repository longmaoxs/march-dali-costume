# 验收记录 · B 案执行算账（atlas-form-scenario-b-exec）

2026-12-26（**第三轮：甸南成套组重算**）。验收对象：六张 CSV、六份文档、离线报告与双视口截图。**下面每一条都是实测，不是复述。**

---

## 一 · 六张表（逐张生成，带断言）

| 表 | 行数 | 列数 | 一行是什么 | 关键断言 |
| --- | ---: | ---: | --- | --- |
| `b-cell-matrix.csv` | 51 | 26 | 一个"支系×部件×具名形制"格的 ①②③ ＋ ① 原判／变化／alt ＋ ② 来源组 ＋ 级别（主算与 alt） | 总数 51、支系 9、头饰 15、① 与上游 `c1_after` 逐格一致、① 变动格恰为 4 格、甸南五格 `c2_source` ∈ {单源, —} 且 `c2_group` 均写明"一套 10 件" |
| `b-two-readings.csv` | 51 | 15 | 同一格在主算与 alt 两套读法下的 ①／级别／开画并列 | 51 行、`reading_gap` 只在 2 格非"—" |
| `b-open-list.csv` | 4 | 15 | 一个能开画的格：证据行、缺哪一项、允许画什么、不许画什么 | 4 格 / 3 支、器物级 **0**、部件级 **4**、整套级 0、全部单源 |
| `b-alt-open-list.csv` | 4 | 15 | alt 读法下的开画清单 | 4 格、器物级 **1**（且必须是周城冠）、部件级 3 |
| `b-blocked.csv` | 47 | 12 | 一个过不了的格：卡第几项（自动推导）、卡哪条证据、补什么、可行性 | 47 格、`blocked_at` 与 ①②③ 取值一致 |
| `b-diannan-metrics.csv` | 10 | 12 | 甸南成套组一件的量目：`measures` 原样搬自上游，另加量的是什么／量法／是否主尺寸／怎么用 | 10 行、`dn_id` 为 DN-01…DN-10、**恰 1 件（首饰）不入格**、落格集合恰 5 格、台账内不出现"独立源／第二源／真双源"字样 |

生成入口：`build_tables.py`。**① 不再由本脚本自判**——每次运行都读 `docs/atlas-frames-linkage-v1/one-frame-checklist.csv` 的 `c1_after`，并逐格断言相等。**甸南量目也不由本脚本改写**——`measures` 列直接从 `atlas-r20-film` 的 `dn-suit.csv` 读入。

```text
$ python3 docs/atlas-form-scenario-b-exec/build_tables.py --check
OK b-cell-matrix 51 行 / b-open-list 4 行 / b-blocked 47 行 / b-two-readings 51 行 /
   b-alt-open-list 4 行 / b-diannan-metrics 10 行
OK 断言全过：51 格 / ① 0-7-44 / 主算开 4 格(器物级 0·部件级 4) / alt 开 4 格(器物级 1) /
   卡 47 / 3 支 / 单源 4 真双源 0 / 整套级 0 / 甸南成套组 10 件=1 来源组
```

### 断言清单（第三轮 13 组，第 13 组为新增）

1. **支系与格数**：支系 9、总格 51、开画＋卡住 = 51、`cell_id` 无重复。
2. **头饰展开**：头饰列 15 格；九支非头饰各 4 格。
3. **开画算术**：4 格 / 3 支、支系集 = {diannan, heqing, zhoucheng}；**器物级 0**、部件级 4、整套级 0；卡住 47。
4. **① 分布**：pass 0 / band 7 / blank 44。
5. **① 与上游一致**：逐格 `c1 == one-frame-checklist.csv` 的 `c1_after`。
6. **① 变动格集合**：恰为 {周城冠, 周城上衣, 周城下装, 周城鞋}——多一格少一格都算失败（防止悄悄改数）。
7. **alt 读法**：alt 开画 4 格、器物级 1（且只能是周城冠）、部件级 3；两套读法表 51 行。
8. **与上一轮对齐**：`by-branch-verdict.csv` 的 `B_parts` 合计 4、`B_open` 支系集一致。
9. **单源／真双源**：开画格单源 4、真双源 0；真双源集合 = {周城上衣, 周城围腰} 且都未开画。
10. **严格量**：任何行不得出现 `ready=1`／`publishable=1`。
11. **卡住格完整性**：每条有"卡哪条证据""补什么"，`fix_feasibility` 在册。
12. **②③ 分母**：③ 通过 16 格、② 有数 11 格（10 pass + 1 band）——与第一轮相同。
13. **第三轮：甸南成套组 = 1 个来源组**（本组含 6 条）：dn-suit 10 行、dn_id 序列为 DN-01…DN-10、恰 1 件不入格、落格集合恰 5 格、甸南五格 `c2_source` 只能是"单源"或"—"、`c2_group` 必须含"一套 10 件"、③ 必须全 pass、甸南开画格只能是 `b-diannan-head-cap` 且级别必须是部件级、该格 ① 必须是 band（**防"文本变强就把 ① 判过"**）、台账内不得出现"独立源／第二源／真双源"字样。

### 逐支系（主算；第三轮后与第二轮完全相同）

| 支系 | 格数 | 器物级 | 部件级 | 不可画 |
| --- | ---: | ---: | ---: | ---: |
| 云龙（含长新关坪） | 5 | 0 | 0 | 5 |
| 甸南（剑川／鹤庆交界） | 8 | 0 | 1 | 7 |
| 周城（大理） | 6 | **0**（原 1） | **1**（原 0） | 5 |
| 喜洲（大理） | 5 | 0 | 0 | 5 |
| 凤羽（洱源） | 5 | 0 | 0 | 5 |
| 邓川右所（洱源） | 5 | 0 | 0 | 5 |
| 鹤庆（松桂六合，含甸北） | 7 | 0 | 2 | 5 |
| 兰坪（含拉玛／那马） | 5 | 0 | 0 | 5 |
| 金华（剑川） | 5 | 0 | 0 | 5 |
| **合计** | **51** | **0** | **4** | **47** |

判据三维分布（51 格）：① pass 0 / band 7 / blank 44；② pass 10 / band 1 / blank 40；③ pass 16 / blank 35。**第三轮未改任何一格的分值**，只改甸南五格的「依据文本」与甸南盘盘帽的「允许画什么」。

---

## 二 · 离线报告（单文件，1280／390 双视口）

```text
$ python3 docs/atlas-form-scenario-b-exec/build_report.py
OK report.html：8 张表 / 74485 字节
  表格期望：8（关键数、口径、矩阵、两套读法、甸南量目、开画、卡住、许可门）

$ python3 docs/atlas-form-scenario-b-exec/verify_viewports.py
{"verdict": "PASS", "failures": [],
 "csv_rows": {"b-cell-matrix.csv": 51, "b-open-list.csv": 4, "b-blocked.csv": 47,
              "b-diannan-metrics.csv": 10},
 "dom_rows_expected": [13, 4, 51, 2, 10, 4, 47, 4]}
1280: clientWidth=1280 scrollWidth=1280 表 8 行 [13, 4, 51, 2, 10, 4, 47, 4] 高 11217px overflow=0
390:  clientWidth=390  scrollWidth=390  表 8 行 [13, 4, 51, 2, 10, 4, 47, 4] 高 70255px overflow=0
```

### 实测项（两视口各一遍，断网 `set_offline(True)` ＋ `file://`）

| 项 | 1280 | 390 | 判据 |
| --- | --- | --- | --- |
| 横向溢出 | 0 px | 0 px | `scrollWidth == clientWidth` |
| `<img>` / `<link>` / `<script>` / `<iframe>` | 0 / 0 / 0 / 0 | 同 | 无外部资源 |
| 外部请求 | 0 条 | 0 条 | 请求监听器记录为空 |
| 表格数 | 8 | 8 | 关键数／口径／51 格矩阵／两套读法／**甸南量目**／开画／卡住／许可门 |
| 行数 | [13,4,51,2,10,4,47,4] | 同 | 与 CSV 行数逐张对齐（关键数 13 行、两套读法 2 行汇总、甸南量目 10 行） |

**报告 sha256**：`6e4ca8e385f267958adfec08afde2af35c52fa072b7299530d5bb35d8a9f71a8`
（`docs/report.html` 与 `build/report.html` 同值，同一次生成）

### 截图

| 视口 | 文件 | 尺寸 | 结论 |
| --- | --- | --- | --- |
| 1280 | `build/atlas-form-scenario-b-exec/review-1280.png` | 1280×11217 | 8 张表齐、中文表头、无裁切 |
| 390 | `build/atlas-form-scenario-b-exec/review-390.png` | 390×70255 | 单列卡片、字段名齐全、无右裁切 |

（`build/` 不入库，与前几轮一致；可用 `verify_viewports.py` 一键重出。）

---

## 三 · 数字核对（每个数都能回到原表）

| 数 | 值 | 回到哪张表 |
| --- | --- | --- |
| 试算格数 | 51 | `b-cell-matrix.csv` 行数；= 9×5 − 9 + 15 |
| 能开画 | 4 格 / 3 支 | `b-open-list.csv`；支系集 {zhoucheng, diannan, heqing} |
| 器物级 / 部件级 / 整套级 | **0 / 4 / 0** | 同上 `level` 列（第一轮是 1/3/0） |
| 卡住 | 47 | `b-blocked.csv` 行数 |
| 开画格单源 / 真双源 | 4 / 0 | `b-open-list.csv` 的 `source_class` 列 |
| 全网格真双源 | 2（周城上衣 IC22、周城围腰 IC08） | `texts-r20-multisource/independent-count.csv` tier=2＋ |
| ① pass / band / blank | **0 / 7 / 44** | `b-cell-matrix.csv` `c1` 列；与 `one-frame-checklist.csv` 的 `c1_after` 逐格相等 |
| ① 变动格 | 4（周城冠 pass→band；上衣／下装／鞋 blank→band） | 同上 `c1_prev` 与 `c1` 两列 |
| ② 有数格 | 11（10 pass + 1 band） | 同上 `c2` 列（**未动**） |
| ③ 通过格 | 16 | 同上 `c3` 列（**未动**） |
| 甸南成套组 | **10 件 = 1 个来源组**；落 5 格；1 件（首饰）不入格 | `b-diannan-metrics.csv`；`dn-suit.csv`（10 行）＋`passages.csv`（`WS20-DN-01…10`，书页 174–175） |
| 甸南 ② 源数 | 甸南 5 格：2 格 `pass`（盘盘帽、围腰）、3 格 `blank`；**全部单源** | `b-cell-matrix.csv` `c2`／`c2_source`／`c2_group` 三列 |
| 登记帧 | 326 行 / 316 独立 / 89 帧在照片册 | `atlas-frames-linkage-v1/frame-inventory.csv`、`01-evidence/photos/*.yaml`（91 个 yaml − 2 个 `_index.yaml`） |
| 同件组 | 27 组（硬同件 20） | `atlas-frames-linkage-v1/same-object-groups.csv` |
| 三面齐全 | 1 组（周城冠 Z23） | `atlas-frames-linkage-v1/README.md` §五句话 2–3 |
| 登记照许可档位 | internal-only 71 / redistributable 10 / reference-only 4 / 未标 6（共 89 帧） | `01-evidence/photos/*.yaml` 逐条统计 |
| V&A 四件条款 | 非 CC／无再分发／A5·4000 册／封面属商业条款 | `recheck-r20-va-hats/license.csv`（L-148…L-151） |
| 4 格许可判定 | 3 格"可画不可印"、周城冠"仅内部"；可印范围全 0 | `b-license-gate.md` §3（第三轮未改判定） |

---

## 四 · 边界（本轮做了什么、没做什么）

- **净新 0 幅。** 没有打开任何新的藏品页、没有下载任何新图；第三轮读的 `dn-suit.csv`／`passages.csv`／`recall-caveat.md` 是另一 worktree（`atlas-r20-film`）已落盘的文字表。
- **`strict` / `publishable` 一律 0。** 全表没有一列把这两个值写成 1；本目录没有"ready"结论（断言第 10 组在查）。
- **只用 `evidence_grade`。** 引用条目自带 A／B／C／D（甸南成套组句级全 A）；本目录不新造评级。
- **不改 upstream。** `atlas-frames-linkage-v1`／`atlas-form-register-v1`／`atlas-branch-dossiers*`／`texts-r20-*`／`collection-r20-*`／`recheck-r20-*`／**`atlas-r20-film` 的 `atlas-collection-r20-wenshi-ziliao` 全目录** 一个字没动，只读引用。
- **②③ 分母未动**：本轮改的是甸南五格的"依据文本"，②③ 的 pass/band/blank 取值一格未变（断言第 12 组在查分母，第 13 组在查不等于双源）。
- **① 未被文本带跑**：甸南盘盘帽 ① 仍 `band`（断言第 13 组专查这一条）。
- **不判 ready、不启动绘图。** `b-open-list.csv` 是"恢复后照着画"的清单，本轮零图版产物。
- **不替用户裁定**：② 单源门槛、鹤庆两格合并、① 严格 vs alt、B-4 要不要为器物级补采——四处只列读法与后果。

---

## 五 · 复跑一览

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot
python3 docs/atlas-form-scenario-b-exec/build_tables.py --check
python3 docs/atlas-form-scenario-b-exec/build_report.py
python3 docs/atlas-form-scenario-b-exec/verify_viewports.py
```

三行都应退出 0；第三行末行应为 `verdict=PASS`、`overflow=0`、行数 `[13,4,51,2,10,4,47,4]`。
上游 `dn-suit.csv` 默认从同级 worktree 读（`../atlas-r20-film/docs/atlas-collection-r20-wenshi-ziliao/`）；路径不同时用 `ATLAS_SIBLING_ROOT=/path/to/march-dali-costume` 覆写。

---

## 第四轮验收：四项拍板落地（2026-12-26）

拍板定案后逐项核对落地位置，断言全部通过：

| # | 断言 | 结果 |
|---|---|---|
| P1 | `b-cell-matrix.csv` 的 `level` 列 51 行全部等于 `c1` 侧推导（严格读法），未见任何行取 `level_alt` | PASS |
| P2 | 开画格 4 行、支系 3 支、器物级 0 行（`level=器物级` 计数为 0） | PASS |
| P3 | `b-open-list.csv` 4 行的 `figure_type` 均不含「比例」字样（周城冠含「不出四视图」是否定表述，允许） | PASS |
| P4 | `b-open-list.csv` 4 行的 `draw_forbidden` 均含「不得作／不得作为标注数值或比例尺」（甸南原句、另三格由生成脚本 `_b3_forbid` 统一补句） | PASS |
| P5 | 鹤庆两格 `note` 均含同源标记；`caption-fixed.md` 给出两格共用固定句 | PASS |
| P6 | `b-alt-open-list.csv` 在 README 表内标注为「档案，不执行」 | PASS |
| P7 | `00-standards/13-proportion-sheet.md` 已加 4 格暂缓注，且注明其余规则不变 | PASS |
| P8 | `b-cost.md` §9 已写四项对成本的影响；B-4 更名为「公开源顺手复核，不立项」 | PASS |
| P9 | `atlas-index-r2/docs/atlas-stage-closeout-v1/decisions.md` 已含「拍板结果」节 | PASS |
| P10 | 全目录 `strict`／`publishable` 仍为 0，未出现「ready 通过」表述 | PASS |

**对外口径（此后固定，不再随轮次变动）**：4 格部件级、0 器物级、0 可印、ready 0。
