# 打标规则（可复用）—— flag-*.csv 的字段、四态与改判条件

这套规则写给**后面每一批采集**直接沿用。它解决的不是“这批什么族”，而是“账面怎么记才不再虚高”。

## 1 判定四态（只有四种，没有第五种）

| 态 | 代号 | 进哪张表 | 允许入账 | 允许当白族证据 |
|---|---|---|---|---|
| 可判白族 | `bai` | （本批 0 条，不建空表） | 是 | 是（需带村籍/族名原文） |
| 可判非白族 | `non_bai` | `flag-non-bai.csv` | **否**（从 counted 撤下，行不删） | 否 |
| 两属皆像（并列保留） | `ambiguous` | `flag-ambiguous.csv` | 是，但锁死 | **否**（只能进参照列） |
| 无法判 | `unknown` | `flag-unknown.csv` | 是，但标 unknown | **否** |

三条硬规矩：

1. **不删账。** 判非白族只把 `counted` 改 0 并在 side-table 打标，原行、原 url、原 sha 全部保留。删了就再也查不到“为什么撤”。
2. **不改上游生成物。** `records-v5.csv` 与 `coverage-v5.csv` 是 `build_v5.py` 生成的，手改会在下次重建被覆盖。打标一律落在 `ledger-flag-writeback.csv` 这类 side-table，由总账构建时读取。
3. **`strict` / `publishable` 一律 0。** 族属打标不是发表许可，只用 `evidence_grade`。

## 2 判据只用三条（与 `atlas-collection-r20-ethnic-audit` 同源）

| 编号 | 判据 | 强度 | 能不能单独定案 |
|---|---|---|---|
| ① | 题注原文有无族名或村名（采集人自写目录卡 / 馆方原始著录） | 硬 | **能** |
| ② | 采集地与已知白族聚居区的空间关系 | 软 | 不能，只作参考 |
| ③ | 形制与大理白族同期器物的部件级相似（逐项写像/不像） | 软 | 不能，只作“倾向” |

**②③ 不得单独定案，也不得反向使用**（不许“形制像白族 ⇒ 所以是白族”，也不许“形制不像 ⇒ 所以不是”）。

## 3 `flag-*.csv` 字段定义

| 字段 | 必填 | 含义 |
|---|---|---|
| `image_id` | 是 | 帧的唯一键，用馆藏号（无号用 机构:编号），不加前缀、不改写法 |
| `collection_no` | 是 | 馆藏号原样 |
| `audit_id` | 是 | 上游校正表行号（EA01…），可回溯到逐件结论 |
| `object_name_zh` | 是 | 器物名 |
| `verdict` | 是 | 四态之一，原词 |
| `evidence_grade` | 是 | A＝有原文族名或村名且影像 ≥400px；B＝两者只有其一；C＝皆无 |
| `basis_rule` | 是 | 靠哪条判，写 ① / ①③ / 无 |
| `quote_ethnic_card_original_sv` | 是 | 卡上族名**原文**（瑞典语原词照抄，不翻译、不改写） |
| `quote_place_card_original` | 是 | 卡上地名原文 |
| `quote_form_vs_bai` | 是 | 形制逐项“像/不像”原文，不许只写结论 |
| `quote_verdict_basis` | 是 | 结论依据原文 |
| `ledger_record_ids` | 是 | 该帧在账面命中的全部 record_id，`;` 分隔；无为空 |
| `ledger_counted_now` | 是 | 命中的计入行数 |
| `ledger_cell_keys` | 是 | 命中的矩阵格 `location_key ‖ occasion ‖ age_band ‖ angle` |
| `action_on_ledger` | 是 | 对账面的动作：撤下计入 / 保留计入+打标 |
| `reason_short` | 是 | 一句话复核理由 |

`ledger-flag-writeback.csv` 另加 `ethnic_flag / flag_source / counted_after / action` 四个字段，
它是**唯一**允许改账面计数的地方（`counted_after` 就是新账）。

## 4 引用禁令（比规则本身更重要）

被判 `non_bai`、`ambiguous`、`unknown` 的帧：

- 不得进入任何“白族可用帧”统计口径（`net-count.md` §6）；
- 不得作为“白族有/没有某形制”的论据，**正反都不行**——`ambiguous` 不能证有，`non_bai` 不能证无；
- 进形制对照表时只能落在“同区域参照物”列，并同时写出卡注原文族名与地名。

## 5 什么时候可以改判（唯一出口）

只有下面三种情况能翻案，且必须留下新证据：

| 情形 | 允许改判 | 需要的新证据 |
|---|---|---|
| 补到村籍或采集人清单里的村名/族名原文 | `unknown` / `ambiguous` → `bai` 或 `non_bai` | 原文影件或可核公开著录（馆方档案、村志、采集清单） |
| 现记录与卡注冲突被证伪（如 3715：卡注 Lo-lo / 现代记 Indokina） | 以卡注为准，另一条降为噪声 | 卡影 + 冲突原文并列 |
| 首饰/银器类（形制判据最弱，见 `reverse-check.csv`） | `non_bai` → `ambiguous` | 铭文识读结果，或同批银匠款对照 |

**不允许**的翻案理由：形制“看着更像”；地名接近；“元江有白族散居”这类县域人口事实（只够把村名标整簇挂起，不够改判）。

## 6 新批次怎么接（三步）

1. 采集落盘后先跑一遍上游校正（三条判据 → 四态），产出 `ethnic-audit.csv`；
2. 用 `build_flag.py` 的 `flag_rows()` 逻辑生成本批三张 `flag-*.csv`；
3. 把 `ledger-flag-writeback.csv` 交给总账构建：`counted_after` 直接写进 `counted`，`ethnic_flag` 作为新列带上，**matrix 由 counted 重算，不手改**。

三步之外不许有第四步。任何“临时改一下 records-v5”的做法都会在下次重建时消失，并制造两份互相矛盾的账。
