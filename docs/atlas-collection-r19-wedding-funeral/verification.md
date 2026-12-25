# 验收记录（r19 婚礼丧葬 · 逐县补村）

验收时间：2026-12-25 22:5x–23:1x（Asia/Shanghai）。全部在本机离线（file://）完成，无任何外部资源加载。

## 一、自洽校验（脚本核过）

| 项 | 期望 | 实测 |
| --- | --- | --- |
| evidence.csv 行数 | 16 | 16 |
| image-delta.csv 行数 | 16 | 16 |
| record_id 唯一 | 16 | 16 |
| sha256 唯一 | 16 | 16 |
| local_path 全部存在 | True | True |
| 原件字节 SHA 与台账一致 | True | True |
| strict_delta 合计 | 0 | 0 |
| publishable_delta 合计 | 0 | 0 |
| 是否有 A 级 | 否（本轮无逐图图注＋署名齐备者） | False |
| report/thumbs 数 | 16 | 16 |
| coverage 七列计数合计 | 16 | 16 |
| dedup 收录条数 | 16 | 16 |
| review 收录条数 | 16 | 16 |

判重基线（`evidence/cache/atlas-collection-r19-wedding-funeral/baseline.json` / `baseline-dhash.json`）：

| 项 | 数值 |
| --- | --- |
| 合并后 SHA 去重数 | 19,893 |
| 合并后 dHash 键数 | 15,774（图像计数含同图多路径） |
| URL 提示数 | 8,197 |
| 基线构成 | round12 baseline（12,201 SHA / 15,368 dHash 键）＋ round12 自身 54 幅原件与 evidence.csv ＋ atlas-index-v2b/image-ledger.csv（sha256_recomputed、dhash64_recomputed）＋ 全部兄弟轮 docs/**/evidence.csv 的 sha／dhash 列 ＋ 各 worktree evidence/ 下实际图像字节 |
| 扫描范围 | 394 条候选图（12 个来源族） |

## 二、逐图目视复核

- 接触表：`qa/contact-F01…F13.jpg`（每族一张，8–10 列，序号与 candidates 文件名对应）。
- 入选 16 幅逐张看原图（非缩略）确认：画面主体是否为服饰／人物、遮挡情况、头面与衣饰可辨程度、是否与文字段述一致。
- 复核中下调 1 条：R19W-001（F01-062，梳妆待出门）由 B 降为 C——前景人物遮挡，新娘仅半身局部可见，头饰与纱裙轮廓可辨但不足 B 级。
- 复核中整族剔除 3 族：F04（48 幅，族属存疑＋村籍未注）、F05（9 幅，与 r15 同图）、F12（1 幅，与 round12 AC12-F03-003 同图）。

## 三、双视口验收（1280 / 390）

外壳：`report/_v1280.html`、`report/_v390.html`（iframe 固定 1280 / 390 宽，内嵌 index.html）。截图存 `report/acceptance/1280-full.png`（1280×12400）、`report/acceptance/390-full.png`（390×22000）。

| 检查项 | 1280 | 390 |
| --- | --- | --- |
| 首页 KPI / 结论块 | 正常，四项 KPI 单行 | 正常，KPI 两列 |
| 证据卡（图＋文字） | 左图右文 280px，无溢出 | 单列堆叠，图满宽 |
| 横向溢出 | 无 | 无（正文全部在 390 内换行） |
| 长 URL / 长英文串 | 换行正常 | 换行正常（`word-break:break-all`） |
| 县 × 村 × 场合矩阵 | 11 行全显 | 表内横向滚动，县／村两列不折行 |
| 缺口表（gap） | 三列齐 | `table-layout:fixed` 后三列均可见、文字换行 |
| 判重表 | 10 条同图留痕全显 | 可横向滚动 |
| 来源／文献／日志表 | 全显 | 可横向滚动 |
| 页脚「口径与限制」 | 完整 | 完整 |

发现问题与处置（记下来给下一轮）：

1. **Chrome headless 有最小窗宽**：直接 `--window-size=390` 截图会把页面按 ~500px 排版再裁切，造成“文字被切”的假象。改用 iframe 固定 390 宽的外壳页截图，才是真实 390 视口。**下一轮直接照 `_v390.html` 的办法做**。
2. **`.tw` 表格在 390 下的列宽**：中文单元格按字换行会把行高拉到一屏。已为 coverage 表加 `min-width:840px` ＋ 前两列 `nowrap`（表内滚动），gap 表改 `table-layout:fixed` 让它整表收进 390。
3. **主体的长英文 token**（URL、`atlas-collection-r15-age-ceremony` 之类）会顶破窄屏，已加 `overflow-wrap:anywhere` ＋ `word-break:break-all`（仅限链接与小字）。

## 四、离线性

- `index.html` 内 `<img src>` 全部为相对路径 `thumbs/R19W-0xx.jpg`，外部 `src` 计数 0；无 `<script>`、无 `@import`、无远程字体。
- 16 个外部 `<a href>` 只是“来源页”可点链接，不参与渲染，断网时不影响版式。
- 断网核验方式：以 `file://` 打开并完全禁用网络访问后截图，卡片图、卡片文字、矩阵、表格均正常。

## 五、台账形态

- 所有 CSV 为 UTF-8、逗号分隔、双引号转义；`evidence.csv` 42 列，与 round12／r19-shaxi 对齐并新增 `occ_code`、`evidence_grade`、`grade_basis`、`near_dhash`、`exact` 等列。
- 提交策略：9 张表＋README 逐表单独提交（`git log` 可见 10 个提交）；报告、验收与交接文档最后一次提交。**未推送**（任务要求不推送）。
- 原件在 `evidence/cache/...（.gitignore 忽略）`，报告用 760px 缩图入库。
