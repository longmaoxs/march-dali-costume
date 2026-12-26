# 双视口验收（1280 / 390）

验收对象：`report/index.html`（冲突复核页），数据源为本目录 `conflict-file.csv`、`photo-layers.csv`、`quotes-raw.md`、`verdict.md`、`stats.json`。

## 方法

- **1280**：`Google Chrome --headless=new --window-size=1280,9000 --hide-scrollbars --force-device-scale-factor=1 --screenshot`，再按内容包围盒裁掉底部空白（用背景色 `#faf8f4` 逐行扫描，取最后一个非背景行＋40px），得 `verification-1280.png`（**1280×4627**）。
- **390**：Chrome headless 对 `--window-size=390` 会强制更大的最小布局宽度，故用 `_wrap390.html` 以 `<iframe width:390px>` 包裹同一页面，`onload` 时把 iframe 高度设为内部 `scrollHeight`，窗口取 390×14000、加 `--allow-file-access-from-files`（否则 `file://` 子文档不可读），截后按品红底 `#ff00ff` 定位内容边界裁切，得 `verification-390.png`（**390×6900**）。

## 结果

| 视口 | 状态 | 检查项 |
| --- | --- | --- |
| 1280×4627 | 通过 | KPI 八卡一行自适应；3 张表均设 `colgroup` 百分比列宽、`table-layout:fixed`，无横向溢出、无单元格截断；长句在格内换行；层级、引文块、注记块正常 |
| 390×6900 | 通过 | KPI 折为两列不溢出；3 张表在 `.scroll` 容器内横向滚动（表体 `min-width:820px`），**页面本身无横向溢出**（`body{overflow-x:hidden}`）；结论块、读图注记、缺口清单在 390 下完整可读 |

## 修过的问题

1. **1280 首版表格列太窄、行高失控**：6 张窄列挤在等分宽度里，`依据` 列被压成 5 行。改为按列内容配比给 `colgroup` 百分比（如记录表 `7/11/5/5/9/7/20/36`），行高回落，1280 全页高度从 4200+ 降到 4627 以内（原为超长表）。
2. **390 首版直接截 `--window-size=390`**：Chrome 把布局宽度顶到约 480，右侧被切。改为 iframe 取真实 390 CSS 视口。
3. **iframe 首版高度不生效**：`onload` 里读 `scrollHeight` 前 iframe 已被撑到 12000，读到的是自身高度；改为初始 `height:100px`，再回填。
4. **`file://` 子文档跨域被拦**：`onload` 抛错、iframe 停在 100px；加 `--allow-file-access-from-files` 后正常。
5. **裁切误判**：390 首版按 `#faf8f4` 找边界，被 iframe 外层白底误导；改用品红底定位。

## 未做的

- 未做真机移动浏览器验收（仅 Chrome headless 双视口）。
- 未做打印样式（内部研究留档）。
- 未在 390 下逐屏滚动截图（只验首屏、整体包围盒与末屏）。
- 复核页**不嵌图**：13 帧影像为媒体转载（internal-only），只以路径与逐帧计数入表，避免把不可分发图放进可分享的 HTML。
