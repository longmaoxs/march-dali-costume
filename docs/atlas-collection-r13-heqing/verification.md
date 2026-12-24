# 验收记录 · atlas-collection-r13-heqing

验收对象：`build/atlas-collection-r13-heqing/report/atlas-collection-r13-heqing.html`（单文件离线报告）与 `docs/atlas-collection-r13-heqing/` 七张台账。
验收日 2026-12-24。所有截图与验收页均在 Git 忽略目录内。

## 1. 断网方式

Chrome headless 一律加 `--host-resolver-rules="MAP * 0.0.0.0"`，将全部域名解析到 0.0.0.0，等同断网；报告本身不含任何外链，断网渲染结果与联网一致。

```sh
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CH" --headless=new --disable-gpu --hide-scrollbars \
  --host-resolver-rules="MAP * 0.0.0.0" \
  --window-size=1340,26000 --screenshot=full-1280.png \
  --virtual-time-budget=25000 "file://…/report/qa/vp-1280-full.html"
```

## 2. 双视口办法（为什么不能直接 `--window-size=390`）

实测节选（`390,400` 与 `780,400` + `--force-device-scale-factor=2` 均试过）：

- Chrome headless（新旧两种）**窗口宽度被强制最小 500 CSS px**，`--window-size=390,400` 实际 `client=500 / scroll=500`（探针红条可见），截图仍为 500 宽；
- `--force-device-scale-factor=2` 只放大位图，不改 CSS 视口。

因此真 390 CSS 视口改为 **外层 harness 页内嵌 iframe**：

- `report/qa/vp-390-full.html`：`<iframe width="390" height="42000">`，外层窗口 500 宽；
- `report/qa/vp-1280-full.html`：`<iframe width="1280" height="26000">`，外层窗口 1340 宽；
- 首屏单帧：`report/qa/viewport-390.html` / `viewport-1280.html`。

iframe 内的 390 就是真实 CSS 视口，媒体查询、卡片栅格、表格断点全部按 390 生效。

## 3. 截图与目视结论

| 文件 | 尺寸 | 结论 |
|---|---|---|
| `report/qa/full-390-tall.png` | 500×42000（正文 0–32,407） | 通过：卡片单列、无横向溢出、表格不裁切、图完整 |
| `report/qa/full-1280.png` | 1340×26000（正文 0–14,395） | 通过：图版卡片三列、表格列宽正常、页脚完整 |
| `report/qa/offline-390.png` | 500×2900 | 首屏通过：KPI 两列、结论、镇村表 |
| `report/qa/offline-1280.png` | 1340×2900 | 首屏通过：KPI 四列、结论、镇村表 |

横向溢出判定法：在 390 图上取正文区域内所有行，统计暗像素（亮度 <90）的 x 范围 → **67–432**，完全落在 iframe 的 55–445 之内，说明页面级无横向溢出（灰边 102 亮度已从阈值中排除）。1280 图上暗像素范围 40–1300，落在 iframe 内部。

目视核对到的区块（390 与 1280 各看一遍）：首屏 KPI（24 / 0 / 13 / 5-9）、结论先行、镇村覆盖表、零覆盖清单、场合分布表、图版按镇村分组（金墩 8、草海 11、县城+未定位 5）、排除清单（4 个 details 分组）、文献 16 行、来源 13 行、检索日志 33 行、页脚口径说明。

## 4. 本轮修掉的三处版式缺陷

1. **表头与工具名断行**：日志表 `返回`/`采用` 表头曾被拆成两行，`general_search` 在 `_` 处断成 `general_sea` / `rch`。修法：`th{white-space:nowrap}`、工具列 `td.tool{white-space:nowrap}`、数字列 `td.n{white-space:nowrap}`。
2. **来源表表头拆字**：`净新`、`strict` 两列被挤成"净 新""stri ct"。修法同上（表头 nowrap），列随内容自然撑宽。
3. **390 下六列表被压成一字一行**：日志/来源两条六列表在 390 里把"判定"列压成每行 1–2 字，正文高度被拉到 4 万 px 以上。修法：≤560px 时日志表隐藏"返回/采用"两列、来源表隐藏"strict"列（这两列信息在 notes 内已有文字），390 下变成 4 列 / 5 列自然宽度。修后 390 正文高度 32,407 px，日志行可整行读通。

