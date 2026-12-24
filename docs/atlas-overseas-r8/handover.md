# 采集、审核与交接断点（海外开放馆藏第八轮）

2026-12-20 CST。独立工作区 `atlas-overseas-r8`；旧账未动；仅安全文本在 `docs/atlas-overseas-r8/`；原件/页面快照/联系表/显示副本/图报在 Git 忽略目录 `evidence/cache/atlas-overseas-r8/`。未推送、未上传图片、未联系机构、未登录、未绕限制。

## 断点记录

| 时间（CST） | 阶段 | 状态与保存位置 |
| --- | --- | --- |
| 12:14–12:30 | 读规范与旧账：00-standards、ONLINE-SOURCING、licensing、LICENSE*、atlas-collection round3–6 README/handover/verification/CSV 表头与去重口径；只读重建旧库查重 | `baseline.json`（7,028 SHA / 1,924 URL；扫描 11,075 图像文件）、`baseline-dhash.json`（4,585 dHash；扫描 11,074 文件、2 不可读）、`baseline_db.py`、`baseline_dhash.py`（均在忽略目录） |
| 12:30–13:20 | 公开无登录检索：Commons 分类枚举（Bai/历史 Yunnan/Dali/Postcards/People 等）、Wellcome Catalogue/IIIF、HPC Bristol（Yunnan 95 条）、Europeana/SMVK；探测 LOC/Gallica/Flickr/IA/Te Papa/Auckland/Smithsonian/Cleveland/哈佛/密歇根等 | 705 Commons 文件元数据（`commons_meta.json`）、Wellcome 116 work/75 图像命中、HPC 95 详情页（`hpc_parsed.json`、`pages/hpc-*.html`）、Ping 记录 `search-log.csv`（17 项）；不可达/403 已记止点 |
| 13:20–13:58 | 选取 58 Commons + 19 Wellcome + 11 HPC + 5 SMVK 候选，取最高公开分辨率原件（保留原响应字节）；2 幅 Wellcome 重试（L0031306、L0031318）；排除候选下载核验 | `originals/`（待核原件）、`pages/`（Wellcome work JSON、SMVK 对象页、HPC 页、HPC 条款页）、`screening/`（排除候选）、`wellcome_meta.json`、`commons_downloads.json`、`smvk_downloads.json` |
| 13:58–14:00 | 去重：旧库 SHA/dHash 比对、内部 92×92 dHash 比对；发现 Wellcome L0031314（Madeng）dHash 0 命中旧索引 `AX-438775053b010cada68e3542`（OS-K01）→ 排除；Commons 同名副本/ Poyi 副本排除；FC01-08 dHash 5 命中旧联系表网格图人工并排排除 | `selected_hashes.json`、`excluded_downloads.json`；最终 92 纳入唯一 SHA/dHash 92 |
| 14:00–14:03 | 生成数据集：evidence / image-delta / dedup / review / sources / literature / search-log / branch-scope / people / publishable-candidates | `evidence/cache/atlas-overseas-r8/build_dataset.py`、`build_meta.py`；`docs/atlas-overseas-r8/*.csv|tsv` |
| 14:03–14:08 | 单文件报告生成（92 图内嵌）、逐图映射、原件/内嵌哈希核验、断网双视口（1280/390）92/92 decode、回执落盘；写 README/handover/verification | `report/atlas-overseas-r8-report.html`（14,204,464 字节）、`report-image-map.csv`、`offline-qa.json`、本目录 |

## 已完成的采集（净新 92 幅）

- Wikimedia Commons 58：历史 PD 26（1908 大理府城南门 1、1902 沙玀猓 1、1925 大理北门/南门施粥厂 2、1935 史语所佤/拉祜/瑶 6、清末民初明信片 5、亜東印画輯 第3冊 11）+ Musée du quai Branly 云南女装展陈 1（CC BY 3.0）+ 现代白族/大理开放照片 31（Bai 2010 六帧、Rod Waddington 十一帧、gill_penney 四帧、其他十帧；其中 Shaping 2005 仅研究）。
- Wellcome Collection 18：云南民族图册/插图/照片（L0020857–59 + L0031300/1301/1303/1304/1305/1306/1307/1308/1309/1310/1312/1316/1318 共 16；L0032632 Lolo tribsemen 1；V0041387 F.W. Carey halftone 1）；CC BY 4.0 17 + PDM 1。
- HPC Bristol（University of Bristol Special Collections）11：Carey FC01 8（FC01-03/08/10/14/21/25/26/27）、Morrison (I & R) 2（Mo01-104/142）、Pickens/Harvard-Yenching Hv43-209 1；均仅研究（CC BY-NC-ND 4.0 10 + all rights reserved 1）。
- Europeana / SMVK 5：Lessing 1935.50 四件（3756 女裙、3753 围腰、3723 活领、3763 棉裤）+ 1986.16.0003 苗族围腰 1；CC0/CC BY 4.0。
- 文献/出处 34 行（`AC8-L-`）；来源家族 17；检索/换路/止点 17 项；支系范围 36 档（触及 dali-yunnan 32、未归支系 55、yunlong 1、dali-wase 1、jianchuan-shaxi 1、dali-xizhou 1、weishan 1）；人物/摄影/采集者 9 行。

## 审核边界（不得在后续被放大）

