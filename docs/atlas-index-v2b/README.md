# 白族服饰图谱索引第二版增补（docs/atlas-index-v2b）

2026-12-24。本工作区 `atlas-index-r2` 在 `docs/atlas-index-v2`（提交 `bbbc529`）之上做一次**增量补合并**：固定基线仍为 `atlas-evidence-index@2bbfd4e/7c31ab4` 与 v2 固定索引口径，重放校验 v2 全部旧批次（与 `docs/atlas-index-v2/summary.json` 逐项一致）后，只追加 v2 快照之后才交付的三批：`atlas-collection@40b921f` 的 `docs/atlas-collection-round11`（290 幅）、`atlas-texts-r8@bd2f599` 的 `docs/atlas-texts-r8b`（4 幅图版）、`atlas-collection-r7@9c28c84` 的 `docs/atlas-tier-a-supplement`（21 幅）。全部原件逐图重算 SHA-256/dHash/尺寸并核报告嵌图；不改旧账、不推送图片、不联系机构。

## 一、交付与边界

安全文本（本目录）：`README.md`、`image-ledger.csv`、`baseline-delta.csv`、`matrix-update.csv`、`gate-checklist.csv`、`readiness-update.csv`、`next-priorities.csv`、`summary.json`、`offline-qa.json`、`verification.md`，可复跑脚本 `verify_v2b.py` / `readiness_core.py` / `build_report.py` / `verify_offline.js` / `run_offline.sh` / `finalize.py` / `run.sh`。含图离线报告 `build/atlas-index-v2b/report.html` 与逐图缩略图/核验数据留在 Git 忽略目录，不入库。`docs/atlas-index-v2/` 旧账未改动。

### 增量三批（本次新增并计数）

| 批次 | 仓库/提交 | 安全文本路径 | 逐图核验 | 并入固定索引/就绪度 |
|---|---|---|---:|---|
| round11 | atlas-collection@40b921f | docs/atlas-collection-round11 | 290 | 290/290 SHA/dHash/宽高/字节与报告嵌图一致；review join exact 290/fallback 0；严格0可发布0；24幅未归支系保留观察 |
| texts-r8b | atlas-texts-r8@bd2f599 | docs/atlas-texts-r8b | 4 | 4/4 SHA/dHash/宽高/字节与报告嵌图一致；P01-P03公有领域、P04原著PD但Bodleian数字影像CC BY-NC 4.0；跨府历史图版空支系保留观察，严格0可发布0 |
| tier-a-supplement | atlas-collection-r7@9c28c84 | docs/atlas-tier-a-supplement | 21 | 21/21 SHA/宽高/字节/报告嵌图一致；声明dHash按源RGB/9×8默认重采样可复现21/21，与固定索引L/LANCZOS一致3/21、差异18幅按固定索引重算并标注；严格0可发布0 |

### 既有批次（v2 快照保留并重放校验）

| 批次 | 仓库/提交 | 路径 | 图数 | 说明 |
|---|---|---|---:|---|
| round3 | atlas-collection@d0790e5 | docs/atlas-collection-round3 | 322 | 322/322一致；review fallback 35 |
| round4 | atlas-collection@c29304c | docs/atlas-collection-round4 | 92 | 92/92一致 |
| round5 | atlas-collection@632fad5 | docs/atlas-collection-round5 | 17 | 17/17一致 |
| round6 | atlas-collection@65a8234 | docs/atlas-collection-round6 | 27 | 27/27一致；review 3行村籍括注 |
| round7 | atlas-collection-r7@014cbb3 | docs/atlas-collection-round7 | 34 | 34/34一致；review fallback 20 |
| round8 | atlas-collection@10e8d17 | docs/atlas-collection-round8 | 94 | 94/94一致 |
| round9 | atlas-collection@b819d1d | docs/atlas-collection-round9 | 84 | 84/84一致；1对dHash碰撞复现 |
| round10 | atlas-collection@f63e3d5 | docs/atlas-collection-round10 | 49 | 49/49一致 |
| archive-r8 | atlas-archive-r8@24da994 | docs/atlas-collection-archive | 24 | 24/24一致；Wayback公开存档 |
| texts-r8 | atlas-texts-r8@9ba1a0e | docs/atlas-texts-r8 | 5 | 5/5公有领域历史图版一致 |
| supplements-diannan-zhoucheng | atlas-form-pilot@5a9ed91 | docs/atlas-diannan-zhoucheng | 23 | 23/23新研究画面一致 |
| supplements-binchuan-wase | atlas-collection@f63e3d5 | docs/atlas-binchuan-wase | 40 | 40/40净增画面一致 |
| overseas-r8 | atlas-overseas-r8@963c491 | docs/atlas-overseas-r8 | 92 | 92/92一致；80条发布候选声明不授予publishable |
| zhoucheng-wedding（辅助） | atlas-form-pilot | docs/atlas-zhoucheng-wedding | 38帧/31净新 | 分析台账不入固定索引矩阵；严格0可发布0 |
| forms r3-r3h + garment | atlas-form-pilot@5a9ed91 | docs/atlas-furen-form-r3..r3h；docs/atlas-garment-study | 260/260原照 | 180件/1458观察/2441像素框/823内部格；本批不变；branch_claim全空；正式矩阵增量0 |

