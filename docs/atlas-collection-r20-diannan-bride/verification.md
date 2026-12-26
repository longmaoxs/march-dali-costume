# 双视口验收（1280 / 390）

验收对象：`report/index.html`（图文复核页），图源为 `frames/` 下 11 幅入册图。

## 方法

- 1280：`Google Chrome --headless=new --window-size=1280,3400 --screenshot=verification-1280.png file://…/report/index.html`
- 390：Chrome headless 在小窗下会强制最小窗口宽度（实测布局宽度 > 390），故以 390px `<iframe>` 包裹同一页面取得真实 390 CSS 视口，再按 390 裁切为 `verification-390.png`。

## 结果

| 视口 | 状态 | 检查项 |
| --- | --- | --- |
| 1280×3400 | 通过 | 卡片四列网格；图片 `object-fit:cover` 不变形；表格 5 列不溢出；标题层级正常 |
| 390×5200 | 通过 | 卡片单列（`minmax(0,1fr)`，已修掉 `1fr` 的最小内容宽度导致的横向溢出）；长句在卡内换行不截断；KPI 两列折行；表格横向滚动 |

## 修过的问题

1. 390 视口首版出现卡片文字右侧被截断：`.grid` 在媒体查询里写成 `1fr`，其最小内容宽度把网格撑宽。改为 `minmax(0,1fr)` 并给 `.card` 加 `min-width:0`、`figcaption` 加 `overflow-wrap:anywhere` 后复验通过。
2. 375/390 下表格列宽不均：改 `table-layout:fixed` + `overflow-wrap:anywhere`。

## 未做的

- 未做真机移动浏览器验收（仅 Chrome headless 双视口）。
- 未做打印样式（本表为内部研究留档，不产出印刷稿）。
