# 验收记录 · 形制判据口径方案（atlas-form-criteria-proposal）

2026-12-26。验收对象：本目录四张 CSV、四份文档、离线报告与双视口截图。**下面每一条都是实测，不是复述。**

---

## 一 · 数据表（四张，逐张独立生成）

| 表 | 行数 | 列数 | 一行是什么 | 断言 |
| --- | ---: | ---: | --- | --- |
| `current-state.csv` | 9 | 15 | 一个支系的现状（三判据状态＋最接近一格＋只差那一件事） | 9 支齐、id 唯一、与 by-branch 支系集一致 |
| `scenario-compare.csv` | 3 | 16 | 一套口径（规则／适用／代价／风险／可开画支数） | 推荐唯一（B） |
| `by-branch-verdict.csv` | 9 | 14 | 一支 × A／B／C 的结论与理由 | A 全否、B/C 计数与方案表一致、C ⊇ B |
| `mandatory-gaps.csv` | 22 | 11 | 一处必须补的口子 | 含 `no_number` 类、每条有最小动作、无重复 |

生成入口：`build_tables.py`。`--check` 也会重写再断言，保证文件与代码一致。

```text
$ python3 docs/atlas-form-criteria-proposal/build_tables.py
OK current-state 9 行 / scenario-compare 3 行 / by-branch-verdict 9 行 / mandatory-gaps 22 行
```

### 断言清单（7 组）

1. 支系数 = 9，`branch_id` 无重复，`by-branch-verdict` 与 `current-state` 支系集一致。
2. `A_open` 九行全为"否"，A 的格数为 0（与"严格 ready 制不可开画"一致）。
3. `B_open`/`C_open` 的支系数分别等于 `scenario-compare` 的 3／3。
4. `B_parts` 合计 4 等于方案表 `parts_openable`；`C_parts` 合计 5 等于方案表。
5. 存在 B 可画而 C 不可画的支系即报错（C 不比 B 更严）。
6. 推荐标记唯一（`["否","推荐","否"]`）。
7. 缺口表含 `no_number` 类、每行有最小动作与 `blocks`、`(branch, part)` 无重复；分母关系 `3+1=4`、`21≥13`、`ready=0`。

**失败即退出码 1，不写半套文件。**

---

## 二 · 离线报告（单文件，1280／390 双视口）

```text
$ python3 docs/atlas-form-criteria-proposal/build_report.py
OK report.html：6 张表 / 23096 字节
$ python3 docs/atlas-form-criteria-proposal/verify_viewports.py
{"verdict": "PASS", "failures": [],
 "csv_rows": {"current-state.csv": 9, "scenario-compare.csv": 3,
              "by-branch-verdict.csv": 9, "mandatory-gaps.csv": 22},
 "dom_rows_expected": [10, 9, 3, 9, 22, 12]}
1280: clientWidth=1280 scrollWidth=1280 表 6 行 [10, 9, 3, 9, 22, 12] 高 4703px overflow=0
390: clientWidth=390 scrollWidth=390 表 6 行 [10, 9, 3, 9, 22, 12] 高 22210px overflow=0
```

### 实测项（两视口各一遍，断网 `set_offline(True)`＋`file://`）

| 项 | 1280 | 390 | 判据 |
| --- | --- | --- | --- |
| 横向溢出 | 0 px | 0 px | `scrollWidth == clientWidth` |
| `<img>` | 0 | 0 | 无图片（报告纯文字） |
| `<link>` | 0 | 0 | 无外部样式 |
| `<script>` | 0 | 0 | 无脚本 |
| `<iframe>` | 0 | 0 | 无嵌入 |
| 外部请求 | 0 条 | 0 条 | 请求监听器记录为空 |
| 表格数 | 6 | 6 | 关键数／现状／方案／逐支／口子／清单 |
| 行数 | [10,9,3,9,22,12] | 同 | 与 CSV 行数逐张对齐 |

**报告 sha256**：`f2dd459a42613754abdc7a111eddab2ad8ad1d83db470c419a487075bc97b7b0`
（`docs/report.html` 与 `build/report.html` 两处同值，同一次生成、逐字节一致）

### 版式说明（390 不是"缩小的 1280"）

