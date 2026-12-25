# R16 湖滨·剑川 空格定向补采

按 `atlas-index-v3-coverage/gaps-priority.csv` 的 P1 空格做的定向补采轮次，覆盖洱海西岸—上关—双廊—剑川三河一线。
本目录只记「净新」，不做推送、不联系机构、不登录、不绕墙。

## 口径

| 项 | 口径 |
| --- | --- |
| 计数 | 只计净新（net_new）。与 v2b 索引、r13、r14 及 r15 各账逐条比对后，仅收录此前未出现过的画面 |
| strict_delta | 一律 0，全表不出现非 0 值 |
| publishable_delta | 一律 0，全表不出现非 0 值 |
| 分级 | 只用 `evidence_grade`（A/B/C），不引入可用性/发布性判断 |
| 村籍 | 每幅必须有原文依据（报道正文/图注点名到村）；只有县、镇或无村名者记「未注」，不入村、不计入任何村格 |
| 上关 | 只做单事件深挖（河尾耆老会、江尾街集市），不再扫面 |
| 剑川三河 | 重点本主节、石宝山歌会、火把节、木雕工匠日常 |

分级定义：A＝服饰形制可读、可作绘图依据；B＝基本可读、需与文本互校；C＝情境证据，不作形制依据。

## 结果

- 净新 **45** 幅：A 10 / B 19 / C 16。
- P1 空格表在本轮辖区实有 **40 格**（任务书写"约 50 格"，差额 10 格在 P2/P3 层，如双廊长育、大建旁、江尾街、沙坪等）。其中本次填上 **3 格**：周城 表演/舞台、三河村 日常、三河村 其他明注（5 幅）。
- 另填 **4 个 P2 单事件深挖格**：河尾 其他节庆（耆老会）、青山 祭仪/供物（3 幅）、青山 本主节/接本主（3 幅）、长育 日常。
- 其余 37 个 P1 格仍为 0，逐格原因写在 `gap-fill-report.csv` 的 `reason` 列并汇总到离线报告。
- 非空格增补与对照：周城 劳作/工艺 13 幅、周城 婚礼/回门 2 幅、长育 本主/赶街/表演 各 1 幅、江尾街 集市 4 幅、挖色村对照 2 幅、未注 6 幅（绕三灵 3、火把节 1、表演/舞台 2）。

## 去重基线

`scan_baseline.py` 扫 8 个 worktree 的 `docs/**/*.csv`，抽 64 位 SHA-256 与 16 位 dHash，并并入 r14 的 `baseline.json` 种子：

- 318 个 CSV
- 15,815 个 SHA
- 15,489 个 dHash

下载后逐图计算 SHA 与 dHash（汉明距离 ≤4 判近重），判旧 4 幅：c14（云南网周城织布 600×337）、d01（云南网大建旁 580×773，r14 已收）、u07/u08（大理州政府白族服饰 360×240）。判旧记录仍在 `dedup.csv`（49 行 = 45 净新 + 4 判旧）。

## 表说明

| 文件 | 行数 | 用途 |
| --- | --- | --- |
| `evidence.csv` | 45 | 43 列主账，沿用 r14 schema（record_id … evidence_grade），含 locator/quote/身份依据/服饰构件/视角/磨损/权利/像素/像素指纹 |
| `image-delta.csv` | 45 | 21 列增量账，net_new / strict_delta(0) / publishable_delta(0) |
| `dedup.csv` | 49 | 22 列去重账，含 sha256、dHash、近重距离、命中旧账的 prior_url/prior_hash |
| `review.csv` | 45 | 18 列判读账，逐图写可读性、限制与用途 |
| `sources.csv` | 19 | 11 列来源账，20 个 family（F16-01…F16-20），含采集方式与采信数量 |
| `literature.csv` | 6 | 14 列文本账（L16-01…L16-06），村籍与场合的主要原文依据 |
| `search-log.csv` | 15 | 9 列检索账（S01…S15），含 HTTP 状态、命中数与受阻原因 |
| `gap-fill-report.csv` | 55 | 13 列填格报告，`cell_kind` 区分 p1_zero / p2_deep / supplement / control_village / unattributed |

## 复现

```bash
cd docs/atlas-collection-r16-lake-jianchuan-gaps
python3 scan_baseline.py      # 重建去重基线 -> build/.../baseline.json
python3 download_dedup.py     # 按 candidates*.tsv 下载 + 去重 -> evidence/cache/... + dedup_rows.json
python3 build_report.py       # 生成 8 张 CSV + 离线报告 build/.../offline-report/
```

`fetch_page.py` 为单页抓取工具，`docs_index.json` 记录本 session 检索结果里「文档→图 id」的权威映射，候选表的 `page_url` 均由它回填。

图片原图落在 `evidence/cache/atlas-collection-r16-lake-jianchuan-gaps/originals/<family_key>/<cid>.jpg`（`evidence/` 与 `build/` 均在 .gitignore 内，不入库）。

## 踩过的坑

1. `scan_baseline.py` 初版用三层 `dirname` 推仓库根，根目录错到 `workspaces` 上，改 `ROOT = dirname(REPO)` 后正常。
2. 候选表第一版凭记忆写页 URL，多处对不上。没有硬改，而是解析本 session 的 `trajectory.jsonl` 恢复 93 条「文档标题→图 id→真实 URL」映射落 `docs_index.json`，逐条回填；同时删掉 3 张无法确认村籍的候选。
3. 三河村行政归属在报道里有「金华镇」与「甸南」两种口径，未擅自改口径，在 `search-log.csv` S02 与 `literature.csv` L16-02 里并列记明。
4. 绕三灵队形 3 图原文未标村名，按规则记「未注」，不进周城格——这是周城 绕三灵 格仍为 0 的直接原因。
5. 移动端表格会横向溢出：`table-layout:fixed` + `th` 定宽 + 单元格 `overflow-wrap:anywhere` 才压得住，验收见 `verification.md`。

## 边界

本目录不产生任何推送、外联、机构联络动作；所有结论仅来自公开网页与已落盘图，未登录任何平台，未使用代理绕过访问限制。
