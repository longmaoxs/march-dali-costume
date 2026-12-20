# 离线与哈希核验

2026-12-20 CST。以下核验针对最终提交文本与忽略目录中的报告/原件；未改原账。

## 1. 原件与增量表

- `evidence.csv` 17 行，`record_id` 17 个唯一；`sha256` 17 个唯一；`sha_dhash` 17 个唯一；`publishable_delta` 与 `strict_delta` 全 0。
- 逐行读取 `local_path` 原件并重算 SHA-256：17/17 与 `evidence.csv` 的 `sha256` 一致；文件全部存在。
- 视觉复核覆盖全部 94 条候选（17 纳入 + 34 旧库同图/同字节去重 + 2 候选内部重复 + 41 范围/低相关排除）；联系表在 `evidence/cache/atlas-collection-round5/qa/`（按来源 3–29 格：`clzg18_contact.jpg`、`bc_cun31_contact.jpg`、`dd-xlh_contact.jpg`、`yyfan-2018_contact.jpg`、`fy-cnwomen_contact.jpg`、`bc-essay_contact.jpg`、`bc-papercut_contact.jpg`、`fy_yn_contact.jpg`、`album_compare.jpg`、`remaining_contact.jpg`）。高风险旧画面（画册页同画面/crop/横幅）另做并排人工复核（`album_compare.jpg` 等）。
- 旧库查重库：5,622 个 SHA-256、1,535 个 URL、2,252 个旧图 64 位 dHash（扫描 3,269 个图像文件，含轮1–4与索引/form-pilot/主仓缓存）；候选内部无同字节/同 dHash 的纳入图；旧库命中以字节或人工并排确认（34 个旧图/同画面）。其中 3 个洱源县政府凤凰帽图、18 个彩龙2021图、3 个大理日报2025-06-03图（round2）为 SHA 同字节；宾川融媒旧画面含横幅、民俗群像、玄金花画册页、四妇女绣制、祭祀/器物等，人工并排确认。
- 纳入图 17 幅：凤羽 4（`eryuan-fengyu`）+ 宾川 13（`binchuan`）；空支系 0；甸南净新 0（文本补录见 `caption-updates.csv`）。

## 2. 单文件嵌图报告

- 路径（忽略目录）：`evidence/cache/atlas-collection-round5/report/atlas-collection-round5-report.html`
- 字节：2,834,375
- SHA-256：`0a409e4c1085a568211f4b99beed8ef3687d08a4d70c29a5fc40db265ee94e7b`
- 图元素：17；全部 `data:image/jpeg;base64` 内嵌；无外部图片、脚本、字体或样式资源；来源 URL 以纯文本显示（`<img src="http` 0、`<script` 0、`<link` 0、非锚点 `href` 0）。
- 逐图映射：`report-image-map.csv`，17 行，SHA-256 `09f25bd9f76c0782de90a73971a55210dddb529d211dbab519c3ab4f0cc6b957`；`original_sha256` 与 `evidence.csv` 17/17 一致；`embedded_sha256` 与 `report/display/<record_id>.jpg` 17/17 一致。
- 报告内嵌为等比显示副本（长边 ≤960px JPEG q78），非原件字节；原件完整保存在 `evidence/cache/atlas-collection-round5/originals/`，哈希以原件为准。

## 3. 断网浏览器解码

工具：ego-browser（Chromium CDP）；脚本：`evidence/cache/atlas-collection-round5/verify_offline_run.js`；报告复制到新建空目录后加载，`Network.setCacheDisabled(true)`、`Network.emulateNetworkConditions(offline=true)`；每次 `page.goto(file://…)` 后对 `document.images` 逐一 `img.decode()`。

原始回执（同步复制在 `offline-qa.json`）：

| 视口 | navigator.onLine | images | data:image 内嵌 | decode 成功 | 外部链接 | 外部资源请求 | 页面宽度/视口 |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1280 | false | 17 | 17 | 17 | 0 | 0 | 1280 / 1280 |
| 390 | false | 17 | 17 | 17 | 0 | 0 | 390 / 390 |

- 报告在最终生成后运行同一断网脚本，退出码 0，回执 `task: 图谱续核离线验收 offline-bMN1OM`。
- 报告内“离线核验”提示在重建时读取上一轮回执（同为17/17双视口）；最终回执文件为 `offline-qa.json`，数值一致。

## 4. 复现

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-collection
python3 docs/atlas-collection-round5/build_report.py
# 每次重建显示副本会改变报告内嵌哈希；重建后请重新跑报告校验并更新本文件哈希
```

说明：`build_report.py` 使用 `evidence.csv`、`review.csv`、`dedup.csv`、`sources.csv`、`literature.csv`、`search-log.csv`、`caption-updates.csv`、`publication-info.csv`、`branch-scope.csv`、`people.tsv` 与忽略目录原件生成报告与 `report-image-map.csv`；显示副本 JPEG 重编码在相同 Pillow 版本下确定性一致。最终哈希以上表为准。

## 5. 表结构与列对齐

- `evidence.csv` 42 列×17；`image-delta.csv` 20×17；`dedup.csv` 18×94；`review.csv` 17×94；`sources.csv` 11×18；`literature.csv` 14×16（含 `source_id`，URL 全部位于 `source_url` 列，无错位）；`search-log.csv` 9×15；`caption-updates.csv` 9×18；`publication-info.csv` 5×22；`branch-scope.csv` 10×36；`report-image-map.csv` 10×17；`people.tsv` 8列×11。逐表核对列数、唯一键、SHA/dHash、旧库命中、include/decision 一致性与外键（正文/来源/sha/报告映射）无错位。
- 最终计数：净新 17 图（凤羽 4、宾川 13）；旧库同图/同字节 34；候选内部重复 2；范围/低相关排除 41；文献 16；来源 18；严格 0；可发布 0。
- 未改旧账：`git diff` 仅新增 `docs/atlas-collection-round5/` 安全文本；原件、快照、联系表、显示副本与报告 HTML 均在 `.gitignore` 覆盖的 `evidence/cache/` 下，未入库、未推送。

## 6. 2026-12-20 复核记录

- 彩龙社区2021帖：Nuxt SSR payload 与浏览器渲染 DOM 双重核对，确认每块“文字在前、图片在后”的题注顺序；18图与 round4 预览文件 SHA 同字节；作者图18“新娘子就是我”、8条评论与作者回复已写入 `caption-updates.csv`/`literature.csv`。
- 凤羽：`yunnan.china.com` 3个 URL 变体 + `web_fetch` 超时（DNS 223.223.182.225，TCP连接超时）；`m.china.com` 404；微信4+链接为 secitptpage/verify 验证页；学习强国页面纯文本无图；洱源县政府3图 SHA 与旧库一致；中国妇女网3图+云南网博物馆1图与旧库无同画面（人工联系表+dHash）。Sogou 检索页验证码即停；Bing 结果偏离。
- 玄金花：2018又凡镜像图带“大理旅游”水印；2025-06-03大理日报图1/2/5与 round2 SHA 一致，图7净新；2026-03-03宾川融媒玄金花独立肖像与四妇女绣制人工确认同旧画册页画面（非新帧），部分EXIF保留相机与拍摄日；2026-03-24宾川融媒13图均旧画面/横幅/广告/封面；云南民族时报页404仅检索摘要。所有来源版权声明均不支持再利用。
