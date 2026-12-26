# 验收记录 · B 案执行算账（atlas-form-scenario-b-exec）

2026-12-26。验收对象：三张 CSV、五份文档（`b-criteria.md`／`b-license-gate.md`／`b-cost.md`／本文件／`README.md`）、离线报告与双视口截图。**下面每一条都是实测，不是复述。**

---

## 一 · 三张表（逐张生成，带 8 组断言）

| 表 | 行数 | 列数 | 一行是什么 | 关键断言 |
| --- | ---: | ---: | --- | --- |
| `b-cell-matrix.csv` | 51 | 19 | 一个"支系×部件×具名形制"格的 ①②③ 判定与最终级别 | 总数 51、支系 9、头饰展开 15、非头饰每支 4、cell_id 唯一 |
| `b-open-list.csv` | 4 | 15 | 一个能开画的格：证据行、缺哪一项、允许画什么、不许画什么 | 4 格 / 3 支、器物级 1、部件级 3、整套级 0、全部单源 |
| `b-blocked.csv` | 47 | 12 | 一个过不了的格：卡第几项、卡哪条证据、补什么、可行性 | 47 格、每条有"补什么"、可行性取值在册 |

生成入口：`build_tables.py`。`--check` 会重写再断言，保证文件与代码一致。

```text
$ python3 docs/atlas-form-scenario-b-exec/build_tables.py --check
OK b-cell-matrix 51 行 / b-open-list 4 行 / b-blocked 47 行
OK 8 组断言全过：51 格 / 4 开画 / 47 卡住 / 3 支 / 单源 4 真双源 0 / 整套级 0
```

### 断言清单（8 组）

1. **支系与格数**：支系 9、矩阵支系集 9、总格数 51、开画＋卡住 = 51、`cell_id` 无重复。
2. **头饰展开**：头饰列 15 格；九支非头饰各 4 格（15 + 36 = 51）。
3. **开画算术**：4 格、3 支、支系集 = {diannan, heqing, zhoucheng}；器物级 1、部件级 3、整套级 0；卡住 47。
4. **与上一轮对齐**（读上一轮的 `by-branch-verdict.csv`）：`B_parts` 合计 = 4；`B_open = 是` 的支系集与本轮一致。
5. **单源／真双源**：开画格单源 4、真双源 0；真双源格集合 = {周城上衣, 周城围腰} 且**都没有开画**。
6. **严格量**：任何行不得出现 `ready=1`／`publishable=1`。
7. **卡住格完整性**：每条有"卡的是哪条证据"与"补什么"；`fix_feasibility` 取值在册（10 种）。
8. **分母关系**：③ 通过 16 格、② 有数 11 格（10 pass + 1 band）、① 通过 1 格、① 区间 3 格。

**失败即退出码 1，不写半套文件。**

### 逐支系格数（可核）

| 支系 | 格数 | 器物级 | 部件级 | 不可画 | ② pass | ② band | ③ pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 云龙（含长新关坪） | 5 | 0 | 0 | 5 | 0 | 0 | 5 |
| 甸南（剑川／鹤庆交界） | 8 | 0 | 1 | 7 | 2 | 0 | 5 |
| 周城（大理） | 6 | 1 | 0 | 5 | 4 | 0 | 2 |
| 喜洲（大理） | 5 | 0 | 0 | 5 | 1 | 0 | 0 |
| 凤羽（洱源） | 5 | 0 | 0 | 5 | 0 | 0 | 1 |
| 邓川右所（洱源） | 5 | 0 | 0 | 5 | 0 | 0 | 1 |
| 鹤庆（松桂六合，含甸北） | 7 | 0 | 2 | 5 | 3 | 1 | 2 |
| 兰坪（含拉玛／那马） | 5 | 0 | 0 | 5 | 0 | 0 | 0 |
| 金华（剑川） | 5 | 0 | 0 | 5 | 0 | 0 | 0 |
| **合计** | **51** | **1** | **3** | **47** | **10** | **1** | **16** |

判据三维分布（51 格）：① pass 1 / band 3 / blank 47；② pass 10 / band 1 / blank 40；③ pass 16 / blank 35。

---

## 二 · 离线报告（单文件，1280／390 双视口）

```text
$ python3 docs/atlas-form-scenario-b-exec/build_report.py
OK report.html：6 张表 / 56877 字节
$ python3 docs/atlas-form-scenario-b-exec/verify_viewports.py
{"verdict": "PASS", "failures": [],
 "csv_rows": {"b-cell-matrix.csv": 51, "b-open-list.csv": 4, "b-blocked.csv": 47},
 "dom_rows_expected": [10, 4, 51, 4, 47, 4]}
1280: clientWidth=1280 scrollWidth=1280 表 6 行 [10, 4, 51, 4, 47, 4] 高 8778px overflow=0
390: clientWidth=390 scrollWidth=390 表 6 行 [10, 4, 51, 4, 47, 4] 高 56863px overflow=0
```

### 实测项（两视口各一遍，断网 `set_offline(True)` ＋ `file://`）

