# 绘图前证据就绪度总表（atlas-draw-readiness）

2026-12-20。独立交付目录 `docs/atlas-draw-readiness/`；只读各工作区已有成果与台账，不改旧账、不推送图片、不联网、不联系机构。

## 1. 结论摘要

- **可发布 = 0**：全库研究级/严格/可发布三分口径中，严格仅 **18** 张（全部在剑川·金华），可发布 **0**；r3–r9、存档、texts、补采、婚礼批次严格/可发布净增均为 0。
- **A/B/C（证据格）**：A **25** / B **703** / C **403**（共 1131 格）；另有 **11** 个部件级形制格全部为 A（仅局部形制研究，未归支系）。
- **研究级底图**：研究 1132 张 + 严格 18 张 = **1150** 张；基线候选 567 条（索引口径 526 单位）。
- **像素框形制依据**：128 件 / 208 原照 / 989 观察 / **1890 像素框**；`branch_claim` 全空。
- **文献/来源索引**：224 条（branch-history 95、p0 74、texts 文献17、历史图版5、台账/分析25、形制研究8）；旧志对校14条、纠错9处。
- **边界**：A 仅“可进入局部形制研究/绘图试点”，不等于严格/可发布/完整四视图；任何未见视角、隐藏结构、人体比例均不得补画。

## 2. 交付物与复跑

