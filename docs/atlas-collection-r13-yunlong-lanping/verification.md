# 验收记录 · r13 云龙·兰坪

## 一、构建校验（`build_report.py`，退出码 0）

| 项 | 结果 |
| --- | --- |
| 构建状态 | PASS，0 项错误 |
| evidence.csv cid 唯一 | 通过（615 行） |
| literature.csv record_id 唯一 | 通过（30 条） |
| sources.csv source_id 唯一 | 通过（65 个来源页） |
| literature/sources 的 family_id 归属 | 通过 |
| evidence 的 source_id 均在 sources.csv | 通过 |
| dedup.csv 与 review.csv cid 集合一致 | 通过（615 = 615） |
| A 级净新图 SHA-256 互不重复 | 通过（94 个唯一） |
| 逐图原件 SHA-256 与 evidence.csv 比对 | 94/94 一致 |
| 内嵌缩略图可解码 | 94/94 |

构建命令：

```bash
/usr/bin/python3 docs/atlas-collection-r13-yunlong-lanping/scan_baseline.py
/usr/bin/python3 docs/atlas-collection-r13-yunlong-lanping/harvest.py
/usr/bin/python3 docs/atlas-collection-r13-yunlong-lanping/dedup.py
/usr/bin/python3 docs/atlas-collection-r13-yunlong-lanping/review_build.py
/usr/bin/python3 docs/atlas-collection-r13-yunlong-lanping/build_report.py   # exit 0
```

去重基线：18,514 个图片文件、11,303 个唯一 SHA-256、9,061 个唯一 dHash64，并入 `atlas-index-v2b/image-ledger.csv` 1,256 行；阈值 SHA 精确 + dHash64 汉明距离 ≤ 6。

## 二、断网双视口验收

环境：macOS，ego-browser v2.3.1；把报告复制到空目录 `/tmp/r13-offline/` 单独打开（不与仓库、候选图目录同路径），CDP `Network.emulateNetworkConditions` 置 offline=true 且 download/upload=0，加载后强制 eager、逐屏滚动并 `decode()` 全部图片再统计。

| 视口 | 视口宽×高 | 横向溢出 | 图片解码 | 破图 | 外链资源 | 样式表 | 卡片 | KPI |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 桌面 | 1280×800 | 0 px（docScrollWidth 1280） | 94/94 | 0 | 0 | 1（内联） | 94 | 615 / 94 / 140 / 0 |
| 手机 | 390×844 | 0 px（docScrollWidth 390） | 94/94 | 0 | 0 | 1（内联） | 94 | 615 / 94 / 140 / 0 |

- 报告为单文件：图片全部 `data:image/jpeg;base64`，无外链 CSS/JS/字体；`performance.getEntriesByType('resource')` 中非 `file:`/`data:` 资源为 0。
- 390 px 下 KPI 改两列、图卡改单列、图片改 16:10 裁切，正文与表格可读，无横向滚动。
- 报告体积 9.15 MB；截图存 `/tmp/r13-offline/shot-390.png`（临时目录，不入仓）。

## 三、数据核验要点

- 候选 615 = A 94 + B 35 + C 346 + D 140。
- D 140 = SHA 精确 52 + dHash 近似 52 + 候选内重复 36。
- 净新只计 A；B 为同场多族或族别未逐图注明，C 为无服饰主体/版面元素，均不计入。
- 严格可发布 0：94 幅授权字段全为“未授权”，其中政府网站资料图、媒体版权图、个人作品分列。

## 四、已知缺口

- 关坪、白石、漕涧、通甸、啦井本轮净新为 0，原因见 README；关坪旧库已有 36 幅同源图。
- 3 个来源抓取失败并如实记录：新浪博客图片防盗链（Y29 0 张）、搜狐 CDN（L26 0 张）、`www.ynswtzb.gov.cn` 证书主机名不匹配（L30 页面失败）。
