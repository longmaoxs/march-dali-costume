# atlas-texts-r15-minchia · Min-chia／民家 旧称入口（文字路线，白族／大理）

`atlas-texts-r15-minchia` 是白族服饰图鉴文献采集的**文字路线**新支。入口不是图版，而是**族称**：白族在 1830–1940 年间的西文与中文旧记录里被写作

> Min-chia / Min-kia / Minchia / Minkia / Min-kia Tze（西文）· 民家 / 明家（中日文）· Peh-jin / 白人 / Pai（同义别写）

用法集中在法国传教士与考察者（Garnier–Doudart de Lagrée、Bonin）、英国考察者（Anderson、Morrison）、日本调查画册（《亜東印画輯》）、中文游记（老舍）与英文参考书（《Catholic Encyclopedia》）里。本轮把这四路**逐字段落**抓下来，用旧称本身当作检索钩子。

与既有工作区的关系：**只增不覆盖**。r8（Garnier Atlas 图版、Colquhoun 1883 两幅 Min-kia）与 r8b（Hosie 1890、Johnston 1908 p.268、Garnier tome 2、皇清職貢圖、大理縣志稿）已有的图版与引文一律不重计；r14 已著录的《亜東印画輯》第 179 页「『明家』の娘」原文，本轮重录但不计净新。

## 一、本轮的四条渠道与实际收获

| 渠道 | 具体来源 | 净新段落 |
| --- | --- | ---: |
| 法文考察记 | Garnier《Voyage d’exploration en Indo-Chine》t.1（1873，据 Doudart de Lagrée 遗稿）pp. 518 / 525；Bonin〈Notes sur les sources du Fleuve Rouge〉（《法国地理学会通报》1897, t.18, p. 203） | 3 |
| 英文游记与参考书 | Anderson《Mandalay to Momien》（1876）；Morrison《An Australian in China》（1895, chap. XVII–XVIII）；《Catholic Encyclopedia》«China»（1913） | 4 |
| 日文调查画册 | 《亜東印画輯》第3冊（第36–53回）頁138、頁179（全 8 冊 1,422 页枚举核对） | 1（頁138 反证）＋1 前轮已录 |
| 中文游记 | 老舍《滇行短記》（1939）第23–24 节 | 2 |

合计 **11 条逐字段落，净新 10 条**（T08 前轮已录，net_new=0）。

## 二、交付文件

| 文件 | 内容 | 规模 |
| --- | --- | ---: |
| `text-passages.csv` | 段落级清单：原文逐字、译文、旧称形式与规范、页核状态、证据级、净新 | 11 行 × 28 列 |
| `plates.csv` | 图版复核清单（全部旧库重复，含 1 幅彝族的排除性反证） | 5 行 × 48 列 |
| `literature.csv` | 文献与版本（含逐字摘录、页码与校对底本） | 7 行 × 13 列 |
| `sources.csv` | 来源家族与可达性（含 6 条受阻来源） | 13 行 × 13 列 |
| `review.csv` | 逐条复核（入证 11／图版复核 5／止点 3／方法性排除 1） | 20 行 × 12 列 |
| `build_report.py` | 可复跑：表间校验、**原文回查**、SHA-256、去重、离线单文件报告 | — |
| `README.md` | 本文件 | — |
| `verification.md` | 核验记录：逐字回查、哈希、去重、双视口断网验收、来源逐条、止点 | — |

原件、哈希事实表与报告留 Git 忽略目录 `evidence/cache/atlas-texts-r15-minchia/`（`.gitignore` 第 3 行 `evidence/cache/`）：

- `raw/`：11 份抓取件（Wikisource 校对页 HTML 3 份、PG 电子本 2 份、Wikisource 现代转录 2 份、Commons 图版元数据 2 份、全册标题表 1 份）
- `originals/`：`TX15-A01.jpg`（頁179）、`TX15-A05.jpg`（頁138）
- 建表脚本：`gen_tables.py`（按锚点逐字切段，自检「规范化只动空白」）
- 报告：`report/atlas-texts-r15-minchia-report.html`（577,915 bytes）
- 回执：`qa.json`、`plates_hash_check.json`、`offline-qa.json`、`report/viewport-*.png`

## 三、段落清单（逐条）

