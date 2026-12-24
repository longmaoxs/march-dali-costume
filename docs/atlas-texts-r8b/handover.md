# 交接 · atlas-texts-r8b

## 一、完成状态

- 任务：只补 `docs/atlas-texts-r8` 缺口——清代民国图册与西人考察记中的白族（历史称名：白人、白民、民家、Min-kia/Min-chia）图版与文字；公开免登录可核来源；不改旧账、不推送、不登录、不联系机构。
- **净新图版 4 幅**：TX8B-P01（1769 清宫彩绘本《職貢圖》第140幅白人/白人婦，公有领域）、TX8B-P02（文渊阁四库全书 0594册 页645 白人/白人婦图＋说文，公有领域）、TX8B-P03（Garnier 1873 tome 2 p.329〈Types de Min-kia (environs de Ta-ly)〉页中木刻，公有领域）、TX8B-P04（Bodleian MS.Chin.c.37《雲南三迤百蠻圖》卷二页3 白人二牛耕作图；原著公有领域，数字影像 CC BY-NC 4.0，本地研究仅用）。
- **文献/出处 13 行**（图版主行 4、文字叙述 4、止点/负向排查 5）；**来源家族 14 条**；**复核 14 条**。
- 严格净增 0、可发布净增 0；未推送、未改旧账、未登录、未联系机构、未绕限制。
- 报告：单文件离线 HTML **973,811 bytes**，SHA-256 `d7d37c0962da39c102e441adef8ffed649bc4973c9570d7b76e3aa3646dd0104`；1280/390 双视口断网解码 4/4、外链 0、外部资源 0、无横向溢出。

## 二、净新图版清单与下游接入建议

| ID | 原件（忽略目录） | 来源/定位 | 建议下游字段 |
| --- | --- | --- | --- |
| TX8B-P01 | `evidence/cache/atlas-texts-r8b/originals/TX8B-P01_zhigongtu-xiesui-bairen-140.jpg` | 清宫彩绘本《職貢圖》第140幅；BnF/Gallica via Commons；1769 | `kind=colour-album-painting`, `era=清乾隆`, `branch=dali-yunnan`（跨府，非支系）, `parts=hat|short-jacket|sash|knee-length-lower|barefoot|staff|headwrap|long-jacket|apron|basket|shoes`, `grade=B/研究`, `rights=public-domain`；左满文右汉文题记 |
| TX8B-P02 | `.../TX8B-P02_wenyuange-hqzt-vol7-594-640.jpg` | 影印文渊阁四库全书 第0594册 页645（叶594-640/卷七叶2561）；1761编成 | `kind=woodblock/manuscript-copy`, `era=清乾隆`, `branch=dali-yunnan`, `parts=同上`；与 r8 薈要本同文系异版本；附白人說文 |
| TX8B-P03 | `.../TX8B-P03_garnier-v2-p329-types-de-min-kia.jpg` | Garnier 1873 tome 2 p.329 页中木刻；IA/Commons gri_33125013762295 page341 | `kind=engraving`, `branch=dali-yunnan (Ta-ly 附近 Min-kia)`, `parts=headwear|headwrap|beaded-headdress|long-sleeved-jacket|sash|lower-garment`；群像未逐人注；勿与 r8 Atlas pl. XLIII 混为同图 |
| TX8B-P04 | `.../TX8B-P04_yunnan-sanyi-baiman-vol2-p3-bairen.jpg` | Bodleian MS.Chin.c.37《雲南三迤百蠻圖》卷二页3（IIIF canvas `2: p. 3`）；19世纪末/20世纪初 | `kind=colour-manuscript-album`, `branch=yunnan/dali (白人；雲南府及大理府)`, `parts=hat|short-jacket|rolled-trousers|barefoot|plough|buffalo|topknot|stick`, `rights=PD-original+CC-BY-NC-4.0-surrogate`（需署名 Bodleian Libraries、非商业；本地未再发布） |

图版原件与原始核验页只在 Git 忽略目录；报告在 `evidence/cache/atlas-texts-r8b/report/atlas-texts-r8b-report.html`；显示副本在 `report/display/`。安全文本在 `docs/atlas-texts-r8b/`。

## 三、文字证据接入建议

