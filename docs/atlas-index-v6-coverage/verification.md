# verification —— v6 对账与验收

## 1 数字对账（v6 内部自洽）

| 检查 | 结果 |
| --- | --- |
| 三栏合计 ＝ 计入 2286 | 2286 ✓ |
| 白族可用 1640 ＝ 明写 761 ＋ 推定 879 | ✓ |
| 白族可用 1640 ＝ 入格 1586 ＋ 未注落位 54 | ✓ |
| 入格单元 1586 ＝ coverage-v6 全表 net_new_count 之和 | ✓（脚本断言） |
| 有证据格 426 ＝ net_new_count>0 的格数 | ✓ |
| 每条 counted 记录的矩阵归属 | 2286 − 1586 ＝ 700 条不入格，与 `matrix_state=不入格` 计数一致 |
| 逐格 v6 ≤ v5 | 全表成立（脚本断言，无任何一格反向增长） |
| 掉格数 ＝ 归零 ＋ 缩小 | 54 ＋ 45 ＝ 99，与 dropped-cells.csv 行数一致 |
| 掉格差额可解释 | 每格 v5 −（工艺参照 ＋ 他族或未注 ＋ v6）＝ 0，全表合计 0 |
| 缺口块集合 | v6 与 v5 同键集合，766 ＝ 766，一块不增不减 |
| 关格结论 | 766 块全部 join 到 closure-class.csv，无空值 |

## 2 与上游三份账的交叉核对

| 上游 | 数 | v6 复算 | 一致？ |
| --- | ---: | ---: | :---: |
| `net-after.csv` 白族可用 | 1640 | 1640 | ✓ |
| `net-after.csv` 工艺参照 | 354 | 354 | ✓ |
| `net-after.csv` 他族或未注 | 292 | 292 | ✓ |
| `matrix-delta.csv` 归零 | 54 | 54 | ✓ |
| `matrix-delta.csv` 缩小 | 45 | 45 | ✓ |
| audit `summary.json` 矩阵 filled | 426 | 426 | ✓ |

复算不是照抄：v6 从 `records-v5.csv` × `net-after.csv` 逐行重建矩阵，
再与 `coverage-v5.csv` 对账，v5 复算得 480 格 / 1915 单元，
与 v5 原表完全一致——说明矩阵没有偷改口径。

## 3 抽样复核（人工回原文）

| 抽样 | 期望 | 实得 |
| --- | --- | --- |
| 归零最大的格 `海外馆藏（州外）\|\|\| 展览/陈列／未标／未注` | 21 → 0，抽走 21 条器物 | ✓ |
| 村/镇级是否掉格 | 村 0、场地 0、镇 1 | ✓ （镇 1 例在 dropped-cells.csv 可查） |
| 改判救回完全靠器物的格 | 3 格 | ✓ （recovered-cells.csv 中 rescue_type=完全救回） |
| 未采信的 14 件是否都带 dup_of 或被源账标不计 | 全部 | ✓ （3 件 dup_of 为空，属源账 `net_new=no`，已在 note 注明） |
| 核心村 42 个是否有掉格 | 无 | ✓ |

## 4 口径核对（本版只做三件事）

1. 矩阵闸门从 `counted=1` 换成 `counted_bai=1`；
2. cell 宇宙、落位、场合/年龄/视角四轴照 v5 不动；
3. 缺口块集合照 v5 不动，只重算图量与分值。

没有做的事：没有新增记录、没有改落位、没有改场合映射、没有动 v4/v5 任何文件。

## 5 纪律（git 证据）

```
$ git status --short docs/atlas-index-v5-coverage docs/atlas-index-v4-coverage \
      docs/atlas-index-v5-closure docs/atlas-ledger-audit-r20
（空 = 四个上游目录零改动）
```

本轮提交只含 `docs/atlas-index-v6-coverage/`。

- 净新 **0**；strict 0；publishable 0；只用 evidence_grade；
- 未推送任何内容到外部平台，未联系任何机构；
- 1280 / 390 双视口验收见 `qa/` 与 `offline-qa.json`。

## 6 已知账目问题（登记，不修）

| 问题 | 规模 | 影响 | 处理 |
| --- | --- | --- | --- |
| `records-v5.csv` 的 `record_id` 不唯一 | 11 个 ID、22 行（R16-001..010 等，同名 ID 落在不同村） | 若按 record_id 建字典会错配，矩阵会算错 | v6 用「位置对齐（round+lane+落位四重校验）＋ `row_uid`」；已在 build_v6.py 的 `check_join` 里断言 |
| RB05 有 14 件审计判白族可用但 v5 `counted=0` | 14 件 / 1 个县外格 | 若采信会虚增 14 条 | 列而不计，见 recovered-cells.csv `admitted=no` |
| `records-v6.csv` 有 2456 行，三栏只有 2286 条 | 170 行 | 直接对 `ethnic_bucket` 求和会与三栏对不上 | 这 170 行标 `不计入`（其中 57 行审计给过判定，原文留在 `audit_note`、`audit_bucket`）；另有 14 件 RB05 标 `白族可用（列而不计）`。如此列求和恰为 761+879 / 354 / 292，已由 build_v6.py 断言 |
| closure 标题写 767，表里 766 行 | 1 | 引用时会差 1 | 本目录统一按 766；README §7 已注明 |
| v5 `unreach_category` 对 R20 新增行是"按场合默认值" | 169 行 | 不能当逐行判据 | 本版不做新的不可达判定，只沿用 closure 的逐行结论 |
