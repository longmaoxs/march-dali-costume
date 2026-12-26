# atlas-branch-dossiers-v3 · 支系成熟度第三轮（甸南严格复核）

一轮只做一件事：**把「甸南盘盘帽将是全库第一个 ready」这个说法独立复核一遍**，并把三条路线（同件多角度、层数冲突、当代逐部件文本）的中间结果合到一张成熟度表上。

**结论先写在这里：ready 不成立，甸南降回 partial；全库 ready 仍为 0。**

## 目录里有什么

| 文件 | 是什么 | 谁该看 |
| --- | --- | --- |
| `recheck-diannan.md` | 主报告。同件、角度、量、③ 四项逐条复核，结论与补证路径 | 要判"甸南能不能 ready"的人 |
| `quadrant-checks.csv` | 32 条逐项判定（同件 8／角度 7／量 6／③ 7／结论 4），每条带 `verdict` / `evidence_grade` / `source_ref` | 要查某一条怎么判的人 |
| `maturity-v3.csv` | 九支系成熟度。**只有甸南一行是复核结果，其余八行照抄 v2** | 要看全局的人 |
| `report.html` | 单文件离线报告（无外链、无图片、无脚本） | 要给人看的人 |
| `verification.md` | 1280／390 双视口实测记录＋离线证据 | 要去验收的人 |
| `offline-qa.json` | 双视口实测的机器可读结果 | 要复跑的人 |
| `build_v3.py` | 生成两张 CSV 与报告的脚本，带断言（`--check` 可单独跑） | 要改数的人 |
| `verify_viewports.py` | 断网跑 1280／390，量溢出、数表行、拦外链 | 要复跑验收的人 |
| `handover.md` | 交接：本轮改了什么、没动什么、下一步 | 接手的人 |

## 怎么读这张成熟度表

`c1_faces_same_item`＝①同件两面、`c2_measurable`＝②可量比例、`c3_same_era_text`＝③同代逐部件文本。
三条在同一支上同时成立才叫 ready。`partial` 是"有格子亮、但整支没齐"，`not-ready` 是三格全空。

- 全库 **ready = 0**；`partial` 6 支（云龙、甸南、周城、凤羽、邓川右所、鹤庆）；`not-ready` 3 支（喜洲、兰坪、金华）。
- 甸南此前被报"三判据全绿"，复核后 ① 不成立、② 单源、③ 成立 → 仍是 2/3，与 v2 同。
- 其余八支**一个字没改**：`status_v3 == status_v2` 由 `build_v3.py` 断言强制。

## 复跑

```sh
python3 docs/atlas-branch-dossiers-v3/build_v3.py --check   # 只跑断言
python3 docs/atlas-branch-dossiers-v3/build_v3.py           # 重出 CSV 与报告
python3 docs/atlas-branch-dossiers-v3/verify_viewports.py   # 1280／390 离线验收
```

报告写在 `build/atlas-branch-dossiers-v3/report.html`，同时复制一份到本目录。`build/` 不入库。

## 三条硬边界

1. **只计净新**：本轮净新 0 幅。复核用的 E-P001／E-P002 是既有登记；同篇另 5 幅只看不登。
2. **strict / publishable 一律 0**；只用 `evidence_grade`（A／B／C）。
3. **不推送、不联系机构、不登录、不绕墙**；不绘图。

## 上一版怎么看

`docs/atlas-branch-dossiers-v2/` 是上一轮（九支系 status/evidence/best-cell 与 README）。v3 不复制 v2 的内容，只增量：**v2 的九行状态是 v3 的起点，甸南一行被复核推翻了一次**。两版并存，v2 不改。
