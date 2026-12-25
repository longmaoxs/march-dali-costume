# r18 · 巍山·漾濞·永平：山区日常与背运劳作采集（只采集，不绘图）

本轮在大理白族服饰图鉴项目中负责 **巍山县、漾濞县、永平县** 的公开图文采集，重点补山区日常与背运劳作，并把巍山彝族与白族混居区里**不能证白族**的图单列。按要求**不绘图、不推送、不联系机构、不登录、不绕墙**；`strict` 与 `publishable` 一律 0，结论只用 `evidence_grade`。

## 一、范围

| 县 | 乡镇／片区 | 指定场合 |
| --- | --- | --- |
| 巍山 | 庙街镇、大仓镇、南诏镇（巍山古城）、永建镇 | 小吃节与古城市集、庙街本主节／接三公主、火把节、婚礼、赶街 |
| 漾濞 | 苍山西坡（苍山西镇）、平坡镇、太平乡、龙潭乡 | 核桃节与山区劳作、火把节、村歌 |
| 永平 | 杉阳镇、厂街乡、龙门乡 | 博南古道、博南文化节、火把节、赶街 |

## 二、做法

1. `sources.csv` 登记 52 个公开来源页（县级融媒与县政府 14、州级文旅与州级媒体／政府 9、省级及以上 13、商业门户与转载 7、行业／民族文化／高校网站 6、个人博客与游记 2、学习平台 1）。
2. `harvest.py` 抓正文配图到 `evidence/cache/atlas-collection-r18-weishan-yangbi-yongping/`（Git 忽略），逐图算 SHA-256、dHash64、宽高、字节。
3. `scan_baseline.py` 扫本机 6 个兄弟工作区图片文件，并入 `atlas-index-r2/docs/atlas-index-v2b/image-ledger.csv`，作为去重基线（SHA-256 精确 + dHash64 汉明距离 ≤ 6）。
4. `dedup.py` 逐图比对出 `dedup-raw.csv`。
5. `make_sheets.py` 把新候选拼成带编号的检索表，**逐图人工阅图**（15 张检索表 + 3 张放大复核表）。
6. `review_build.py` 落 `review.csv`（全部候选）与 `evidence.csv`（仅 A/B）、`image-delta.csv`（县×乡镇）。
7. `build_report.py` 生成 `report.md` 与单文件 `report.html`，并做一致性校验；双视口验收见 `verification.md`。

## 三、结果

| 项 | 数值 |
| --- | --- |
| 候选图 | 488 |
| **净新（A＋B）** | **61** |
| A 白族可证 | 2 |
| B 民族未定／非白族盛装（单列） | 59 |
| C 剔除（无服饰主体／版面／景物／产品） | 364 |
| D 剔除（旧库同字节 36、旧库近似 8、候选内重复 19） | 63 |
| strict / publishable | 0 / 0 |

B 的构成：彝族（原文可判）41、民族未定 16、回族（原文可判）2。

**核心结论**：三县都是彝族自治县或彝族回族自治县，公开图文里的民族盛装主体几乎全是彝族（打歌、大刀舞、火把节、长街宴），其次是回族；白族可证的实拍图在本轮 52 个来源里**一幅也没有**，唯一可证白族服饰的是天摩牙寺三公主殿塑像两视角（原文“三公主着白族服饰，左右各一白族少男少女”）。这与“巍山彝族与白族混居”的现实并不矛盾——白族人口在乡镇中占比小（如大仓镇白族 619 人、彝族 10966 人），且白族服饰在这三县的公开报道里基本不被单列。

## 四、文件

| 文件 | 说明 |
| --- | --- |
| `sources.csv` | 来源页登记（发布者、作者、日期、乡镇、民族语境、授权状态） |
| `literature.csv` | 11 条文献／概况，给“村籍与民族构成”做依据（含乡镇概况白族人口数） |
| `search-log.csv` | 22 次检索留痕，含 1 次空结果与 3 处反爬拦截 |
| `review.csv` | 488 幅逐图复核（含 D 级剔除理由、原图注、作者、媒体、日期） |
| `evidence.csv` | 61 幅净新证据（A/B、场合、族属依据、村籍依据、授权、SHA/dHash/尺寸） |
| `image-delta.csv` | 县×乡镇增量表 |
| `report.md` | 版面报告（Markdown，随表提交） |
| `evidence/cache/…/report.html` | 同内容单文件 HTML（图片内嵌，可离线看，Git 忽略） |
| `verification.md` | 构建校验 + 断网双视口验收记录 |
| `handover.md` | 交接：清了什么、没清什么、下一轮怎么走 |

脚本：`scan_baseline.py`、`harvest.py`、`dedup.py`、`make_sheets.py`、`review_build.py`、`build_report.py`。

## 五、缺口

- **白族实拍为零**：不是漏采，是公开页里没有。下一轮要走“白族自己的场合”，见 `handover.md`。
- **漾濞太平乡、龙潭乡，永平杉阳镇、龙门乡**：连 B 级也没有；杉阳古镇稿（P06）被今日头条反爬拦截，已在 `sources.csv` 与 `report.md` 如实记录。
- **婚礼**：三县公开图文均未找到婚礼现场图，仅文献可佐。
- **反爬拦截**：今日头条 `m.toutiao.com` 全部返回验证页（W10、W21、Y01、Y07、P06）；手机搜狐图床加密（P07）；学习强国、彝族人网之外的 JS 渲染页（W14、W17、Y14、P05）取不到图。
- **授权**：61 幅全部为“未授权”（媒体版权图／政府网站资料图／网站转载图／高校网站图），只作内部研究比对。

## 六、复现

```bash
/usr/bin/python3 docs/atlas-collection-r18-weishan-yangbi-yongping/scan_baseline.py
/usr/bin/python3 docs/atlas-collection-r18-weishan-yangbi-yongping/harvest.py
/usr/bin/python3 docs/atlas-collection-r18-weishan-yangbi-yongping/dedup.py
/usr/bin/python3 docs/atlas-collection-r18-weishan-yangbi-yongping/make_sheets.py      # 人工阅图
/usr/bin/python3 docs/atlas-collection-r18-weishan-yangbi-yongping/review_build.py
/usr/bin/python3 docs/atlas-collection-r18-weishan-yangbi-yongping/build_report.py     # exit 0
```
