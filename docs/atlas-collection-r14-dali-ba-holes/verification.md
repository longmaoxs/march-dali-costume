# 验收记录（verification.md）

本轮所有数字均为**实测**，不是估算。执行环境：macOS 本机，Python 3 (系统自带)、
Google Chrome 149 headless（`--headless=new`）。

## 1. 表格结构与行数

| 文件 | 行数 | 列数 | 说明 |
|---|---|---|---|
| `evidence.csv` | 38 | 43 | 42 列同 R13 坝区账 + `evidence_grade`（本轮唯一 schema 增列，已在 README 说明） |
| `image-delta.csv` | 38 | 21 | 与 evidence 一一对应 |
| `dedup.csv` | 63 | 22 | 38 入册 + 25 落选，`admitted` 列可核对 |
| `review.csv` | 38 | 18 | 逐行复核 |
| `sources.csv` | 24 | 11 | 来源族全量（含入册 0 的族） |
| `literature.csv` | 16 | 14 | `excluded_from_count=yes` 全表 |
| `search-log.csv` | 15 | 9 | 含 1 条被美篇拦下的记录 |
| `coverage.csv` | 22 | 14 | 村 × 9 场合 + before/net_new/after |

交叉校验：

- `record_id` 唯一 38/38；`sha256` 唯一 38/38；`sha_dhash` 唯一 38/38。
- `image-delta.net_new` 求和 = **38**（与 evidence 行数一致）。
- `coverage.csv`：Σbefore = **70**、Σnet_new = **38**、Σafter = **108**，且逐行 `before + net_new = after`。

## 2. 三条硬红线

- `evidence.strict_delta` 取值集合 = {`0`}；`evidence.publishable_delta` = {`0`}。**全表为 0。**
- `review.strict_ok` 取值集合 = {`NO(strict=0)`}；`publishable_ok` 全部 `NO(publishable=0)`。
- 每行 `rights` 均为 `media-copyright; 未获再发布授权; 肖像权未取得授权`，`status` 均为 `internal-only`。
- 无任何「可发布/可用/已授权」字样出现在 8 张表内（`grep -i "publish=1\|strict=1\|available"` 为 0 命中）。

## 3. 图片落盘与哈希自校验

对 `evidence.csv` 中 38 条 `local_path` 逐条重新计算 SHA-256 并与表中 `sha256` 比对：

```
缺文件 0 个；哈希不一致 0 个；38/38 全部通过
```

（脚本：读 `build/atlas-collection-r14-dali-ba-holes/images/originals/<族>/<cid>.jpg`，
`hashlib.sha256` 重算后与 CSV 比对。）

## 4. 去重实测

- 基线：15,171 个 SHA-256 / 13,525 个 16 位 dHash（来自 529 个来源 CSV，
  含 `atlas-index-v2b/image-ledger.csv` 1,256 行与 R13 坝区/南片/剑川三账）。
- SHA 全等命中 **4** 幅（c09、c43、c44、c45）→ 落选，`exact_old_sha=yes`。
- dHash 全等命中 **3** 幅（c08、c55、c56）→ 落选，`exact_old_sha=no` 但 `near_distance=0`。
- 组内 hamming ≤4 的对数 = **0**（63 幅两两比较）。
- 38 幅入册图的 baseline 最近邻 hamming **≥12**（`image-delta.prior_distance` 逐行可查）。

## 5. 1280 / 390 双视口验收

方法：Chrome headless 加载 `report/index.html`，注入测量脚本，读回
`document.body.clientWidth / scrollWidth`，并对 `.wrap` 的每个直接子元素检查
`right > clientWidth`（越界即列出）。

| 视口 | 容器宽 | BSW | OVERFLOW | 越界子元素 | 图片 | 结果 |
|---|---|---|---|---|---|---|
| 1280 | 1280 | 1280 | NO | none | 38/38 已载入、0 破图 | 通过 |
| 390（≤760 分支） | 390 | 390 | NO | none | 38/38、0 破图 | 通过 |
| 390（强制启用 ≤420 分支） | 390 | 390 | NO | none | 38/38、0 破图 | 通过 |

**方法说明（必须写清）**：macOS 上 Chrome headless 的最小窗口宽约 500 px，
直接用 `--window-size=390` 截出来的图实际是按 500 px 布局再裁 390，**不能**代表 390 视口。
因此 390 一档的做法是：在报告副本上把 `html,body` 固定为 `width:390px`（内容盒 = 390），
再用 `document.body.clientWidth` 作为基准判定越界；同时另做一份副本把
`@media (max-width:420px)` 抬到 `600px` 以强制启用小屏分支，两种分支各测一次。
两条都不溢出。截图存证：`build/.../verify/1280-top.png`、`390-top.png`、`1280-full.png`。

其他观感项（1280 全页 17,146 px、分三段人工目视）：

- 村×场合矩阵 22 行全部单行显示，`18`、`0 ↑ 5` 等格不再折行；
- 38 张卡片图片全部渲染，哈希与像素行不折行溢出；
- 落选表 25 行、来源表 24 行、文献 16 条、日志 15 条均完整，无截断；
- 窄屏下矩阵表在容器内横向滚动（9 个场合列无法在 390 px 内并置），页面本身不横滚。

## 6. 生成脚本可复现

```bash
cd docs/atlas-collection-r14-dali-ba-holes
python3 build_tables.py     # 覆盖写出 8 张 CSV（LF 结尾）
python3 build_report.py     # 写出 report/index.html（1.58 MB，单文件、内联 base64）
```

两个脚本只依赖标准库（`build_report.py` 另需 Pillow 生成缩略图，缺失时自动降级为无图卡片），
不联网、不读 `build/` 以外的路径（`r14_data.py` 为内嵌数据，`build_tables.py` 只用它）。

## 7. 未做的验收（如实列出）

- 未做「原站原图 vs 代理缩略图」的像素级比对：本轮全部走 `aka.doubaocdn.com` 代理，
  尺寸即 `pixel_size` 所列，未回原站取大图。
- 未对 25 幅落选图做二次人工复核签字（理由已逐条写入 `dedup.exclude_reason`，
  但只有 `review.csv` 的 38 幅入册图经过逐图阅读）。
- 未做跨轮次的「同一人物」追踪（v2b 的 same-person 角度账未与本轮合并）。
