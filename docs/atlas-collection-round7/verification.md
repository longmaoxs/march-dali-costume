# 离线与哈希核验

2026-12-20 CST。以下核验针对最终提交文本与忽略目录中的报告/原件；未改原账。

## 1. 原件与增量表

- `evidence.csv` 34 行×42 列，`record_id` 34 个唯一；`sha256` 34 个唯一；`sha_dhash` 34 个唯一；`publishable_delta` 与 `strict_delta` 全 0。
- 逐行读取 `local_path` 原件并重算 SHA-256：34/34 与 `evidence.csv` 的 `sha256` 一致；文件全部存在（`originals/` 共 82 文件：34 净新 + 48 排除候选）。
- 视觉复核覆盖全部 82 条候选；联系表在 `evidence/cache/atlas-collection-round7/qa/`：`dlzbwg_65_contact.jpg`（10）、`dlzbwg_63_contact.jpg`（8）、`dlzbwg_134_contact.jpg`（10）、`dlzbwg_hall_contact.jpg`（10）、`wx_ynmuseum_contact.jpg`（24）、`ynn_contact.jpg`（16）、`ynn_series_contact.jpg`（21）。高风险旧画面另做并排人工复核：`qa/dup_pairs.jpg`（14 对）、`qa/dlzbwg63_vs_old.jpg`（7 对）、`qa/borderline.jpg`（3 对）。
- 旧库查重库：6,202 个 SHA-256、1,718 个 URL、3,918 个旧图 64 位 dHash（扫描 7,323 个图像文件，含轮1–6与索引/form-pilot/主仓 01-evidence/jinhua lane build）。候选内部无同字节/同 dHash 的纳入图；旧库命中以字节或人工并排确认（14 个旧图/同画面）。
  - 同字节 1：`dlz65-04`（鹤庆甸南白族新娘服饰）与 `atlas-form-pilot/build/atlas-form-pilot/images/dn-museum.png` 同 SHA-256（`baseline_exact=yes`）。
  - 同画面 dHash 0–6 且并排确认为同图 13：`dlz65-03`（d=5，白族少女服饰）、`dlz65-05`（d=0，云龙关坪女服）、`dlz65-06`（d=3，白族扎染）、`dlz65-09`（d=0，白族绣花鞋）、`wx-06`（d=0，周城双人）、`wx-07`（d=0/1，周城新郎）、`wx-12`（d=5，绕三灵双人）、`wx-15`（d=2，洱源腊坪近景）、`wx-16`（d=6，剑川金华全身）、`wx-17`（d=0，剑川金华半身）、`wx-18`（d=0，鹤庆甸南全身）、`wx-19`（d=2，鹤庆甸南近景）、`wx-20`（d=1，宾川全身）。另 `wx-08` 小图标与旧库 class-000/hat-000 dHash 0，按范围排除（装饰小图）。
  - 候选内部重复 1：`dlz63-01` 与 `dlz65-01` 同为标题横幅（同 SHA-256），两条均不计数（`dlz65-01` 记 excluded-scope，`dlz63-01` 记 excluded-dup-candidate）。
  - 范围/低相关排除 33：大理州博物馆 134 长图海报 10 幅、白族文化展厅环境照 10 幅、2020 展讯标题/摄影/风光/小图/二维码 5 幅、云南民族博物馆电影截图 6 幅、大理州博物馆栏目横幅+电影剧照 2 幅。
- 纳入图 34 幅：云南省博物馆官网 4 + 云南省博物馆公众号 2020 展讯 10 + 云南民族博物馆馆藏精品 4 + 云南民族博物馆 2025 五朵金花 6 + 大理州博物馆专栏 10；空支系 0。
- `museum-records.csv` 34 行×13 列；`accession_no` 34/34 为“未标”（公开页未刊）；`material` 有值 3/34（4104 麻、贝质/4105 棉、丝绒质/4738 棉质，均云南民族博物馆馆卡原文）；`dimensions` 有值 4/34（云南省博物馆女子套装/绣花背被/绣花香包 3 件“规格”原文，未注单位；云南民族博物馆 4738 长49厘米 宽41厘米）；`era` 明确年代字段 4/34（均云南省博物馆官网：现代3/当代1；另 5530 图注名含“现代”，未计为独立年代字段）；`use_place` 有值 23/34（其中馆卡“使用地”仅 4104/4105/4738 三件，其余为图注型名/正文语境；11 件为未标）；`dimensions`/`material` 逐行原样登记，未由外观补写。
- 支系净增：`dali-yunnan` 18、`dali-zhoucheng` 8、`dali-haidong` 2、`dali-shangguan` 2、`eryuan-laping` 1、`binchuan` 1、`lanping` 1、`dalishi` 1，合计 34；`branch-scope.csv` 36 行合计 34。
- 部件覆盖（按 evidence.csv `parts` 计数）：head 25、under-layer 20、trousers 19、vest 17、shoes 17、apron 16、silver 10、carried 7、sash 7、outer-robe 6、textile 4。
- 最终表哈希（SHA-256）：

