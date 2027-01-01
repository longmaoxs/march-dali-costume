# handover.md · 形制总表 form-master-v1 交接

任务：R21-W2，五册部件专档＋形制底册 v4.1＋甸南成套 10 件 → 一张「支系 × 部件」总表。
日期：2026-12-26（v4.3 补录 2027-01-01：上关／双廊头帕 只有名→半可定，R23-SG-01）。工作树：`/Users/louis/orca/workspaces/march-dali-costume/jinhua-lane-academic`，分支 `longmaoxs/jinhua-lane-academic`。
产出目录：`docs/atlas-form-master-v1/`。

## 一、做完的事（可核验）

1. 四张表全部落盘，全部由 `build_master.py` 单一来源生成，24 条断言通过（见 `verification.md`）。
2. `master-parts.csv` 130 行 × 19 列 = 120 格 ＋ 甸南成套 10 件单列；四档 **25／30／17／48** 与底册 **v4.3** 逐项对上（v4.3：上关／双廊头帕 只有名→半可定；v4.2 兰坪头帕已含）。
3. `master-conflicts.csv` 11 行：C-01…C-07 原有 7 条，C-08（同源成套＝1 组）、C-09（镶边 14 vs 16）为 v5 新增，C-10（肩窝 33 vs 35）、C-11（镶边 2cm 漂移量登记）为本次新增；每条写"两说／各自出处／是否同一物／当前处置／待补什么／可复现路径"。
4. `master-metrics.csv` 50 行（册别 3／部件 5／支系 24／轴 14／专项 1／对账 3）。
5. `master-gaps.csv` 24 行，按"缺一句结构句（只有名）→ 补一个量目＋量法（半可定）→ 整格空白（零）"的性价比排序；v4.3 实测 11／6／6／1（上关／双廊头帕升半可定后，该支最缺项自动由头帕切至围腰）。
6. `README.md`（122 行）、`merge-rule.md`（92 行）、`verification.md`（92 行）、`report/index.html`＋双视口 PNG（overflow 0）。

## 二、必须转告下游的三句话

1. **数不许再分册引用**：24 支 × 5 部件只有这一份 120 格口径；五册各自的"变体数条数"互相引用会重复计源（四册 130 组源去重后 84，重复 46 次、35.4%）。
2. **甸南 10 件不抬任何格**：`同源成套 = 1 组（DN）`，甸南四格一律 `真双源 = 否（多源但含同源成套）`（C-08）。
3. **切面差只登记不凑平**：v4.3 九支 16/11/8/10、扩支 9/19/9/38、头帕 7/5/5/7 与历史任务书字面 15/10/10/10、10/18/9/38 差在周城围腰升格（v3，SP20-06）、宾川头帕降格（v4.1）、兰坪头帕升半可定（v4.2，R22-S01）、上关／双廊头帕升半可定（v4.3，R23-SG-01）。

## 三、口径不变量（继续生效）

- `strict` = 0、`publishable` = 0；只用 `evidence_grade`；**不判 ready**；净新 0 幅；本目录**不开画**。
- 同名形制不合并：头帕八名；桑植「7–9 尺×2 尺」（女帕句）与「包三圈以上」（男帕句）不拼；鹤庆头帕与扇面包头分格常驻同源标记。
- 六条量目禁令见 `merge-rule.md` §六（单字色／裸「布」不凑数、象征数不进量目、尺制未明即 unknown、半斤八两不折单值、位置量不是围度／层数不是厚度、口径不明只记 band）。

## 四、留给下一轮的活（已排性价比）

| 优先 | 支系 | 缺什么 | 补什么最快 | 补了能到 |
| --- | --- | --- | --- | --- |
| 1 | 周城 | 围腰量目型轴的 cm | 一条带 cm 的量法句 | 可定→量目级可写 |
| 2 | 宾川 | 头帕一句结构句（v4.1 降格后） | 一句原句＋出处 | 只有名→半可定/可定 |
| 3 | 喜洲、凤羽、金华 | 围腰结构句 | 各一句 | 只有名→半可定 |
| 4 | 甸南、兰坪 | 头帕非「帽」的实物描述 | 一张戴帕照或一句原句 | 零→半可定 |
| 5 | 云龙 | 围腰（关坪以外） | 一句结构句 | 只有名→半可定 |
| 6 | 鹤庆、沙溪 | 鞋履量法／结构句 | 一句量法或一句结构 | 半可定→可定 |
| 7 | 邓川 | 下装（裤）一句结构句 | 一句 | 只有名→半可定 |

（逐条明细在 `master-gaps.csv`。）

## 五、复现与提交

```bash
cd docs/atlas-form-master-v1
python3 build_master.py all && python3 render_report.py && python3 shoot.py
bash /Users/louis/.orca/bots/dali-costume/bin/push-all.sh   # 收尾 push 全分支，过滤 ': okay'
```

## 六、未决（等协调方裁定，不影响四表数据）

- 任务书字面切面数与底册实算冲突的最终口径（本目录已按"以矩阵实算为准、差异写清"处置；若翻转，只改 `master-metrics.csv` 对账段三行）。
- 「原 7 条冲突」的表述：底册 `conflicts.csv` 实有 9 行，本表按 C-01…C-07 为原有、C-08/C-09 为 v5 新增解释，未见反对。
- B 案 51 格是否并入：本轮只登记不并入（并入会引入第二种格定义）。

---

## 七、v4.3 补录（2027-01-01，R23-SG-01 裁决落地）

- **上游同步**：头帕册 `jinhua-lane-academic/docs/atlas-part-headwrap-v1/headwrap-evidence.csv` 新增 `EW85`（S037，C 级单源，原文自限「双廊女人」，V02「一块…包」，仅 HW-1 单轴、无层数／缠后尺寸）；底册 `atlas-form-pilot/docs/atlas-form-register-v1/branch-part-matrix.csv` 的 `dali-shangguan` 头帕格 只有名→半可定。
- **四表变化**：`master-parts.csv` 的 `dali-shangguan-headwrap` = 半可定（证据 3 条 EW33／EW34／EW85，来源组 3 组 S022／S035／S037，具名形制 V02 方巾折叠；半可定格按 schema `撑轴` 留空、`轴型` 为 —，HW-1 单轴写在底册 basis）；`master-metrics.csv` 全表 25／30／17／48、头帕列 7／5／5／7、九支不变 16／11／8／10、扩支 9／19／9／38；`master-gaps.csv` 该支最缺项由头帕切至围腰（只有名、来源组 1）；`master-conflicts.csv` 仍原有 11 条（底册 conflicts.csv 仍 9 条）。
- **断言**：`python3 build_master.py --check` → 24 条通过；**双视口**：1280 页高 47894 px、390 页高 85552 px，`scrollWidth=clientWidth`，无横向溢出。
- **未变**：可定仍 25 格；4 格部件级／0 器物级／0 可印／ready 0；`strict`／`publishable` 恒 0；其余 119 格未动。

WORKER_DONE: yes  1804  docs/atlas-form-master-v1
