# 验收记录（verification）

验收时间：2026-12-26 09:49（UTC+8）　执行环境：本机 macOS／Bash　执行者：worker（orca task_3d959a731a4e）

## 1. 表结构与条数

| 文件 | 行数（不含表头） | 列数 | strict／publishable 非 0 的行 |
|---|---|---|---|
| units-yunnan.csv | 15 | 15 | 0 |
| exact-widths.csv | 5 | 19 | 0 |
| fabric-new.csv | 6 | 14 | 0 |
| mourning-measures.csv | 10 | 21 | 0 |
| conversion-audit.csv | 9 | 15 | 0 |
| **合计** | **45** | — | **0** |

校验脚本（已执行）：

```bash
python3 - <<'PY'
import csv,glob
for fn in sorted(glob.glob("*.csv")):
    rows=list(csv.DictReader(open(fn,encoding="utf-8-sig")))
    bad=[r for r in rows if r.get("strict") not in (None,"0") or r.get("publishable") not in (None,"0")]
    print(fn,len(rows),"非0:",len(bad))
PY
```

结果：五表均为 0，`strict=0`、`publishable=0` 纪律保持。

## 2. 等级分布（只用 evidence_grade）

- units-yunnan：A 10／B 3／C 2
- exact-widths：A 1／B 1／C 3
- fabric-new：B 1／C 5
- mourning-measures：A 1／B 5／C 4；档位：明确数值 2／约数 1／无尺寸 7；firsthand：否 8／部分 2
- conversion-audit：A 4／B 2／C 2／—（政策条目 1）

## 3. “表内不换算”抽查

对 `exact-widths.csv`、`fabric-new.csv`、`mourning-measures.csv` 的 `size_text`／`size_num` 字段检索“厘米”，命中 **0** 条。
所有含厘米的表述只出现在 `units-yunnan.csv` 的**原文引用**与 `conversion-audit.csv` 的**审计**中。
`CV08` 明文写入“禁止以现代市尺倒推旧尺”，并说明倒推会产生 5%—13% 的系统偏差。

## 4. 双视口验收（1280／390）

```bash
python3 render_report.py   # report/index.html 45 条
python3 shoot.py
```

输出：

```
1280 scrollWidth 1280 clientWidth 1280 no-overflow
390  scrollWidth 390  clientWidth 390  no-overflow
```

截图（均在 `report/`）：

| 文件 | 尺寸 | 说明 |
|---|---|---|
| view-1280.png | 1280 全页 | 无横向溢出 |
| crop-view-1280.png | 1280×900 | 首屏：标题、口径条、五卡计数、U01／U02 |
| view-390.png | 390 全页 | 无横向溢出 |
| crop-view-390.png | 390×844 | 首屏：计数卡改双列，dl 改单列堆叠 |

目视复核：390 下计数卡 2 列、`dl` 单列、长引文自动换行、无截断与重叠；1280 下五卡一行、`dl` 两列对齐。

## 5. 内容自检（可复现性）

`build_tables.py` 数据即常量，重跑两次产出相同字节（本次记录）：

```
a33e06678a8e3c7916ddb0dd01c8f004  conversion-audit.csv
43ff1d511c0f8f2c031e88a80ff5884f  exact-widths.csv
d5b91500e4f0b120a8727fddf89cb555  fabric-new.csv
d39e871471ccfbae86195a6026584903  mourning-measures.csv
36c23086daf57673f3a5d8419f2be45c  units-yunnan.csv
```

## 6. 纪律自检

- 未推送、未联系任何机构或个人、未登录任何平台、未绕任何墙。全部来源为公开网页。
- 未用现代市尺倒推任何旧尺尺寸；未把 cm 反推成尺。
- 每条原文均可回溯到 `source_id → url`；转引（U09）与回忆（G03／G04／G19 引文）已标 `record_type`。
- 冲突未做调和：U08 自身 32／37.6 并存、M01／M02（八尺／六尺）与 M03（三尺五）并存、甸南围腰 72 与 14／16 厘米并存（另见 r20-dimensions 的冲突表）。

## 7. 未通过项（如实记录）

| 判据 | 状态 |
|---|---|
| (2) 围腰逐县精确宽 | **未闭合**，仅 1 条约数 + 1 条衣尾 |
| (3) 一套新娘装用布丈数 | **0**，只有件数／工时／价钱 |
| (4) 孝服尺幅（已分档） | 明确 2 档（八尺／六尺）＋约数 1 档（三尺五）＝3；**第一手实测仍为 0**，尺制 unknown |
| (5) 老尺实物照／检定记录 | **0**，只有一条论文括注 37.6 厘米 |
