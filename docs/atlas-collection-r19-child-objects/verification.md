# 验收记录 · r19 白族儿童档（童帽／背被／育儿器物）

验收日期 2026-12-25。执行环境：本机 macOS，Chrome headless 渲染报告并截图。

## 1. 数据完整性

| 表 | 行数 | 列数 | 畸形行 |
| --- | --- | --- | --- |
| evidence.csv | 8 | 51 | 0 |
| dedup.csv | 63 | 10 | 0 |
| coverage.csv | 16 | 7 | 0 |
| gap-fill-report.csv | 11 | 6 | 0 |
| sources.csv | 12 | 10 | 0 |
| search-log.csv | 30 | 6 | 0 |
| literature.csv | 10 | 5 | 0 |
| text-passages.csv | 10 | 5 | 0 |
| review.csv | 8 | 12 | 0 |
| image-delta.csv | 8 | 15 | 0 |

- 8 帧 `local_path` 全部可达（缓存目录 `evidence/cache/atlas-collection-r19-child-objects/images/originals/`）
- 8 帧 `report/thumbs/*.jpg` 全部存在，长边均 ≤ 900 px
- 8 帧 `strict_delta` 与 `publishable_delta` 全为 0；`status` 全为 `internal-only`
- `evidence_grade` 分布：A 0 / B 4 / C 4
- 最小边检查：最小者为 R19C-004 的 477×495（477 ≥ 400，合格）；被剔除的 F04-03 为 398×460（未达 400，见 gap G06）

## 2. 双视口验收

| 项 | 1280 视口 | 390 视口 |
| --- | --- | --- |
| 渲染方式 | `index.html` 直接在 1280×2400 窗口渲染 | `_v390.html`（iframe 定宽 390）渲染后裁切至 390 宽 |
| 横向溢出 | 无（版心 1180 px，两侧留白 50 px） | 无（`scrollWidth = clientWidth = 390`，脚本实测） |
| 表格 | 六列表格完整显示，数值列右对齐／定宽 | 表格转为逐行卡片，每格带字段名（`data-l`），无横向滚动 |
| 标题 | 单行 | 折行不截断 |
| 图片 | 双列网格 | 单列，宽度撑满版心 |
| 截图 | `acceptance/v1280-top.png`（顶部）、`acceptance/v1280-tables.png`（覆盖矩阵起） | `acceptance/v390-top.png`（顶部）、`acceptance/v390-tables.png`（覆盖矩阵起） |

> 说明：Chrome headless 的视口最小宽度为 500 px，直接把窗口设为 390 会被放大到 500 再裁切，导致右侧截断。故 390 视口统一用 `_v390.html` 的定宽 iframe 渲染，再裁切到 390 px，媒体断点（≤900 px）由此正常生效。溢出检测用脚本注入方式读取 iframe 内 `documentElement.scrollWidth`，结果为 390 = 390。

## 3. 截图索引

| 文件 | 内容 |
| --- | --- |
| `report/acceptance/v1280-top.png` | 1280 视口首屏：标题区、口径条、01 结论、02 形制台账（表格）起、03 逐帧卡片 |
| `report/acceptance/v1280-tables.png` | 1280 视口：04 覆盖矩阵、05 缺口、06 来源族三张表 |
| `report/acceptance/v390-top.png` | 390 视口首屏：标题区、口径条、01 结论、02 形制台账（卡片化表格） |
| `report/acceptance/v390-tables.png` | 390 视口：04 覆盖矩阵卡片化呈现（逐项带字段名） |

## 4. 口径复核

- [x] `strict` = 0（恒为 0，未计入任何幅）
- [x] `publishable` = 0（8 帧全部 media-copyright / internal-only）
- [x] 只用 `evidence_grade`（A/B/C）
- [x] 只计净新（与 18,415 sha256 / 15,227 dHash 基线比对，无命中）
- [x] 缺失字段写「未注」，未推断年龄与族属；器物类 `age_band` 统一记「未注（器物）」
- [x] 未推送、未联系任何机构或个人、未登录任何站点、未绕过任何付费墙或反爬
- [x] Commons／维基不可达一事如实记入 README 与 search-log（未以境内图冒充 CC/PD）

## 5. 已知瑕疵（如实记录，不修）

1. 三幅展柜童帽（R19C-001/002/003）无馆藏号与尺寸，族属依文章题旨而非逐帧著录；已在 `limits` 与 `grade_basis` 双处标明。
2. R19C-002 右件（凤凰帽/凤尾帽）定名存疑，未单独立目，仅在左件帧内并列记录。
3. R19C-008 人物姓名空缺（原文只称「一位……奶奶」），只作场合与器物陈列证据。
4. 布扎类两帧（R19C-007/008）为 2026 年今制实录，非历史实物。
5. 报告中「童帽五型」是任务书给定的立目框架，本轮实证只支撑三型（鱼尾帽、银饰帽、虎头帽）＋一型存疑（凤凰帽），和尚帽与狗头帽**零证据**——这一点在报告正文与 gap 表中均以显著方式标出，未以近似器物顶替。
