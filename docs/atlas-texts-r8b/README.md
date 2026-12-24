# atlas-texts-r8b · 清代民国图册与西人考察记白族图版补遗

`atlas-texts-r8b` 是对 `docs/atlas-texts-r8`（下文 r8）的**缺口补遗**工作区：不重复 r8 已有 5 幅图版与 17 条文献，只增补 r8 明确留作止点或未展开的版本、图册、页码与服飾原文。只读参照 r8 既有表与 `evidence/cache/atlas-texts-r8/baseline.json`；不修改旧账、不推送、不登录、不联系机构、不绕权限。

## 一、本轮补的缺口

1. **《皇清職貢圖》多版本**
   - 清宫彩绘四册本（BnF/Gallica，1769，Commons 扫图）「景東等府白人／白人婦」同叶合绘（左满文右汉文）。
   - 文渊阁四库全书本 第0594册 页645（影印叶码594-640，卷七叶2561）白人／白人婦图与说文同叶；目录页637核对。
   - 武英殿本（国家图书馆 中华古籍资源库 九卷六册）著录、六册封面与公开录文核对；正文阅读器未登录未取，明确列为止点。
2. **滇夷图说、百蛮图、苗蛮图类图册**
   - 国家图书馆藏《夷人圖說》清钞/绘文字册（21页，108种目录）p.3「白人」条全文与元数据。
   - Bodleian Library MS.Chin.c.37《雲南三迤百蠻圖：全部》卷二页3「白人」彩绘二牛耕作图及题记；与《夷人圖說》白人条同文系。
   - 排查《苗蠻圖說》《百苗圖》《滇苗圖說》《苗蠻圖一卷》：公开本多为贵州/滇苗系统，未见白人／民家专条；Wellcome「白汆人（Bai Sharen）」为另一称谓，已排除。
3. **1873–1913 西人考察记**
   - Garnier 1873 tome 2 p.329 页中木刻〈Types de Min-kia (environs de Ta-ly)〉三人像及 pp.329–330 法文原文（与 r8 Atlas pl. XLIII 混合场景不同图像）。
   - Hosie 1890《Three Years in Western China》pp.130、136 Min-chia 村寨、黑布帽缀白珠原文（Project Gutenberg 页码锚点核对；原书无 Min-chia 图版）。
   - Johnston 1908《From Peking to Mandalay》p.268 大草笠、深蓝布包头前带银钉（补 r8 同书仅 p.261 名称释读）。
   - Fitzgerald 1941 仍为版权/无公开全文止点。
4. **大理县志稿铅印本、滇志等**
   - 民国六年《大理縣志稿》卷三 建设部 户籍「土籍」原铅印本叶35–36（NLC 扫描，Commons 镜像）：白人／民家子与旱僰夷服饰原文；校正识典古籍「慎中」→「滇中」、「多民家」→「多民家子」；原书无服饰插图（纯文字页）。
   - 《天啓滇志》Commons 30册 DjVu 可访问，但本轮未逐册定位白人条，列为止点。
5. **公开免登录来源**
   - Wikimedia Commons（文渊阁四库全书、NLC 扫描、Gutenberg/IA 镜像、Wellcome）、国家图书馆读者云门户（记录/封面/接口）、Project Gutenberg #44842、Digital Bodleian（IIIF）、Wellcome Collection、识典古籍、北京市东城区图书馆服装古籍资料库。
   - Internet Archive 直连本环境超时，改经 Commons 镜像与 Gutenberg；HathiTrust babel/catalog 本环境超时/403，列为止点。

## 二、交付文件

| 文件 | 内容 | 行数/规模 |
| --- | --- | ---: |
| `literature.tsv` | 文献/出处 13 行：图版主行、文字叙述、止点/负向排查 | 13 行 × 18 列 |
| `plates.csv` | 图版清单：出处、页码/图版号、原图题注、部件、哈希、权利、边界 | 4 行 × 35 列 |
| `review.csv` | 逐图复核、文字页与排除/止点复核 | 14 行 × 19 列 |
| `sources.csv` | 来源家族 14 条 | 14 行 × 12 列 |
| `report-image-map.csv` | 报告逐图原件/内嵌显示副本 SHA-256 映射 | 4 行 × 10 列 |
| `build_report.py` | 可复跑：表间校验、图版哈希/去重基线校验、生成单文件离线报告 | — |
| `scan_baseline.py` | 可复跑：r8 baseline＋atlas-texts-r8 既有图像合并为 r8b 旧库基线 | — |
| `verify_offline_run.js` | 可复跑：空目录副本、断网禁用缓存、1280/390 双视口逐图 decode | — |
| `handover.md` | 交接：净新图版、关键发现、下游接入、止点与下一步 | — |
| `verification.md` | 核验记录：表完整性、哈希、基线去重、离线双视口验收、来源逐条核对、止点 | — |

