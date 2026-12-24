# 海外开放馆藏第八轮：白族/大理/云南民族服饰历史影像与图录

2026-12-20。独立采集工作区 `atlas-overseas-r8`；只读参照 `atlas-collection` 的 `docs/atlas-collection-round3` 至 `round6` 台账、handover/verification 与去重口径（SHA-256 优先、dHash 提示），不动旧账、不改旧目录。全部为公开无登录页面/API/IIIF：未登录、未联系任何机构、未绕验证码/付费/登录限制、未上传图片、未推送、未出正式发布物。图片原件、页面/API/IIIF 快照、联系表、显示副本与单文件图报均在 Git 忽略目录 `evidence/cache/atlas-overseas-r8/`，本目录仅存放安全文本。

## 分别报数

| 口径 | 本轮 |
| --- | ---: |
| 工时 | 2026-12-20 12:14–14:08 CST，约 1 小时 54 分（含中途模型余额中断后的断点续跑；旧库基线重建、六条路线公开检索、逐图元数据/原件取回、去重复核、数据集与报告生成、断网双视口验收、交接整理） |
| 来源路线/家族 | 共 17 个有净新图像的来源家族（`sources.csv`）；检索/换路/止点 17 项（`search-log.csv`） |
| 画面净增 | 92 幅（唯一 SHA-256 92、唯一 dHash 92；原件逐字节校验 92/92 一致） |
| 旧图/同画面去重 | 旧库同图 1（Wellcome L0031314 `Madeng longjia Maio` 手绘插图，旧索引 `atlas-evidence-index` 记录 `AX-438775053b010cada68e3542` / `OS-K01` 已收 800×653 副本；dHash 0）；Commons 同名副本 1（Madeng）与 Poyi 副本 1（与 Wellcome L0031303 同画面，dHash 0）；范围/低相关排除 10（地图 L0031302、HPC Dali 碧云寺建筑/全权利 Hv08-130、域外 FC01-02、驮具 FC01-17、Baiyi/白彝存疑、Nguoi bach 越南/PS、背身清塘、过暗、便装、Dali 540 日常等）；另 4 个筛选排除项因 Commons 429 未下载，未入 `dedup.csv`。候选全量 105 行（92 纳入 + 2 旧图行 + 1 别名 + 10 范围排除） |
| 所填空白 | 历史图录/明信片/历史照片/插图 55 幅（Commons 历史 26、Wellcome 图册/插图/照片 18、HPC 历史 11）；博物馆/服饰藏品照 6 幅（Musée du quai Branly 展陈 1、SMVK 平铺藏品 5）；现代白族/大理开放照片 31 幅（2010 大理 Bai 1/2/4/5/6/7 六帧、Rod Waddington 2018–2020 十一帧、gill_penney 2006 四帧、其他十帧）。无白族专属历史照片新发现：Wellcome 云南图册无白族/Minjia 图版（`Bai Sharen`=白沙人，非白族；`白猓猓`为彝族支系）；HPC 唯一 Dali/Baizu 命中为碧云寺建筑（Hv08-130）且哈佛燕京保留所有权利 |
| 文献/公开出处 | 34 条稳定编号 `AC8-L-`（30 条归属 17 家族 + 4 条跨家族许可/API 条款） |
| 严格准入净增 | 0（未建独立严格审核记录；无同人同套正/侧/背与支系级实证链；不把许可候选/研究图升格严格） |
| 可发布候选净增 | 80（明确 PD/CC0/CC BY/CC BY-SA/PDM 且出处可核；单列 `publishable-candidates.csv` 并逐图写出许可依据） |
| 仅研究净增 | 12（HPC CC BY-NC-ND 10 + 哈佛燕京 all rights reserved 1 + Shaping 2005 出处链弱 1） |

## 可发布候选 vs 仅研究 vs 严格（单列说明）

