# 白族服饰图谱索引第二版（docs/atlas-index-v2）

2026-12-20。本工作区 `atlas-index-r2` 独立合并：固定基线 `atlas-evidence-index@2bbfd4e/7c31ab4`，前次 `docs/atlas-rounds-r3r4` 与 `docs/atlas-supplements`/`docs/atlas-branch-history` 口径，只读参照 `atlas-collection` r3–r10、`atlas-collection-r7` r7/geography-check/attribution-fix/draw-readiness、`atlas-archive-r8`、`atlas-texts-r8`、`atlas-overseas-r8@963c491`、`atlas-form-pilot` r3–r3h / garment-study / zhoucheng-wedding、`atlas-evidence-index` branch-history / p0 / p1。全部原件逐图重算 SHA-256/dHash；不动旧账、不推送图片、不联系机构。

## 一、交付与边界

安全文本（本目录）：`README.md`、`image-ledger.csv`、`baseline-delta.csv`、`matrix-update.csv`、`gate-checklist.csv`、`readiness-update.csv`、`next-priorities.csv`、`summary.json`、`offline-qa.json`、可复跑脚本 `verify_v2.py` / `readiness_core.py` / `build_report.py` / `verify_offline.js` / `run.sh`。含图离线报告 `build/atlas-index-v2/report.html` 与逐图缩略图/核验数据留在 Git 忽略目录，不入库。

| 批次 | 仓库/提交 | 安全文本路径 | 逐图核验 | 并入固定索引/就绪度 |
|---|---|---|---:|---|
| round3 | atlas-collection@d0790e5 | docs/atlas-collection-round3 | 322 | 322/322 SHA/dHash/报告嵌图一致；review fallback 35 |
| round4 | atlas-collection@c29304c | docs/atlas-collection-round4 | 92 | 92/92 SHA/dHash/报告嵌图一致 |
| round5 | atlas-collection@632fad5 | docs/atlas-collection-round5 | 17 | 17/17 SHA/dHash/报告嵌图一致 |
| round6 | atlas-collection@65a8234 | docs/atlas-collection-round6 | 27 | 27/27 SHA/dHash/报告嵌图一致；review 3行带村籍括注 |
| round7 | atlas-collection-r7@014cbb3 | docs/atlas-collection-round7 | 34 | 34/34 SHA/dHash/报告嵌图一致；review fallback 20；branch_attested 为中文馆藏名/注 |
| round8 | atlas-collection@10e8d17 | docs/atlas-collection-round8 | 94 | 94/94 SHA/dHash/报告嵌图一致 |
| round9 | atlas-collection@b819d1d | docs/atlas-collection-round9 | 84 | 84/84 SHA一致；dHash 83/84唯一，1对同版式碰撞复现并标注 |
| round10 | atlas-collection@f63e3d5 | docs/atlas-collection-round10 | 49 | 49/49 SHA/dHash/报告嵌图一致 |
| archive-r8 | atlas-archive-r8@24da994 | docs/atlas-collection-archive | 24 | 24/24 SHA/dHash/报告嵌图一致；Wayback公开存档 |
| texts-r8 | atlas-texts-r8@9ba1a0e | docs/atlas-texts-r8 | 5 | 5/5 公有领域历史图版 SHA/dHash/报告嵌图一致；跨府分类保留空支系观察 |
| supplements-diannan-zhoucheng | atlas-form-pilot | docs/atlas-diannan-zhoucheng | 23 | 23/23 新研究画面SHA/宽高/原件一致；无声明dHash，重算64/256 |
| supplements-binchuan-wase | atlas-collection | docs/atlas-binchuan-wase | 40 | 40/40 净增画面SHA/dHash/宽高一致 |
| overseas-r8 | atlas-overseas-r8@963c491 | docs/atlas-overseas-r8 | 92 | 92/92 SHA/dHash/报告嵌图一致；80条publishable-candidate仅许可候选 |
| zhoucheng-wedding（辅助） | atlas-form-pilot | docs/atlas-zhoucheng-wedding | 38文件帧/31净新 | 研究21/候选9/旁支1/旧6；严格0可发布0 |
| forms r3-r3h + garment-study | atlas-form-pilot@5a9ed91 | docs/atlas-furen-form-r3..r3h；docs/atlas-garment-study | 260/260原照 | 辅仁177件254原照 + AF-120/121/122 3件6原照；branch_claim全空；正式矩阵增量0 |

**未交付/未提交/不计批次（逐项注明）：**

