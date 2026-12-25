# 验收记录 · atlas-collection-r19-yangbi-yongping-baoshan

验收日：2026-12-25。全部为本地离线核验：未推送、未发布、未登录任何站点、未联系机构或传承人、未绘图。

## 1. 表内自洽

| 检查 | 结果 |
|---|---|
| `evidence.csv` 行数 / 列数 | 28 / 34 ✅ |
| `undetermined.csv` 行数 / 列数 | 4 / 34 ✅（与 evidence 同 schema，单列不入主账） |
| `dedup.csv` / `review.csv` 行数 | 384 / 384 ✅（与候选池 384 幅一一对应） |
| `sources.csv` / `search-log.csv` / `literature.csv` | 10 / 30 / 12 ✅ |
| `included/` 原件数 | 32 ✅（28 主账 + 4 未定，文件名 `R19-*.jpg` 一一对应，evidence 与 undetermined 的 `local_file` 全部存在） |
| 净新合计 | 28 ✅（`dedup.csv` 的 `net_new` 合计 28；`sources.csv` 合计 28；`image-delta.csv` 合计 28；四方一致） |
| 判重分流闭合 | 净新 28 + 未定 4 + 旧账重复 95 + 不可归属 77 + 无服饰主体 66 + 明文他族 45 + 其它未入选 43 + 超范围借展 14 + 尺寸不符 9 + 批内重复 3 = 384 ✅ |
| `evidence_grade` | A 8 / B 13 / C 7 = 28 ✅ |
| `strict` 合计 | 0 ✅ |
| `publishable` 合计 | 0 ✅ |
| `rights` 取值 | 28/28 为 `public-web-research-only` ✅ |
| sha256 / dhash64 / source_media_url 唯一性 | 28 / 28 / 28，无重复 ✅（与 baseline 亦无交集） |
| `search-log.csv` 的 `net_new` 合计 | 28 ✅ |
| 去重基线 | 5910 SHA / 5367 dHash / 6472 URL，均取自 `atlas-index-v2b` 与 r13／r17／r18 各轮 CSV ✅ |
| 原件总字节 | 11,803,336 B（约 11.3 MiB），无 0 字节文件 ✅ |

## 2. 单文件离线报告

| 项 | 值 |
|---|---|
| 路径 | `docs/atlas-collection-r19-yangbi-yongping-baoshan/report/atlas-collection-r19-report.html` |
| 字节 | 1,687,600 |
| SHA-256 | `c71a272365485d33ea42146a0e399ed14a95dd9dd4127b322b6b792d082d1497` |
| 内嵌图 | 32 张 base64 `data:image/jpeg`（缩略宽 460px），`<img>` 计 32 |
| 外链 | `a[href]` 指向 http(s) 计 **0**；`[src]` 指向 http(s) 计 **0** |
| 结构 | 抬头 KPI（净新 28／A8 B13 C7／未定 4／strict 与 publishable 恒 0）+ 覆盖表 + 逐幅卡片 32 张（原图注、族属原文依据、等级徽标）+ 来源表 10 行 + 判重分流表 + 文献表 12 行 + 检索日志 30 行 + 仍为 0 的点位 |
| 生成脚本 | `build/atlas-collection-r19-yangbi-yongping-baoshan/scripts/build_report.py`（读 6 张 CSV 与 `included/`，确定性重建） |

## 3. 断网双视口验收

做法：ego-browser `nodejs` 打开 `file://` 报告 → CDP `Network.enable` + `Network.setCacheDisabled{true}` + `Network.emulateNetworkConditions{offline:true}` → CDP `Emulation.setDeviceMetricsOverride` 依次切 1280／390 两视口 → 对每个 `<img>` 执行 `await img.decode()` 计数，并统计外链锚点与外链资源。回执：`qa/offline-qa.json`。

