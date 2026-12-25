# 验收记录 · r19-benzhu

验收对象：`build/atlas-collection-r19-benzhu/report/index.html`（单文件离线报告，5.2 MB，38 幅图全部内联为 data URI，无任何外链资源请求）。
截图存证：`qa/verify-1280.png`（1280×1500）、`qa/verify-390.png`（390×1500）。

## 离线

- 报告内 `<img>` 全部为 `data:image/jpeg;base64,...`；`<style>` 内联；无 `@import`、无 CDN、无字体外链。
- 页面里只有 `<a href>` 指向原始报道（不自动请求，断网不影响渲染）。
- 断网渲染方式：`file://` 直接打开，Chrome 无网络也正常出图。

## 1280 视口

`Chrome --headless=new --window-size=1280,1500 --screenshot`

| 检查项 | 结果 |
|---|---|
| 无横向滚动 | 通过（内容宽 1096 ≤ 1280-2×22） |
| 标题／KPI／口径条单行不折 | 通过 |
| 卡片图按容器宽度自适应、不变形 | 通过（长边缩到 900，`max-width:100%`） |
| 图注／视角・部位／去重／来源／权利五行齐全 | 通过 |
| 字号可读（正文 15 / 说明 12–13.5） | 通过 |

## 390 视口

macOS 上 Chrome 无头窗口有 ~500 CSS px 的最小宽度，直接 `--window-size=390` 会把内容按 500 排版后裁到 390（表现为右侧文字被切）。因此改为把报告装进 390 px 宽的 iframe，以 `--force-device-scale-factor=2 --window-size=640` 出图后按 390 CSS px 精确裁切（`qa/frame390.html`）。

页面内实测（iframe 内 `innerWidth` / `documentElement.scrollWidth` / `body.scrollWidth`）：

```
390 | 390 | 390
```

即 390 下**无横向溢出**；唯一超出 390 的元素是文献表格（`TABLE @532`），已被 `.tbl{overflow-x:auto}` 收在自身滚动容器内，不撑破页面。

| 检查项 | 结果 |
|---|---|
| 无横向滚动条、无文字被切 | 通过 |
| KPI 卡自动两列 | 通过 |
| 标题／摘要折行正常 | 通过 |
| 图注与来源 URL 正常折行（`word-break:break-all`） | 通过 |
| 触控可读性（正文 ≥13 px、说明 ≥11.5 px） | 通过 |

发现并已修的两处：文献表格未包滚动容器导致 500 宽度下溢出；`c-n` 计数徽标与标题同行时在窄屏挤压，已随标题折行处理。

## 内容一致性抽检

- 报告幅数 / 净新数与 `image-delta.csv` 汇总一致：38 / 28。
- 每张卡片 `record_id` 与 `evidence.csv` 一一对应，无孤立记录。
- `strict_delta`、`publishable_delta` 全表为 0。