- **可发布候选 80 幅** = “明确 PD / CC0 / CC BY / CC BY-SA / PDM + 可核出处链（馆藏/文件页/API/IIIF + 原件字节 SHA-256）”：
  - Wikimedia Commons 57 幅：历史 PD 26（1908 大理府城南门、1902 沙玀猓、1925 大理北门/南门施粥厂、1935 史语所佤/拉祜/瑶 6、清末民初明信片 5、亜東印画輯 第3冊 11）、Musée du quai Branly 云南女装展陈 CC BY 3.0 1、现代白族/大理开放照片 30（其中 Market day in Shaping 2005 除外）。
  - Wellcome Collection 18 幅：云南民族图册/插图/照片，CC BY 4.0 17 + Public Domain Mark 1（V0041387，F.W. Carey 底片 halftone）。
  - Europeana / Etnografiska museet（SMVK）5 件：1935.50 Lessing 采集云南服饰 4 件 + 1986.16.0003 苗族围腰 1 件；Europeana `edmRights` 标 CC0 1.0、`webResourceEdmRights` 标 CC BY 4.0，按最保守口径以 CC BY 4.0 署名列为候选。
  - 结构：历史档案/出版图版 27（Commons 历史 26 + Wellcome V0041387）、藏品/历史插图/头饰对象 24（Wellcome 插图 17 + QBRANLY 1 + SMVK 5 + Bai Hat 1）、无面部现代照片 1（1992 洱海 Back view）、现代可辨识人像 28（肖像/人格权复核待做）。
- **肖像/人格权警示**：80 幅可发布候选中有 28 幅现代可辨识人像（Commons 多幅带 `Personality rights warning`）。按本区 `00-standards/06-ethics-consent.md` 与 `docs/ONLINE-SOURCING.md`，许可允许复制不等于允许商业出版可辨识人脸；这些图仅为**许可+出处达标候选**，实际进书/发布前须肖像同意或 ghost 化/去脸处理，不得直接宣称已可发布。
- **仅研究 12 幅**：HPC Bristol Carey 8 幅与 Morrison (I & R) 2 幅为平台条款 **CC BY-NC-ND 4.0**（非商用/禁演绎）；HPC/哈佛燕京 Pickens Hv43-209 明示 **all rights reserved**；Commons `Market day in Shaping 2005` 虽标 CC BY 2.5，但页面“Assumed own work / No machine-readable author provided”，出处链弱，保守列仅研究。
- **严格准入 0**：无同人同套正/侧/背、无支系级（村寨/乡镇）实证与独立严格审核记录；Commons/Wellcome 历史图版仅供年代与形制对照，不据殖民时期族群标签作严格支系判断（典型：Wellcome `Madeng longjia Miao` 被 Commons 归入 Bai portraits，旧索引已指出标签不可靠；`Bai Sharen` 实为白沙人，非白族）。

## 许可发现（逐图依据见 `evidence.csv` / `publishable-candidates.csv`）

| 许可/权利 | 图数 | 归类 | 可发布候选 | 主要来源与依据 |
| --- | ---: | --- | ---: | --- |
| Public domain（Commons） | 32 | redistributable | 32 | PD-US-expired / PD-1996 / PD-Japan-oldphoto / PD-Art PD-China-1996 / PD-scan PD-China-1996 / PD China·US·old / PD-self；逐文件 extmetadata + 文件页 |
| CC BY-SA 2.0 | 16 | redistributable | 16 | Rod Waddington 12（WMC-ROD-WADDINGTON 11 + WMC-MODERN-MISC 的 Dali Woman 1）+ Richard Weil 2 + Jo Schmaltz 1 + Luca Casartelli 1；Flickr FlickreviewR 记录 |
| CC BY 4.0 | 17 | redistributable | 17 | Wellcome Collection Catalogue API/IIIF：图册/插图 16 + Lolo tribsemen 1 |
| CC BY 2.0 | 6 | redistributable | 6 | gill_penney Dali 4 + David Stanley 2；Flickr review |
| CC BY-SA 4.0 | 2 | redistributable | 2 | Evelynleee（沙溪老妇）+ Jürgen Eissink（1992 洱海）；自有作品 |
| CC BY 3.0 | 1 | redistributable | 1 | Sailko（凯布朗利博物馆云南女装展陈照），自有作品 |
| CC BY 2.5 | 1 | redistributable | 0 | Ariel Steiner（Shaping 2005）；“Assumed own work / No machine-readable source”→ 仅研究 |
| Public Domain Mark (PDM) | 1 | redistributable | 1 | Wellcome V0041387（F.W. Carey 底片 halftone） |
| CC0 1.0（Europeana edmRights）/ CC BY 4.0（webResource） | 5 | redistributable | 5 | SMVK 5 件；按最保守 CC BY 4.0 署名 |
| CC BY-NC-ND 4.0 | 10 | internal-only | 0 | HPC Bristol 下载条款（Carey 8 + Morrison 2）→ 仅研究 |
| All rights reserved | 1 | internal-only | 0 | 哈佛燕京 Pickens Collection Hv43-209 → 仅研究 |
| **合计** | **92** | — | **80** | — |

