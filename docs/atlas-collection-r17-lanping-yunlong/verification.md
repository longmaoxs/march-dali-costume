# verification — R17 兰坪拉玛／那马 × 云龙山区（验收记录）

验收对象：`docs/atlas-collection-r17-lanping-yunlong/` 8 个 CSV ＋ 3 个 MD ＋ `build_report.py`，以及离线报告 `evidence/cache/atlas-collection-r17-lanping-yunlong/report/r17-lanping-yunlong-report.html`。

验收日期：2026-12-25（本机 macOS，`client:1072024:3744261393102579`）。

## 1. 表级行数与列数

| 文件 | 数据行 | 列 | 自检结论 |
|---|---:|---:|---|
| `evidence.csv` | 24 | 50 | R15 的 47 列 ＋ `heibupa_flag`／`grade_basis`／`text_ref`；SHA 唯一 24/24 |
| `image-delta.csv` | 22 | 11 | 门级汇总，`net_new` 合计 24 |
| `dedup.csv` | 221 | 20 | 221 条全量判定，每条都有 SHA 与最近旧图距离 |
| `review.csv` | 36 | 19 | 24 入册 ＋ 5 黑布帕疑虑 ＋ 7 族属不可证 |
| `sources.csv` | 28 | 11 | `net_new_images` 合计 24，与 evidence 一致 |
| `literature.csv` | 25 | 14 | L01–L25，`family_id` 已归一到门号 |
| `text-passages.csv` | 49 | 16 | 逐条含原文／译／省略注／出处 |
| `search-log.csv` | 24 | 9 | 含 4 条硬止点（黑布帕无原文、漕涧无图、关坪不可达、daliwenlv 断连） |

## 2. 计数复核

| 项 | 值 | 复核方式 |
|---|---:|---|
| 净新入册 | 24 | `evidence.csv` 行数；`decision=include` 24、`exclude` 0 |
| A · 兰坪 | 18 | `route` 分组 |
| B · 云龙山区 | 6 | `route` 分组 |
| 那马人影像 | 0 | 无 `branch` 含"那马"的入册行 |
| 逐字原文段落 | 49 | A 30／B 18／对照 1 |
| 文献 | 25 | `literature.csv`，与 `sources.csv` literature_rows 合计 25 一致 |
| 候选总图 | 221 | `dedup.csv`，无空 SHA |
| 库内重图 | 38 | EXACT 28／DHASH0 3／NEAR 7 |
| 同轮重复 | 17 | 多为 G02 对 G01、G04 对 G03 的镜像同图 |
| `evidence_grade` | B 19／C 5 | 仅两个取值 |
| `strict_delta` 非 0 | 0 条 | 逐行检查 |
| `publishable_delta` 非 0 | 0 条 | 逐行检查 |
| `age` 非空 | 0 条 | 全部留空，`age_basis` 统一写"缺（原文未标，画面不作判）" |
| `marital_status` 非空 | 0 条 | 全部留空，不据露顶判婚况 |
| `status` | 24/24「索引」 | 单一取值，未升级 |

## 3. 去重复核

- 基线：只读 `evidence/cache/atlas-collection-r15-age-ceremony/baseline.json` ＋ `baseline-dhash.json`（13,463 SHA／9,217 dHash，来源已在 R15 声明）。本轮**未写入**基线。
- EXACT 28：集中在云龙山地服饰主稿（F09 11 帧）、州政府两稿（F11 13 帧），用同一文章同字节比对可证"平坝图文已饱和"。
- DHASH0 3：`H04-005`/`H04-008` 与 round4 `yunlong-yangpi-03`/`-10` 距离 0，为同图不同分辨率版本。
- NEAR 7：`H04-002` 距 `yunlong-yangpi-02` 仅 1，`H04-007` 距 `-07` 为 2；均为同篇同景，判重图剔除。
- 同轮重复 17：`G02-*` 与 `G01-*`、`G04-*` 与 `G03-*` 为同一批照片在两个站点重复发布；按"取先入者一帧"剔除，避免把镜像站当新证据。
- 结论：24 幅与基线 SHA 全不同，且无同轮内重复；`dedup.csv` 无空 SHA。

