# A 档 25 格绘图任务书与留空清单

本目录只做一件事：把 `docs/atlas-index-v2b` 固定索引里的 **A 档证据格 25 个**，逐格写成可执行的绘图任务书，并逐条列出**必须留空的未证项**。
**不画图、不改旧账、不推送图片**——原照留在忽略目录（`build/atlas-drawing-spec/`），本目录交付物为纯文本 CSV / Markdown 与一份不含任何图片的离线 HTML 报告。

## 一、依据与口径

| 依据 | 用途 |
| --- | --- |
| `docs/atlas-index-v2b/matrix-update.csv` | 固定索引：A=36 中 **证据格 25** + 部件级形制格 11；分支/年龄/场合/部件键与 row_id 唯一来源 |
| `docs/atlas-index-v2b/{image-ledger.csv, readiness-update.csv, gate-checklist.csv, next-priorities.csv}` | 影像台账（路径/宽高/许可）、门槛项、补齐优先级 |
| `docs/atlas-draw-readiness/{README.md, readiness.md, readiness.csv}`（兄弟仓库 `atlas-collection-r7`） | A/B/C 绘图准入分档定义与逐格准入理由 |
| `atlas-form-pilot/docs/...`（辅仁形制研究、周城婚礼、甸南周城、garment-study） | 唯一带**像素框**的平铺形制数据、W/H 比值、人物系列照片 |
| `atlas-evidence-index/build/atlas-index-continuation/evidence.csv` | 严格准入（strict）人物照与逐图原文注 |
| `00-standards/03、08、09、12、13、16` | 版式、风格、照片优先、比例表、四视图门槛 |

三条写死的口径：

1. **A ≠ 严格 ≠ 可发布 ≠ 四视图齐**。A 只表示「可进入局部形制研究与绘图试点」。
2. **「可试画」= 该绘制项至少在一张锚点照片上真实可见**，且能看到布怎么叠、边怎么翻；**「必须留空」= 无锚点照片可见该结构**，或只有馆卡/文献/报道文字提到。文字不得替代照片（12 号规范）。
3. **不得以外观补写**：看不出的一律留空，不画中性替代、不按「常理应该是」补层数、补背面、补颜色、补纹样。

## 二、结论

25 格中 **可试画 21 格、必须留空 4 格**。

| 判定 | 格数 | 格 |
| --- | --- | --- |
| 可试画 | 21 | A01 A03 A04 A05 A06 A07 A08 A10 A11 A12 A13 A14 A15 A16 A19 A20 A21 A22 A23 A24 A25 |
| 必须留空 | 4 | A02 A09 A17 A18 |

必须留空 4 格的理由，都是「**该格没有能提供服饰件锚点的照片**」：

- **A02 周城新郎 head** —— 唯一正面为户外展演照（staged），背向锚点 ZW-Z23-26 里的头饰属新娘冠背面，新郎该件不可见。
- **A09 周城新郎 trousers** —— 同一张背向图的「裤口」属新娘；正面锚点为展演照。
- **A17 凤羽 ritual（仪式组件）** —— 索引类目无逐图定义；3 张锚点均为室内半身照，画面里是供桌/灶台等场景物。
- **A18 凤羽 accessory（其他配饰）** —— 该格配饰实由相框、缝纫机、灶台/供桌、书法装裱等**场景物件**计数撑起，非穿戴配饰。

其余 21 格属「**主体可试画、细项留空**」：可见结构出线，被遮/未测细项逐条登记在 `blank-fields.csv`，不得靠想象补全。

## 三、留空原因分布（103 条留空字段）

| 类别 | 条数 | 典型含义 |
| --- | --- | --- |
| 结构不可见 | 29 | 平铺只见外缘、内衬/扣合/内面被布面遮住 |
| 比例未测 | 18 | 有照片但无尺标同平面、无同人同套 H 同框 |
| 数量不可逐点 | 16 | 层数、花瓣、链节、褶数、彩带道数在图上数不清 |
| 视角缺失 | 15 | 缺背面、缺侧视、缺后部与结位 |
| 颜色纹样无原文 | 14 | 只有件名与主调，没有色号/纹样名/逐条配色 |
| 主体错位 | 5 | 该格该件不在这张图上（他人/他件/道具） |
| 归属未证 | 4 | 同框多件是否同套、仪式件所指、逐图实名 |
| 尺寸测点未证 | 2 | 馆卡有 cm 但未著录测点，不能换算 |