说明：Commons `Public domain` 32 幅含 1935 史语所 6 幅（PD-Art PD-China-1996）、1925 震灾 2 幅（PD-scan PD-China-1996）、亜東印画輯 11 幅（PD-1996/PD-Japan-oldphoto）、明信片 5 幅（PD China/PD US/PD-old）、1908 大理南门（PD-US-expired）、1902 沙玀猓（PD-1996/PD-Japan-oldphoto）等；具体模板与 LicenseUrl 逐图记入 `license_basis`。SMVK 5 件的 CCC0/CC BY 双标注以 Europeana Record API 原文为准，已在依据中并列抄录。Wellcome 目录未给图册绘制年代/作者，已逐图记“年代未注”，未虚构清代年份。

## 来源与发现

| 来源家族 | 净新 | 可发布候选 | 仅研究 | 内容与边界 |
| --- | ---: | ---: | ---: | --- |
| WMC-HIST-DALI | 4 | 4 | 0 | 1908《A wandering student in the Far East》大理府城南门；鳥居龍蔵 1902 沙玀猓背炭 No.10009（479×640）；1925 大理北门/南门施粥厂灾民 2（非服饰专题）；均 PD |
| WMC-1935-SHIYUSUO | 6 | 6 | 0 | 史语所约 1935：临沧佤族 4、普洱拉祜族吹笛 1、河口瑶族少女 1；非白族；PD-Art PD-China-1996 |
| WMC-POSTCARDS-YUNNAN | 5 | 5 | 0 | 1908/1910s 明信片：Pou-La 节庆装、Kai-Wa、Lo-Lo、Notable de Posi、Mengzi 节庆装（probably Miao）；448–1017px；非白族；PD |
| WMC-AZ-ALBUM | 11 | 11 | 0 | 亜東印画輯 第3冊：128/131/135/138/148/149/150/173/177/185/186；含大理市街、大理征税、云南女刺绣；苗/彝/藏等原标签不作严格支系；出版年未注；PD |
| WMC-QBRANLY | 1 | 1 | 0 | Musée du quai Branly 云南女装（1890–1910 ca）展陈照，仅到云南省、无登录号；CC BY 3.0 |
| WMC-BAI-2010 | 6 | 6 | 0 | Brücke-Osteuropa 2010-03 大理 Bai 1/2/4/5/6/7；同日同组不同构图；PD-self；原描述仅“Bai minority in Dali (Yunnan)”，无姓名/年龄/村寨 |
| WMC-ROD-WADDINGTON | 11 | 11 | 0 | 2018–2020：Bai Hat（头饰特写无面部）、Bai Grandmother、Bai Minority, Yunnan（93 years old）、Nuodeng、Yunnan、443/506/507、Shopping、Grandmother、Woman in Dali；CC BY-SA 2.0；多幅 Personality rights warning |
| WMC-DALI-2006 | 4 | 4 | 0 | gill_penney 2006-04-13 Dali 372/415/521/568；图注仅“中国 大理”，未注民族；CC BY 2.0 |
| WMC-MODERN-MISC | 10 | 9 | 1 | Richard Weil 2（2008 大理镇）、Evelynleee（2015 沙溪明确 Bai 老妇）、Jürgen Eissink（1992 洱海 Wase）、David Stanley 2（2019 大理街市）、Jo Schmaltz（2008 扎染）、Rod Waddington（2019 Dali Woman）、Luca Casartelli（2015 喜洲）、Ariel Steiner（2005 沙平，仅研究） |
| WELLCOME-YUNNAN-ALBUM | 16 | 16 | 0 | Wellcome 云南图册：L0020857 白猓猓、L0020858 似僰人、L0020859 撲喇；L0031300 Poren、1301 Hei Miao、1303 Poyi、1304 Nuzi、1305 Lama、1306 Pozi、1307 Ge Guoluo、1308 Hei Guoluo、1309 Bai Sharen（白沙人）、1310 Hong Miao、1312 Qilao、1316 Bulong Miao、1318 Hei Miao；CC BY 4.0；无白族图版 |
| WELLCOME-YUNNAN-ILLUST | 1 | 1 | 0 | Lolo tribsemen（L0032632，CC BY 4.0；非白族） |
| WELLCOME-CAREY-PHOTO | 1 | 1 | 0 | V0041387 A chicken-thief in Yunnan（F.W. Carey 底片 halftone；PDM；非服饰专题） |
| HPC-CAREY-YUNNAN | 8 | 0 | 8 | FC01-03/08/10/14/21/25/26/27：Shan 少女、村寨女子群像、Lolo 舞蹈、节庆游行、Tame Ma 盛装/集市、Hue Yao、Noni 母子；1896–1902；FC01-03 与 21 同人不同装；FC01-08/26 专辑图注与 1900 出版图注并存；CC BY-NC-ND 4.0 |
| HPC-MORRISON-YUNNAN | 2 | 0 | 2 | Mo01-104/142；“may have been taken in Yunnan”；相册注 TRIBES/MORE TRIBAL WOMEN；1937–1938 估计；CC BY-NC-ND 4.0 |
| HPC-PICKENS-WEISHAN | 1 | 0 | 1 | Hv43-209 蒙化（今巍山）Yen Chi Ch'ang 穆斯林妇女儿童；Pickens 摄，1934–1935 估计；哈佛燕京 all rights reserved |
| SMVK-LESSING-YUNNAN | 4 | 4 | 0 | 1935.50.3756 女裙、3753 双面绣围腰、3723 女装活领、3763 棉裤；Lessing 1930–1933 采集；SMVK 仅注 Yunnan/China 未注民族；公开图约 490×589；CC0/CC BY 4.0 |
| SMVK-MIAO-APRON | 1 | 1 | 0 | 1986.16.0003 黑绒花卉绣围腰；SMVK 明注 Etnisk grupp Miao / Region Yunnan；1986 入藏；CC0/CC BY 4.0 |

