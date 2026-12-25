# atlas-index-v3-coverage · 白族服饰图谱六维覆盖矩阵（v3）

这是**建账**，不是采集。目标只有一个：把 2026 年历轮（v2b 固定索引 + round12 + r13 五路 + r14 + r15 + overseas-r9 + texts-r14-plates）交付的逐图台账，合并成一张能直接判定「**还缺哪些格**」的全局矩阵，并把缺口按可执行价值排好序。

- **不做**：不采集、不下载、不判形制、不改任何旧账（`docs/atlas-index-v2b/` 与各兄弟 worktree 全部只读）。
- **不做**：不发布、不生成小红书稿；本目录只产出账。
- 形制判断与绘图的前置顺序（先收集证据 → 再定形制 → 最后绘图）未被本任务触碰。

## 1. 文件清单

| 文件 | 说明 |
| --- | --- |
| `coverage-v3.csv` | 六维矩阵本体，55,488 行 = 102 个地点 × 17 场合 × 8 年龄 × 4 视角，每格给 `net_new_count` 与 A/B/C/D 分布 |
| `gaps-priority.csv` | 全零「村×场合」块 747 条，按价值打分排序（1 条 = 一个村在某场合整块空白） |
| `branch-summary.csv` | 按县（13 行）+ 按支系（若干行）的覆盖度汇总 |
| `locations.csv` | 地点登记表：102 个地点键、归并后的规范名、归入桶、图量 |
| `records-v3.csv` | 归一化逐图账 1,861 行（净新 1,756 + 登记未计 105），每行带六维归一结果与计数理由 |
| `summary.json` | 复算用关键数字（轮次对账、县排行、top20 缺口、输入 commit） |
| `build_report.py` | 唯一构建脚本：读只读输入 → 归一 → 去重 → 矩阵 → CSV → 报告；`--check` 只跑断言不写盘 |
| `verify_offline.js` / `run_offline.sh` | 1280 / 390 断网双视口验收 |
| `offline-qa.json` | 上述验收的实测结果 |
| `build/atlas-index-v3-coverage/report.html` | 单文件离线报告（`build/` 被 git 忽略；需先跑脚本生成） |

## 2. 输入与溯源

所有输入按只读读取，读的是各 worktree 的工作树文件（不是提交快照），下表 commit 为读取时各仓 HEAD，供回溯。

| 轮次 | 工作树 @ commit | 输入文件 | 交付声明净新 | 本账计入 |
| --- | --- | --- | --- | --- |
| base-v2b | `atlas-index-r2` @ `fdbcb66` | `docs/atlas-index-v2b/image-ledger.csv` | 1218 | **1218** |
| round12 | `atlas-collection` @ `5758434` | `docs/atlas-collection-round12/image-delta.csv` + `evidence.csv` | 54 | 54 |
| r13-jianchuan | 同上 | `docs/atlas-collection-r13-jianchuan/evidence.csv` | 54 | 54 |
| r13-heqing | `atlas-collection-r7` @ `8fb3c8a` | `docs/atlas-collection-r13-heqing/evidence.csv` | 24 | 24 |
| r13-eyuan | `atlas-archive-r8` @ `09be951` | `docs/atlas-collection-r13-eyuan/evidence/evidence.csv` | 68 | 68 |
| r13-south-counties | `atlas-index-r2` @ `fdbcb66` | `docs/atlas-collection-r13-south-counties/image-delta.csv` + `evidence.csv` | 62 | 62 |
| r13-dali-ba | `atlas-evidence-index` @ `019f97e` | `.../r13-dali-ba/image-delta.csv` + `evidence.csv` + `coverage.csv` | 70 | 70 |
| r13-yunlong-lanping | `atlas-texts-r8` @ `bb31512` | `.../r13-yunlong-lanping/review.csv` + `evidence.csv` | 94（A 级） | 94 |
| r14-dali-ba-holes | `atlas-collection-r7` @ `8fb3c8a` | `.../r14-dali-ba-holes/image-delta.csv` + `evidence.csv` + `coverage.csv` | 38 | 38 |
| r15-age-ceremony | `atlas-collection` @ `5758434` | `.../r15-age-ceremony/image-delta.csv` + `evidence.csv` + `age-coverage.csv` | 46 | 46 |
| overseas-r9 | `atlas-overseas-r8` @ `ae24961` | `docs/atlas-overseas-r9/evidence.csv` + `r9b/ethnic-review*.csv` | 124 下载净新 | **19**（见 §4.3） |
| texts-r14-plates | `atlas-texts-r8` @ `bb31512` | `docs/atlas-texts-r14-plates/plates.csv` + `review.csv` | 9 | 9 |
| 支系史料 | `atlas-evidence-index` @ `019f97e` | `docs/atlas-branch-history/literature-by-branch.tsv` | — | 只用于缺口打分 |
| 勘误 | 同上 | `docs/atlas-ledger-errata/errata.csv` | — | 只读；仅涉云龙黑布帕形制字段，**影像层无影响** |

