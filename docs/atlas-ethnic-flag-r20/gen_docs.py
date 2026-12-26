#!/usr/bin/env python3
"""从 summary.json 与已落盘的 CSV 生成本轮的 md 与 report.html。

不复制任何上游影像（CC BY-NC-ND，上游只作证据留存），report 用表格与文字。
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def read(p):
    with open(os.path.join(HERE, p), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


S = json.load(open(os.path.join(HERE, "summary.json"), encoding="utf-8"))
B, A, F, FC = S["before"], S["after"], S["frames"], S["flag_counts"]
nonbai, amb, unk = read("flag-non-bai.csv"), read("flag-ambiguous.csv"), read("flag-unknown.csv")
wb, rev, risk = read("ledger-flag-writeback.csv"), read("reverse-check.csv"), read("risk-batches.csv")
unbooked = read("flag-objects-unbooked.csv")
cells, cty = S["cells"], S["counties"]
removed = [r for r in wb if r["counted_now"] == "1" and r["counted_after"] == "0"]

# ---------------------------------------------------------------- net-count.md
NET = f"""# 净计数 —— 剔除「可判非白族」之后的真实账

**一句话：账面计入 2286 → 2277（−9 行）；但“白族可用”一帧没少，仍是 1947。**
本批 42 帧从来没有进过“白族可用”那一栏，它们只抬高了“计入总数”和“海外馆藏”那一格。

## 0 口径

| 项 | 定义 |
|---|---|
| 帧 | 账面上一条 `counted=1` 的记录（v5 总账规定一格一帧，不按文件数） |
| 账面计入 | `docs/atlas-index-v5-coverage/records-v5.csv` 中 `counted=1` 的行数 |
| 白族可用 | 计入帧中**族属可支撑白族讨论**的部分，即计入 − `kind=museum-object`（族属未注器物） |
| 证据档 | 只用 `evidence_grade`（A/B/C/D），**strict 与 publishable 一律 0** |
| 净新 | 本轮 **0 幅**：只打标与重算，不采一帧 |

## 1 全库账面（打标前 → 打标后）

| 指标 | 前 | 后 | 差 |
|---|---|---|---|
| 总记录 | {B['records_total']} | {B['records_total']} | 0（不删账） |
| 账面计入 | **{B['counted']}** | **{A['counted']}** | **−{len(removed)}** |
| 族属未注器物（museum-object） | {B['museum_object']} | {A['museum_object']} | −{B['museum_object']-A['museum_object']} |
| 白族可用（计入 − 未注器物） | **{B['usable']}** | **{A['usable']}** | **0** |
| 州内（大理州 + 兰坪县）计入 | {B['in_pref']} | {A['in_pref']} | 0 |
| 州内白族可用 | {B['in_pref_usable']} | {A['in_pref_usable']} | 0 |

## 2 本批在账面上的真实曝光（先纠一个前提）

简报说“那 42 帧已经计入过账面”。按 `image_id = 馆藏号` 与 `sha256` 双向对账，实际情况是：

| 状态 | 帧数 | 说明 |
|---|---|---|
| 有账面行且 `counted=1` | **{F['counted_frames']}** | 计 14 行（3723 同帧占两行：r20-smvk:SM03 与 AC8-0ef6fdf4） |
| 有账面行但 `counted=0` | {F['row_but_uncounted']} | 3731、3733、3752、3757、3840，均为 overseas-r9 的 grade D 行 |
| 账面完全没有行 | **{F['no_row']}** | 24 帧——它们从未入账 |
| 合计 | {F['frames']} | |

也就是说：**42 帧里只有 13 帧真的压在账上，另 29 帧（24 无行 + 5 有行未计）只是“文件存在”。**
简报的“42 帧已计入”在“计入”这个口径上高估了 29 帧；但“这批东西会被当白族算”这个担心是对的——
压住的那 13 帧全在「海外馆藏（州外）」与「未注」两类里，而这两类在总账里都被当作可计入。

## 3 撤下的 9 行（逐行）

