# r19 · 本主信仰／接本主 图证采集（docs/atlas-collection-r19-benzhu）

本主信仰是白族最核心的仪式场合，历轮只在个别村零散采到几幅，全州村寨的接本主队伍基本空白。本账专打这一个场合。

## 结论

| 指标 | 值 |
|---|---|
| 登记 | 38 幅（14 个来源族） |
| 净新（`new-research`） | **28 幅** |
| 判重（旧账已有） | 10 幅 |
| strict / publishable | **0 / 0** |
| 证据档 | A 15 · B 23（只用 `evidence_grade`，不设 strict 口径） |
| 有净新的县市 | 9 / 12（宾川、大理、洱源、鹤庆、剑川、弥渡、巍山、漾濞、云龙） |
| 净新落到自然村／村组 | 8 处（另 4 组原文只到乡镇或寺庙，记未注不入村） |
| 净新为 0 | 祥云、永平、南涧（南涧未列入本次范围） |

净新按县：洱源 9、宾川 4、剑川 4、弥渡 3、大理 2、鹤庆 2、云龙 2、巍山 1、漾濞 1。

## 去重口径

净新＝同时满足三条：

1. 图片媒体 URL 不在旧账 URL 全集内；
2. `sha256` 不在旧账全集内；
3. 与旧账 dHash64 最近的 Hamming 距离 > 4。

旧账基线来自 `.baseline-{sha,dhash,urls}.txt`，由 `build/atlas-collection-r19-benzhu/scripts/baseline.py` 扫全仓 270 个台账 CSV 汇总：sha 6202、dHash 5825、URL 6726，覆盖 `atlas-index-v2b` 的 `image-ledger.csv` 以及同位各 worktree 的 r13/r14/r15/r16/r17/r18 与 r19 兄弟账（`atlas-collection`、`atlas-collection-r7`、`atlas-archive-r8`、`jinhua-*` 等）。

本轮 10 幅判重回执：凤羽 2 幅与旧账 sha 完全相同；剑川沙溪石龙村人民画报社 6 幅的媒体 URL 已在 r13-jianchuan 同页采过（旧账 dHash 距离 1–5）；云龙诺邓接本主仪仗 1 幅、巍山三公主殿 1 幅与旧账近图距离 2 / 4。

## 村籍与族属

- 村籍只认原文（标题／正文／图注）里写明的自然村；原文只到乡镇、寺庙或遗址的，记“未注”，**不计入村**。逐条摘句见 `evidence.csv` 的 `village_basis`／`ethnicity_basis`。
- 村籍落到自然村／村组：萂村邑尾村、周城村、银后村、西湖沿湖六村、石龙村、剑川古城（金华坝）、大庄营村、石坪村、宝丰古镇、诺邓村，共 10 处。
- 未注不入村：凤羽（原文只到凤羽镇）、大理绕三灵（只到点位）、巍山天摩牙寺（寺庙／遗址级）、鹤庆六合（只到乡级）。
- **鹤庆六合密息会为彝族白依支系，非白族**，已在 `ethnicity` 与报告中打标，只作本主场合参照，不入白族形制。
- 剑川金华“二月八太子会”是太子迎入行宫／本主庙，不是本主出巡；与本主庙会共用同一套仪仗与队伍形态，已在 `occasion` 与 `grade_note` 中写明。

## 权利

全部 38 幅只有“公开网页可访问”，没有著作权人书面授权、也没有可核身份凭据。因此 `strict_delta` / `publishable_delta` 一律 0，`rights=public-web-research-only`：仅限研究登记与内部比对，**不推送、不再分发**。

## 文件

| 文件 | 内容 |
|---|---|
| `evidence.csv` | 逐图证据：作者／媒体／日期／原图注／村籍原文摘句／族属摘句／视角／部位／sha256／dhash64／`evidence_grade`／权利 |
| `image-delta.csv` | 逐图去重决策与净新（`net_new`、`old_dhash64_nearest_distance`） |
| `dedup.csv` | 同 `image-delta.csv`，供跨轮对账 |
| `review.csv` | 逐图复核结论、排除理由、档位依据 |
| `sources.csv` | 14 个来源族：县、乡镇／村、媒体、标题、日期、URL、收录数、净新数 |
| `literature.csv` | 15 条佐证文献（政府条目、非遗名录、学术论文、田野记、地方志引文），只用作会期／仪程／村籍旁证 |
| `search-log.csv` | 16 条检索／抓取路线与结果，含失败原因 |
| `verification.md` | 1280 / 390 双视口验收记录 |
| `handover.md` | 交接说明 + `WORKER_DONE` 行 |
| `qa/verify-1280.png`、`qa/verify-390.png` | 双视口截图 |

## 复现

```bash
python3 build/atlas-collection-r19-benzhu/scripts/baseline.py        # 汇总旧账基线
python3 build/atlas-collection-r19-benzhu/scripts/harvest.py build/atlas-collection-r19-benzhu/sources.json   # 采候选图（含 sources2/3.json）
python3 build/atlas-collection-r19-benzhu/scripts/build_dataset.py   # 出 evidence/dedup/image-delta/review
python3 build/atlas-collection-r19-benzhu/scripts/build_tables.py    # 出 sources/literature/search-log
python3 build/atlas-collection-r19-benzhu/scripts/build_report.py    # 出单文件离线报告
```

按 r13 惯例：`docs/` 只入库台账、文档与双视口截图；原图（逐图 1:1，未改动、未裁切）留在 `build/atlas-collection-r19-benzhu/included/`，与 `evidence.csv` 的 `local_file` 同路径，不入库。`build/` 已在 `.gitignore` 内。
