# verification — R15 年龄轴与礼仪轴（验收记录）

验收对象：`docs/atlas-collection-r15-age-ceremony/` 8 个 CSV ＋ 3 个 MD ＋ `build_report.py`，以及离线报告 `evidence/cache/atlas-collection-r15-age-ceremony/report/r15-age-ceremony-report.html`。

验收日期：2026-12-25（本机 macOS，`client:1072024:3744261393102579`）。

## 1. 表级行数与列数

| 文件 | 行 | 列 | 自检项 |
|---|---:|---:|---|
| `evidence.csv` | 46 | 47 | 逐图 47 字段（R13 39 列 ＋ `evidence_grade`／`route`／`village`／`age_basis`／`age_band` ＋ 本轮补齐列）；SHA 唯一 46/46 |
| `image-delta.csv` | 46 | 21 | `local_path` 46/46 已回填，与 `evidence.csv` 一一对应 |
| `dedup.csv` | 497 | 20 | 67 EXACT／77 DHASH0／11 NEAR／342 NEW；`include=yes` 46 |
| `review.csv` | 46 | 19 | 每条含 `age_attested`／`gender_attested`／`marital_attested`／`identity_basis`／`review_note` |
| `sources.csv` | 16 | 11 | `net_new_images` 合计 46，与 `evidence.csv` 一致 |
| `literature.csv` | 10 | 14 | AC15-L01…L10 |
| `search-log.csv` | 26 | 9 | 含 4 条硬止点 ＋ 2 条跨地区剔除 |
| `age-coverage.csv` | 8 | 14 | 7 个年龄段 ＋ 未标行，× 11 个场合格 |

## 2. 计数复核

| 项 | 值 | 复核方式 |
|---|---|---|
| 净新入册 | 46 | 按 `evidence.csv` 行数，SHA 唯一 |
| 路线 A 儿童与少年 | 11 | `route` 分组 |
| 路线 B 老年 | 5 | `route` 分组 |
| 路线 C 人生礼仪 | 30 | `route` 分组 |
| `evidence_grade` B／C | 22／24 | 分组计数，无其他取值 |
| `strict_delta` 非 0 | 0 条 | 逐行检查，全为 0 |
| `publishable_delta` 非 0 | 0 条 | 逐行检查，全为 0 |
| `status` | 46/46「内部研究（严格准入未通过）」 | 单一取值，无升级 |
| `age_basis` 空值 | 0 条 | 每条都有依据文字（含「缺（原文未标）」） |

年龄段分布：0–3 岁 1、4–6 岁 1、60+ 3、未标年龄 41；7–12／13–17／18–40／41–59 均为 0。

## 3. 去重复核（含两次人工并置）

- 基线：R13 只读基线 13,316 SHA／9,074 dHash／4,445 URL ＋ round13 增量 147 SHA／143 dHash ＝ 13,463 SHA／9,217 dHash（`baseline.json` 的 `note` 已声明来源）。
- DHASH0 抽样：A4（萂村通稿）69 幅与 R9 `bc-hecun26-*` 并置，确认同景同人不同编码，剔重正确。
- NEAR 并置（本轮新增，结论改动了台账）：
  - `A2-010`、`A2-020` 与 R9 `bc-tongmao25-05.jpg`／`bc-tongmao25-18.jpg` 并置，为同物同图、仅水印／编码差异，从入册表删除，`dedup.csv` 标 `exclude`。因此路线 A 由 13 降为 11，凉帽那幅（原「6 岁至成人」跨段）不再计入，7–12／13–17 两段复归为 0。
  - `C1-023` 与 `atlas-evidence-index` 缩略图并置，为同场景另一帧（人物位置与构图不同），保留，已在 README 第 5 节注明。
- 同篇重复曝光：`C3-003` 与 `C3-001` 同 SHA（同图同字节），已剔；路线 C 由 31 降为 30。
- 结论：46 幅全部与基线不同 SHA，且无同轮内重复。

说明：本轮在「净新」上做了两次向下修正（49 → 47 → 46）。宁可少计，不把同物同图算成新证据。

## 4. 双视口验收（断网模拟）

用 `qa_cdp.py`（CDP 原生 socket，Chrome headless，`--host-resolver-rules=MAP * 127.0.0.1` 使所有外域命中黑洞，`Emulation.setDeviceMetricsOverride` 强制真实 CSS 视口）：

| 视口 | 自检输出 | 结论 |
|---|---|---|
| 390 × 844 | `imgs=46 embedded=46 broken=0 \| external_link_tags=0 \| h_overflow=0px` | 通过 |
| 1280 × 900 | `imgs=46 embedded=46 broken=0 \| external_link_tags=0 \| h_overflow=0px` | 通过 |

- 全部 46 张图以 data URI 内嵌，`broken=0`；页面无任何外链 `link`／`script`，断网可读。
- 两视口横向溢出均为 0px；390 视口下卡片单列、表格横向滚动容器生效。
- `offline-probe: FAIL Failed to fetch` 是预期结果：探测请求被断网策略拦下，证明页面不依赖网络。
- 截图存证：`evidence/cache/atlas-collection-r15-age-ceremony/qa/viewport/report-w1280.png`（1280×9185）、`report-w390.png`（390×26481）（目录 git 忽略）。

## 5. 报告构建

`python docs/atlas-collection-r15-age-ceremony/build_report.py` → 2,302 KB 单文件 HTML；KPI、年龄矩阵、三路线分布、`evidence_grade` 分布均由 CSV 现算，非硬编码。

## 6. 边界与未做

- 未推送、未对外发布、未联系任何权利人／机构、未登录任何站点、未尝试绕过验证码或防盗链；4 条硬止点如实记录在 `search-log.csv`。
- 图源仅落盘 git 忽略目录 `evidence/cache/...`，仓库内只有 CSV／MD／脚本。
- 未绘图：按项目约定（`mem://preference/p1_AQDsEvVsIIM`）形制未定前不开画，本轮只到证据层。

## 7. 已知缺陷（如实列出）

1. 萂村童帽的「帽型↔照片」为图位就近判定，原文不逐图标注；已在 `identity_basis` 与 `review_note` 写明，后续若有馆藏对照应逐条复核。
2. 头条四篇原图为搜索代理 1080px 级，非原页直链；代理失效需按 `media_url` 重取。
3. `image-delta.csv` 首版 `local_path` 为空，本轮回填；若后续重跑 `build_docs.py` 需确认该列仍写入。
4. 婚礼／回门 7 幅为 641×361 视频截图，分辨率不足以定形制；已在 README 第 4 节标为「有图不可定」。
