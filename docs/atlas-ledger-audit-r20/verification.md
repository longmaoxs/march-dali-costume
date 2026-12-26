# 验收：r20 账面口径审计

生成时刻：由 `gen_docs.py` 运行时计算。仓库 `atlas-index-r2`，分支 `longmaoxs/atlas-index-r2`。
审计对象 `docs/atlas-index-v5-coverage/records-v5.csv`（2456 行，counted=1 者 2286 行）。

## 1 数字对账

| 检查项 | 左式 | 右式 | 结果 |
|---|---|---|---|
| 三栏之和 = 计入总数 | 1640 + 354 + 292 = 2286 | records-v5 counted=1 共 2286 | PASS |
| 白族可用 = 明写 + 推定 | 761 + 879 = 1640 | 1640 | PASS |
| 净减 = 原可用 − 新可用 | 1947 − 1640 = 307 | 逐行失去白族可用身份 307 | PASS |
| 批次之和 | RB06 301 + 批外 43 = 344 | rb06-audit.csv 344 行 | PASS |
| RB06 三栏之和 | 38 + 256 + 7 = 301 | 批次 301 行 | PASS |
| net-after 覆盖全库 | 2286 行 | counted 2286 行 | PASS |
| RB02 三栏之和 | 9 = 9 行 | 9 行 | PASS |
| RB04 三栏之和 | 33 = 33 行 | 33 行 | PASS |
| RB05 三栏之和 | 30 = 30 件 | 30 件 | PASS |
| 矩阵格差 | 480 → 426，归零 54 + 缩小 45 = 99 个变动格 | matrix-delta.csv 99 行 | PASS |

## 2 源文件指纹（审计期间只读，未写）

| 源 | 路径 | sha256 前 16 |
|---|---|---|
| 总账 | docs/atlas-index-v5-coverage/records-v5.csv | ee13ea8a0ac57ad0… |
| 覆盖矩阵 | docs/atlas-index-v5-coverage/coverage-v5.csv | c41b3b69e0a79695… |
| 逐帧证据 | docs/atlas-index-v2/image-ledger.csv | 6b85feaae75cd81e… |
| 图注语料 | docs/atlas-texts-r20-caption-corpus/caption-corpus.csv | 973b3adf8f201cf5… |
| SMVK 物件 | atlas-texts-r8/docs/atlas-collection-r20-smvk/objects.csv | 051033ab776e23d1… |
| 扎染刺绣物件 | atlas-texts-r8/docs/atlas-collection-r20-textile-objects/objects.csv | 5e68838c408040eb… |
| 海外 r9 证据 | atlas-overseas-r8/docs/atlas-overseas-r9/evidence.csv | 0bb3e778f03b3535… |

## 3 抽样复核（人可核对的 10 条）

| record_id | 判入 | tier | 依据 |
|---|---|---|---|
| r20-silver:SV01 | 他族或未注 | N3f | 车道表 eth 字段：汉族 |
| r20-silver:SV02 | 他族或未注 | N3f | 车道表 eth 字段：汉族 |
| AC8-247c2c675d64e7cd-e3b0c4 | 他族或未注 | N3 | 限制栏/复核原文写明“非白族确认” |
| AC3-6ec607f0a2b60ec0-502f05 | 工艺参照 | U2 | 无族名；落位未到村镇（大理州（县级未落）），但有实物/工艺著录 |
| r20-textile-objects:EV01 | 白族可用 | N1-ov | 题注原文：Ny typ av batik producerat av Baifolket i Yunnanprovinsen. Indigofärga |
| r20-textile-objects:EV15 | 白族可用 | N1-ov | 题注原文：Bai silver bracelets. Jewelry in the Yunnan Nationalities Museum, Kunm |
| r20-textile-objects:EV27 | 工艺参照 | U2-ov | 题名与原文均无族名：白族扎染布（大理古城） |
| R9-C-037 | 白族可用 | N1-ov | r9b 复核：Bai embroidered baby-carrying quilt. Fabric exhibited in the |
| R9-C-041 | 白族可用 | N1-ov | r9b 复核：Bai tie-dyed cloth. Fabric exhibited in the Yunnan Nationali |
| r20-smvk:SM18 | 他族或未注 | N3-ov | SMVK 原始著录 Etnisk grupp = Miao（1986.16.0005） |

补充核对：