- `round11`：status=`not_delivered`，counted=`no`。atlas-collection/docs/atlas-collection-round11 尚不存在，按未交付跳过并注明（依据：`ls atlas-collection/docs`）
- `texts-r8b`：status=`not_delivered`，counted=`no`。atlas-texts-r8/docs 下仅 atlas-texts-r8，无 r8b 交付目录（依据：`ls atlas-texts-r8/docs`）
- `overseas-r8`：status=`committed_delivered_and_counted`，counted=`yes_images_but_publishable_claims_not_granted`。docs/atlas-overseas-r8 已提交交付（HEAD 963c491）并纳入92图逐图核验；其 evidence 声明 80 条 publishable-candidate/publishable_delta=1，按固定索引口径缺 publishable=yes+review_ref+admission，且29幅现代可辨识人像/肖像待核，故仅作为许可候选记录，不计为publishable（依据：`git -C atlas-overseas-r8 log -1; image-ledger.csv overseas-r8 rows`）
- `branch-history-p1`：status=`delivered_committed`，counted=`no`。已提交交付，文献类无影像（依据：`git -C atlas-evidence-index ls-files -- docs/atlas-branch-history-p1; ls docs/atlas-branch-history-p1`）
- `atlas-tier-a-supplement`：status=`not_delivered`，counted=`no`。只存在空壳 build/atlas-tier-a-supplement/{originals,pages,qa,report}，无 docs/atlas-tier-a-supplement 安全文本，按未交付跳过并注明（依据：`ls atlas-collection-r7/build/atlas-tier-a-supplement`）

## 二、逐图重算与净增台账

- 合并新图 **903** 幅（r3–r10/存档/texts/两批补采/海外；均与旧基线同SHA命中0），固定索引新SHA唯一903、dHash64唯一902（round9 1对同版式碰撞）；另 zhoucheng-wedding 38文件帧/31净增画面单独列 `ledger_class=analysis_only_not_matrix`。
- 全部903幅原件SHA-256、dHash64/256、尺寸、字节与各批 `evidence.csv`/`image-delta.csv`/`report-image-map.csv` 声明逐一重算；各批原报告内嵌图哈希多重集与map一致（322+92+17+27+34+94+84+49+24+5+92=840，另两批补采63图按image-delta/evidence-delta声明核验、无报告嵌图map）。`review.csv` join exact/fallback：r3 287/35，r7 14/20，其余exact；branch注释差异 round6 3、round7 34、overseas 0 均保留原注以有效branch ID并入。
- **海外-r8特殊口径**：92幅已提交并逐图核验，80幅声明的 `publishable-candidate/publishable_delta=1` 只是“明确PD/CC0/CC BY/CC BY-SA/PDM + 可核出处链”的许可候选；按固定索引口径缺 `publishable=yes`+`review_ref`+`admission`，且29幅现代可辨识人像需肖像/人格权复核或ghost化，故本版仅计研究级并入，**publishable仍0**，声明值另列于台账 `publishable_claim_note`/`baseline-delta.csv`。
- **局部形制**：r3 10件/31原照、r3b 12/26、r3c 14/24、r3d 15/25、r3e 20/26、r3f 24/40、r3g 30/30、r3h 52/52（辅仁177件254原照全部研究）；garment-study 3件6原照（AF-120/121/122）；合计180件/260原照/1458观察/2441像素框/823研究格（+garment18观察对/36框）。逐层 SHA/尺寸/字节0差异，像素框全部落在原图范围，branch_claim非空0。
- **文本类**：branch-history 95条/344行（直接149、语境195）；p0 74条/35复核（21项清单+14旧志对校，9处纠错）；p1 40条/17复核（已提交，文献类无影像，不改变矩阵）；texts-r8 17条文献+5图版；r3–r10/archive literature合计270行。geography-check 50项（确认35/部分7/更正5/存疑2/未找到1）；attribution-fix 110行对照（更正18/标注79/确认13）、42证据、17复核。

## 三、基线差异（固定索引口径）

