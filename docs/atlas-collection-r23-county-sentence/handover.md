# R23-W2 交接

## 一、本轮做了什么

- 只对 3 个停在「只有名」的头帕格做县级／类型级结构句的可下沉性核验：`jinhua-headwrap`（剑川·金华）、`binchuan-headwrap`（宾川含萂村）、`dali-shangguan-headwrap`（大理·上关／双廊）。
- 公开无登录来源检索 42 步（3 格各 14 步），实际打开 19 个来源；把 19 条候选句逐字回查后写入 `candidate-sentences.csv`，把逐格锚点判定的结论写入 `anchors.csv`。
- 未改规则、未改底册、未改 4 格口径、未新增支系／格号、未抬格；`strict`／`publishable` 恒 0。

## 二、三格结论

| 格 | 判定 | 关键句／理由 |
|---|---|---|
| 剑川·金华 `jinhua-headwrap` | **不可下沉** | 县级／坝区句「束发于顶，裹4尺黑头帕成头囊状」「头帕则以黑头帕包成‘头囊’状」均无金华镇／村名；唯一金华限定的省博展签只有「头戴黑色包头」，无缠法且已入库 EW48。 |
| 宾川（含萂村）`binchuan-headwrap` | **无候选句** | 女装头帕结构句 0；萂村材料只有凤凰帽／凉帽（帽）、男装八角包头、绣花勒子（额带）、白孝帕（丧仪）、刺绣类名清单。 |
| 大理·上关／双廊 `dali-shangguan-headwrap` | **可下沉（1 格，C 级）** | 「双廊女人的衣服以蓝色为主调，系一条围腰，包一块深蓝的扎染头巾，简洁朴实。」原文自限「双廊女人」＝锚点类型 1，含 包＋一块＋深蓝＋扎染＋头巾；单源 C 级、无层数，抬格由协调方判。 |

## 三、留给协调方／主人的决定

1. **上关／双廊已由协调方裁决抬格**：`R23-SG-01` 是唯一带双廊原文自限锚点的缠法结构句，C 级个人博客（旅行随笔）、单源、无层数；裁决见 `verdict.md`——**只有名 → 半可定（1 格）**，已落底册 v4.3（仅 HW-1 单轴）。如需升「可定」，缺的是层数／缠后高／缠后径或第二独立源。
2. **金华边界（需主人拍板）**：`R23-JH-03`（大理州政府《白族服饰》三河少女服句，A 级）限定在三河村；三河村行政上属金华镇，但库内单列 `jianchuan-sanhe` 支系。若认可「金华镇辖村句可落金华格」，此句可作锚点，**会动 1 格（`jinhua-headwrap`）**。本轮不自行放宽，已在 `anchors.csv` 的 `note` 写明。
3. **被微信验证码拦住的两条线索**（如主人能人工打开，可能改变金华判定）：
   - 《早安剑川！》载段炳昌《民间生活与习俗》：有「朴实型。一般束发成辫，在头顶绕成椎状发髻，再缠黑布头帕。黑头帕过去长约3尺，现在则长约8尺。」与「清坪、庆华、白山母一带……头上以蓝色方巾包头，单层，用彩色毛线缠绕」；清坪、庆华为金华镇辖村（据库内 R20 L21-08 金华镇政府行政村名录；本轮直连 403）。
   - 《纸老虎74》：「双廊镇白族女性服饰的基本组成……发式为辫子盘头顶，缠以鲜红头绳，然后用绣花或彩色头巾包裹，侧垂雪白的缨穗。」（可作双廊主句的另一来源，但同属转引，不增独立源）。
4. **宾川后续**：本轮女装头帕结构句为 0、裁决定「无候选句，维持只有名」；若继续追，只能查《宾川县民族志》／《萂村——非物质文化文献档案》原书或省博「勒子」藏品著录（注意勒子不覆顶，仍不是帕）。

## 四、交付与仓库状态

- 产出目录：`docs/atlas-collection-r23-county-sentence/`，含 `README.md`、`candidate-sentences.csv`、`anchors.csv`、`search-log.csv`、`sources.csv`、`verification.md`、`verdict.md`、`handover.md`。
- 提交分支：`longmaoxs/atlas-evidence-index`；只提交本产出目录，已 `git push origin longmaoxs/atlas-evidence-index`，本地 HEAD 与远端一致（推送后核对，见下）。
- 无 429／额度中断；全部步骤完成。