| 段 | 出处 | 页 | 旧称 | 级 | 净新 | 一句话 |
| --- | --- | --- | --- | :-: | :-: | --- |
| T01 | Garnier t.1 | p. 518 | Min-kia | **A** | ✔ | 大理平原东岸住 Min-kia 与 Pen-ti；妇女不缠足、男女青年戴**银珠帽** |
| T02 | Garnier t.1 | p. 525 | Min-kia | C | ✔ | 大理以北 Can-tchou-tse，西番妇女银链帽与当地「汉人与 Min-kia」并立 |
| T03 | Bonin 1897 | p. 203 | Min-kia | B | ✔ | 「Min-kia 是大理附近的原住部落」（Shin-shue 村） |
| T04 | Catholic Encyclopedia 1913 | § Yun-nan | Minchia | C | ✔ | 云南外来人口「主要为 Minchia、Lolos、Miao-tze」 |
| T05 | Morrison 1895 | chap. XVII | Minchia | C | ✔ | 大理传教站的 Minchia 皈依者 |
| T06 | Morrison 1895 | chap. XVIII | Minchia | C | ✔ | 大理传教站三名妇女中「第三个是 Minchia 妇女」 |
| T07 | Anderson 1876 | chap. on Tali | Minkia | B | ✔ | 大理东面平原 Minkia 与 Penti 是「混血人群」 |
| T08 | 亜東印画輯 3冊 | 頁179 | 明家 | **A** | ✘（前轮） | 銀細工の珠头饰＋「未通女」未婚少女限定 |
| T09 | 亜東印画輯 3冊 | 頁138 | 猓々 | C | ✔ | **反证**：同册分列猓々（罗罗）与明家，头巾归猓々女 |
| T10 | 老舍《滇行短記》 | 第23 节 | 民家 | B | ✔ | 城内官话／城外民家话；「民家」得名之通行解释 |
| T11 | 老舍《滇行短記》 | 第24 节 | 民家 | B | ✔ | 「民家人是誰？民家語是屬于哪一系統？」尚在研究中 |

级分布（段落）：A×2、B×4、C×5、D×0。涉服饰者 4 条（T01/T02/T08/T09）；带大理地名 9 条；族称直指白族 4 条（T01/T08/T10/T11）。

**净新图版 0 幅**（详见第五节）。`strict=0`、`publishable=0` 全部 16 行（11 段＋5 图）成立。

## 四、关键发现

1. **一条 54 年的头饰线索**。1873 年 Garnier 记大理平原的 Min-kia：*« Leurs femmes ne se mutilent pas les pieds et les jeunes gens des deux sexes portent une sorte de bonnet orné de perles d’argent, d’une forme très-originale »*（妇女不缠足；**男女青年**都戴一种银珠装饰、形制极特别的帽子）。1927 年《亜東印画輯》頁179 写「明家」少女：*「頭髪を銀細工の珠で飾つた鉢卷やうのものを冠つた小娘」*，并加上「未通女（未婚少女）だけの風俗」这一年龄限定。两条相隔 54 年、语种不同、观察者不同，指向同一件头饰；Garnier 说「男女青年」，日方说「未婚少女」——**这处差异本身就是可用的形制线索**（佩饰人群的性别与年龄边界在 1870s→1920s 之间发生了变化，或两位观察者各记了一半）。这是本轮最强的跨语种证据链，也是 r14 单条日文图版读不出来的东西。
2. **「大理平原东岸」是一个稳定坐标**。1873 年 Garnier「La rive orientale est habitée par des Min-kia et des Pen-ti」；1876 年 Anderson「这些人群居于 the eastern plains of Tali and other adjacent districts」；1897 年 Bonin 在 Shin-shue 村遇「几户 Min-kia」。三条独立来源、三种语言、同一地理描述，可把「民家聚落」在大理坝子的位置钉到**洱海东岸／大理至下关道上**，而不是笼统的「大理附近」。
3. **民家与「本地」（Pen-ti／Penti）必须分列**。Garnier 明写 Pen-ti 是「蒙古朝派来的首批汉人移民后裔」，与 Min-kia 并列而不同；Anderson 同样把 Minkia 与 Penti 并列写作「混血人群」。凡把 Pen-ti 并入民家的读法，都会把汉移民后裔算进白族——本轮在 T01/T07 的 limits 里逐条挡住。
4. **不要把 Lo-lo 记作白族，本册原文自己就否证了**。同一册《亜東印画輯》第 138 页「猓々の風俗（雲南省）」写的是蒙自、箇舊街市里的「猓々」（罗罗／彝族，「前髪取つた漢人の女と頭巾を戴いた猓々の女とは一見してその區別を見わけられる」），第 179 页才是「明家」。同册、同批调查、同一印刷体例，两族分列、说明段互不相涉——**这是本轮唯一一条「里外各一面」的负向证据**，比任何二手辨析都硬。故 T09 记为 C 级反证、bai_attested=0，只入排除性对照。
5. **中文侧的「民家」多义，必须逐条辨**。zh.wikisource 上「民家」命中 8,734 条，绝大多数是「民家子」「民家屯」「民家电」等无关用法；真正的族称义只有老舍《滇行短記》两条。老舍给的正是入口最缺的一环：**语言地理**（「在大理城中，人們講官話，城外便要說民家話了」）＋**当时人对得名的通行解释**（「所謂『民家』者，對官家軍人而言，大概在明代南征的時候，官吏与軍人被稱為官家与軍家，而原來的居民便成了民家」）＋**未定状态**（「民家人是誰？民家語是屬于哪一系統？都有人正在研究」）。第三句把「旧称未定」的历史现场直接留证。
6. **《亜東印画輯》全 8 冊枚举：雲南只在第3冊，明家只有 1 张**。用 Commons `allpages` 按册前缀逐本枚举得 1,422 个图版页（01→170、02→180、03→181、04→180、05→180、06→182、07→178、08→171），含「雲南」者 70 张、含「大理」者 8 张，**全部落在第3冊（第36–53回）頁118–187**；含「明家」者 1 张（頁179）。这解答了任务里「第36–53回之外其他册有无大理／明家图版」——**没有**。

