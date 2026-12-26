# atlas-collection-r20-eryuan-gaps · 洱源县缺口补拍

覆盖矩阵 v4 给洱源县记了 **123 个缺口格**（仅次于大理市）。本轮按 `gaps-priority-v4.csv` 里洱源的 11 个 location_key 逐格打，每格一行结论：**7 格 filled（4 格村籍有原文、3 格只到乡镇/站点），116 格 no_source**；净新 **14 幅**，strict 与 publishable 一律 0，只用 `evidence_grade`（B 10 / C 4 / A 0）。

## 一句话结论

洱源这一轮的影像只集中在两条线上：**凤羽镇（凤翔村，4 帧 3 格；起凤村，1 帧 1 格）** 与 **右所镇西湖、茈碧湖镇松鹤村的会场级材料（6 帧 2 格，其中西湖 3 帧被两个村格共用）**。其余 8 个 location_key（梨园村、佛堂村、中和村、沙坝街、团结村、幸福村、腊坪村、茄叶村）在公开渠道拿不到“该村＋该场合”的传统服饰可辨帧——不是没找到活动，而是找到的活动影像里没有人穿传统服饰，或者原图宿主已失效。

另一类必须说清的情况：起凤村的**劳作/工艺**与**表演/舞台**两格，本轮确实抓到了候选帧，但 dhash 与库内 round9 记录全等，属于同一张图，按“只计净新”作废，记 `no_source` 并在 `prior_in_archive` 列写明原库记录 id。所以“净新 0”不等于“没找到”。

## 逐格计数

| 口径 | 数 |
|---|---|
| 缺口格（v4 洱源） | 123 |
| filled 合计 | 7 |
| ├ 村籍有原文（level=village） | 4 |
| └ 乡镇/站点级（level=town/site） | 3 |
| no_source | 116 |
| 候选帧 | 24 |
| 与库内同图作废（dhash 全等） | 10 |
| 净新影像 | 14（B 10 / C 4） |
| strict / publishable | 0 / 0 |
| 来源家族 | 13（实际取得像素 5 家） |

> 口径提示：14 幅埋在 7 个格里，其中西湖的 3 帧同时服务团结村、幸福村两个格，按格求和会得到 17，不等于净新 14。以 `stats/summary.csv` 的 `images_net_new` 为准。

## 填到格的村与站点

| 村/站点 | 乡镇 | 已填格 | 层级 | 记录 | 依据 |
|---|---|---|---|---|---|
| 凤翔村 | 凤羽镇 | 日常、劳作/工艺、其他明注 | 村 | R20-002/004/005/010 | 正文点名“凤羽镇凤翔村居民李琴”“白族女子”，白兔帽与凤凰帽五别名齐全 |
| 起凤村 | 凤羽镇 | 其他节庆 | 村 | R20-022 | 县政府稿点名“起凤村的男女老少身着白族服饰”“第八届栽秧节”，起旗帧含秧官与唢呐手彩绣花冠 |
| 松鹤村 | 茈碧湖镇 | 其他节庆 | 站点 | R20-017/018 | 梅花文化季会场在松鹤村梅林，队伍来自全县九乡镇，村籍未注 |
| 西湖（村籍未注） | 右所镇 | 团结村、幸福村的火把节格（共用） | 乡镇＋站点 | R20-014/015/016 | 正文只到“西湖六村七岛”“各村群众”，落到右所镇＋西湖站点 |

未入村格的 3 组帧另有落位：县境栽秧会 1 帧（R20-001，原文只到县）、凤羽镇未注村 3 帧（R20-007/008/013）、西湖站点 3 帧。它们在 `coverage.csv` 里以“未注（县境）/未注（镇域）/未注（西湖六村七岛）”单独成行，不摊进村格。

## 方法

1. **先对基线**：把 5 个 archive worktree 里 37 份 `evidence.csv`（3,081 行）的 sha256/dhash 并成基线快照（`stats/atlas-index-v2b-baseline.json`，2,915 个 sha256、1,567 个 dhash），逐帧比对。sha256 全等 0 帧，但 dhash 全等 10 帧（凤羽 5 帧对 `atlas-collection-r15-age-ceremony` 的 AC15-*，起凤 5 帧对 `atlas-collection-round9` 的 AC9-*）——同源转载、字节不同、画面同一张，按库内已有作废，`dedup.csv` 保留 `admitted=no` 与原记录 id。
2. **抓源**：洱源县政府网、云南网（洱源发布/大理广播电视台）、新华网云南、大理州融媒体（风花雪月网/大理日报）、开屏新闻转载页。所有候选页先落 HTML 再抽 `<img>/og:image` 直链，按原图下载、算哈希。
3. **落位**：村籍只看原文。原文只写镇名就落镇，只写“西湖六村七岛”就落乡镇＋站点，绝不从画面外推村名。
4. **验收**：1280 / 390 双视口截图（CDP `Emulation.setDeviceMetricsOverride` 真实 390 CSS 宽），见 `report/acceptance/`；计数与 CSV 交叉校验，见 `verification.md`。