图版原件、原始核验页、报告与基线缓存只留在 Git 忽略目录 `evidence/cache/atlas-texts-r8b/`：

- 原件：`originals/TX8B-P01..P04_*.jpg`
- 原始核验页/PDF：`raw/`（NLC 大理县志稿卷四 PDF、夷人圖說 PDF、叶35–36 局部、Garnier 页329 等）
- 单文件报告：`report/atlas-texts-r8b-report.html`
- 显示副本：`report/display/TX8B-P01..P04.jpg`
- 离线验收：`offline-qa.json`

## 三、净新图版（4 幅，唯一 SHA/dHash，均未命中旧库基线）

| 图版 | 来源/版本 | 年 | 定位 | 净新与边界 |
| --- | --- | ---: | --- | --- |
| TX8B-P01 | 清宫彩绘本《職貢圖》（BnF/Gallica，Commons `Huang Qing Zhigong Tu - 140.jpg`） | 1769 | 扫描序列140；右题景東等府白人、左题景東等府白人婦；左满文右汉文题记 | 男妇合绘一叶；与 r8 薈要本刻本不同版本；公有领域 |
| TX8B-P02 | 影印文渊阁四库全书 第0594册《皇清職貢圖》卷七 | 1761编成 | 页645（影印叶594-640/卷七叶2561）；目录页637 | 上圖下文同叶；与 r8 薈要本同文系异版本；公有领域 |
| TX8B-P03 | Garnier, *Voyage d'exploration en Indo-Chine*, tome 2 | 1873 | 页329 页中木刻〈Types de Min-kia (environs de Ta-ly)〉 | 三人像页中插图；与 r8 Atlas pl. XLIII 混合场景区分；公有领域 |
| TX8B-P04 | Oxford, Bodleian Library MS.Chin.c.37《雲南三迤百蠻圖：全部》卷二 | 19世纪末/20世纪初 | 卷二页3（IIIF canvas `2: p. 3`） | 二牛耕作图＋「白人」题记；原著公有领域，**Bodleian 数字影像 CC BY-NC 4.0**，本地研究仅用、未再发布 |

去重：旧库基线＝r8 baseline（12,969 图、7,171 SHA、5,721 dHash）＋ `atlas-texts-r8` 工作区既有图像（含 r8 5 图版/显示副本等），合计 **13,323** 个图像/资源、**7,525** 个唯一 SHA-256、**6,050** 个唯一 dHash；本轮 4 图版 SHA-256 均未命中，dHash 最近距离 **14–18**（阈值 ≤6），图版间 SHA/dHash 唯一，判定净新 4 幅。

## 四、关键文献发现

1. **清宫彩绘本《職貢圖》第140幅**与四库本同文系：男戴斗笠、蓝衣、及膝下裳、跣足执杖；女包蓝布头、深色长袖上衣、围腰、提篮著鞋；左满文右汉文同叶。
2. **文渊阁四库全书本 页645**：白人／白人婦图与说文同叶，版心「钦定四库全书 皇清職貢圖 卷七 十六」；文字与 r8 薈要本、彩绘本一致（「後居」「纒頭」「嵗輸賦稅」）。
3. **《夷人圖說》p.3**：「白人，古白国之支流，舊訛僰為白，遂稱為一類，而實不相通。力穡知禮，又謂之民家子。雲南府及大理有之。」
4. **《雲南三迤百蠻圖》卷二页3**：同一题记系（「…古白國之支流也…雲南府及大理府有之」），图像为二牛水田耕作、斗笠短衣挽裤跣足扶犁；是公开免登录《百蛮图》系统中最直接的白人图像。
5. **Garnier 1873 tome 2 p.329**：〈Types de Min-kia (environs de Ta-ly)〉三人群像（头巾/包头/珠串头饰、长袖上衣、腰带）；同页正文记 Ta-ly 平原 Min-kia 体貌，并及 Che-pin-jen。
6. **Hosie 1890**：p.130 记 Shang-kuan 北村 Min-chia 与汉人服飾/语言差异；p.136 记 Min-chia 少女「close-fitting black cloth cap, shaped very like a fireman's helmet, and adorned with rows of white beads」；原书插圖无 Min-chia。
7. **Johnston 1908 p.268**：补 r8 同书仅 p.261 名称释读——Min-chia 少女「great straw sun-bonnets」；部分妇女「turbans of dark blue cloth, the front band studded with silver knobs… tiara」。
8. **《大理縣志稿》原铅印本叶35–36**：白民「有阿白、白儿子、民家子等名，县中土籍亦多民家子」「又白国之后，即滇中之土著」「女镶边衣，以银花、银吊为饰」；同叶旱僰夷「男青布裹头，簪花」「红绿包头，饰以五彩线须，衣五色衣，桶裙绣边」。识典古籍「慎中」「多民家」为录文异误。

