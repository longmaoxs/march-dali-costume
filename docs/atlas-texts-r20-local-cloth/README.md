# atlas-texts-r20-local-cloth · 本地口径（大理自己的数）

大理白族服饰图鉴 · 文本证据线 · R20 第二批 · 2026-12-26

上一批 `atlas-texts-r20-yardage` 在幅面折算路上留了一个刺眼的空格：五个套型的本地列全是 0。本目录专攻这个空格——**只找大理自己的数**，不拿全省、全国的数充本地。

## 一句话结论

**大理本地没有任何一条「一套衣服用几尺布」的原文。清零。** 本地拿得到的是另外四件事：一匹多长、一人一年几尺票、一年产多少布、谁在缝。

## 文件

| 文件 | 内容 | 行数 | 净新 |
|---|---|---|---|
| `local-cloth.csv` | 本地成衣用料：六个套型逐条判零 | 7 | 0（全部与 r20-yardage 重合） |
| `quota.csv` | 本地布票定量原文＋两条省级对照 | 8 | 2 |
| `sales-series.csv` | 全州 1952—2000 布产量序列＋2000—2017 断面 | 56 | 56 |
| `cloth-prices.csv` | 土布匹长规格、入口机织布价、扎染加工费 | 9 | 6 |
| `tailors.csv` | 周城缝纫业七段变化、个体裁缝、服装厂 | 11 | 9 |
| `sources.csv` | 17 条来源台账（含等级、定位、用途） | 17 | — |
| `report.md` | 分析报告：清零的证据链与四个本地数 | — | — |
| `verification.md` | 验收记录（表格自检／双视口／链接） | — | — |
| `handover.md` | 交接：已完成、未完成、下一步线索 | — | — |
| `make_tables.py` | 唯一数据源，生成全部 CSV 与 `verify/report.html` | — | — |
| `verify/` | `check.py`、`report.html`、双视口截图、`tables.json` | — | — |

**净新合计 73 条**（按 `dup_of` 列去重后；`local-cloth.csv` 7 条全部与前批重合，计 0）。strict 与 publishable 一律 0，只用 `evidence_grade`（A／B／C）。

## 列说明（关键几列）

- `is_local`：`yes` 才进本地列；`no`＝省域或全国，`partial`＝省域规格但含大理样本。
- `evidence_grade`：A＝同期调查／官方统计／村志原稿；B＝志书转引或媒体转载志书；C＝口述、回忆、UGC、工商登记转载。
- `dup_of`：与本项目既有目录重复时，写明对方编号。**本目录不重复计数**。
- `local-cloth.csv` 的 `local_original`：只有同时给出「某套本地服装」与「用布尺数」才记数；只有加工费、部件厘米尺寸、匹长，一律记 0。

## 三条硬答案

1. **本地一套用料原文：0 条。** 六个套型（日常女装、新娘装、男装、孝服、童装、全套民族服装）本地全零。
2. **本地定量：2 条，但都是口述。** 周城 1970 年前后每人 4 尺；大理（作者所居城镇）最困难时 1.7 尺、最多 1 丈 7 尺。志书级定量数字 0 条。
3. **本地销量序列：0 条。** 拿到的是**产量**（1952—2000 全序列，49 个年份）。销量表在州志商业志／供销社志里，本机取不到，已在 report 写明。

## 复现

```sh
python3 make_tables.py all          # 六个 CSV + verify/report.html
python3 verify/check.py tables      # 结构、来源引用、清零计数 → verify/tables.json
python3 verify/check.py links       # 链接复测 → verify/linkcheck.csv
python3 verify/check.py shots       # 1280×900 / 390×844 截图 → verify/viewport.json
```

## 边界

不推送、不联系机构、不登录、不绕墙、不买书。所有原文均来自公开网页、政府网站公开 PDF、维基共享资源上的公有领域扫描件。扫描件无文本层者，用 macOS Vision 在本机 OCR 后逐页目视校对；目视与 OCR 不一致时以目视为准，并在 `locator` 里写清「书页 = PDF 页 − N」。
