# 交接：r20 账面口径审计（四批"必须复核"）

## 做了什么

把族属打标路收尾时列出的 8 批同类风险中 4 批"必须复核"批逐行判清账，产出独立审计表与口径建议，
**未改任何原始生成物**、未删任何证据、净新 0。

- `RB06` AC3-* 馆藏器物：批次 301 行 + 批外 43 行一并判（rb06-audit.csv 344 行）；
- `RB02` SMVK 1986.16 苗族 9 件：已计 5 件全剔，未计 4 件不入账；
- `RB04` 云南民族博物馆 33 行：2 行核实为白族（Commons 原始题注直写 Bai），其余 31 行维持不计；
- `RB05` 扎染刺绣 30 件：17 件白族可用（其中馆方明写 3 件）、13 件降为工艺参照（含已计入 5 件）。

## 关键发现

1. **前提要纠**：1947 的定义是"计入 2286 − 全部 museum-object 339"，301 行器物本来就不在 1947 里。
   它的病是**混进"计入 2286"**，不是混进白族可用。反方向的漏算同时存在：1947 里有汉族百家锁 2 件、
   馆方自认待核 2 件；RB05 里馆方明写 Bai 的 3 件器物反被粗口径切出去。
2. **账上没有族属列**：族属依据散在各车道表（`ethnic_group`／`ethnicity`／`is_bai`），合并进总账时丢了；
   而仅有的两个带族属字段的车道（r20-silver、r20-smvk）恰好就是漏得最狠的两处——这不是巧合，是结构问题。
3. **进账无闸门**：v3 `load_base()` 对固定索引行无条件 counted=1，不过族属、不过净新。
4. **grade 被当族属用**：grade 只量落位精度（复算与账面 1632/1638 一致，99.6%，grade 本身没错），
   错在拿它当族属证据。D 级既可能是"某村白族便装"，也可能是"不知何处不知何族"。
5. **修订后账**：白族可用 1947 → **1641**（明写 762／推定 879）、工艺参照 353、他族或未注 292，三栏合计仍 2286；
   覆盖矩阵 480 → 426 格（归零 54、缩小 45），入格单元 1915 → 1586。

## 待办（下一轮）

1. v6 落库：总账加 `ethnic_bucket`／`ethnic_basis`／`ethnic_tier` 三列，`counted_bai` 派生，覆盖矩阵改读 `counted_bai`，
   入账闸门见 `ledger-policy.md` §5。（本轮只给建议，未动 records-v5.csv）
2. 存量口径文档改数：`docs/atlas-ethnic-flag-r20/net-count.md` 的 1947、各轮 README/handover 中引用 1947/2286 的段落。
3. 补族名：归零的 53 个县级格里，"题注缺失导致推不上明写"的那部分应回源补族名（RB06 的 FJU-FUREN 馆卡若能拿到采集地，
   252 行可从工艺参照升到推定白族可用）。
4. 剩余 4 批风险（RB01/RB03/RB07/RB08）仍按 `docs/atlas-ethnic-flag-r20/risk-batches.csv` 待判，可直接套 `audit-rule.md`。

## 风险

- 推定层 879 行（53%）依赖车道口径可信；口径本身未复核，若某车道 README 与实采不符，这批推定会整体松动。
- 规则式分类器对新语料仍需过 10 项清单，否则同类坑会以新形式复发。
- 本轮判"工艺参照"的行仍留在总账 counted=1 里（只改了身份、没删行），若下游仍按 counted 统计，会继续高估；须等 v6 换口径。

## 产物

`docs/atlas-ledger-audit-r20/`：build_audit.py、gen_docs.py、09_viewports.py、rb06/rb02/rb04/rb05-audit.csv、
net-after.csv、matrix-delta.csv、lane-scope.csv、county-after.csv、summary.json、README.md、ledger-policy.md、
audit-rule.md、verification.md、handover.md、report.html、qc/。

WORKER_DONE: yes  0  docs/atlas-ledger-audit-r20