## 五、旧称 ↔ 今日民族的对应（依据逐条写明）

| 旧称 | 本轮原文依据 | 对应 | 依据强度 |
| --- | --- | --- | --- |
| **Min-kia** | Garnier t.1 p.518：「La rive orientale est habitée par des Min-kia et des Pen-ti … Les Min-kia disent être venus des environs de Nankin. Leurs femmes ne se mutilent pas les pieds…」；同一段把 Min-kia 与 Pen-ti（汉移民后裔）分列 | 大理一带原住民＝今白族 | 强（族称＋地点＋形制＋与汉移民后裔分列） |
| **Min-kia（原住部落义）** | Bonin 1897 p.203：「quelques familles de Min-kia, **tribu indigène des environs de Tali**」 | 同上；「tribu indigène」是当时的族群定位语 | 中（族称＋地点，无形制） |
| **Minkia / Penti** | Anderson 1876：「the Minkia and Penti mixed races, descended from the early colonists planted by the Mongols」 | Minkia＝民家；**Penti 另算**（汉移民后裔） | 中（族称＋地点；「mixed races」为人种论措辞，不采信） |
| **Minchia** | 《Catholic Encyclopedia》1913：云南「chiefly **Minchia**, Lolos, Miao-tze, etc.」 | 云南主要非汉人群之一；与 Lolos（罗罗）**并列**而非等同 | 弱—中（仅名称；恰因并列可证「≠罗罗」） |
| **明家** | 《亜東印画輯》頁179：「『明家』は明代の屯田兵の後裔…大理附近に今尚その一部落を見る」 | 即民家（同书未用「民家」一词；日方以「明家」记之） | 强（族称＋大理附近＋形制）；族源句为 1920s 推论，不采信 |
| **民家** | 老舍 1939：城内官话／城外民家话；「所謂『民家』者，對官家軍人而言…」 | 大理一带原住民＝今白族 | 强（族称＋语言地理＋得名解释） |
| **猓々／Lo-lo** | 《亜東印画輯》頁138：蒙自箇舊的「猓々」，「頭巾を戴いた猓々の女」 | **罗罗（彝族）**，非白族 | 强（同册与明家分列）→ 本轮按反证处理，**bai_attested=0** |
| **Pen-ti／Penti** | Garnier p.518、Anderson 1876 | 「本地」＝元代汉移民后裔 | 强（两条独立原文一致）→ **不得并入民家** |

判定纪律：**只有原文同时给出族称与地点时才升 B 级以上**；只有族称无地点、或族称仅作并列者一律 C 级；凡族称与服饰可对读的才给 A。本轮无一条把 Lo-lo、Pen-ti 记作白族。

## 六、被墙的语种渠道（本轮实况）

