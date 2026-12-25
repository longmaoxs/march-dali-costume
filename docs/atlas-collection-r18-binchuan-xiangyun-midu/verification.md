# 验收记录 · atlas-collection-r18-binchuan-xiangyun-midu

验收日：2026-12-25。全部为本地离线核验：未推送、未发布、未登录任何站点、未联系机构或传承人。

## 1. 表内自洽

| 检查 | 结果 |
|---|---|
| `evidence.csv` 行数 / 列数 | 114 / 34 ✅ |
| `review.csv` / `dedup.csv` / `image-delta.csv` 行数 | 587 / 587 / 587 ✅ |
| `sources.csv` / `search-log.csv` / `literature.csv` | 73 / 77 / 12 ✅ |
| `included/` 原件数 | 114 ✅（与 evidence 行数一致，文件名 `R18-*.jpg` 一一对应） |
| `net_new` 合计 | 114 ✅（114 + excluded-no-costume 229 + old-near-dhash 91 + excluded-invalid 63 + old-url 39 + old-exact-sha 24 + batch-duplicate 14 + excluded-scope-ethnicity 13 = 587） |
| 分县净新合计 | 宾川 78 + 弥渡 19 + 祥云 15 + 大理州（未注县）2 = 114 ✅ |
| `evidence_grade` | A 25 / B 65 / C 24 = 114 ✅ |
| `strict` 合计 | 0 ✅ |
| `publishable` 合计 | 0 ✅ |
| `rights` 取值 | 114/114 为 `public-web-research-only` ✅ |
| sha256 / dhash64 / source_media_url 唯一性 | 114 / 114 / 114，无重复 ✅ |
| `search-log.csv` 的 `net_new` 合计 | 114 ✅（与 evidence 一致；含 4 条失败路线记 0） |
| `sources.csv` 的 `net_new` 合计 | 114 ✅ |
| 去重基线 | 5370 SHA / 4876 dHash / 5793 URL，均唯一 ✅ |
| 原件总字节 | 51,680,830 B（约 49 MiB），无 0 字节文件 ✅ |

## 2. 单文件离线报告

| 项 | 值 |
|---|---|
| 路径 | `build/atlas-collection-r18-binchuan-xiangyun-midu/report/atlas-collection-r18-report.html`（忽略目录，不入库） |
| 字节 | 6,986,945 |
| SHA-256 | `e672390acc56f038f6d696516937b9d2d6f75218560c884c5af2db019a72e599` |
| 内嵌图 | 114 张 base64 `data:image/jpeg`（缩略宽 520px），`<img>` 计 114 |
| 外链 | `<a href>` 计 **0**；`href=` 计 **0**；`src="http` 计 **0**；离线态 `performance` 中 http(s) 资源计 **0** |
| 结构 | KPI（净新／strict／publishable／证据等级）+ 分县表 + 场合表 + 逐图卡片（原图注、村籍原文依据、族属依据、等级徽标、sha 前缀）+ 来源家族表 + 文献表 + 查重分流表 + 检索换路表 |

## 3. 断网双视口验收

做法：ego-browser `nodejs` → 报告复制到临时目录 → CDP `Network.enable` + `Network.setCacheDisabled{true}` + `Network.emulateNetworkConditions{offline:true, latency:0, download/upload=0}` → 1280 / 390 两视口各 `goto file://` → 对每个 `<img>` 执行 `await img.decode()` 计数，并统计外链锚点与外链资源。脚本：`build/atlas-collection-r18-binchuan-xiangyun-midu/verify_offline_run.js`（配 `pre.js` 传 reportPath / expectedImages=114）；回执：`build/atlas-collection-r18-binchuan-xiangyun-midu/qa/offline-qa.json`。

| 视口 | onLine | 图片 | data URI | decode 成功 | 外链锚点 | 外链资源 | clientWidth | scrollWidth | 判定 |
|---|---|---|---|---|---|---|---|---|---|
| 1280 | false | 114 | 114 | 114/114 | 0 | 0 | 1280 | 1280 | pass |
| 390 | false | 114 | 114 | 114/114 | 0 | 0 | 390 | 390 | pass |

**首跑发现并修掉的问题**：390 视口 `scrollWidth=525`，横向溢出 135px。定位到两处：`table` 未固定布局（长 URL／sha 撑破单元格）与 `.meta`（来源 URL 行）无断词点。处置：`table-layout:fixed` + `th,td,.meta{overflow-wrap:anywhere;word-break:break-word}` + `.kpi div{min-width:120px;flex:1 1 120px}`；复跑两视口 `scrollWidth == clientWidth`，无横向滚动，114 张全部 decode 成功。

## 4. 口径复核

- **strict = 0、publishable = 0**：114 幅全部来自公开报道配图，无授权书、无权利人回函、无 CC/PD 声明，`rights_note` 统一为「未获授权；公开网页可见，仅作离线存档与研究比对，不转载、不商用」。证据等级另由 `evidence_grade` 承载（A 25 / B 65 / C 24），不再混入 strict。
- **不推断**：`village` 缺依据者写 `原文未注…`（29 幅，其中镇级 19、景区/周边 3、县城 4、州级 2、敬老院 1）；`ethnicity` 无原文表述者不标；年龄、婚况全表未设字段，未作任何推断。
- **旧账去重**：除 sha256／URL 精确比对外，dhash 距离 ≤6 一律判重复；`old-near-dhash` 91、`old-exact-sha` 24、`old-url` 39、`batch-duplicate` 14 均未计入净新。白族人像 7 幅（BC-BLOG-01）原以 `/bmiddle/` 抓取判为"尺寸不足"，换 `/large/` 重抓后 sha 与旧账完全相同，已确认属旧轮已收并剔除。

## 5. 合规边界自查

| 项 | 状态 |
|---|---|
| 是否登录/绕墙 | 否。百度拦截页、融媒首页 500、头条/搜狐图片反爬 —— 均如实记录并换路，未尝试登录、未用代理或 cookie 注入 |
| 是否推送/发布 | 否。无对外发布、无社交平台操作 |
| 是否联系机构/传承人 | 否。仅抓取公开页面 |
| 是否绘图/形制收口 | 否。本轮不绘图、不判支系、不定形制（遵项目固定顺序：证据 → 形制 → 绘图） |
| 图片落盘 | `docs/.../included/` 114 幅（随表入库，本轮任务要求）；接触表与候选池在忽略目录 `build/` |

## 6. 复现

```bash
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-archive-r8/build/atlas-collection-r18-binchuan-xiangyun-midu
/usr/bin/python3 scripts/baseline.py        # 重算 5370/4876/5793 基线
/usr/bin/python3 scripts/make_ledger.py     # 由 S 裁定表重建 evidence.csv + included/
/usr/bin/python3 scripts/build_aux.py       # 重建 review/dedup/image-delta/sources
/usr/bin/python3 scripts/build_docs.py      # 重建 search-log/literature
/usr/bin/python3 scripts/build_report.py    # 重出单文件离线报告
(cat pre.js && cat verify_offline_run.js) | ego-browser nodejs 2>qa/offline-qa.json
```

依赖：`/usr/bin/python3` 带 Pillow 11.3.0（系统 `python3` 无 Pillow）；`ego-browser` 在 `~/.local/bin`，node v22 可用。
