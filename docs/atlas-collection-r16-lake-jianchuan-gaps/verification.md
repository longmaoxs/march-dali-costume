# 验收记录：1280 / 390 双视口

对象：`build/atlas-collection-r16-lake-jianchuan-gaps/offline-report/index.html`（离线报告，单文件 + 本地缩图）。

## 方法

Chrome（`/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`）headless 截图：

- 1280：`--window-size=1280,1400 --force-device-scale-factor=1`
- 390：headless 对窄窗口有最小宽度限制，直接 `--window-size=390` 时 CSS 视口仍偏宽、媒体查询不触发，因此用 `verification/qa-frame390.html` 以 390px 宽 iframe 承载报告再截图，等价于 390 CSS 视口渲染。

```bash
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
B=build/atlas-collection-r16-lake-jianchuan-gaps
"$CH" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=1280,1400 --screenshot=$B/qa-1280.png --virtual-time-budget=4000 \
  "file://$PWD/$B/offline-report/index.html"
"$CH" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=400,5300 --screenshot=$B/shot-390-raw.png --virtual-time-budget=6000 \
  "file://$PWD/$B/qa-frame390.html"
```

截图留档：`verification/qa-1280.png`、`verification/qa-390-a.png`（上半：统计卡＋填上的格＋补充/对照/未注表）、`verification/qa-390-b.png`（下半：仍为 0 的格与原因）。

## 检查项与结论

| 检查项 | 1280 | 390 |
| --- | --- | --- |
| 页面级横向滚动 | 无 | 无（页面宽度锁定在 390，无溢出裁剪） |
| 标题与副标题换行 | 单行 | 两行，不裁字 |
| 统计卡布局 | 6 卡一行 | 2 列 3 行，数字与标签完整 |
| 表头与列宽 | gap/村/场合/净新/记录 五列舒展，长文案不挤 | 窄屏下 gap 52px、村 84px、场合 74px、净新 52px 定宽，记录列自动折行 |
| 长记录号串（R16-001;…;R16-013） | 单行跨列 | 在单元格内 `overflow-wrap:anywhere` 折行，不撑破表格 |
| 说明/原因长段文字 | 完整显示 | 完整显示，逐字折行 |
| 图片网格 | 多列缩图 + 元数据 | 媒体查询降为单列 |
| 内容完整性 | 45 净新、7 填格、37 零格、A10/B19/C16 全部呈现 | 同左 |

修的两个渲染问题：

1. 表格 `width:100%` 时被最小内容宽度撑开，页面横向溢出 → 改 `table-layout:fixed`。
2. 窄屏媒体查询（max-width:420px）下 `.tbl` 包裹 + 定宽 `th` + `overflow-wrap:anywhere`，才让五列表格在 390 宽内自洽。

## 数据一致性复核（与截图同批）

- `evidence.csv` 45 行 × 43 列；`image-delta.csv` 45 行，`net_new=yes` 45，`strict_delta` 合计 0，`publishable_delta` 合计 0。
- `dedup.csv` 49 行 = 45 净新 + 4 判旧（c14/d01/u07/u08）。
- `gap-fill-report.csv` 55 行 = 40 个 p1_zero + 4 个 p2_deep + 11 行 supplement/control_village/unattributed；`net_new_added` 合计 45，与 evidence 行数一致。
- 填充格：p1_zero 中 `status=net_new` 3 格、`still_zero` 37 格；p2_deep 4 格全部 net_new。
- `offline-qa.json`：`{"admitted":45,"filled_cells":7,"zero_cells":37,"viewports":["1280","390"]}`，与表内数字一致。

结论：双视口通过，无横向溢出、无截断内容，数字与 CSV 逐项对得上。