## 检索路线与止点

- **已成功**：Wikimedia Commons（分类枚举 + 批量 imageinfo + 原图 URL；705 文件元数据、74 短名单、58 幅纳入；搜索 API 多次 `cirrussearch-too-busy`/超时，故走分类枚举；4 个排除候选原图 429 未重试）；Wellcome Collection（Catalogue + IIIF；116 Digital Images work、75 去重图像命中、18 幅纳入；L0031306 重试成功；L0031311/1313/1315/1317 IIIF 404 未数字化）；Historical Photographs of China / University of Bristol（Yunnan 95 条详情页解析、11 幅纳入；另存 HPC 条款快照）；Europeana/SMVK（SMVK 5 件纳入；Carlotta 对象页与 Europeana 双向核对）。
- **有检索但无合适新图**：Smithsonian Open Access（Yunnan 30,602 行多为 SIL 书目、无在线媒体；服饰相关 0 幅）；Cleveland Museum of Art（Yunnan 2 条为大理国佛像，无服饰）；Commons 历史分类中 1963 白族姑娘为旧库 E-P025（S017 旧批），不重复计。HPC 的 Tali/Dali 搜索被 Italian/Badaling 等子串污染；Baizu 仅 Hv08-130（大理碧云寺，无服饰，哈佛燕京 all rights reserved）→ 范围排除。Wellcome 云南图册未见 Minjia/白族图版；`Bai Sharen` 经图版题字目检“白沙人”，非白族；`白猓猓`为彝族支系。
- **不可达/被拒止点（按规则未绕、未登录、未联系机构）**：Internet Archive（archive.org / advancedsearch / metadata / openlibrary 全部连接超时）；Library of Congress（loc.gov 403）；Gallica BnF（SRU 403）；Flickr（flickr.com 与 api.flickr.com 超时，改用 Commons 上 FlickreviewR 转载图）；Te Papa（collections.tepapa.govt.nz 超时）；Auckland Museum API 403；Harvard iiif/id、Michigan quod、Yale collections 403；Princeton DPUL JSON 与 USC search 404；British Museum 超时；Art Institute of Chicago 403；Met Collection API 410；芬兰 Heritage Agency 经 Europeana 命中 1 幅 1940 昆明合影（CC BY 4.0），但图片端点 401、Finna 页面 403 Cloudflare → 止步。完整记录见 `search-log.csv`。