| 视口 | onLine | 图片 | data URI | decode 成功 | 外链锚点 | 外链资源 | clientWidth | scrollWidth | 判定 |
|---|---|---|---|---|---|---|---|---|---|
| 1280 | false | 32 | 32 | 32/32 | 0 | 0 | 1280 | 1280 | pass |
| 390 | false | 32 | 32 | 32/32 | 0 | 0 | 390 | 390 | pass |

截图存档（8 张，离线态下拍）：`qa/report-1280-top.png`、`qa/report-1280-table.png`、`qa/report-1280-cards.png`、`qa/report-1280-bottom.png`、`qa/report-390-top.png`、`qa/report-390-table.png`、`qa/report-390-cards.png`、`qa/report-390-bottom.png`。

**首跑发现并修掉的两处问题**：①390 视口下覆盖表与来源表的「县区／乡镇」被压成一字一行；②5 张表里有 4 张未被 `.tw` 包裹，表格实际宽 390px 而容器仅 366px，右侧「用于」列被裁掉。处置：①每张表统一包 `.tw{overflow-x:auto}`；②窄屏改 `table-layout:fixed` 并按列定宽（覆盖表 15/14/20/8%，来源表 14/9/16/16/…/11/7%，判重表 52%，文献表 9/11/36/17%，检索表 6/9/…/26/8%），`th,td{white-space:normal;overflow-wrap:anywhere}`。复跑结果：5 张表在 1280 均为 1040px、在 390 均为 366px，`scrollWidth == clientWidth`，整页 `scrollWidth == clientWidth`，32 张全部 decode 成功。

## 4. 口径复核

- **只计净新**：归零项逐类可查——旧账同 sha 5 幅、dHash≤6 共 95 幅、批内重复 3 幅、尺寸不符 9 幅、无服饰主体 66 幅、明文他族 45 幅、不可归属 77 幅、超范围借展 14 幅。苍山西镇马厂村「乡土文化能人助村」演出 5 幅画面可用，但与既有账目**同 URL 同 sha**，按口径判重不入，是本轮最可惜的一处。
- **strict = 0、publishable = 0**：28 幅全部来自公开报道配图，无授权书、无权利人回函、无 CC/PD 声明，`rights_note` 统一为「未获授权；仅公开网页可见，作离线研究比对与图录索引，不转载、不商用」。证据等级另由 `evidence_grade` 承载，不混入 strict。
- **不推断**：`ethnicity` 每行都有 `ethnicity_basis` 引原文；全县范围内未能引到原文的，一律不标族属而是移入 `undetermined.csv`（4 幅，表内 `ethnicity` 写「民族未定」）。年龄、婚况无字段、无推断；`view`／`parts` 只写画面可见部位，不从纹样反推身份。关坪乡 1 幅正文只注「关坪乡」，`village` 写「村名未注」，未补猜村名。
- **混居区单列**：施甸摆榔、木老元公开图源全部明文布朗族，判 `excluded-ethnicity`，连未定表也不进；云龙白石街子天、永平厂街火把节、隆阳杨柳山街子因正文未指明画面人物族属，进未定表单列，不计净新。
- **止点如实记录**：州级拼版组图（大理日报火把节、州政府「时光里的大理火把节」）单幅县份不可考，整族 `excluded-unattributable`（77 幅主体为此类）；保山市博物馆《中国白族服饰展》为大理州博物馆借展、原属地非本片，`excluded-scope`；今日头条图文接口全线 `blocked`，未用二手图替代。

## 5. 合规边界自查

| 项 | 状态 |
|---|---|
| 是否登录／绕墙 | 否。头条接口、省级站点反爬、县政府页图片未返回，均如实记 `blocked` 并换路，未尝试登录、未用代理或 cookie 注入 |
| 是否推送／发布 | 否。仅本地 git 提交，未 push 到远端前不视为已发布；无社交平台操作 |
| 是否联系机构／传承人 | 否。仅抓取公开页面 |
| 是否绘图／定形制 | 否。本轮只采集记账，遵项目固定顺序「先证据 → 再形制 → 才绘图」 |