## 两个必须上报的矩阵问题

1. **任务书列的村名与 v4 矩阵对不上。** 任务书点名的海口、碧云、永兴、中炼、腾龙、旧州、中所、温水、三营、牛街、太平、龙门、石所、新联、联合、庄上、起胜、铁甲、乔后、柴坝、胜利等村，在 `gaps-priority-v4.csv` 的洱源段**没有任何格**（已逐名 awk 核 gaps=0/cov=0）；v4 洱源只有 11 个 location_key：梨园村、茄叶村、凤翔村、佛堂村、沙坝街（集市）、中和村、腊坪村、团结村（城西组）、起凤村、松鹤村、幸福村（西河埂）。本轮以 CSV 为准（123 格全覆盖），任务书列出的村按“矩阵无格”处理，未虚增计数。
2. **`branch_id=eryuan-cibihu` 在 `data/branches.csv` 里不存在。** v4 给梨园村、松鹤村标的 `eryuan-cibihu` 无分支定义（该表 35 行无 cibihu）；本轮这两村暂挂 `eryuan`（L2 县支）并在此标注，等分支表补齐再回填。
3. 附带一处：v4 给起凤村**没有**“栽秧会/开秧门”格（只有火把节、日常、赶街、劳作、其他节庆、表演、其他明注等 11 格）。起凤村的栽秧节影像因此记入**其他节庆**格，并在该行 note 与 limits 注明，避免与矩阵口径打架。

## 口径与红线

- 只收公开渠道、可打开、可追溯的页面；不推送、不联系机构、不登录、不绕墙。
- 权利一律 `media-copyright；internal-only`；strict/publishable 两个字段保持 0，不外发。
- 族属、年龄、婚况只写原文。S01（栽秧会）正文没有“白族”二字，族属靠州政府《栽秧会和田家乐》条目补锚点（TP-02），并在该记录的 limits 里写明；C 级帧（田间远景、走秀队、巡游船）只作配色与场合旁证。
- 云南网原图宿主 `img-issue.yunnan.cn` 全站 404：S02 改取同稿搜狐转载页的 `q6.itc.cn` 原图（同一组 18 帧，含片头字幕，画质一致）；S04（松鹤村唢呐与少年唢呐班，村籍最硬的一条）拿不到像素，按“未核不计数”记为 0 入册。

## 目录

```
evidence.csv            14 条，51 字段（与 r21 同序）
gap-fill-report.csv     123 行，逐格结论（EY-001…EY-123）
coverage.csv            11 个 location_key ＋ 3 个“未注”层级的覆盖汇总
dedup.csv               24 个候选帧的最近 dhash 距离与取舍（含 10 行 admitted=no）
image-delta.csv         14 帧的尺寸、字节、sha256、dhash、路径
review.csv              逐帧部件、视角、边界与复核结论
sources.csv             13 个来源家族（篇名/发布方/日期/候选/入册/说明）
search-log.csv          21 步检索与抓取流水，含失败原因
text-passages.csv       20 条原文锚点（口径全部落在这 20 条上）
literature.csv          6 条二手文献/政府条目
stats/summary.csv       计数口径总表
report/index.html       验收页（含 14 帧缩略图与 123 行结论表）
report/full/            14 帧原图（≤1600px 长边，JPEG q92）
report/thumbs/          760px 缩略图
report/acceptance/      1280 / 390 双视口截图 4 张
work/                   构建脚本（grab/build/build_tables/render/shots）与 built.json
raw/                    12 个来源页 HTML 快照与候选原图
```

## 复现

```bash
python3 work/build.py        # 切图、算 sha256/dhash、与基线比对、写 report/full 与 thumbs
python3 work/build_tables.py # 生成 11 张 CSV 与 stats/summary.csv
python3 work/render.py       # 生成 report/index.html
python3 work/shots.py        # CDP 抓 1280 / 390 双视口截图
```
