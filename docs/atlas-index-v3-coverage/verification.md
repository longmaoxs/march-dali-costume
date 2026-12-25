# verification.md · atlas-index-v3-coverage 逐项核验

核验时间 2026-12-25；构建脚本 `build_report.py`（本目录），`--check` 退出码 0。

## A. 输入只读与完整性

```
$ git -C atlas-index-r2 status --porcelain
?? docs/atlas-index-v3-coverage/
```
- 除本目录外工作树干净：**未改动任何旧账**（`docs/atlas-index-v2b/`、各兄弟 worktree 均只读）。
- 输入 worktree HEAD（读取时）：atlas-collection `5758434`、atlas-collection-r7 `8fb3c8a`、atlas-evidence-index `019f97e`、atlas-overseas-r8 `ae24961`、atlas-texts-r8 `bb31512`、atlas-archive-r8 `09be951`、atlas-index-r2 `fdbcb66`。
- 所有适配器在无文件/无字段时不写坏账：缺列走空串，缺行走 0 计数，不向上游写回。

## B. 轮次对账（声明净新 = 本账计入）

| 轮次 | 声明 | 计入 | 差 |
| --- | --- | --- | --- |
| base-v2b | 1218 | 1218 | 0 |
| round12 | 54 | 54 | 0 |
| r13-jianchuan | 54 | 54 | 0 |
| r13-heqing | 24 | 24 | 0 |
| r13-eyuan | 68 | 68 | 0 |
| r13-south-counties | 62 | 62 | 0 |
| r13-dali-ba | 70 | 70 | 0 |
| r13-yunlong-lanping | 94（A 级） | 94 | 0 |
| r14-dali-ba-holes | 38 | 38 | 0 |
| r15-age-ceremony | 46 | 46 | 0 |
| overseas-r9 | 19（白族可归） | 19 | 0 |
| texts-r14-plates | 9 | 9 | 0 |
| **合计** | **1756** | **1756** | 0 |

- base 1218 核验：`image-ledger.csv` 1,256 行 − `ledger_class=analysis_only_not_matrix` 38 行 = 1,218；去重列 `sha256_declared` 唯一值亦 1,218。
- 未计数登记 105 行全部为 overseas-r9 非白族（否 87 / 待核 18），保留在 `records-v3.csv`，`counted=0` 且 `count_reason` 写明理由。

## C. SHA-256 全局去重

```
sha: {"unique_sha": 1756, "unique": 1756}
```
- 1,756 幅净新对应 1,756 个唯一 SHA，**跨轮重复命中 0**；`dup_of` 列全空。
- 已保留去重步骤（先到先得，重复者并入首条并不计数），`--check` 每次复验。

## D. 地点归并与「未注」抽查

| 抽查项 | 期望 | 实测 | 结论 |
| --- | --- | --- | --- |
| r13-dali-ba 周城 | 19 + `喜洲镇周城村` 2 = 21 | 周城村 21 幅 | ✅ 同名村已并 |
| 江尾街 → 上关村（江尾街） | 3 | 上关村（江尾街）3 幅 | ✅ |
| 文盛街/大寺街 | 16 | 文盛街（大寺街）16 幅 | ✅ |
| 萂村（黑家邑）独立 | 1 | 萂村 17 + 萂村（黑家邑）1 | ✅ 自然村不强行并入 |
| `右所镇（行政村原文未注）` | 不编村名 | 归 `town_only`，村级 0 | ✅ |
| `巍山县「绣苍洱」特展` | 不编村名 | 归 `county_only` | ✅ |
| `未注` 桶 | 不进任何村 | `未注||` 377 幅、544 格，单列 | ✅ |

- **一处主动细化**（已在 README/报告口径内）：r13-dali-ba 的 `D13-064` 原文作「未注（海东乘船赶街）」，本账据「出发地为海东」归 `大理市/海东镇`（town_only），故该轮「未注」18 → 17、海东镇 +1；**该轮总量仍为 70**，不影响净新。