**未交付 / 未提交 / 不计 / 批内跳过（逐项注明）：**

- `round11`：status=`delivered_committed_and_counted`，counted=`yes_research_only_strict0_publishable0`。atlas-collection@40b921f docs/atlas-collection-round11 已提交交付并纳入290图逐图核验；全部internal-only/无开放可分发许可/无肖像同意，严格净增0、可发布净增0；24幅未归支系保留观察不入正式支系矩阵（依据：`git -C atlas-collection log -1; image-ledger.csv round11 rows`）
- `texts-r8b`：status=`delivered_committed_and_counted`，counted=`yes_research_only_publishable_0`。atlas-texts-r8@bd2f599 docs/atlas-texts-r8b 已提交交付并纳入4图版逐图核验；P01-P03公有领域、P04原著PD但Bodleian数字影像CC BY-NC 4.0；均仅内部研究、缺publishable=yes+review_ref+admission，跨府历史图版不入现代支系严格/矩阵，严格净增0、可发布净增0（依据：`git -C atlas-texts-r8 log -1; image-ledger.csv texts-r8b rows`）
- `overseas-r8`：status=`committed_delivered_and_counted`，counted=`yes_images_but_publishable_claims_not_granted`。docs/atlas-overseas-r8 已提交交付（HEAD 963c491）并纳入92图逐图核验；其 evidence 声明 80 条 publishable-candidate/publishable_delta=1，按固定索引口径缺 publishable=yes+review_ref+admission，且29幅现代可辨识人像/肖像待核，故仅作为许可候选记录，不计为publishable（依据：`git -C atlas-overseas-r8 log -1; image-ledger.csv overseas-r8 rows`）
- `branch-history-p1`：status=`delivered_committed`，counted=`no`。已提交交付，文献类无影像（40条文献/17复核）；不计影像矩阵，不改变严格/可发布（依据：`git -C atlas-evidence-index ls-files -- docs/atlas-branch-history-p1; ls docs/atlas-branch-history-p1`）
- `atlas-tier-a-supplement`：status=`delivered_committed_and_counted`，counted=`yes_research_only_supplement_strict0_publishable0`。atlas-collection-r7@9c28c84 docs/atlas-tier-a-supplement 已提交交付并纳入21图逐图核验；含2视频封面/海报、1书版器物图、1拼图与17新闻/工艺/群像图；严格净增0、可发布净增0；21幅声明dHash按源RGB/9×8默认重采样算得，与固定索引L/LANCZOS重算一致3/21，18幅按固定索引重算值并入并标注差异；TAS-17原branch_id=jianchuan-baqiu按县级语境记jianchuan（依据：`git -C atlas-collection-r7 log -1; image-ledger.csv tier-a-supplement rows`）
- `round11-in-batch-excluded`：status=`delivered_in_batch_skipped`，counted=`no`。round11 dedup 499候选：纳入290；旧库同图/同字节/旧索引67；候选内部重复5；范围/失效/占位排除137（观远占位/范围、乔崎9、赵渝7旧SHA、色影无忌8、林添福、搜狐59旧、新浪鹤庆婚礼62 GIF占位等）；排除候选均不重计、不混入净新或发布计数（依据：`atlas-collection/docs/atlas-collection-round11/dedup.csv`）
- `texts-r8b-stop-points`：status=`delivered_with_stop_points`，counted=`no`。texts-r8b review 14行：4图版纳入；文字/文字页4；排除/止点6。未交付止点：NLC武英殿本《皇清職貢圖》阅读器未登录、《天啟滇志》未逐册定位白人条、哈佛燕京伯麟图说API 403、HathiTrust 403/超时、Fitzgerald 1941版权未过、苗蛮图/百苗图负向排查；均未计图版，不改变严格/可发布（依据：`atlas-texts-r8/docs/atlas-texts-r8b/review.csv`）
- `tier-a-in-batch-excluded`：status=`delivered_in_batch_skipped`，counted=`no`。tier-a dedup 109候选：new 21；old-near 34/old-duplicate 7旧图不重计；排除47（范围外40/图注图序歧义5/栏目海报1/视频快照1）；T1同场四视图/周城型采集地、T2凤凰帽原刊、T3金华严格四视图、T4头饰局部高清均未得；排除/旧图均不计净增或发布（依据：`atlas-collection-r7/docs/atlas-tier-a-supplement/dedup.csv`）
- 范围边界：本版只补上述三批 v2 之后交付内容；未并入其他工作区新目录或新批次；旧 `docs/atlas-index-v2/` 全部文件保持 `bbbc529` 状态未改。

