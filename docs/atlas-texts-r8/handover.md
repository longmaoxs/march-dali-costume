# 交接 · atlas-texts-r8

## 一、完成状态

- 任务：民国及以前西方与中国考察记、民族调查资料、地方志与学术论文中的白族服饰图版、图注与历史来由文字；公开可核、优先 IA/NLC/公共数字图书馆/机构开放 PDF/公开学术平台。
- **净新图版 5 幅**（全部公有领域；SHA-256 与 dHash 均未命中旧库基线，最近 dHash 距离 11–15）。
- **文献/出处 17 行**（图版主行 4 行、文字叙述/摘要 10 行、止点 3 行；其中 L02/L04 为含图版引用的文字行）；**来源家族 14 条**；**复核 12 条**（含 7 条排除/止点/重复别名）。
- 严格净增 0、可发布净增 0；仅本地研究，未推送、未联系机构、未登录、未绕限制。
- 报告：单文件离线 HTML 995,566 bytes，SHA-256 `f610b63a66e0ad9250f8b67c5b390d692a981b33ad5ad02a6f5407fa74bc52ac`；1280/390 双视口断网解码 5/5、外链 0。

## 二、净新图版清单与下游接入建议

| ID | 原件（忽略目录） | 来源/定位 | 建议下游字段 |
| --- | --- | --- | --- |
| TX8-P01 | `evidence/cache/atlas-texts-r8/originals/TX8-P01_zhigongtu-bairen-man.jpg` | 《皇清職貢圖》卷七「景東等府白人」；IA `06078151.cn` 卷七 n32；1761 | `kind=illustration`, `era=清乾隆`, `branch=dali-yunnan`（跨府，非支系）, `parts=head|jacket|sash|lower-garment|barefoot`, `grade=B/研究`, `rights=public-domain`；附說文「又稱民家子」 |
| TX8-P02 | `.../TX8-P02_zhigongtu-bairen-woman.jpg` | 同卷「景東等府白人婦」；n33；1761 | 同上，另 `parts=headwrap|long-sleeved-jacket|apron|sash|leggings|shoes`；与 P01 成对，不拆作两独立人群 |
| TX8-P03 | `.../TX8-P03_garnier-taly-pl43.jpg` | Garnier 1873 Atlas 2e partie pl. XLIII；IA `gri_33125013762170` p102 | **仅语境图版**：`kind=composite-scene`, `branch=dali-yunnan`，注明含 Man-tse/Pa-y/Penlis/湖上渔妇/穆斯林兵士；勿逐人归 Bai，勿作严格服饰证据 |
| TX8-P04 | `.../TX8-P04_colquhoun-minkia-types-p258.jpg` | Colquhoun 1883 Vol.II plate facing p.258；IA `acrosschrysbeing02colq` n286 | `kind=engraving`, `branch=dali-yunnan (Tali Min-kia/Min-chia)`, `parts=headwear|headdress|earrings|jacket|sash`；群像未逐人注，不推断个人身份 |
| TX8-P05 | `.../TX8-P05_colquhoun-minkia-women-p275.jpg` | 同卷 p.275 页中插图；n306 | `kind=engraving`, `branch=dali-yunnan (Tali，据 p.262 文字)`, `parts=headwrap|jacket|apron|leggings|shoes|childwear`；刻版画，不作精确测量/婚况判断 |

图版原件只在 Git 忽略目录；报告在 `evidence/cache/atlas-texts-r8/report/atlas-texts-r8-report.html`；显示副本在 `report/display/`。安全文本在 `docs/atlas-texts-r8/`。

## 三、文字证据接入建议

