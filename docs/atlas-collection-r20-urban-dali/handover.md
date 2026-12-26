# 交接 · R20 城市大理（白族服饰的日常、表演与商业）

日期：2026-12-26
仓库：`atlas-collection-r7` / 目录：`docs/atlas-collection-r20-urban-dali/`

## 一句话

城区日常只剩早市与菜场的中老年女性（8 幅），男装在日常层面已退场，城市经济里的白族服饰主要是租赁／旅拍／演出／改良时装（16 幅 commercial + 13 条商铺台账），供给端活着、日常端在退——并有 18 段原文可引用。

## 交付物

- `evidence.csv`（35）／`image-delta.csv`（35）／`dedup.csv`（208 候选）／`review.csv`（35）／`sources.csv`（9）
- `shops.csv`（13 条商铺／裁缝／旅拍店台账）
- `literature.csv`（18 段文字依据）
- `coverage.csv`（16 格）／`gap-fill-report.csv`（10 个 0 格原因）／`search-log.csv`（35 条）
- `report/index.html` + `report_v1280.html` + `report_v390.html` + 三张验收截图
- `build/atlas-collection-r20-urban-dali/`：`mkbaseline.py` / `core.py` / `grab.py` / `sheet.py` / `data.py` / `gen.py` / `build_report.py`（build/ 被 gitignore，仅在本地可复现）

## 计数

| 项 | 值 |
| --- | --- |
| 净新幅数 | 35（A 20 / B 14 / C 1） |
| daily | 8 |
| performance | 11 |
| commercial | 16 |
| 商铺条数 | 13 |
| 文字段落 | 18 |
| strict / publishable | 0 / 0 |
| 仍为 0 的格 | 10 |

## 下游要注意的三件事

1. **daily 一律是菜场**。若要做"城区街巷日常"，必须换路径（本地摄影者授权、田野），公开图文这条路在这一格已经到头。
2. **不要把 S06（礼颂宴）与 S08（租赁店）读成形制**。S06 是商业剧目设计，S08 是跨民族旅拍装，衣架上多为苗服、藏服、西域公主装；`limits` 已逐条写明。
3. **周城芸作银绣坊 9 幅在村域**，只作"城市货架上游"用；引用时务必带上村域限定。

## 未做／待补

- 金星村、太和村、凤仪街区与满江非节庆日常：4 格 0；
- 酒店（星级）服务人员与员工制服：本轮未取到图，未列入格；
- 凤仪春醮会：9 图全为旧图（dup），净新 0；
- 搜狐、头条两处来源的图可再试（换 UA／缓存），文字已收录。

## 提交

按"每表落盘即提交"分表提交；分支已 push 至 `origin`。

WORKER_DONE: yes  35  docs/atlas-collection-r20-urban-dali