1. **严格 0**：未建独立严格审核记录，无同人同套正/侧/背与支系级实证链；92 幅均不得直接升严格/开正式四视图/卡面。
2. **可发布候选 80 幅 ≠ 可直接发布**：许可+出处达标单列；其中 28 幅现代可辨识人像（Commons 多幅 Personality rights warning）须按 00-standards/06 与 ONLINE-SOURCING 做肖像/人格权复核或 ghost/去脸；CC BY-SA 须按协议署名/同协议声明。仅研究 12 幅（HPC 11 + Shaping 2005 出处弱 1）不得列可发布。
3. **不可把非白族当白族**：Wellcome `Bai Sharen`=白沙人（Sharen 支系，非白族），`白猓猓`/`葛猓猓`/`黑猓猓`为彝族支系；`Madeng longjia Miao` 为旧索引同图且旧注已指出 Miao/Bai 标签冲突；Wellcome 图册无白族/Minjia 图版。Commons 历史图（佤/拉祜/瑶/苗/彝/藏/Phu La/Lo-Lo）与 HPC（Shan/Tame Ma/Noni/Lolo/Hue Yao/Morrison 可能云南/Pickens 穆斯林）均按原注非白族，未归白族支系。Wellcome 图版题字（白猓猓/似僰人/撲喇/葛猓猓/黑猓猓/白沙人）为目检，部分“似/待考”，未作专家定论。
4. **人物只录原注**：`93 years old` 仅属 `Bai Minority, Yunnan` 一图；`Elderly Bai woman in Shaxi` 明注 Bai ethnic group；Rod Waddington/Commons 现代图多仅 Yunnan/Dali；不据外观推断族属/性别/年龄/婚况。HPC FC01-03 与 FC01-21 为同一名年轻女性着不同服装（非同图）；FC01-08/26 专辑图注与 1900《Geographical Journal》出版图注并存；FC01-21 日期字段 1915–1902 与专辑 1896–1902 不一致——均保留原文未调和。
5. **博物馆藏品边界**：SMVK 5 件 SMVK 仅注 Region Yunnan / Land Kina（Miao 围腰另注 Miao），未注村寨；公开 zoom 图约 490×589 为限，未见更大公开原件；Europeana edmRights CC0 与 webResource CC BY 4.0 并列抄录，按最保守 CC BY 4.0 署名列候选。Musée du quai Branly 展陈照仅到云南省，无登录号，不作支系/民族断言。
6. **分辨率/年代边界**：Wellcome 图册 Wellcome 目录未给绘制年代/作者，逐图记“年代未注”；1902 沙玀猓 479×640、1908/1910s 明信片 448–1017px、1935 史语所 1169px 左右、亜東/1925 约 1100–1300px，仅作历史图录/语境，不冒充满意形制近景。
7. **止点不绕**：Internet Archive 超时、LOC 403、Gallica 403、Flickr 超时、Te Papa 超时、Auckland 403、Harvard/Michigan/Yale 403、British Museum 超时、AIC 403、Met 410、Finland Finna 403/图像 401、Wellcome L0031311/13/15/17 IIIF 404、Commons 搜索 API busy、4 个排除候选 429——均未绕、未登录、未联系机构；勿以同法反复撞墙。
8. **报告内嵌显示副本与原件哈希分开**：原件在忽略目录；`report-image-map.csv` 的 `embedded_sha256` 对应最终报告；重建报告须重跑离线脚本并更新 `verification.md` 哈希。

## 未完成/下一站

| 优先 | 路线 | 最小可核路径 | 备注 |
| ---: | --- | --- | --- |
| 1 | 白族专属历史影像 | 云南省/大理州/大理市/云南民族博物馆公开数字化（若可公开访问）；传教士/海关相册中 Dali/Tali/Minjia 明确题注者；Wellcome L0031311/13/15/17 若补数字化 | 本轮 Wellcome 图册无白族/Minjia 图版；HPC Dali 仅 Hv08-130 建筑（哈佛燕京全权利） |
| 2 | 可发布候选转正式发布 | 28 幅现代人像逐幅肖像同意或 ghost 化；CC BY-SA 署名/同协议；Wellcome 图册补作者/年代 | 本轮 80 幅仅许可+出处达标候选；严格 0 |
| 3 | SMVK / QBRANLY 高清与登记号 | SMVK 5 件查更大公开图；QBRANLY 云南女装查公开登录号/年代/民族 | 当前 SMVK zoom 约 490×589；QBRANLY 无登录号 |
| 4 | 白族支系级归属 | 诺邓/沙溪/挖色/喜洲等图逐图求作者/被摄者原注；田野或馆藏征集卡 | 目前仅到镇/村，无姓名/年龄/支系，不升严格 |
| 5 | 网络止点重启 | 网络允许时重试 LOC/Gallica/Flickr/IA/Te Papa/Auckland/Finna；先核是否仍 403/超时 | 本轮未绕、未登录、未联系 |

## 复跑与校验

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-overseas-r8
python3 evidence/cache/atlas-overseas-r8/build_dataset.py
python3 evidence/cache/atlas-overseas-r8/build_meta.py
python3 docs/atlas-overseas-r8/build_report.py
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-overseas-r8/report/atlas-overseas-r8-report.html").resolve())) + "; const expectedImages = 92;")'
  cat evidence/cache/atlas-overseas-r8/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-overseas-r8/report/offline-qa.json evidence/cache/atlas-overseas-r8/offline-qa.json
cp evidence/cache/atlas-overseas-r8/report/offline-qa.json docs/atlas-overseas-r8/offline-qa.json
git status --short
```

最终报告与映射哈希以 `verification.md` 为准（报告嵌入生成时间，重建会更新哈希）；`build_dataset.py`/`build_meta.py` 位于忽略目录，仅用于生成已提交安全文本，不改动旧账。
