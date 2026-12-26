# 双视口验收（1280 / 390）

验收对象：`report/index.html`（层数专项复核页），数据源为本目录四张 CSV 与 `stats.json`。

## 方法

- **1280**：`Google Chrome --headless=new --window-size=1280,6400 --screenshot`，再按内容包围盒裁掉底部空白，得 `verification-1280.png`（1280×5052）。
- **390**：Chrome headless 对 `--window-size=390` 会强制一个更大的最小布局宽度（实测布局宽约 480，直接截会右侧被切），故以 `width:390px` 的 `<iframe>` 包裹同一页面，在 400 宽窗口内取得真实 390 CSS 视口，再裁到内容高度，得 `verification-390.png`（390×5620）。

## 结果

| 视口 | 状态 | 检查项 |
| --- | --- | --- |
| 1280×5052 | 通过 | KPI 六卡一行自适应；5 张表均 100% 宽、`table-layout:fixed` 不溢出；长句在单元格内换行不截断；标题层级、引文块正常 |
| 390×5620 | 通过 | KPI 两列折行不溢出；表格改为容器内横向滚动（`.scroll`，表体 `min-width:760px`），页面本身无横向溢出（`overflow-x:hidden`）；引文与脚注在 390 下完整可读 |

## 修过的问题

1. **390 首版右侧被切**：KPI 文案（`可数指标记录（counts.csv）`）与 7 列表格在 390 下撑破页面。原因一是 Chrome headless 的最小布局宽度，二是表格 `table-layout:fixed` 无滚动容器。改为 iframe 取真视口 + 每张表包 `.scroll`（移动端表体 `min-width:760px` 横向滚动），并给 `body` 加 `overflow-x:hidden`、KPI 文案加 `overflow-wrap:anywhere` 后复验通过。
2. **底部大块空白**：headless 固定窗口高度导致长白边。改为截图后按内容包围盒裁切（Pillow），两张验收图均为实际内容高度。

## 未做的

- 未做真机移动浏览器验收（仅 Chrome headless 双视口）。
- 未做打印样式（内部研究留档，不产印刷稿）。
- 未在 390 下逐表横向滚动的每一屏截图（只验首屏与整体包围盒）。