## 二、逐图重算与净增台账

- 增量三批净增 **315** 幅（round11 290 + texts-r8b 4 + tier-a 21），三批唯一SHA 315、唯一固定索引dHash64 315；与固定基线旧库同SHA命中 0、与 v2 快照903图同SHA命中 0、与v2 dHash64命中 0；旧库SHA/dHash全量重算命中0。合并后固定索引新图 **1218** 幅（v2 903 + 本批 315），唯一SHA 1218、唯一dHash64 1217（round9 1对同版式碰撞复现）；另 zhoucheng-wedding 38帧/31净新画面单独列 `ledger_class=analysis_only_not_matrix`，台账合计 1256 行。
- **三批逐图核验**：round11 290/290 unique SHA、290/290 unique dHash，report embedded 290/290 与 `report-image-map.csv` 多重集一致，review join exact 290/fallback 0，branch 分布 `{"jianchuan": 67, "heqing": 72, "dali-yunnan": 100, "yunlong": 5, "lanping": 1, "eryuan": 14, "binchuan": 7, "(未归支系)": 24}`，kind 全 photo 290。texts-r8b 4/4 SHA/dHash/宽高/字节一致、报告嵌图4/4一致，review 14行（4图版纳入+4文字+6排除/止点），license `{"public-domain": 3, "pd-original/cc-by-nc-4.0-surrogate": 1}`，branch_scope 仅 dali-yunnan/yunnan-dali 跨府级。tier-a 21/21 SHA/宽高/字节/报告嵌图一致，主题 `{"T1": 2, "T2": 1, "T3": 17, "T4": 1}`，dedup 109候选：new 21 / old-near 34 / old-duplicate 7 / 排除47；captions 29（新增21+旧图英文补全8）；review 14；sources 22；literature 20；search-log 22。
- **tier-a dHash 口径差异（已复核并标注）**：21幅声明 dHash 用源脚本 RGB 9×8 默认重采样算法可复现 **21/21**；固定索引 dHash 为 L 灰度 + LANCZOS 9×8，与声明一致仅 **3/21**，差异 **18幅**。本版按固定索引口径逐图重算 `dhash64_recomputed` 并入台账/查重/矩阵，并在 `dhash64_match`、`image_delta_dhash_status`、`notes` 标明算法差异；SHA-256/宽高/字节/嵌图不受影响。
- **支系与口径**：round11 的 24 幅未归支系（`(未归支系)`/review `未逐图注明`）记空支系保留观察；tier-a TAS-03（书版器物）记空支系，TAS-17 原 `branch_id=jianchuan-baqiu`（剑川·坝区，未注乡镇）不在35支系目录，按县级语境记 `jianchuan` 并在台账注明、不入金华A格；tier-a 三河村3幅（TAS-18..20）记 `jianchuan-sanhe`、不入金华A格。三批合计未归支系新图 29 幅（round11 24+texts-r8b 4+tier-a 1）。
- **文本类**：round11 文献24条/来源24/检索25/branch-scope36/people 9；texts-r8b 文献13条/来源14/复核14；tier-a 文献20/来源22/检索22/复核14/图注29。各批 literature 合计 327 行（v2 270+本批57）；texts plates 9幅（r8 5 + r8b 4）；branch-history/p0/p1 与 geography-check/attribution-fix 旧账只读复用不变。

## 三、基线差异（固定索引口径）

