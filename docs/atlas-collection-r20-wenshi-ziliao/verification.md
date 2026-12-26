# 验收

执行日期 2026-12-26 · 分支 `atlas-r20-film` · 交付目录 `docs/atlas-collection-r20-wenshi-ziliao/`

## 一、表格自检

`python3 verify/check.py tables` → `verify/tables.json`，`bad = []`。

| 检查项 | 规则 | 结果 |
| --- | --- | --- |
| 台账覆盖 | `passages.csv` 的 `ws_id` 必须能在 `wenshi-sources.csv` 找到 | 30/30 通过 |
| 定量列一致性 | `quant_flag=yes` 必须有 `quant_value`；`no` 必须留空 | 13 定量句全通过 |
| 类别封闭 | `category` 只允许 服饰／数量／族属 | 通过（服饰 12 · 数量 13 · 族属 5） |
| 原句非空、非截断 | 空句、多于一个删节号、少于 8 字一律报错 | 通过 |
| 村表可回溯 | `by-village.csv` 的 `first_row` 必须存在，且村名必须真出现在某条原句 | 5/5 通过 |
| 读不到必带证据 | `no-access.csv` 每行必须有 HTTP 结果与原因 | 20/20 通过 |
| 等级 | 句级 `evidence_grade`：A 29 · B 1；来源级：A 10 · B 1 · C 47 | 与 `recall-caveat.md` 口径一致 |

行数：`wenshi-sources.csv` 58 · `passages.csv` 30 · `by-village.csv` 5 · `no-access.csv` 20。

## 二、链接复测

`python3 verify/check.py links` → `verify/linkcheck.csv`（17 条唯一 URL）。

| 结果 | 条数 | 说明 |
| --- | --- | --- |
| 200 | 5 | 现代史平台首页、IIIF info.json、`xianzhi.cm`、`dpul.princeton.edu`、`ynzx.gov.cn` |
| 403 | 1 | `lscangku.com`（反爬 + 付费站），如实记录，未绕行 |
| 000 | 11 | 州／县政协与县政府域名（`zx.dali.gov.cn`、`dlzx.gov.cn`、`ynbc`、`yney`、`ynyl`、`ynxy`、`ynmd`、`ynnj`、`ynyp`、`ynyb`、`ynhq`）——DNS 或连接失败 |

复测与首次检索结果一致：可读源只有现代史平台一条通道，且它稳定 200。

## 三、正文核实

- 平台为逐页扫描、无文本层，**原句全部靠目视转录**（逐页 12 卷 / 32 页，抽读 4 卷）；转录时对照 IIIF 原页（`full/pct:100`，尺寸 834×1223 至 1599×2338）。
- 复核了三处页码换算关系并写入台账 `read_mode`：
  - 鹤庆 3 辑 PDF = 书页 + 5（PDF 179 = 书页 174）；
  - 大理州 1 辑 PDF = 书页 + 3（PDF 169 = 书页 166）；
  - 大理州 4 辑 PDF = 书页 + 4；州 9、12 辑 PDF = 书页 + 6。
- 以 `passages.csv` 的 `book_page` 为准引用；PDF 页只用于回查。

## 四、双视口

`python3 verify/check.py shots` → `verify/viewport.json` ＋ 两张整页截图（2× DPR）。

| 视口 | 截图 | 画布 | 表格宽 | 横向溢出 | 元素内溢出 |
| --- | --- | --- | --- | --- | --- |
| 1280×900 | `shot-1280.png` | 1280×7056 | 1132 | 无 | 0 |
| 390×844 | `shot-390.png` | 390×35396 | 366 | 无 | 0 |

390 宽度下四张表改为自动列宽、单元格允许断词，长 URL 与长原句均不撑破视口。

## 五、已知缺陷

1. **转录误差不可避免**：扫描分辨率最低 714×1074（如大理州 1 辑），笔画粘连处只能靠上下文判读。
   已点名存疑：`WS20-06` 的「赵尔介」人名；`WS20-05` 直角引号转写为「」；`WS20-08` 句首「对」承上文。
2. **一辑多篇页码可能有 1 页误差**：目录里的 `startPage/endPage` 与书页并非同一编号体系，
   本批逐页目视确认后写入，未目视的篇目（如州 8 辑「习俗改革」）不写页码。
3. **`WS20-22`「五台」是否行政村未核**：只记片区，未进 `by-village.csv`；若后续核实为村，可升格。
4. **`WS20-24`／`WS20-25` 的定量值不是衣件尺寸**：属布匹产量与漂染批处理量，`note` 已注明口径，
   不可与 `WS20-03/04/28—31` 的穿戴尺寸混用。
5. **20 条读不到里有 12 条是「缺辑」而非「不可达」**：平台为跳辑收录，缺辑只能等平台增补。
6. **未做的核实**：`by-village.csv` 的「首次出现」仅以本仓 `*.csv` 内 grep 为据（兆邑、六米、黑豆场、
   双河、栗树坪在既有表中均无同名记录），未与 `data/branches.csv` 的网格全量比对。

## 六、纪律复核

不登录（平台免登录，未注册账号）／不绕墙（无代理、无镜像）／不购书（`lscangku` 403 后停手）／不联系编者；
`403`、`429`、`000` 一律如实入 `no-access.csv`；未把篇目当正文（`grade=C` 的 47 卷只作篇目证据）；
未用县名推村名；未改动任何上游表；`strict` 与 `publishable` = 0 / 0；净新图幅 = 0。