合计：**1,218 + 538 = 1,756 幅净新入册**，全部 SHA-256 唯一。

## 3. 计数口径（只计净新，绝不重复）

1. **底座固定**：`image-ledger.csv` 1,256 行，剔除 `ledger_class=analysis_only_not_matrix` 的 38 行（周城婚礼帧等分析用帧）后 **1,218 行**为 v2b 固定索引新图；去重列用 `sha256_declared`（缺失回落 `sha256_recomputed`）。
2. **只追加 v2b 之后交付的轮次**，逐轮按该轮 `net_new=1` / `duplicate_status=net-new` / `review_include=yes` 判定。
3. **轮次口径差异单独处理**，不改轮次声明：
   - r13-yunlong-lanping：仅 `tier=A` 的 94 幅计入；B 级 35 幅「同场多族、族别未逐图注明」不计净新（口径见该轮 README）。
   - overseas-r9：131 条 evidence 中 `dedup_status ∈ {new, suspect-near}` = 124 条为下载净新；其中 `is_bai=是` 17 幅 + r9b 回写 `R9-C-037/R9-C-041` 2 幅 = **19 幅**族属可归入白族，进矩阵（落「海外馆藏（州外）」桶）；其余 105 幅（否 87 / 待核 18）**登记在 `records-v3.csv` 但不计数**，以避免用苗族/彝族器物虚增白族覆盖率。r9b 本轮无新图。
4. **全局 SHA-256 去重**：跨轮按入册顺序「先到先得」，重复者并入首次记录（`counted=0`、`dup_of` 指向首条、`count_reason` 写明）。**实测命中 0**（1,756 幅 1,756 个唯一 SHA）；该步仍保留，`--check` 每次复验。
5. `round11` 已在 v2b 底座内（290 幅），不重复追加。

## 4. 六维定义与归一化

| 维度 | 取值 | 来源与规则 |
| --- | --- | --- |
| `location_level1` | 县/市 + 州外桶（`海外馆藏（州外）`、`保山市（州外）`、`玉龙县（州外）`、`州外·省域未记（州外）`） | 逐图 locality / 轮次 county / 支系 place 三级回落 |
| `location_level2` | 镇/乡/街道；未到镇则空 | 同上 |
| `location_level3` | 村/自然村；未到村则空 | 同上 |
| `occasion` | 17 值（见 §4.2） | 逐图 occasion 原文 + caption 归一 |
| `age_band` | 8 档（r15 `age-coverage.csv` 规范）：0–3 / 4–6 / 7–12 / 13–17 / 18–40 / 41–59 / 60+ / 未标 | 岁数、出生年（按 2026 折算）、称谓词（婴/童/少女/青年/中老年/老年） |
| `angle` | 正面 / 侧面 / 背面 / 未注 | 正/背关键词、`侧X` 归侧面；多向并置（如「正面／侧面」）判 `未注` |

### 4.1 「未注」的三层处理（关键）

- **未注不等于缺**：格内 `angle=未注`、`age_band=未标`、`occasion=未注` 都是**合法取值**，会被计入矩阵并单独占列，绝不用「应该怎样」去填。
- **完全未挂靠的地点单列**：`bucket=unattributed`（如 base 的馆藏器物卡无村籍 377 幅）只出现在 `未注||` 这一行，**不进入任何村的分子或分母**，也不进入 gap 排序；报告第五节单列。
- **只到镇/县的部分地点保留为独立块**：`bucket=town_only` / `county_only`，照实记格，但**不算作村**，不参与「村×场合」缺口排序。

### 4.2 场合词表（17）

日常｜赶街/集市｜栽秧会/开秧门｜三月街｜火把节｜绕三灵｜本主节/接本主｜开海节｜其他节庆｜婚礼/回门｜丧葬/孝服｜祭仪/供物｜表演/舞台｜展览/陈列｜劳作/工艺｜其他明注｜未注

