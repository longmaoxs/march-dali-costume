# verification.md · 甸南复核与 maturity-v3 的验收记录

2026-12-26 · 本文件只记**跑过的命令与实测数**，不写"已检查"这类空话。所有数字都能由下列命令复现。

## 1 内容自洽（`build_v3.py --check`）

```
$ python3 docs/atlas-branch-dossiers-v3/build_v3.py --check
· quadrant=32 maturity=9
OK
```

断言逐条覆盖：

| # | 断言 | 结果 |
| --- | --- | --- |
| A1 | `maturity-v3.csv` 恰好 9 行 | pass（9） |
| A2 | `branch_id` 无重复 | pass |
| A3 | `check_id` 无重复 | pass（32 条唯一） |
| A4 | **不出现 `status_v3 = ready`**（全库 ready 必须为 0） | pass（0 行） |
| A5 | `verdict` 只取 通过／不通过／不可判／单源／降级 | pass |
| A6 | `evidence_grade` 只取 A／B／C（无 strict／publishable 列） | pass |
| A7 | `layer` 只取 同件／角度／量／③／结论 | pass |
| A8 | 甸南恰好一行且 `status_v3 = partial` | pass |
| A9 | 甸南的 `recheck_round` 必须标为本轮复核（不得照抄） | pass |
| A10 | 非甸南八支 `status_v3 == status_v2` | pass（8/8） |
| A11 | `partial` 恰 6 支 | pass（云龙、甸南、周城、凤羽、邓川右所、鹤庆） |
| A12 | 结论行写明"全库 ready 仍为 0" | pass |

另做了一次跨版核对（一次性脚本，不入库）：v2 的九行 `status` 与 v3 的 `status_v3` 逐支比对，**9/9 相同**——甸南仍是 partial，其余八支未被顺手改动。

```
yunlong partial partial OK        fengyu partial partial OK
diannan partial partial OK        dengchuan-yousuo partial partial OK
zhoucheng partial partial OK      heqing partial partial OK
xizhou not-ready not-ready OK     lanping not-ready not-ready OK
jinhua not-ready not-ready OK
```

## 2 双视口（`verify_viewports.py`，断网）

```
$ python3 docs/atlas-branch-dossiers-v3/verify_viewports.py
{"verdict": "PASS", "failures": [], "csv_rows": {"quadrant-checks.csv": 32, "maturity-v3.csv": 9}, "dom_rows_expected": {"quadrant": 32, "maturity": 9}}
1280: 1280x900 内 scrollWidth=1280 clientWidth=1280 表 6 行 [8, 7, 6, 7, 4, 9] 高 5615px
390: 390x900 内 scrollWidth=390 clientWidth=390 表 6 行 [8, 7, 6, 7, 4, 9] 高 23670px
```

| 项 | 1280×900 | 390×900 |
| --- | --- | --- |
| `scrollWidth` / `clientWidth` | 1280 / 1280 | 390 / 390 |
| 横向溢出 | **0 px** | **0 px** |
| 表格数 | 6 | 6 |
| 每表行数 | 8 / 7 / 6 / 7 / 4 / 9 | 8 / 7 / 6 / 7 / 4 / 9 |
| 每表列数 | 7 / 7 / 7 / 7 / 7 / 8 | 同 |
| `<img>` / `<link>` / `<script>` / `<iframe>` | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| 外部请求（非 `file:`） | **0** | **0** |
| 整页高 | 5615 px | 23670 px |
| 截图 | `build/atlas-branch-dossiers-v3/review-1280.png` | `…/review-390.png` |

DOM 行数与 CSV 对齐的算法：`quadrant-checks.csv` 按 `layer` 分组计数 + `maturity-v3.csv` 全表，逐项比 DOM 实测，不是硬编码期望值——所以 CSV 一改，"行数对不对"会立刻失败。8+7+6+7+4 = 32（quadrant），末表 9（maturity）。

离线方式：`context.set_offline(True)` 后再 `file://` 打开；同时挂 `page.on("request")` 记录所有非 `file:` 请求，实测为空。报告本身 CSS 内联（`style` 标签），无字体、无脚本、无图片。

390 宽下表格切成卡片（`@media (max-width:720px)`：隐藏 `thead`、`tr` 变块、`td::before` 打印列名、`colgroup` 隐藏、`table-layout:auto`），因此 390 视口的整页高 23670 px 属正常——卡片逐条堆叠，不是布局塌了。

## 3 截图人工复核

两张截图我都逐段看过（1280 首屏＋第 1500–3000 px 段；390 首屏 1400 px）：

- 1280：结论框、五节标题、表格列宽均正常；「等级」列曾因 4% 宽被压成竖排"等/级"，已改 5% 复验通过。
- 390：卡片式逐条展开，列名以灰字前缀显示，无横向滚动条。

## 4 没验的部分（写清楚，免得被当成验过）

- **未做跨浏览器**：只测 Chromium（系统 Chrome）。Safari／Firefox 未测。
- **未测打印样式**：`@media print` 只做了背景白，未出 PDF 校样。
- **未做无障碍审计**：无 `aria`、无对比度实测，只按黑字浅底常规配色。
- **未联网校验**：报告里所有引用都是仓库内路径或已抓取的公开 URL，页面本身不发起请求。
- 报告 `sha256 = 4c5a66b46c4c6319c428a4a449446f743f368e742f747aa3e966b94bc3e82bce`（见 `offline-qa.json`，改一个字节即失配，可当心印用）。

## 5 复核本身的边界

本轮是**桌面复核**，不是田野复核：同一性、角度都基于网络转载图（`internal-only`，非可分发）。因此：

- 结论只对"这两帧能不能证明是一顶帽"有效，不对"甸南到底有几顶盘盘帽"下判断。
- 角度只能给区间，不能给到度（缺同框标定）；已在 `recheck-diannan.md` §2.3 写明"帽檐不能当偏航量具"。
- 数值来源核到了原文，但**没有实物**，30 cm 那顶帽在物理上未被量过——这是②只能记"单源"的根因，不是本轮能补的。