## 去重与核验

- **旧库基线**：扫描同级工作区 11,075 个图像文件，重建 7,028 个 SHA-256 / 1,924 个 URL / 4,585 个图像 dHash（dHash 扫描 11,074 个 jpg/png/webp/bmp，2 个不可读）；来源含 atlas-collection round1–6 与 r7 缓存、form-pilot、evidence-index build、主仓 01-evidence、archive/texts r8 等；旧 S017 28 候选与 11 幅入库图仅作先验/旧图，不重复计。
- **结果**：92 纳入唯一 SHA 92、唯一 dHash 92；旧库同字节命中 0；旧同图 1（Wellcome L0031314，dHash 0 命中 `atlas-evidence-index` 旧记录 `AX-438775053b010cada68e3542`）；Commons 同名副本 2（Madeng 与 Poyi，dHash 0 对应 Wellcome L0031314/L0031303）；范围排除 10；合 105 行 `dedup.csv` 与 `review.csv`。HPC FC01-08 dHash 5 命中旧联系表网格图 `jiuhe-contact.jpg`（旧 round2 联系表，含多格），人工并排确认非同画面。
- **原件与报告哈希**：92 幅原件逐字节 SHA-256 与 `evidence.csv`/`image-delta.csv`/`report-image-map.csv` 一致（92/92）；报告内嵌显示副本（长边≤960 JPEG q78）哈希与 `report-image-map.csv` 一致（92/92）；报告 HTML 92 个 `data:image/jpeg;base64` 内嵌、外链 0、无 script/link/iframe/外部资源请求。详见 `verification.md`。
- **离线验收**：报告复制到新建空目录，Chrome CDP 断网并禁用缓存，1280 与 390 视口均 `navigator.onLine=false`、92/92 内嵌并逐一 `img.decode()` 成功、外部链接 0、外部资源请求 0、无横向溢出；回执见 `offline-qa.json`（任务 `图谱续核离线验收 offline-FxDQ0T`）与 `verification.md`。

## 文件与复跑

- 安全文本：`README.md`、`evidence.csv`（92 行 × 48 列）、`image-delta.csv`（92 × 20）、`dedup.csv`（105 × 18）、`review.csv`（105 × 21）、`sources.csv`（17 × 13）、`literature.csv`（34 × 15）、`search-log.csv`（17 × 9）、`branch-scope.csv`（36 × 10）、`people.tsv`（9 行 × 7 列）、`publishable-candidates.csv`（80 × 18）、`report-image-map.csv`（92 × 10）、`offline-qa.json`、`build_report.py`、`handover.md`、`verification.md`。
- 忽略目录 `evidence/cache/atlas-overseas-r8/`：`originals/`（92 纳入原件 + 1 旧图原件备查 + 5 SMVK + 11 HPC + 19 Wellcome + 58 Commons 原字节；另 `screening/` 排除候选）、`pages/`（HPC 详情页/条款页、Wellcome work JSON、SMVK 对象页）、`commons_meta.json`、`commons_downloads.json`、`wellcome_meta.json`、`smvk_downloads.json`、`baseline*.json`、`selected_hashes.json`、`build_dataset.py`、`build_meta.py`、`verify_offline_run.js`、`report/`（HTML + display 92 幅 + offline-qa.json）。

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-overseas-r8
# 重建安全文本（可选；已提交值以 docs/atlas-overseas-r8 为准）
python3 evidence/cache/atlas-overseas-r8/build_dataset.py
python3 evidence/cache/atlas-overseas-r8/build_meta.py
# 重建报告与逐图映射
python3 docs/atlas-overseas-r8/build_report.py
# 断网双视口验收（ego-browser）
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-overseas-r8/report/atlas-overseas-r8-report.html").resolve())) + "; const expectedImages = 92;")'
  cat evidence/cache/atlas-overseas-r8/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-overseas-r8/report/offline-qa.json evidence/cache/atlas-overseas-r8/offline-qa.json
