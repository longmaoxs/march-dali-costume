# atlas-index-v4-coverage · 验收记录

验收对象：`docs/atlas-index-v4-coverage/`（v4 覆盖矩阵建账）。
验收时间：2026-12-25。执行环境：本机（macOS），断网视口验收走本地 ego-browser。

本目录**只读**输入，未改动任何旧账：

| 输入 | 路径（工作树） | HEAD | 读写 |
| --- | --- | --- | --- |
| v3 逐图账 | `atlas-index-r2/docs/atlas-index-v3-coverage/records-v3.csv` | `97274a3` | 只读 |
| v3 地点表（靶点参考） | 同上 `locations.csv` | 同上 | 只读 |
| R16 喜洲片区 | `atlas-collection-r7/docs/atlas-collection-r16-xizhou-gaps/{image-delta,gap-fill-report}.csv` | `7884e51` | 只读 |
| R16 湖滨·剑川 | `atlas-evidence-index/docs/atlas-collection-r16-lake-jianchuan-gaps/{image-delta,gap-fill-report}.csv` | `8319b37` | 只读 |
| 支系史料（只用于缺口打分） | `atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv` | 同上 | 只读 |

`git status` 对 `atlas-index-r2` 的结果只有 `?? docs/atlas-index-v4-coverage/`，
其余 worktree 均无写入。

## 1. `--check` 断言实跑

命令：`python3 docs/atlas-index-v4-coverage/build_report.py --check`（退出码 0，无 FAIL 行）

```
records counted = 1811（v3 1,756 + R16 55 = 1,811）
cells total = 57664 = 106 地点 × 17 × 8 × 4
有证据格 = 312；全零格 = 57352
未注（单列）= 363；fallback 分布 = {'county': 689, 'village': 386, 'unattributed': 363, 'town': 358, 'site': 15}
迁移账合计（地点对 + 新增轮次 + 出矩阵）= 1811；其中真正改级 27 幅；pair 行数 = 107
unreachable 合计 = 83；分类 = {'caption_no_village': 49, 'site_not_in_village': 25, 'visitor_only': 3, 'no_such_occasion': 6}
缺口可执行块 = 594；已证不可达块行 = 58；档位 = {'P1': 6, 'P2': 355, 'P3': 75, 'P4': 158}
```

断言共 8 组（脚本内 `run_checks`），全部通过：

1. 净新 = 1,811；SHA 去重命中 0；唯一 SHA = 1,811。
2. 格数 = 106 × 17 × 8 × 4 = 57,664；有证据 312 + 全零 57,352 = 57,664。
3. `fallback_level` 五值合计 = 1,811；未注 = 363，且矩阵任何一行都查不到"未注"桶。
4. 迁移账 `location_pair + new_round_location + to_unattributed` = 1,811（97 + 10 + 2 行）。
5. 同县内村名唯一（同名村归并未破）。
6. 5 个站点行全部在册；村块里没有绕三灵/三月街。
7. `unreachable-gaps.csv` 的 83 格，逐格回矩阵核对**确为 0**。
8. 三月街/绕三灵没有一幅落到村；未注记录一律不带地名。

## 2. 与 v3 对账

| 项 | v3 | v4 | 差异与理由 |
| --- | --- | --- | --- |
| 净新幅 | 1,756 | 1,811 | +55 = R16 两轮（10 + 45），SHA 去重 0 重叠 |
| 登记未计 | 105 | 105 | overseas-r9 非白族/待核，仍只登记不计数 |
| 地点数 | 102 | 106 | −1（未注桶出矩阵）+5（4 站点 + 三月街会场） |
| 总格 | 55,488 | 57,664 | −544 +2,720 = +2,176 |
| 有证据格 | 324 | 312 | −27（v3 未注桶不再占格）+15（村：R16 与马久邑并入）+2（场）+−2（镇）= 312 |
| 全零格 | 55,164 | 57,352 | 同上 + 新增 2,176 格全零 |
| 村级地点 | 60 | 60 | 三河村（v3 无镇）补镇、马久邑（v3 记县）补村，净持平 |
| 镇级地点 | 30（town_only） | 31 | 玉龙九河从 out_prov 改判镇、海外馆藏改判县，净 +1 |
| 县级地点 | 9 | 10 | 海外馆藏桶并入县级 |
| 未注 | 377（作地点行） | 363（单列） | 12 幅三月街 → 会场、7 幅"大理（原文未标村）"→ 县、1 幅凤羽 → 镇；+R16 6 幅未注 |
| 村级净新幅 | 336（village + village_noplace） | 386 | 马久邑 1 + R16 49 幅村籍图等 |

## 3. 逐条抽查（8 条，覆盖 7 条规则）