归一按序：英文 token 全匹配 → 中文关键词（葬→丧葬、祭→祭仪、本主、火把、三月街、绕三灵、栽秧、开海、婚礼/打歌、赶街/庙会、展览/博物馆、走秀/演出、刺绣/扎染/银器/作坊、节庆/梨花节/二月会）；命中即 `occasion_attested=1`，否则 `未注/0`。

## 5. 地点归并规则（同名村必须并）

规则表在 `build_report.py` 的 `LOC_RULES`（约 118 条正则，**先具体后泛化**，命中即定三元组），`locations.csv` 是它的可核结果。要点：

| 原文 | 归入 | 说明 |
| --- | --- | --- |
| `周城村`、`喜洲镇周城村`、`周城村（璞真扎染博物馆）`、`周城村（大青树北广场一带）` | 大理市 / 喜洲镇 / **周城村** | r14 已先例「喜洲镇周城村（重复登记）→周城村」；本账延续，r13-dali-ba 的 19+2 幅并作 21 幅 |
| `江尾街`、`上关村` | 大理市 / 上关镇 / **上关村（江尾街）** | 江尾街即上关村委会驻地 |
| `萂村（黑家邑）` | 保留独立自然村键 | 自然村不强行并入行政村，避免把两个自然村的证据混算 |
| `文盛街`、`大寺街` | 弥渡县 / 密祉镇 / **文盛街（大寺街）** | |
| `沙址村`、`沙址村委会（白草龙村/寺前村）` | 宾川县 / 鸡足山镇 / **沙址村（白草龙/寺前）** | |
| `大营村`、`大营社区（七宣等）`、`七宣` | 祥云县 / 禾甸镇 / **大营村（七宣）** | |
| `右所镇（行政村原文未注）`、`凤翔书院（行政村原文未注）`、`邓川镇（…）` | 县 / 镇 / 空 | 村籍原文未注 → 降为 `town_only`，不编村名 |
| `巍山县「绣苍洱」特展（上海国际时尚周）`、`市集舞台` | 仅到县 | 展会/舞台没有村籍 → `county_only` |
| `大理府`、`Tali Fu`、1925 图版页眉（`南門施粥廠`/`女子學校` 等） | 大理市（仅到县） | 历史图版按县级挂靠 |
| `未注`、`原文未`、`村籍缺`、`展品来源村籍缺` | `未注` 桶 | 见 §4.1 |

## 6. 证据等级 A–D（`grade` + `grade_source`）

1. **优先用轮次自带**：`evidence_grade` / `attest_level`（eyuan A9/B55/C4、dali-ba 与 r14 的 A/B/C、plates D10/C4/B2/A1、r15 B22/C24、south A20/B54）。`grade_source=explicit`，共 223 幅。
2. **无自带时派生**（`grade_source=derived`，共 1,533 幅）：

| 等级 | 判据 |
| --- | --- |
| A | 该图自身写明村籍（`locality_raw` 非空）且支系可落且场合有直证 |
| B | 村籍逐图直证（有支系或场合），或村籍来自支系表回落 + 支系 + 场合齐备 |
| C | 只到镇/县但支系或场合有据，或村级只缺一项 |
| D | 以上皆不成立（含无村籍的馆藏器物卡、海外馆藏） |

分布：**A 174 / B 200 / C 991 / D 391 = 1,756**。

## 7. `coverage-v3.csv` 字段

`location_level1/2/3`、`location_key`、`bucket`（village/town_only/county_only/out_prov/unattributed/overseas）、`out_of_prefecture`、`occasion`、`age_band`、`angle`、`net_new_count`、`grade_A..D`、`grade_unrated`、`rounds`（该格由哪些轮次贡献）、`cell_state`（filled/zero）。

行数恒等于 `地点数 × 17 × 8 × 4`，`--check` 每次复验。**全零格 55,164 / 55,488（99.4%）不是异常**：视角未注占 71%、年龄未标占 96.6%，绝大多数图落在「未注×未标×未注」这一小簇格里，544 格交叉积因此天然稀疏。判断「哪里缺」请看 `gaps-priority.csv` 的村×场合块，不要读格覆盖率的分母。

## 8. `gaps-priority.csv`：缺口怎么排

**排名单元是「村×场合」整块**（块内 8 年龄 × 4 视角 = 32 子格全零），不是把 32 个子格逐条排——否则同一个缺口会被拆成 32 条噪声。共 747 块。

打分（可复算，字段全在 CSV）：

