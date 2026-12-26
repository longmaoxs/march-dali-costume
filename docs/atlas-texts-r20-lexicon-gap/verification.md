# 验收记录（verification）

跑法：`python3 docs/atlas-texts-r20-lexicon-gap/verify_viewports.py`
回执：`qa/offline-qa.json`（`pass: true`，失败列表为空）

## 结果一览

| 关卡 | 内容 | 结果 |
|---|---|---|
| A 行数 | recount=2105、by-branch-delta=57、lexicon-gap=5、color-check=28 | 全对 |
| B 自洽 | recount 各档位计数 == `summary.json`；q4_after == 数出来的合格条数（18） | 全对 |
| B 对账 | `q4_live_after` == `q4_after` + 1（上一轮 CP0053 补句） | 对（18+1=19） |
| B 基线 | `recount.py` 用**未改动的**上游词表跑基线，逐条比 `qualified.csv` 的 4 个 `*_hit` + tier + in_c3 | 2,105/2,105 全部一致 |
| C 词在原句 | `lexicon-gap.csv` 每条 `word_in_text` 必须逐字出现在同一图注 | 4 条核过，0 失败 |
| C 新晋句 | `new_qualified_ids` 每条句里确实有「布」 | 5/5 通过 |
| D 口径 | `strict=0`、`publishable=0`、`net_new_images=0`；HTML 无外链、无 `<script>` | 通过 |
| E 1280 视口 | scrollWidth 1280 = clientWidth 1280，无横向溢出，无外链 | 通过，截图 `report/acceptance/report-1280.png` |
| E 390 视口 | scrollWidth 390 = clientWidth 390，无横向溢出（宽表在 `.tw` 容器内横滚，不撑破页面） | 通过，截图 `report/acceptance/report-390.png` |

`report/index.html` sha256（断网渲染的那一份）：

```
2bffefaf52d6589ac62471d52a57fad3af5669cc56ccde42b575f4d8d1f1ed9b
```

## 复核要点（人工眼过了一轮）

1. **基线复现是第一道关**。如果 `recount.py` 的基线与上游 `qualified.csv` 对不上，后面的 +5 就不成立。
   现在 2,105 条逐条的 `part/material/color/wear`、`tier`、`in_c3` 全对，才允许跑修订词表。
2. **转移矩阵手工对过总和**：13+18+41+2015 = 2087，加上 5（近→合格）、11（不合格→半）、2（不合格→近）
   正好 2105；档位列合计 18 / 29 / 43 / 2015，与 `summary.json` 一致。
3. **误命中是逐条看出来的，不是算出来的**：CP0904 的「布」出自「腰膝布叠起」，与前面的头巾、
   上衣不在一个句读里，穿法「叠」也是从「叠起」借的。这一条被单列成「语义成立 = 否」，
   并计入「口径变化」，不计入真提升。
4. **颜色表的 7 个文学单字色**逐处看过上下文（苍洱/苍山、符皓、洱海碧波、素雅/素净、王翠松、
   朱宝、乌梅），确认全部不是衣色，一个都没补。
5. **390 视口**首版把 15 列的宽表压成了竖排字（每列 20px 宽），已改成 `.tw` 容器内横滚后重截，
   现在页面本身无溢出、表格可横滑。

## 未做的验收

- 没有核那 5 条新晋句的**原页原文**——本轮是词表与重算，采证属下一轮。
- 没有核年代（沿用上游台账）。
- 没有做「这条图注是不是这件东西」的同物核对。
