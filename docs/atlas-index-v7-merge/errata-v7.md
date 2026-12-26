# errata-v7.md —— 存量改数（三处，13 行）

本轮只改「已经写错／靠不住」的存量数，每处给 **before → after → 依据** 三段，
并出两份可直接替换上游表的补丁：`errata-applied.csv`（逐字段记录，13 行）、
`dims-inventory-v7.csv`（431 行数据 ＋ `recall_value`／`status`／`superseded_by` 列，
结构与 `docs/atlas-dims-supply-r20/dims-inventory.csv` 完全同构，可直接替换）。

---

## E1 周城孝布「男 117 ／ 女 150」→ 无出处

| | |
| --- | --- |
| 位置 | `dims-inventory` `MF01`（男孝布／女孝布长） |
| before | `value_cm`：男 117、女 150；`n_cm=2`；`evidence_grade=B`；note 记「全库唯一一条实长」 |
| after | `value_cm` 清空、`n_cm=0`、`status=no_source`；`evidence_grade=D`；note 改记「数字未获任何可核来源，仍为无出处」，「唯一一条实长」一句**撤回**；原句另存 `recall_note`，不用于尺寸核定 |
| 依据 | `jinhua-lane-overseas/docs/atlas-collection-r20-object-sizes/README.md §6`：18 家馆逐馆回查，**未在任何可访问藏品页或著录里找到这组数**；原引用给的 `shturl.cc` 是短链，无可核页面。本轮不采集、不重检外网，故不复原。 |

**影响**：v6 里「白族有 1 条真实物尺寸」的说法作废。白族侧带数值的实长条目**归零**，
`dims-inventory` 中白族实长行从 1 → 0，全部退回「仍为 0」。

## E2 围腰镶边 14 → **16**；坎肩肩窝 35 → **33**（以一手 1994 原句为准）

一手＝政协《鹤庆文史资料》第 3 辑 谢嘉槐篇原句：
「左右两侧直镶各宽 **16cm**」「肩窝特别大，足有 **33cm**」。
州政府页把两处分别转抄成 14 与 35（**各偏 1–2cm，方向相反**），县政府页与非遺稿与一手一致。

| 记录 | before | after | 处理 |
| --- | --- | --- | --- |
| `D022` | 14（州政府页） | 撤回 | 标 `superseded_by=D023`，不再并列 |
| `D023` | 16（县政府页） | **16 定值** | 与一手一致，升为唯一值 |
| `D055` | 35（州政府页） | 撤回 | 标 `superseded_by=D056` |
| `D056` | 33（县政府页） | **33 定值** | 与一手一致 |
| `O05` | 14／16 两值，n=2，判「无法判定孰是」 | **16 单一值** | 冲突消解为一手优先；note 由「无法判定」改为「已按一手原句定值」 |
| `O06` | 35／33 两值，n=2，判「无法判定孰是」 | **33 单一值** | 同上 |
| `ODN-VEST-01` | 35（`armhole`，B 级第三方器物册） | **33**，标 `transferred_error` | 不改第三方来源本身，只在值上标转抄偏差 ＋2cm，附注与一手对比 |

> 口径说明：这是**转抄偏差**，不是两说并存。判据是「一手 1994 原句可回查、两处转抄方向相反且都偏 1–2cm」，
> 因此不再保 n=2 的区间，也不再写「无法判定」。

## E3 「回忆值」一律不得入尺寸栏 → 标 `recall_value`

| | |
| --- | --- |
| 位置 | `dims-inventory` 中源自政协文史的量目：WS20 侧 25 条量目句、甸南 `DN-01…DN-10` 10 个部件量目，及其下游同源条目（D024…D027 等） |
| before | 按「实测尺寸」入档，`value_cm` 与实测档并列引用 |
| after | 新增列 `recall_value=yes`；`value_cm` 保留原文数字但**不参与尺寸核定**；下游同源条同样标 `yes`（不因转抄升级为实测） |
| 依据 | `recall-caveat.md §1／§6`：政协文史为「当事人回忆」体例，非实测；甸南 10 件量法未注（未知含不含镶边／褶） |

**落地面**：
- `dims-inventory-v7.csv` 中标 `recall_value=yes` 的 8 条主记录（D022／D023／D024／D055／D056／O05／O06／ODN-VEST-01）＋25 条 WS20 量目句。
- `records-v7.csv` 中标 `recall_value=yes` 的 **70 行**（WS20 60 句全标 ＋ 甸南 10 部件），
  `recall_note` 写「回忆体，量法未注／非实测」。
- **凡未标 `recall_value` 的数值仍视为实测或馆方著录**；本轮没有把任何一条实测量目降级，也没有把任何回忆值升级。

---

## 本轮未改、但记在案的

| 项 | 结论 |
| --- | --- |
| 银饰「几两几钱」兑克 | 仍为换算值（`unit-convert`），**不入尺寸栏**；白族侧带克重实物 0 件，未因本轮补到任何一件 |
| 丧服 22 段方志原句 | 无村名、无具体尺寸，只作文本证据，不改任何尺寸行 |
| 器物 28 条 | 无长度数值，不入 `dims-inventory` |
| 馆藏 33 件 | 尺寸已由 `object-sizes` 独立入账，不回写 `dims-inventory`（避免同数两处记） |
| `MF01` 之外的孝布条目 | 无任何一条给出可比长度，仍为 0 |

## 复算

```bash
cd docs/atlas-index-v7-merge
python3 build_errata.py     # 读 dims-inventory.csv(431) + WS20/dn-suit → errata-applied.csv + dims-inventory-v7.csv
```

`dims-inventory-v7.csv` 与上游同键同序（431 行不变），只多出 `recall_value`／`status`／`superseded_by` 三列；
任何人拿它替换上游原表，都能原样复现上表结论。