| 渠道 | 语种 | 状态 | 说明 |
| --- | --- | --- | --- |
| **Persée**（BEFEO、Annales de Géographie 等） | 法文 | **墙** | 检索页能读到命中条目（如 `befeo_0336-1519_1910_num_10_1_2009`、`befeo_0336-1519_1908_num_8_1_4294`），但 `docAsPDF` 返回 403「protected by altcha」，doc 页正文前端加载，取不到逐字段落。**未绕** |
| **Gallica**（BnF） | 法文 | **墙** | 全部 `gallica.bnf.fr` 请求 403（含 ark 与 IIIF） |
| **Internet Archive** | 英文 | **墙** | 直连 000（超时），`web_fetch` 亦「site not supported」→ 带页扫描取不到，Morrison／Anderson 只能取 PG 电子本（无页码） |
| **HathiTrust** | 英文 | **墙** | 超时／403（与 r8b 结论一致） |
| **Biodiversity Heritage Library（BioStor）** | 英文 | **墙** | 403 |
| **digi-hub（Göttingen）** | 法文／德文 | **墙** | Anubis 人机校验（"Making sure you're not a bot"）拦全部 viewer/api。检索片段显示某专著有 Min-kia／Mong-houa 段，**未能落到页，故不采**（review TX15-R16） |
| **tbcas.jp**（東洋文庫） | 日文 | **墙** | 直连超时；《亜東印画輯》改由 Commons 镜像取 |
| **NDL Digital（dl.ndl.go.jp）** | 日文 | **半墙** | 条目页只回 JS 骨架，`ndlsearch` OpenSearch 超时；日本线改走 Commons 全量枚举 |
| **J-STAGE** | 日文 | **半墙** | 站可达，但结果页 JS 渲染，取不到文章列表 |
| **识典古籍** | 中文 | 可读（首页） | 本轮未用作族称检索（中文侧走 Wikisource 全文检索） |

可读且已用的渠道：**Wikisource（fr/en/zh，校对转录带印本页标）**、**Project Gutenberg**、**Wikimedia Commons（含 API 全量枚举）**。

## 七、权利与边界

- 全部来源为公有领域或开放获取：1873／1876／1895／1897／1913 年出版物（PD），《亜東印画輯》PD-Japan-organization，老舍《滇行短記》（本地研究用，不再发布）。
- 摘录均为**短句短段**（最长一条 6 句），不复制长文；原文逐字，译文另栏，不与原文混排。
- `branch_scope` 只到 `dali-yunnan` / `yunnan` 省级，不断言到村、甸、支系；「民家／明家／Min-kia」为历史称谓，**不直接等同现代白族某一支系**。
- `strict=0`、`publishable=0`：仅本地形制核对，未取得任何再发布授权；未推送、未联系机构、未登录、未绕墙。
- 5 条电子本段落（T04–T07、T10–T11）`page_verified=no`：PG／Wikisource 电子本无印刷页码，已在 `page_locator` 与 `limits` 里如实标注，不用估算页码冒充页核。

## 八、复跑与离线验收

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-texts-r8
python3 evidence/cache/atlas-texts-r15-minchia/gen_tables.py      # 五张表（沙箱 python3 即可）
/usr/bin/python3 docs/atlas-texts-r15-minchia/build_report.py     # 校验 + 报告 + qa.json（需 Pillow）
(
  /usr/bin/python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-texts-r15-minchia/report/atlas-texts-r15-minchia-report.html").resolve())) + "; const expectedImages = 5;")'
  cat evidence/cache/atlas-texts-r15-minchia/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-texts-r15-minchia/report/offline-qa.json evidence/cache/atlas-texts-r15-minchia/offline-qa.json
```

离线验收（断网、禁缓存、1280 与 390 两视口）：**5/5 图为 `data:image/jpeg` 内嵌并 `decode()` 成功，外部链接 0、外部资源 0、两视口 `scrollWidth` 均等于视口宽（无横向溢出）**，回执 `offline-qa.json`（任务 `文献图版离线验收 offline-FddqEl`）。

## 九、下一轮建议（按收益排序）

1. **把 T01 的「银珠帽」做成形制卡片**，与 r14-P07、r8 Colquhoun「Min-kia women and children」、r8b Garnier tome 2「Types de Min-kia (environs de Ta-ly)」四路并置，逐件比对帽形、珠数、佩者年龄——这是目前最可能产出形制结论的一条线。
2. **法文期刊仍是最肥的墙外田**。BEFEO 1910（t.10）与 1908（t.8）两篇命中条目已在 Persée 检索页上锁定，只差正文；下轮可换「BnF 的 Gallica 之外」的正规入口（如馆际互借的书目页、作者全集纸本）或请用户授权一次人机校验，**不要脚本绕**。
3. **digi-hub 那本含 Min-kia／Mong-houa 段的专著**值得人工过一次人机校验取页：它讲 Mong-houa（蒙化，今巍山）一带 Min-kia 的分布演化，正好补大理以南的空白。
4. 中文侧下一步不该再泛检索「民家」，应按**具体志书篇目**定点取页（光绪《云南通志》、民国《大理县志稿》土籍条已在 r8b，可补《蒙化志稿》《邓川州志》的「民家」「白人」条）。
5. 《亜東印画輯》01–08 的 1,422 页标题表已落盘，可作为**分区索引**复用：凡今后要找「某地某族」的日本调查图版，先查这张表，避免逐册翻检。
