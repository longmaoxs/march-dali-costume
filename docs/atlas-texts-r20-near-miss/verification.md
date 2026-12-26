# 验收记录（near-miss 46）

跑法：`python3 docs/atlas-texts-r20-near-miss/verify_viewports.py`
回执：`qa/offline-qa.json`（`pass: true`）　截图：`report/acceptance/report-1280.png`、`report-390.png`

## 一、行数与覆盖

| 检查 | 结果 |
|---|---|
| near-miss.csv | 46 行，caption_id 唯一 |
| patched.csv | 46 行，编号集合与 near-miss 完全相同 |
| false-missing.csv | 5 行 |
| criterion3-after.csv | 2,072 行（与上游矩阵同格数，无增无漏） |
| results/read-log.csv | 46 行（每条一条判读记录） |
| results/pages-manifest.csv | 37 行（37 个唯一 URL） |
| 编号是否都在 corpus 里 | 是（无杜撰编号） |
| 结果合计 | 补成 1＋通述 2＋仍缺 31＋假缺 4＋未核 8 = 46 |
| 缺项合计 | 材质 37＋颜色 9 = 46（无「穿法」缺失的条目，与上游一致） |

## 二、逐字回查（最关键的一项）

对 `patched.csv` 里每条非空 `patch_quote`，按「……」切段（每段 ≥8 字），逐段在
**该条原页正文（`results/page-text/`）∪ 该条账内图注（corpus `caption_text`）** 里查逐字出现。
比对前做 NFKC 归一（全角/半角、零宽字符）并去掉所有空白，**不做同义改写、不做模糊匹配**。

- 回查行数：**37 / 46**（9 条 `quote` 为空：5 条无原页、1 条 archive 超时、1 条 Commons PDF 页只有元数据、
  2 条是「无该要素」的否定记录本就不该有引句）
- 回查段数：**55**
- 失败段：**0**

另查：4 条「假缺」的料名（`白布孝帽`／`蓝布腰带`／`黑布包头`／`蓝布对襟白衣`）必须真的出现在
**账内图注文本**里——4 条全部命中；这也正是它们的定性依据（字在账内、判据没认）。

## 三、双视口（断网）

| 视口 | 文档宽/视口宽 | 横向溢出 | 外链/脚本 | 表数 | 各表行数 |
|---|---|---|---|---|---|
| 1280×900 | 1280 / 1280 | 无 | 0 | 3 | 46 / 5 / 37 |
| 390×900 | 390 / 390 | 无 | 0 | 3 | 46 / 5 / 37 |

页面零外链、零 `<script>`，`offline=True` 打开亦无空白，两张全页截图已落 `report/acceptance/`。

## 四、口径自查

- `summary.json`：`strict=0`、`publishable=0`、`net_new_images=0`、`evidence_grade_only=true` → 通过。
- 未新增任何图片、未新增任何机构联络、未使用登录态或绕墙手段：本轮只有 curl 取公开页 + 人眼判读。
- 未改动上游 `atlas-texts-r20-caption-corpus` 任何一个文件（矩阵只读，结果另存 `criterion3-after.csv`）。

## 五、取页面的实况（不粉饰）

37 个 URL：**35 个取到正文**，2 个 archive.org 详情页两次 30s 超时（exit 28）→ 计入「未核」；
`ynscsp.cn` 首次取回的是 br 压缩二进制（文本全为乱码），已用 `--compressed` 重取并替换
`results/page-text/p05.txt`，manifest 里 `http` 字段注明了这次重取。
另有 5 条账内根本没有 `source_url`，直接列入「未核」。
