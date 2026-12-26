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

---

# 追加验收：ERRATA 轮（2026-12-26）

验收对象：`report/errata.html`（口径勘误复核页），数据源为 `ERRATA.md`、`impact.csv`、`changed-cells.csv`、`layers.csv`（仅 `note` 列追加标记）。

## 方法

- **1280**：`Google Chrome --headless=new --window-size=1280,9000 --hide-scrollbars --force-device-scale-factor=1 --screenshot`，再按背景色 `#faf8f4` 逐行扫描裁掉底部空白，得 `verification-errata-1280.png`（**1280×4650**）。
- **390**：Chrome headless 对 `--window-size=390` 仍会强制更大的最小布局宽度，故用 `_wrap_errata390.html` 以 `width:390px` 的 `<iframe>` 包裹同一页面，`onload` 回填 iframe 高度为内部 `scrollHeight`，窗口取 390×14000 并加 `--allow-file-access-from-files`；截后按品红底 `#ff00ff` 与页面底色双条件定位内容边界裁切，得 `verification-errata-390.png`（**390×13825**）。

## 结果

| 视口 | 状态 | 检查项 |
| --- | --- | --- |
| 1280×4650 | 通过 | KPI 六卡一行自适应；总则表、3 张勘误元信息表、3 张影响面表、改动登记表、重算表均 `colgroup` 百分比列宽＋`table-layout:fixed`，无横向溢出、无单元格截断；长句（影响面「连带影响」列）在格内换行；页高从首版的溢出状态收敛到 4650 |
| 390×13825 | 通过 | KPI 折为两列不溢出；**表格改为卡片式堆叠**（`thead` 隐藏、每行成卡、`td:before` 显示列名），无横向滚动、页面无横向溢出；勘误元信息、影响面 24 行、改动登记 2 行、重算 6 行在 390 下逐条可读 |

## 修过的问题

1. **390 首版表格被压成“两列可见＋大量空白”**：沿用上一轮 `.scroll`＋`min-width:760px` 的做法，在 390 下只能看到前两列，且第 4／5 列的长文本把行高撑到数百像素，读起来像空表。改为 `class="stack"` 卡片堆叠：≤640px 时隐藏表头、每行独立成卡、每格前置列名（`data-l`），彻底去掉横向滚动。
2. **390 首版裁切失败（图高 16000）**：判背景的谓词把品红底当成内容，扫描到底部就停不住。改为“品红 `#ff00ff` 或页面底色 `#faf8f4` 都算背景”后，正确裁到 13825。
3. **1280 首版行高失控**：影响面表 5 列等分导致「位置」列文字挤成多行。改为按内容配比给列宽（26/26/11/17/20）。

## 未做的

- 未做真机移动浏览器验收（仅 Chrome headless 双视口）。
- 未做打印样式。
- 复核页不嵌图：本轮不采集、不新增任何图片（净新幅数 0）。
- 未重算 `stats.json`／`layer-matrix.csv`：按“只增不改”保留上一轮快照，重算口径只写在 `ERRATA.md` §三，供引用者对照。