| 口径 | 固定基线2bbfd4e | v2（bbbc529） | 本版v2b | 较基线 | 较v2 | 说明 |
|---|---:|---:|---:|---:|---:|---|
| observations | 1228 | 2131 | 2446 | 1218 | 315 | 固定索引观察记录；基线1228，v2=2131，v2b=2446（本批 +315） |
| associations(asset_id,branch) | 1023 | 1926 | 2241 | 1218 | 315 | 每新素材一条关联（含空支系与历史图版）；v2=1926，本批 +315 |
| unique_assets | 948 | 1851 | 2166 | 1218 | 315 | SHA-256唯一素材键；v2=1851，本批 +315（315零旧库/v2同SHA命中） |
| independent_units(view_id) | 924 | 1827 | 2142 | 1218 | 315 | 新图逐张独立，无同画面合并；本批 +315 |
| independent_picture_keys | 752 | 1655 | 1970 | 1218 | 315 | 按可比kind映射且kind在IMAGE_KINDS；本批315幅全部可比图像型 |
| research_records | 292 | 1195 | 1510 | 1218 | 315 | 固定索引count_material按view_id归并；v2=1195，updated=1510 |
| candidate_records | 526 | 526 | 526 | 0 | 0 | 固定索引count_material按view_id归并；v2=526，updated=526 |
| strict_records | 18 | 18 | 18 | 0 | 0 | 固定索引count_material按view_id归并；v2=18，updated=18 |
| publishable_records | 0 | 0 | 0 | 0 | 0 | 固定索引count_material按view_id归并；v2=0，updated=0 |
| matrix_cells | 5429 | 7241 | 7372 | 1943 | 131 | 全轴矩阵格；v2=7241，本批 +131（键/格） |
| research_cells | 888 | 2849 | 2981 | 2093 | 132 | research>0的矩阵格；基线888，v2=2849，本批 +132 |
| new_research_cells | 0 | 1961 | 2093 | 2093 | 132 | 相对固定基线研究>0且基线为0/键不存在 |
| strict_cells | 53 | 53 | 53 | 0 | 0 | 严格格不变；v2=53，本批 +0 |
| publishable_cells | 0 | 0 | 0 | 0 | 0 | 可发布格保持0；本批 +0 |
| gap_cells | 3110 | 3110 | 3110 | 0 | 0 | L3补缺队列不变；v2=3110 |
| source_families_total | 114 | 246 | 267 | 153 | 21 | 固定索引source_family并集；较基线新增153，较v2新增21 |
| matrix_cells_delta_vs_v2 | 0 | 0 | 131 | 131 | 131 | 相对v2新增矩阵格/键131（matrix_key_delta_vs_v2=131） |
| research_cells_delta_vs_v2 | 0 | 0 | 132 | 132 | 132 | research>0格较v2 +132（2849→2981） |
| new_research_cells_vs_v2 | 0 | 0 | 132 | 132 | 132 | 相对v2新增研究>0格132；按轴={"age_band×view": 18, "cohort×view": 18, "era": 12, "occasion": 18, "parts": 29, "role": 8, "view": 18, "age": 4, "gender": 6, "marital_status": 1} |
| changed_cells_vs_v2 | 0 | 0 | 196 | 196 | 196 | 相对v2任计数变化格196 |
| new_batches_total_images | 0 | 0 | 315 | 315 | 315 | 本批三批净新增（round11 290 + texts-r8b 4 + tier-a-supplement 21） |
| new_batches_unique_sha | 0 | 0 | 315 | 315 | 315 | 三批唯一SHA-256；与旧基线/旧库及v2快照同SHA命中均0 |
| new_batches_unique_dhash | 0 | 0 | 315 | 315 | 315 | 三批唯一固定索引dHash64；批内无碰撞 |
| new_batches_v2_sha_hits | 0 | 0 | 0 | 0 | 0 | 三批SHA-256命中v2快照903图数量 |
| tier_a_dhash_algorithm_diffs | 0 | 0 | 18 | 18 | 18 | tier-a声明dHash与固定索引算法差异18/21；源算法RGB/9×8默认重采样可复现21/21 |
| round_literature_rows | 276 | 546 | 603 | 327 | 57 | 基线观察文献行276+各批literature行；v2 270行基础上新增round11 24+texts-r8b 13+tier-a 20=57行；另branch-history/p0/p1单列 |

固定索引重算：`research=1510`（v2 1195 + 本批315）、`strict=18`（仍仅剑川金华18，净增0）、`publishable=0`（仍0）、`candidate=526`、`counterevidence=17`、`excluded=71`；矩阵格 7241→7372（较v2 +131），研究>0格 2849→2981（较v2 +132；较固定基线888 新增研究格+2093，其中本批+132），严格格53、可发布格0、补缺队列3110。本批新增研究格按轴：`{"age_band×view": 18, "cohort×view": 18, "era": 12, "occasion": 18, "parts": 29, "role": 8, "view": 18, "age": 4, "gender": 6, "marital_status": 1}`；按支系：`{"binchuan": 7, "dali-yunnan": 16, "dali-zhoucheng": 13, "eryuan": 7, "heqing": 8, "heqing-diannan": 7, "jianchuan": 16, "jianchuan-jinhua": 26, "jianchuan-sanhe": 18, "lanping": 7, "yunlong": 7}`。