| 口径 | 固定基线2bbfd4e | 前次r3r4 | 本版v2 | 较基线 | 说明 |
|---|---:|---:|---:|---:|---|
| observations | 1228 | 1642 | 2131 | 903 | 固定索引观察记录；基线1228，r3r4并入后1642 |
| associations(asset_id,branch) | 1023 | 1437 | 1926 | 903 | 每新素材一条关联（含空支系与历史图版） |
| unique_assets | 948 | 1362 | 1851 | 903 | SHA-256唯一素材键；新图811+海外92=903零旧库同SHA命中 |
| independent_units(view_id) | 924 | 1338 | 1827 | 903 | 新图逐张独立，无同画面合并 |
| independent_picture_keys | 752 | 1166 | 1655 | 903 | 按可比kind映射且kind在IMAGE_KINDS |
| research_records | 292 | 706 | 1195 | 903 | 固定索引count_material按view_id归并；updated=1195 |
| candidate_records | 526 | 526 | 526 | 0 | 固定索引count_material按view_id归并；updated=526 |
| strict_records | 18 | 18 | 18 | 0 | 固定索引count_material按view_id归并；updated=18 |
| publishable_records | 0 | 0 | 0 | 0 | 固定索引count_material按view_id归并；updated=0 |
| matrix_cells | 5429 | 5730 | 7241 | 1812 | 全轴矩阵格（gender/age/age_band/cohort/marital/role/occasion/parts/view/era/交叉） |
| research_cells | 888 | 1271 | 2849 | 1961 | research>0的矩阵格；基线888 |
| new_research_cells | 0 | 383 | 1961 | 1961 | 相对固定基线研究>0且基线为0/键不存在 |
| strict_cells | 53 | 53 | 53 | 0 | 严格格不变 |
| publishable_cells | 0 | 0 | 0 | 0 | 可发布格保持0 |
| gap_cells | 3110 | 3110 | 3110 | 0 | L3补缺队列不变 |
| source_families_total | 114 | 146 | 246 | 132 | 固定索引source_family并集；本次新增家族132 |

固定索引重算：`research=1195`（基线292+新图903）、`strict=18`（仍仅剑川金华18）、`publishable=0`、`candidate=526`、`counterevidence=17`、`excluded=71`；矩阵格5429→7241（键+1812），研究>0格888→2849（新增研究格+1961），严格格53、可发布格0、补缺队列3110。新增研究格按轴：`{"age": 37, "age_band×view": 321, "cohort×view": 315, "era": 139, "gender": 73, "marital_status": 17, "occasion": 169, "parts": 415, "role": 160, "view": 309, "age_band": 3, "cohort": 3}`。

**就绪度矩阵（支系×年龄×场合×部件，研究/严格/可发布分列）：**

- `matrix-update.csv`：1201行（证据格1190 + 部件级形制格11），逐行给出 baseline/updated/delta research·strict·publishable 计数、视角统计、同人同套、形制依据、文献、待证项与依据路径。
- 分级：A=25（不变）/ B=748（+45）/ C=417（+14）；readiness研究唯一画面1181（prior 1132，+49 round10）、严格18、可发布0。
- 口径差说明：固定索引 `research=1195` 按 view_id 归并；readiness `unique_research=1181` 为补采/海外/婚礼等合成口径（含基线行去重差57与zhoucheng-wedding研究21，未计海外92），两者不混用；本版readiness仍不含 overseas-r8 92（未作交换表并入其矩阵），仅固定索引并入海外92。
- 口径修正：`C26 苍洱湾桥镇` 在原 `atlas-draw-readiness` 被并入 `dali-yinqiao`，本版改记 `dali-yunnan` L1 语境（attribution_scope=town_context_attributed），待独立支系档证据；其余旧账不动。

## 四、严格准入与可发布缺口（`gate-checklist.csv` 12项）

- **严格：18**（仅剑川金华试点；全批净增0）。**可发布：0**（全批应用净增0）。技术/专业配额仍 FAIL：18/101照片、人物13/71、成衣部件5/30，完整包未达标。
- 新图未归支系 309/903（含texts 5、r3/r4 242、r8 4、r6 3、补采旁支/语境、海外非白族/未注原注55等）；可比片种photo 123/903（r4人物59+海外photo等），馆藏/展陈/文献/历史图版均非严格；新图人物/群像口径415（无age 165、无gender 158、无marital 173）；view含背面/侧后仅18张，同人同套正/侧/背全身仍0。
- **P1许可**：海外81幅 `license_class=redistributable`（80许可候选+1弱出处研究）使可分发权利候选出现，但肖像/人格权（29现代可辨识人像）、署名/同协议、可发布=yes+review_ref 均未齐；其余新图仍internal-only/公有领域仅内部研究。P2肖像同意、P3发布审核、P4第三方链/高清原件、P5金华18严格授权/肖像均仍缺。

## 五、可画部件就绪度与局部形制（`readiness-update.csv`）

- 180件/260原照逐件列于 `readiness-update.csv`（row_type=form_item），含件号/类名/原照/观察/像素框/视角/缺视角/未知/最少补证/依据路径；部件级row_type=form_part汇总：头饰56、围腰37、腰带/飘带17、其他配饰17、织物14、背扇/包12、上衣8、银饰6、鞋5、背心4、长衫4（件数；原照/观察/像素框详见CSV）。
- A档25格仍集中于周城（实婚同场新娘/新郎+周城型平铺）、凤羽老年日常、金华严格18人物工艺格、甸南新娘头饰+织物局部；A≠严格/可发布/四视图。零件级形制格11项全A（仅部件级未归支系，branch_claim全空，型名≠村籍）。

