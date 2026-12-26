# 验收记录 · atlas-texts-r20-local-cloth

执行环境：macOS（client:1072024:3744261393102579），2026-12-26。
脚本：`verify/check.py`（tables／links／shots 三段）。

## 1. 表格自检

`python3 verify/check.py tables` → `verify/tables.json`

```json
{
  "sources": 17,
  "local-cloth.csv":  {"rows": 7,  "net_new": 0,  "dup": 7},
  "quota.csv":        {"rows": 8,  "net_new": 2,  "dup": 6},
  "sales-series.csv": {"rows": 56, "net_new": 56, "dup": 0},
  "cloth-prices.csv": {"rows": 9,  "net_new": 6,  "dup": 3},
  "tailors.csv":      {"rows": 11, "net_new": 9,  "dup": 2},
  "missing_source_refs": [],
  "local_yardage_zero": 6,
  "local_yardage_nonzero": ["LC20-07"],
  "quota_local_numeric": ["LQ20-01", "LQ20-02"],
  "quota_nonlocal": ["LQ20-07", "LQ20-08"],
  "sales_years": 56,
  "net_new_total": 73
}
```

- 所有 `LS` 来源引用都能在 `sources.csv` 找到，无悬空引用。
- `local-cloth.csv` 六个套型 `local_original = 0`；唯一非零是 LC20-07「扎染白布一匹 = 17.3 米」，属匹长、不是成衣用料，且与 `r20-production-chain/P20-11` 重复，`dup_of` 已标。
- `quota.csv` 本地带数字的只有 LQ20-01（4 尺）、LQ20-02（1.7—17 尺）；LQ20-03—06 是制度时点，LQ20-07—08 为省级（`is_local=no`）。

## 2. 双视口（1280×900 / 390×844）

`python3 verify/check.py shots` → `verify/viewport.json`

| 视口 | scrollWidth / clientWidth | 页面级横向溢出 | 表格数 | 表内横向滚动容器 |
|---|---|---|---|---|
| 1280×900 | 1280 / 1280 | 否 | 5 | 0 |
| 390×844 | 390 / 390 | 否 | 5 | 5（预期，`overflow-x:auto`） |

截图：`verify/shot-1280.png`、`verify/shot-390.png`。

- 1280：五节表格全部完整展开，无截断。
- 390：页面本身不溢出；五张表均在 `.scroll` 容器内横向滚动，未出现「一列一个字」的挤压（首版有此问题，已在 CSS 加 `@media (max-width:560px){table{min-width:760px}}` 修正后重拍）。
- 移动端首屏 KPI 为 2×2 网格，未溢出。

## 3. 链接复测

`python3 verify/check.py links` → `verify/linkcheck.csv`

- 17 条中 16 条 2xx。
- **LS10（book118 转载的段绍升口述史）返回 468**：站点反爬，非链接失效。该段原文已通过搜索快照完整取得并逐字抄入 `quota.csv`／`tailors.csv`，但**可达性未证**，使用时应视为「内容已见、链接不可靠」，必要时换知网／万方同名论文核对。

## 4. 转录核对

- 《云南省棉业调查报告摘要》：扫描件无文本层，且页面横置。处理方式：pymupdf 渲染 200 dpi → 顺时针旋转 90° → macOS Vision OCR（zh-Hans）→ 关键数字逐页放大目视复核。已复核：大理县 517,000 疋、布机 5,000 只、土布规格（宽 6 寸—1 尺 4 寸、长 2 丈 4 尺—5 丈、重 10 两—4 斤）、全省总量约 2,000 万疋、白市布 12 元／疋。
- 《云南大理周城志稿》：同样 OCR，关键数字全部目视核对原页（书页 25、26、27）：1955 织布 58 户；1956—59 缝纫约 15 家、织机 450 多架；扎染每匹 17.3 米（16.5 米核算）；1984 缝纫专业户 22 台、收入 22,000 元、13 元／套；1966 前副业组 50—80 人。
- 《大理统计年鉴》2001／2004／2016／2018：扫描 OCR 后以原页图核对表头与数字列；1952—2000 布产量逐年与图像逐格对读，未发现错位。
- 大理市志大事记四条（1962／1981／1983／1984）为网页正文，直接复制，未改写。

## 5. 已知风险

1. **1930 年代调查的年份区间**：书名页仅署「全國經濟委員會棉業統制委員會」，该会存续 1933—1937，故记「1930 年代」，不记具体年。
2. **517,000 疋的字形**：原件为旧式数字字形，「五」「一」「七」易与阿拉伯数字混看；已在 200 dpi 下放大复核三次，仍建议后续以纸本二校。
3. **周城 4 尺布票**：口述未说年份与是否含补助票，绝对值为孤证，不作定量结论。
4. **「云南 15.7 尺」**：与贵州 1982 年布票面额同数，判为跨省混记，标 C 且 `is_local=no`。
5. **销量缺口**：`sales-series.csv` 全部为产量；任何「销量」用法均属误用，已在报告与列名中双重标注。

## 6. 合规

未推送、未联系任何机构、未登录账号、未绕过访问限制、未购买书籍或文献。仅使用公开网页、政府网站公开 PDF、维基共享资源公有领域扫描件。