## 4. 双视口验收（断网模拟）

用 `evidence/cache/atlas-collection-r17-lanping-yunlong/qa_cdp.py`（CDP 原生 socket ＋ Chrome headless `--host-resolver-rules=MAP * 127.0.0.1` 断网，`Emulation.setDeviceMetricsOverride` 强制真实 CSS 视口）：

| 视口 | 自检输出 | 结论 |
|---|---|---|
| 390 × 844 | `viewport=390x844 \| imgs=24 embedded=24 broken=0 \| external_link_tags=0 \| h_overflow=0px` | 通过 |
| 1280 × 900 | `viewport=1280x900 \| imgs=24 embedded=24 broken=0 \| external_link_tags=0 \| h_overflow=0px` | 通过 |

- 24 图全部 `data:` URI 内嵌，`broken=0`；无任何外链 `link`／`script`，断网可读。
- 两视口 `h_overflow=0px`；390 下卡片单列、表格进 `.tscroll` 横向滚动。
- `[offline-probe] FAIL Failed to fetch` 为预期：断网策略生效，证明页面不依赖网络。
- 截图存证：`evidence/cache/atlas-collection-r17-lanping-yunlong/qa/viewport/report-w390.png`（sha256 前 12 位 `8d86e1447b17`）、`report-w1280.png`（`1736f0e1dc17`）（目录 git 忽略）。

## 5. 报告构建

`python docs/atlas-collection-r17-lanping-yunlong/build_report.py` → 1,558 KB 单文件 HTML；KPI、路线表、黑布帕台账、门账由 CSV 现算，非硬编码。

## 6. 边界与未做

- 未推送、未发布、未联系任何权利人／机构、未登录任何站点、未绕墙。
- `www.daliwenlv.com` 本轮连接失败（curl code 7），**未换代理重试**，如实记入 `search-log.csv` 第 24 条。
- `m.sohu.com` 两页为 JS 壳，图片地址从页面 JSON 提取后直取；未用 Referer 伪装。
- 图源仅落盘 git 忽略目录 `evidence/cache/…`；仓库内只有 CSV／MD／脚本。
- 未绘图：形制未定前不开画（`mem://preference/p1_AQDsEvVsIIM`）。

## 7. 已知缺陷（如实列出）

1. **原文未回原刊校字**：`text-passages.csv` 的原文来自检索摘要与页面正文的逐字摘录；L01／L03／L05／L20 为转载或摘要级，无卷期页码。已在 `verification` 列统一注明。
2. **H02 门的 8 帧归属靠位置推断**：页面同文混排德宏梁河推荐图，取图时逐帧比对服饰后取 8 帧，但"属杨加爱正文"仍属位置推断，故标 C 级并在 `limits` 写明。
3. **F12 与 round4 同源**：同一篇 2017 报道的不同帧；`H04` 1000×666 高清版与库内 720×480 同场景，判重图不入册，只在 `dedup.csv` 记账。
4. **G01-004 男装只能核到领型与镶边**：半身群像，对襟／右衽、扣式、银扣不可判，已在 `limits` 写明。
5. **B 路未完成**：云龙"山区劳作装"本轮只补到羊皮褂一类；赶街、背运、漕涧、宝丰、关坪仍为 0，勿据此判 B 路饱和。

## 8. 与 errata 的关系

库内 errata 已建议撤回 7 条黑布帕记录。本轮**没有新增黑布帕入册**：新遇 5 帧深色／黑色头帕因"露顶与否无原文对应"全部剔除（`review.csv` 记疑）；库内 11 帧 F09 组为 EXACT 重图，不计净新。
唯一形制原文 T31–T34 已补入 `text-passages.csv`，可作为 7 条撤回建议的复核依据：凡不能对上"露顶／不露顶"或"网状图案／长须"者，应维持撤回。