cp evidence/cache/atlas-overseas-r8/report/offline-qa.json docs/atlas-overseas-r8/offline-qa.json
git status --short
```

## 审核边界（不得在后续被放大）

1. **严格 0**：本轮 92 幅均未进入严格准入；不得据许可候选/历史图版开正式四视图、卡面或发布；无同人同套正/侧/背。
2. **可发布候选 ≠ 可直接发布**：80 幅中 28 幅现代可辨识人像仍须肖像/人格权复核或 ghost 化；CC BY-SA 图若进书须按协议署名/同协议声明；Wellcome/Commons/SMVK 的署名与许可原文逐图见 `license_basis`/`attribution`。
3. **不以殖民/现代分类冒充白族归属**：Wellcome `Bai Sharen`=白沙人（Sharen 支系），`白猓猓`/`葛猓猓`/`黑猓猓`为彝族支系，`Madeng longjia Miao` 旧索引已指出 Miao/Bai 标签冲突且非照片；Commons 历史图（佤/拉祜/瑶/苗/彝/藏/Phu La/Lo-Lo/Shan/Tame Ma/Noni/穆斯林等）与 HPC 各帧均按原注非白族，未归白族支系。Wellcome `白猓猓`、`僰人`、`撲喇`等题字属目检（部分“似/待考”），未作专家定论。
4. **人物身份只录原注**：`93 years old` 仅属 `Bai Minority, Yunnan` 一图；`Elderly Bai woman in Shaxi` 明注 Bai ethnic group；“Girl/Woman/Grandmother”等仅按题名；不据外观推断族属、性别、年龄、婚况；HPC FC01-03/21 同人不同装、FC01-08/26 两套图注并存、FC01-21 日期 1915–1902 与专辑 1896–1902 不一致均保留原文未调和。
5. **图像与报告不入库**：原件、快照、显示副本、联系表与单文件报告仅在 `evidence/cache/atlas-overseas-r8/`（Git 忽略）；本目录仅安全文本；未推送、未联系机构、未绕限制。
6. **SMVK 与分辨率边界**：SMVK 公开 zoom 图约 490×589 为当前最高公开入口，未见更大公开原件；Musée du quai Branly 展陈照无登录号、仅到云南省；1935 史语所/明信片/1902 图分辨率有限（448–1170px），仅作历史图录/对比。
7. **止点不得以同法反复撞墙**：Internet Archive、LOC、Gallica、Flickr、Te Papa、Auckland Museum、Harvard/Michigan/Yale、Finland Finna 等不可达/403 已记 `search-log.csv`；如后续网络条件变化可重启，但本轮未绕、未登录、未联系。

## 下一步建议（最小路径）

1. 白族专属历史影像：优先查云南省档案馆/大理州档案馆/大理市博物馆/云南民族博物馆等公开数字化项目（如可公开访问），以及传教士/海关相册中 Dali/Tali/Minjia 明确题注者；Wellcome 图册 L0031311/1313/1315/1317 若未来在 Wellcome 公开补数字化，可核是否为白族/Minjia 图版（当前 IIIF 404）。
2. 可发布候选转正式发布：为 28 幅现代可辨识人像逐幅补肖像同意或 ghost 化方案；CC BY-SA 图按协议做署名与同协议说明；Wellcome 图册补馆藏目录作者/年代信息（当前仅到“年代未注”）。
3. 高分辨率补件：SMVK 5 件可向 SMVK 公开目录查是否有更大公开图（当前 zoom 490×589）；Musée du quai Branly 云南女装可查公开馆藏登录号/年代/民族；1935 史语所与明信片可寻原刊/原藏数字化更高清版。
4. 白族支系级证据：Commons/Rod Waddington 图多为“Yunnan/Dali”或单点村寨（Nuodeng/Shaxi/Wase/Xizhou），无姓名/年龄/支系；需田野或馆藏征集卡补支系归属与同人套图，不据本轮图升严格。