| 文件 | SHA-256 |
| --- | --- |
| evidence.csv | `6701d8cfefa350d5440443b47afd9a6d4b3a28d504513a7413bb204c10f1eea1` |
| image-delta.csv | `d6ded9ac39bdc0ae8aa4db3dc3ee62f1c27406c3ff0f1d028340b1db4526b48a` |
| museum-records.csv | `5abaee587f2e8959645d3b17581f1e947b8ad1f37d9938a7748e0eb12daf7e17` |
| dedup.csv | `c1e6d31bb8d93716fadd13f9f41d5e9c4079d7db335d94af7380cd29d9c10033` |
| review.csv | `35c03d4b590d910096d9835631b9d50d3b7225da9633ba00a39114a9debea82f` |
| sources.csv | `5470f627c439973c73cab309ea77c2309b075d0c035140eccf55a91a945d4bb3` |
| literature.csv | `d24161fc1a4a75a8d657852cc1e97fb84168b21582c164376bf4a06673426c05` |
| search-log.csv | `7285c46b835187b16199d51c23ea00c9df77f0a5296132a90d548071c99b8b37` |
| branch-scope.csv | `6e02d3fd22f8c3be9fefafe82da1c7ae958745d4962c48bfbb69e4f8392294e6` |
| people.tsv | `664207cd631197159f89a33052801473ae6e791ef87a1ceb685f07df614dd020` |
| report-image-map.csv | `0732addf1412c286f0f7050f587c4a69e79c6cf63d1d5684378dee2b12d0a3ae` |
| offline-qa.json | `504149b2f285581fda1d17c262e34ea7c7e61f309191d27016e09d45269de42d` |

## 2. 单文件嵌图报告

- 路径（忽略目录）：`evidence/cache/atlas-collection-round7/report/atlas-collection-round7-report.html`
- 字节：2,663,067
- SHA-256：`8d926a02283e61d93a1303a2a5745a4e791d82bd2764e7bdfaefc55304dd646d`
- 图元素：34；全部 `data:image/jpeg;base64` 内嵌；无外部图片、脚本、字体或样式资源；来源 URL 以纯文本显示（`<img src="http` 0、`<script` 0、`<link` 0、非锚点 `href` 0）。
- 逐图映射：`report-image-map.csv`，34 行，SHA-256 `0732addf1412c286f0f7050f587c4a69e79c6cf63d1d5684378dee2b12d0a3ae`；`original_sha256` 与 `evidence.csv` 34/34 一致；`embedded_sha256` 与 `report/display/<record_id>.jpg` 34/34 一致。
- 报告内嵌为等比显示副本（长边 ≤960px JPEG q78），非原件字节；原件完整保存在 `evidence/cache/atlas-collection-round7/originals/`，哈希以原件为准。

## 3. 断网浏览器解码

工具：ego-browser v2.3.1（Chromium CDP）；脚本：`evidence/cache/atlas-collection-round7/verify_offline_run.js`；报告复制到新建空目录后加载，`Network.setCacheDisabled(true)`、`Network.emulateNetworkConditions(offline=true)`；每次 `page.goto(file://…)` 后对 `document.images` 逐一 `img.decode()`。

原始回执（同步复制在 `offline-qa.json`）：

| 视口 | navigator.onLine | images | data:image 内嵌 | decode 成功 | 外部链接 | 外部资源请求 | 页面宽度/视口 |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1280 | false | 34 | 34 | 34 | 0 | 0 | 1280 / 1280 |
| 390 | false | 34 | 34 | 34 | 0 | 0 | 390 / 390 |

- 报告在最终生成后运行同一断网脚本，退出码 0，回执 `task: 图谱续核离线验收 r7 offline-4PpXRr`。
- 报告内“离线核验”提示在重建时读取上一轮回执（同为 34/34 双视口）；最终回执文件为 `offline-qa.json`，数值一致。
- 报告构建后未再改动；若重建（显示副本/生成时间变化），须重跑脚本并更新本节哈希。

