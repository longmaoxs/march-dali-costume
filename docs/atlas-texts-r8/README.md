# atlas-texts-r8 · 民国及以前白族服饰文献与历史图版采集

独立文献采集工作区，只读参照 `atlas-collection` 第2–6轮 `literature.csv`、`atlas-evidence-index` 既有索引与 `atlas-evidence-index/docs/atlas-rounds-r3r4/next-evidence-priorities.csv`，避免重复；不修改旧账、不推送、不联系机构、不登录、不绕限制。

## 一、范围与口径

- **采集对象**：民国及以前西方与中国考察记、民族调查资料、地方志与学术论文中的白族（历史称名：白人、白民、民家、民家子、Min-kia / Min-chia）服饰图版、图注与历史来由文字；辅以可公开核对的后续学术摘要/开放全文。
- **优先通道**：Internet Archive 公开扫描与全文、国家图书馆公开馆藏记录/中华古籍资源库记录、Wikisource 公开录文、研究机构开放 PDF、公开学术平台摘要。
- **图版与文字分列**：`plates.csv` 只列图像证据；`literature.tsv` 的 `evidence_type` 标注 `image-plate` / `text-narrative` / `abstract` / `catalog/stop-point`，明确区分图像与文字叙述。
- **原文摘录**：只摘必要片段，不复制受版权限制全文；所有 `quote` 为短摘录。
- **权利**：5 幅图版原著均出版于 1761–1883 年，属公有领域；扫描来自 Internet Archive 公开页。仍按内部研究口径管理（`strict=0`、`publishable=0`），不将扫描平台条款视为额外授权，不对外发布。
- **严格与可发布**：均净增 0。图版不建立现代支系级归属；《皇清職貢圖》「白人」为跨府官修分类，Garnier pl. XLIII 为多族群混合场景，Colquhoun 图题称 Tali 的 Min-kia/Min-chia，均不作甸北/甸南/周城等现代支系断言。

## 二、交付文件

| 文件 | 内容 | 行数/规模 |
| --- | --- | ---: |
| `literature.tsv` | 文献/出处 17 行：图版主行、文字叙述、公开摘要、止点 | 17 行 × 18 列 |
| `plates.csv` | 图版清单：出处、页码/图版号、原图题注、部件、哈希、权利、边界 | 5 行 × 35 列 |
| `review.csv` | 逐图版复核与排除/止点复核 | 12 行 × 19 列 |
| `sources.csv` | 来源家族 14 条 | 14 行 × 12 列 |
| `report-image-map.csv` | 报告逐图原件/内嵌显示副本 SHA-256 映射 | 5 行 × 10 列 |
| `build_report.py` | 可复跑：表间校验、图版哈希/去重基校验、生成单文件离线报告 | — |
| `scan_baseline.py` | 可复跑：扫描本机兄弟工作区/主仓旧图 SHA-256 与 dHash 基线 | — |
| `handover.md` | 交接：净新图版、关键发现、下游接入、止点与下一步 | — |
| `verification.md` | 核验记录：表完整性、哈希、基线去重、离线双视口验收、止点 | — |

图版原件与报告只留在 Git 忽略目录 `evidence/cache/atlas-texts-r8/`：

- 原件：`evidence/cache/atlas-texts-r8/originals/TX8-P01..P05_*.jpg`
- 单文件报告：`evidence/cache/atlas-texts-r8/report/atlas-texts-r8-report.html`
- 显示副本：`evidence/cache/atlas-texts-r8/report/display/TX8-P01..P05.jpg`
- 离线验收：`evidence/cache/atlas-texts-r8/offline-qa.json`

## 三、净新图版（5 幅，全部公有领域）

| 图版 | 来源 | 年 | 原图题注/定位 | 净新与边界 |
| --- | --- | ---: | --- | --- |
| TX8-P01 | 《皇清職貢圖》卷七（欽定四庫全書薈要本，IA `06078151.cn`） | 1761 | 景東等府白人；卷七第十六葉 | 清代官修「白人」男像；说文称「又稱民家子」；跨府分类，非支系级 |
| TX8-P02 | 同上 | 1761 | 景東等府白人婦；卷七第十六至十七葉 | 与 P01 成对；包頭垂带、长袖交領上衣、圍腰/裙、綁腿/褲、提籃抱雞 |
| TX8-P03 | Garnier, *Atlas du voyage d'exploration en Indo-Chine*, 2e partie, pl. XLIII（IA `gri_33125013762170`） | 1873 | COSTUMES DU ROYAUME DE TA-LY | **混合场景**（Man-tse、Pa-y、Penlis、湖上渔妇、穆斯林兵士等）；只作 Ta-ly 语境图版，不逐人归 Bai |
| TX8-P04 | Colquhoun, *Across Chrysê*, Vol. II, plate facing p.258（IA `acrosschrysbeing02colq`） | 1883 | TYPES OF MIN-KIA (OR MIN-CHIA) AT TALI | Tali 的 Min-kia/Min-chia 三种人物类型；刻版画，群像未逐人注 |
| TX8-P05 | 同上，Vol. II, p.275 页中插图 | 1883 | MIN-CHIA WOMEN AND CHILDREN | Tali Min-chia 妇女与儿童；包頭、长袖上衣、圍腰/裙、綁腿、布鞋；刻版画 |

