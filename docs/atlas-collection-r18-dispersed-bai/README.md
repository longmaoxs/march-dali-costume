# 散居白族服饰证据采集 R18（docs/atlas-collection-r18-dispersed-bai）

大理州外散居白族的支系地图、服饰异同表与公开证据采集。**本批只采证据，不绘图**；形制未定前不开画。

## 范围

| 口径 | 内容 |
| --- | --- |
| 纳入 | 昆明西山区（观音山、团结）、安宁（太平）、玉溪元江（因远）、丽江（九河、金山、金江、石头）、保山（芒宽、西山）、四川攀枝花盐边（国胜白石岩）、凉山（会理、德昌一带，待考）、贵州毕节与六盘水（15 个联合白族乡）、湖南桑植（5 个白族乡） |
| 排除 | 怒江泸水、兰坪（既有批次另路，避免重复计数）；大理坝区仅作对照 |

## 交付物

| 文件 | 内容 |
| --- | --- |
| `dispersed-map.csv` | 13 行：散居区 × 支系 × 头饰/上衣/围腰/披挂/鞋/男装 × 本主 × 节庆 × 等级 × 缺项说明 |
| `evidence.csv` | 243 条入库图，逐图记作者/媒体/日期/原图注/地点依据/授权/许可类别/证据等级/去重状态/目检结论 |
| `dedup.csv` | 243 条去重判定（SHA、dHash、最近邻、距离、结论） |
| `image-delta.csv` | 按采集入口的下载—合格—剔除—重复—净新 |
| `review.csv` | 46 条待复核队列（人像、地点仅到州级、Commons 未标村寨、相似提示） |
| `text-passages.csv` | 26 条原文摘录（节庆/本主/仗鼓舞/日常/婚丧），逐条挂来源 |
| `search-log.csv` | 21 次检索（含 2 次 Commons API）与所得来源 |
| `sources.csv` | 43 条来源（发布方、标题、日期、等级、支撑点） |
| `literature.csv` | 10 条文献/志书/名录题录与可得性 |
| `report.html` | 单文件离线报告（图内嵌，不依赖外链） |
| `build_report.py` | 报告生成脚本 |
| `verification.md` | 验收记录（去重基线、双视口、抽样核对） |
| `handover.md` | 交接说明 |

## 关键数字

- 下载入库 **243** 张 → 目检合格 **99** 张，剔除 **144** 张（展板拼图、横幅、风景、证言人像、重复系列）
- 重复判定：SHA 同 **27**，dHash ≤6 近重 **16**，相似提示 **2**
- **净新 82 张**：散居区 40 张（桑植 13、贵州 13、元江 9、西山 6、丽江 5、盐边 4、安宁 2、保山 2 等），大理对照 42 张
- 文字段落 **26** 条；来源 **43** 条；文献 **10** 条
- `strict = 0`、`publishable = 0`；只用 `evidence_grade`（A 官方/学术/名录、B 地方媒体专题/口述、C 自媒体/平台转载）

## 口径与约束

1. **去重基线**：`atlas-index-r2/docs/atlas-index-v2b/image-ledger.csv`（SHA-256 + dHash），另补本仓库 r8/r9 的 `evidence.csv` 二次比对。
2. **缺写缺**：表内空字段标“缺”，`gap_note` 说明缺什么；不推断村寨、不补写形制。
3. **授权**：Commons 项按文件页许可标注（PD/CC 可再分发，其余仅内部研究）；中方政府与媒体页均未标开放许可，统一记“版权归原媒体，仅内部研究”。
4. **不推送、不联系机构、不登录、不绕墙**；失败在 `search-log.csv` 与 `verification.md` 如实记录。
5. 采集脚本与原始图在 `evidence/cache/atlas-collection-r18-dispersed-bai/`（被 `.gitignore` 忽略，不入库）。

## 复现

```bash
cd evidence/cache/atlas-collection-r18-dispersed-bai
python3 baseline_db.py            # 去重基线
python3 harvest_pages.py pages    # 页面取图（pages / pages2 / pages3）
python3 dl_commons.py             # Commons 定向取图
python3 dedup_r18.py              # 去重
python3 screen.py                 # 目检结论
python3 build_tables_r18.py       # 出表到 docs/
cd ../../../docs/atlas-collection-r18-dispersed-bai && python3 build_report.py
```
