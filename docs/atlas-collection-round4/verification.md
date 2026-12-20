# 离线与哈希核验

2026-12-20 CST。以下核验针对最终提交文本与忽略目录中的报告/原件；未改原账。

## 1. 原件与增量表

- `evidence.csv` 92 行，`record_id` 92 个唯一；`sha256` 92 个唯一；`sha_dhash` 92 个唯一；`publishable_delta` 与 `strict_delta` 全 0。
- 逐行读取 `local_path` 原件并重算 SHA-256：92/92 与 `evidence.csv` 的 `sha256` 一致；文件全部存在。
- 视觉复核覆盖全部 251 条候选（92 纳入 + 17 旧图/同画面去重 + 13 候选两尺寸重复 + 129 范围/低相关排除）；联系表在 `evidence/cache/atlas-collection-round4/qa/`（每家族 1 张 4 列联系表）。
- 旧库查重库：4,160 个 SHA-256、1,255 个 URL、1,656 个旧图 64 位 dHash；候选内部无同字节/同 dHash；dHash 距离 ≤6 的 16 个候选与 4 个同字节候选逐对并排目检，均为旧画面/旧转载，未计入净增（见 `dedup.csv`）。

## 2. 单文件嵌图报告

- 路径（忽略目录）：`evidence/cache/atlas-collection-round4/report/atlas-collection-round4-report.html`
- 字节：12,746,340
- SHA-256：`62aad356492b0b3d2750457d929e7f3ac9735c6560e0b2c6008400d8e3273906`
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

- 报告在最终生成后运行同一断网脚本，退出码 0，回执 `task: 图谱续核离线验收 offline-Zwc33E`。

## 4. 复现

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-collection
python3 docs/atlas-collection-round4/build_report.py
# 每次重建显示副本会改变报告内嵌哈希；重建后请重新跑报告校验并更新本文件哈希
```

说明：`build_report.py` 使用 `evidence.csv`、`review.csv`、`dedup.csv`、`sources.csv`、`literature.csv`、`matrix-delta.csv`、`branch-scope.csv`、`search-log.csv`、`people.tsv` 与忽略目录原件生成报告与 `report-image-map.csv`；显示副本 JPEG 重编码在相同 Pillow 版本下确定性一致。最终哈希以上表为准。