| 文献 | 类型/年代 | 可直接引用的关键词句 | 接入建议 |
| --- | --- | --- | --- |
| 清宫彩绘本《職貢圖》第140幅（1769；Commons/BnF） | 图版＋汉满文题记 | 「白人其先居大理白崖川…又稱民家子歲輸賦稅」 | 清中期「白人＝民家子」彩绘形象；与四库本互证；跨府分类 |
| 文渊阁四库全书 卷七 页645（1761；Commons/Wikisource） | 图版＋说文 | 「白人其先居大理白崖川即金齒白蠻部皆僰種…亦纒頭跣足衣短衣披羊皮者」 | 四库全书写本系统代表；与 r8 薈要本、彩绘本作多版本校读 |
| 《夷人圖說》p.3（NLC 清文字册；Commons PDF） | 文字 | 「白人，古白國之支流，舊訛僰為白，遂稱為一類，而實不相通。力穡知禮，又謂之民家子。雲南府及大理有之。」 | 清代云南图说系统对「白人/民家子」名实定义；与百蛮图题记同文系 |
| 《雲南三迤百蠻圖》卷二页3（Bodleian MS.Chin.c.37；CC BY-NC 4.0） | 图版＋题记 | 「白人，古白國之支流也…力穡知禮，又謂之民家子。雲南府及大理府有之」 | 百蛮图系统白人彩绘耕作图；本地研究用，出版须另核授权 |
| Garnier, *Voyage d'exploration en Indo-Chine*, II, p.329–330（1873） | 木刻＋文字 | 「Types de Min-kia (environs de Ta-ly)」；「Les Min-kia de la plaine de Ta-ly…résultent du croisement des Laotiens avec les sauvages à type caucasique」 | 晚清法国观察者对 Ta-ly Min-kia 的三人像与体貌描述；与 Atlas pl. XLIII 区分 |
| Hosie, *Three Years in Western China*, pp.130, 136（1890） | 文字 | p.130 Shang-kuan 北村 Min-chia；p.136「close-fitting black cloth cap, shaped very like a fireman's helmet, and adorned with rows of white beads」 | 1890 英国领事对大理 Min-chia 村寨与少女帽饰的独立观察 |
| Johnston, *From Peking to Mandalay*, p.268（1908） | 文字 | 「great straw sun-bonnets」「turbans of dark blue cloth, the front band studded with silver knobs…tiara」 | 补 r8 同书 p.261；晚清大理平原 Min-chia 少女草笠、妇女包头银钉 |
| 《大理縣志稿》卷三 建设部 户籍「土籍」叶35–36（1917 铅印本原叶） | 文字页扫描 | 白民「有阿白、白兒子、民家子等名，縣中土籍亦多民家子」「又白國之後，即滇中之土著」「女鑲邊衣，以銀花、銀吊為飾」；旱僰夷「男青布裹頭，簪花」「紅綠包頭…衣五色衣，桶裙繡邊」 | 民国大理地方志原叶文本；校正识典「慎中→滇中」「多民家→多民家子」；「僰人/旱僰夷」分类须谨慎 |

## 四、止点与下一步

| 优先 | 线路 | 最小可核路径 | 当前止点 |
| ---: | --- | --- | --- |
| 1 | NLC《皇清職貢圖》武英殿本（九卷六册，aid=892 bid=262018–262023） | 馆内/合法登录阅读器逐册核卷七白人、白人婦原叶，补武英殿本叶码与高清 | 仅得记录页、六册封面307×526；`getReaderNew` 无会话返回空；未绕 |
| 2 | 《天啓滇志》30册 DjVu（Commons） | 下载/在线逐册定位「白人」「民家」条，补明代方志原文与页/叶 | 公开扫描可访问但无逐页转录；本轮未定位 |
| 3 | 哈佛燕京《滇省夷人圖說》（伯麟圖說 108幅彩绘） | 哈佛数字馆/馆藏合法阅读，核白人图版与伯麟跋文 | 哈佛 API 本环境 403；书格网盘需登录；未取 |
| 4 | HathiTrust《In the Far East》（1883）p.130 等可读页 | 换合法网络/馆藏复核 Min-kia 银珠帽段；或找公开扫描本 | babel/catalog 本环境超时/403 |
| 5 | Fitzgerald《The Tower of Five Glories》（1941） | 图书馆借阅/授权电子版查 Min Chia 服饰/照片图版 | 版权未过、PAHAR 403、Open Library 无电子版、IA 无扫描 |
| 6 | 《苗蠻圖》《百苗圖》各本逐页全检 | 若需彻底排除白人/民家条，可逐册 OCR/目视 | 现仅据档案著录作负向排查；多属贵州/滇苗系统 |
| 7 | NLC《大理縣志稿》阅读器/其他卷 | 逐卷核对原叶与页/叶码，补其他卷服饰/风俗材料 | 本轮已用 Commons NLC 扫描核卷三叶35–36；其余卷未逐册核 |

## 五、注意事项

- 不把「白人」「僰人」「民家」「Min-kia/Min-chia」直接等同现代某一支系；所有图版 `branch_scope` 仅 `dali-yunnan`/`yunnan/dali` 级，P03 群像未逐人注，P04 不作支系级断言。
- TX8B-P04 原著公有领域，但 Bodleian 数字影像 CC BY-NC 4.0；本报告仅本地研究，未再发布，`publishable=0`；下游如要公开/商业使用须另做授权或替换扫描。
- 「净新」仅指本机旧库基线（13,323 图像/资源，7,525 唯一 SHA / 6,050 唯一 dHash）未命中；未做全网像面检索。
- 报告/图版/基线/原始核验页缓存均在 `evidence/cache/atlas-texts-r8b/`（Git 忽略）；仅 `docs/atlas-texts-r8b/` 安全文本与脚本在版本树中；未提交、未推送。
