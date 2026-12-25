# 验收记录 · R18 大理南东片与渔村

验收对象：`report/atlas-collection-r18-dali-south-east.html`（离线单文件，缩略图 base64 内联，无外链资源）
生成脚本：`build_report.py`；验收脚本：`verify_viewports.py`；原始结果：`report/viewport-check.json`

## 方法

Chrome headless 不接受小于 500px 的窗口宽度（实测 `--window-size=390` 下 `innerWidth` 仍为 500），因此把报告装进指定 CSS 宽度的 iframe（390 / 1280），在父页面测量子文档：

- `documentElement.scrollWidth - innerWidth` = 横向溢出像素
- 逐个元素 `getBoundingClientRect().right > innerWidth + 1`（排除 `.scroll` 容器内的表格），检查是否有元素溢出视口
- `img.complete && naturalWidth > 0` 统计破图
- 截图：`--allow-file-access-from-files --hide-scrollbars` 下按段截图（390 分段滚动到卡片区与来源区）

## 结果（2026-12-25 实测）

| 项目 | 1280 宽 | 390 宽 |
| --- | --- | --- |
| innerWidth | 1280 | 390 |
| 文档 scrollWidth | 1280 | 390 |
| 横向溢出 | 0 px | 0 px |
| 视口外溢出元素 | 0 | 0 |
| 卡片（52 幅） | 52 | 52（单列） |
| 表格 | 3 | 3（矩阵表在 ≤430px 切换为竖排落点卡） |
| 破图 | 0 | 0 |
| 文档高度 | 14,604 px | 37,284 px |

截图：

- `report/shot-1280.png`（首屏 + 覆盖矩阵 + 逐图卡片起首）
- `report/shot-390.png`（首屏：KPI + 竖排覆盖卡）
- `report/shot-390-cards.png`（390 下逐图卡片单列排布）
- `report/shot-390-sources.png`（390 下来源族表）

## 目视检查

- 1280：覆盖矩阵 12 列完整可见，无横向滚动；卡片三列，图注、部件判读、限制分行清楚。
- 390：`@media (max-width:430px)` 生效，标题 20px、卡片单列、KPI 两列换行；覆盖矩阵改为「落点 + 总数 + 场合胶囊」竖排，无横向滚动条；长表格（来源族、文本依据）保留 `.scroll` 容器横向滚动，属预期行为，非溢出。
- 图片全部来自本地 `build/originals`，base64 内联，断网可读。

## 未做

- 未在真机 iOS Safari / Android Chrome 上复核，仅桌面 Chrome headless 双视口。
- 未做打印样式与 PDF 导出。
