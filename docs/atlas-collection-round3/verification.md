# 离线与哈希核验

2026-12-20 CST。以下核验针对最终提交文本与忽略目录中的报告/原件；未改原账。

## 1. 原件与增量表

- `evidence.csv` 322 行，`record_id` 322 个唯一；`sha256` 322 个唯一；`dhash` 322 个唯一。
- 逐行读取 `local_path` 原件并重算 SHA-256：322/322 与 `evidence.csv` 的 `sha256` 一致；文件全部存在。
- `image-delta.csv` 的 `dhash`/`width`/`height` 于 2026-12-20 索引合并复核后补齐：逐行打开本地忽略目录原件重算 64 位 dHash（9×8 LANCZOS）与像素尺寸。补齐前空值 `dhash`/`width`/`height` 为 322/322/322 行，补齐后为 0/0/0 行；322 个 dHash 全部唯一，并与 `evidence.csv` 的 `sha_dhash` 322/322 逐行一致；`width×height` 与 `pixel_size` 322/322 一致；原件 `sha256` 与 `bytes` 322/322 未变。尺寸共 59 种，宽 260–7952 px、高 185–4472 px（260×185 为脉源公开预览，7952×4472 为宾川大幅原件）。`evidence.csv` 与 `dedup.csv` 的行数、SHA、计数均未改动。
- 视觉复核覆盖全部 414 条候选（322 纳入 + 67 范围排除 + 25 旧图/同画面去重）；联系表在 `evidence/cache/atlas-collection-round3/qa/`。
- 旧库查重库：2,381 个 SHA-256、1,276 个 URL、1,144 个旧图 64 位 dHash；候选内部无同字节；dHash 距离 ≤6 的疑似项逐对目检，异物件/异角度保留，旧图同画面已剔除（见 `dedup.csv`）。

## 2. 单文件嵌图报告

- 路径（忽略目录）：`evidence/cache/atlas-collection-round3/report/atlas-collection-round3-report.html`
- 字节：32,921,271
- SHA-256：`cfadd5138ff8641d89040174c7d79fd9c1bf03c6639b0c760b6882d009885cea`
- 图元素：322；全部 `data:image/jpeg;base64` 内嵌；无外部图片、脚本、字体或样式资源；来源 URL 以纯文本显示（无外部 href）。
- 逐图映射：`report-image-map.csv`，322 行；`original_sha256` 与 `evidence.csv` 322/322 一致；`embedded_sha256` 与 `report/display/<record_id>.jpg` 322/322 一致。
- 报告内嵌为等比显示副本（长边 ≤960px JPEG q78），非原件字节；原件完整保存在 `evidence/cache/atlas-collection-round3/originals/` 与 `newmedia/`，哈希以原件为准。

## 3. 断网浏览器解码

工具：ego-browser（Chromium CDP）；脚本：`evidence/cache/atlas-collection-round3/verify_offline.js`；报告复制到新建空目录后加载，`Network.setCacheDisabled(true)`、`Network.emulateNetworkConditions(offline=true)`；每次 `page.goto(file://…)` 后对 `document.images` 逐一 `img.decode()`。

原始回执（同步复制在 `offline-qa.json`）：

| 视口 | navigator.onLine | images | data:image 内嵌 | decode 成功 | 外部链接 | 外部资源请求 | 页面宽度/视口 |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1280 | false | 322 | 322 | 322 | 0 | 0 | 1280 / 1280 |
| 390 | false | 322 | 322 | 322 | 0 | 0 | 390 / 390 |

- 首轮 390px 视口出现横向溢出（页面 412px），由外部 URL/表格长串引起；给全局增加 `overflow-wrap:anywhere`、表格 `table-layout:fixed` 与容器 `max-width` 后重跑通过，无横向溢出。
- 报告在最终生成后重跑同一断网脚本，退出码 0，回执 `task: 图谱续核离线验收 offline-ggii6p`。

## 4. 复现

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-collection
python3 docs/atlas-collection-round3/build_report.py
# 每次重建显示副本会改变报告内嵌哈希；重建后请重新跑报告校验并更新本文件哈希
```

说明：`build_report.py` 使用 `evidence.csv`、`review.csv`、`dedup.csv`、`sources.csv`、`literature.csv`、`matrix-delta.csv`、`branch-scope.csv`、`search-log.csv`、`people.tsv` 与忽略目录原件生成报告与 `report-image-map.csv`；显示副本 JPEG 重编码在相同 Pillow 版本下确定性一致。最终哈希以上表为准。
