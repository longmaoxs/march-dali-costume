# handover · atlas-collection-r20-eryuan-gaps

## 一句话

洱源县 123 个缺口格已逐格出结论：**7 格 filled（4 格村籍有原文、3 格只到乡镇/站点）、116 格 no_source**，净新 **14 幅**（B 10 / C 4），strict 与 publishable 一律 0。

## 交付清单

| 文件 | 内容 |
|---|---|
| `README.md` | 结论、口径、方法、矩阵问题（3 条） |
| `verification.md` | 18 项交叉校验、去重口径、落位复核、双视口验收 |
| `evidence.csv` | 14 条 × 51 字段（与 r21 同序） |
| `gap-fill-report.csv` | 123 行逐格结论（EY-001…EY-123，filled/no_source 全覆盖） |
| `coverage.csv` | 11 个 location_key + 3 个“未注”层级 |
| `dedup.csv` | 24 个候选帧，含 10 行 `admitted=no` 与库内记录 id |
| `image-delta.csv` / `review.csv` | 14 帧的哈希、尺寸与部件/边界复核 |
| `sources.csv`(13) / `search-log.csv`(21) / `text-passages.csv`(20) / `literature.csv`(6) | 来源、检索流水、原文锚点、二手文献 |
| `stats/summary.csv` | 18 项计数口径（唯一权威数字） |
| `report/index.html` + `report/full`(14) + `report/thumbs`(14) + `report/acceptance`(4) | 验收页与双视口截图 |
| `work/` | grab / build / build_tables / build_src / render / shots + built.json，可完整复跑 |

## 填到格的清单（7 格）

| 格 | 村/站点 | 层级 | 记录 |
|---|---|---|---|
| 凤翔村 · 日常 | 凤羽镇凤翔村 | village | R20-004（李琴戴凤凰帽抱婴儿、院中刺绣） |
| 凤翔村 · 劳作/工艺 | 同上 | village | R20-002（织毛线）、R20-010（缝白地蓝花布） |
| 凤翔村 · 其他明注 | 同上 | village | R20-005（凤凰帽正面近景） |
| 起凤村 · 其他节庆 | 凤羽镇起凤村 | village | R20-022（栽秧节起旗：秧官、唢呐手彩绣花冠、秧旗花架） |
| 松鹤村 · 其他节庆 | 茈碧湖镇松鹤村梅林会场 | site | R20-017（巡游队）、R20-018（走秀两名女青年） |
| 团结村（城西组）· 火把节 | 右所镇西湖 | town | R20-014/015/016（三帧共用） |
| 幸福村（西河埂）· 火把节 | 右所镇西湖 | town | 同上三帧共用 |

未入格的 4 帧：R20-001（县境栽秧会）、R20-007/008（凤羽镇未注村·头饰部件）、R20-012（凤羽镇未注村·田间行走），挂在 `coverage.csv` 的“未注”两行。

## 交给上游的三件事

1. **矩阵村名与任务书不符**：任务书点名的 21 个村（海口、碧云、永兴、中炼、腾龙、旧州、中所、温水、三营、牛街、太平、龙门、石所、新联、联合、庄上、起胜、铁甲、乔后、柴坝、胜利）在 `gaps-priority-v4.csv` 洱源段**无任何格**（awk 逐名核 gaps=0/cov=0）。本轮以 CSV 的 11 个 location_key 为准，未虚增。
2. **`eryuan-cibihu` 分支缺失**：v4 给梨园村、松鹤村标的该 branch_id 在 `data/branches.csv`（35 行）中不存在，暂挂 `eryuan`，需补分支定义后回填。
3. **起凤村无“栽秧会/开秧门”格**：v4 该村只给火把节、日常、赶街、劳作、其他节庆、表演、其他明注等 11 格，栽秧节影像记入“其他节庆”并在 note 注明。

## 去重

基线 37 份 `evidence.csv`／3,081 行／2,915 sha256／1,567 dhash。sha256 全等 0；**dhash 全等 10 帧**（凤羽 5 帧对 AC15-*、起凤 5 帧对 AC9-*）已作废，`dedup.csv` 保留原记录 id。因此起凤村“劳作/工艺”“表演/舞台”两格为 0 净新，记 `no_source` 并在 `prior_in_archive` 注明。

## 复跑

```bash
cd docs/atlas-collection-r20-eryuan-gaps
python3 work/build.py && python3 work/build_tables.py && python3 work/render.py && python3 work/shots.py
```

`build.py` 需要 `raw/` 下的候选原图；若被清理，按 `raw/*.imgs.json` 与 `raw/S02c.html` 里的直链重下。`shots.py` 依赖本机 Chrome 与 Python `websocket`、`PIL`。

## 未做／边界

- 不推送、不联系机构、不登录、不绕墙；权利一律 `media-copyright；internal-only`。
- 未做任何形制结论外推：C 级帧只作场合与配色旁证。
- 未补建 v4 缺失的村格与分支，等上游决定。

WORKER_DONE: yes  14  /Users/louis/orca/workspaces/march-dali-costume/atlas-r20-eryuan/docs/atlas-collection-r20-eryuan-gaps/