| 文献 | 类型/年代 | 可直接引用的关键词句 | 接入建议 |
| --- | --- | --- | --- |
| 《雲南志略》〈諸夷風俗〉白人条（李京，元；Wikisource） | 元代民族志 | 「唐太和中…掠子女工技數萬人南歸，雲南有纂組文繡自此始」；「次工」斗笠覆黑氈；「攢頂黑巾」；青紗盤髮、金耳鐶、象牙纏臂、繡方幅、細氈上服 | 历史来由总纲（`origin-history`）；不当作具体支系服制 |
| 《皇清職貢圖》卷七白人条（1761；IA/NLC/Wikisource） | 清代官修图志 | 「白人其先居大理白崖川…又稱民家子」「風俗衣食悉倣齊民…亦有纏頭跣足衣短衣披羊皮者」 | 清中期「白人=民家子」名实与图版绑定；注意跨府分类 |
| 《南詔野史》胡蔚本·白民条（Wikisource） | 明清传世史书 | 「白民有阿白、白兒子、民家等名」「女鑲邊衣，以銀花銀吊為飾」「携傘障面」 | 历史名实与银饰/鑲邊衣文字；与《大理縣志稿》互证 |
| 《大理縣志稿》卷三〈土籍〉（1917；NLC/识典古籍） | 民国地方志 | 白民/民家子「女鑲邊衣，以銀花、銀吊為飾」；旱僰夷「男青布裹頭，簪花」「紅綠包頭」「衣五色衣，桶裙繡邊」 | 民国大理地方志文本；注意「僰人」分类争议，不把旱僰夷直接等同全部白族 |
| Garnier, *Voyage d'exploration en Indo-Chine*, I, pp.518–519（1873） | 法国考察记 | Ta-ly 东岸 Min-kia/Pen-ti；不缠足；青年男女「bonnet orné de perles d'argent」；注引 Atlas pl.XLIII | 晚清西方对 Tali Min-kia 的直接观察；与 P03 图版互注但不作单向对应 |
| Colquhoun, *Across Chrysê*, II, pp.257–258, 262, 275（1883） | 英国考察记 | Tali 湖周遭「Minkia or Min-chia (literally, native families)」；获 Min-chia 妇孺照片 | 与 P04/P05 绑定；Min-kia/Min-chia 为外来称谓 |
| Kingdon-Ward, *The Land of the Blue Poppy*, pp.203, 209（1913） | 英国博物探险记 | Minchia 少女「metal-studded cap」+「metal-studded collar」；妇女「tall dark blue turban」 | 滇西北变体文字；非大理支系，注意与 Lama 并论 |
| Johnston, *From Peking to Mandalay*, p.261（1908） | 英国旅行记 | Min-chia 意为「the people / families of people」 | 名称释读背景；无服饰细节 |
| Gervais-Courtellemont, *Voyage au Yunnan*, pp.200–201（1904） | 法国摄影旅行记 | Minchia 妇女「bonnets de folies」银铃帽饰、杜鹃花簪发 | 云南府市场背景；无 Minchia 专图 |
| 肖丽琼（2005）《大理地區白族服飾的起源及歷史》 | 学术摘要 | 青铜时代、唐初、南诏大理国、元、明至民国分期 | 史分期框架；全文/图版待机构库补 |
| 董淑涛（2019）《大理白族民家支系女性內束腰功能的探析》 | 开放全文论文 | 民家支系环洱海分布；内束腰/围腰/飘带三条腰带；15cm×180–200cm；三滴水；五色腰带传说 | 民家支系部件/工艺文字；PDF 图 1/2 未取作版 |

## 四、止点与下一步

| 优先 | 线路 | 最小可核路径 | 当前止点 |
| ---: | --- | --- | --- |
| 1 | NLC 中华古籍资源库《皇清職貢圖》武英殿本（六册） | 用 NLC 公开阅读器人工逐册对开核对卷七白人/白人婦，补叶码与高清 | 仅核馆藏记录/册次（aid=892，bid=262018–262023）；未自动下载阅读器内容 |
| 2 | NLC《大理縣志稿》16册原铅印本 | 公共阅读器/馆藏调阅核卷三叶码，补扫描图/原叶 | 引文据识典古籍录文与卷三页码；NLC 阅读器未自动化取图；原叶码待核 |
| 3 | 方国瑜《滇西邊區考察記》（1943） | NLC 读者账号或馆内阅读，查是否记白族/民家服饰 | 在线读书需登录（`loginout` 检查），未登录取 |
| 4 | HathiTrust《In the Far East》（1883）fulltext p.130 | 换合法网络/馆藏 HathiTrust 公开页复核 Min-kia 银珠帽段，或找原书 IA/JSTOR 本 | 直接访问 403/超时；只记检索索引，未引原文 |
| 5 | Fitzgerald《The Tower of Five Glories》（1941） | 图书馆借阅/授权电子版，查 Min Chia 服饰/照片图版 | PAHAR PDF 403、Open Library 无电子书、IA 无扫描；版权未过 |
| 6 | 肖丽琼 2005 全文/图版 | 机构 CNKI/期刊馆藏获取全文与图版 | 仅公开摘要；全文下载需机构/付费 |
| 7 | 民国期刊/调查补线 | 《西南边疆》《边政公论》《旅行杂志》1930s–40s 大理白族服饰照片/图注；中研院史语所1936年蒙化「縫補之婦」照片（catalog.digitalarchives.tw 被 Cloudflare challenge，未绕） | 未取得公开无挑战页/授权；列后续合法调阅 |

## 五、注意事项

- 不把「白人」「僰人」「民家」「Min-kia/Min-chia」直接等同于现代某一支系；所有图版 `branch_scope` 仅 `dali-yunnan` 级，Garnier pl. XLIII 标为混合场景。
- 5 图版虽原著属公有领域，扫描/平台条款未逐项法律审查；`strict=0`、`publishable=0`，下游如要出版须另做权利与图注审查。
- 文档中「净新」仅指本机旧库基线（12,969 图，7,171 SHA / 5,721 dHash）未命中；未与海外/线上其他图库做全网像面检索。
- 报告/图版/基线缓存均在 `evidence/cache/atlas-texts-r8/`（Git 忽略）；仅 `docs/atlas-texts-r8/` 安全文本与脚本在版本树中；未提交、未推送。
