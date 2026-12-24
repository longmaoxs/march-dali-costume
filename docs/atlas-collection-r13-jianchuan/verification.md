# 验收 · round13 剑川县域大面积采集

验收时间：2026-12-24（Asia/Shanghai）。全部在断网条件下执行（Chrome `--host-resolver-rules=MAP * 127.0.0.1`），不依赖任何在线资源。

## 1. 断网双视口验收（1280 ／ 390）

工具：`qa_cdp.py`（CDP 原生 WebSocket 实现，`Emulation.setDeviceMetricsOverride` 强制真实 CSS 视口），目标：`evidence/cache/atlas-collection-round13/report/r13-jianchuan-report.html`（3.2 MB 单文件，图片全部 data URI 内嵌）。

| 视口 | innerWidth×height | 内嵌图 | 断图 | 外链标签 | 横向溢出 | 截图 |
|---|---|---|---|---|---|---|
| 390（手机） | 390×844 | 54/54 | 0 | 0 | **0 px** | `qa/viewport/report-w390.png`，11.8 MB，sha256 `f73bd703f7282cb1…` |
| 1280（桌面） | 1280×900 | 54/54 | 0 | 0 | **0 px** | `qa/viewport/report-w1280.png`，7.1 MB，sha256 `0ce8bc8e10649f4c…` |

断网探针：`fetch('https://example.com/')` → `FAIL Failed to fetch`，证明 host-resolver 屏蔽生效，页面可读性完全不依赖网络。
逐视口原始输出：`qa/viewport/acceptance.log`。

补充修正记录（同轮内已修，留痕）：
1. 首测 390 视口 `innerWidth=973`、450，原因是（a）表格未设横向滚动容器、（b）第 4 节撞墙清单里裸写长 URL 的 `<b>` 元素把最小内容宽度顶开。已加 `.tscroll{overflow-x:auto}` 与 `b,li{word-break:break-all}`，复测 390 视口归位、`h_overflow=0px`。
2. `external_link_tags` 首测误计 1：自检脚本把无 `src/href` 的 `<script>` 也计入。已改为只统计 `link[href]`／`script[src]` 且排除 `data:`，复测为 0。

目检：已对两视口首屏与中部逐图区截图目检（`qa/viewport/top-w390.jpg`、`top-w1280.jpg`、`mid-w390.jpg`、`mid-w1280.jpg`），图卡与图注均正常换行、无裁切、无重叠。

## 2. 台账一致性

| 检查 | 结果 |
|---|---|
| `evidence.csv` 行数 = `image-delta.csv` 行数 | 54 = 54 |
| `sources.csv` 净新合计 = `evidence.csv` 行数 | 54 = 54 |
| `dedup.csv` 中 `decision=include` 计数 | 54 |
| `evidence.csv` 内 SHA 唯一 / record_id 唯一 | 54/54、54/54 |
| `dedup.csv` 中 `baseline_exact=yes` | 18（F11 11＋F10 7，均为旧库同图） |
| `dedup.csv` 排除条目 | 93 = 165−54−18 |
| `strict_delta` / `publishable_delta` 合计 | 0 / 0 |
| 最小像素宽 | 446 px（F12-001，已在 evidence 内标注低分辨率限制） |

## 3. 去重基线

| 项 | 数值 |
|---|---|
| 旧库重建扫描文件 | 16,716（跳过 <500×400 或损坏 66 个，哈希错误 9 个） |
| 唯一 SHA256 | 13,316 |
| 唯一登记 URL | 4,445 |
| 唯一 dHash | 9,074 |
| 本轮候选 | 165 |
| 本轮 EXACT（SHA 相同） | 18 |
| 本轮近似（dHash ≤ 6） | 0 |

## 4. 合规边界自检

- 未登录任何站点、未提交表单、未绕验证码／防盗链／JS 注入页（三类硬止点在 `search-log.csv` 中标注为「公开不可取」并写明原因）。
- 图片只在 git 忽略目录 `evidence/cache/atlas-collection-round13/`；`docs/` 下无任何图片文件（只有 CSV、MD、`build_report.py`）。
- 未推送、未上传第三方、未联系机构或个人。
- 报告中所有图片均为本轮候选缩略图（560 px 长边、JPEG q72），非对外发布用途。

## 5. 复核入口（给下一位）

1. 打开 `evidence/cache/atlas-collection-round13/report/r13-jianchuan-report.html`（断网可读）。
2. 对任意一条 `AC13-…` 记录：`grep AC13-… docs/atlas-collection-r13-jianchuan/*.csv` 可回到证据行；`source_url`＋`locator`（图位）＋`pages/*.html` 快照可回到原页。
3. 抽查 0 净新的镇村：`grep 庆华 docs/atlas-collection-r13-jianchuan/dedup.csv` 可见 24 条排除理由，而非缺失。
