# verification · atlas-form-terminology

2026-12-26 · 本轮验收 = ①三表结构/外键/枚举自检 ②判据字段可执行自检 ③1280／390 双视口离线渲染验收。**不验收形制结论**——本轮不产生形制结论。

## 一 数据一致性（`validate.py`）

```
$ python3 docs/atlas-form-terminology/validate.py
· parts=37 aliases=141 conflicts=20
· 原文逐字 97 / 要点转写 20 / 照片观测 4 / 库内词表 20
OK
```

| 检查 | 结果 |
|---|---|
| `part_id` / `alias_id` / `conflict_id` 唯一 | 通过（37 / 141 / 20 全部唯一） |
| 表头列数 = 17 / 10 / 10 | 通过 |
| `aliases.part_id` 外键 | 通过（0 悬空） |
| `conflicts.part_ids` 外键 | 通过（0 悬空） |
| `parts.conflict_ids` ↔ `conflicts.conflict_id` 双向引用 | 通过（0 悬空） |
| `parts.strict` / `parts.publishable` | 全 37 行为 `0` |
| `alias_type` / `quote_status` 枚举 | 通过（无未登记值） |
| 每条别名有 `source_ref` + `source_locator` + `quote` | 通过（0 空缺） |
| 标为「库内词表（无原文）」的 20 条不得引 `E-` 文献号 | 通过（20 条均指向库内文件或任务清单，并在 notes 写明无原文） |
| `part_class` ∈ {部件, 形制分档, 材质支派} | 通过 |
| `parent_part` 悬空 | 0 |

## 二 判据字段可执行性（`validate.py --record`）

```
$ python3 docs/atlas-form-terminology/validate.py \
    --record .../fixtures/FG-heqing-diannan-part-04-001.json \
    --record .../fixtures/FG-yunlong-guanping-part-19-001.json
· FG-heqing-diannan-part-04-001.json: gate1=False gate2=True gate3=True status=conflict faces=['front']
· FG-yunlong-guanping-part-19-001.json: gate1=False gate2=False gate3=True status=conflict faces=[]
OK
```

两条夹具的派生结果与 `field-spec.md` §5 手算完全一致：

| 记录 | ①面数 | ②可量 | ③同代文 | 派生状态 | 说明 |
|---|---|---|---|---|---|
| `FG-heqing-diannan-part-04-001`（盘盘帽） | ✗（仅正面；88° 侧面未达 90±10） | ✓（馆方著录 30/15/60，非像素反推） | ✓（逐部件原文“帽檐径约三十厘米”） | `conflict` | 文与量都硬，面数不足且 C06/C07 未裁 → 不得 `confirmed` |
| `FG-yunlong-guanping-part-19-001`（长围腰） | ✗ | ✗（`scale_type=none`） | ✓ | `conflict` | 典型的「有文无图无量」 |

### 2.1 反例抽测（8 条规则实测能拦住）

在临时目录里复制夹具并逐条改坏，逐条跑 `validate.py --record`，退出码均为 1 并给出对应规则号：

| 注入的错 | 报错 |
|---|---|
| `measure.pixel_to_cm=true`（想用像素反推厘米） | `RV-06 pixel_to_cm 必须为 false` |
| 正面＋侧面但 `garment_key` 填两个（不同人不同件拼面数） | `RV-09 多个面 garment_key 不一致` |
| `near_face[0].counts_as_face=true`（45° 侧背当侧面） | `RV-10 near_face 不得计入面数` |
| 头组部件填 `袖长` 测点 | `RV-11 测点不属于本部件允许集：['袖长']` |
| 有 C06/C07 冲突却不挂 `conflict_ids` | `RV-12 该部件存在冲突 ['C06','C07']` |
| `values` 长度少于 `measure_points` | `RV-20 values 与 measure_points 不等长` |
| `strict=1` | `RV-15 strict/publishable 必须为 0` |
| 原文用词写「月牙帽」（别名表里没有） | `RV-04 alias_used_in_source 无法回到别名表：月牙帽` |

RV-01…RV-20 全部实现；上表 8 条为实跑证据，改坏的副本只存在于临时目录，未进仓库。

## 三 1280／390 双视口（离线）

```
$ python3 docs/atlas-form-terminology/verify_viewports.py
```

| 视口 | 文档 scrollWidth | clientWidth | 横向溢出 | 三表行数 | 列数 | 外部资源 |
|---|---|---|---|---|---|---|
| 1280×900 | 1280 | 1280 | 无 | 37 / 141 / 20 | 17 / 10 / 10 | 0 |
| 390×900 | 390 | 390 | 无 | 37 / 141 / 20 | 17 / 10 / 10 | 0 |

- 浏览器：Chrome（Playwright `channel="chrome"`），`offline=True`，页面为本地 `file://`，`<img>`/`<link>`/外链数量为 0。
- 390 视口下三表由表格切换为「一卡一件」的字段卡（`thead` 隐藏、`td::before` 显示字段名），因此不出现横向滚动条；1280 视口仍为表格。
- 截图（`build/` 已 gitignore，不随仓库分发）：`review-1280.png`（3.0 MB，sha256 `25271d1239f8c8a7…`）、`review-390.png`（6.7 MB，sha256 `8fce85231c24f462…`），整页高度分别为 1 屏余与约 39 屏（141 条别名逐条展开）。
- 渲染源：`build/atlas-form-terminology/review.html`（单文件、无外链，sha256 `beea02f0c510529c…`）；回执 `build/atlas-form-terminology/offline-qa.json`。
- 构建脚本：`build_terminology.py`（写表 + 渲染审阅页）；校验脚本：`validate.py`；视口脚本：`verify_viewports.py`。

### 3.1 双视口迭代记录（问题 → 修法）

| # | 现象（390 视口） | 原因 | 修法 |
|---|---|---|---|
| 1 | 页面高 25779 px，单元格逐字换行成一列 | 表最小宽 720 在窄屏被压成竖条 | 加 `@media (max-width:720px)`：表格转卡片 |
| 2 | 仍溢出 599 → 564 → 450 px | ① `thead` 用 clip 隐藏但仍是表格行，撑出 1344 px；② 单元格为 flex，匿名 flex 项不换行；③ 基础样式 `td:nth-child(2){white-space:nowrap}` 在媒体查询里未被覆盖（选择器优先级更高） | ① `thead{display:none}`；② 单元格改 `display:block` + `td::before` 作标签；③ 补 `tbody td:nth-child(2){white-space:normal}` |
| 3 | 最终 390 = 390 | — | 通过 |

## 四 未验收 / 已知限制

1. **原文未回原页逐条复核。** 97 条「原文逐字」引用自仓库内 `01-evidence/excerpts/`、组件卡 `claims[].quote`、`E-M*` 馆藏著录；其中 20 条「要点转写」原句本身在库内就标着「原句待补」（E-L010、E-L011、E-L013、E-L016 等）。本轮的验收只证明「引文与库内文本一致」，不证明「库内文本与原页逐字一致」。
2. **县村归属未升级。** `branches_evidence` 只回引已采集帐指向的县/村，未按村籍重判；`待证` 五件（三角围腰、散腿裤、抱裙、项圈、麂皮褂）一律留空，不用邻近支系补。
3. **不验收形制。** 本轮 `strict=0`、`publishable=0` 为硬约束，已在 `validate.py` 中作为 FAIL 条件；任何部件都没有形制结论可验收。
4. **字段规范只在两条夹具上跑通。** 未对全库 108 格批量回填；`field-spec.md` 的 RV 规则只对「记录」生效，不追溯既有 CSV。
