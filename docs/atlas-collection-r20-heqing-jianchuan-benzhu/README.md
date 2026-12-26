# 第二十轮 · 鹤庆／剑川 本主巡境专项（第二轮攻坚）

本目录只做两件事：把上一路记成 0 的鹤庆、剑川补齐到“能拿出什么就到什么”，并把上一路整组弃用的观远图集单独存一册。
**净新 20 幅（剑川 13／鹤庆 7）**，另单列 **31 幅无村名**。strict 与 publishable 一律 0，分级只用 `evidence_grade`。

## 一句话结论

- **鹤庆本主出巡：仍为 0 幅。** 不是没找到，是县内四个庙会的官方稿自己写明已转为集市、对歌、非遗展演；旧稿里最贴近的一条（大理日报洪松平《白族接本主》，“鹤庆县安乐村 2015 年”）页面图加密取不到。
- **鹤庆拿到的是制度证据，不是出巡图**：甸北轮值表 6 条村名日期、松桂十三村迎送链 12 站次、西山片三村（马厂／新峰／安乐）仍在迎送、西山庙会正月十八“本主归位”。
- **剑川拿到 13 幅太子会巡游与仪仗**（唢呐队／执旗／纸扎兽灯／花车童男童女／霸王鞭／斋奶念佛／太子行像／沙溪太子骑马），但那是佛事游四门，**不入本主账**，场合栏逐帧写“太子会”。
- **剑川本主巡境：仍为 0 幅。**

## 目录

| 文件 | 内容 |
|---|---|
| `evidence.csv` | 主账 20 帧（30 列，沿用 r20 本主仪仗账口径） |
| `artifacts.csv` | 器物 20 类（剑川 14／鹤庆 6） |
| `roles.csv` | 队伍角色 15 个（含岗位装） |
| `villages.csv` | 逐村 22 行，含记 0 的村 |
| `literature.csv` | 制度原文 13 段（轮值表、迎送链、仪仗次第、会期场地） |
| `unknown-location.csv` | 观远《本主节全纪实（一）》31 幅，无村名，单列不计 |
| `sources.csv` / `search-log.csv` / `blocked.csv` | 18 来源族 / 13 检索式 / 8 处受阻 |
| `dedup.csv` / `hashes.csv` | 197 候选逐幅 sha256 + dHash 判重 |
| `review.csv` / `image-delta.csv` | 逐帧复核 / 增量口径 |
| `included/` | 主账 20 帧 |
| `unknown-location/` | 无村名册 31 帧 |
| `report/` | 离线单文件报告（图内嵌 base64，无外链） |
| `qa/` | 1280×900 与 390×844 双视口截图 + `offline-qa.json` |
| `scripts/` | baseline / harvest / dedup / build_* / qa，可重跑 |

## 关键数字

- 去重基线：8227 sha256 / 7710 dHash / 9065 URL（13 个兄弟工作区 CSV 汇总，含上一轮 r20 候选池）。
- 候选 197 幅 → 主账 20、无村名册 31、旧账／上一轮已见 30、其余为非主题场合（石宝山歌会、青姑娘节、他县本主节、横幅彩条）。
- 尺寸门槛 480×320；本轮所有帧 550×356 以上，最大 1080×809。

## 三条止点（写死在报告第九节）

1. 官方口径已转：县融媒 2026 正月十五稿、千感灵稿、非遗稿全文均无出巡环节。
2. 旧稿关键页取不到图：搜狐加密 `data-src`（B-01／B-03）、美篇 JS 壳（B-02）、新浪 2015 图仅 450px（B-04）。
3. 西山片三村仍在迎送，但零公开图；已在 `villages.csv` 记 0，不用别村图顶替。

## 权利

全部为公开网页可见图像，未获授权：`rights=public-web-research-only`。仅作离线研究比对与图录索引，不转载、不商用、不推送、不联系机构。

## 重跑

```bash
python3 scripts/baseline.py        # 汇总兄弟工作区基线 → .baseline-*.txt
python3 scripts/harvest.py         # 按 pages.json 抓图 → candidates/ + candidates.jsonl
python3 scripts/dedup.py           # sha/dHash 判重 → hashes.csv
python3 scripts/build_evidence.py  # 主账 → evidence.csv + included/
python3 scripts/build_ledgers.py   # 器物/角色/逐村/原文/来源/检索/受阻
python3 scripts/build_unknown.py   # 无村名册 → unknown-location.csv
python3 scripts/build_audit.py     # dedup.csv / review.csv / image-delta.csv
python3 scripts/build_report.py && python3 scripts/qa.py
```