**就绪度矩阵（支系×年龄×场合×部件，研究/严格/可发布分列）：**

- `matrix-update.csv`：1264行（证据格1253 + 部件级形制格11），较 v2 1201行 +63证据格；逐行给出 baseline/updated/delta research·strict·publishable 计数、视角统计、同人同套、形制依据、文献、待证项与依据路径。
- 分级：A=25（较v2 0、不变）/ B=761（较v2 +13；较prior draw-readiness +58）/ C=467（较v2 +50；较prior +64）；readiness研究唯一画面1496（v2 1181，本批 +315）、严格18、可发布0。
- 本批新增63个证据格（B 12 格、C 51 格；按支系见 `matrix-update.csv`/`summary.json`），分布剑川11、剑川·三河8、大理州8、剑川·金华7、云龙6、鹤庆5、未归支系5、洱源5、兰坪4、大理·周城3、鹤庆·甸南1；另1个既有格升级 C→B（dali-yunnan 未注×展陈/展示×head：round11张孝雷正/背拼合补背面线索，仍缺正面/侧/严格），43个既有格研究计数增加。
- 口径差说明：固定索引 `research=1510` 按 view_id 归并；readiness `unique_research=1496` 为合成口径（不含 overseas-r8 92，含 zhoucheng-wedding 研究21与基线行去重差57，两者差仍为14），不混用；本批三批均同时并入固定索引与 readiness。

## 四、严格准入与可发布缺口（`gate-checklist.csv` 12项，严格与可发布分开）

- **严格：18**（仅剑川金华试点；v2 18 + 本批净增 **0**）。**可发布：0**（v2 0 + 本批应用净增 **0**）。技术/专业配额仍 FAIL：18/101照片、人物13/71、成衣部件5/30，完整包未达标。
- 合并新图未归支系 338/1218（v2 309 + 本批 29：round11 24 + texts-r8b 4 + tier-a 1）；可比片种photo 413/1218（本批 round11 290 photo 含张孝雷6幅2×2四格展陈拼合，texts-r8b 4 illustration，tier-a 20 documentary+1 exhibition）；人物/群像启发式口径 724（本批新增 309；无age 469、无gender 461、无marital 481；本批6幅因历史图版/器物/“织布”关键词被启发式排除：4 texts-r8b + TAS-03器物 + TAS-02织布奶奶，后两者仍属人物/肖像口径需同意）；view含背面/侧后 19 张（本批+1），同人同套正/侧/背全身仍0。
- **P1许可**：新图 rights=public/redistributable 仍 81/1218（全部来自 overseas-r8 81幅许可候选，缺publishable=yes/review_ref/肖像复核；本批新图0幅 redistributable）。round11 290与tier-a 21全部 internal-only/未见开放许可/无肖像同意；texts-r8b P01-P03公有领域扫描、P04原著PD但Bodleian数字影像CC BY-NC 4.0（须署名Bodleian Libraries/非商业），均仅内部研究、声明publishable=0，按固定索引缺 publishable=yes+review_ref+admission，不计 publishable。P2肖像同意、P3发布审核、P4第三方链/高清原件、P5金华18严格授权/肖像均仍缺。

## 五、可画部件就绪度与局部形制（`readiness-update.csv`）

- `readiness-update.csv` 238行（summary 11 + branch 36 + form_part 11 + form_item 180）；180件/260原照逐件保留，本批未新增形制研究层；部件级 A档11项仍全部为部件级未归支系（branch_claim全空，型名≠村籍）。
- A档 25 格保持 v2 不变（周城13/凤羽5/金华5/甸南2等局部形制/试点），本批新增63格均为 B/C（B+12、C+51 新格；另1个既有格 C→B）；A≠严格/可发布/四视图。
- 形制研究层（辅仁 r3–r3h 177件254原照 + AF-120/121/122 3件6原照）逐层 SHA/尺寸/字节0差异、像素框全在原图范围、branch_claim非空0；本批三批未改形制台账。

## 六、下一批高价值补证与局部形制研究顺序（`next-priorities.csv`，依据路径见CSV）