## 六、下一批高价值补证与局部形制研究顺序（`next-priorities.csv`，依据路径见CSV）

**补证优先序（前10）：**
1. **周城实婚新娘/新郎同人同套正/侧/背全身 + AF-120/121/122 原征集卡/尺标/开襟内面**（大理·周城）——zhoucheng-wedding净新31/研究21、同场正/背/侧后但仍非同套四视图；garment-study 3件6原照缺侧/解扣/尺标；周城型馆藏型名≠村籍；readiness A档7格；依据：`atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md;atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv;atlas-form-pilot/docs/atlas-garment-study/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md`
2. **甸南新娘/杨文焕/赵焕珍/杨芝雄全套同人正/侧/背 + 陈萍征集套藏品号/原刊/尺标**（鹤庆·甸南（金墩乡片区））——r8/r9/r10连续净新但无同人全套正/侧/背全身；r10补官方名录入网但杨文焕全套新娘装侧背0；彩龙帖仅作者自述新娘；甸南非乡镇、为金墩乡片区；依据：`atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-evidence-index/docs/atlas-branch-history-p1/README.md`
3. **剑川金华严格18张授权/肖像同意 + 非鞋部件背面 + 省博藏品号/高清图**（剑川·金华）——全库唯一严格18张（人物13/鞋5），可发布0；完整包与技术/专业配额FAIL；r10补省博2020展剑川金华新娘服描述但仍缺藏品号与日常女装；依据：`atlas-evidence-index/docs/atlas-evidence-index.md;atlas-index-r2/docs/atlas-index-v2/gate-checklist.csv;atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md`
4. **凤羽老年同人侧/背/实名原注/肖像同意 + 凤凰帽/鱼尾帽原刊与公开镜像**（洱源·凤羽）——r8/r9补凤羽30+9净新（老年实名/栽秧节/肖像展）但同人侧背0、凤凰帽原刊仍0；r3/r4多次超时；p0/p1记凤凰帽由来与鱼尾帽别称；依据：`atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-evidence-index/docs/atlas-rounds-r3r4/next-evidence-priorities.csv`
5. **宾川萂村画册原摄影/ISBN/授权 + 白底多视合成逐图题注/套别/身份 + 童帽同件正背**（宾川（大营镇萂村/鸡足山沙址））——r5画册页翻拍13、r9萂村35+童帽14净新，但画册为翻拍、多视合成非同人且逐图无题注；r10补杨艺华8/TITLE；童帽题名多种仍在；依据：`atlas-collection/docs/atlas-collection-round5/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection/docs/atlas-binchuan-wase/README.md;atlas-collection-r7/docs/atlas-attribution-fix/README.md`
6. **云龙关坪/甸南高建辉 m6203 原图/展签 + 字勤飞9图逐图题注/同人侧背 + 云龙山地形制**（云龙·关坪）——r8补关坪30净新、r10补云龙嫁衣6新但逐图无题注；高建辉m6203仅公开小预览；关坪元里场/龙棚组已确认；r8漏字勤飞9图未逐图绑定；依据：`atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-evidence-index/docs/atlas-supplements/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md`
7. **海东/上关/双廊：省博2020藏品号与图录 + 上关镇/村原展签 + 王秉秀/赵新莲/刘茂菲同人侧背 + 鱼尾帽/7米包头实物**（大理·海东/上关/双廊）——r7馆藏号0/34；r8/r9/r10补王秉秀/赵新莲/刘茂菲/周城火把节/海东舞台但同人侧背0；archive找回省博展3图；上关镇vs喜洲上关村未定；依据：`atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-archive-r8/docs/atlas-collection-archive/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md`
8. **邓川/右所：邓川镇本镇日常单图 + 《洱源县民族宗教志》1960s头饰内页 + 右所城西/阿吉慧异体**（洱源·邓川/右所）——r6净新27集中于右所团结/城西而非邓川镇本镇；r8杨富花籍贯邓川但摄于大理古城；r9邓川仍0净新；志书仅目录付费未取；依据：`atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/README.md`
9. **云龙黑布帕：撤回/核证“二丈四尺/未婚不露顶/银双尖簪” + 云龙县志/旧州/盐井志 + 文化馆实物**（云龙·黑布帕）——p0为阴性结论：旧引E-L010/S010原页404，公开无“二丈四尺/露顶/红绳分盘/黑网布”原文；康熙《云龙州志》卷五无白人服饰条；建议旧构件卡字段标未证或撤回；依据：`atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/gaps-update.md;atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection/docs/atlas-collection-round9/README.md`
10. **兰坪拉玛人：第二村/年龄段实物 + 和春武《白族拉玛人服饰图鉴》 + 民博4104征集卡/分类依据**（怒江·兰坪（拉玛人/那马人））——p0补赵佳敏全文：石登/营盘色彩年龄分段；民博4104“勒墨人/兰坪”由冲突改部分确认（族称可通、具体支系待征集卡）；张岳芳无背面全身；依据：`atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round10/README.md`

