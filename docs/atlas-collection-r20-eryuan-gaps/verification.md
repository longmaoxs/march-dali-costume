# verification · atlas-collection-r20-eryuan-gaps

验收日期 2026-12-26。所有数字都由脚本从 CSV 现算，不手填。

## 1. 交叉校验（逐条可复算）

| # | 校验项 | 期望 | 实测 | 结论 |
|---|---|---|---|---|
| V01 | 缺口格行数 = v4 洱源格数 | 123 | 123 | pass |
| V02 | cell_id 唯一（EY-001…EY-123） | 123 唯一 | 123 唯一 | pass |
| V03 | filled + no_source = 总格数 | 123 | 7 + 116 = 123 | pass |
| V04 | filled 分层求和 = filled | 7 | 4（village）+ 3（town/site） | pass |
| V05 | 每格都有结论行与 note（无空 note、无跳过） | 123/123 | 123/123，空 note 0 | pass |
| V06 | evidence 行数 = 净新幅数 | 14 | 14 | pass |
| V07 | evidence 行数 × 字段数 | 14 × 51 | 14 × 51（与 r21 同序） | pass |
| V08 | sha256 唯一 | 14 | 14 | pass |
| V09 | dhash 唯一 | 14 | 14 | pass |
| V10 | strict_delta 合计 | 0 | 0 | pass |
| V11 | publishable_delta 合计 | 0 | 0 | pass |
| V12 | evidence_grade 只出现 B/C（无 A、无 strict） | B10 + C4 | B 10 / C 4 / A 0 | pass |
| V13 | 候选帧 = 入册 + 作废 | 24 | 14 admitted + 10 admitted=no | pass |
| V14 | 作废帧全部给出理由与库内记录 | 10 | 10 行均填 `exclude_reason` 与 `record_id` | pass |
| V15 | gap-fill 引用的 record_id 全部存在于 evidence | 引用 ⊆ evidence | 14 个记录全部被引用，无悬空 id | pass |
| V16 | coverage 的影像数与 evidence 一致 | 14 | 各层级求和 = 14（西湖 3 帧同时出现在 2 个村行） | pass |
| V17 | 结论行覆盖任务书点名的场合类目 | 栽秧会/开秧门、火把节、赶街、日常、劳作、本主节、其他节庆、表演/舞台、其他明注 | 均有格 | pass |
| V18 | report/full 与 report/thumbs 帧数 | 14 / 14 | 14 / 14 | pass |

## 2. 两个必须说明的“数不等于数”

**2.1 按格求和 = 13，净新 = 14。** 西湖的 R20-014/015/016 三帧同时服务“团结村（城西组）火把节”和“幸福村（西河埂）火把节”两个格（同一站点、两村都无村籍原文，只能落乡镇＋站点），所以逐格 `new_images` 求和是 13。净新以 evidence 的 14 行为准，**不把同一张图计两次**。README 与验收页的“净新”一律取 `stats/summary.csv` 的 `images_net_new`。

**2.2 有 4 帧没有对应的格。** R20-001（县境·栽秧会）、R20-007/008（凤羽镇未注村·头饰部件）、R20-012（凤羽镇未注村·田间行走）原文只到县或镇，矩阵里没有“县境/镇域”格，因此只进 `coverage.csv` 的“未注（县境）/未注（镇域）”两行，不摊进任何村格。这是刻意的：宁可让它挂在“未注”，也不从画面外推村名。

## 3. 去重口径