去重结果：扫描本机兄弟工作区与主仓共 12,969 个图像文件，得 7,171 个唯一 SHA-256、5,721 个唯一 dHash；5 图版 SHA-256 均未命中基线，dHash 最近距离 11–15（阈值 ≤6），图版间 SHA/dHash 唯一，判定**净新 5 幅**。

## 四、关键文献发现

1. **元代《雲南志略》**（李京，Wikisource）：〈諸夷風俗〉白人条把「纂組文繡」追溯到唐太和南诏掠成都工技，并记「男女首戴次工…覆以黑氈」「裹以攢頂黑巾」「耳金鐶，象牙纏纒臂」「衣繡方幅，以半身細氈為上服」。
2. **清代《皇清職貢圖》卷七**：白人条称「其先居大理白崖川…又稱民家子」「風俗衣食悉倣齊民…亦有纏頭跣足衣短衣披羊皮者」；白人/白人婦对开图版可直接对照。
3. **传世《南詔野史》胡蔚本·白民条**：白民有阿白、白兒子、民家等名，「女鑲邊衣，以銀花銀吊為飾」「婦女出門，携傘障面，謂之避嫌」；民国《大理縣志稿》卷三几乎全引。
4. **民国《大理縣志稿》卷三〈土籍〉**：白民/民家子条「女鑲邊衣，以銀花、銀吊為飾」；另引阮元声《南詔野史》记旱僰夷「男青布裹頭，簪花」「婦女…盤髮辮紅綠包頭，飾以五綵線鬚，衣五色衣，桶裙繡邊」。
5. **1873 Garnier**（pp. 518–519）：Ta-ly 东岸 Min-kia/Pen-ti，妇女不缠足，男女青年戴「bonnet orné de perles d'argent」，自注参看 Atlas 2e partie pl. XLIII。
6. **1883 Colquhoun**（pp. 257–258、262、275）：Ta-li 湖周遭为 Min-kia/Min-chia（「native families」），并获 Min-chia 妇孺照片；图版提供晚清 Tali Min-kia 成组形象。
7. **1904 Gervais-Courtellemont / 1908 Johnston / 1913 Kingdon-Ward**：分别记 Minchia 妇女银铃帽饰/杜鹃花簪发、Min-chia 名称释读、滇西北 Minchia 高耸深蓝包頭与少女金属钉小帽/领饰；均为泛称或滇西北材料，非大理支系级。
8. **学术线索**：肖丽琼（2005）摘要给出青铜时代—唐初—南诏大理国—元—明至民国的分期框架；董淑涛（2019）开放全文记民家支系环洱海分布、内束腰/围腰/飘带三条腰带及内束腰约 15cm×180–200cm、三滴水层叠结构、五色腰带传说。

## 五、复跑与校验

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-texts-r8
python3 docs/atlas-texts-r8/scan_baseline.py
python3 docs/atlas-texts-r8/build_report.py
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-texts-r8/report/atlas-texts-r8-report.html").resolve())) + "; const expectedImages = 5;")'
  cat evidence/cache/atlas-texts-r8/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-texts-r8/report/offline-qa.json evidence/cache/atlas-texts-r8/offline-qa.json
```

离线验收：1280/390 两视口断网（`navigator.onLine=false`）并禁用缓存，5/5 `data:image/jpeg` 全部 `decode()` 成功，外部链接 0、外部资源 0、无横向溢出。

## 六、止点

1. NLC《滇西邊區考察記》（方国瑜，1943）在线读书需读者登录，未登录取全文。
2. HathiTrust《In the Far East》（1883）全文页直接访问 403/超时，未取得原页。
3. Fitzgerald《The Tower of Five Glories》（1941）PAHAR PDF 403、Open Library 无电子版，版权仍在，未绕。
4. 肖丽琼（2005）仅公开摘要，CNKI 全文/图版需机构或付费。
5. NLC《皇清職貢圖》武英殿本仅核著录（未下載），本报告图版据 IA 四庫全書薈要本。
6. Gallica/BnF 图版页被 Cloudflare 拦截，未绕，改用 IA/Wikisource 公共本。
7. 《服裝學報》2026〈从《皇清职贡图》探析清代云南地区的罗罗服饰〉研究彝族罗罗而非白族，已排除，避免混入。