**补证优先序（前10）：**
1. **周城实婚新娘/新郎同人同套正/侧/背全身 + AF-120/121/122 原征集卡/尺标/开襟内面**（大理·周城）——round11张孝雷6幅2×2四格正/背拼合（12组正背）仍无侧视、非同人原注/非同套四视图；tier-a补周城已婚日常视频封面1+织布奶奶1（未具名）但非婚服同人四视图；zhoucheng-wedding同场正/背/侧后仍非同套全件；garment-study 3件6原照缺侧/解扣/尺标；readiness A档13格仍严格0/可发布0；依据：`atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md;atlas-form-pilot/docs/atlas-garment-study/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md;atlas-collection/docs/atlas-collection-round11/README.md;atlas-collection-r7/docs/atlas-tier-a-supplement/README.md`
2. **甸南新娘/杨文焕/赵焕珍/杨芝雄全套同人正/侧/背 + 陈萍征集套藏品号/原刊/尺标**（鹤庆·甸南（金墩乡片区））——r8/r9/r10连续净新但无同人全套正/侧/背全身；tier-a T4仅补1视频海报（群像无逐人）与8幅旧图英文逐图图注（0新画面）；r10补官方名录入网但杨文焕全套新娘装侧背0；彩龙帖仅作者自述新娘；依据：`atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection-r7/docs/atlas-tier-a-supplement/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-evidence-index/docs/atlas-branch-history-p1/README.md`
3. **剑川金华严格18张授权/肖像同意 + 非鞋部件背面 + 省博藏品号/高清图**（剑川·金华）——全库唯一严格18张（人物13/鞋5），可发布0；tier-a新增金华工艺/教学13幅（春城晚报1+妈妈工坊11+云艺拼图1）与4幅跨界署名/背面群像，均非严格四视图且无授权/肖像同意；省博2020金华新娘服仍无藏品号/高清图/图录；依据：`atlas-evidence-index/docs/atlas-evidence-index.md;atlas-index-r2/docs/atlas-index-v2b/gate-checklist.csv;atlas-collection-r7/docs/atlas-tier-a-supplement/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md`
4. **凤羽老年同人侧/背/实名原注/肖像同意 + 凤凰帽/鱼尾帽原刊与公开镜像**（洱源·凤羽）——r8/r9补凤羽30+9净新但同人侧背0、凤凰帽原刊仍0；v2b round11/tier-a未补凤羽支系新图；tier-a T2仅补1幅凤凰帽传世实物书版图（民族文化宫藏，采集地未注，不归凤羽）与文献线索；凌峰原刊/摄影授权仍未获；依据：`atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection-r7/docs/atlas-tier-a-supplement/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/README.md`
5. **宾川萂村画册原摄影/ISBN/授权 + 白底多视合成逐图题注/套别/身份 + 童帽同件正背**（宾川（大营镇萂村/鸡足山沙址））——r5画册页翻拍13、r9萂村35+童帽14净新但画册为翻拍、多视合成非同人且逐图无题注；tier-a未补宾川；round11观远上集宾川7幅仅专辑题注（未逐图村籍/身份），仍无村籍/题注；依据：`atlas-collection/docs/atlas-collection-round5/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection/docs/atlas-collection-round11/README.md;atlas-collection/docs/atlas-binchuan-wase/README.md`
6. **云龙关坪/甸南高建辉 m6203 原图/展签 + 字勤飞9图逐图题注/同人侧背 + 云龙山地形制**（云龙·关坪）——r8补关坪30净新、r10补云龙嫁衣6新但逐图无题注；round11观远下集云龙5幅仅专辑题注；高建辉m6203仅公开小预览；关坪元里场/龙棚组已确认；r8漏字勤飞9图未逐图绑定；依据：`atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection/docs/atlas-collection-round11/README.md;atlas-evidence-index/docs/atlas-supplements/README.md`
7. **海东/上关/双廊：省博2020藏品号与图录 + 上关镇/村原展签 + 王秉秀/赵新莲/刘茂菲同人侧背 + 鱼尾帽/7米包头实物**（大理·海东/上关/双廊）——r7馆藏号0/34；r8/r9/r10补王秉秀/赵新莲/刘茂菲/周城火把节/海东舞台但同人侧背0；round11/tier-a未新增上关/海东支系图（仅dali-yunnan未注村籍100幅）；archive找回省博展3图；上关镇vs喜洲上关村未定；依据：`atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-archive-r8/docs/atlas-collection-archive/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md`
8. **邓川/右所：邓川镇本镇日常单图 + 《洱源县民族宗教志》1960s头饰内页 + 右所城西/阿吉慧异体**（洱源·邓川/右所）——r6净新27集中于右所团结/城西而非邓川镇本镇；r8杨富花籍贯邓川但摄于大理古城；r9邓川仍0净新；round11/tier-a无邓川/右所支系新图；志书仅目录付费未取；依据：`atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/README.md`
9. **云龙黑布帕：撤回/核证“二丈四尺/未婚不露顶/银双尖簪” + 云龙县志/旧州/盐井志 + 文化馆实物**（云龙·黑布帕）——p0为阴性结论：旧引E-L010/S010原页404，公开无“二丈四尺/露顶/红绳分盘/黑网布”原文；康熙《云龙州志》卷五无白人服饰条；round11云龙5幅为专辑题注，无黑布帕专属；建议旧构件卡字段标未证或撤回；依据：`atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/gaps-update.md;atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection/docs/atlas-collection-round11/README.md`
10. **兰坪拉玛人：第二村/年龄段实物 + 和春武《白族拉玛人服饰图鉴》 + 民博4104征集卡/分类依据**（怒江·兰坪（拉玛人/那马人））——p0补赵佳敏全文：石登/营盘色彩年龄分段；民博4104“勒墨人/兰坪”由冲突改部分确认；round11观远上集兰坪1幅仅专辑题注（无逐图身份/村籍），张岳芳无背面全身；缺第二村/三年龄段实物；依据：`atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection/docs/atlas-collection-round11/README.md;atlas-collection/docs/atlas-collection-round10/README.md`

