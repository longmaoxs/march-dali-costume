# 验收记录 — r20-ethnic-audit

验收时间：2026-12-26　｜　分支 `longmaoxs/atlas-texts-r8`　｜　执行环境 macOS（本地）

## 1. 数字一致性

| 检查项 | 实测 | 期望 | 结果 |
|---|---|---|---|
| 段内记录（1935.50.3714–3847 逐号探测） | 134 | 134 | ✅ |
| 贴身服饰件（校正行数） | 70 | 与 `ethnic-audit.csv` 行数一致 | ✅ |
| `ethnic-audit.csv` 行 / 列 | 70 / 28 | 70 / 28 | ✅ |
| `questionable.csv` 行 | 5 | 5 | ✅ |
| `lesing-itinerary.csv` 行 / 列 | 8 / 10 | 8 / 10（列数为 10，无错列） | ✅ |
| 结论分布 | 可判白族 0／可判非白族 63／两属皆像 5／无法判 2 | 合计 70 | ✅ |
| evidence_grade | A 41／B 28／C 1 | 合计 70 | ✅ |
| 每行均写「靠哪一条判」 | `verdict_basis` 空值 0；①63、①③5、无 2 | 无空 | ✅ |
| 形制判断列空值 | 0 | 0 | ✅ |
| strict / publishable | 0 / 0 | 一律 0 | ✅ |

## 2. 影像门槛（400px，不放宽）

- 有影像 42 件，`min(width)=458`、`min(height)=121`（121 高者为流苏条状件，宽度 800，按项目惯例以宽度卡门槛）。
- 无影像 28 件：一律降为 B/C 级，`image_file` 为空，不以「看着像」补判。
- 42 幅影像 sha256 **全部唯一**（42/42），目录内无重复。
- 净新 42 幅：与仓库内既有影像（git 跟踪的全部 jpg/png/webp）sha256 逐一比对，无命中。
- **重叠披露**：42 幅中有 11 幅与上一轮 `atlas-collection-r20-smvk/images/` 同号（3721、3722、3723、3734、3753、3761、3843、3844、3845、3846、3847）。
  上一轮存的是 120–160px 缩略图（低于 400px 门槛），本轮取的是 600–1000px 的可用版本，故按「可用分辨率首份」计净新；
  若按「同号即不新」的严口径，净新应记 31。两种口径的差额已在 `ethnic-audit.csv` 的 `net_new` 列按前者标注。
- 授权：全部 CC BY-NC-ND（馆方 `Erkännande-Ickekommersiell-Inga bearbetningar`），仅作证据留存，不随报告再分发。

## 3. 双视口验收（1280 / 390）

```
1280: images=5 broken=0 <400px=0 scrollWidth=1280 clientWidth=1280
1280: tables=4
 390: images=5 broken=0 <400px=0 scrollWidth=390  clientWidth=390
 390: tables=4
PASS 1280/390
```

- 横向溢出：`scrollWidth == clientWidth`，两档均无。
- 破图：0。页面内图片宽度均 ≥400px。
- 宽表（12 列）在 390 档用容器横滑承载，页面本身不撑破。
- 截图：`qc/report-1280.png`（1280×14675）、`qc/report-390.png`（390×27480）。
- 浏览器：本机 Google Chrome（Playwright `channel="chrome"`；本地 ms-playwright 缓存缺 headless shell，改用系统 Chrome，未改动项目约定）。

## 4. 证据链抽查（人工目视核对）

| 件号 | 卡上原文（目视） | CSV 写入值 | 结果 |
|---|---|---|---|
| 3714 | `Hsi-o Lo-lo.` ＋ `H 3714 — 3847 insamlade av prof. F. Lessing 1933 i Yunnan och Indochina` | 同 | ✅ |
| 3723 | `Krage för kvinnodräkt … Dekorerad med silverprydnader. Hsi-o Lo-lo.` | 同 | ✅ |
| 3729 | `Flickskor, 1 par … Da-ming-an (Damian).` | 同 | ✅ |
| 3735 | `Byxor till kvinnodräkt … Da-ming-an (Damian).` | 同；并记现代记录 Tonkin/`man` 双错 | ✅ |
| 3753 | `Förkläde … Tai Kaw` | 同 | ✅ |
| 3829 | `Nrs 3829-3842 utgöra en annamitisk …` | 同 | ✅ |

- 卡片 OCR 后逐条目视核对族名/村名行；OCR 抖动（如 `Hsi-o La-lo`、`Tai Sa`）不直接入表，以目视为准。

## 5. 地方对应关系的风险披露

- `Da-ming-an (Damian)` → 元江大明庵村为**同名推定**（B 级）：依据是（a）卡上村名拼写与「大明安」旧称吻合，
  （b）同批 `Yuan-djiang` 材料与之相邻，（c）元江县政府页明确该村在元江县城南 3 km。**未取得村籍原文**，
  故第 3 行 itinerary 与 8 件 Da-ming-an 条目的 B 级评级均按推定处理，未升为 A。
- 若该村名另有同名地，`Da-ming-an` 簇（9 件）应回退为「无法判」；此风险已在 `handover.md` 列为待办。

## 6. 采集边界

- 仅访问馆方公开目录 API／对象页与政府、媒体公开网页；未推送、未联系机构、未登录、未绕墙。
- 未使用任何付费或需登录的数据源。
- 逐日行程未能在公开渠道获得（馆方明言记录在馆内档案），已在行程表第 8 行如实标注，未编造。

## 7. 复现

见 `README.md` 第 5 节；脚本幂等，缓存位于 `cache/`（已 gitignore）。
