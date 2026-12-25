# 验收：r19 鸡足山朝山会 · 祥云禾甸米甸 · 弥渡密祉灯会大面采集

验收时间：2026-12-25 · 环境：macOS 本机（Python 3 + sips + Chrome headless）

## 1. 表结构与行数

| 表 | 行数 | 结论 |
| --- | --- | --- |
| `evidence.csv` | 47 | 与 `image-delta.csv` 一一对应（`locator`、`sha256` 同名对齐） |
| `image-delta.csv` | 47 | `net_new=1`；`strict_delta=0`、`publishable_delta=0` 全部成立 |
| `review.csv` | 47 | 裁决全部 `keep`，`strict_ok=0`、`publishable_ok=0`、`age_marital_stated=否` |
| `dedup.csv` | 223 | 纳入 47 + 排除 176 = 223 |
| `coverage.csv` | 9 | 乡镇×村×场合格矩阵（9 格全部 `added>0`） |
| `gap-fill-report.csv` | 9 | 9 个仍 0 格，`reason_if_zero` 9 条均非空 |
| `sources.csv` | 9 | 9 个入册来源族 |
| `literature.csv` | 5 | 全部仅作文本依据，不计幅 |
| `search-log.csv` | 30 | 18 条抓取 + 11 条检索 + 1 条基线合并；5 条被拦（头条 2、宾川县政府站 1、大理州政府站 1、光明数字报 1） |

排除构成（`dedup.csv` 的 `exclude_reason`）：prior-sha 31、prior-dhash 13、batch-dup 29、no-dress 102、out-of-scope 1，合计 176。

## 2. 数值一致性

- `evidence` 的 SHA256 去重后 = **47**（唯一）；dHash 去重后 = **47**（唯一）。
- 批内两两 dHash 汉明距 **最小 16 bits**（R19-004 与 R19-009），全部 >6，批内无近重复。
- 47 件对基线（18,540 SHA / 15,231 dHash / 9,114 URL）的最近 dHash 汉明距 **最小 9 bits**，全部 >6，判净新成立。
- 建表过程中修正两处同批同图：S01-08／S01-12、S05-07／S05-08 各为一对 SHA 完全相同的图，已按"留一件"处理（前者剔 S01-12、后者剔 S05-08），净新由 49 修正为 **47**，等级分布随之由 A5/B29/C14/D1 修正为 **A 4 / B 29 / C 13 / D 1**。
- `sum(evidence.strict_delta)=0`、`sum(evidence.publishable_delta)=0`；`rights` 47 条全部为"媒体公开报道图，仅作内部研究留档；不推送、不转载、不商用"。
- `sum(coverage.added)=47`，与 `evidence` 行数相等（矩阵按村分组：寺前村 8、沙址村 6、白荡坪村 7、盘谷村 13、文盛街村 4、密祉街 8、八士村 1）。
- `sum(gap.images_added)=0`（该表只记仍 0 格）。
- 等级分布合计 47；无其它等级值出现。

## 3. 图像与指纹

- 47 幅本地原图存在性检查：`missing local = []`（`build/.../images/originals/*.jpg`）；总体积 **10.52 MB**。
- 尺寸范围 640×360 — 1920×1080；最小两幅为灯会组图缩略版（640×360、700×525），按 B/C 级存目，不入形制细读。
- 指纹由 `build/atlas-collection-r19-jizushan-xiangyun/core.py` 现场计算：SHA256 全文 + 16 位 dHash（PIL：RGB→resize 9×8→灰度→相邻像素比较，与 r18-binchuan 实现一致），可复算。
- 权利字段：47 条全部 `internal-only`，未获再发布与肖像授权。

## 4. 离线报告

- `report/index.html` 单文件 162,996 B；`<img>` 47 个，全部指向本地 `report/thumbs/`；**远程 `<img>` 0、远程 `<script src>` 0、`<link>` 0**。
- 唯一外链为 47 个 `<a href>`（证据原文页），仅点击跳转、不加载资源。
- `report/` 与 `report/thumbs/` 被 `.gitignore`（`docs/*/report/`）忽略；`build/` 亦被忽略。

## 5. 双视口验收（1280 / 390）

Chrome headless 有最小窗宽限制，故用 iframe 定宽做真实视口验收（`report/_v1280.html`、`_v390.html`、`_v_gaps.html`），逐屏截图目视。

| 视口 | 检查项 | 结果 |
| --- | --- | --- |
| 1280 | 标题与副题单行不截断、KPI 六格单行、按乡镇／按村行左右分列对齐、无横向溢出 | 通过 |
| 1280 | 卡片三列、图文不重叠、缩略图不变形 | 通过 |
| 390 | KPI 两列堆叠、卡片单列、说明文字完整换行 | 通过 |
| 390 | 按村行改为块状：村名独占一行、计数与基线／记录号换行显示（首版记录号串被横向截断） | 通过（已修） |
| 390 | 仍 0 格表：表头隐藏、逐格堆叠成块，`reason_if_zero` 全文可见 | 通过 |
| 390 | 判重表／来源表：保留横向滚动容器，`min-width` 560 px，首屏可读 | 通过 |

修正记录：
1. `.vrow` 原为 `flex` 三列自由排布，长村名换行后数字串位 → 改为 `flex-wrap` + `span` 撑满、`b/em` 不换行，1280 对齐恢复；
2. 390 下记录号串 "R19-001 R19-002 …" 横向溢出 → 窄屏 `em` 改为 `white-space:normal; overflow-wrap:anywhere`；
3. 净新图筛选项按 `locality` 全串分组，同一村出现两个前缀变体（密祉街（镇区）／（镇区花灯广场））→ 改为按 "（" 前的主名归并，筛选取前缀匹配；
4. `coverage.csv` 的 `added` 与 `record_ids` 初版按"场合格"整体聚合，致同格多村均显示全区记录 → `gen3.py` 改为按 `(cell, village)` 分组，并给 `admitted.json` 补 `town/village/county` 字段；
5. `search-log.csv` 初版列错位（`ts` 列被动作文字占用、`blocked_by` 恒空）→ 写入时显式给 `ts` 与 `blocked_by`，5 条被拦记录已带标签。

## 6. 纪律核查

- 未推送任何内容、未调用发布动作、未联系任何机构、未登录任何账号、未使用代理或绕墙手段；被拦站点一律记录在 `search-log.csv` 的 `blocked_by`，未做无效重试。
- 未绘制任何图（本轮只做采集）；形制结论未定，绘图未开工。
- 村籍／族属／年龄／婚况缺证据处一律写 `未注` 或"缺"，无推断补白。
