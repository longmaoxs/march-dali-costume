# 验收记录 · atlas-collection-r20-village-gazetteer

验收时间 2026-12-26 · 分支 `atlas-r20-film` · 执行环境 macOS（本地）

## 1. 表格自检（`python3 verify/check.py tables`）

结果见 `verify/tables.json`，摘要：

| 表 | 行 | 净新 | 重复 |
| --- | --- | --- | --- |
| gazetteer-sources.csv | 16 | — | — |
| sentence-passages.csv | 15 | 12 | 3（定量句 `dup_of` 指回 SP20-01） |
| by-village.csv | 10 | 10 | 0 |
| no-access.csv | 11 | 11 | 0 |
| **合计净新句** | | **22**（句 12 + 村 10） | |

硬规矩自动检查（`problems = []`）：

- 每条 `gz_id` 都能在 `gazetteer-sources.csv` 找到；出句来源等级均为 A；
- 每条 `dup_of` 都指向真实存在的行 id；
- `quant_flag=yes` 的 6 行全部带 `quant_value`，无空值；
- `sp_level` 只有一种值 `村`——15 句全部落到村，无一句停在县或镇；
- `village_status`：`read_out` 1 · `catalog_only` 1 · `toc_only` 1 · `paid` 1 · `print_only` 1 · `none` 5；
- `no_access_status`：`paid` 3 · `print_only` 2 · `platform_no_village` 2 · `absent` 2 · `news_only` 1 · `unreachable` 1；
- `strict = 0`，`publishable = 0`，`net_new_images = 0`。

类别分布（sentence-passages）：服饰 7 · 数量 6 · 族属 2。

## 2. 双视口验收（`python3 verify/check.py shots`）

`verify/viewport.json`：

| 视口 | 页面宽／可视宽 | 整页高 | 表格数 | 溢出表格 | 页面横向溢出 |
| --- | --- | --- | --- | --- | --- |
| 1280×900 | 1280 / 1280 | 5928 | 4 | **0** | 否 |
| 390×844 | 390 / 390 | 15674 | 4 | 4 | 否 |

- 1280：四张表全部完整落在容器内，无横向滚动、无截断（排版调过三轮：单元格最小宽 92→74 px、第四列放开到 160 px，末列试过 200／250 px 均导致 1 张表溢出，已回退，最终 `overflow=0`）；
- 390：页面本身不横向溢出；四张数据表在 `.scroll` 容器内横向滚动（符合预期，报告页头已提示「手机端表格可横向滑动」）；
- 截图：`verify/shot-1280.png`（2560×13094，2× DPR）、`verify/shot-390.png`（780×32680，2× DPR）。
- 渲染修正一处：`id`／`类`／`层级`／`定量值` 等短字段原先会在中间断行（`SP20-\n01`），已改为 `nowrap` 单元格。

## 3. 链接复测（`python3 verify/check.py links`）

16 条来源，**2xx 13 条**。非 2xx 明细与处置：

| 来源 | 码 | 性质 | 处置 |
| --- | --- | --- | --- |
| GZ02 挖色镇志（历史仓库） | 403 | 站点反爬（Bot 挑战） | 书目与内容简介取自检索快照；**正文未读，标 `paid`** |
| GZ04 金星村志（历史仓库） | 403 | 同上 | 同上 |
| GZ05 大波那村志（历史仓库） | 403 | 同上 | 同上 |

另有两处**不是 403 而是路由问题**，已在台账 `access_note` 写明：云南数字方志馆的书页与专稿为 SPA 路由
（`/portal/sj/xwxq/…` curl 取 404），故台账只挂站点首页（`/portal/`、`/record/`，均 200），
正文经检索快照读到并以快照为据；`GZ15` 的德宏《大寨村志》纪实即属此类。
本轮**未遇 429 与验证码**；`archive.org` 两次 30—40 s 连接超时（000），如实记 `unreachable` 后停手，未改走镜像。

## 4. 已知缺陷与待核

1. **扫描件分辨率低**（单页原始图 784×1168，200 dpi 出图亦只 523×779）。三个字存疑，已在 `note` 标出、**未改字**：
   「兰色**于**襟褂子」（疑为「羊襟」）、「绣花**拖鬃**裤带」、「蜜蜂采图案」（疑脱「花」字）。
   若要升到可引用的形制依据，须换更高分辨率扫描件或到馆核原书。
2. **《周城志稿》是 1985 年调查稿**，记 1980 年前后状态；不能当当代穿着状态使用（`00-standards/01-evidence.md`「年代」条）。
3. **来源重复**：GZ01 与前批 `atlas-texts-r20-local-cloth/sources.csv` 的 LS06 同一部书（`dup_of` 已写）。
   本批取的是前批未取的服饰章节，故**句子净新、来源不净新**；不重复计来源。
4. **名村名镇丛书不是志体**（GZ07—GZ11），只作篇目线索，`grade=C`，不得当村志正文引。
5. **付费库未购买**（按纪律不买书），三册村志／镇志正文一概未读；`by-village.csv` 的 `paid` 状态即为此。
6. **GZ06 温泉村志**只有报纸消息，无篇目、无正文；只能证明「2025 年仍有村志出版」，不能引其内容。
7. **`gaps.md` 第三节为 0 条**，不等于「村志都有服饰章节」——读到的样本只有 1 部，已在 README 与 report 同时写明。
8. **沙坪、梨园挂「未核」**：同名村在州内不止一处，未取到村籍原文依据，按纪律不推县名，故不进任何结论。

## 5. 交付即提交

`gazetteer-sources.csv`（与 `make_tables.py` 同一提交）、`sentence-passages.csv`、`by-village.csv`、`no-access.csv`
各自生成后单独 `git commit`（commit 信息按表名书写）；`gaps.md`／`README.md`／`report.md`／`verification.md`／
`handover.md` 与 `verify/` 产物收尾一并提交并推送。