| 记录 | 原文 locality | v3 键 | v4 键 | 规则 | 结论 |
| --- | --- | --- | --- | --- | --- |
| `R13-035` | `未注（三月街街场，参与者来自各村）` | 未注‖ | 大理市‖大理镇‖‖三月街会场 | R4 | ✅ 街场记到场，不再占未注桶 |
| `AC9-1452f22703439da0-8ec287` | （空，账内 county=鹤庆县） | 鹤庆县‖ | 同上会场 | R4 | ✅ 报道口径的县不再冒充现场 |
| `AC15-35d82d219cc5` | `大理（原文未标村）` | 未注‖ | 大理州（县级未落）‖ | R6 | ✅ 有县名就记县，不再当"未注" |
| `TX14-P11` | `大理·馬久邑村（照錄）` | 大理市‖ | 大理市‖大理镇‖马久邑村 | R1 | ✅ 图注明写村名 → 记村（v3 曾记县） |
| `TAS-18` | （空，账内 剑川县‖三河村） | 剑川县‖三河村 | 剑川县‖金华镇‖三河村 | R2 | ✅ 同名村归并 + 补镇名（木雕中心，页面语境明确） |
| `R16-017` | `剑川县\|金华镇\|三河村` | （无） | 同左 | R1 | ✅ R16 净新并入同一村键，未造第二个"三河村" |
| `EY13-021` | `凤羽镇/原文未注（图说洱源·林间童趣）` | 未注‖ | 洱源县‖凤羽镇‖ | R5 | ✅ 有镇名就记镇 |
| `R13-026` | `挖色镇（雨水花园广场）`（绕三灵） | 大理市‖挖色镇 | 大理市‖挖色镇‖ | R5 | ⚠️ 绕三灵但原文未点名四站点 → 不硬填站点，落镇（见下） |

**R3 触发 0 幅的证据**：11 幅绕三灵里，`R13-026/027/028` 只写挖色镇（→R5），
`R14-026..033`（8 幅）与 R16 的 3 幅无任何地名（→R7）。原文均未出现"庆洞/河矣城/马久邑/喜洲"字样，
所以四个站点在册但 0 幅。这不是规则没执行，而是规则执行后暴露的真缺口（4 个 P1 站点块）。

## 4. 未可达账可回溯

- `unreachable-gaps.csv` 83 行，每行 `reason_verbatim` 与 `source_file` 指向 R16 原始 `gap-fill-report.csv`，可逐条比对。
- 分类口径：三月街/绕三灵按场合结构性判 `site_not_in_village`（25 条）；赶街/集市经 R16 逐村核实无独立市集判 `no_such_occasion`（6 条）；日常/龙龛火把判 `visitor_only`（3 条）；其余 49 条为图注始终不落村名的 `caption_no_village`。
- 断言 7 已验证：这 83 格在 `coverage-v4.csv` 中确实净新为 0（不是靠 R16 自述，而是拿矩阵复核）。
- 反向校验：R16 已填的 7 格（城北·日常、喜洲·其他节庆、喜洲·表演/舞台、古生·劳作/工艺、周城·表演/舞台、三河·日常、三河·其他明注）**未**出现在不可达表里。

## 5. 离线双视口验收（1280 / 390）

命令：`sh docs/atlas-index-v4-coverage/run_offline.sh`（先构建，再以 CDP 强制离线打开 `build/.../report.html`）

实测结果（`offline-qa.json`，sha256 `1ea84a5e…6cc9`）：

| 视口 | 断网 | 图片 | 外链 | 外部资源 | script | link | 文档宽 | 视口宽 | 横向溢出 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1280 | ✅ offline | 0 | 0 | 0 | 0 | 0 | 1280 | 1280 | 无 |
| 390 | ✅ offline | 0 | 0 | 0 | 0 | 0 | 390 | 390 | 无 |

报告 7 张表、159 行，纯内联 CSS，无图片、无脚本、无外链，断网可读；390 宽下表格在 `.tscroll` 容器内横向滚动，文档本身不溢出。

## 6. 产出清单与指纹

| 文件 | 行数 | sha256（前 16 位） |
| --- | --- | --- |
| `coverage-v4.csv` | 57,664 + 表头 | `2c0931523f6fbef5` |
| `coverage-delta.csv` | 166 + 表头 | `874177dd2d4eff32` |
| `unreachable-gaps.csv` | 83 + 表头 | `f88f4a7e2529c223` |
| `gaps-priority-v4.csv` | 652 + 表头 | `05d8b4715e223552` |
| `locations-v4.csv` | 106 + 表头 | `eb82f6b61a524d12` |
| `records-v4.csv` | 1,916 + 表头 | `e90dd6a66ec64a8d` |
| `summary.json` | — | `71ea4fdf472fc476` |
| `build_report.py` | — | `456d413bf5f0752e` |
| `build/atlas-index-v4-coverage/report.html` | 7 表 | （`build/` git 忽略） |

> 指纹随 `build_report.py` 版本变化；改动脚本后重跑即更新，此处仅记录本次验收时的值。

## 7. 复现与失败判定

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2
python3 docs/atlas-index-v4-coverage/build_report.py --check   # 期望退出码 0
python3 docs/atlas-index-v4-coverage/build_report.py           # 断言不过则拒写盘
sh docs/atlas-index-v4-coverage/run_offline.sh                 # 期望两份 check 全绿
```

任一条会推翻本账（出现即视为验收失败）：

- 净新 ≠ 1,811，或 SHA 去重命中 > 0（说明重复计数）；
- 格数 ≠ 地点数 × 544，或有证据格 + 全零格 ≠ 总格；
- `fallback_level` 分布合计 ≠ 净新，或矩阵里出现"未注"桶；
- 不可达表里有一格在矩阵中并非全零（说明 R16 自述与矩阵不一致）；
- 三月街/绕三灵落到村，或未注记录带地名；
- 离线报告出现任何外链、外部资源、图片、脚本，或 390 视口横向溢出。