- **FJU-FUREN 253 行全数判工艺参照**：馆卡使用地只到"中國/西南地區/雲南省/大理州"，族属栏无著录，题注只有型名（"圓領右衽粉紅色上衣"等）。
  其中一行（0031680000 圍腰繡帶）的 limits 写着"旧档 E-M010 记同编号白族围腰带…并比定周城腰带，**属旧推断，本表不据此归支系**"——
  上游自己声明不采信，故不按明写算，随批判工艺参照。
- **AC8 4 行 SMVK-LESSING 已剔**：`limits` 明写"非白族确认"，本轮按"原文判非白族"落他族或未注（其中 472790ed／ab73e003 上一轮已撤）。
- **EV26/EV27 判工艺参照**：自拟 subject 写"白族扎染布"，但馆方 caption 无族名——按 R1（族属只认原文）不升白族可用。
- **SM18/SM19/SM20/SM22/SM23 已剔**：SMVK 原始著录 `Etnisk grupp = Miao`，且 5 件 counted=1 全部剔除；SM15/SM16/SM17/SM21 本未计。
- **R9-C-037 / R9-C-041 保留**：Commons 原始题注直写 `Bai embroidered baby-carrying quilt` / `Bai tie-dyed cloth`，r9b 复核 verdict=白族，
  置信=原文直指，依据=Commons 题注，license=PD。

## 4 可复现

- `python3 build_audit.py` 幂等：连续两次运行产物 sha256 一致（csv 与 summary.json 均无时间戳字段）；
- 所有数字由 `summary.json` 派生，文档由 `gen_docs.py` 从 summary 与各 CSV 现算，禁止手打；
- 判定逻辑全部在 `build_audit.py`：`ethnic_tokens()`（地名剥离 + 否定压缩）、`build_lane_ethnic()`（车道族属字段）、
  `classify()`（N1/N1x/N3/N3f/P/L/U1/U2/U0 + overrides）、`derive_grade()`（grade 复算）。

## 5 纪律核对

| 要求 | 落实 |
|---|---|
| 只判账，不改生成物 | `records-v5.csv`、`coverage-v5.csv`、`image-ledger.csv`、caption-corpus、各 r20 车道表 **零改动**；本轮提交只含 `docs/atlas-ledger-audit-r20/` 目录 |
| 不删原始证据 | 无删除操作；被判"他族或未注"的行仍保留在总账与各车道表中，只改"算不算白族可用" |
| 砍数逐行有依据 | 每行 `ethnic_basis` 都指向原文（馆方题注／馆藏卡／族属字段／复核记录）或明确写"族属未注，落位到 X" |
| 不许整批一刀切 | 三种整批口径都算过（A 1903／B 1602／C 1602），本轮取逐行 1640 |
| 只计净新 | 净新 0（本轮无新采集） |
| strict / publishable 一律 0 | 未产生任何 strict 或 publishable 计数；只用 evidence_grade |
| 不推送、不联系机构 | 无网络抓取、无对外联系；仅本地 git 提交 |
| 双视口验收 | 见 `qc/viewports.json` 与 `qc/report-1280.png`、`qc/report-390.png`（§6） |

## 6 视口验收

见 `09_viewports.py` 运行结果：1280×900 与 390×844 两档，检查横向溢出、关键数字出现、表格不挤压、页面无图。
结果落 `qc/viewports.json`。

## 7 已知局限

1. **推定层体量**：白族可用 1640 行中 879 行是推定（P 落位推定 + L 车道推定），占 53%。
   这批数成立的前提是各车道 README 的取材口径真实可信；本轮已把 24 条口径落成表（`BAI_LANES`），但口径本身未复核。
2. **caption 稀疏**：r20 车道在总账上的 caption 几乎全空，族属依据靠 `build_lane_text()` 从各车道主表回拼。
   若某车道主表本身没记族属（如 r20-torch 只在 quote 里带"剑川白族火把节"），只能算间接依据。
3. **县级格敏感**：归零的 53 个县级格里，一部分是因为器物行撤出，另一部分是题注缺失导致推不上明写。后者应视为"待补族名"，不是永久判死。
4. **规则式分类器的边界**：否定句、地名、自拟题名三类坑已处理并有反例登记（audit-rule.md §4），新语料仍可能引入新坑；
   每批入账前跑 §5 的 10 项清单是必要的。
