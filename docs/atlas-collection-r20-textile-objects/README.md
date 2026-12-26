# r20 · 实物与织物细节（白族服饰图鉴）

本轮目标：不追人物照，专攻**博物馆实物藏品**与**织物/金银器工艺细节**，把"形制—部位—纹样—色名—许可"落到可核对的原文与馆藏号上。
工作顺序沿用项目铁律：**先证据 → 再定形制 → 才绘图**。本目录未产出任何新绘图。

## 目录内容

| 文件 | 内容 | 行数 |
|---|---|---|
| `objects.csv` | 实物藏品台账（馆藏号、题注原文、材质、尺寸、纹样、部位、许可、证据级） | 26 |
| `material-evidence.csv` | 材质／色名／纹样名对照（`color_name`、`pattern_name` 两列，逐条引原文） | 77（色名 17 行合 16 名 / 纹样 29 / 其他 31） |
| `process-steps.csv` | 工艺环节图解索引（扎染、织造、刺绣、布扎、银饰五条主线） | 34 |
| `evidence.csv` | 影像清单（SHA-256、dHash64、许可、`net_new`） | 30 |
| `dedup.csv` | 去重记录（对 r19 基线的 SHA／dHash 判定） | 30 |
| `image-delta.csv` | 主题级影像增量（含净新） | 5 |
| `review.csv` | 逐条收录／排除判读 | 36 |
| `sources.csv` | 来源台账（含许可与可达性） | 23 |
| `literature.csv` | 文献与古籍引文 | 8 |
| `report.html` | 离线报告（单文件，图片走相对路径） | — |
| `report-summary.txt` | 报告计数摘要 | — |
| `make_tables.py` | 生成 sources／material-evidence／process-steps／objects／literature 五表 | — |
| `build_imagery.py` | 生成 evidence／dedup／review／image-delta 四表（含基线去重） | — |
| `build_report.py` | 生成 `report.html` 与 `report-summary.txt` | — |
| `commons_harvest.py` | Commons 定向采集（9 个分类 + 7 条检索，输出 `commons-candidates.csv`） | — |
| `verification.md` | 双视口验收与一致性核对记录 | — |
| `handover.md` | 交接说明与 `WORKER_DONE` 标记 | — |

图片不入库：`evidence/cache/atlas-collection-r20-textile-objects/{images,commons}/`（`.gitignore` 已覆盖整个 `evidence/cache/`），`report.html` 用相对路径引用，需与 cache 在同仓才能看到图。

## 口径

- **只有一个分级列 `evidence_grade`**（A/B/C），不设 `strict`／`publishable` 列；按本轮任务，后两者一律 0。
- **A 级**：机构题注或官方文本明确给出族属＋物件名，且至少带材质、尺寸、工艺之一。
- **B 级**：题注只写 China／少数民族而未标族属，或族属仅见于文件名；一律在 `note` 写明“需回馆核对”。
- **C 级**：现场实拍的工艺/成品照片，非馆藏，仅作环节示意，不作形制依据。
- **不自造名**：`color_name`、`pattern_name` 只取原文词形；判读性描述加“（判读）”前缀，只写 `pattern`／`note`，不冒充原文。
- **只计净新**：`net_new=yes` 仅当与 r19 基线 28 254 幅比对后既无 SHA 命中、也无 dHash 汉明距离 ≤6 的近邻。

## 本轮结论（要点）

1. **净新 8 幅**（30 幅入选，10 幅 SHA 相同、12 幅 dHash 距离 0）。Commons 上与白族实物相关的高质量影像，r18／r19 已入库大半，本轮真正新增的是 SMVK 两件明确标 Bai 的扎染布、民博扭丝银手镯，以及喜洲/金梭岛/大理镇的扎染现场照。
2. **实物从 12 条扩到 26 条**：新增云南省博（背孩带、扎染布三幅）、云南民族博物馆（绣花女服、麻布贝壳饰衣、扭丝银手镯、绣花背被、扎染方巾）、East-West Center（背婴带，题注给全棉／马尾／毡）、大阪民博（2001 年采集的白族男女装）、普洱市博（白族男装）、大理州博（战国铜卷布轴）。
3. **国内馆方只打通一家**：大理州博的 `getAppreciationList.go` 接口可取全 8 门类 259 条藏品记录（含名称、年代、质地、尺寸、出土地）。其中织物类极少，纺织相关仅“战国铜卷布轴（椱）”一件——这本身是结论：**大理州博的强项不是织物**。
4. **云南省博、云南民族博物馆的数字藏品页仍不可达**，两馆藏品只能用 Commons 展厅实拍＋题注，馆藏号一律记“未标注”。

## 与前几轮的关系

- r19 纠偏沿用：白族无蜡染；火草布属鹤庆六合彝族乡**白依人**（彝族支系），本轮写入 `process-steps.csv` 并标 `A（负证据）`；布扎在**剑川**（金华镇），不在凤羽；甸南在鹤庆**金墩乡**。
- 银饰：`objects.csv` 新增民博“白族扭丝银手镯”，可与鹤庆县政府文中的“细丝／粗丝／粗夹细”三型对照。
- 背被：本轮集齐四件（East-West Center 背婴带、省博背孩带、民博绣花背被、SMVK 平绣荷包），形制与绣片部位已可对照定形。

## 复算

```sh
cd docs/atlas-collection-r20-textile-objects
python3 commons_harvest.py    # 需联网；输出 evidence/cache/.../commons-candidates.csv 与 commons/
python3 make_tables.py        # 重写五张文字表（改数据请先改脚本）
python3 build_imagery.py      # 重算影像四表（依赖 commons/ 与 images/ 里的图）
python3 build_report.py       # 重出 report.html / report-summary.txt
```
