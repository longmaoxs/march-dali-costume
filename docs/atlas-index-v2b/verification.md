# 核验记录（docs/atlas-index-v2b 增量补合并）

2026-12-24。本目录在 `docs/atlas-index-v2@bbbc529` 之上增量补合并 v2 快照后交付的三批：`atlas-collection@40b921f/docs/atlas-collection-round11`（290）、`atlas-texts-r8@bd2f599/docs/atlas-texts-r8b`（4图版）、`atlas-collection-r7@9c28c84/docs/atlas-tier-a-supplement`（21）。所有校验本地完成；未推送图片、未联系机构、未改旧账、未上传图片。

## 1. 交付与安全文本

- 安全文本：`README.md`、`image-ledger.csv`（1256行 = 正式1218 + zhoucheng-wedding辅助38）、`baseline-delta.csv`、`matrix-update.csv`、`gate-checklist.csv`、`readiness-update.csv`、`next-priorities.csv`、`summary.json`、`offline-qa.json`、`verification.md` 与复跑脚本。
- 含图离线报告与缩略副本仅在 Git 忽略目录 `build/atlas-index-v2b/`；docs 目录下无图片字节（无 jpg/jpeg/png/webp/gif 文件）。

| 批次 | 仓库@提交 | 声明图数 | 重算图数 | 唯一SHA | 唯一dHash | review exact/fallback | 报告嵌图 | 并入 |
|---|---|---:|---:|---:|---:|---|---:|---|
| round11 | atlas-collection@40b921f | 290 | 290 | 290 | 290 | 290/0 | 290 | 290/290 SHA/dHash/宽高/字节/报告嵌图一致；分支: {"jianchuan": 67, "heqing": 72, "dali-yunnan": 100, "yunlong": 5, "lanping": 1, "eryuan": 14, "binchuan": 7, "(未归支系)": 24} |
| texts-r8b | atlas-texts-r8@bd2f599 | 4 | 4 | 4 | 4 | 4/0 | 4 | 4/4 SHA/dHash/宽高/字节/报告嵌图一致；license={"public-domain": 3, "pd-original/cc-by-nc-4.0-surrogate": 1}；review 14行 |
| tier-a-supplement | atlas-collection-r7@9c28c84 | 21 | 21 | 21 | 21 | n/a（按图证/主题复核14） | 21 | 21/21 SHA/宽高/字节/报告嵌图一致；主题 {"T1": 2, "T2": 1, "T3": 17, "T4": 1}；captions 21+旧图英文8 |

## 2. 逐图重算、报告嵌图与旧账重放

- 三批原件逐字节 SHA-256、dHash64/256、宽高、字节数逐一重算并与各批安全文本声明核对：round11 290/290、texts-r8b 4/4、tier-a 21/21；报告 `ReportImages` 解码内嵌图哈希多重集与 `report-image-map.csv` 完全一致（290/4/21）。
- 三批与固定基线旧库同SHA命中 0、与 v2 快照903图同SHA命中 0、与v2 dHash命中 0；三批内部唯一SHA 315、唯一固定索引dHash 315。
- **tier-a dHash**：声明dHash按源脚本RGB/9×8默认重采样算法可复现 21/21；与固定索引 L灰度+LANCZOS 9×8 一致仅 3/21、差异 18 幅；已按固定索引重算并在台账 `dhash64_match`/`image_delta_dhash_status`/`notes` 标注。SHA-256/宽高/字节/报告嵌图全部一致。
- **v2 重放校验**：用 v2 同一批输入与固定索引口径重算，观测/关联/唯一资产/独立单元/图键/六类计数/矩阵格7241/研究格2849/严格格53/可发布格0/补缺队列3110/新研究格1961/变化格2267/唯一新SHA903/唯一新dHash902/家族246全部与 `docs/atlas-index-v2/summary.json` 一致，确认旧账未漂移。
- 旧基准 v2 ledger 941行全部重算通过；v2b 台账 1256 行；zhoucheng-wedding辅助38帧/31净新不变；形制研究180件/260原照/1458观察/2441像素框/823内部格逐层0差异、branch_claim非空0。
- round11 review join exact 290/fallback 0；branch_attested 对未归支系注“未逐图注明”按空支系等价处理（注差0）。tier-a TAS-17原`jianchuan-baqiu`按县级语境映射`jianchuan`（不入金华A格）；TAS-03器物书版与round11 24幅未归支系、texts-r8b 4幅跨府图版保留空支系观察。

