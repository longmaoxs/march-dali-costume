# verification.md · atlas-bibliography-v2 验收记录

验收日期 2026-12-26。全部数字由脚本对落盘文件实读得出，不是估计。

## 一、结构与口径自检（16 项，全 PASS）

| # | 检查项 | 结果 |
| --- | --- | --- |
| 1 | 四表行数 627 / 145 / 43 / 46 | PASS |
| 2 | `bib_id` 唯一 | PASS |
| 3 | `theme` 严格属于八栏名（含全角括号与斜杠，逐字比对） | PASS |
| 4 | 题名无空 | PASS |
| 5 | `has_dress_text` 只取 `yes/no/unknown` | PASS |
| 6 | `has_plates` 只取 `yes/no/unknown` | PASS |
| 7 | `dress=yes` 每条都有 `dress_basis` | PASS |
| 8 | `plates=yes` 每条都有 `plates_basis` | PASS |
| 9 | `dress=no` 每条也写依据（不空判） | PASS |
| 10 | `by-theme.csv` 恰等于 `status=入账` 集（145） | PASS |
| 11 | `with-plates.csv` 恰等于 `has_plates=yes` 集（43） | PASS |
| 12 | `to-acquire.csv` 的 `ref` 全部落在现存 `bib_id` 内，或为「新见-xx」 | PASS |
| 13 | 待补清单无重复条目 | PASS |
| 14 | 优先级仅 P1/P2/P3 | PASS |
| 15 | `status` 仅「入账／备查」 | PASS |
| 16 | `tier` 仅 A/B/C | PASS |

`FAILED 0`。

检查中修掉的两个真问题（记录在案，避免下一轮重犯）：

1. **BIB-0284 字段错位**：`curated-1.tsv` 第 9 行《大理白族服饰》一书有两个 URL（孔网实拍＋中南民族大学馆藏 OPAC），把 17 列撑成 18 列，导致 `has_dress_text` 里落进了「孔网版权页实拍＋中南民族大学馆藏书目」这样的长句，后续字段全部右移。修法：在 TSV 里把两 URL 合并为一格（以「；」分隔），重建后该行恢复为 `dress=yes`／`plates=unknown`。这也解释了 `dress=yes` 从 81 变为 82——原先那条被错位吃掉了。
2. **`to-acquire.csv` 的 `ref` 曾指向漂移的编号**：旧版直接写死 `BIB-xxxx`，而 `build.py` 每次重建会重新编号，校验报出 5 个坏 ref，甚至把《祖荫下》指到了一篇云南日报报道。修法：`write_to_acquire.py` 改为「以题名片段在 `bibliography.csv` 里运行时解析 `bib_id`」，解析不到就写 `—` 并打印 unresolved。当前 unresolved = 0。

修完后重跑 `build.py` 再逐条比对修改前后的 `bib_id → title` 映射：**627 条全等，编号未漂移**，因此旧引用仍然有效。

## 二、计数（实读）

| 指标 | 数值 |
| --- | --- |
| 总条目 | 627 |
| 入账（A 64 / B 81） | 145 |
| 备查（C） | 482 |
| 含服饰描述 `yes` / `no` / `unknown` | 82 / 10 / 535 |
| 有图版 `yes` / `no` / `unknown` | 43 / 30 / 554 |
| 入账内 `dress=yes` / `plates=yes` | 79 / 40 |
| 待补 | 46（P1 13 / P2 24 / P3 9） |

`verify` 六档分布：`未核（仅题录）` 478、`链接可达，未逐字核` 76、`已核：页级图版` 36、`已核：卷期页` 21、`未见原文` 10、`仅书目著录` 6。

**为什么 `unknown` 这么多**：627 条里有 482 条是媒体／自媒体（C 层），本轮没有逐篇读，按规则一律 `unknown` 而非按题名推断。这是有意的：`yes` 只给核过原文或图版页的条目（82 条），`no` 只给核过后确认没有的（10 条）。宁可少勾，不许猜勾。

## 三、可复现

执行链：`collect_raw.py`（49 份 literature.csv → `raw-pool.csv` 792 行）→ `cluster.py`（682 簇）→ `merge_works.py`（`works.csv` 723 条）→ `build.py`（四表）→ `write_to_acquire.py`（待补清单）。重建后行数与 `bib_id` 均与上文一致。

`raw-pool.csv` 的 `src_file`＋`src_row` 可把任一条目回溯到具体 worktree 的具体行；`01-evidence/literature/E-L0xx.yaml` 与 `02-form/sources/S0xx.yaml` 提供摘录原文与来源卡。

## 四、双视口验收（1280 / 390）

预览页 `index.html` 由 `gen_preview.py` 生成（读四张 CSV，纯静态、无外部资源、无网络请求），页面顶部有一枚自检角标，实时打印 `viewport`、`document.scrollWidth` 与是否横向溢出。

- **1280**：`verify-1280.png`。Chrome headless，`--window-size=1280,1700`。角标读数 `viewport 1280px / scrollWidth 1280px · 无横向溢出`。表格 `table-layout:fixed` ＋ `<colgroup>` 按列权重分配宽度，12 列在 1280 内全部可见、无横向滚动；书目字段自动换行不截断，`theme` 列仅显 `T1–T8` 代号（悬停见全名）。
- **390**：`verify-390.png`。headless Chrome 在 macOS 上最小视口为 500px，直接 `--window-size=390` 会被截边而非真正重排，故改用 `frame390.html`（390px 宽 iframe 中加载 `index.html`，整页居中）截图后再居中裁为 390×2400，得到真实的 390 CSS 像素渲染。角标读数 `viewport 390px / scrollWidth 390px · 无横向溢出`。四张表在 ≤720px 断点统一转为堆叠卡片：`thead` 隐藏，每个单元格前置字段名（`bib_id：`、`title：`、`missing：`…），`to-acquire` 的「缺什么／怎么拿」两列上下排列，`dress`／`plates` 保留 ✓／✗／? 三态色。

两视口截图均随目录提交，可直接复核。

## 五、未核与已知缺陷（不掩盖）

1. **478 条只有题录**，其中 482 条 C 层的 `theme` 由题名关键词规则落位，可能错栏；因不进分栏视图、不参与论证，未逐条纠正。
2. **页码缺口大**：期刊论文仅 21 条拿到完整卷期页；13 条 P1 里就有 6 条因缺刊名或页码无法规范引注。
3. **版本冲突照录未裁**：《白族服饰图案》台北故宫著录 1985／版权页 1986；《兄弟民族形象服饰资料》出版者三种著录并存；《鹤庆县志》至少两个版次。均在 `note` 里写明，未擅自统一。
4. **旧族名未辨**：T6 十九世纪图版题注含「白人／猓猓／倮倮／Min-kia」，与今日白族的对应须逐幅考订，本轮不代判。
5. **`strict` = 0、`publishable` = 0**：本轮不产出任何可发布结论。所有条目仅供内部底账与后续采证使用，不得对外引用为定论。

## 六、边界遵守

本轮未做采集、未推送、未联系任何机构、未登录任何需账号的站点；所补书目信息全部来自本轮公开检索到的题录页（维普、万方、知网题录、期刊网转载页、孔网著录、博物馆官网、开放馆藏页），未编造作者、年份、卷期、页码；查不到的字段一律留 `unknown` 或进 `to-acquire.csv`。
