# atlas-collection-r18-jianchuan-hills

剑川**山区与半山区**的大面积采集（不绘图）。范围按乡镇铺开：

- **马登镇**（含镇区街天、文屏村、未落实行政村的木雕匠人）
- **羊岑乡**
- **弥沙乡**（弥井村等）
- **象图乡**（丰登村等）
- **沙溪镇北部村**：北龙、四联、长乐、石龙（含石宝山歌会场地）
- **金华镇外围村**：文榜、双河、庆华，及其他未覆盖行政村（本批另得桑岭村）

场合覆盖：赶街、本主节、火把节、石宝山歌会、木雕与土陶工匠日常、山区背运与劳作、婚礼。

- 基线判重：`atlas-index-r2/docs/atlas-index-v2b/image-ledger.csv` 及同仓 `atlas-collection` / `atlas-archive-r8` / `atlas-evidence-index` / `atlas-texts-r8` / `atlas-overseas-r8` / `atlas-form-pilot` 全部 CSV —— 合并 **17,592 SHA256 / 14,377 dHash**（含 R13 坝区·南片·剑川三账与 R14/R16 各账）。
- 判定：`strict_delta` 与 `publishable_delta` **一律 0**；证据强弱只用 `evidence_grade`（A/B/C/D）。
- 纪律：不推送、不联系机构、不登录、不绕墙；无原文村籍依据的图像不入册，不以邻村、镇区或彝族村图充白族账。
- 缺证据写缺：年龄、婚况、族属一律 `未注`，不推断。

## 结果

| 指标 | 值 |
| --- | --- |
| 净新幅数 | **32**（A 7 / B 12 / C 8 / D 5） |
| 目标格 | 38（19 个有图格 + 17 个仍 0 格） |
| 已回填格 | **10** |
| 仍为 0 的格 | 17（逐格写明原因，见 `gap-fill-report.csv`） |
| 候选判重 | 56 件 → 纳入 32、排除 24 |
| strict / publishable | 0 / 0（全部 internal-only） |

按乡镇：马登镇 8 幅（3/4 格有图）、弥沙乡 2 幅（1/2）、象图乡 1 幅（1/2）、沙溪镇 20 幅（4/7）、金华镇 1 幅（1/4）、**羊岑乡 0 幅**。

仍为 0 的村：**羊岑乡全部村**（兴文、中羊/六联/石登）、**沙溪镇北龙村、四联村、长乐村**、**金华镇文榜村、双河村、庆华村**、马登镇太平/甸所/后坪等、弥沙乡弥新村等、象图乡象图村/江头村。

## 表清单

| 文件 | 内容 |
| --- | --- |
| `evidence.csv` | 32 条入册证据（原文摘句、村籍依据原文、构件、视角、着装状态、判读备注、权利、双指纹、等级、场合格） |
| `image-delta.csv` | 32 条净新增量（`net_new=1`，strict/publishable 均 0，附原图注与村籍原文） |
| `dedup.csv` | 56 件候选全量判重（纳入 32 + 排除 24：prior-round 9、no-dress 6、dup-family 5、dup-near 2、dup-dhash 1、out-of-scope 1） |
| `review.csv` | 32 条复核（服饰可见度、年龄婚况"未注"、strict/publishable 判定、裁决） |
| `sources.csv` | 19 个来源族（14 个入册族 + 5 个留档未入册族） |
| `literature.csv` | 10 条文本依据（不计幅） |
| `search-log.csv` | 36 条检索/抓取记录（含反爬与失败说明） |
| `coverage.csv` | 21 行乡镇×村×场合格的回填矩阵 |
| `gap-fill-report.csv` | 17 个仍 0 格的逐格原因 |
| `build_report.py` | 离线报告构建器（读本目录 CSV + `report/thumbs/`，输出 `report/index.html` 与双视口验收页） |
| `handover.md` / `verification.md` | 交接与验收 |

## 复现

```bash
cd docs/atlas-collection-r18-jianchuan-hills
python3 build_report.py                      # 读 CSV + thumbs，生成 report/index.html
```

重算指纹：`build/atlas-collection-r18-jianchuan-hills/` 内 `fetch.py`（SHA256 + 16 位 dHash，sips 9×8）、`admit.py`（对基线判重）、`gen_tables.py` / `gen_dedup.py` / `gen_aux.py` / `gen_aux2.py`（各表生成）。`build/` 与 `docs/*/report/` 均被 `.gitignore` 忽略。

## 已知局限

- **羊岑乡全 0**：公开报道中该乡可视素材集中在彝族村（杨家村、大坪子、大佛殿）与马帮文旅（兴文村便装劳作、访谈），白族村服饰图在公开页未取得。
- **北龙村全 0**：新华社沙溪组稿确有"北龙村村民在黑潓江边放羊/在田里干农活"图注，但所取页面图注与图未能逐帧绑定，按"宁可缺、不猜配"处理。
- **长乐村火把节 blocked**：今日头条图文反爬返回 0 图（正文可读、图不可取）。
- **土陶全 0**：剑川土陶工坊集中于甸南镇，不在本轮山区范围。
- 弥井村、石龙村、石宝山歌会三处基线已有较强覆盖，本批按净新计，重复帧全部剔除。