## 3. 固定索引与就绪度计数（严格/可发布分开）

| 口径 | 固定基线 | v2 (bbbc529) | v2b | 较v2 |
|---|---:|---:|---:|---:|
| observations | 1228 | 2131 | 2446 | +315 |
| associations | 1023 | 1926 | 2241 | +315 |
| unique_assets | 948 | 1851 | 2166 | +315 |
| independent_units | 924 | 1827 | 2142 | +315 |
| independent_picture_keys | 752 | 1655 | 1970 | +315 |
| research_records | 292 | 1195 | 1510 | +315 |
| candidate_records | 526 | 526 | 526 | +0 |
| strict_records | 18 | 18 | 18 | +0 |
| publishable_records | 0 | 0 | 0 | +0 |
| matrix_cells | 5429 | 7241 | 7372 | +131 |
| research_cells (>0) | 888 | 2849 | 2981 | +132 |
| strict_cells | 53 | 53 | 53 | +0 |
| publishable_cells | 0 | 0 | 0 | +0 |
| gap_cells | 3110 | 3110 | 3110 | +0 |
| source_families_total | 114 | 246 | 267 | +21 |

- 本批新增研究>0格 132（矩阵格 +131、键 +131）；按轴：`{"age_band×view": 18, "cohort×view": 18, "era": 12, "occasion": 18, "parts": 29, "role": 8, "view": 18, "age": 4, "gender": 6, "marital_status": 1}`；按支系：`{"binchuan": 7, "dali-yunnan": 16, "dali-zhoucheng": 13, "eryuan": 7, "heqing": 8, "heqing-diannan": 7, "jianchuan": 16, "jianchuan-jinhua": 26, "jianchuan-sanhe": 18, "lanping": 7, "yunlong": 7}`。
- readiness：matrix-update 1264行（证据格1253 + 形制格11）；分级 A=25/B=761/C=467；研究唯一画面 1496（v2 1181，+315）、严格 18、可发布0；本批新增63证据格（B12/C51）、1既有格C→B、43既有格计数增加。
- 严格：18（全库仍仅剑川金华；本批净增 0）；可发布：0（本批应用净增 0）；新图未归支系 338/1218（本批+29）；本批person_like启发式 309/315（4历史图版+1器物+TAS-02“织布”关键词被排除）；新图 redistributable 81/1218（全部overseas-r8，本批0）。
- texts-r8b 4图版严格0/可发布0；tier-a 21幅严格0/可发布0；round11 290幅严格0/可发布0；overseas 80条publishable-candidate仍不授予publishable。

## 4. 未交付/未提交/不计/批内跳过（逐项）