## E. 证据等级三检

| 来源 | A | B | C | D | 小计 |
| --- | --- | --- | --- | --- | --- |
| 轮次自带（explicit） | 48 | 139 | 29 | 7 | 223 |
| 本账派生（derived） | 126 | 61 | 962 | 384 | 1533 |
| **合计** | **174** | **200** | **991** | **391** | **1756** |

合计与净新入册数一致；`grade_source` 逐行可查，派生规则见 README §6。

## F. 矩阵算术自检

```
locations_total 102 × 17 × 8 × 4 = 55,488 = cells_total
cells_evidence 324 + cells_zero 55,164 = 55,488
```
- 桶分布：village 32,640（60 村）、town_only 16,320（30 镇）、county_only 4,896（9 县桶）、out_prov 544、unattributed 544、overseas 544。
- CSV 实际行数 `coverage-v3.csv` 55,489（含表头）✅。

## G. 缺口排序合理性抽查

- `开海节` 条目只出现在大理市洱滨四镇（双廊/挖色/海东/上关）的村；剑川、云龙、兰坪、怒江侧无一条 ✅（地域适用性过滤生效）。
- `展览/陈列` 不进任何村的缺口列表 ✅。
- R12 实采的 4 个场合（婚礼/回门、丧葬/孝服、祭仪/供物、本主节/接本主）带 `r12_occasion_hit=yes` 且被 −12（同村再 −6）；例如仁里邑村 × 葬/祭 的分值（70/69）明显低于同期栽秧会（79）✅。
- 零图靶点全部进入排序：桃源村 rank 75 起、梨园村在列；`zero_note` 保留出处一句 ✅。
- 档位分布：P1 93 / P2 403 / P3 77 / P4 174，共 747 ✅。

## H. 断网双视口验收（1280 / 390）

```
$ sh docs/atlas-index-v3-coverage/run_offline.sh
{"task":"图谱六维覆盖矩阵 v3 离线验收 offline-gGB0A7","expectedImages":0,"checks":[
 {"onLine":false,"images":0,"embedded":0,"decoded":0,"externalLinks":0,"externalResources":0,
  "scripts":0,"links":0,"viewport":1280,"width":1280,"bodyWidth":1280,"tables":8,"rows":108},
 {"onLine":false,"images":0,"embedded":0,"decoded":0,"externalLinks":0,"externalResources":0,
  "scripts":0,"links":0,"viewport":390,"width":390,"bodyWidth":390,"tables":8,"rows":108}]}
```

- `onLine=false`：CDP 强制离线；`externalResources=0`、`externalLinks=0`、`scripts=0`、`links=0`：单文件无任何远程依赖。
- `width == viewport == bodyWidth`（1280 与 390 均成立）：无横向溢出，390 视口下表格已切为卡片堆叠（`@media max-width:640px`）。
- 结果落盘 `docs/atlas-index-v3-coverage/offline-qa.json`；脚本 `verify_offline.js` / `run_offline.sh` 可重跑（依赖 `ego-browser`）。

## I. 未做事项（明确边界）

- 未做任何采集/下载：脚本只读本地 CSV，无网络调用。
- 未做形制判断、未出任何绘图产物（项目既定顺序：证据 → 形制 → 绘图）。
- 未修改旧账、未改各轮声明数字；与各轮口径差异（yunlong B 级 35、overseas 105）只在 README 记录，不回流旧账。
- 未发布任何内容。

## J. 复算方式

```sh
python3 docs/atlas-index-v3-coverage/build_report.py --check   # 断言 + 关键数字
python3 docs/atlas-index-v3-coverage/build_report.py           # 重建全部 CSV 与 report.html
```
断言覆盖：轮次对账、格数乘式、有证据格+全零格、唯一 SHA。任一不过退出码 1。
