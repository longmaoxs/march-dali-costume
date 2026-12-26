# 验收记录 · r20-silver-weight

日期：2026-12-26
报告：`docs/atlas-collection-r20-silver-weight/report.html`
截图：`evidence/cache/atlas-collection-r20-silver-weight/shots/`（缓存目录，不入库）

## 1 · 双视口实拍

| 视口 | 做法 | 结果 | 存证 |
|---|---|---|---|
| 1280 | Chrome headless，`--window-size=1280,7200`，直开 `report.html`，按内容底裁到 1280×6515 | 六张卡片一行；6 张表全部横排，宽表在 `.scroll` 内滚动，未顶破页面；来源表 32 行完整 | `r1280.png`（1280×6515） |
| 390 | macOS Chrome 窗口最小内容宽约 500，直开 390 会被按 500 排版。故把 `.wrap` 锁为 `width:390px`，媒体查询 `max-width:560px` 同时生效，再按 6 段（每段 5200 px）截图拼接后裁左侧 390 | 表格转卡片：每行一张白卡、字段名以 `data-label` 前置、无一行溢出；卡片两列网格；警示框、来源长 URL 均正常换行 | `r390.png`（390×31027）；分段存证 `r390_top.png`、`r390_mid.png`、`r390_tail.png` |

**横向溢出判据**：在 390 视图里遍历全部元素，`getBoundingClientRect().right > 391` 的只有 `HTML` 与 `BODY`（画布自然宽度 520），**正文无任一元素越界**。
`documentElement.scrollHeight` 在 390 容器下为 31023 px；1280 下正文底在 6455 px。

## 2 · 逐段抽查（390）

- 页头 + 口径警示：`docs/atlas-collection-r20-silver-weight`／采集日／`strict＝publishable＝0`／「禁止用市两倒推库平两」全部完整，无截断（`r390_top.png`）。
- 概览六卡：2×3 网格，长副标（「工时 5 条、损耗／抽料 2 条、耗银规模与结构 6 条」）在三行内换行，未撑破卡片（`r390_top.png`）。
- 重量卡 W01—W04：`data-label` 逐项显示（类别／器物／族属／原文重量／克数／精度／备注），无横向滚动（`r390_top.png`）。
- 实物卡 O03—O09：馆藏号「未标」、尺寸「—」、`internal-only` 等长值不换行撑破（`r390_mid.png`）。
- 尾段：来源表末行 WS32 与「仍然缺的东西」五条完整收尾（`r390_tail.png`）。

## 3 · 数据自检

| 项 | 期望 | 实测 |
|---|---|---|
| sources 行数 | — | 32（A 9 / B 23） |
| weights 行数 | — | 32（明确 18 / 约数 12 / 不适用 2） |
| units-silver 行数 | — | 15 |
| objects 行数 | — | 20（带重量 13 / 无重量 7） |
| craft-yield 行数 | — | 13 |
| review 行数 | — | 12 |
| 净新记录 | 32＋15＋20＋13 | 80 |
| 白族件（objects） | — | 6，其中带重量 0 |
| 对照件（objects） | — | 12（傣 6、壮 1、瑶 1、彝 1、汉族同城 2、未注 1） |
| `strict` / `publishable` | 一律 0 | 0 / 0 |
| `evidence_grade` 取值 | 仅 A、B | A 9、B 23（sources）；行级亦只有 A/B 与「—」（U15 计算行） |
| 换算行是否都有原式 | 全部 | U01—U14 全有 `original_formula`；U12—U14 为比值／料重，原式写明换算关系 |
| 是否出现市两倒推库平 | 不允许 | 0 处；U10 行就地标「不得用它倒推库平两或滇平两」 |
| 悬空 source_id | 0 | weights／objects／craft 引用的 WS01—WS32 全部存在于 sources.csv；craft 无「—」行（已删除 2 条无源行） |

## 4 · 引用一致性

- `weights.csv`、`units-silver.csv`、`objects.csv`、`craft-yield.csv` 的 `quote_original` 均为检索正文原样片段；长引文一律截到可核验的最短片段（如 W11 只留「富室娶嫁，金银各数十两」，不补后文）。
- 凡本表加了判断而原文未出现的，`note` 内标「（判读）」：C04 的「日投料约 25 g」、W02 的两种斤制折算、R09 的误差 16%。
- 同源并行本已在 `sources.csv` 的 `family_id` 与 `src_in_r20_silver` 标出（WS09/WS10 同稿；WS07/WS08 同说；WS01/WS02/WS03 与旧 S06/S13 同馆同批）。
- 上一路已用来源的复用共 5 条重量行（W01←S05、W02/W03←S27、W25/W26←S06），均只补重量字段，未重复计新来源。

## 5 · 未通过项

无阻塞项。已知限制（均已写入 `review.csv`）：

- R01／R02：傣族臂箍 245 / 315 / 412 g 三名并存，未合并，等馆方编号。
- R03／R04：库平三值、关平两值并存，按「不取平均、写清原式」处理。
- R05：白族「半斤或八两」未指何斤制，不折单值。
- R06／R07：白族佩饰与白族实物均无重量原文，作缺口记录，未用对照件顶替。
- R08：`富者用银几两、贫者用铜` 成句未检得，属负证据。
- R10／R11：现代损耗率与对照件克重均不得上溯白族。
- R12：13 件带重量实物无 redistributable 许可，一律 `internal-only`。
