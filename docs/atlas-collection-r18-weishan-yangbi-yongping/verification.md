# 验收记录 · r18 巍山·漾濞·永平

## 一、构建校验（`build_report.py`，退出码 0）

| 项 | 结果 |
| --- | --- |
| 构建状态 | PASS，0 项错误 |
| `sources.csv` source_id 唯一 | 通过（52 个来源页） |
| `evidence.csv` cid 唯一 | 通过（61 行） |
| `review.csv` cid 唯一 | 通过（488 行） |
| `literature.csv` record_id 唯一 | 通过（11 条） |
| evidence 的 source_id 均在 sources.csv | 通过 |
| review 中 include=yes 的集合 == evidence.csv | 通过（61 = 61） |
| A/B 证据 SHA-256 互不重复 | 通过（61 个唯一） |
| 逐图原件 SHA-256 与 evidence.csv 比对 | 61/61 一致 |
| evidence.csv 无 strict / publishable / tier 字段 | 通过 |
| 无“已授权”字样 | 通过 |

去重基线：本机 6 个兄弟工作区 + `atlas-index-r2/docs/atlas-index-v2b/image-ledger.csv`；阈值 SHA 精确 + dHash64 汉明距离 ≤ 6。

## 二、断网双视口验收

对象：`evidence/cache/atlas-collection-r18-weishan-yangbi-yongping/report.html`（单文件，61 张图全部 `data:image/jpeg;base64`，无外链 CSS/JS/字体；Git 忽略，可由 `build_report.py` 重生成）。
环境：macOS，Google Chrome 147 headless（`--allow-file-access-from-files`，本地 `file://` 打开，不联网）。

390 px 视口用 390×844 的 iframe 承载（Chrome 新 headless 窗口最小宽 500 px，直接 `--window-size=390` 会得到 500 的实际视口，故用 iframe 精确给到 390），在 iframe 内读 `documentElement` 指标。

| 视口 | 视口宽×高 | 横向溢出 | 文档宽 | 图片解码 | 破图 | 外链资源 | 卡片 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 桌面 | 1280×900 | 0 px | 1280 | 61/61 | 0 | 0 | 61 |
| 手机 | 390×844 | 0 px | 390 | 61/61 | 0 | 0 | 61 |

- 页面内自测（`#qa-out`，隐藏节点）输出：`overflowX=0|docW=…|imgs=61|broken=0|decoded=61|external=0|cards=61`。
- 390 px 下 KPI 由 6 列改 2 列、证据卡改单列、图片由 16:10 改 4:3，正文与表格可读，无横向滚动；乡镇表与场合表在窄屏内部横向滚动，不撑破页面。
- 截图：`/tmp/r18-offline/shot-1280.png`（3.39 MB）、`/tmp/r18-offline/shot-390.png`（0.97 MB），临时目录不入仓。

## 三、数据核验要点

- 候选 488 = A 2 + B 59 + C 364 + D 63。
- D 63 = 旧库同字节 36 + 旧库近似（dHash ≤ 6）8 + 本轮候选内部重复 19。
- 净新只计 A＋B（A＝白族可证、B＝民族未定单列）；C/D 不计。
- B 59 = 彝族 41 + 民族未定 16 + 回族 2。
- 授权：媒体版权图 36、政府网站资料图 15、网站转载图 8、高校网站图 2，全部“未授权”。
- 原图注：61 幅中仅 15 幅有页面 alt 文本，其余页面无图注，`caption_original` 留空，未代拟。

## 四、本轮未取得（如实记录）

- 反爬／验证页：`m.toutiao.com` 全部（W10、W21、Y01、Y07、P06），页面只返回壳，判为取不到；未尝试绕过。
- 图床加密／JS 渲染：P07（手机搜狐图床加密）、W14、W17、Y14、P05（图片由脚本注入，静态 HTML 无图址）。
- 检索空结果：`site:yongping.gov.cn` 三乡镇查询无返回（`search-log.csv` 第 22 条）。
- 未登录、未联系任何机构、未推送。
