# R20 收口执行轮｜留观格定向采集（closure-exec）

**一句话结论：169 个留观格打完，落村净新 0 格，填格率 0.0%，比首扫 60 村的 3.3% 是降；即使把存量可关格与改挂候选全算上也只有 1.8% —— 定向采集这条路在村级已到顶。**

- 日期：2026-12-26
- worktree：`atlas-r20-eryuan`（分支见 `git branch --show-current`）
- 输入：`atlas-index-r2/docs/atlas-index-v5-closure/closure-recommendation.csv`（留观 169 + 待核 1）
- 上游判定：`atlas-index-r2/docs/atlas-index-v5-closure/remaining-capacity.md`（“再采 169 格”）
- 基线：`atlas-collection/docs/atlas-collection-r20-fresh-villages/`（首扫 60 村、2 格落村 = 3.33%）

## 交付物

| 文件 | 内容 |
|---|---|
| `executed.csv` | 170 行，一格一记：入口 / 看到了什么 / 有无影像落村 / 图注是否写村 / 判定 / 净新 |
| `no-source.csv` | 169 行 `no_source` 明细，含 `no_source_kind`、代表性来源、缺什么材料 |
| `fill-rate.md` | 填格率、`no_source` 细分、与 3.3% 对比、存量口径上限、判定 |
| `remaining-clusters.csv` | 真剩余清单：20 个县镇簇，各簇格数、私域占比、缺什么材料 |
| `verification.md` | 验收项与已知限制 |
| `handover.md` | 交接（末行 `WORKER_DONE`） |
| `report/index.html` | 报告页（1280/390 双视口截图见 `report/acceptance/`） |
| `work/` | `build.py`（表由数据生成）、`targets.csv`（170 格清单）、`obs-log.md`（实采流水） |
| `raw/` | 落盘取图与校验说明（本轮有 1 幅 sha 命中存量） |

## 判据（本轮统一，写在前面以便复核）

1. **落村**：该图**自己的图注**（图下/图上的说明句、图片 alt/title、紧邻图片的首段说明文）写出自然村名 → 才算“图注落村”。仅页面标题、正文远处提村、或“某某镇各村”统称 → 不落村。
2. **场合对格**：图所摄场合必须属该格 `occasion`；场合落村但格不匹配，记 `occasion_mismatch`，**不硬塞**。
3. **净新**：`sha256` 不在任何存量 `records-v5.csv` / `evidence.csv`（73 个登记表、3886 个 sha）里，且短边 ≥400px。同图异格 → 不改挂、不入账，只记“存量可关/可改挂”。
4. **分级**：只用 `evidence_grade`；本轮无入账帧，故 `strict = publishable = 0`。
5. **纪律**：不推送、不联系机构、不登录、不绕墙；一图不入两格；E2/E3/E4 的格即使看到图也不入账。

## 结果摘要

- 目标 170 格（留观 169 + 待核 1）；实采 169（待核 1 不采）；覆盖 36 个村/站点键（35 个实体）。
- 净新 **0**；填格率 **0.0%**（0/169）。基线 3.3% → **降**。
- `no_source` 结构：`image_no_caption` 57、`structural_no_public` 57、`no_image` 29、`occasion_mismatch` 26、`cell_undefined` 1。
- 存量口径：可关格 1（古生村 其他节庆，2 幅火把节 C 已在 `records-v5`）、改挂候选 2（化龙村 劳作/工艺 的杨文焕图 sha 已存量、大城村 日常 择菜图 sha 未验）；三项全计 = 1.8%，仍 < 5%。
- 真剩余 20 簇，最大三簇：挖色镇 24、大理镇 20、上关镇 19 格；缺料以“图注写村籍”为主（图多有、村籍无），私域簇则缺“活动组织方式”。

## 怎么复核

```bash
cd docs/atlas-collection-r20-closure-exec
wc -l executed.csv no-source.csv remaining-clusters.csv     # 171 / 170 / 21（含表头）
python3 work/build.py                                       # 由 targets.csv + 村证重算三表
open report/index.html
```

`work/build.py` 里每个村的证据（检索入口、来源、像素、图注是否落村）是可改可查的字典，改一处即可重算全表。