```
score = 40×核心村(白族核心村：verified_branch/binhai_core/county_core)
      + min(24, 该村支系史料条数)          # literature-by-branch.tsv，有史料可挂靠
      + thin_bonus(10 若村内 0 幅 / 5 若 1–3 幅)   # 越薄边际收益越高
      + 场合权重 OCCASION_WEIGHT            # 开海13 丧葬13 祭仪12 栽秧10 三月街10 火把10 绕三灵10 本主9 日常9 赶街9 婚礼8 劳作8 其他节庆7 舞台7 其他明注5 展览4
      - 12×R12 已采场合(婚礼/回门、丧葬/孝服、祭仪/供物、本主节/接本主)
      - 6×同村同场合已由 R12 采过
```

档位：`P1 ≥60`、`P2 40–59`、`P3 20–39`、`P4 <20`；同分按 核心村 → 史料多 → 村内图少 排序。

**场合地域适用性过滤**（否则会造出伪缺口）：`开海节` 只在大理市洱滨四镇（双廊/挖色/海东/上关）；`绕三灵` 只在大理市；`栽秧会/开秧门` 只在坝区四县（大理市/洱源/剑川/鹤庆）；`三月街` 只在州内；`展览/陈列` 不进村（博物馆/图录场合）。被过滤的块不参与排序。

> ⚠️ **R12 降权的含义**：R12 实采场合是 {婚礼/回门、丧葬/孝服、祭仪/供物、本主节/接本主}，因此这四类在排序里被主动降权。**「丧葬最缺」不等于「丧葬最优先」**——它已被系统采过一轮，边际价值低于从未触碰的栽秧会/开海节/三月街。

## 9. `branch-summary.csv`

- `row_kind=county`：13 行（大理市、鹤庆、剑川、宾川、洱源、兰坪、云龙、弥渡、巍山、祥云、漾濞、玉龙（州外）、永平）。`未注`、`海外馆藏（州外）`、`大理州（县级未落）` 三桶 `rankable=no`，不进县排行。
- `row_kind=branch`：按 `branch_id` 汇总，含 `lit_count`（史料条数）。
- 字段：`villages_with_images/villages_in_scope`、`images_counted`、`blocks_covered/blocks_total`（村×场合块覆盖，**推荐看这个**）、`cells_evidence/cells_total`、`occasions_covered`（16 个非未注场合里覆盖了几个）、`ages_covered`、`angle_front/side/back`、`grade_A..D`、`top_zero_occasions`。

## 10. 本次读数

- 净新入册 **1,756** 幅；登记未计 **105** 幅（overseas-r9 非白族）。
- 六维总格 **55,488**（102 地点）；有证据格 **324**；全零格 **55,164**。
- 在册村级点 **60**（含 7 个零图靶点：桃源、才村、龙龛、康廊、青山、河尾、梨园）。
- 全零块 **747**；P1 93 / P2 403 / P3 77 / P4 174。
- 县排行（按归到该县的净新图）：大理市 247 → 鹤庆 202 → 剑川 168 → 宾川 152 → 洱源 152 → 兰坪 86 → 云龙 69 → 弥渡 18 → 巍山 13 → 祥云 12 → 漾濞 6 → 玉龙（州外）4 → 永平 2。

## 11. 复现与验收

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2
python3 docs/atlas-index-v3-coverage/build_report.py --check   # 只跑断言，打印关键数字
python3 docs/atlas-index-v3-coverage/build_report.py           # 写 CSV + summary.json + report.html
sh docs/atlas-index-v3-coverage/run_offline.sh                  # 1280/390 断网验收（需 ego-browser）
```

`--check` 断言：① 每轮声明净新 = 本账计入（r9 以 19 为白族口径）；② `格数 = 地点数 × 17 × 8 × 4`；③ 有证据格 + 全零格 = 总格；④ 唯一 SHA = 计入数（去重命中 0）。任一不过退出码 1。

## 12. 已知边界

- 60 个村级点里，**只到镇/县的 354+666 幅**无法归村，它们会压低村级覆盖率；这是旧账的粒度事实，不是本账的遗漏。
- `occasion=未注` 838 幅（48%）主要来自 v2b 馆藏器物卡与历史图版，靠 caption 无法再细分；本轮不做猜测。
- 带年龄/视角直证的轮次只有 r15、round12 与 r13 的一部分，**年龄 96.6% 未标、视角 71% 未注**是真实采集缺口，正是下一轮该补的方向。
- `errata` 只涉云龙黑布帕形制字段，不改计数；本账未受其影响。
- 本目录不含任何形制判断与绘图产物；按项目既定顺序，形制未定前不开画。