## 五、权利与边界

- TX8B-P01–P03 原著出版于 1769/1761/1873，属公有领域，扫描来自 BnF/Commons 与 IA/Commons 公开页。
- TX8B-P04 原著为 19 世纪末/20 世纪初彩绘本（公有领域），但 Bodleian 数字影像采用 **CC BY-NC 4.0**（须署名 Bodleian Libraries、非商业）；本报告仅本地研究、未再发布，`strict=0`、`publishable=0`；如对外出版须另做授权/替换为自有扫描。
- 所有图版 `branch_scope` 仅到 `dali-yunnan` / `yunnan/dali` 级，不作甸北/甸南/周城等现代支系断言；「白人」「民家」「Min-kia/Min-chia」为历史称谓，不直接等同现代白族某一支系。
- 摘录均为短句/短段；不复制长文；OCR 明显错拼已在校验中校正并保留必要短引。
- 严格净增 0、可发布净增 0；仅本地研究，未推送、未联系机构、未登录、未绕限制、未改旧账。

## 六、复跑与离线验收

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-texts-r8
python3 docs/atlas-texts-r8b/scan_baseline.py
python3 docs/atlas-texts-r8b/build_report.py
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-texts-r8b/report/atlas-texts-r8b-report.html").resolve())) + "; const expectedImages = 4;")'
  cat evidence/cache/atlas-texts-r8b/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-texts-r8b/report/offline-qa.json evidence/cache/atlas-texts-r8b/offline-qa.json
```

最终报告：`evidence/cache/atlas-texts-r8b/report/atlas-texts-r8b-report.html`，**973,811 bytes**，SHA-256 `d7d37c0962da39c102e441adef8ffed649bc4973c9570d7b76e3aa3646dd0104`。离线验收（1280/390 两视口、断网禁用缓存）：4/4 `data:image/jpeg` decode 成功，外部链接 0、外部资源 0、无横向溢出。

## 七、止点与待决

1. **NLC《皇清職貢圖》武英殿本（九卷六册）**：仅得著录与 307×526 封面；未登录阅读器（`getReaderNew` 无会话返回空），未取原叶图版。后续需馆内/合法登录或 NLC 公开图像接口逐册核卷七白人/白人婦叶码。
2. **NLC《大理縣志稿》阅读器**：未取；本轮改用 Commons 上 NLC 扫描 PDF（卷四＝书卷之三）核原叶叶35–36。原书 16 册/33 卷，其余卷未逐册核。
3. **《天啓滇志》**：Commons 30 册 DjVu 可访问，但无逐页转录；未逐册定位白人条，本轮未引原文。
4. **HathiTrust 可读页**：`babel.hathitrust.org` / `catalog.hathitrust.org` 本环境连接超时/403；未取得可读原页。
5. **Fitzgerald 1941**：版权未过、无公开免登录全文/图版，未绕。
6. **哈佛燕京《滇省夷人圖說》彩绘 108 幅本 / 伯麟图说**：哈佛数字馆 API 本环境 403；书格提供的网盘需登录，未取；本轮以 NLC 文字册与 Bodleian 彩绘本补证。
7. **《苗蠻圖》《百苗圖》系统**：公开本多属贵州/滇苗系统，未逐页全检；本轮仅作负向排查，不作白人证据。
8. **Internet Archive 直连**：本环境超时；IA 扫描经 Wikimedia Commons 镜像、全文经 Project Gutenberg 取得。