| 项 | 1280 | 390 | 判据 |
| --- | --- | --- | --- |
| 横向溢出 | 0 px | 0 px | `scrollWidth == clientWidth` |
| `<img>` | 0 | 0 | 无图片 |
| `<link>` | 0 | 0 | 无外部样式 |
| `<script>` | 0 | 0 | 无脚本 |
| `<iframe>` | 0 | 0 | 无嵌入 |
| 外部请求 | 0 条 | 0 条 | 请求监听器记录为空 |
| 表格数 | 6 | 6 | 关键数／口径／51 格矩阵／开画／卡住／许可门 |
| 行数 | [10,4,51,4,47,4] | 同 | 与三张 CSV 行数逐张对齐 |

**报告 sha256**：`234f1390454f93b1d9282beb910e579f230150f28669d4e4ace85187fe201779`
（`docs/report.html` 与 `build/report.html` 两处同值，同一次生成、逐字节一致）

### 版式说明（390 不是"缩小的 1280"）

窄屏下表格改为**每行一张卡、每格带字段名**（`td::before{content:attr(data-label)}`），因此 390 的高度是 56863px 而不是横向溢出。51 格矩阵与 47 行卡住清单在手机上都按"一格一卡"读，不靠横滑。两种版式共用同一份 DOM 数据，行数断言在两种视口下都过。

### 截图

| 视口 | 文件 | 尺寸 | 结论 |
| --- | --- | --- | --- |
| 1280 | `build/atlas-form-scenario-b-exec/review-1280.png` | 1280×8778 | 6 张表齐、中文表头、无裁切 |
| 390 | `build/atlas-form-scenario-b-exec/review-390.png` | 390×56863 | 单列卡片、字段名齐全、无右裁切 |

（`build/` 不入库，与前几轮一致；截图可用 `verify_viewports.py` 一键重出。超长截图在查看器里会被尺寸过滤，验收按上表尺寸与 `offline-qa.json` 的 DOM 计数判定。）

---

## 三 · 数字核对（每个数都能回到原表）

| 数 | 值 | 回到哪张表 |
| --- | --- | --- |
| 试算格数 | 51 | `b-cell-matrix.csv` 行数；= 9×5 − 9 + 15 |
| 能开画 | 4 格 / 3 支 | `b-open-list.csv`；支系集 {zhoucheng, diannan, heqing} |
| 器物级 / 部件级 / 整套级 | 1 / 3 / 0 | 同上 `level` 列 |
| 卡住 | 47 | `b-blocked.csv` 行数 |
| 开画格单源 / 真双源 | 4 / 0 | `b-open-list.csv` 的 `source_class` 列 |
| 全网格真双源 | 2（IC22 周城上衣、IC08 周城围腰） | `docs/atlas-texts-r20-multisource/independent-count.csv` tier=2＋ 的三行（含 IC23 背被，背被不在 5 部件轴内） |
| ② 有数格 | 11（10 pass + 1 band） | `b-cell-matrix.csv` `c2` 列 |
| ③ 通过格 | 16 | 同上 `c3` 列；与 `contemporary-parts.csv` 的 13 格（周城 2／甸南 9／鹤庆 2）＋v2 遗留 3 格一致 |
| ① 通过 / 区间 | 1 / 3 | 同上 `c1` 列 |
| 91 张登记照 | internal-only 71 / redistributable 10 / reference-only 4 / 未标 6 | `01-evidence/photos/*.yaml` 逐条统计（本轮重跑一遍，与上一轮一致） |
| 可分发 10 张全在州域层 | 10 | 全部 `branch: dali-yunnan`（E-P021…025、E-P027…031） |
| V&A 四件条款 | 非 CC／无再分发／A5·4000 册／封面属商业条款 | `docs/atlas-recheck-r20-va-hats/license.csv`（L-148…L-151） |
| 4 格许可判定 | 4 格"可画不可印，可印范围 0" | `b-license-gate.md` §3；底图 `license_class` 全部 internal-only |

---

## 四 · 边界（本轮做了什么、没做什么）

- **净新 0 幅。** 没有打开任何新的藏品页、没有下载任何新图。在线动作 0 次，全部为本地既有文件复核。
- **`strict` / `publishable` 一律 0。** 全表没有一列把这两个值写成 1；本目录也没有"ready"这个结论（`build_tables.py` 第 6 组断言在查）。
- **只用 `evidence_grade`。** 引用条目自带 A／B／C／D；本目录不新造评级。
- **不改 upstream。** `atlas-branch-dossiers`（v1）／`-v2`／`-v3`／`texts-r20-*`／`collection-r20-zhoucheng-crown`／`recheck-r20-va-hats`／`register-v1` 一个字没动，只读引用。
- **不判 ready、不启动绘图。** `b-open-list.csv` 是"恢复后照着画"的清单，本轮没有任何图版产物。
- **不推送、不联系机构、不登录、不绕墙。**
- **不替用户裁定**：②「单源是否足够」、鹤庆两格是否并为一格、周城冠 ① 帧号未挂——三处只列读法与后果（`b-criteria.md` §5）。

---

## 五 · 复跑一览

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot
python3 docs/atlas-form-scenario-b-exec/build_tables.py --check
python3 docs/atlas-form-scenario-b-exec/build_report.py
python3 docs/atlas-form-scenario-b-exec/verify_viewports.py
```

三行都应退出 0；第三行末行应为 `verdict=PASS`、`overflow=0`、行数 `[10,4,51,4,47,4]`。
