# verification · r20 剑川县民族博物馆「剑川民族服饰馆」

验收日期 2026-12-26｜机器：macOS 本机（client:1072024:3744261393102579）

## 1. 门槛与判据（本轮执行口径）

| 项 | 规则 | 执行情况 |
|---|---|---|
| 分辨率门槛 | 短边 ≥ 400px，不放宽 | 全部入账帧短边 608 / 2160 / 3048 |
| 只计净新 | 同场景近重复帧判 dup，不计净新 | 7 帧去重 → 4 净新，3 判 dup/不可用 |
| `strict` / `publishable` | 一律 0 | exhibit-photos.csv 两列全 0 |
| 评级 | 只用 `evidence_grade`（A/B/C） | 本轮 4 帧均为 **B**，无一 A |
| 展签 | 看不清写 unknown，禁止按常识补 | 14 行中 12 行 unknown 字段齐全 |
| 村籍 | 无原文依据记"未注" | 本轮**无任何展签写村名**，`village` 全 unknown |
| 采集边界 | 不推送、不联系机构、不登录、不绕墙 | 微博 sinaimg 需登录态 → 记 0 张，未尝试任何绕过 |

**为什么最高只给 B**：4 帧中仅 R02 展签可辨，但拍摄者是个人参观者（非馆方发布）；其余 3 帧为官方融媒影像但展签不可辨。按"A=官方发布＋展签/正文点名＋可逐项指认"的三条件，本轮无帧满足，一律 B。

## 2. 帧哈希（sha256 前 16 位 / dhash）

| 帧 | 文件 | 尺寸 | 短边 | bytes | sha256_16 | dhash |
|---|---|---|---|---|---|---|
| R01 | evidence/frames/R01_z03_4tai.jpg | 4064×3048 | 3048 | 3632637 | 406f7544f8e166dc | f0b041d5d6565ae2 |
| R02 | evidence/frames/R02_z04_lisu_pair.jpg | 4064×3048 | 3048 | 4836608 | 1c0ac637e421ab95 | 7cec2436b6b6b7a8 |
| R03 | evidence/frames/R03_z05_yangpi_pair.jpg | 1080×608 | 608 | 59883 | 7eb3075e4a24babf | f3fce8e963531397 |
| R04 | evidence/frames/R04_z08_infant_case.jpg | 3840×2160 | 2160 | 524948 | 20f6f2015172b7d7 | cc2dababb2d6ece6 |
| U01 | evidence/frames/U_w07_dup4tai.jpg | 3840×2160 | 2160 | 560416 | 6fc97c979fe10075 | f85d9596765652a8 |
| U02 | evidence/frames/U_w08_reflect.jpg | 3840×2160 | 2160 | 512822 | 3fa6c4b22d778971 | f0d2f26272b2b276 |
| U03 | evidence/frames/U_a3_floor2_zone.jpg | 1080×608 | 608 | 58100 | 74ca0f8d7c72e932 | 31097f767c3d4ccc |

`shasum -a 256 evidence/frames/*.jpg` 可复算。

## 3. 展签辨读的可复核证据

- `evidence/labels-proof/L01_左签_剑川县傈僳族女性服饰.png`：R02 原图坐标 (1750,2780)–(2000,2912) 裁剪后 6 倍放大，可读「剑川县傈僳族女性服饰 / 年 代：现代 / 征集地：剑川县」。
- `evidence/labels-proof/L02_右签_剑川县傈僳族男性服饰.png`：同位 6 倍放大，可读「剑川县傈僳族男性服饰 / 年 代：现代 / 征集地：剑川县」。
- `evidence/labels-proof/R04_展签不可辨示例.png`：R04 4 倍放大后仅存 8–9 个字形轮廓，**不能**据此填任何字段——这是 12 行 unknown 的直接依据。
- R01 的 4 张牌曾做 7 倍放大（同法），仍不可辨，故 L03–L06 全 unknown。

## 4. 双视口验收（1280 / 390，断网环境）

用 `evidence/cache/qa_cdp.py`（CDP，`--host-resolver-rules=MAP * 127.0.0.1` 强制断网）打开 `report/index.html`：

```
[w390]  inline-images 7 / broken 0 / external-refs 0 / h-overflow 0px / viewport 390px  | sha256=8868714815af
[w1280] inline-images 7 / broken 0 / external-refs 0 / h-overflow 0px / viewport 1280px | sha256=75a68e2f9d46
[offline-probe] FAIL Failed to fetch   ← 断网生效，页面不依赖任何外链
```

截图：`report/acceptance/report-w390.png`（390×9539）、`report/acceptance/report-w1280.png`（1280×…）。
结论：两视口均 **0 横向溢出、0 破图、0 外链**，页面自洽可离线读。

## 5. 表格行数与一致性

```
museum-report.csv   10 行数据（含 1 条"未找到"占位 S10）
exhibit-photos.csv   4 行数据
labels.csv          14 行数据
unusable.csv        11 行数据
zones.csv           12 行数据
```

交叉核对：
- `exhibit-photos.sh_label_legible=yes` 的帧 = R02，对应 `labels.csv` 中 `label_legible=yes` 的 2 行（L01/L02）→ 一致。
- `labels.csv` 中 `frame_id` 全部存在于 `exhibit-photos.csv`（R01/R02/R03/R04）→ 无孤立行。
- `zones.csv` 的 12 个 zone 中，Z03/Z04/Z05/Z08 有人台或构件实拍支撑（high），Z02/Z07 为低分辨率计数（medium/low），Z10/Z11/Z12 仅文献陈述（low）→ 置信分级与证据强度一致。
- `unusable.csv` 11 行覆盖本轮全部被排除的镜像：3 条 dup、1 条反光、1 条斜视过小、5 条低于 400px、1 条未取回。

## 6. 未做的事（防误用）

1. 未对任何人台作族属推断——除 R02 展签原文外，`ethnicity` 一律 unknown。
2. 未把 `zones.csv` 的陈列逻辑当作服饰形制依据（表内已用 `claim_type=design` 标记）。
3. 未把二楼「白族婚服／央美改良」正文陈述升格为影像证据（Z10–Z12 confidence=low）。
4. 未使用 `strict` / `publishable` 口径；本轮无任何可对外发布级素材。
