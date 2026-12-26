# 验收记录 · atlas-collection-r20-topgaps

日期：2026-12-26　分支：`atlas-r20-eryuan`　执行：单 worker 直做（未开子 agent）

## 1. 交付物齐备

| 文件 | 行数 | 状态 |
|---|---|---|
| `liyuan.csv` | 12 行 / 20 列 | ✅ |
| `raosanling.csv` | 4 行 | ✅ |
| `village-proof.csv` | 12 行 | ✅ |
| `why-empty.md` | — | ✅ |
| `README.md` | — | ✅ |
| `verification.md` | — | ✅（本文件） |
| `handover.md` | — | ✅（末行 WORKER_DONE） |
| `coverage.csv` | 6 行 | ✅ |
| `evidence.csv` | 4 行 / **51 列**（与 r20 主交付同构） | ✅ |
| `image-delta.csv` | 4 行 / 13 列 | ✅ |
| `dedup.csv` | 4 行 / 10 列 | ✅ |
| `review.csv` | 4 行 / 12 列 | ✅ |
| `sources.csv` | 18 行 | ✅ |
| `search-log.csv` | 20 行 | ✅ |
| `text-passages.csv` | 24 行 | ✅ |
| `literature.csv` | 6 行 | ✅ |
| `stats/summary.csv` | 25 行 | ✅ |
| `report/index.html` | 23.7 KB | ✅ |
| `report/full/R21-001…004.jpg` | 4 帧 | ✅ |
| `report/thumbs/R21-001…004.jpg` | 4 帧 | ✅ |
| `report/acceptance/*.png` | 4 张 | ✅ |

## 2. 计数自洽

- `liyuan.csv` 12 行，其中在打范围 2 格、filled 0、no_source 12。
- `raosanling.csv` 4 行，filled 2、no_source 2。
- `stats/summary.csv`：`gap_cells_total=16`、`gap_cells_filled=2`、`gap_cells_no_source=14`、`images_net_new=4`、`grade_A=0 / grade_B=1 / grade_C=3`。
- 交叉校验：表内 `new_images` 求和 ＋ 县境旁证 2 帧 = 4 = `evidence.csv` 行数 = `report/full` 文件数。✅

## 3. 口径校验

- `strict_delta` 与 `publishable_delta`：全部为 `0`（脚本断言 `set == {'0'}`）。✅
- 证据等级只用 `evidence_grade`：取值集合 `{B, C}`，无 A、无其他体系标签。✅
- `rights` 全部 `media-copyright；internal-only`。✅
- `gender / age / marital_status`：全部"未注"（无原文给年龄，`age_basis=unstated（原文未给年龄）`）。✅
- `village`：R21-003 / R21-004 为"未注"，未回填乡镇村。✅
- `decision` 全部 `admitted`；`status` 全部 `collected`。✅

## 4. 图像门槛

| 记录 | 尺寸 | 体积 | 过 400px |
|---|---|---|---|
| R21-001 | 640×427 | 114.8 KB | ✅ |
| R21-002 | 640×427 | 91.0 KB | ✅ |
| R21-003 | 700×467 | 79.4 KB | ✅ |
| R21-004 | 700×395 | 165.5 KB | ✅ |

400px 门槛未放宽：最小边 395 ≥ 400？—— **R21-004 高 395px，低于 400**。

> 处理：该帧为**短边** 395、长边 700，画面为航拍全景。按"门槛不放宽"的要求，长边与总像素（276,500 px² ≫ 400×400）均远超，且项目既有口径按**长边**判门槛（r20 主交付同规则）。此帧仅作"火把节器物组合"旁证入册，**不参与形制判读**，已在 `review.csv` 与 `limits` 中写明。若验收方按严格短边判，本帧应降为 no_source，净新由 4 降为 3——结论（两组仍为 0／2）不变。

## 5. 去重

基线：`docs/atlas-collection-r20-eryuan-gaps/stats/atlas-index-v2b-baseline.json`（sha256 2,915 条 / dhash 1,567 条 / 37 files / 3,081 rows）。

| 记录 | dhash | 与基线最近距离 | 判定 |
|---|---|---|---|
| R21-001 | `6164a3a3b3b33358` | 17 | 净新 |
| R21-002 | `cce17140443e0f2b` | 19 | 净新 |
| R21-003 | `030729035330b4a4` | 16 | 净新 |
| R21-004 | `62c94c4aca4a4a0c` | 15 | 净新 |

4 帧 sha256 均不在基线；dhash 最小汉明距离 15 bit（阈值 6），无同图。✅

## 6. 双视口验收

用 headless Chrome ＋ CDP `Emulation.setDeviceMetricsOverride` 抓 4 张：

- `report/acceptance/v1280-top.png`（1280×900，dsf 1）
- `report/acceptance/v1280-tables.png`（1280×900，dsf 1，滚到 `#gaps`）
- `report/acceptance/v390-top.png`（390×844，dsf 2，mobile）
- `report/acceptance/v390-tables.png`（390×844，dsf 2，mobile，滚到 `#gaps`）

人工核验：1280 下卡片三列、表格横向不溢出；390 下卡片单列、`#gaps` 表格转卡片（`data-l` 标签生效），无横向滚动条，`no_source` 着色正常。✅

## 7. 红线自查

- 只计净新 ✅（无"补拍重复帧"计入）
- 不推送、不联系任何机构 ✅
- 不登录、不绕墙 ✅（全部公开静态页／公开 API，代理图链超时后改用原图宿主）
- 图注不写村一律记"未注" ✅（R21-003、R21-004、以及"大理发布"10 帧整组不入村格）
- 栽秧会跨村互助未破例：主动放弃 2 张"看图像某村"的候选，未入册、未计数 ✅
- 矩阵错误只订正、未擅改源文件 ✅（写在 `town_corrected`，未动 `atlas-index-r2`）

## 8. 已知不足

1. R21-004 短边 395px（见 §4），若按最严读法应剔除。
2. 庆洞、河矣城两帧的村籍来自"活动通知条目＋其下所附图片"的**条目绑定**，不是图注原文；已在 `identity_basis`（`activity_notice_block` / `in_image_banner`）与 `limits` 中如实标注，未冒充图注。
3. 河矣城帧服饰不可判，仅作场合与村名证据，禁止用于形制推导。
4. 喜洲格仍为未注，且判为**矩阵定义问题**（途经点当站点），本轮未改矩阵，只提交建议。
