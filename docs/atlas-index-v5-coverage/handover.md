# 交接：v5 覆盖率总账（R20 全部并入）

## 1. 这一轮交付了什么

一本账，不是一次采集。`docs/atlas-index-v5-coverage/` 把 **v4 主账（1,916 条）** 与 **R20 全部 44 个目录**（25 路产图 + 19 路文本/器物/测量）合成 v5：records **2,456**、净新 **2,286**、有证据格 **480**（v4 312，+168）、地点 **133**、总格 **72,352**。
v4 目录一字未改，v5 独立成目录，每行都能顺着 `record_id` 回到 v4 或 R20 源表。

关键判断（详见 `saturage.md`）：**村级公开图源接近饱和，镇级/站点/州外远未饱和**；7 条结构性零覆盖（约 3.1 万格）应直接从下一轮计划里删掉，别再当“待采”。

## 2. 下一阶段该做什么（按优先级）

1. **补空白县，不补空白格**：弥渡、巍山、祥云、永平四县本轮 0 幅。四县村级格全空，是“没人去采”而不是“采饱”。`gaps-priority-v5.csv` 按 P1–P4 排好了，直接从 P1 往下取。
2. **绕三灵三站点仍是 P1（各 60 分）**：庆洞、河矣城、马久邑至今无图，喜洲有。四站点是本账唯一“结构性大洞 + 可采”的交集。
3. **开海节三村（大城、挖色、沙坪）58 分**：洱海边，公开报道多但缺服饰细节帧，属于“有源无格”的典型。
4. **州外支系单开一本账**：桑植 25 幅、贵州 16 幅、怒江 17 幅目前按 R8 只落县/片区，村级信息被主动放弃。要补就得单开州外账，并在总账里排除，否则会吹大本州村级分母。
5. **不要再对核心村做第三轮网页定向搜索**：本轮对核心村定向 60 格，60 格 no_source。村级要突破只能换手段（村民自摄、村史馆翻拍、村级公众号/视频号深挖、田野实测）。

## 3. 后续维护须知（改数必看）

- 唯一入口是 `build_v5.py`：`python3 build_v5.py` 重算全部 CSV / README / saturage / 报告；`--check` 只跑断言不写盘。**不要手改生成的 CSV**，改脚本再跑。
- 新增一路采集：在 `LANES` 表登记目录与主表，选一个 adapter（`ad_std` 适用于 `evidence.csv` 那种逐幅账；`ad_accessories` 适用于县/镇/村三列 + `net_new` 列；器物类用 `ad_smvk`/`ad_silver`/`ad_textile`）。跑完看三条：这条路的 `self_reported` 与 `computed` 是否一致、`fallback_rule` 分布是否合理、`dup` 是否暴增。
- 落位顺序是 R1 → **R8（州外）** → R3/R4 → R5 → R6 → R7。**R8 必须在 R3/R4 之前**，否则州外的同名节日（如桑植“三月街”）会被当成大理会场。这条已经踩过坑，README §3 与 verification §5 都记了。
- 村名映射表（`NEW_VILLAGES` / `PLACE_ALIAS`）里**不允许把一个村映射成另一个村**。本轮就出过“双廊村→大建旁村”的事故；加别名前先确认是不是同一个村，不是就新增条目。
- 判重顺序：sha 精确 → dhash 汉明 ≤6（仅 R20 内部）→ 无 sha 时才按 URL。**不要**对全部行做 URL 判重：多数路的 `page_url` 是网页，会把同页多图误杀（本轮曾误杀 223 条）。
- 验收：`sh run_offline.sh`（依赖 `ego-browser`）会重建报告、断网跑 1280/390、写 `offline-qa.json` 和 `qa/*.png`。三项硬判据：无外链/无脚本、无横向溢出、章节数 ≥5。

## 4. 没做完 / 别当成已完成

- `atlas-collection/docs/atlas-collection-r20-jianchuan-museum` 仍是零账：37 个缓存图 + `report/`，没有 CSV、没有 README。本轮**没有**替它编账（不臆造），下一轮要么补齐台账，要么明确废弃。
- `atlas-r20-measure/docs/atlas-collection-r20-photo-measure-v2` 声称有 CSV，目录里实际没有；测量数据是否另有落点，未查实。
- 两处只有表头的空表：`atlas-texts-r20-wenshi-texts/quotes-verbatim.csv`、`atlas-collection-r20-same-scene/tourist-rental.csv`。后者值得下一轮补：游客租赁装是“日常场合被游客占据”的判据来源（SZ-04）。
- v4 无 `source_url` / `dhash`，R20↔v4 只能 sha 对重；45 条 `url_only` 记录判重强度弱。这是已知短板，不是本轮能补的。
- 未推送：按任务约束只提交，不 push。

## 5. 文件速查

| 想知道 | 看这个 |
| --- | --- |
| 数是多少、怎么算的 | `README.md` §1 |
| 哪一路的净新没落成村格 | `README.md` §2.1–2.2 + `inventory-r20.csv` |
| 采够没有 | `saturage.md` |
| 哪些格永远采不到 | `structural-zeros.csv` |
| 下一轮先采哪 | `gaps-priority-v5.csv`（P1 起） |
| 哪些格是搜过但没有 | `unreachable-gaps-v5.csv`（带原文理由） |
| 验收怎么做的 | `verification.md` |

WORKER_DONE: yes  475  docs/atlas-index-v5-coverage/
