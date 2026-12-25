# atlas-collection-r16-xizhou-gaps

按 `atlas-index-v3-coverage/gaps-priority.csv` 的 **P1 空格**做喜洲片区定向补采（不是重扫）。只补"账上为 0、但村在、场合在"的格；每格单独检索、逐格回填。

- 基线：`atlas-index-r2/docs/atlas-index-v2b/image-ledger.csv`（SHA 15,171 / dHash 13,525），并并入 R13 坝区·南片·剑川三账与 R14 坝区账（含 R14 的 63 件候选，含其被判排除者）。
- 范围：喜洲镇仁里邑村 13 格、喜洲村 11 格、城北村 10 格；桃源村 4 格；湾桥镇古生村 6 格；银桥镇西城尾村 6 格，共 **50 格**。
- 判定：`strict_delta` 与 `publishable_delta` **一律计 0**；证据强弱只用 `evidence_grade`（A/B/C/D）。
- 纪律：不推送、不联系机构、不登录、不绕墙；无原文依据（图注含村名／主办方页／村史馆或村委公开页）的图像一律记"未注"或不入册，不以邻村、镇区图充数。

## 结果

| 指标 | 值 |
| --- | --- |
| P1 目标格 | 50 |
| 已回填 | **4 格**（城北村·日常；喜洲村·其他节庆；喜洲村·表演/舞台；古生村·劳作/工艺） |
| 净新幅 | **10 幅**（B 级 5、C 级 5；A/D 级 0） |
| 仍为 0 的格 | 46 格（逐格写明原因，见 gap-fill-report.csv） |
| 候选判重 | 22 件 → 纳入 10、排除 12 |
| strict / publishable | 0 / 0（全部 internal-only） |

按村回填率：仁里邑 0/13、城北 1/10、喜洲 2/11、桃源 0/4、古生 1/6、西城尾 0/6。

## 表清单

| 文件 | 内容 |
| --- | --- |
| `evidence.csv` | 10 条入册证据（原文摘句、村籍依据、构件、视角、着装状态、判读、权利、双指纹、等级、对应 P1 格） |
| `image-delta.csv` | 10 条净新增量（`net_new=1`，strict/publishable 均 0） |
| `dedup.csv` | 22 件候选全量判重（含 12 件排除：out-of-scope 3、no-dress 5、format 2、未注 1、prior-round 1） |
| `review.csv` | 10 条复核（服饰可见度、年龄婚否"未注"、strict/publishable 判定、裁决） |
| `sources.csv` | 12 个来源族（6 个入册族 + 6 个留档未入册族） |
| `literature.csv` | 8 条文本依据（不计幅） |
| `search-log.csv` | 26 条检索/探测/下载记录 |
| `gap-fill-report.csv` | 50 格逐格回填结果（填了几幅、仍 0 的原因） |
| `build_report.py` | 离线报告构建器（读本目录 CSV + `report/thumbs/`，输出 `report/index.html`） |
| `handover.md` / `verification.md` | 交接与验收 |

## 复现

```bash
python3 build_report.py        # 生成 report/index.html（单文件，无外链资源）
```

`report/`（含 `index.html` 与 `thumbs/`）被 `.gitignore` 的 `docs/*/report/` 忽略；原图与指纹留在 `build/atlas-collection-r16-xizhou-gaps/`（`build/` 亦被忽略）。

## 明确边界

1. **不为凑数降级依据。** 喜洲村本主节/祭仪、仁里邑祭仪/供物、桃源火把节等格，均已有"村内确实有该场合"的文本或主办方依据（见 literature.csv），但入册要求的是**可下载的单幅图 + 图注级村籍**；仅有文本或仅有拼版/截图/远景时，本轮一律记 0 并写明原因。
2. **喜洲村的两格按镇区记。** 依 R14 惯例，"喜洲古镇"（正义门—四方街—题名坊—麦田）视作喜洲村镇区，故舞龙巡游、成果展展演可落喜洲村；但主体村籍（演出队来自沙村、展演为省级活动）已在证据行内注明，等级压到 B/C。
3. **古生村的"表演/舞台"不入册。** 该村本轮 P1 六格不含此格，故 3 幅戏台前演出图（c02/c03/c08）记 out-of-scope，留作 P2 线索，不计净新。