| 文件 | 说明 |
|---|---|
| `matrix.tsv` | 总表：1142 行（证据格 1131 + 部件级形制格 11），39 列；按支系×年龄×场合×部件列出研究/严格/可发布/候选、正侧背多视、同人同套、形制/像素框、尺寸/比例、文献、待证项、依据路径。 |
| `sources-index.csv` | 来源索引 224 行：台账/形制/历史文献/图版/分析，含只读路径、URL 纯文本、证据层级、可用范围与限制。 |
| `readiness.md` | 本文件：结论、分级规则、A档清单、支系汇总、试点与补证排序、待决项、复跑。 |
| `offline-report.html` | 单文件离线报告（安全文本，无图片/外链/外部资源），支持搜索与按档/支系/部件筛选；1280/390 双视口断网验收回执见 `offline-qa.json`。 |
| `scripts/` | `build_dataset.py`（只读旧账重建 matrix/sources/summary）、`build_report.py`（本文件+HTML+manifest）、`verify.py`、`offline_qa.js`、`run_offline_qa.sh`、`run.sh`。 |
| `summary.json` `verification.json` `offline-qa.json` `build-manifest.json` | 汇总、结构/离线校验、双视口断网回执、产物哈希清单。 |

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-collection-r7
python3 docs/atlas-draw-readiness/scripts/build_dataset.py
python3 docs/atlas-draw-readiness/scripts/build_report.py
python3 docs/atlas-draw-readiness/scripts/verify.py
sh docs/atlas-draw-readiness/scripts/run_offline_qa.sh
# 或一键：sh docs/atlas-draw-readiness/scripts/run.sh --offline
```

## 3. 分级规则（A/B/C）

- **A（可进入局部形制研究/绘图试点）**：分支归属为 L3 村/片区级；研究级+严格图 ≥2 且覆盖“正面+侧/背/多视”或“多视+任一正/侧/背”，或严格 ≥2 且覆盖至少两类视角；年龄/身份档明确（非未注/女未注/群像）；场合非未注，且非工艺/舞台/肖像/历史图版语境（严格≥2 例外）；群像数不超过非群像可见图；不含州域通用层/未归支系。部件级形制格另按“有原照+像素框+观察”为 A，但 `attribution_scope=part_level_unattributed`。
- **B（可试画但缺关键项）**：有研究级图且有单人/单件可见结构，但缺侧/背/多视角、或年龄/场合未注、或群像占比高、或仅展开到县域/州域/工艺/舞台/肖像/历史图版语境。只可试画可见局部，不得补未见结构。
- **C（不可画）**：无研究级图，或只有群像/语境/不可用视角；未归支系保留观察但不入正式矩阵。
- **规范化说明**：支系、年龄/身份、场合、部件均由台账原字段按关键词归并（`age`/`age_band`/`role`/`person_or_object`/`caption`，`occasion`/`role`/`caption`，`parts`/`components`/`visible`），不据外观推断；`quote` 不用于身份/场合归并；同图跨部件重复计数（汇总按唯一画面去重：研究1132/严格18）。

## 4. 关键结论

1. **可发布=0、严格=18仅金华**：全库可发布净增/存量均为0；严格18张全部在剑川·金华（人物13/鞋类5，固定审计），其余支系严格=0。所有A档只到“局部形制研究/试点”，不能出正式四视图/卡面/发布。
2. **A档高度集中**：证据格A档仅25格，集中在周城(13)、凤羽(5)、金华(5)、甸南(2)；另有部件级形制格11格（未归支系）。其余支系/层级无A。
3. **研究级总盘**：研究级图片1132张+严格18张=可用研究底图1150张；基线候选567条（索引口径526单位，分支记录口径周城119/甸北120/甸南114/未归214）。
4. **局部形制研究与像素框**：辅仁r3–r3g 125件+AF-120/121/122 3件=128件/208原照/989观察/1890像素框；全部branch_claim空，馆卡型名（周城型/沙坪型/白族型/大理型）≠村籍。
5. **可核尺寸与比例边界**：馆卡/文献物件cm尺寸128件（测点/测量状态未证）；甸南9条物件内比；周城型3件平铺W/H比；甸北1份旧登记照H比（头宽1.50H等，侧面缺、围裙垂长缺）。全库无完整同人同图H+四视图比例；绝对尺寸估算0、像素—厘米换算0。
6. **正/侧/背与同人同套**：全库无同人同套正/侧/背全身四视图。最接近：周城实婚同场新娘/新郎正/背/侧后（非同套全件）、甸南新娘多来源代表集（好侧但无同人背面）、凤羽老年不同人物群像、金华严格单幅。S5仍未过。
7. **最大“有图无身份/场合”池**：宾川120研究图（萂村9轮净新35+童帽14等）却A=0/B=121/C=31；云龙关坪30图B=39/C=12；上关/双廊27图B=43/C=23；银桥/湾桥/凤仪36图B=42/C=4；多数缺逐图年龄/场合/题注，可试画但缺关键项。
8. **空白/极薄支系**：喜洲本村(1图1C)、六合/中江(1图1C)、阿石寨(1图1C)、漾濞(1图1C)、祥云(1图1C)、弥渡(2图1C)、巍山(3图4C)、黑布帕(3图3C)、腊坪(2图7C)、其他县(0)等不足以进入局部形制研究。
9. **文献/史料可用范围**：atlas-branch-history 95条（核心68+当代27；344行；34/35有直接条目）；branch-history-p0 74条（旧志对校14、纠错9）；texts-r8 17条+5幅公有领域图版。文献只作历史语境/色彩材质上限与找图线索，不能直接生成现代支系裁片或比例；待证项见下。
10. **地名/归属核对与待决项**：atlas-geography-check 50项：确认35/部分7/更正5/存疑2/未找到1；关键：甸南=金墩乡片区(非乡镇)、六合/中江拆档、彩龙=平台非村、荛村未找到疑萂村误写、上关镇/喜洲上关村并存、4104勒墨人部分确认、喜洲/周城/芸作分层。待决项见 readiness.md 第9节。

## 5. A档证据格与部件级形制格

### 5.1 A档证据格（分支归属）

| row_id | 支系 | 年龄/身份 | 场合 | 部件 | 研究 | 严格 | 视角覆盖 | 归属口径 | 同人同套 | 依据要点 |
|---|---|---|---|---|---:|---:|---|---|---|---|
| DR-0414 | 大理·周城 | 新娘/新妇 | 婚礼/婚服 | 头饰/头巾/帽 | 18 | 0 | 正11/侧1/背3/多0/斜4/特7/俯0/群0 | branch_attributed | 部分（同场婚礼新娘/新郎正、背、侧后；非四视图、非同套全件） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0415 | 大理·周城 | 新娘/新妇 | 婚礼/婚服 | 银饰/胸饰 | 13 | 0 | 正6/侧1/背2/多0/斜5/特5/俯0/群0 | branch_attributed | 部分（同场婚礼新娘/新郎正、背、侧后；非四视图、非同套全件） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0416 | 大理·周城 | 新娘/新妇 | 婚礼/婚服 | 其他配饰/道具 | 13 | 0 | 正2/侧1/背3/多0/斜7/特7/俯0/群0 | branch_context_attributed | 部分（同场婚礼新娘/新郎正、背、侧后；非四视图、非同套全件） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0417 | 大理·周城 | 新娘/新妇 | 婚礼/婚服 | 长衣/长衫/外套 | 9 | 0 | 正7/侧0/背1/多0/斜1/特1/俯0/群0 | branch_attributed | 部分（同场婚礼新娘/新郎正、背、侧后；非四视图、非同套全件） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0418 | 大理·周城 | 器物/无穿戴者 | 展陈/展示 | 其他配饰/道具 | 8 | 0 | 正8/侧0/背3/多0/斜0/特0/俯0/群0 | type_name_only | 无同人同套正/侧/背证据 | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布；馆卡型名≠村籍 |
| DR-0419 | 大理·周城 | 新娘/新妇 | 婚礼/婚服 | 裤/下装 | 6 | 0 | 正4/侧0/背1/多0/斜1/特0/俯0/群0 | branch_attributed | 部分（同场婚礼新娘/新郎正、背、侧后；非四视图、非同套全件） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0420 | 大理·周城 | 器物/无穿戴者 | 展陈/展示 | 上衣/袖 | 5 | 0 | 正5/侧0/背2/多0/斜0/特0/俯0/群0 | type_name_only | 无同人同套正/侧/背证据 | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布；馆卡型名≠村籍 |
| DR-0421 | 大理·周城 | 新郎 | 婚礼/婚服 | 其他配饰/道具 | 4 | 0 | 正1/侧0/背1/多0/斜2/特0/俯0/群0 | branch_context_attributed | 部分（同场婚礼新娘/新郎正、背、侧后；非四视图、非同套全件） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0422 | 大理·周城 | 新郎 | 婚礼/婚服 | 长衣/长衫/外套 | 3 | 0 | 正1/侧0/背1/多0/斜0/特0/俯0/群0 | branch_attributed | 部分（同场婚礼新娘/新郎正、背、侧后；非四视图、非同套全件） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0423 | 大理·周城 | 器物/无穿戴者 | 展陈/展示 | 领褂/坎肩/背心 | 3 | 0 | 正3/侧0/背1/多0/斜0/特0/俯0/群0 | type_name_only | 无同人同套正/侧/背证据 | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布；馆卡型名≠村籍 |
| DR-0424 | 大理·周城 | 新郎 | 婚礼/婚服 | 头饰/头巾/帽 | 2 | 0 | 正1/侧0/背1/多0/斜0/特0/俯0/群0 | branch_attributed | 部分（同场婚礼新娘/新郎正、背、侧后；非四视图、非同套全件） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0425 | 大理·周城 | 新郎 | 婚礼/婚服 | 裤/下装 | 2 | 0 | 正1/侧0/背1/多0/斜0/特0/俯0/群0 | branch_attributed | 部分（同场婚礼新娘/新郎正、背、侧后；非四视图、非同套全件） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0426 | 大理·周城 | 器物/无穿戴者 | 展陈/展示 | 长衣/长衫/外套 | 2 | 0 | 正2/侧0/背1/多0/斜0/特0/俯0/群0 | type_name_only | 无同人同套正/侧/背证据 | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布；馆卡型名≠村籍 |
| DR-0552 | 洱源·凤羽 | 老年 | 日常/劳作 | 上衣/袖 | 16 | 0 | 正13/侧1/背0/多0/斜5/特0/俯0/群3 | branch_attributed | 非同人同套（多为不同奶奶/群体/肖像；无单人四视图） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0553 | 洱源·凤羽 | 老年 | 日常/劳作 | 头饰/头巾/帽 | 14 | 0 | 正11/侧1/背0/多0/斜4/特0/俯0/群3 | branch_attributed | 非同人同套（多为不同奶奶/群体/肖像；无单人四视图） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0554 | 洱源·凤羽 | 老年 | 日常/劳作 | 领褂/坎肩/背心 | 14 | 0 | 正11/侧1/背0/多0/斜4/特0/俯0/群3 | branch_attributed | 非同人同套（多为不同奶奶/群体/肖像；无单人四视图） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0555 | 洱源·凤羽 | 老年 | 日常/劳作 | 其他配饰/道具 | 6 | 0 | 正6/侧1/背0/多0/斜3/特0/俯0/群0 | branch_attributed | 非同人同套（多为不同奶奶/群体/肖像；无单人四视图） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0556 | 洱源·凤羽 | 老年 | 日常/劳作 | 仪式组件 | 3 | 0 | 正3/侧1/背0/多0/斜2/特0/俯0/群0 | branch_attributed | 非同人同套（多为不同奶奶/群体/肖像；无单人四视图） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0699 | 鹤庆·甸南 | 新娘/新妇 | 婚礼/婚服 | 头饰/头巾/帽 | 29 | 0 | 正15/侧2/背0/多0/斜4/特5/俯1/群5 | branch_attributed | 未证同人同套正/侧/背全身（多来源代表集；彩龙帖作者自述新娘但仅正/侧/半身） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0700 | 鹤庆·甸南 | 器物/无穿戴者 | 展陈/展示 | 织物/面料/绣片 | 3 | 0 | 正1/侧0/背0/多1/斜1/特0/俯2/群0 | branch_attributed | 多视合成/多角度（需逐件核对是否同物/同套；不得默认同人同套） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0819 | 剑川·金华 | 老年 | 工艺/教学 | 头饰/头巾/帽 | 0 | 4 | 正2/侧0/背0/多0/斜2/特0/俯0/群0 | branch_attributed | 非同人同套四视图（严格单幅/多幅审核；人物13/鞋5，未成完整正/侧/背） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0820 | 剑川·金华 | 老年 | 工艺/教学 | 上衣/袖 | 0 | 4 | 正2/侧0/背0/多0/斜2/特0/俯0/群0 | branch_attributed | 非同人同套四视图（严格单幅/多幅审核；人物13/鞋5，未成完整正/侧/背） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0821 | 剑川·金华 | 老年 | 工艺/教学 | 领褂/坎肩/背心 | 0 | 4 | 正2/侧0/背0/多0/斜2/特0/俯0/群0 | branch_attributed | 非同人同套四视图（严格单幅/多幅审核；人物13/鞋5，未成完整正/侧/背） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0822 | 剑川·金华 | 老年 | 工艺/教学 | 围腰/围裙 | 0 | 3 | 正2/侧0/背0/多0/斜1/特0/俯0/群0 | branch_attributed | 非同人同套四视图（严格单幅/多幅审核；人物13/鞋5，未成完整正/侧/背） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |
| DR-0823 | 剑川·金华 | 老年 | 工艺/教学 | 腰带/飘带 | 0 | 2 | 正1/侧0/背0/多0/斜1/特0/俯0/群0 | branch_attributed | 非同人同套四视图（严格单幅/多幅审核；人物13/鞋5，未成完整正/侧/背） | 多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布 |

### 5.2 部件级形制格（未归支系；仅局部形制研究）

| row_id | 部件 | 件数 | 原照 | 观察 | 像素框 | 型名/批次 |
|---|---|---:|---:|---:|---:|---|
| DR-0001 | 头饰/头巾/帽 | 22 | 78 | 183 | 560 | 22件/78原照/183观察/560像素框；多视/正反21件；馆卡尺寸22件；batch=辅仁部件研究 r3b（12件/26原照/96观察/283框）,辅仁部件研究 r3c（14件/24原照/115观察/330框）,辅仁部件研究 r3d（15件/25原照/132观察/275框）,辅仁部件研究 r3e（20件/26原照/ |
| DR-0002 | 上衣/袖 | 8 | 14 | 69 | 187 | 8件/14原照/69观察/187像素框；多视/正反8件；馆卡尺寸8件；batch=辅仁部件研究 r3c（14件/24原照/115观察/330框）,辅仁部件研究 r3d（15件/25原照/132观察/275框）,辅仁部件研究 r3（10件/31原照/82观察/280框）；型名={'白族型': 1, '沙坪型（馆卡藏品簡述 |
| DR-0003 | 领褂/坎肩/背心 | 4 | 7 | 34 | 92 | 4件/7原照/34观察/92像素框；多视/正反4件；馆卡尺寸4件；batch=辅仁部件研究 r3c（14件/24原照/115观察/330框）,辅仁部件研究 r3（10件/31原照/82观察/280框）；型名={'沙坪型': 1, '白族型': 1, '白族型（馆卡藏品簡述）': 1} |
| DR-0004 | 长衣/长衫/外套 | 4 | 8 | 37 | 107 | 4件/8原照/37观察/107像素框；多视/正反4件；馆卡尺寸4件；batch=辅仁部件研究 r3c（14件/24原照/115观察/330框）,辅仁部件研究 r3（10件/31原照/82观察/280框）；型名={'沙坪型': 1, '沙坪型（馆卡藏品簡述）': 1} |
| DR-0005 | 围腰/围裙 | 37 | 38 | 279 | 351 | 37件/38原照/279观察/351像素框；多视/正反37件；馆卡尺寸37件；batch=辅仁部件研究 r3b（12件/26原照/96观察/283框）,辅仁部件研究 r3c（14件/24原照/115观察/330框）,辅仁部件研究 r3d（15件/25原照/132观察/275框）,辅仁部件研究 r3e（20件/26原照/ |
| DR-0006 | 腰带/飘带 | 5 | 6 | 35 | 54 | 5件/6原照/35观察/54像素框；多视/正反5件；馆卡尺寸5件；batch=辅仁部件研究 r3c（14件/24原照/115观察/330框）,辅仁部件研究 r3e（20件/26原照/135观察/210框）,辅仁部件研究 r3f（24件/40原照/175观察/230框）,辅仁部件研究 r3g（30件/30原照/236观察 |
| DR-0007 | 鞋 | 5 | 8 | 40 | 95 | 5件/8原照/40观察/95像素框；多视/正反5件；馆卡尺寸5件；batch=辅仁部件研究 r3b（12件/26原照/96观察/283框）,辅仁部件研究 r3d（15件/25原照/132观察/275框）,辅仁部件研究 r3e（20件/26原照/135观察/210框）；型名={'沙坪型（馆卡藏品簡述）': 2, '大理型 |
| DR-0008 | 银饰/胸饰 | 6 | 6 | 40 | 54 | 6件/6原照/40观察/54像素框；多视/正反6件；馆卡尺寸6件；batch=辅仁部件研究 r3b（12件/26原照/96观察/283框）,辅仁部件研究 r3d（15件/25原照/132观察/275框）,辅仁部件研究 r3e（20件/26原照/135观察/210框）；型名={'沙坪型': 2} |
| DR-0009 | 织物/面料/绣片 | 8 | 8 | 60 | 66 | 8件/8原照/60观察/66像素框；多视/正反8件；馆卡尺寸8件；batch=辅仁部件研究 r3g（30件/30原照/236观察/246框）；型名={} |
| DR-0010 | 背扇/包/携持物 | 12 | 15 | 91 | 137 | 12件/15原照/91观察/137像素框；多视/正反12件；馆卡尺寸12件；batch=辅仁部件研究 r3b（12件/26原照/96观察/283框）,辅仁部件研究 r3d（15件/25原照/132观察/275框）,辅仁部件研究 r3e（20件/26原照/135观察/210框）,辅仁部件研究 r3f（24件/40原照/1 |
| DR-0011 | 其他配饰/道具 | 17 | 20 | 121 | 187 | 17件/20原照/121观察/187像素框；多视/正反17件；馆卡尺寸17件；batch=辅仁 AF-120/121/122 局部形制研究（3件/6原照/18观察对/36框）,辅仁部件研究 r3b（12件/26原照/96观察/283框）,辅仁部件研究 r3d（15件/25原照/132观察/275框）,辅仁部件研究 r3 |

## 6. 支系就绪度汇总（36档：35支系档+未归支系）

| 支系 | 层级 | 研究图(唯一) | 严格 | 可发布 | 候选 | 格A/B/C | 文献直核/当代/语境 | 最高档 | A档首选格 | 待证要点 |
|---|---|---:|---:|---:|---:|---|---:|---|---|---|
| 鹤庆·甸南 (`heqing-diannan`) | L3 | 105 | 0 | 0 | 114 | 2/69/24 | 5/4/6 | A | 新娘/新妇×婚礼/婚服×头饰/头巾/帽（DR-0699，研究29/严格0） | 同人同套正/侧/背全身缺；陈萍征集套藏号/原刊/尺标未获；杨文焕/杨芝雄全套新娘装原图缺；彩龙帖作者姓名/村籍/授权缺；帽花左右与镜像待核 |
| 大理·周城 (`dali-zhoucheng`) | L3 | 76 | 0 | 0 | 119 | 13/72/21 | 8/2/13 | A | 新娘/新妇×婚礼/婚服×头饰/头巾/帽（DR-0414，研究18/严格0） | 缺同人同套正/侧/背严格全身照与授权；周城型馆卡采集村/征集卡/尺标缺；《杨氏启礼族谱序》原谱未获；喜洲/周城分记 |
| 洱源·凤羽 (`eryuan-fengyu`) | L3 | 62 | 0 | 0 | 0 | 5/43/23 | 6/4/4 | A | 老年×日常/劳作×上衣/袖（DR-0552，研究16/严格0） | 凌峰原刊/凤凰帽原摄影与授权未获；同人同套正/侧/背与逐图实名原注缺；凤凰帽白语全文/口述与高子涵、杨浩来全文缺 |
| 剑川·金华 (`jianchuan-jinhua`) | L3 | 16 | 18 | 0 | 0 | 5/32/7 | 1/1/7 | A | 老年×工艺/教学×头饰/头巾/帽（DR-0819，研究0/严格4） | 严格18张可发布仍0（授权/肖像同意缺）；省博金华新娘服藏品号/高清图/图录缺；日常女装与三河黑包头须分村；非鞋部件背面缺 |
| 宾川 (`binchuan`) | L3 | 120 | 0 | 0 | 0 | 0/121/31 | 3/3/3 | B | — | 萂村白底多视合成/展示图无逐图题注、年龄与场合多未注；《萂村》画册原摄影/ISBN/授权缺；鸡足山沙址与萂村少年男/少女、童帽同件正背缺；丧葬/回门逐图身份缺 |
| 大理州 (`dali-yunnan`) | L1 | 113 | 0 | 0 | 0 | 0/79/17 | 23/2/9 | B | — | 馆藏总目/藏品号与图录未获（省博2020展7支、大理州博28套、民博、北服）；可发布授权与肖像同意0；跨府历史图版不可作现代支系依据 |
| 云龙·关坪 (`yunlong-guanping`) | L3 | 30 | 0 | 0 | 0 | 0/39/12 | 0/4/5 | B | — | 字勤飞9图640px无逐图题注；新娘/老年同人正侧背与逐图身份缺；高建辉m6203原图/展签缺；杨会芬/杨明祥图-人绑定待核 |
| 大理·银桥/湾桥/凤仪（待考） (`dali-yinqiao`) | L3 | 28 | 0 | 0 | 0 | 0/42/4 | 1/1/5 | B | — | 银桥茶厂少男少女逐图姓名年龄性别缺；湾桥/凤仪直接形制与乾隆《赵州志》原文缺；古生村仅活动语境 |
| 大理·上关/双廊 (`dali-shangguan`) | L3 | 27 | 0 | 0 | 0 | 0/43/23 | 1/1/5 | B | — | 上关镇/喜洲上关村歧义未决；王秉秀盛装同人正/侧/背与2021高清原刊缺；鱼尾帽/7米包头实物缺 |
| 鹤庆·甸北 (`heqing-dianbei`) | L3 | 27 | 0 | 0 | 120 | 0/36/15 | 1/2/7 | B | — | 佩戴侧面缺（G1.5 BLOCKED）；“白蝴蝶”与“六银簪”是否同物待田野；比例仅旧登记照同图H且围裙垂长等缺；缺严格/授权 |
| 剑川·沙溪（待考） (`jianchuan-shaxi`) | L3 | 20 | 0 | 0 | 0 | 0/14/18 | 1/2/4 | B | — | 米子坪山花服实物/旧照0；石宝山歌会9图为48小时预览页、非长期刊载；逐图题注/身份/授权缺 |
| 洱源·邓川/右所 (`eryuan-dengchuan`) | L3 | 16 | 0 | 0 | 0 | 0/18/7 | 2/5/6 | B | — | 邓川镇本镇日常服饰单图0；右所城西/阿吉慧异体未证；《洱源县民族宗教志》1960年代邓川少女头饰内页付费未取；鼓钉帽/鱼尾帽实物缺 |
| 云龙县 (`yunlong`) | L2 | 13 | 0 | 0 | 0 | 0/7/6 | 2/1/9 | B | — | 云龙9图为梨花节走秀/展演群像，无逐图题注、村籍与身份；云龙关坪/黑布帕/白石须分档 |
| 云龙·白石/长新（待考） (`yunlong-baishi`) | L3 | 12 | 0 | 0 | 0 | 0/5/2 | 0/1/4 | B | — | 长新完小为老绣片/嫁衣再设计展演服，非日常传统；白石羊皮衣7图缺身份/正侧背；羊皮衣材质与形制待核 |
| 鹤庆县 (`heqing`) | L2 | 11 | 0 | 0 | 0 | 0/13/11 | 6/1/13 | B | — | 县级图多、未分甸南/甸北；松桂/六合白族妇女装原刊未获；白依人火草衣不得混入白族六合妇女装 |
| 大理·挖色 (`dali-wase`) | L3 | 10 | 0 | 0 | 0 | 0/9/11 | 1/1/5 | B | — | 少女/婚后/老年三档同人正侧背缺；高建辉馆陈原件/背面/尺标缺；挖色≠海东，镇域图不可当村服 |
| 兰坪 (`lanping`) | L3 | 9 | 0 | 0 | 0 | 0/12/3 | 2/1/1 | B | — | 拉玛人实物/照片/色彩/年龄婚否仅摘要+石登乡一个田野点；民博4104为勒墨人非拉玛；张岳芳4图仅半身同人；缺第二村 |
| 洱源·西山/乔后 (`eryuan-xishan-qiaohou`) | L3 | 9 | 0 | 0 | 0 | 0/3/3 | 1/1/1 | B | — | 西山/乔后实物与调查原文缺；乔后布鞋7图以制鞋老人为主、缺穿戴正侧背与同人身份 |
| 洱源县 (`eryuan`) | L2 | 9 | 0 | 0 | 0 | 0/4/7 | 5/2/15 | B | — | 县级/乡镇走秀与儿童舞台服多，支系归属待考；松鹤村属茈碧湖镇，梅林走秀不可归凤羽/邓川 |
| 剑川县 (`jianchuan`) | L2 | 8 | 0 | 0 | 0 | 0/4/8 | 4/4/10 | B | — | 县展演/新郎/中年妇女图混县域；三河/金华/沙溪须拆档；旧志原书与全文缺 |
| 大理·海东 (`dali-haidong`) | L3 | 7 | 0 | 0 | 0 | 0/13/7 | 2/3/6 | B | — | 省博“海东老年赶会服”仅展签描述、无藏品号/图；海东镇/洱海东岸片区歧义；缺同人侧背与严格授权 |
| 丽江·九河 (`lijiang-jiuhe`) | L3 | 6 | 0 | 0 | 0 | 0/7/4 | 4/2/2 | B | — | 实物尺寸与“12条布/册首巾/搿角子”关系未核；张娟论文全文缺；九河4图逐图无题注；白语称谓缺母语者复核 |
| 剑川·三河 (`jianchuan-sanhe`) | L3 | 6 | 0 | 0 | 0 | 0/7/4 | 0/2/8 | B | — | 三河兔耳帽/服饰实物与馆藏0；三河—九河逐项对比缺；少年/已婚身份原注缺 |
| 大理市 (`dalishi`) | L2 | 5 | 0 | 0 | 0 | 0/3/4 | 8/0/14 | B | — | 龙下登灯笼队/龙丫头为仪式角色服装，逐人身份与监护人同意缺；不可作日常少年/少女档 |
| 云龙·黑布帕（山地） (`yunlong-heibupa`) | L3 | 3 | 0 | 0 | 0 | 0/1/2 | 0/1/2 | B | — | “二丈四尺/未婚不露顶/婚后露顶/红绳分盘/银双尖簪”公开无原文，建议撤回或降为未证；仅泛述；实物/馆藏0 |
| 洱源·腊坪 (`eryuan-laping`) | L3 | 2 | 0 | 0 | 0 | 0/7/1 | 1/0/2 | B | — | 仅省博展签描述、无藏品号与图；腊坪与西山/乔后关系未证；《白族社会历史调查》西山调查原文未获 |
| 未归支系（群像/馆藏/语境） (`unattributed`) | — | 370 | 0 | 0 | 214 | 0/0/117 | 0/0/0 | C | — | 无支系归属，保留观察但不入正式矩阵；馆藏/群像/语境图不可冒充任何支系；需补采集村/支系原文与人物身份 |
| 巍山 (`weishan`) | L3 | 3 | 0 | 0 | 0 | 0/0/4 | 1/0/0 | C | — | 《巍山彝族回族自治县志》付费未读；仅1图为地域语境（未注民族/支系），无直接服饰实物 |
| 州外与散居 (`appendix`) | L1 | 2 | 0 | 0 | 0 | 0/0/1 | 0/1/0 | C | — | 玉溪因远等州外散居仅当代记录1条；缺实物/图/尺寸；不可与兰坪/九河混档 |
| 弥渡 (`midu`) | L3 | 2 | 0 | 0 | 0 | 0/0/1 | 1/0/2 | C | — | 《弥渡县志》原文未读；无白族服饰实物/图；仅《蛮书》白崖城史地 |
| 保山·阿石寨 (`baoshan-ashizhai`) | L3 | 1 | 0 | 0 | 0 | 0/0/1 | 0/1/1 | C | — | 村别实地服饰图缺（仅2018会议1图与瓦窑三寨语境）；7米白/黑布包头实物缺；“三道海贝”属碧江/勒墨人勿混 |
| 大理·喜洲（待考） (`dali-xizhou`) | L3 | 1 | 0 | 0 | 0 | 0/0/1 | 1/2/23 | C | — | 喜洲本村独立服饰图/馆藏0；芸作银绣坊归周城村；《喜洲镇志》正文/王柯论文全文未获 |
| 漾濞 (`yangbi`) | L3 | 1 | 0 | 0 | 0 | 0/0/1 | 0/1/0 | C | — | 仅白塔箐当代报道1条；无实物/馆藏/图；刺绣与头帕/裹背形制缺 |
| 祥云（禾甸/米甸） (`xiangyun`) | L3 | 1 | 0 | 0 | 0 | 0/0/1 | 1/0/1 | C | — | 《祥云县志》/民族宗教志未读；培训/庙会图未归支系；无直接服饰实物 |
| 鹤庆·六合/中江（待考） (`heqing-liuhe`) | L3 | 1 | 0 | 0 | 0 | 0/0/1 | 1/0/2 | C | — | 六合白族妇女装公开图0（公开影像为彝族支系白依人火草衣）；中江无独立服饰材料；王文铭《大理文化》2005(1)原刊缺；“2丈4尺”仅网络线索 |
| 州内其他县（未录） (`other-counties`) | L2 | 0 | 0 | 0 | 0 | 0/0/0 | 0/0/0 | C | — | 州内其他县未录；需按县补条目与实物 |

## 7. 绘图试点排序（局部形制研究/试点，非发布）

### 1. 甸南新娘头饰（帽盘/帽花/云肩/头饰层）（A）
- **矩阵行**：DR-0699；部件行研究合计 29（同图可跨部件重复） / 严格 0 / 可发布 0；视角：头饰/头巾/帽 正15/侧2/背0/多0/斜4/特5/俯1/群5。
- **理由**：全库分支归属最强的新娘头饰组合：29张研究级图，正面15/严格侧面2/细节5/俯1/群像5；跨轮4/6/8/9与省博展、彩龙婚礼帖、人民网、杨文焕同人图；可支撑帽盘、帽花、云肩、头饰层的局部形制研究。
- **前置/禁推**：仅限可见结构；不得由正面补背面/侧厚；须先补同人同套正/侧/背全身、陈萍征集套藏号/尺标、帽花左右/镜像与授权。
- **依据路径**：atlas-evidence-index/build/atlas-index-continuation/evidence.csv;atlas-evidence-index/docs/atlas-continuation.md;atlas-collection/docs/atlas-collection-round4/evidence.csv;atlas-collection/docs/atlas-collection-round4/README.md;atlas-collection/docs/atlas-collection-round8/evidence.csv;atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/evidence.csv;atlas-collection/docs/atlas-collection-round9/README.md

### 2. 周城实婚同场新娘（冠/胸镜/红衣/裤口/绣鞋）（A）
- **矩阵行**：DR-0414、DR-0415、DR-0417、DR-0419、DR-0428；部件行研究合计 52（同图可跨部件重复） / 严格 0 / 可发布 0；视角：头饰/头巾/帽 正11/侧1/背3/多0/斜4/特7/俯0/群0；银饰/胸饰 正6/侧1/背2/多0/斜5/特5/俯0/群0；长衣/长衫/外套 正7/侧0/背1/多0/斜1/特1/俯0/群0；裤/下装 正4/侧0/背1/多0/斜1/特0/俯0/群0；鞋 正5/侧0/背0/多0/斜1/特0/俯0/群0。
- **理由**：周城婚礼专题提供同场同对新娘正/背/侧后连续画面，且叠加2020省博展、2017戴冠访谈、2024开屏等；冠、胸镜、红衣后片、裤口、鞋的局部形制可作试点。
- **前置/禁推**：仍缺严格侧面全身、同套四视图、原摄影/采访授权与肖像同意；同组不同阶段（戴冠/结亲/入洞房）不可合成一帧，胸前镜上端被花饰遮挡不得补画。
- **依据路径**：atlas-evidence-index/build/atlas-index-continuation/evidence.csv;atlas-evidence-index/docs/atlas-continuation.md;atlas-collection/docs/atlas-collection-round4/evidence.csv;atlas-collection/docs/atlas-collection-round4/README.md;atlas-collection-r7/docs/atlas-collection-round7/evidence.csv;atlas-collection-r7/docs/atlas-collection-round7/README.md;atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv;atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md；atlas-evidence-index/build/atlas-index-continuation/evidence.csv;atlas-evidence-index/docs/atlas-continuation.md;atlas-collection-r7/docs/atlas-collection-round7/evidence.csv;atlas-collection-r7/docs/atlas-collection-round7/README.md;atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv;atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json；atlas-collection/docs/atlas-collection-round4/evidence.csv;atlas-collection/docs/atlas-collection-round4/README.md;atlas-collection-r7/docs/atlas-collection-round7/evidence.csv;atlas-collection-r7/docs/atlas-collection-round7/README.md;atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv;atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json；atlas-collection-r7/docs/atlas-collection-round7/evidence.csv;atlas-collection-r7/docs/atlas-collection-round7/README.md;atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv;atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv;atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv

### 3. 周城型馆藏平铺正反（AF-120上衣/AF-121背心/AF-122长衫）（A）
- **矩阵行**：DR-0420、DR-0423、DR-0426；部件行研究合计 10（同图可跨部件重复） / 严格 0 / 可发布 0；视角：上衣/袖 正5/侧0/背2/多0/斜0/特0/俯0/群0；领褂/坎肩/背心 正3/侧0/背1/多0/斜0/特0/俯0/群0；长衣/长衫/外套 正2/侧0/背1/多0/斜0/特0/俯0/群0。
- **理由**：3件各正反平铺原照+36像素框+18观察对；馆卡尺寸87×107/71.5×61/111.5×122.8cm；同图W/H比1.17/1.14、0.86/0.86、1.14/1.15（±0.01–0.02）。可作平铺器物局部形制研究与正反轮廓对照。
- **前置/禁推**：馆卡型名“周城型”≠村籍；非真人/无H；开襟内面、盘扣全数、AF-120尺标校准、AF-122浅色区层属均未证；不得拼成一套或补背面暗部结构。
- **依据路径**：atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv;atlas-form-pilot/docs/atlas-diannan-zhoucheng/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-collection-r7/02-form/proportions/_sources/object-dimensions-2026-12-05.yaml;atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv;atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv

### 4. 周城实婚新郎（西服/包头/裤/鞋）（A）
- **矩阵行**：DR-0424、DR-0422、DR-0425；部件行研究合计 7（同图可跨部件重复） / 严格 0 / 可发布 0；视角：头饰/头巾/帽 正1/侧0/背1/多0/斜0/特0/俯0/群0；长衣/长衫/外套 正1/侧0/背1/多0/斜0/特0/俯0/群0；裤/下装 正1/侧0/背1/多0/斜0/特0/俯0/群0。
- **理由**：同组实婚画面提供新郎正面、背面、侧斜；可核对西服正背、背心/衬衣/领带、包头外缘与裤鞋外观；可与新娘同场对照。
- **前置/禁推**：仅同组目检绑定、无姓名/年龄/村籍原注；西服非传统服饰主体，包头式样待原注；不得从新郎画面推新娘结构。
- **依据路径**：atlas-collection-r7/docs/atlas-collection-round7/evidence.csv;atlas-collection-r7/docs/atlas-collection-round7/README.md;atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv;atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-collection-r7/02-form/proportions/_sources/object-dimensions-2026-12-05.yaml;atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv；atlas-evidence-index/build/atlas-index-continuation/evidence.csv;atlas-evidence-index/docs/atlas-continuation.md;atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv;atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-collection-r7/02-form/proportions/_sources/object-dimensions-2026-12-05.yaml;atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv；atlas-collection-r7/docs/atlas-collection-round7/evidence.csv;atlas-collection-r7/docs/atlas-collection-round7/README.md;atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv;atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv;atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv

### 5. 凤羽老年日常（头帕/上衣/领褂，蓝色“凤羽蓝”）（A）
- **矩阵行**：DR-0553、DR-0552、DR-0554；部件行研究合计 44（同图可跨部件重复） / 严格 0 / 可发布 0；视角：头饰/头巾/帽 正11/侧1/背0/多0/斜4/特0/俯0/群3；上衣/袖 正13/侧1/背0/多0/斜5/特0/俯0/群3；领褂/坎肩/背心 正11/侧1/背0/多0/斜4/特0/俯0/群3。
- **理由**：62张凤羽研究图中老年组最厚：头/上衣/领褂各14–16图，正面11–13/斜侧4–5/群像3，另有2025–2026肖像展与合唱团实名线索（78/81/82/88/90岁等）。
- **前置/禁推**：不同人物/群像，无同人同套侧背；不得跨人拼H或比例；侧面仅1张且非严格侧面；需补实名-图绑定、摄影师与肖像同意、同人侧背。
- **依据路径**：atlas-collection/docs/atlas-collection-round8/evidence.csv;atlas-collection/docs/atlas-collection-round8/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv;atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv

### 6. 剑川金华严格18张（赵怀珠等人物、工艺场景）（A）
- **矩阵行**：DR-0819、DR-0820、DR-0821、DR-0822、DR-0823；部件行研究合计 0（同图可跨部件重复） / 严格 17 / 可发布 0；视角：头饰/头巾/帽 正2/侧0/背0/多0/斜2/特0/俯0/群0；上衣/袖 正2/侧0/背0/多0/斜2/特0/俯0/群0；领褂/坎肩/背心 正2/侧0/背0/多0/斜2/特0/俯0/群0；围腰/围裙 正2/侧0/背0/多0/斜1/特0/俯0/群0；腰带/飘带 正1/侧0/背0/多0/斜1/特0/俯0/群0。
- **理由**：全库唯一有严格审核记录的支系：严格18张（人物13/鞋5）已过固定审计；可依既有严格清单做受限局部形制复核与试点。
- **前置/禁推**：严格18张仍无可发布授权/肖像同意，可发布=0；角度仅正/斜侧，无严格侧面/背面；非鞋部件与鞋正面/背面缺；严格≠可发布/四视图。
- **依据路径**：atlas-evidence-index/build/atlas-index-continuation/evidence.csv;atlas-evidence-index/docs/atlas-continuation.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv;atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv

### 7. 甸南织物/绣片局部（3图，含多视/俯拍）（A）
- **矩阵行**：DR-0700；部件行研究合计 3（同图可跨部件重复） / 严格 0 / 可发布 0；视角：织物/面料/绣片 正1/侧0/背0/多1/斜1/特0/俯2/群0。
- **理由**：可作纹样/绣片局部形制定位研究；量小，宜作为辅助而非主线。
- **前置/禁推**：器物局部、无穿戴者/村籍；只可研究可见纹样与边缘；缺尺标与出处，不推整件尺寸。
- **依据路径**：atlas-evidence-index/build/atlas-index-continuation/evidence.csv;atlas-evidence-index/docs/atlas-continuation.md;atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv;atlas-form-pilot/docs/atlas-diannan-zhoucheng/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv;atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv

### 8. 甸南新娘上衣/领褂/围腰/整套（“可试画但缺侧背”最高优先）（B）
- **矩阵行**：DR-0701、DR-0702、DR-0712、DR-0703；部件行研究合计 42（同图可跨部件重复） / 严格 0 / 可发布 0；视角：上衣/袖 正9/侧0/背0/多0/斜4/特0/俯0/群3；领褂/坎肩/背心 正10/侧0/背0/多0/斜4/特0/俯0/群0；围腰/围裙 正4/侧0/背0/多0/斜2/特0/俯0/群2；整套/未分件 正4/侧0/背0/多0/斜1/特0/俯0/群2。
- **理由**：研究图14/12/8/9张，正面与斜侧可见层叠、云肩、围腰与帽花关系；但缺严格侧面/背面，故为B。
- **前置/禁推**：只可试画正面可见局部；不得补侧背、扣合、系结与固定点；需先补同人同套侧背、高建辉/省博原图与采集村。
- **依据路径**：atlas-collection/docs/atlas-collection-round4/evidence.csv;atlas-collection/docs/atlas-collection-round4/README.md;atlas-collection/docs/atlas-collection-round8/evidence.csv;atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/evidence.csv;atlas-collection/docs/atlas-collection-round9/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json；atlas-collection/docs/atlas-collection-round4/evidence.csv;atlas-collection/docs/atlas-collection-round4/README.md;atlas-collection/docs/atlas-collection-round8/evidence.csv;atlas-collection/docs/atlas-collection-round8/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-collection-r7/02-form/proportions/_sources/object-dimensions-2026-12-05.yaml;atlas-collection-r7/02-form/proportions/heqing-diannan/object-ratios.yaml；atlas-evidence-index/build/atlas-index-continuation/evidence.csv;atlas-evidence-index/docs/atlas-continuation.md;atlas-collection/docs/atlas-collection-round4/evidence.csv;atlas-collection/docs/atlas-collection-round4/README.md;atlas-collection/docs/atlas-collection-round8/evidence.csv;atlas-collection/docs/atlas-collection-round8/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json

### 9. 宾川萂村白底多视合成/展示（头饰/上衣/领褂/裤/鞋）（B）
- **矩阵行**：DR-0013、DR-0015、DR-0016、DR-0017、DR-0021；部件行研究合计 47（同图可跨部件重复） / 严格 0 / 可发布 0；视角：头饰/头巾/帽 正7/侧0/背3/多3/斜3/特1/俯0/群0；上衣/袖 正7/侧0/背3/多3/斜0/特1/俯0/群0；领褂/坎肩/背心 正4/侧0/背3/多3/斜2/特1/俯0/群0；裤/下装 正4/侧0/背3/多3/斜1/特0/俯0/群0；鞋 正3/侧0/背3/多3/斜0/特0/俯0/群0。
- **理由**：萂村9轮净新35图+4/5轮画册/补采，白底正/背/3-4侧多视合成与部件平铺；头饰R13、上衣/领褂R10；形制信息量大。
- **前置/禁推**：年龄/场合多为未注，且多视合成为不同配色同版式、非同人同套；逐图无题注；只可试画版式/部件轮廓（B），不得代入人物身份或年龄。
- **依据路径**：atlas-evidence-index/build/atlas-index-continuation/evidence.csv;atlas-evidence-index/docs/atlas-continuation.md;atlas-collection/docs/atlas-collection-round3/evidence.csv;atlas-collection/docs/atlas-collection-round3/README.md;atlas-collection/docs/atlas-collection-round9/evidence.csv;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-binchuan-wase/evidence-delta.csv;atlas-collection/docs/atlas-binchuan-wase/README.md；atlas-collection/docs/atlas-collection-round3/evidence.csv;atlas-collection/docs/atlas-collection-round3/README.md;atlas-collection/docs/atlas-collection-round9/evidence.csv;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-binchuan-wase/evidence-delta.csv;atlas-collection/docs/atlas-binchuan-wase/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json；atlas-evidence-index/build/atlas-index-continuation/evidence.csv;atlas-evidence-index/docs/atlas-continuation.md;atlas-collection/docs/atlas-collection-round3/evidence.csv;atlas-collection/docs/atlas-collection-round3/README.md;atlas-collection/docs/atlas-collection-round9/evidence.csv;atlas-collection/docs/atlas-collection-round9/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json；atlas-collection/docs/atlas-collection-round9/evidence.csv;atlas-collection/docs/atlas-collection-round9/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv;atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv

### 10. 鹤庆甸北青年头饰（旧登记照正/背/斜侧）（B）
- **矩阵行**：DR-0648；部件行研究合计 8（同图可跨部件重复） / 严格 0 / 可发布 0；视角：头饰/头巾/帽 正4/侧0/背2/多0/斜2/特0/俯0/群0。
- **理由**：甸北为既有样板支系：头饰8图（正面4/背面2/斜侧2），同图头宽比已有一份实测（1.50H等，基于旧登记照）；可核对正面蓝弧与背面扇面关系。
- **前置/禁推**：佩戴严格侧面缺→G1.5 BLOCKED；合同drawable=false；仅可作局部核对，不得出四视图/卡面；需补侧面、场合、围裙垂长与授权。
- **依据路径**：atlas-evidence-index/build/atlas-index-continuation/evidence.csv;atlas-evidence-index/docs/atlas-continuation.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-collection-r7/02-form/proportions/_sources/object-dimensions-2026-12-05.yaml;atlas-collection-r7/02-form/proportions/P-heqing-dianbei-girl.yaml;atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv;atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv

### 11. 甸南老年/绣娘（正/侧/背多角度但工艺场景）（B）
- **矩阵行**：DR-0705、DR-0706；部件行研究合计 16（同图可跨部件重复） / 严格 0 / 可发布 0；视角：头饰/头巾/帽 正5/侧1/背1/多0/斜0/特1/俯0/群1；围腰/围裙 正5/侧1/背1/多0/斜0/特1/俯0/群1。
- **理由**：老年组8图含正面5/侧1/背1/细节1；杨文焕/赵焕珍等同人线索较多，适合先做局部形制与工艺层序研究。
- **前置/禁推**：工艺/教学语境，不直接等于日常/礼仪穿着；缺同人同套全身、原图与授权；不得据馆卡用途词给人物定年龄。
- **依据路径**：atlas-collection/docs/atlas-collection-round6/evidence.csv;atlas-collection/docs/atlas-collection-round6/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-collection-r7/02-form/proportions/_sources/object-dimensions-2026-12-05.yaml;atlas-collection-r7/02-form/proportions/heqing-diannan/object-ratios.yaml;atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv;atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv

### 12. 大理海东“老年赶会服”展签/展陈（器物）（B）
- **矩阵行**：DR-0165、DR-0166、DR-0167；部件行研究合计 6（同图可跨部件重复） / 严格 0 / 可发布 0；视角：头饰/头巾/帽 正2/侧0/背0/多0/斜0/特0/俯0/群0；领褂/坎肩/背心 正2/侧0/背0/多0/斜0/特0/俯0/群0；围腰/围裙 正2/侧0/背0/多0/斜0/特0/俯0/群0。
- **理由**：省博2020展完整文字描述（蓝围巾/黑纱帕/深色右衽长衣/黑滚边/领褂/三须银链/黑素面围腰/直筒裤/绣花鞋）加少量展陈图；可作部件清单核对。
- **前置/禁推**：器物/展陈，无真人身份、无藏品号/图录、无严格侧背；仅B，不得将展签用途词当真人年龄。
- **依据路径**：atlas-collection-r7/docs/atlas-collection-round7/evidence.csv;atlas-collection-r7/docs/atlas-collection-round7/README.md;atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json;atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv;atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv

## 8. 下一批高价值补证排序

| 序 | 补证目标 | 为什么（依据） | 预计解锁门禁 | 依据路径 |
|---:|---|---|---|---|
| 1 | 周城新娘/新郎同人同套严格正/侧/背全身 + 原摄影/采访授权 + 周城型AF-120–122征集卡/尺标 | 周城实婚研究格已证明同场正/背/侧后可读，但缺严格侧面全身与四视图；AF三件为正反平铺但无尺标校准/开襟内面/采集村。 | S1/S4/S5/P1/P2：可从A局部试点升严格；冲首张可发布候选。 | atlas-form-pilot/docs/atlas-zhoucheng-wedding/；atlas-form-pilot/docs/atlas-garment-study/；atlas-collection-r7/02-form/proportions/；atlas-collection/docs/atlas-collection-round4,5,6,9/evidence.csv |
| 2 | 甸南新娘全套同人正/侧/背全身 + 陈萍征集套藏号/原刊/尺标 + 帽花左右/镜像 + 杨文焕/杨芝雄全套新娘装原图 | 甸南新娘头饰已是A（R29，正15/侧2），但上衣/领褂/围腰/整套均B（缺严格侧背）；陈萍与县政府尺寸存在14 vs16、3 vs3.5冲突；帽花左右与镜像未定。 | S4/S5/P1/P2：把甸南从“头饰A”扩到整套试点。 | atlas-collection/docs/atlas-collection-round4,6,8,9/evidence.csv；atlas-evidence-index/docs/atlas-supplements/components.tsv；atlas-collection-r7/02-form/proportions/heqing-diannan/object-ratios.yaml；atlas-form-pilot/docs/atlas-form-pilot/README.md |
| 3 | 凤羽老年同人同套侧/背与实名原注 + 凌峰凤凰帽原刊/原摄影 + 赵小会/杨若前等肖像同意 | 凤羽62张研究图中老年日常头/上衣/领褂A，但全是不同人物/群像/肖像；侧面仅1张；同人同套缺；凤凰帽原刊多次超时未获。 | S4/S5/P1/P2：把凤羽从“多图群像”转为可核个案；提取凤凰帽形制。 | atlas-collection/docs/atlas-collection-round5,8,9/evidence.csv；atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv（BHP0-055–063） |
| 4 | 宾川萂村：画册原摄影/ISBN/授权 + 白底多视合成逐图题注/服装套别/年龄身份 + 童帽同件正背帽口内 + 丧葬/回门逐图身份 | 宾川120研究图、152格中121B/31C、0A；萂村白底多视合成含正/背/侧但年龄/场合未注，且为不同配色同版式；画册5图仅翻拍。 | S2/S4/S5/P1/P2/P4：把“有图无身份”的最大池转为可用；童帽可先做同件多视。 | atlas-collection/docs/atlas-collection-round4,5,9/evidence.csv；atlas-collection/docs/atlas-binchuan-wase/evidence-delta.csv；atlas-collection/docs/atlas-collection-round5/publication-info.csv |
| 5 | 云龙关坪/甸南高建辉：m6203原图与展签 + 字勤飞9图逐图题注/同人侧背 + 关坪新娘/老年身份 | 云龙关坪30研究图39B/12C、0A，字勤飞9图640px无逐图题注；高建辉m6203五幅为不同取景、展签不可辨、260×185预览。 | S2/S4/S5：补人物-图绑定与同人侧背；区分甸南/关坪/宾川三河。 | atlas-evidence-index/docs/atlas-supplements/components.tsv；atlas-collection/docs/atlas-collection-round4/evidence.csv；atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv |
| 6 | 剑川金华：严格18张授权/肖像同意 + 非鞋部件/人物背面 + 省博金华新娘服藏品号/高清图 + 日常女装 | 金华是全库唯一严格18支系，但可发布仍0；严格图仅正/斜侧，鞋5张、人物13张，缺背面与非鞋部件；省博展仅标题/描述无藏品号。 | P1/P2/P3/P5：全库最接近打破“可发布0”的支系；先补权利与肖像。 | atlas-evidence-index/docs/atlas-rounds-r3r4/gate-checklist.csv；atlas-evidence-index/build/atlas-index-continuation/evidence.csv；atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P0-3） |
| 7 | 大理海东/上关/双廊：省博2020展藏品号与图录 + 王秉秀盛装同人侧背 + 上关镇/上关村原展签 + 鱼尾帽/7米包头实物 | 海东7图仅2格B、上关/双廊27图43B/23C；上关镇/喜洲上关村并存；王秉秀7帧均为绘画日常装；省博展签无藏品号。 | S2/S5/P4：解决上关归属歧义，补海东老年赶会服实物与王秉秀盛装。 | atlas-collection/docs/atlas-collection-round6,7,8,9/evidence.csv；atlas-collection/docs/atlas-collection-round7/evidence.csv；atlas-collection-r7/docs/atlas-geography-check/village-branch.tsv；atlas-collection-r7/docs/atlas-attribution-fix/corrections.tsv |
| 8 | 洱源邓川/右所：邓川镇本镇日常单图 + 《洱源县民族宗教志》1960s邓川少女头饰内页 + 阿吉慧异体核实 + 鼓钉帽/鱼尾帽实物 | 邓川镇本镇单图0，仅右所镇4图；史志库付费目录可见；阿吉慧/阿杰慧/阿吉会是否同一人未证；鼓钉帽/鱼尾帽仅文字。 | S2/S5：补齐洱源坝区空白支系；解决人物异体与镇/村归属。 | atlas-collection/docs/atlas-collection-round6/evidence.csv；atlas-collection-r7/docs/atlas-geography-check/README.md（GEO-14/15）；atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P1-5） |
| 9 | 云龙黑布帕：撤回/核证“二丈四尺/未婚不露顶/婚后露顶/红绳分盘/银双尖簪” + 云龙县志/宝丰/旧州/盐井志 + 云龙文化馆实物 | 黑布帕仅3研究图，旧引E-L010原页404且摘记实为关坪；公开无原文；旧卡字段应降未证或撤回。 | S2：先防止未证数字进入形制参数；再补实物与原文。 | atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P0-2）；atlas-evidence-index/docs/atlas-branch-history-p0/gaps-update.md；atlas-collection-r7/02-form/components/head/head-yunlong-heibupa.yaml |
| 10 | 兰坪拉玛人：第二村/年龄段实物与照片 + 和春武《白族拉玛人服饰图鉴》公开页 + 拉玛人馆藏（区分民博4104勒墨人）+ 张岳芳同人背面全身 | 兰坪9研究图12B/3C、0A；赵佳敏全文仅石登乡一个田野点；张岳芳4图仅半身同人；4104馆卡标勒墨人非拉玛人。 | S2/S4/S5/P4：全州最薄支系之一；补第二点即可形成比较。 | atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P0-1）；atlas-collection/docs/atlas-collection-round7,8/evidence.csv；atlas-collection-r7/docs/atlas-attribution-fix/README.md（T2） |
| 11 | 剑川三河/九河/沙溪：三河兔耳帽/山花服实物或老照片 + 九河实物尺寸与“12条布/册首巾/搿角子”关系 + 石宝山歌会长期公开页 | 三河6图、沙溪20图（9图来自48h预览页）、九河6图均0A；三河与九河相似性缺实证；张娟论文全文未获。 | S2/S5：区分三河/九河/金华/沙溪，补实物与长期出处。 | atlas-collection/docs/atlas-collection-round9/evidence.csv；atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P1-7/8/10）；atlas-evidence-index/docs/atlas-branch-history/next-batch-search.csv |
| 12 | 保山阿石寨/鹤庆六合中江：阿石寨日常与7米白/黑布包头实物 + 六合白族妇女装原刊（与白依人火草衣分开）+ 中江独立材料 | 阿石寨仅1研究图1C（2018会议1图+瓦窑三寨语境）；六合/中江1图1C；公开服饰影像为彝族白依人火草衣；“三道海贝”误属。 | S2：补两个空白支系；防止白依人火草衣误入白族。 | atlas-collection-r7/docs/atlas-geography-check/village-branch.tsv（GEO-08/09/49）；atlas-collection-r7/docs/atlas-attribution-fix/README.md（T4/T5）；atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P1-10） |
| 13 | 喜洲本村/彩龙甸南婚礼：喜洲村本村单图/馆藏 + 彩龙作者姓名/村籍/摄影者/授权/逐图题注/回门新妇实穿 | 喜洲本村1研究图1C，芸作归周城村；彩龙18图文本补录但无授权、姓名、村籍、背面；回门/新妇仅文本与图序。 | S2/P1/P2：解决喜洲/周城/芸作分层与甸南婚礼身份/授权。 | atlas-collection-r7/docs/atlas-geography-check/village-branch.tsv（GEO-16）；atlas-collection-r7/docs/atlas-attribution-fix/README.md（T5/T6）；atlas-collection/docs/atlas-collection-round5/caption-updates.csv |
| 14 | 辅仁/省博/民博/北服馆藏总目：征集卡（采集村/征集人/日期/年代/尺寸测点）+ 无watermark原图/带尺标正背 + 再分发许可 | 128件局部形制研究全部branch_claim空、型名≠村籍、馆卡尺寸测点/状态未证；省博2020展7支无藏品号；大理州博28套未逐套；北服404/维护。 | S2/S3/S7/P1/P4：解锁全部形制研究的支系归属与绘图参数。 | atlas-form-pilot/docs/atlas-furen-form-r3g/README.md；atlas-form-pilot/docs/atlas-garment-study/README.md；atlas-collection-r7/docs/atlas-collection-round7/README.md；atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P1-11） |
| 15 | 缺失身份/场合类别：婚礼双方实名+回门实穿+丧葬逐图身份+具名少年男/少女同人正侧背与监护人同意；并补康熙《鹤庆府志》、白语“鼎吉顶”记音、《张胜温画卷》高清/研究图录、Gao et al. 色值表等历史文献 | 全库同人同套正/侧/背全身=0；丧葬仅宾川萂村组图无逐图身份；回门仅文本；具名未成年人无图/同意；历史文献仍有原书/全文/记音缺口。 | S4/S5/P2；历史研究仅作语境与色彩/材质上限，不可直接生图。 | atlas-evidence-index/docs/atlas-rounds-r3r4/gate-checklist.csv；atlas-evidence-index/docs/atlas-branch-history-p0/gaps-update.md；atlas-evidence-index/docs/atlas-branch-history/gaps-and-next-search.md；atlas-texts-r8/docs/atlas-texts-r8/README.md |

## 9. 待决项与未决归属

- **上关**：省博2020“上关鱼尾帽金花服”只写“上关”，上关镇（原江尾镇）与喜洲镇上关村并存，原展签/图录/藏品卡待补。
- **云南民族博物馆4104**：馆卡“白族支系勒墨人”+“云南兰坪”与拉玛/那马分布冲突；改标部分确认，待征集卡/分类依据/馆藏号/采集村。
- **六合/中江**：六合彝族乡公开影像为彝族支系白依人火草衣；中江今属龙开口镇中江村委会；白族六合妇女装仅王文铭2005检索摘要/转帖。
- **喜洲/周城/芸作**：芸作银绣坊在周城村（9位绣娘均周城村民）；喜洲本村无独立服饰单图/馆藏；“喜洲小院”镇级表述不放大。
- **邓川/右所**：邓川镇本镇日常单图0；右所镇团结村城西自然村4图；阿吉慧/阿杰慧/阿吉会异体未证；《洱源县民族宗教志》1960s头饰内页付费未取。
- **黑布帕**：“二丈四尺/露顶/银双尖簪”公开无原文，旧引E-L010原页404且摘记实为关坪；建议撤回或降未证，不入绘图参数。
- **荛村**：公开检索无“荛村”；旧账均作“萂村”；只列疑误不写成已证村名。
- **甸南**：非乡镇；官方《甸南刺绣》落在金墩乡（片区）；彩龙社区为平台非村；杨文焕=金墩乡化龙村、杨芝雄=银河村赵家登。
- **沙坪型/周城型/白族型/大理型**：均为馆卡型名，村籍/采集地未证；不得据型名归村或拼套。
- **史志原书/全文**：康熙《鹤庆府志》、康熙/乾隆《剑川州志》、《洱源县民族宗教志》、《剑川县民族宗教志》、《巍山/祥云/弥渡县志》、《白族社会历史调查》西山段、张娟/高子涵/杨浩来/王文铭/陈万桃/李胤霖/Gao et al.等全文或图版未获。
- **在制/未交付目录**：本次检查时 atlas-collection 另有未交付的 `docs/atlas-collection-round10/`、atlas-form-pilot 另有未交付的 `docs/atlas-furen-form-r3h/`（均不在本次指定读取范围），未纳入本表；`atlas-overseas-r8` 仅有 `evidence/cache/atlas-overseas-r8/` 采集缓存（Commons/HPC/Wellcome 原件与清单），尚未交付 docs/ 安全文本与台账，未纳入本表计数，待其交付后可按同一脚本并入。
- **未决的授权/肖像**：全部研究图片均 internal-only；摄影再分发许可、肖像同意（未成年人需监护人）均未核，可发布=0。

## 10. 纳入的只读来源与依据路径

- 台账：`atlas-evidence-index/build/atlas-index-continuation/evidence.csv`（基线）；`atlas-collection/docs/atlas-collection-round{3,4,5,6,8,9}/evidence.csv`；`atlas-collection-r7/docs/atlas-collection-round7/evidence.csv`；`atlas-archive-r8/docs/atlas-collection-archive/evidence.csv`；`atlas-texts-r8/docs/atlas-texts-r8/plates.csv`；`atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv`；`atlas-collection/docs/atlas-binchuan-wase/evidence-delta.csv`；`atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv`。
- 形制/像素框：`atlas-form-pilot/docs/atlas-furen-form-r3..r3g/observations.json`、`atlas-garment-study/observations.json`；`atlas-evidence-index/docs/atlas-supplements/components.tsv`；`atlas-collection-r7/02-form/proportions/`、`02-form/drawing/contracts/`、`02-form/components/`。
- 文献/史料：`atlas-evidence-index/docs/atlas-branch-history/`、`atlas-branch-history-p0/`、`atlas-rounds-r3r4/`、`atlas-texts-r8/`；逐条见 `sources-index.csv`。
- 地理/归属：`atlas-collection-r7/docs/atlas-geography-check/`、`atlas-attribution-fix/`。
- 逐条来源与限制见 `sources-index.csv`（224 行）。

## 11. 边界与复跑

- 本目录仅安全文本，不含图片字节；所有图片原件/缓存仍在各工作区 Git 忽略目录，未推送、未上传。
- 旧账均只读，未修改 round3–9、geography-check、attribution-fix、form-pilot、evidence-index、texts/archive 等目录。
- 断网双视口验收见 `offline-qa.json`（1280/390；无外链/无图片/无外部资源/无横向溢出/搜索与筛选交互）。