**局部形制研究优先序（前10，透明评分=缺视角×3+最少补证×2+未知+单照+框数+关键件加权）：**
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

- **待决1**：`atlas-overseas-r8` 80幅许可候选是否在后续建立正式发布审核表（需 `publishable=yes`+`review_ref`+肖像/人格权复核/ghost化+CC BY-SA署名协议）；本版不将其计为可发布。
- **待决2**：`branch-history-p1` 已提交交付（文献40条/复核17行，无影像），本版仅计文献计数、不并入影像矩阵；其内容不改变图片/矩阵/严格/可发布。
- **待决3**：`round11`、`texts-r8b`、`atlas-tier-a-supplement` 未交付（tier-a 仅空build壳）；`atlas-overseas-r8` 已提交交付；后续交付可按同一脚本续跑并入。
- **待决4**：旧账归属/勘误（黑布帕旧字段、上关镇/村、4104勒墨人/拉玛人、喜洲本村/周城/芸作、邓川/右所、彩龙平台、六合/中江拆档、甸南=金墩乡片区、“荛村”疑“萂村”）按 `geography-check`/`attribution-fix` 标注，不静默改旧账；本版仅修正 readiness 中 C26 的 dali-yinqiao→dali-yunnan 归属。
- **待决5**：`r3h` 52件与garment-study 3件均缺征集卡/采集村/带单位刻度尺同平面正背/解扣内面/授权；形制研究仍只到内部观察，不能出正式图/四视图/卡面/发布。

## 八、复跑与离线验收

在本工作区根目录执行（依赖 Python3.9+、Pillow、PyYAML；只读同机兄弟工作区与 `/Users/louis/project/march-dali-costume` 主仓；断网验收需 `ego-browser`）：

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2
python3 docs/atlas-index-v2/verify_v2.py      # 逐图重算+固定索引合并+gate-checklist+verification-data.json
python3 docs/atlas-index-v2/build_report.py  # baseline-delta/next-priorities/summary/README+report.html
sh docs/atlas-index-v2/run_offline.sh        # ego-browser 1280/390 断网验收 -> offline-qa.json
```

本地实跑：离线报告 `build/atlas-index-v2/report.html`，20,144,998 字节，SHA-256 `da59d56df2f2e2b4f9604981ba240bbb85b0149b60ade2da4bfa69dece4b6004`，内嵌图 941 幅（逐图缩略显示副本 data:image/jpeg）。断网双视口（1280/390）验收回执见 `offline-qa.json`：`navigator.onLine=false`、全部内嵌图 `img.decode()` 成功、外链与外部资源请求0、页面无横向溢出；各批原件哈希/尺寸/dHash从工作区只读缓存逐图重算，图片未上传未推送，旧账未改。

> 口径边界：安全文本不含图片字节；含图报告、缩略图、原始缓存均留在 Git 忽略目录 `build/` 或原工作区忽略目录；本目录不推送、不联系机构、不改旧账。
<!-- OFFLINE-QA -->

### 离线双视口断网验收回执（本地实跑）

- 报告：`build/atlas-index-v2/report.html`，20,144,998 字节，SHA-256 `da59d56df2f2e2b4f9604981ba240bbb85b0149b60ade2da4bfa69dece4b6004`，内嵌图 941 幅（台账 941 行）。
- 回执：`offline-qa.json`（ego-browser task `图谱索引第二版离线验收 offline-PcoSZ5`）；空目录副本、CDP 断网 `navigator.onLine=false`、禁用缓存。

| 视口 | onLine | images | embedded | decoded | externalLinks | externalResources | scripts | links | viewport==scrollWidth |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1280 | false | 941 | 941 | 941 | 0 | 0 | 0 | 0 | true (1280) |
| 390 | false | 941 | 941 | 941 | 0 | 0 | 0 | 0 | true (390) |

- 结论：1280 与 390 双视口均断网通过，941/941 为 data:image 内嵌并逐一 decode 成功，外链/外部资源/脚本/link 均 0，无横向溢出。