**局部形制研究优先序（前10，透明评分同v2：缺视角×3+最少补证×2+未知+单照+框数+关键件加权）：**
1. **0011240000 立領右衽黑絨布背心 (AF-121)**（score=37）——AF-120/121/122 已研究正反2原照、6观察对、12框，但缺侧/解扣/内面/带尺标同平面正背；馆卡长宽测点/状态未证；单件6条观察、未知7项、最少补证5项；依据：`atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv`
2. **0011260000 立領右衽長衫 (AF-122)**（score=37）——AF-120/121/122 已研究正反2原照、6观察对、12框，但缺侧/解扣/内面/带尺标同平面正背；馆卡长宽测点/状态未证；单件6条观察、未知7项、最少补证5项；依据：`atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv`
3. **0061250000 上衣 (AF-120)**（score=37）——AF-120/121/122 已研究正反2原照、6观察对、12框，但缺侧/解扣/内面/带尺标同平面正背；馆卡长宽测点/状态未证；单件6条观察、未知7项、最少补证5项；依据：`atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv`
4. **0011270000 周城型围腰 001127**（score=35）——周城型围腰 001127 [围腰]：原照1、观察8、像素框9、内部格8；缺视角side/back/detail；未知6项、最少补证4项；依据：`atlas-form-pilot/docs/atlas-furen-form-r3/observations.json`
5. **0011220000 沙坪型围腰 001122**（score=33）——沙坪型围腰 001122 [围腰]：原照1、观察8、像素框11、内部格8；缺视角side/back/detail；未知6项、最少补证4项；依据：`atlas-form-pilot/docs/atlas-furen-form-r3/observations.json`
6. **0012840000 附銀童帽 0012**（score=30）——附銀童帽 0012 [童帽/頭飾（館卡類型 帽）]：原照1、观察8、像素框9、内部格7；缺视角side/back/detail；未知5项、最少补证4项；依据：`atlas-form-pilot/docs/atlas-furen-form-r3h/observations.json`
7. **0013280000 童帽 0013**（score=30）——童帽 0013 [童帽/頭飾（館卡類型 帽）]：原照1、观察8、像素框9、内部格7；缺视角side/back/detail；未知5项、最少补证4项；依据：`atlas-form-pilot/docs/atlas-furen-form-r3h/observations.json`
8. **0011090000 圍腰 001109**（score=28）——圍腰 001109 [圍腰]：原照1、观察6、像素框9、内部格5；缺视角side/back/detail；未知5项、最少补证4项；依据：`atlas-form-pilot/docs/atlas-furen-form-r3e/observations.json`
9. **0011170000 腰帶 0011**（score=28）——腰帶 0011 [腰帶（館卡類型 腰飾）]：原照1、观察7、像素框7、内部格5；缺视角side/back/detail；未知5项、最少补证3项；依据：`atlas-form-pilot/docs/atlas-furen-form-r3h/observations.json`
10. **0011800000 藍底白花繡花頭帕 001180**（score=28）——藍底白花繡花頭帕 001180 [頭帕]：原照1、观察9、像素框15、内部格5；缺视角front/side/back/detail；未知6项、最少补证3项；依据：`atlas-form-pilot/docs/atlas-furen-form-r3d/observations.json`

## 七、待决项与结论路径

