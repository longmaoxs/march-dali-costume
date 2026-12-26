# 双视口验收（1280 / 390）

验收对象：`report/index.html`（袖结构复核页）。数据源为本目录 `sleeve-parts.csv`、`nomenclature.csv`、`ranges.csv`、`photo-segments.csv`、`rule.md`、`stats.json`。

## 方法

- **1280**：`Google Chrome --headless=new --window-size=1280,9000 --hide-scrollbars --force-device-scale-factor=1 --virtual-time-budget=3000 --screenshot`，再按背景色 `#faf8f4` 自下而上逐行扫描取最后一个非背景行 ＋40 px 收边，得 `verification-1280.png`（**1280×4552**）。
- **390**：Chrome headless 对 `--window-size=390` 会强制更大的最小布局宽度（实测布局宽约 480），直接截会得到「假 390」并**右侧被切**（本轮首次直截即如此，文字在右缘截断）。故用 `_wrap390.html` 以 `<iframe width:390px>` 包裹同一页，`onload` 时把 iframe 高度设为内部 `scrollHeight`，窗口 390×30000、加 `--allow-file-access-from-files`（否则 `file://` 子文档不可读），截后按品红底 `#ff00ff` 定位内容边界裁切，得 `verification-390.png`（**390×15742**）。

## 结果

| 视口 | 尺寸 | 状态 | 检查项 |
| --- | --- | --- | --- |
| 1280 | 1280×4552 | 通过 | KPI 八卡一行自适应；4 张表均 `colgroup` 百分比列宽 ＋ `table-layout:fixed`，无横向溢出、无单元格截断；长句格内换行；编号列、引文块、注记块正常 |
| 390 | 390×15742 | 通过 | KPI 折两列不溢出；4 张表**转为卡片式**（`thead` 隐藏、`tr` 成块、`td` 前置字段名），无横向溢出、无右侧截断、无内容被裁；结论列表与末屏完整可读 |

## 修过的问题

1. **390 首次直截被切**：`--window-size=390` 被 Chrome 顶到约 480 布局宽，右侧文字截断。改用 iframe 取真实 390 CSS 视口。
2. **390 表格横向溢出**：首版沿用 1280 的 `table{min-width:820px}` ＋ `.scroll{overflow-x:auto}`，静态截图里右侧列被容器切掉、不可读。改为 `≤520px` 断点下作卡片式排布。
3. **卡片式首版每格只剩 1 个字符宽**：`table-layout:fixed` 的 `colgroup` 宽度仍在约束块级 `tr/td`。补 `table/tbody/tr/td{display:block}` ＋ `colgroup,col{display:none}` 后恢复。
4. **390 高度估错**：卡片化后页面从 ~6.2k 增至 ~15.7k，首轮窗口 16000／26000／45000 均撞底。最终以 30000 窗口 ＋ 品红边界扫描取得真实内容高度 15741 px。

## 未做的

- 未做真机移动浏览器验收（仅 Chrome headless 双视口）。
- 未做打印样式（内部研究留档）。
- 未在 390 下逐屏滚动截图（只验整体包围盒与首末屏）。
- 复核页**不嵌图**：所引影像为媒体转载或库内 internal-only 图，只以路径与逐帧计数入表，避免把不可分发图放进可分享的 HTML。
