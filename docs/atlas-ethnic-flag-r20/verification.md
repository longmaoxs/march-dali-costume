# 验收记录 — atlas-ethnic-flag-r20

## 1 数字一致性（逐项可复算）

| 检查 | 期望 | 实际 | 结论 |
|---|---|---|---|
| 三张标记表合计 | 42（=上游有影像帧数） | 37 + 4 + 1 = 42 | PASS |
| `image_id` 唯一 | 42 | 42 unique | PASS |
| 回写表行数 | 命中的全部账面行 | 25 | PASS |
| 回写表 `counted_now=1` | 14（13 帧，3723 占两行） | 14 | PASS |
| 回写表 `counted_after=1` | 5（ambiguous 4 + unknown 1） | 5 | PASS |
| 撤下行数 | 9 | 9 | PASS |
| 计入总数 | 2286 → 2277 | 2286 → 2277 | PASS |
| 族属未注器物 | 339 → 330 | 339 → 330 | PASS |
| 白族可用 | 1947 → 1947 | 1947 → 1947 | PASS |
| 按县变化行 | 2（海外 −7、未注 −2） | 2 | PASS |
| 矩阵变化格 | 1 格 21→14；归零 0 | 1 格 21→14；归零 0 | PASS |

## 2 判据原文逐字核（脚本比对）

三张标记表的四个 `quote_*` 字段与上游 `ethnic-audit.csv` 同名列**逐字比对**：

```
rows 42  mismatch 0     # ethnic_card_original_sv / place_card_original / c3_form_vs_bai / verdict_basis
```

42 行 × 4 字段全部与上游一致，无转写、无改写、无翻译。瑞典语原词照抄（`Hsi-o Lo-lo`、`Tai Kaw`、`annamitisk` 等）。

## 3 影像门槛

- 42 帧全部来自上游 ≥400px 门内影像（上游已逐幅核过），本轮**不复制、不分发**（CC BY-NC-ND，上游只作证据留存）。
- 因此 `report.html` 图像数 = 0，验收脚本把“出现图版”计为失败项。

## 4 双视口验收（1280 / 390）

```
1280: scrollWidth=1280 clientWidth=1280 tables=9 images=0 missing=[]
390: scrollWidth=390 clientWidth=390 tables=9 images=0 missing=[]
PASS 1280/390
```

- 无横向溢出（两视口 `scrollWidth == clientWidth`）。
- 关键数字 2286 / 2277 / 1947 / 13 / 42 / 21 均出现在页面文本中（脚本逐项查 `innerText`）。
- 宽表（标记表、回写表、风险批次表）走 `overflow-x:auto` 容器，390 下左右滑动可读完整列。
- 截图：`qc/report-1280.png`（1280×7464）、`qc/report-390.png`（390×12690）、`qc/viewports.json`。

## 5 上游未改（不删账、不改生成物）

```
$ git status --short docs/atlas-index-v5-coverage
（空）
```

`records-v5.csv`、`coverage-v5.csv`、`summary.json` 一字未改。打标只落在本目录 side-table
`ledger-flag-writeback.csv`（`counted_after` 即新账），上游 `atlas-texts-r8/docs/atlas-collection-r20-ethnic-audit/` 亦无写入。

## 6 复现

```bash
cd docs/atlas-ethnic-flag-r20
python3 build_flag.py     # 上游 → flag-*.csv + ledger-flag-writeback.csv + summary.json
python3 gen_docs.py       # net-count.md + flagging-rule.md
python3 gen_report.py     # README.md + report.html + handover.md
python3 08_viewports.py   # 1280 / 390 双视口，PASS 才算过
```

依赖：本机 `python3` + `playwright`（`channel="chrome"`）。全程只读公开数据与既有仓库文件，未联网抓取新内容。