## 4. 复现

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-collection-r7
python3 evidence/cache/atlas-collection-round7/baseline_db.py
python3 evidence/cache/atlas-collection-round7/baseline_dhash.py
python3 evidence/cache/atlas-collection-round7/build_dataset.py
python3 evidence/cache/atlas-collection-round7/build_meta.py
python3 docs/atlas-collection-round7/build_report.py
# 每次重建显示副本会改变报告内嵌哈希；重建后请重新跑断网脚本并更新本文件哈希
```

说明：`docs/atlas-collection-round7/build_report.py` 使用 `evidence.csv`、`review.csv`、`dedup.csv`、`sources.csv`、`literature.csv`、`search-log.csv`、`branch-scope.csv`、`museum-records.csv`、`people.tsv` 与忽略目录原件生成报告与 `report-image-map.csv`；显示副本 JPEG 重编码在相同 Pillow 版本下确定性一致。

## 5. 表结构与列对齐

- `evidence.csv` 42 列×34；`image-delta.csv` 20×34；`museum-records.csv` 13×34；`dedup.csv` 18×82；`review.csv` 17×82；`sources.csv` 11×17；`literature.csv` 14×22；`search-log.csv` 9×18；`branch-scope.csv` 10×36；`report-image-map.csv` 10×34；`people.tsv` 8列×1。逐表核对列数、唯一键、SHA/dHash、旧库命中、include/decision 一致性与外键（正文/来源/sha/报告映射）无错位。
- 最终计数：净新 34 图（云南省博物馆官网4、云南省博物馆公众号2020展讯10、云南民族博物馆馆藏精品4、云南民族博物馆2025系列6、大理州博物馆专栏10）；旧库同图/同画面 14；候选内部重复 1；范围/低相关排除 33；文献 22；来源/路线 17；严格 0；可发布 0；公开馆藏号未标 34/34。
- 未改旧账：`git diff` 仅新增 `docs/atlas-collection-round7/` 安全文本；原件、快照、联系表、显示副本与报告 HTML 均在 `.gitignore` 覆盖的 `evidence/cache/` 下，未入库、未推送。

## 6. 2026-12-20 复核记录

- 旧库同画面 14 条逐对并排复核：`dup_pairs.jpg` 覆盖 14 对（含同字节的鹤庆甸南与 dHash 0–6 的 13 对），`dlzbwg63_vs_old.jpg` 覆盖周城专栏 7 图最近旧文件（dHash 14–18，均不同画面），`borderline.jpg` 覆盖 4105/5530-2/5541-5 最近旧文件（dHash 9–11，均不同画面）；确认无漏计重复。
- 并行轮次抽查：本轮基线快照（12:08）含轮1–6与旧缓存；12:2x 对参照工作区并行 round8 的 255 个图像文件抽检 SHA/64 位 dHash≤6，与本轮 34 图无重合（0）。
- 云南省博物馆官网：少数民族 40 项全部读取，白族 4 项；其他 9 类目与 3D 展厅 grep“白族”=0；4 件详情页均无馆藏号/材质/征集地；图片 800×566/705×526/705×526/723×539。
- 云南省博物馆公众号 2020-06-08 文章：重抓 4.09MB HTML，43 图位；19 幅展品照中 10 净新/9 旧库同画面；5 幅装饰/摄影/风光/小图/二维码排除；9 套展品的形制说明与图序逐段对齐。
- 云南民族博物馆：227 件馆藏精品详情抓取（222 成功，5 件新 ID 5317/5319/5321/5322/5323 详情 404）；白族服饰相关 4104/4105/4738/5317；4104/4105 无尺寸，4738 有长49宽41厘米/棉质/白族/云南大理；5317 仅列表标题+598×843 缩略图（EXIF Canon EOS 5DS 5792×8688）；五朵金花 5 篇（5527/5528/5530/5531/5541）取 6 幅藏品配图、排除 6 幅电影截图；该站 HTTPS 证书 2025-07-02 过期、HTTP 被 ICP 拦截，仅浏览器确认证书警告后读公开页。
- 大理州博物馆：官网文章 63/65 共 18 图位（净新 10、旧库同画面 5、内部重复 1、范围排除 2）；文章 134 为 10 幅 GIF 海报分栏（排除）；展厅 10 幅环境照（排除）；鉴赏 API 8 类 259 项无白族服饰；历年白族服饰精品展巡展展讯 20+ 条（不取图）。
- 高校/公开图录/平台止点：北服民族服饰博物馆官网“系统维护中”，collection/search 404；央民民族博物馆虚拟展 15 族无白族、2026 服饰展页无白族逐件、背孩带文仅泛提白族；云南大学伍马瑶人类学博物馆无公开在线藏品库、藏品图集 2006 仅馆藏书目/非官方网盘；大理市博物馆无独立官网（dlsbwg.com 702、dlsbwg.cn/.net 无关）；《中国少数民族服饰艺术》82 页无白族服饰条目（白族仅节日简表）；中国民族博物馆藏品集萃范围外未取图；Google Arts & Culture 连接超时未读；红河州博物馆微信小微展厅验证页未绕。
- 版权声明：云南省博物馆官网未见开放许可；云南民族博物馆“Copyright 2019 云南民族博物馆 版权所有 All Rights Reserved”；大理州博物馆官网专栏未见开放许可；云南省博物馆微信公众号未见开放/转载许可；全部来源 `internal-only`。
