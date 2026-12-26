# 验收记录 · r20-silver

日期：2026-12-26
报告：`docs/atlas-collection-r20-silver/report.html`
截图：`evidence/cache/atlas-collection-r20-silver/shots/`（缓存目录，不入库）

## 1. 双视口实拍

| 视口 | 命令要点 | 结果 | 存证 |
|---|---|---|---|
| 1280×2400 | Chrome headless，`--window-size=1280,2400`，直开 report.html | 表格正常横排，宽表在 `.tw` 内无溢出；影像三列 | `shots/r1280.png`（575 551 B） |
| 390×1600 | 因 macOS Chrome 窗口有最小宽度，390 直开会被裁成「宽版左半幅」，改用 iframe 载体（`shots/qa_scroll.html`）把布局视口锁在 390 | 表格转卡片、图片单列、页头/警示框/原文块全部在卡片内换行 | `shots/r390c.png`、`s30000.png`、`s93000.png` |

判据：`shots/qa_scroll.html` 载入 report.html 后读取
`documentElement.scrollWidth / scrollHeight`，得到 **W=390 / H=97582**。
W 等于视口宽，说明 390 下无横向溢出（若有溢出，W 会大于 390）。

## 2. 逐段抽查（390）

- 页头 + 两条口径警示：无截断（`r390c.png` 顶部）。
- 佩饰卡（A01–A04、A17–A21、A22–A26）：`data-label` 逐项显示，原文引块不撑破卡片（`s30000.png` 前后）。
- 影像区：11 幅单列，图注 4 行内换行正常（`s30000.png`）。
- 工艺区 T1 组：步骤号、环节、做法、原文分层清楚（`s30000.png`）。
- 来源清单（S17–S21）：长 URL 在卡片内换行，未出现横向滚动（`s93000.png`）。

## 3. 数据自检

| 项 | 期望 | 实测 |
|---|---|---|
| accessories 行数 | — | 42 |
| craft-steps 行数 | — | 36 |
| wear-rules 行数 | — | 18 |
| regions 行数 | — | 13（含 1 条兰坪对照） |
| texts 行数 | — | 43 |
| sources 行数 | — | 27 |
| evidence / dedup / image-delta | 三者同数 | 11 / 11 / 11 |
| 影像净新 | — | 11 |
| 最小 dHash 距离 | >6 才计净新 | 8 |
| SHA 命中 v2b 或 textile | 0 才算净新 | 0 |
| 轮内 dHash 同值 | 需目视排除 | SV07 与 SV08 同为 4d4d4d4d4d4d4d4d，目视确认为两件不同器物（蝴蝶形珐琅链 / 圆形太阳纹牌），SHA 不同，见 review.csv V06 |
| strict / publishable | 一律 0 | 0 / 0 |
| evidence_grade 取值 | 仅 A、B | A 105、B 47，无第三值 |

## 4. 引用一致性

- `texts.csv` 每条 `quote_original` 均为抓取正文的原样片段（已逐条比对存档 txt/html）。
- `accessories.csv`、`craft-steps.csv`、`wear-rules.csv`、`regions.csv` 的引文均可在 `texts.csv` 找到同源同段。
- 凡本表加了判断而未在原文出现的，一律在 `note` 内标「（判读）」。
- 逐条 `source_id` 均存在于 `sources.csv`（27 条），无悬空引用。

## 5. 未通过项

无。已知限制（非缺陷，已在 review.csv 记录）：
S01 名录页本轮 502，正文以 S02 代；S08 PDF 退化为 HTML 占位；S11、S12、S19、S24、S27 取文于检索快照；
上述五类均记 B 级并在 `sources.csv` 写明取文方式。