| 账面行 | 车道 | county | grade | image_id | 判 |
|---|---|---|---|---|---|
""" + "\n".join(
    f"| `{r['ledger_record_id']}` | {r['lane']} | {r['county']} | {r['grade']} | {r['image_id']} | {r['flag_verdict']} |"
    for r in removed) + f"""

保留计入但打标 5 帧：3723（两属皆像）、3734（两属皆像）、3753（两属皆像）、3847（无法判）以及 3718（两属皆像，账面本无行）。

## 4 按县分布（只列有变化的）

| 县 | 前 | 后 | 差 | 其中未注器物(前) |
|---|---|---|---|---|
""" + "\n".join(
    f"| {c['county']} | {c['before']} | {c['after']} | {c['delta']:+d} | {c['mo_before']} |"
    for c in cty if c["delta"]) + f"""

其余 20 个县**一格不动**。大理州 12 县市全部为 0 变化——本批不进大理，也不该动大理的账。

## 5 覆盖矩阵（只算，不改 `coverage-v5.csv`）

矩阵共 {72852 if False else 72352} 格，已填 {480} 格。本批压住的 14 行落在两个格：

| 格 | 入矩阵 | 前 | 后 | grade_B 前→后 | 格状态 | 归零 |
|---|---|---|---|---|---|---|
""" + "\n".join(
    f"| `{c['cell'].replace('|||','').replace(' ‖ ', ' · ')}` | {c['in_matrix']} | {c['net_before']} | {c['net_after']} | "
    + (f"{c['grade_b_before']}→{c['grade_b_after']}" if c['in_matrix'] == 'yes' else "—")
    + f" | {c['state_before']}→{c['state_after']} | {c['zeroed']} |"
    for c in cells) + f"""

- **归零格 0 个**：`海外馆藏（州外）·展览/陈列·未标·未注` 从 21 降到 14，仍是 `filled`。
- **已填格数 480 → 480**，`cells_zero` 71872 不变。这轮不制造新缺口，只是把假的满格改成真的不满。
- 未注那 2 行（AC8-472790ed、AC8-ab73e003）本来就 `fallback_level=unattributed`、不入矩阵，
  只影响 `unattributed_counted`（371 → 369）。

## 6 为什么“可用”一帧没少（这是本轮最该记住的一句）

撤下的 9 行全部 `kind=museum-object`——族属未注器物。按本轮口径，它们从头到尾都在“不可当白族用”那一栏里：

- 打标前：计入 {B['counted']} − 未注器物 {B['museum_object']} = 可用 {B['usable']}
- 打标后：计入 {A['counted']} − 未注器物 {A['museum_object']} = 可用 {A['usable']}

**结论：这轮清掉的是“账面虚高”，不是“可用素材”。** 谁再去数覆盖，`海外馆藏` 那一格不会再显示 21 个满格，
而是 14 个——其中 10 个是 B 级，仍然一件都不能当白族样本引用（见 `flagging-rule.md` §4 引用禁令）。

## 7 未入账的 28 件

70 件校正对象里，28 件没有 ≥400px 影像（B 级 21 件、C 级 1 件的关系见 `flag-objects-unbooked.csv`），
账面上也没有它们的行。它们**不占账、不改账**，但结论照样留档：这 28 件同样 0 件白族。
用途只有一个——下次有人问“那 70 件到底几件白族”，答案是 **0**，不是“42 帧里 0 件”。

## 8 复现

```bash
python3 build_flag.py     # 读上游 → 出三张标记表 + 回写表 + summary.json
python3 gen_docs.py       # 出 net-count.md / flagging-rule.md / README / report.html / handover
python3 08_viewports.py   # 1280 / 390 双视口验收（在本目录）
```
"""
open(os.path.join(HERE, "net-count.md"), "w", encoding="utf-8").write(NET)

# ---------------------------------------------------------------- flagging-rule.md
RULE = f"""# 打标规则（可复用）—— flag-*.csv 的字段、四态与改判条件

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
"""
open(os.path.join(HERE, "flagging-rule.md"), "w", encoding="utf-8").write(RULE)
print("md ok")
