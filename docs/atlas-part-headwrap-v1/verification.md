# verification：头帕专档 v1

> 验收口径沿用围腰专档：**能自动查的一律自动查，查不了的明写「没查」。**
> 复现：`python3 build_tables.py && python3 render_report.py && python3 shoot.py && python3 audit_quotes.py`

---

## 一、产出清单与行数（生成后实测）

| 文件 | 行数 | 说明 |
|---|---|---|
| `headwrap-evidence.csv` | 86 | 证据集中册（v4.3 增 EW85；R24-P0 增 EW86） |
| `variants.csv` | 5 | V01–V05 |
| `by-branch.csv` | 33 | 27 L3 ＋ L1 ＋ 附录 ＋ 通层 ＋ 3 地点行 |
| `age-marital.csv` | 29 | bound 23 ＋ listed 6 |
| `cross-place.csv` | 18 | 一致 2／矛盾 5／同名不合并 1／无法比 10 |
| `size-ranges.csv` | 25 | 文本值 20／照片估算 2／unknown 3／**实物量 0** |

证据册内部构成：

- 记录类型：文献 63／照片观测 21／冲突 1
- 句源：原文摘录 60／照片观测 21／无可引原句 4
- 等级：A 20／B 46／C 15／未知 4
- 独立来源（`source_group` 去重）：**36**
- 已归入变体的条目：55（余 30 条为命名、负证据、邻接件-帽、仪式等不入变体谱的行，属设计如此）

---

## 二、原句回查（自动）

`audit_quotes.py`：把 59 条「原文摘录」各取 12 个连续汉字作指纹，在全仓 1.9 MB（已剔除非汉字）的 md／yaml／csv／txt 里回搜（比对前统一剔除非汉字，以免标点断句造成假阴性）。

```
扫描文本量：1.6 MB（已剔除非汉字）
原文摘录条目： 60
指纹命中仓库原文： 60
未命中： 0
```

**60／60 全部在仓库原文里找得到。** 没有一条是转述冒充原文。

> 反向说明：这只能证明「这句话在库里有出处」，**不能**证明「这句话说的是真的」。原句真伪属来源分级（`evidence_grade`），本轮不动。

---

## 三、纪律项自动核对

| 项 | 检查法 | 结果 |
|---|---|---|
| strict 全 0 | `set(strict)` | `{'0'}` ✅ |
| publishable 全 0 | `set(publishable)` | `{'0'}` ✅ |
| 无新采 | 本册不含任何新图、新访谈、新信函；`headwrap-evidence.csv` 每行的 `source_id` 均指向库内既有记录 | ✅ 净新 0 幅 |
| 三栏不合并 | `size-ranges.csv` 的 `basis_kind` 只有三种取值，且同 `item_part` 无跨类混记 | ✅（实物量一栏为空，是事实不是遗漏） |
| 尺制不折算 | `size-ranges.csv` 保留 `unit` 列（尺／寸／丈／米／cm／H），无 `*_cm` 派生列 | ✅ |
| staged 不当日常 | E-P066／E-P090／E-P024 三条 staged 均 `variant_id = —` | ✅ |
| 同名不合并 | README §四 八名分列；「白帕」拆成白头巾／白布包头／白孝布三行（EW07／EW68／EW76） | ✅ |
| 零证据支系明写 | `by-branch.csv` 中 9 行 `text_n=photo_n=object_n=0`，且在 `readiness.md` D 档逐条给理由 | ✅ |

---

## 四、双视口验收（1280／390）

```
1280 scrollWidth 1280 bodyScrollWidth 1280 clientWidth 1280 pageHeight 17515 no-overflow
390  scrollWidth 390  bodyScrollWidth 390  clientWidth 390  pageHeight 11444 no-overflow
```

- `report/view-1280.png`（全页）／`report/crop-view-1280.png`（首屏）
- `report/view-390.png`（全页）／`report/crop-view-390.png`（首屏）
- 390 档表格改为横向滚动（`table{display:block;overflow-x:auto}`），页面本身不溢出。
- 已目视检查两张首屏：中文正常、KPI 卡 390 下两列换行、无文字截断。
- 截图脚本 `shoot.py` 自 R24-P0 起**不再依赖 playwright**：直接调用本机 Google Chrome 无头模式；窄视口用 390px iframe 量宽（Chrome 无头窗口有 500px 下限），全页图按量得的页高设窗口高截全页，首屏图按 1280×900／390×844 截。`python3 shoot.py` 一条命令重出四张 PNG 并打印 overflow 判定。

---

## 五、必须写出来的偏差（六条）