按「整格 vs 细项」分：整格留空 16 个绘制项（对应 A02/A09/A17/A18 及 A08 裤形、A14 宽檐帽、A05 袖部、A21 冠类等单列留空项），其余为细项留空。

## 四、交付物

| 文件 | 内容 | 规模 |
| --- | --- | --- |
| `drawing-tasks.csv` | **格 × 绘制项**行式任务书：matrix_row_id、支系/年龄/场合、部件、绘制项、状态（可试画/必须留空）、准入模式、锚点记录 id[视角]、图层结构、该件在照片里的可见位置、本格像素框、形制参照框、比例参照、颜色纹样原文、留空字段 id、风格版式、门槛未满足项、禁止补写、basis_paths | 55 行 |
| `blank-fields.csv` | 更细粒度留空：字段、类别、整格/细项、原因、证据缺口、解锁条件、影响范围 | 103 行 |
| `proportion-refs.csv` | 比例参照：适用格、参照物、来源、测量方法与所需参考点、数值与误差、已测/未测、可用层级、限制 | 22 条 |
| `sources.csv` | 来源登记：类别（索引/台账/分档/标准/形制研究/影像/馆卡/文献/门槛）、路径、适用格、证据层级、可得性与限制 | 25 条 |
| `README.md` | 本文件：口径、结论、分布、复现 | — |
| `verification.md` | 自检与离线验收结果、复现命令、门槛声明 | — |
| `offline-qa.json` | 1280 / 390 断网双视口验收原始结果 | 2 视口 |
| `scripts/` | `spec_lib.py`（取证层）、`spec_content.py`（策展层）、`build_spec.py`（出 CSV）、`build_report.py`（出报告）、`verify_spec.py`（自检）、`verify_offline.js` + `run_offline.sh`（离线验收） | 7 个 |

单文件离线报告：`docs/atlas-drawing-spec/report.html`（纯文本、无图、无脚本、无外链；原照与中间文件只在忽略目录 `build/atlas-drawing-spec/`）。**报告不含任何图片、脚本与外链**，只引用记录 id 与路径文本。

## 五、复现

```sh
cd atlas-index-r2
PYTHONPATH=build/atlas-drawing-spec/.pylibs python3 docs/atlas-drawing-spec/scripts/build_spec.py    # 25 格 → 四张 CSV
PYTHONPATH=build/atlas-drawing-spec/.pylibs python3 docs/atlas-drawing-spec/scripts/build_report.py  # 离线报告
PYTHONPATH=build/atlas-drawing-spec/.pylibs python3 docs/atlas-drawing-spec/scripts/verify_spec.py    # 数据自检
sh docs/atlas-drawing-spec/scripts/run_offline.sh                                                    # 断网双视口验收
```

`build_spec.py` 在写盘前会**硬校验**：格集合与取证层一致、每个锚点必须在该格内且为影像（`photo/person/exhibition/object/documentary/literature` 之外的记录一律拒绝）、引用的 PR 必须已定义。任一不满足直接退出，不出半成品。

## 六、门槛与不做的事

- 25 格**全部未满足**「进入正式绘制」的门槛：无同人同套四视图、无字典级配色表与纹样描稿、可发布许可为 0（无再分发许可/肖像同意）。因此本目录只到「任务书 + 留空清单」，**不放行绘图**。
- 不改 `docs/atlas-index-v2b`、`docs/atlas-draw-readiness` 的任何既有文件；不改 tier 计数（B=761、C=467、A=36 保持不变）。
- 不把器物格归到采集村（型名 ≠ 村籍）、不以文字替代照片、不跨人跨图拼 H（13 号规范）。