## 五、R23-W2 裁决落地报告（2027-01-01）

**四分支 commit 哈希**

| 分支 | 落地内容 | commit |
|---|---|---|
| `longmaoxs/jinhua-lane-academic` | `02-form/sources/S037.yaml`；头帕册 `EW85`／V02／by-branch／readiness／docs／report；总表 `master-parts/metrics/gaps`（24 条断言） | `ffb82ab4f3711a654b2160ba19f68f64c9ac8175` |
| `longmaoxs/atlas-form-pilot` | 登记册 `branch-part-matrix.csv` `dali-shangguan` 头帕格 半可定；`build_tables.py` 35 条断言；docs／report／双视口 | `4cf652ccb2b42c2d92f74457de1186a65dd3eb02` |
| `longmaoxs/atlas-index-r2` | `decisions.md` 增「R23 裁决（2027-01-01）」；`next-actions-v2` 增 R22/R23 进展列（39 行不变）；`build_next_actions.py` 可重跑；报告双视口复核 | `66e670a36caf362047e57713b24bc06182e63ee4` |
| `longmaoxs/atlas-evidence-index` | 本目录 `verdict.md`＋`handover.md`＋`README/verification` 补录 | `5b3c42e814e5f2bd878960365f9a29458eebf788`（回填提交仅改本行，最终 HEAD 以 `git log -1` 为准） |

**计数断言结果**

- `headwrap-v1/build_tables.py --check`：`CHECK-OK 六表与生成器一致；evidence=85 strict=publishable=0；V02 含 dali-shangguan（16 条／11 源）；by-branch dali-shangguan J1=有 text_n=3 source_n=3`；`audit_quotes.py` 60／60；`readiness.md` A 4／B 7／C 13／D 9。
- `form-master-v1/build_master.py --check`：**24 条断言通过**（120 格／25·30·17·48／九支 16·11·8·10／扩支 9·19·9·38／头帕 7·5·5·7／`dali-shangguan-headwrap`=半可定，EW33、EW34、EW85，S022、S035、S037／冲突 11／缺口 24）。按现行 schema，半可定格 `撑轴` 留空、`轴型` 为 `—`，HW-1 单轴写于底册 basis；`master-gaps` 该支最缺项自动由头帕切至围腰（只有名、来源组 1）。
- `atlas-form-register-v1/build_tables.py --check`：`ASSERT-OK ... conflicts=9; axes=14 ... cells=120 states={'半可定': 30, '可定': 25, '零证据': 48, '只有名无可核形': 17} cross_conflicts=3 drops=0 regains=3 regrade=2(binchuan-headwrap N / dali-shangguan-headwrap H)`。
- `atlas-stage-closeout-v1/build_next_actions.py`：`rows 39`（39 行不变）；`next-actions-v2.csv` 39 条；上关／双廊行（#3）进展列记 `头帕：已抬半可定（C 级单源，双廊原文自限句 R23-SG-01，V02 一块…包，仅 HW-1 单轴）`；因该支头帕已半可定，`master-gaps` 最缺项切至围腰，故 #3 行「缺什么」现为围腰（已在 `next-actions-v2.md` 文末注明）。

**双视口溢出结果（1280 / 390，均 `scrollWidth=clientWidth`，无横向溢出）**

- 头帕册 `report/index.html`：1280 scrollWidth 1280／clientWidth 1280 no-overflow；390 scrollWidth 390／clientWidth 390 no-overflow。
- 总表 `form-master-v1/report/index.html`：1280 页高 47894 no-overflow；390 页高 85552 no-overflow。
- 登记册 `register-v1/report/index.html`：1280 页高 15044 no-overflow；390 页高 31466 no-overflow。
- 结项总账 `atlas-stage-closeout-v1/report/index.html`（内容未改、复核）：1280 scroll 1280／clientWidth 1280（页高 5106）no-overflow；390 scroll 390／clientWidth 390（页高 6310）no-overflow。

WORKER_DONE: yes 1 (上关双廊头帕半可定) docs/atlas-collection-r23-county-sentence
