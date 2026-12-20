# 离线与哈希核验

2026-12-20 CST。以下核验针对最终提交文本与忽略目录中的报告/原件；未改原账。

## 1. 原件与增量表

- `evidence.csv` 92 行，`record_id` 92 个唯一；`sha256` 92 个唯一；`sha_dhash` 92 个唯一；`publishable_delta` 与 `strict_delta` 全 0。
- 逐行读取 `local_path` 原件并重算 SHA-256：92/92 与 `evidence.csv` 的 `sha256` 一致；文件全部存在。
- 视觉复核覆盖全部 251 条候选（92 纳入 + 17 旧图/同画面去重 + 13 候选两尺寸重复 + 129 范围/低相关排除）；联系表在 `evidence/cache/atlas-collection-round4/qa/`（每家族 1 张 4 列联系表）。
- 旧库查重库：4,160 个 SHA-256、1,255 个 URL、1,656 个旧图 64 位 dHash；候选内部无同字节/同 dHash；dHash 距离 ≤6 的 16 个候选与 4 个同字节候选逐对并排目检，均为旧画面/旧转载，未计入净增（见 `dedup.csv`）。

## 2. 单文件嵌图报告

- 路径（忽略目录）：`evidence/cache/atlas-collection-round4/report/atlas-collection-round4-report.html`
- 字节：12,752,468
- SHA-256：`571ed5aa739749e7ed545d5a0c99272cf20953d4e2898695ff03c18fb4e9fe62`
- 图元素：92；全部 `data:image/jpeg;base64` 内嵌；无外部图片、脚本、字体或样式资源；来源 URL 以纯文本显示（无外部 href）。
- 逐图映射：`report-image-map.csv`，92 行，SHA-256 `7b14ad9ea4da28c27265e902eee6f63f4a7791dd5bd159348fdccd069585b0f2`；`original_sha256` 与 `evidence.csv` 92/92 一致；`embedded_sha256` 与 `report/display/<record_id>.jpg` 92/92 一致。
- 报告内嵌为等比显示副本（长边 ≤960px JPEG q78），非原件字节；原件完整保存在 `evidence/cache/atlas-collection-round4/originals/`，哈希以原件为准。

## 3. 断网浏览器解码

工具：ego-browser（Chromium CDP）；脚本：`evidence/cache/atlas-collection-round4/verify_offline.js`（运行包装 `verify_offline_run.js`）；报告复制到新建空目录后加载，`Network.setCacheDisabled(true)`、`Network.emulateNetworkConditions(offline=true)`；每次 `page.goto(file://…)` 后对 `document.images` 逐一 `img.decode()`。

原始回执（同步复制在 `offline-qa.json`）：

| 视口 | navigator.onLine | images | data:image 内嵌 | decode 成功 | 外部链接 | 外部资源请求 | 页面宽度/视口 |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1280 | false | 92 | 92 | 92 | 0 | 0 | 1280 / 1280 |
| 390 | false | 92 | 92 | 92 | 0 | 0 | 390 / 390 |

- 报告在最终生成后运行同一断网脚本，退出码 0，回执 `task: 图谱续核离线验收 offline-8RtfSh`。

## 4. 复现

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-collection
python3 docs/atlas-collection-round4/build_report.py
# 每次重建显示副本会改变报告内嵌哈希；重建后请重新跑报告校验并更新本文件哈希
```

说明：`build_report.py` 使用 `evidence.csv`、`review.csv`、`dedup.csv`、`sources.csv`、`literature.csv`、`matrix-delta.csv`、`branch-scope.csv`、`search-log.csv`、`people.tsv` 与忽略目录原件生成报告与 `report-image-map.csv`；显示副本 JPEG 重编码在相同 Pillow 版本下确定性一致。最终哈希以上表为准。

## 5. 2026-12-20 列错位修正复核

- 索引合并复核发现 `literature.csv` 表头 14 列、30 行数据均仅 13 列：缺 `source_id` 列，导致 `record_id` 之后各列整体左移一列（原第 1 列 `family_id` 落入 `source_id` 格、原第 2 列 `author` 落入 `family_id` 格，以此类推，`verification` 列溢出表头）。
- 按表头逐行核对本地采集记录（`build_meta.py` 原始 LIT 记录与 `sources.csv` 家族对应）后修正：为 30 行各插入唯一 `source_id`（BCFUNERAL、EYMEILIN、KPDN、KMZQF、XYYN、GSCNAP、LJDAILY、YLYANGPI、BSWAYAO、DLYWH、XHYZX、TQBRIDE、CLZGDN、XINJINGBAO、YNSAIZHUANG、YNWBX、YNCHANGXIN、DLWEISHAN、YNDAILYSL、YOUTHXY、BCCUNALBUM、EYDANCE、YNFS2023、DLTEAYOUTH、YNXIZHOU、DLXIANGLONG、SOHUJIUHE、LJWJIUHE、YNDALI、WANGWENMING），其余 12 列逐行逐字段核对语义与本地记录一致后原样保留；修正条目数 30 行。`DALI-GOV-2017`、`HEQING-WENXIAN` 为仅文献来源家族，不改 `sources.csv` 与既有来源计数。
- 一并核对其他字段/表：`evidence.csv`（42 列×92）、`image-delta.csv`（20×92）、`dedup.csv`（18×251）、`review.csv`（17×251）、`sources.csv`（11×29）、`matrix-delta.csv`（9×86）、`branch-scope.csv`（10×36）、`search-log.csv`（9×33）、`report-image-map.csv`（10×92）、`people.tsv`（8 列×16）列数均对齐；记录 ID 前缀/SHA/支系哈希、family_id/source_family、sources 净新计数、dedup 纳入数、image-delta/报告映射原件哈希、矩阵记录外键逐项核对无其他错位。证据计数与既有结论未改：净新 92 图、新增研究格 86、文献 30 条、严格/可发布 0。
- 修正后重建报告（文献表恢复正确列位）并重跑断网双视口验收：1280/390 均 92/92 decode 通过、外链与外部请求 0；报告 12,752,468 字节，SHA-256 `571ed5aa739749e7ed545d5a0c99272cf20953d4e2898695ff03c18fb4e9fe62`；`report-image-map.csv` SHA-256 仍为 `7b14ad9ea4da28c27265e902eee6f63f4a7791dd5bd159348fdccd069585b0f2`（92 图原件/内嵌哈希未变）。
