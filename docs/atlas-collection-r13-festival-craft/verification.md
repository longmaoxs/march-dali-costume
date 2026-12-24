# 验收记录（r13 采集包）

验收日期：2026-12-24。所有命令在 `/Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot` 下执行，图像脚本一律用 `/usr/bin/python3`。

## 1. CSV 完整性

| 文件 | 期望 | 实测 | 结论 |
| --- | --- | --- | --- |
| evidence.csv | 62 | 62 | 通过 |
| image-delta.csv | 62 | 62 | 通过 |
| review.csv | 62 | 62 | 通过 |
| dedup.csv | 62 净新 + 68 未计入 = 130 | 130 | 通过 |
| sources.csv | 24（S01–S24） | 24 | 通过 |
| literature.csv | 16（L01–L16） | 16 | 通过 |
| material-evidence.csv | 15（M01–M15） | 15 | 通过 |
| search-log.csv | 13 | 13 | 通过 |

字段纪律抽查：

- `publishable` 取值集合 = {否}，62/62 未授权，**无一条被标可发布**。
- `place_basis`（地点/村籍原文依据）空值 0 条。
- 作者/日期/原图注：**2 条原图注为空**，均为「来源页面本身无图注」的如实缺记，非漏填：
  - `A011`（绕三灵，网易号「古韵喜洲」，2025-05-23，作者未署名）
  - `B014`（萂村，大理州融媒体中心，2025-04-02，作者未署名）
- 族属：`ethnicity_asserted` 只保留原文主张；X 类 11 条（兰坪普米 7 + 彝族白依人火草布 4）单列，不计白族净新。

注意：`evidence.csv` 的 `route` 字段记录的是来源所属路线（A 33 / B 29），**不是**白族净新计数。白族净新按 cid 前缀统计：A 26 + B 25 = 51，X 11。

## 2. 报告自包含（断网可用）

```
atlas-r13-festival-craft.html  7,476,439 bytes
src="data:image/jpeg;base64," 计数  62      ← 62 帧全部内嵌
src|href="http…" 计数               0      ← 零外链
@import / <link 计数                0
```
正文中出现的 40 处 `http…` 全部是表格单元格里的**纯文本 URL**（来源/文献列），不作为资源请求发出。

## 3. 断网验证（真实断网渲染，不是推断）

用 DNS 黑洞模拟断网后重拍并逐像素比对：

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=old \
  --disable-gpu --no-sandbox --host-resolver-rules="MAP * 127.0.0.1:9" \
  --window-size=1280,1400 --screenshot=off-1280.png "file://$(pwd)/atlas-r13-festival-craft.html"
```

结果：

- `off-1280.png` 与联网 `shot-1280.png` **灰度逐像素完全相同**（True）。
- `off-390.png` 与 `shot-390.png` **灰度逐像素完全相同**（True）。

即断网与联网渲染无差异，报告不依赖任何远程资源。

## 4. 1280 / 390 双视口验收

| 视口 | 截图 | 尺寸 | 结论 |
| --- | --- | --- | --- |
| 1280 | `shot-1280.png` | 1280×1400 | 通过：标题、四张统计卡、A 段首帧图与全部登记字段完整，无横向溢出 |
| 390 | `shot-390.png` | 390×1260 | 通过：单列网格、统计卡 2×2、图注与字段块完整，无右侧裁切 |
| 390（表格段） | `shot-390-tables.png` | 390×900 | 通过：表格在自身容器内横向滚动，末列在容器边缘露出可滑动；首列 ID 不再折行 |

### 踩坑与修正记录（重要，后续复现必须照做）

1. **假裁切**：macOS headless Chrome 的 `--window-size` 存在 **500px 最小窗宽**。直接传 `--window-size=390,1260` 实际得到 500 视口再裁成 390 图，看起来「右侧被切」，实为工具限制而非页面问题。实测探针输出 `sw=500 bw=500 iw=500`。
2. **正确做法**：用 iframe 包装器 `build/atlas-collection-r13-festival-craft/report/wrap390.html`（iframe 宽 390），以 `--window-size=500,1260 --allow-file-access-from-files` 截图后裁到 390×H。此时 iframe 内探针为 `sw=390 bw=390 iw=390`，**页面级横向溢出为 0**。
3. **真实溢出源**：探针列出越界元素仅 `TABLE/TBODY/TR/TH@534`，即表格本身比容器宽（`table-layout:fixed` 下 6 列在 390px 内挤压，表头文字重叠）。处理：
   - 三张表（材料证据 / 文献 / 来源）各包 `<div class="tw">`（`overflow-x:auto;max-width:100%`），`table{width:100%;min-width:520px}`，撤掉 `table-layout:fixed`；
   - 首列 `white-space:nowrap;overflow-wrap:normal;word-break:keep-all`，修掉 `anywhere` 导致的「M / 01」折行；
   - 移动端加提示行「表格可左右滑动查看完整列」；
   - `body{overflow-x:hidden}` + 移动端 `grid-template-columns:minmax(0,1fr)`。
4. 重新生成并重拍后，390 顶部内容与表格段均复核通过（见上表三张截图）。

## 5. 合规与边界

- 图片全部位于 `build/atlas-collection-r13-festival-craft/`（`.gitignore` 第 1 行 `build/` 已忽略）；`git status` 中仅出现 `?? docs/atlas-collection-r13-festival-craft/`，无图片文件进入版本库候选。
- 未推送、未联系机构、未登录任何站点、未绕访问限制。取图失败项（S05、S20–S24）以失败状态如实登记，未做变通重试。
- 未做任何绘图；本轮只采集与登记，符合「形制未定不开画」的工作顺序。

## 6. 复现

```bash
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot
/usr/bin/python3 docs/atlas-collection-r13-festival-craft/build_report.py
```

脚本幂等：读 `build/.../cache/candidates/*/meta.json` 与 `cache/dedup_raw.json` 生成 8 个 CSV 与单文件 HTML；重复运行输出一致。
