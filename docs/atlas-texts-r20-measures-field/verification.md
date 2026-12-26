# verification.md — R20 实测专攻

日期：2026-12-26　目录：`docs/atlas-texts-r20-measures-field/`　分支：`jinhua-lane-academic`（worktree）

## 1 交付完整性

| 文件 | 应有 | 实得 | 状态 |
|---|---|---|---|
| `mourning-firsthand.csv` | 4 | 4（22 列） | OK |
| `apron-widths.csv` | 3 | 3（22 列） | OK |
| `bridal-yardage.csv` | 5 | 5（18 列） | OK |
| `candidates.csv` | 11 | 11（13 列） | OK |
| `README.md` | 有 | 有 | OK |
| `handover.md` | 有＋WORKER_DONE 行 | 有 | OK |
| `verification.md` | 本文件 | 本文件 | OK |
| `report/index.html` | 有 | 有 | OK |

合计 23 条（4＋3＋5＋11）。

## 2 口径校验（脚本实跑）

```
strict 集合 = {'0'}      publishable 集合 = {'0'}    ← 三张主表全部满足
空 url = 0               空 locator = 0              ← 四张表全部满足
grade 分布：mourning B,C ／ apron A,C ／ bridal B,C ／ candidates A,B,C,D
```

- **只计净新**：把上一路 `atlas-texts-r20-dimensions-v2` 全部 CSV 的 `quote_verbatim` 取出（44 条）与本轮 23 条比对，
  **重复 0 条**。即本轮 23 条全部为净新。
- **未重复计数已收条目**：M01／M02（剑川六尺八尺）、M03（马登三尺五）、E01（鹤庆方方二尺四）、
  E02（衣尾二尺四）、G01（河西一匹一套）、G03（布票一丈五尺七寸）、G06（甸南件数工时）均只在 README 作对照提及，
  未生成新行。

## 3 尺制标注校验

- `mourning-firsthand.csv`：4 条中 3 条 `chi_unit_evidence` 含 `unknown`（MF02／MF03／MF04），
  1 条（MF01）为「不适用：原文即厘米，反推为尺属倒推」——符合「未标尺制一律 unknown、不择一」。
- `apron-widths.csv` 3 条全为厘米原文，`chi_unit_evidence` 全标「不适用：反推属倒推」。
- `candidates.csv` 无 `chi_unit_evidence` 列，凡涉尺的条（C01 宁乡县志四五尺／二三尺、C02 一筒 15 丈、
  C04 云龙头巾 2.4 丈×1 尺、C05 周城 0.9 尺）均在 `note` 内写明 unknown 与 35.5／33.33 两值之差。
- **零折算**：全库无一处尺↔厘米换算写入数据列。已逐条目检 `size_text` 与 `note`，无「约合 X 厘米」式倒推。

## 4 双视口验收

`python3 shoot.py` 输出：

```
1280 scrollWidth 1280 clientWidth 1280 no-overflow
390  scrollWidth 390  clientWidth 390  no-overflow
```

截图（`report/`）：`view-1280.png`、`crop-view-1280.png`、`view-390.png`、`crop-view-390.png`。
390 视口下标题折行为两行、卡片转为 2×2、`dl` 转单列，无横向滚动、无文字截断。

## 5 内容校验（人工复核项）

1. 每条 `quote_verbatim` 与所引页面／PDF 原文逐字对齐（含原文错字：AW01 的「l4厘米」保留原样未改）。
2. 每条 `locator` 给到段落锚点或检索锚点，可独立复核；无一条只有域名。
3. 冲突未静默合并：AW01（镶边 14）与 AW02（镶边 16）各自成行；C06（布票 4 尺）与上一路 G03（1 丈 5 尺 7 寸）
   并列为「异说」，未择一。
4. 零值明示：`bridal-yardage.csv` 5 行的 `yardage_full_set` 全部写「0（…）」，README 与报告均以
   「新娘装全套用料 = 仍为 0」作结论，未用「一匹够一套」凑尺数。
5. 县域空档明示：剑川／洱源／云龙围腰宽为 0，并在 candidates 里留下「查过但无」的凭证条（C08／C09／C04）。

## 6 合规

未推送（本地 5 次提交，未 `git push`）、未联系任何机构、未登录、未绕墙。全部来源为公开网页与公开 PDF。

## 7 遗留

- 江尾沙坪藏品卡「围腰74厘米」的长／宽归属待核（`apron-widths.csv` AW03 note）。
- 鹤庆「方方二尺四」是围腰还是衣尾，未解，故围腰尺制宽度仍为 0。
- 白族本地「白布幅宽几尺」的直接原文仍未找到；现有仅候选值 0.9 尺／1 尺／四五寸。