- 基线：5 个 archive worktree 下 37 份 `evidence.csv`（3,081 行），2,915 个 sha256、1,567 个 dhash，见 `stats/atlas-index-v2b-baseline.json`。
- sha256 全等：0 帧。
- dhash 全等（画面同一张、字节不同）：10 帧。
  - 凤羽 5 帧（R20-03/06/09/11/13）＝ `atlas-collection-r15-age-ceremony/evidence.csv` 的 AC15-5cb1000fa2c9、AC15-693762cba138、AC15-748a33568316、AC15-86980822d76f、AC15-9ad80d6c139b（同源搜狐 815367269）。
  - 起凤 5 帧（R20-19/20/21/23/24）＝ `atlas-collection-round9/evidence.csv` 的 AC9-b7c3388ab1881f23-f07b5b、AC9-39148c6344dea8b3-f07b5b、AC9-2c8618384e7f26cf-f07b5b、AC9-7a3968181011bf9f-f07b5b、AC9-f979f0581b2b4edd-f07b5b（同源 eryuan.gov.cn 栽秧节稿）。
- 后果：起凤村“劳作/工艺”“表演/舞台”两格本轮 0 净新，记 `no_source`，并在 `prior_in_archive` 列写明原库记录 id——不是没找到，是库里已有同一张。

## 4. 落位复核

| 层级 | 数量 | 判定依据 |
|---|---|---|
| village | 4 格 | 原文点名村名 + 场合：凤翔村 3 格（S02“凤羽镇凤翔村居民李琴”）、起凤村 1 格（S08“起凤村…身着白族服饰”“第八届栽秧节”） |
| site | 1 格 | 松鹤村梅林会场：会场在村内，队伍来自全县九乡镇，村籍未注 |
| town | 2 格 | 西湖：原文只到“西湖六村七岛”“各村群众”，落右所镇＋西湖站点 |
| county / town（不入格） | 4 帧 | R20-001 只到县；R20-007/008/012 只到镇 |

族属复核：S01（栽秧会）正文无“白族”二字，族属靠州政府《栽秧会和田家乐》（TP-02）补锚点并在该帧 limits 写明；S08 有“白族服饰”明文；S03 有“白族青年”明文。

## 5. 双视口验收

| 文件 | 视口 | 像素 | 说明 |
|---|---|---|---|
| `report/acceptance/v1280-top.png` | 1280 桌面 | 1280×900 | 首屏：统计卡 123 / 7 / 4 / 116 / 14 / 10-4 |
| `report/acceptance/v1280-tables.png` | 1280 桌面 | 1280×900 | 逐格结论表（10 列，含 note） |
| `report/acceptance/v390-top.png` | 390 移动（dsf 2） | 780×1688 | 首屏：标题换行、统计卡两列、卡片单列 |
| `report/acceptance/v390-tables.png` | 390 移动（dsf 2） | 780×1688 | 逐格结论表改为堆叠卡片（label + 值），无横向滚动 |

实现说明：macOS 上 Chrome `--window-size=390` 实际布局视口仍为 500px（最小窗宽），所以截图不用命令行窗口尺寸，改用 CDP `Emulation.setDeviceMetricsOverride(width=390, height=844, deviceScaleFactor=2)` 再 `Page.captureScreenshot`，保证是真实 390 CSS 宽。窄屏下 123 行表格原先 920px 最小宽会横向截断，已在 `render.py` 模板里改成 `grid` 堆叠卡片（`td:empty` 隐藏），截图可见全部字段。

## 6. 已知未达标项（如实记录）

1. `branch_id`：v4 给梨园村、松鹤村标的 `eryuan-cibihu` 在 `data/branches.csv`（35 行）里不存在，本轮暂挂 `eryuan`（L2 县支），待上游补分支后回填。
2. 任务书点名的 21 个村（海口、碧云、永兴、中炼、腾龙、旧州、中所、温水、三营、牛街、太平、龙门、石所、新联、联合、庄上、起胜、铁甲、乔后、柴坝、胜利）在 v4 矩阵洱源段无格，本轮按 CSV 逐格打，未虚增。
3. S04（松鹤村唢呐与少年唢呐班，村籍最硬）原图宿主 `img-issue.yunnan.cn` 全站 404，未取得像素，按“未核不计数”记 0。
4. 起凤村栽秧节在 v4 无“栽秧会/开秧门”格，影像记入“其他节庆”格并在 note/limits 注明。
