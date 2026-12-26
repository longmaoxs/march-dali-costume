# 验收：r20 新娘头面（新娘头饰／头面）专项

验收时间：2026-12-26 · 环境：macOS 本机（Python 3、Pillow、Chrome headless）
仓库：`/Users/louis/orca/workspaces/march-dali-costume/jinhua-lane-overseas`
交付目录：`docs/atlas-collection-r20-bridal-headdress/`

## 1. 表结构与行数

| 表 | 行数 | 结论 |
| --- | --- | --- |
| `evidence.csv` | 17 | 与 `image-delta.csv` 一一对应（`record_id` / `sha256` / `item_no` 对齐） |
| `image-delta.csv` | 17 | `net_new=1`；`strict_delta`、`publishable_delta` 全为 0 |
| `review.csv` | 17 | 裁决全 `keep`；`strict_ok=0`、`publishable_ok=0` |
| `dedup.csv` | 169 | 纳入 17 ＋ 排除 152（prior-sha 72、prior-dhash 38、batch-dup 27、subject 8、非服饰主体 6、同场景近重复 1） |
| `coverage.csv` | 6 | 6 个县（市）格，`sum(added)=17` |
| `gap-fill-report.csv` | 5 | 5 个仍为 0 的县，`reason_if_zero` 5 条均非空 |
| `sources.csv` | 17 | 17 个来源族，`sum(admitted_count)=17` |
| `literature.csv` | 12 | 12 条文字依据（含 `quote_excerpt`） |
| `search-log.csv` | 36 | 基线 1 ＋ 检索 9 ＋ 抓取 25 ＋ 判读 1；被拦 9 条（JS 渲染 3、图源 CDN 3、占位图 1、图 404 1、无图 1） |
| `quotes.md` | 14 组 | 原文摘录，按【原文】／【摘录】／【转述】三档标注 |

## 2. 数值一致性

- `evidence` 去重后 SHA256 = **17**（唯一）、dHash = **17**（唯一），无同图重复计入。
- 17 幅对基线（19,980 SHA / 16,657 dHash / 11,192 URL）的最近 dHash 汉明距 **最小 9 bits**，全部 > 6，判净新成立。
- 批内两两 dHash 汉明距 **最小 21 bits**，批内无近重复。
- `sum(evidence.strict_delta)=0`、`sum(evidence.publishable_delta)=0`；`rights` 17 条全部为“媒体公开报道图，仅作内部研究留档；不推送、不转载、不商用”。
- `sum(coverage.added)=17` = `evidence` 行数；`sum(sources.admitted_count)=17`。
- 等级分布：**A 4 / B 10 / C 3**，合计 17，无 D 级、无其它取值。
- 婚况字段：仅 15 条写“新娘（原文‘新娘’）”，伴娘 1 条与在场者 1 条写“未注”；年龄全部“未注”。

## 3. 图像与指纹

- 17 幅本地原图存在性检查：`missing local = []`（`build/atlas-collection-r20-bridal-headdress/images/originals/*.jpg`）；总体积 **1.26 MB**。
- 尺寸：全部 960×540，另 2 帧为 560×315（S28-07、S28-13 的原站窄图）。均为视频静帧，按 B 级为主，A 级 4 帧为头面构件可逐件判读者。
- 指纹由 `build/atlas-collection-r20-bridal-headdress/core.py` 现场计算：SHA256 全文 ＋ 16 位 dHash（PIL：RGB→resize 9×8→灰度→相邻像素比较），可复算。
- 权利：17 条全部 `internal-only`，未获再发布与肖像授权。

## 4. 离线报告与双视口

- `report/index.html`：`<img>` 17 个，全部指向本地 `report/thumbs/`；**远程 `<img>` 0、`<script>` 0、`<link>` 0**。
- `report/` 被 `.gitignore` 忽略；`build/` 亦被忽略。
- 双视口截图（已入库，供复核）：
  - `verification-1280.jpg` — 1280×2600，Chrome headless，单列卡片＋四列表格正常，无横向滚动。
  - `verification-390.jpg` — 390×9000（390 px 宽 iframe 内真实布局视口渲染后裁切），KPI 两列、表格横向可滚、卡片单列，页头标题正常折行，无内容溢出。
- 移动端修正记录：初版在 390 视口下表格把页面撑破（长 record_id 串不折行），已加 `overflow-wrap:anywhere`、`@media(max-width:700px)` 下 `table{display:block;overflow-x:auto}`，复验通过。

## 5. 口径复核

- **只计净新**：S29（网易镜像 17 帧）与 S34 前 12 帧（与 S28 逐帧同图）判 batch-dup 全部剔除；S28 与 S34 后半共 17 帧入册。
- **不误标新娘**：S13-10／S13-11（兰坪勒墨人女服）dHash 距 11／16 未见于基线，但头饰未入镜且非新娘专用，按 subject 排除，未计入净新。
- **开脸 0 帧**：文字依据齐（LIT20BH-12），图证缺，已在 `gap-fill-report.csv` 与 README 明写，未以他图充数。
- **不推送、不联系机构、不登录、不绕墙**：被拦源全部记入 `search-log.csv` 的 `blocked_by`，未重试、未绕行。
- **不绘图**：本轮只做采集与判读，未产出任何形制图。

## 6. 提交

- 本轮为**本地提交，不 push**（任务明写“不推送”，优先于项目长期 push 偏好）。
- 每张表落盘后即提交，提交序列见 `handover.md`。
