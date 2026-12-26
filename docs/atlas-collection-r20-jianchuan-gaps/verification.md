# R20J 验收记录

验收日：2026-12-26　验收人：本轮执行者（自验）　范围：`docs/atlas-collection-r20-jianchuan-gaps/`

## 一、双视口

离线报告由 `build_report.py` 生成到 `build/atlas-collection-r20-jianchuan-gaps/offline-report/index.html`
（`build/` 在 .gitignore 内，不进仓），截图留档在 `verification/`。

| 文件 | 视口 | 内容 |
|---|---|---|
| `verification/qa-1280.png` | 1280×2000 | 首屏：标题、本轮结论、6 个指标、24 格结论表 |
| `verification/qa-1280-full.png` | 1280×3940 | 整页：含落点覆盖、18 个来源族、13 幅图版、场合分布、方法与边界 |
| `verification/qa-390-a.png` | 390×1450 | 移动端首屏：指标卡两列、24 格表按 7 列压缩换行 |
| `verification/qa-390-b.png` | 390×8130 | 移动端整页：表格不横向溢出，图版降为单列 |

生成方式（headless Chrome，不依赖 GUI）：

```sh
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
cd build/atlas-collection-r20-jianchuan-gaps
"$CH" --headless=new --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=1280,2000 --screenshot=../../docs/atlas-collection-r20-jianchuan-gaps/verification/qa-1280.png \
  "file://$PWD/offline-report/index.html"
"$CH" --headless=new --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=1280,4000 --screenshot=/tmp/f1280full.png "file://$PWD/offline-report/index.html"
"$CH" --headless=new --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=390,1450 --screenshot=../../docs/atlas-collection-r20-jianchuan-gaps/verification/qa-390-a.png \
  "file://$PWD/qa-frame390.html"
"$CH" --headless=new --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=390,9200 --screenshot=/tmp/f390full.png "file://$PWD/qa-frame390.html"
# 整页再按内容末端裁切（390 → 8130px，1280 → 3940px）
```

**本轮踩到的两个坑（下轮直接用）**

1. headless Chrome 的窗口最小宽度约 500px，`--window-size=390,1450` 直接截 `index.html` 会按 ~500px 排版，
   右侧被裁、看着像横向溢出。必须套一层 `qa-frame390.html`（iframe 固定 `width:390px`），内文档才按 390 排版。
2. iframe 的 `height` 要大于实际内容高度，否则下半段空白或截断；本轮先用 9200px 拍，再用
   “逐行与页面底色 `#faf9f7` 求差”的方法定位内容末端（8094px），裁到 8130px。
3. 390 宽度下 5 列表格（来源族）会把行撑得很高，用 `.wide{display:none}` 在窄屏隐藏“名称”列，
   其余列 `table-layout:fixed` ＋ `overflow-wrap:anywhere`，才不横向溢出。

## 二、检查项

| 项 | 结果 |
|---|---|
| 24 格是否每格都有一行结论 | 是（`gap-fill-report.csv` 24 行 + 1 行未注记录） |
| filled / no_source 计数是否与 evidence 一致 | 是，filled 5 格共 12 幅 + 未注 1 幅 = 13 幅 |
| 是否有无村籍依据却落村的记录 | 无；弥沙乡 1 幅落乡级、歌会 1 幅落县级，均在 `limits` 与 `coverage.csv` 注明 |
| strict / publishable 是否全 0 | 是（`evidence.csv` 第 41、42 列全 0） |
| 是否只计净新 | 是；202 候选 → 13 入账，68 条 dHash≤4 判旧、2 条 sha 命中、其余主体不符或过小 |
| 是否与 r19／r20 男性工匠轮重复 | 无；寺登村木雕匠人、甸南制陶（sha 完全一致）均已剔除 |
| 表格编码 | 全部 UTF-8 无 BOM、LF、逗号分隔、字段内无换行 |
| 表与图是否一一对应 | 13 条记录 ↔ `evidence/R20J-001…013.jpg` |

## 三、遗留

- 19 格 no_source 不是“没找”，是公开页确无着装人物图；逐格原因见 `gap-fill-report.csv` 的 `reason`。
- 三河村仍缺“本主节／丧葬”场合图；石龙村缺“火把节”当日本村影像（现有为传习与展演）。
- 弥沙村、大邑村只有乡级街天图，村级仍空白。
