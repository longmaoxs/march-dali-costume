# 验收记录 · atlas-collection-r13-south-counties

验收日：2026-12-24。全部为本地离线核验，未推送、未联系机构、未登录任何站点。

## 1. 表内自洽

| 检查 | 结果 |
|---|---|
| `evidence.csv` 行数 / 列数 | 74 / 35 ✅ |
| `image-delta.csv` 行数 | 618（含表头 619 行）✅ |
| `review.csv` 行数 | 618 ✅ |
| `dedup.csv` 行数 | 618 ✅ |
| `sources.csv` / `literature.csv` / `search-log.csv` | 33 / 15 / 29 ✅ |
| `net_new` 合计 | 62 ✅（`excluded-invalid` 327 + `excluded-scope` 217 + `old-near-dhash` 11 + `old-url` 1 + `new-research` 62 = 618，分摊无遗漏） |
| 分县净新合计 | 弥渡 18 + 宾川 13 + 祥云 12 + 巍山 11 + 漾濞 6 + 永平 2 = 62 ✅ |
| `strict_delta` 合计 | 0 ✅（复核后由 12 降至 0，理由见第 4 节） |
| `publishable_delta` 合计 | 0 ✅ |
| `rights` 取值 | 74/74 为 `public-web-research-only` ✅ |
| `attest_level` | A 20 / B 54；A 中净新 12 ✅ |
| `search-log.csv` 的 `net_new` 合计 | 62，与 `image-delta` 一致 ✅ |
| 原件与报告缩略图 | `included/` 74 幅、`report/display/` 74 幅 ✅ |
| 去重基线 | 3629 SHA / 3436 dHash / 3690 URL，均唯一 ✅ |

## 2. 单文件离线报告

| 项 | 值 |
|---|---|
| 路径 | `build/atlas-collection-r13-south-counties/report/atlas-collection-r13-south-counties-report.html`（忽略目录，不入库） |
| 字节 | 4,372,432 |
| SHA-256 | `77f5e4d4f1c68e3ab6c1207be35cd76f783e56ace90194a6edc71b046510b511` |
| 内嵌图 | 74 张 base64 `data:image`（另有 1 处 CSS 内 data URI），无外链图片 |
| 外链 | `<a href>` 计数 **0**，所有来源 URL 以纯文本呈现；`performance` 资源条目中 http(s) 计数 0 |
| 结构 | KPI（登记/净新/证据A/严格/可发布）+ 分县表 + 逐图卡片（族属依据、村籍依据、授权说明、attest_level 徽标）+ 来源家族表 + 文献表 + 检索换路表 + 「仍为空的坐标」一节 |
| CSS | 容器 1180px；`@media(max-width:820px)` 单列；表格 `table-layout:fixed` + `overflow-wrap:anywhere` |

## 3. 断网双视口验收

做法：ego-browser `nodejs`（node v22.23.2）→ 复制报告到临时目录 → CDP `Network.enable` + `Network.setCacheDisabled{true}` + `Network.emulateNetworkConditions{offline:true, latency:0, download/upload=0}` → 1280 / 390 两个视口各 `goto file://` → 对每个 `<img>` 执行 `await img.decode()` 计数，并统计外链锚点与外链资源。脚本：`build/atlas-collection-r13-south-counties/verify_offline_run.js`；回执：`build/atlas-collection-r13-south-counties/qa/offline-qa.json`。

| 视口 | onLine | 图片 | data URI | decode 成功 | 外链锚点 | 外链资源 | clientWidth | scrollWidth | 判定 |
|---|---|---|---|---|---|---|---|---|---|
| 1280 | false | 74 | 74 | 74/74 | 0 | 0 | 1280 | 1280 | pass |
| 390 | false | 74 | 74 | 74/74 | 0 | 0 | 390 | 390 | pass |

**首跑发现并修掉的问题**：390 视口 `scrollWidth=902`，横向溢出（宽表长串撑破容器）。改 `table-layout:fixed`（仅移动断点）与 `th,td{overflow-wrap:anywhere}` 后复跑，两视口 `scrollWidth == clientWidth`，无横向滚动。

## 4. strict_delta 复核结论（12 → 0）

复核对象为原记作 strict 的 12 条净新（宾川沙址接本主 6、漾濞马厂村 5、宾川沙址刺绣 1）。逐条查其出处后结论一致：

- **证据面**：12 条都有原文族属表述（"白族群众""身着精美白族服饰的舞蹈队"）与村名，属**证据A**，可在 `review.csv` 同名列看到逐行依据。
- **权利面**：12 条全部来自县融媒/政府网/当代广西网的公开报道图，`rights_note` 均为"公开报道配图，仅研究存档，未取得授权"；**无书面授权出处、无可核身份凭据**（无授权书、无权利人回函、无 CC/PD 声明）。
- **处置**：按协调者口径（"若实为无授权只是画面清晰，则必须改成 0"）→ `strict_delta` 12 条全部置 0，`publishable_delta` 保持 0，另设 `attest_level=A` 承载证据等级；`review.csv` 20 条证据A 统一加注「著作权授权：无书面授权出处、无可核身份凭据，故 strict_delta=0、publishable_delta=0」。README 第一节已写明 strict 的定义与此区分。
- 结论：**本轮严格 = 0，可发布 = 0**；「清晰」不等于「可用」。

## 5. 合规边界自查

| 项 | 状态 |
|---|---|
| 是否登录/绕墙 | 否。超星门户摄影展需登录 → 放弃，未尝试登录；无代理、无 cookie 注入 |
| 是否推送/发布 | 否。无对外发布、无社交平台操作 |
| 是否联系机构/传承人 | 否。仅抓取公开页面 |
| 图片落盘位置 | 仅 `build/atlas-collection-r13-south-counties/`（忽略目录），docs 下只有 CSV/文本 |
| 是否推断年龄/婚况/族属 | 未推断。`age_attested`/`marital_attested`/`gender_attested` 均按原文，缺则空；`ethnicity` 无原文者记"未注"并降为证据B |
| 是否绘图/形制收口 | 未绘图、未做形制结论 |

## 6. 复现

```bash
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2
/usr/bin/python3 build/atlas-collection-r13-south-counties/scripts/build_dataset.py   # 重算 evidence/image-delta/dedup/review
/usr/bin/python3 docs/atlas-collection-r13-south-counties/build_report.py            # 重出单文件报告
cd build/atlas-collection-r13-south-counties && (cat pre.js && cat verify_offline_run.js) | ego-browser nodejs
```

已知依赖：`/usr/bin/python3` 带 Pillow 11.3.0（系统 `python3` 无 Pillow）；`ego-browser` 与 node v22 可用。