窄屏下表格改为**每行一张卡、每格带字段名**（`td::before{content:attr(data-label)}`），因此 390 的高度是 22210px 而不是横向溢出。这是刻意的：11–16 列的表在手机上横滑三次就没人读了。1280 仍是常规表头表格，行数与列数不变，**两种版式共用同一份 DOM 数据**，行数断言在两种视口下都过。

### 截图

| 视口 | 文件 | 尺寸 | 结论 |
| --- | --- | --- | --- |
| 1280 | `build/atlas-form-criteria-proposal/review-1280.png` | 1280×4703 | 6 张表齐、中文表头、无裁切 |
| 390 | `build/atlas-form-criteria-proposal/review-390.png` | 390×22210 | 单列卡片、字段名齐全、无右裁切 |

（超长截图在查看器里会被尺寸过滤，验收时按上表尺寸与 `offline-qa.json` 的 DOM 计数判定，不靠肉眼扫全图。）

---

## 三 · 数字核对（每个数都能回到原表）

| 数 | 值 | 回到哪张表 |
| --- | --- | --- |
| 登记照总数 | 91 | `01-evidence/photos/*.yaml`（逐条统计 `license_class`） |
| `redistributable` | 10（全在 `dali-yunnan`） | 同上；`dali-yunnan` 10／`internal-only` 10 条按支系分组 |
| `internal-only` | 71 | 同上 |
| ② 真独立源 2＋ | 3（IC08／IC22／IC23） | `docs/atlas-texts-r20-multisource/independent-count.csv` |
| ② 第 4 处 | 周城冠（影像区间，不互证） | `docs/atlas-collection-r20-zhoucheng-crown/verdict.md` §3 |
| ③ 合格文本行 | 21 | `docs/atlas-texts-r20-contemporary-parts/contemporary-parts.csv` |
| ③ 部件格 | 13（周城 2／甸南 9／鹤庆 2） | 同上，按 `branch_cn`＋`part_name` 去重 |
| ③ 分母（上游） | 2,105 条图注 | 上游清点口径；**无法由单表复现**（见下一行） |
| ③ 分母（可复算） | 2,139 条部位级记录 | 四张 `evidence.csv`：`atlas-form-round11` 2,030＋`atlas-collection-r13` 62＋`atlas-form-pilot` 36＋`atlas-existing-review` 11；与上游差 34 条，待核 |
| ① 达标格 | 1（周城新娘冠） | `maturity-v3.csv` 周城行 `lane_multiangle=已覆盖（正＋背）` |
| ④ 支系专属可分发 | 0 | 上表；九支 `redistributable_n` 全 0 |
| 必补口子 | 22（P0 11／P1 8／P2 3） | `mandatory-gaps.csv` |

**①∩②∩③∩④ = ∅** 的推法写在 `proposal.md` §1.2：四个集合直接取交集，不靠叙述。

---

## 四 · 边界（本轮做了什么、没做什么）

- **净新 0 幅。** 没有打开任何新的藏品页、没有下载任何新图。所有在线动作：0 次（本轮全部为本地既有文件复核）。
- **`strict` / `publishable` 一律 0。** 全表没有一列把这两个值写成 1。
- **只用 `evidence_grade`。** 引用条目本身带 A／B／C；本目录不新造评级。
- **不改既有结论。** `docs/atlas-branch-dossiers-v3/`、`docs/atlas-recheck-r20-va-hats/`、`docs/atlas-texts-r20-*/`、`docs/atlas-collection-r20-zhoucheng-crown/` 一个字没动。本轮只做两件"记录级"更正建议（`E-L001` 两句挂回 2022 文旅头条、甸南 fixture 的 `faces` 与 `scale_source_id`），且**写在待办里，没有执行**。
- **不推送、不联系机构、不登录、不绕墙。**
- **不绘图。** 本目录只有 CSV／MD／HTML，没有任何图版产物；形制未定前不开画。

---

## 五 · 复跑一览

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot
python3 docs/atlas-form-criteria-proposal/build_tables.py --check
python3 docs/atlas-form-criteria-proposal/build_report.py
python3 docs/atlas-form-criteria-proposal/verify_viewports.py
```

三行都应退出 0；第三行末行应为 `verdict=PASS`、`overflow=0`、行数 `[10,9,3,9,22,12]`。