- `round11`：status=`delivered_committed_and_counted`，counted=`yes_research_only_strict0_publishable0`。atlas-collection@40b921f docs/atlas-collection-round11 已提交交付并纳入290图逐图核验；全部internal-only/无开放可分发许可/无肖像同意，严格净增0、可发布净增0；24幅未归支系保留观察不入正式支系矩阵（依据：`git -C atlas-collection log -1; image-ledger.csv round11 rows`）
- `texts-r8b`：status=`delivered_committed_and_counted`，counted=`yes_research_only_publishable_0`。atlas-texts-r8@bd2f599 docs/atlas-texts-r8b 已提交交付并纳入4图版逐图核验；P01-P03公有领域、P04原著PD但Bodleian数字影像CC BY-NC 4.0；均仅内部研究、缺publishable=yes+review_ref+admission，跨府历史图版不入现代支系严格/矩阵，严格净增0、可发布净增0（依据：`git -C atlas-texts-r8 log -1; image-ledger.csv texts-r8b rows`）
- `overseas-r8`：status=`committed_delivered_and_counted`，counted=`yes_images_but_publishable_claims_not_granted`。docs/atlas-overseas-r8 已提交交付（HEAD 963c491）并纳入92图逐图核验；其 evidence 声明 80 条 publishable-candidate/publishable_delta=1，按固定索引口径缺 publishable=yes+review_ref+admission，且29幅现代可辨识人像/肖像待核，故仅作为许可候选记录，不计为publishable（依据：`git -C atlas-overseas-r8 log -1; image-ledger.csv overseas-r8 rows`）
- `branch-history-p1`：status=`delivered_committed`，counted=`no`。已提交交付，文献类无影像（40条文献/17复核）；不计影像矩阵，不改变严格/可发布（依据：`git -C atlas-evidence-index ls-files -- docs/atlas-branch-history-p1; ls docs/atlas-branch-history-p1`）
- `atlas-tier-a-supplement`：status=`delivered_committed_and_counted`，counted=`yes_research_only_supplement_strict0_publishable0`。atlas-collection-r7@9c28c84 docs/atlas-tier-a-supplement 已提交交付并纳入21图逐图核验；含2视频封面/海报、1书版器物图、1拼图与17新闻/工艺/群像图；严格净增0、可发布净增0；21幅声明dHash按源RGB/9×8默认重采样算得，与固定索引L/LANCZOS重算一致3/21，18幅按固定索引重算值并入并标注差异；TAS-17原branch_id=jianchuan-baqiu按县级语境记jianchuan（依据：`git -C atlas-collection-r7 log -1; image-ledger.csv tier-a-supplement rows`）
- `round11-in-batch-excluded`：status=`delivered_in_batch_skipped`，counted=`no`。round11 dedup 499候选：纳入290；旧库同图/同字节/旧索引67；候选内部重复5；范围/失效/占位排除137（观远占位/范围、乔崎9、赵渝7旧SHA、色影无忌8、林添福、搜狐59旧、新浪鹤庆婚礼62 GIF占位等）；排除候选均不重计、不混入净新或发布计数（依据：`atlas-collection/docs/atlas-collection-round11/dedup.csv`）
- `texts-r8b-stop-points`：status=`delivered_with_stop_points`，counted=`no`。texts-r8b review 14行：4图版纳入；文字/文字页4；排除/止点6。未交付止点：NLC武英殿本《皇清職貢圖》阅读器未登录、《天啟滇志》未逐册定位白人条、哈佛燕京伯麟图说API 403、HathiTrust 403/超时、Fitzgerald 1941版权未过、苗蛮图/百苗图负向排查；均未计图版，不改变严格/可发布（依据：`atlas-texts-r8/docs/atlas-texts-r8b/review.csv`）
- `tier-a-in-batch-excluded`：status=`delivered_in_batch_skipped`，counted=`no`。tier-a dedup 109候选：new 21；old-near 34/old-duplicate 7旧图不重计；排除47（范围外40/图注图序歧义5/栏目海报1/视频快照1）；T1同场四视图/周城型采集地、T2凤凰帽原刊、T3金华严格四视图、T4头饰局部高清均未得；排除/旧图均不计净增或发布（依据：`atlas-collection-r7/docs/atlas-tier-a-supplement/dedup.csv`）

## 5. 报告与离线双视口断网验收

- 单文件离线报告：`build/atlas-index-v2b/report.html`，27,966,810 字节，SHA-256 `82dbe822fcc051f036bad6fef8572e16ad5297dcc127c9cb41999c7e81b4bbaa`，内嵌图 1256 幅（台账 1256 行；逐图缩略 data:image/jpeg，最大360px q68）。
- 回执：`offline-qa.json`（ego-browser task `图谱索引第二版增补离线验收 offline-aODED0`）；空目录副本、CDP 断网 `navigator.onLine=false`、禁用缓存。

| 视口 | onLine | images | embedded | decoded | externalLinks | externalResources | scripts | links | viewport==scrollWidth |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1280 | false | 1256 | 1256 | 1256 | 0 | 0 | 0 | 0 | true (1280) |
| 390 | false | 1256 | 1256 | 1256 | 0 | 0 | 0 | 0 | true (390) |

- 结论：1280 与 390 双视口均断网通过，1256/1256 幅 data:image 内嵌并逐一 decode 成功，外链0、外部资源0、脚本0、link 0、无横向溢出；图片仅在本地忽略目录，未上传、未推送、未联系机构。

## 6. 复跑

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2
python3 docs/atlas-index-v2b/verify_v2b.py
python3 docs/atlas-index-v2b/build_report.py
sh docs/atlas-index-v2b/run_offline.sh
python3 docs/atlas-index-v2b/finalize.py
```