## 5. 单文件离线自洽核验

对生成物做字符串级检查（`build/atlas-collection-r13-heqing/report/atlas-collection-r13-heqing.html`）：

- 体积 1,687 KB；
- `src="http…"` 出现次数 **0**；`href="http…"` **0**；`url(` **0**；`@import` **0**；`<script` **0**；
- `<img` 共 **24** 个，全部 `src="data:image/jpeg;base64,…"`，即 24 条净新逐图内嵌，无缺图；
- 全文 `http` 字样共 17 处，全部为日志/来源表里的**纯文本 URL**（不可点击、不发起请求），不构成外链。

## 6. 七表交叉一致性（程序化核验结果）

| 核验项 | 期望 | 实测 | 结论 |
|---|---|---|---|
| evidence.csv | 净新记录行 | 24 行 × 42 列 | 一致 |
| image-delta.csv | 与 evidence 一一对应 | 24 行 × 20 列 | 一致 |
| review.csv | 与 evidence 一一对应 | 24 行 × 17 列 | 一致 |
| dedup.csv | include 24 + exclude 92 | 116 行 × 18 列；include 24 / exclude 92 | 一致 |
| 排除分项 | — | no-dress 63 + scope 22 + dup 6 + dup-misattrib 1 = 92 | 自洽 |
| sources.csv | net_new_images 求和 = 净新 | 13 行；求和 24；strict=yes 8 族（4+5+7+3+1+2+1+1） | 一致 |
| sources 可发布 | 全 0 | `publishable` 13/13 为 "0（授权未获）" | 一致 |
| evidence 可发布 | 全 0 | `publishable_delta` 24/24 为 "no（授权未获/未声明许可）" | 一致 |
| evidence strict | 全 yes | 24/24 `yes` | 一致 |
| branch 求和 | = 24 | caohai 11 + jindun 8 + countytown 3 + unlocated 2 = 24 | 一致 |
| literature.csv | — | 16 行 × 14 列 | — |
| search-log.csv | — | 33 行 × 8 列（general_search 14 + direct_fetch 17 + local_scan 1 + local_check 1） | 自洽 |

注：早前口头汇总里的"排除 93 幅"是口算多计 1 幅；以 `dedup.csv` 为准为 **92**，报告与表格已按 92 输出。

## 7. 图片与仓库卫生

- 原始图 117 张，位于 `build/atlas-collection-r13-heqing/images/originals/`，`git check-ignore -v` 命中 `.gitignore:1:build/`，未入库、未推送。
- `docs/atlas-collection-r13-heqing/` 在 `git status` 中为未跟踪新增目录（`?? docs/atlas-collection-r13-heqing/`），本轮未提交、未推送。
- 全程未登录任何站点、未绕反爬/付费墙、未联系机构或个人。

## 8. 已知局限（如实标注，不修饰）

- 搜狐原图懒加载加密（101 个 `img` 的 src 为加密串），改用检索索引代理副本 5 幅，尺寸 1080×720，**非原始大图**；这 5 幅全部属夸萼/白依人一族，已判 `exclude-scope`（六合口径），**未进入 24 幅净新**。
- 多数页面无逐图图注，`caption` 字段统一写"原文无逐图图注＋正文原句"，不臆造题注。
- 昆明信息港临展页图文错位：甸南条目配图实为宾川白族新娘服（与旧库 `photos/binchuan/p01-bride-full.jpg` dHash=1），已判 `exclude-dup-misattrib`，其文字另入 literature。
- 马耳山、草海湿地耍海节无服饰主体图，按 0 记；如项目要"场合旁证单列表"，需另行口径（见 `handover.md`）。
