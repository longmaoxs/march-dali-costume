# R20 族属打标回写 —— 42 帧、9 行、1 格

族属校正路（`atlas-texts-r8/docs/atlas-collection-r20-ethnic-audit`）的结论很硬：SMVK Lessing 1933 批次的 70 件里
**没有一件能判为白族**。但那些帧还压在账上，谁再数覆盖都会把它们当白族算。本目录只做一件事：
**在账面上打族属标记，并把“剔除可判非白族之后”的真实账重算一遍。不删账，不改覆盖矩阵文件。**

## 0 结论（先看这四行）

| 项 | 值 |
|---|---|
| 打标帧 | **42 帧**：可判非白族 **37**、两属皆像 **4**、无法判 **1** |
| 真正压在账上的 | **13 帧 / 14 行**（另 5 帧有行未计、24 帧账面无行） |
| 剔除后可计入 | 2286 → **2277**（撤下 9 行） |
| 白族可用 | 1947 → **1947**（**一帧没少**）；掉格 **1 格（21→14）**，归零 0 格 |
| 反向风险 | 13 条（其中“判非白族但形制理由弱、需挂起” 7 例） |
| 待复核批次 | 8 批（高 5 / 中 3 / 低 0），必须复核 4 批 |

**最该记住的一句**：这轮清掉的是“账面虚高”，不是“可用素材”。42 帧从来没有进过“白族可用”那一栏，
它们只抬高了“计入总数”和「海外馆藏」那一格。

## 1 做了什么

1. 读 `ethnic-audit.csv`（70 件）与 `questionable.csv`（5 件），把 42 帧按 `image_id = 馆藏号` 逐条落到账面行上
   （`sha256` 与 `r20-smvk` 车道号双向对账，两路互校）。
2. 出三张标记表：`flag-non-bai.csv`（37）、`flag-ambiguous.csv`（4）、`flag-unknown.csv`（1），
   每行带判据原文与 `evidence_grade`。
3. 出 `ledger-flag-writeback.csv`：**这就是“在账面上打标”**——按 `record_id` 逐行给 `ethnic_flag` 与 `counted_after`，
   原表 `records-v5.csv` 一字未改（它是 `build_v5.py` 生成物，手改会在重建时消失）。
4. 重算真实账（`net-count.md`）：全库 2456 条记录 / 计入 2286 → 2277、
   按县变化、矩阵格变化——**只算，不写回矩阵**。
5. 反向查一圈（`reverse-check.csv`）：13 条，重点查“被判非白族的其实该算白族”。
6. 把办法写成可复用规则（`flagging-rule.md`）：四态、字段定义、引用禁令、改判出口。
7. 出提醒清单（`risk-batches.csv`）：8 批同类风险，逐批给等级与是否需复核。

## 2 文件

| 文件 | 内容 | 行 |
|---|---|---|
| `flag-non-bai.csv` | 可判非白族，逐条给判据原文 | 37 |
| `flag-ambiguous.csv` | 两属皆像（并列保留，锁死引用） | 4 |
| `flag-unknown.csv` | 无法判 | 1 |
| `ledger-flag-writeback.csv` | **账面打标回写表**：命中的全部账面行 + `ethnic_flag` + `counted_after` | 25 |
| `flag-objects-unbooked.csv` | 28 件无 ≥400px 影像、账面无行的对象（留档，不占账） | 28 |
| `net-count.md` | 剔除可判非白族后的真实账：全库／按县／矩阵格 | — |
| `reverse-check.csv` | 反向风险抽查：会不会有判错的 | 13 |
| `flagging-rule.md` | 可复用打标规则：字段、四态、引用禁令、改判条件 | — |
| `risk-batches.csv` | 账面里还有哪些批次同类风险 | 8 |
| `summary.json` | 全部数字的机器可读版 | — |
| `report.html` / `qc/` | 图文报告 + 1280/390 双视口截图 | — |
| `build_flag.py` / `gen_docs.py` / `08_viewports.py` | 全流程可复现 | — |

## 3 三条必须先接受的规矩

1. **不删账。** 判非白族只把 `counted` 撤下（`counted_after=0`），行、url、sha 全留。删了以后没人查得到“为什么撤”。
2. **不改生成物。** 打标落 side-table，由总账构建时读取；手改 `records-v5.csv` / `coverage-v5.csv` 会在下次重建被覆盖，并制造两份互相矛盾的账。
3. **`strict` / `publishable` 一律 0。** 只用 `evidence_grade`；打标不是发表许可。

## 4 边界

- 只读公开目录与公开网页，未推送、未联系机构、未登录、未绕墙。
- 不复制上游影像（CC BY-NC-ND，上游只作证据留存），本目录 `report.html` 不含任何图版。
- 只计净新：本轮 **0 幅**（只打标与重算）。

## 5 复现

```bash
python3 build_flag.py      # 上游 → 三张标记表 + 回写表 + summary.json
python3 gen_docs.py        # net-count.md + flagging-rule.md
python3 gen_report.py      # README.md + report.html + handover.md
python3 08_viewports.py    # 1280 / 390 双视口验收
```