- **待决1**：`atlas-overseas-r8` 80幅许可候选是否在后续建立正式发布审核表（需 `publishable=yes`+`review_ref`+肖像/人格权复核/ghost化+CC BY-SA署名协议）；本版仍不将其计为可发布。
- **待决2**：`branch-history-p1` 已提交交付（文献40条/复核17行，无影像），本版仅沿用文献计数、不并入影像矩阵；不改变图片/矩阵/严格/可发布。
- **待决3**：v2 时未交付的 `round11`、`texts-r8b`、`atlas-tier-a-supplement` 现已交付提交，本版已逐图核验并计入研究级；三者严格净增0、可发布净增0；批内止点/排除项见第一节与各批 README。
- **待决4**：`texts-r8b` P04 数字影像为 Bodleian CC BY-NC 4.0（原著PD）；P01-P03为公有领域扫描；四图版均跨府历史分类、`publishable=0`，后续如公开/商业使用须另做授权或替换扫描；`白人/民家/Min-kia` 不直接等同现代支系。
- **待决5**：`tier-a-supplement` 21幅声明dHash使用源脚本 RGB/9×8默认重采样算法（可复现21/21），与固定索引 L/LANCZOS dHash 差异18/21；本版按固定索引重算并标注，后续同源脚本输出需统一dHash算法或在台账同时保留两算法值。
- **待决6**：旧账归属/勘误（黑布帕旧字段、上关镇/村、4104勒墨人/拉玛人、喜洲本村/周城/芸作、邓川/右所、彩龙平台、六合/中江拆档、甸南=金墩乡片区、“荛村”疑“萂村”）按 `geography-check`/`attribution-fix` 标注，不静默改旧账；本版延续 v2 对 readiness 中 C26 的 dali-yinqiao→dali-yunnan 修正。
- **待决7**：`r3h` 52件与garment-study 3件均缺征集卡/采集村/带单位刻度尺同平面正背/解扣内面/授权；形制研究仍只到内部观察，不能出正式图/四视图/卡面/发布。

## 八、复跑与离线验收

在本工作区根目录执行（依赖 Python3.9+、Pillow、PyYAML；只读同机兄弟工作区与 `/Users/louis/project/march-dali-costume` 主仓；断网验收需 `ego-browser`）：

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2
python3 docs/atlas-index-v2b/verify_v2b.py      # 重放v2+追加三批逐图重算+固定索引合并+gate-checklist+verification-data.json
python3 docs/atlas-index-v2b/build_report.py  # baseline-delta/next-priorities/summary/README+report.html
sh docs/atlas-index-v2b/run_offline.sh        # ego-browser 1280/390 断网验收 -> offline-qa.json
python3 docs/atlas-index-v2b/finalize.py      # 注入报告哈希/QA回执，写 verification.md
```

本地实跑：离线报告 `build/atlas-index-v2b/report.html`，27,966,810 字节，SHA-256 `82dbe822fcc051f036bad6fef8572e16ad5297dcc127c9cb41999c7e81b4bbaa`，内嵌图 1256 幅（逐图缩略显示副本 data:image/jpeg）。断网双视口（1280/390）验收回执见 `offline-qa.json` 与 `verification.md`：`navigator.onLine=false`、全部内嵌图 `img.decode()` 成功、外链与外部资源请求0、页面无横向溢出；各批原件哈希/尺寸/dHash从工作区只读缓存逐图重算，图片未上传未推送，旧账未改。

> 口径边界：安全文本不含图片字节；含图报告、缩略图、原始缓存均留在 Git 忽略目录 `build/` 或原工作区忽略目录；本目录不推送、不联系机构、不改旧账。
<!-- OFFLINE-QA -->

### 离线双视口断网验收回执（本地实跑）

- 报告：`build/atlas-index-v2b/report.html`，27,966,810 字节，SHA-256 `82dbe822fcc051f036bad6fef8572e16ad5297dcc127c9cb41999c7e81b4bbaa`，内嵌图 1256 幅（台账 1256 行）。
- 回执：`offline-qa.json`（ego-browser task `图谱索引第二版增补离线验收 offline-aODED0`）；空目录副本、CDP 断网 `navigator.onLine=false`、禁用缓存。

| 视口 | onLine | images | embedded | decoded | externalLinks | externalResources | scripts | links | viewport==scrollWidth |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1280 | false | 1256 | 1256 | 1256 | 0 | 0 | 0 | 0 | true (1280) |
| 390 | false | 1256 | 1256 | 1256 | 0 | 0 | 0 | 0 | true (390) |

- 结论：1280 与 390 双视口均断网通过，1256/1256 为 data:image 内嵌并逐一 decode 成功，外链/外部资源/脚本/link 均 0，无横向溢出。
