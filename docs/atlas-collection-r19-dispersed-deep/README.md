# 散居白族服饰影像深挖 R19（docs/atlas-collection-r19-dispersed-deep）

上一轮（r18）散居白族只拿到 4 幅影像、243 条文字。本轮**只打影像与可视证据，不重复文字**：四区逐个单独打，净新 **24** 幅。**本批只采证据，不绘图**；形制未定前不开画。

## 四区战果

| 区 | 覆盖点 | 入库候选 | 净新 | 说明 |
| --- | --- | --- | --- | --- |
| 湖南桑植 | 洪家关（合群村）、刘家坪、芙蓉桥、马合口（梭子丘）＋县级游神/仗鼓舞 | 26 | **13** | 男装现场最全：游神抬轿、仗鼓舞、抬木龙、婚礼陈列 |
| 云南丽江 | 九河白族乡（街子天、富旺舞）、金山白族乡（东山庙会） | 24 | **9** | 九河 6（街子天服饰 3＋富旺舞舞台 2＋会场 1）／金山 3（含背面视角） |
| 云南昆明西山区 | 观音山社区百草村（第 40 届三月街） | 30 | **2** | 服饰已“演出装化”，只剩 2 张可用群像 |
| 四川攀枝花盐边 / 凉山 | 国胜乡白石岩村、会理、德昌 | 3 | **0** | 只有文字与书页；火把节图集全为彝族 |

## 交付物

| 文件 | 内容 |
| --- | --- |
| `evidence.csv` | 83 条入库记录（含剔除），逐图记 作者/媒体/日期/原图注/地点依据/授权/等级/视角/目检结论/是否净新 |
| `dedup.csv` | 83 条去重判定（SHA、dHash、最近邻、距离、批内重复） |
| `form-compare.csv` | **桑植 × 大理 形制异同 14 项**（含“缺失项”与“待核”标注） |
| `sources.csv` | 29 条来源（发布方、标题、日期、等级、支撑点） |
| `search-log.csv` | 17 条检索/抓取记录（通用搜索、图搜、页面抓取、定向单图） |
| `image-delta.csv` | 按采集入口的 下载—合格—剔除—净新 |
| `review.csv` | 21 条复核队列（可辨识人像、地点仅到县、转载链长） |
| `report.html` | 单文件离线报告（24 张缩略图 base64 内嵌，不依赖外链） |
| `build_report.py` | 报告生成脚本 |
| `verification.md` | 验收记录（去重基线、双视口实测、抽样核对、限制） |
| `handover.md` | 交接说明 |

## 口径与约束

1. **去重基线**：`atlas-index-v2b/image-ledger.csv` + 本仓库 r8/r9/r18 的 `evidence.csv`，合计 1722 条。dHash 算法已用 r18 原图 40 条回归校验（40/40 一致）。
2. **只计净新**：目检合格 ∧ 去重为 `new` ∧ 无批内重复，三者同时满足才计 1 幅。
3. **`strict = 0`、`publishable = 0`**，只用 `evidence_grade`（A 官方/名录/学术，B 地方融媒专题，C 转载聚合）。
4. **缺写缺**：不推断年龄、婚况、村寨；`branch` 只写到有依据的一级（乡/村），无依据写“乡级未标”。
5. **授权**：全部为中文媒体/政府/非遗页图，未标开放许可，统一记“版权归原媒体，仅内部研究”；可再分发项 0。
6. **不推送、不联系机构、不登录、不绕墙**。失败与限速在 `search-log.csv` / `verification.md` 如实记录。

## 复现

```bash
cd evidence/cache/atlas-collection-r19-dispersed-deep
python3 baseline_db.py                       # 去重基线（1722 条）
python3 harvest_pages.py pages.tsv cand.jsonl 14   # 页面取图（第 1 批）
python3 harvest_pages.py pages2.tsv cand.jsonl 12  # 页面取图（第 2 批）
python3 dl_cdn.py cdn1.tsv cand.jsonl        # 定向单图（桑植/丽江/昆明）
python3 dl_cdn.py cdn2.tsv cand.jsonl        # 婚礼服饰
python3 dl_cdn.py cdn3.tsv cand.jsonl        # 金山东山庙会
python3 dedup_r19.py                         # 去重判定
python3 build_tables.py                      # 出 evidence/dedup/review/image-delta
cd ../../../docs/atlas-collection-r19-dispersed-deep && python3 build_report.py
```

原始图在 `evidence/cache/atlas-collection-r19-dispersed-deep/originals/`（被 `.gitignore` 忽略，不入库）。