1. **实物量为 0。** 全库没有任何一件头帕的实测（长／宽／缠后高／缠后径）。这不是本轮没做，是库内没有。`size-ranges.csv` 里 20 条文本值、2 条照片估算、3 条 unknown，实物量一栏整列为空。
2. **4 行「无可引原句」。** EW31／EW32（海东）、EW35（挖色）、EW67（兰坪）在 `02-form/branches` 里只有要述、无原句、无 URL。这 4 行全部 `variant_id = —`，不入变体谱。
3. **甸北「白蝴蝶 vs 六银簪」未解。** errata `head-heqing-dianbei` 仍为 open，本轮**未改 status**（项目纪律：errata 的状态由 errata 自己管）。
4. **「缠几圈」全库只有桑植一处，且出处是男帕句。** 任务书里「白布长 7—9 尺宽 2 尺缠三圈以上」经核为桑植原文**两句拼接**：7–9 尺×2 尺属女帕句，「包三圈以上」在男帕句。已在 CP03 写明并拆开，未做统一转写。
5. **白语词表未做方言分点检索。** 只用剑川（中部方言）代表点的《白汉词典》数字化索引核了一遍，鹤庆（东部）、大理（南部）是否有别的说法**未查**。
6. **跨地对照的「无法比」占 10/18。** 这不是回避，是本轮如实判定：沙朗无成人帕记录、贵州白素衣不是头饰、兰坪只有词条、桑植无婚况绑定。只有 CP08（周城新月／凤羽月形）与 CP10（凤凰帽两片缝合／等尖等两块缝合）判「一致」，且都限定在形态层或工艺层。

---

## 六、提交记录

| 时点 | 内容 | commit |
|---|---|---|
| 六表落盘后 | `docs(headwrap): 头帕专档 v1 六表落盘` | `12b3f0c` |
| 文档、报告、验收后 | 见 `handover.md` 末行同批次 | 见 git log |

提交按「每表落盘即提交」执行：六表一次性生成后立即提交，随后 md／report 成批提交。

---

## 七、v4.3 追加（2027-01-01，R23-W2 裁决落地）

- 新增 `02-form/sources/S037.yaml`：新浪博客·松石间意《双廊古镇》（2019-05-21，C 级、reference-only、retrieved 2027-01-01）。
- `headwrap-evidence.csv` 增 **EW85**（`dali-shangguan`／缠法／女／S037／C／V02／strict 0／publishable 0）：逐字原句「男人的服装已经汉化，而妇女们都还穿着白族服饰，和大理城楼下金花们的改良白族服装不同，双廊女人的衣服以蓝色为主调，系一条围腰，包一块深蓝的扎染头巾，简洁朴实。」locator 写「新浪博客《双廊古镇》（2019-05-21）正文；原文自限『双廊女人』」；note 写 C 级单源、仅 HW-1 单轴、无层数／缠后尺寸、R23-SG-01。
- 行数重算：`headwrap-evidence.csv` **85** 行；记录类型 文献 63／照片观测 21／冲突 1；句源 原文摘录 60／照片观测 21／无可引原句 4；等级 A 20／B 46／C 15／未知 4；独立来源 36；已归入变体 55。
- `variants.csv` V02：`branches_present` 自动含 `dali-shangguan`（`heqing-dianbei；dali-shangguan；eryuan-fengyu；eryuan-dengchuan；eryuan-laping；eryuan-xishan-qiaohou；jianchuan-sanhe；jianchuan-county；lijiang-jiuhe；dali-yunnan`），`evidence_n=16`、`source_n=11`（生成器自动重算，未手改）。
- `by-branch.csv` dali-shangguan：`headwrap_evidence=有`、`text_n=3`、`photo_n=0`、`object_n=0`、`source_n=3`、`j1_form=有`、`j2_measure=无`、`j3_image=无`；`readiness.md` 该支由 C 档移入 B 档，档位行数改为 **A 4／B 7／C 13／D 9**（总 33 行不变）。
- 校验：`python3 build_tables.py --check` → `CHECK-OK 六表与生成器一致；evidence=86（含 EW86=R22-S01 兰坪男装缠法）strict=publishable=0；口径 R24-01 无来源行不计来源组（海东 0 源／兰坪 1 源）；V02 含 dali-shangguan（16 条／11 源）；by-branch dali-shangguan J1=有 text_n=3 source_n=3`；`python3 audit_quotes.py` → **59／59**；`strict`／`publishable` 全 0。

## 八、R24-P0 追加（2027-01-01，依据对齐＋来源组口径）

| 项 | 结果 |
| --- | --- |
| `headwrap-evidence.csv` | 85→**86** 行；新增 `EW86`（`lanping` 男装缠法，`R22-S01`，C 级，`variant_id=—`） |
| `EW31`／`EW32` | `source_id` `S012`／`S004`→**`N/A`**；`quote_kind` 「原文摘录」→**「无可引原句」**；原句栏保留为「要述」 |
| `by-branch.csv` | `dali-haidong.source_n` 2→**0**、`dali-wase.source_n` 1→**0**、`lanping.source_n` 仍 **1**；其余行不变 |
| `cross-place.csv` | 仅 `CP15` 一行改写（判语改「无法比（兰坪侧无尺寸）」），18 行总数不变 |
| `variants.csv` / `size-ranges.csv` | 5 行／25 行不变；`V02` 仍 16 条／11 源 |
| 原句回查 | `audit_quotes.py` → 原文摘录 **59** 条、指纹命中 **59**、未命中 **0**（**59／59**） |
| 断言 | `build_tables.py --check` → `CHECK-OK`（含 `EW86` 与「海东 0 源／兰坪 1 源」两条新断言） |
| 红线 | `strict`／`publishable` 全 **0**；未新采、未改判任何格 |
| 报告层 | `render_report.py` 的来源计数同步 R24-01（不计 `N/A` 伪组）→ **35 组**；`report/index.html` 86 行／zero-branch 9；双视口 PNG 四张按上节数值重出 |
