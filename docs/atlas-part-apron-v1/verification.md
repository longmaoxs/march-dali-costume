# 验收记录 · 围腰专档 v1

- 日期：2026-12-26
- 目录：`docs/atlas-part-apron-v1/`
- 口径：本轮只整理不新采；`strict=0`、`publishable=0` 一律保持；只用 `evidence_grade`
- 净新：**0 幅**（无新照片、无新采集）

## 一、表级核对

| 检查 | 方法 | 结果 |
| --- | --- | --- |
| 证据册条数 | `python3 build_tables.py` 输出的 `apron-evidence.csv` 行数 | **79**（含 1 条两支系对照行 AE40） |
| 独立来源数 | `source_group` 去重 | **35**（记录 id 69 个；同组照片/同篇多节已归并到同一源） |
| 逐支系行数 | `by-branch.csv` 行数 | **32**＝27 个 L3 支系 ＋ L1 ＋ 附录 ＋ 鹤庆县级 ＋ 云龙山地通层 ＋ 江尾沙坪地点行 |
| 变体数 | `variants.csv` | **11**，其中 V11「带口袋」条数 **0**（明记为 0，不以"应有"补） |
| 尺寸区间条数 | `size-ranges.csv` | **20**，四类分列：文本值 8＋尺制不折算 1＋米制改写 1；实物量 4＋二手 2；照片估算 3；无 1 |
| 每行都有出处 | 检查 `source_id` / `quote_verbatim` / `source_group` 空值 | **0 条空值** |
| 每条尺寸都有合并纪律 | `merge_policy` 空值 | **0 条空值** |
| 净新与出版口径 | 汇总 `strict` / `publishable` 两列 | 恒为 **0 / 0** |

## 二、纪律核对（逐条对表）

1. **照片估算与文本值不互相校验** —— `size-ranges.csv` 里 SR09（二尺四，尺）与 SR10（38–46，照片）相邻两行，
   `merge_policy` 分写"只记原尺数，不折 cm"与"只作照片档，不与 SR01–SR08 合并"；SR11（宾川 40–46）与 SR12（剑川 21–30）
   各自标注"不同县不同件"与"跨县不得相减"。**全表无一处求平均或折中。**
2. **不推翻既有结论** —— `qc/errata.yaml` 三条相关条目（apron-heqing-dianbei 文献 vs 实拍、fig-heqing-dianbei-card-v1、
   剑川三河叠帕）本轮**未改动任何 status**；`same-name-diff-thing.md` 结论为"三态未定"，与 errata 的 open 一致。
3. **同名不合并** —— 围腰把手（35×3.5）、飘带（58×3）、方巾（43）、围腰带（94.6×15.5）各自成条、各自成行，
   未并入围腰本体尺寸；`variants.csv` 的 V06／V07／V10 单列。
4. **通层与支系不互换** —— 云龙山地单列一行并标"非 L3 支系"；L1 州域单列；鹤庆县级（村籍未注）单列，
   未塞进甸北或甸南。
5. **不推送、不联系机构** —— 本轮无网络采集、无外联。

## 三、双视口验收

`python3 shoot.py` 输出：

```
1280 scrollWidth 1280 clientWidth 1280 no-overflow
390  scrollWidth 390  clientWidth 390  no-overflow
done
```

| 视口 | 文件 | 结果 |
| --- | --- | --- |
| 1280×900 | `report/view-1280.png`（全页）、`report/crop-view-1280.png`（首屏） | 无横向溢出，四表可读，原文列不挤压 |
| 390×844 | `report/view-390.png`（全页）、`report/crop-view-390.png`（首屏） | 无横向溢出；表格改为块级横卷，中栏不塌；KPI 两列 |

复核方式：`scrollWidth ≈ clientWidth` 才判过；两档均相等，故判 **通过**。

## 四、已知限制（不掩饰）

- `by-branch.csv` 的 `text_n／photo_n／object_n` 由证据册按 `branch` 精确匹配统计；
  两支系对照行 AE40 **不计入任何一侧**，故甸南文 7、甸北文 6 各自少算 1 条对照。
- 甸北 12 张照片全部来自 4 个源（S014 四张／S025 五张／S027 一张／S029 两张），"照片多"不等于"证据强"，`variants.csv` 已按源计数。
- `E-L055`（邓川围裙）摘录文件 `excerpts/E-L055.md` 缺失，本轮只记 locator，标"无可引原句"，未据此写形制。
- `E-P082`（沙溪）肖像权 unknown、`E-P087／E-P089` 为 candidate 级页面锚点，均按低权重处理。
- 照片估算三例全部保留原始误差与置信（err 7.2%／9.6%、conf 高／中／低），不做二次校正。
