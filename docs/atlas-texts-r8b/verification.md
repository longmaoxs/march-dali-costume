# 核验记录 · atlas-texts-r8b

2026-12-24 CST。所有核验在本地完成；未推送、未改旧账、未联系机构、未登录、未绕限制。图版原件、原始核验页、显示副本、单文件报告与基线缓存均在 Git 忽略目录 `evidence/cache/atlas-texts-r8b/`；安全文本与脚本在 `docs/atlas-texts-r8b/`。

## 1. 数据表完整性

| 文件 | 行数 | 列数 | 校验 |
| --- | ---: | ---: | --- |
| `literature.tsv` | 13 | 18 | 表头/行宽一致；`record_id` 唯一；`family_id` 全部在 `sources.csv`；`plate_ids` 全部在 `plates.csv` |
| `plates.csv` | 4 | 35 | `plate_id` 唯一；`family_id`/`source_id` 全部在 `sources.csv`；`record_id` 在 `literature.tsv`；SHA-256、dHash 均唯一 |
| `review.csv` | 14 | 19 | 4 条纳入图版、4 条文字/文字页、6 条排除/止点/负向排查；引用 `plate_id`/`record_id`/`family_id` 均存在 |
| `sources.csv` | 14 | 12 | `family_id` 唯一；`net_new_plates`/`literature_rows` 与表内逐家族计数一致（合计 4 / 13） |
| `report-image-map.csv` | 4 | 10 | 与 `plates.csv` 逐图对应；`original_sha256` 与原件一致；`embedded_sha256` 与报告内嵌显示副本一致 |

`build_report.py` 每次运行自动重做上述一致性校验、图版 SHA-256/dHash/尺寸/字节校验、旧库基线命中检查、显示副本生成与报告构建；任一失败直接退出非零（本轮通过）。

## 2. 图版原件哈希与去重基线

旧库基线：载入 r8 baseline（兄弟工作区＋主仓 12,969 个图像文件，7,171 唯一 SHA-256、5,721 唯一 dHash），再补扫本工作区 `atlas-texts-r8` 既有图像（含 r8 5 图版与显示副本等 535 个候选、354 个新增唯一 SHA；排除 `atlas-texts-r8b` 自身），输出 `evidence/cache/atlas-texts-r8b/baseline.json`。合并后共 **13,323** 个图像/资源、**7,525** 个唯一 SHA-256、**6,050** 个唯一 dHash。

| 图版 | 尺寸 | bytes | SHA-256 | dHash | 旧库 SHA 命中 | 旧库最近 dHash 距离 | 判定 |
| --- | --- | ---: | --- | --- | --- | ---: | --- |
| TX8B-P01 | 3840×2211 | 3,294,394 | `74d54d70d27cc86fb7abcbef23f59369a5723e8ecdf31950394e7bdf8363e400` | `412b45d4d4d44461` | 否 | 14 | net-new |
| TX8B-P02 | 1920×2602 | 468,082 | `accf7712b1a3e84d845bac283b6fd99fded6e7578fbaef7f03dd97cd513df4b2` | `b2554dd4b63c2eb4` | 否 | 18 | net-new |
| TX8B-P03 | 777×620 | 254,990 | `390eb47bcbdfd9ec11e9903dc3fd8cfa9813332745bcd3c85621431fea164476` | `b4b6b48d98b0790a` | 否 | 16 | net-new |
| TX8B-P04 | 1280×1483 | 522,841 | `bb11bff2fbcca21b29ab1ee53e7831257b5228938221b2d21f1ecd7551578328` | `1b9b8b83cbdb7b6f` | 否 | 15 | net-new |

- 4 图版原件 SHA-256 与 `plates.csv` 一致：**4/4**；图版间 SHA-256、dHash 均唯一。
- 旧库命中阈值按前轮口径 dHash 汉明距离 ≤6 提示复查；本轮最近距离 14–18，均未命中；旧库基线无相同 SHA-256。
- 注意：此处「净新」仅指本机旧库基线未命中，未做全网像面检索。

## 3. 报告与内嵌哈希核对

- 单文件报告：`evidence/cache/atlas-texts-r8b/report/atlas-texts-r8b-report.html`
- 大小：**973,811 bytes**
- SHA-256：`d7d37c0962da39c102e441adef8ffed649bc4973c9570d7b76e3aa3646dd0104`
- HTML 中 `src="data:image/jpeg;base64,` 计数：**4**
- HTML 中外部 `href="http` / `src="http` 计数：**0 / 0**；无外部脚本/样式/字体/图片引用
- 内嵌显示副本（`report/display/TX8B-P01..P04.jpg`）SHA-256 与 `report-image-map.csv` 的 `embedded_sha256` 一致：**4/4**
  - P01 `8d9ff9e31e8040f91585c05df40242c5a9938199190c775d695a842c4e7d36b8`（1280×737）
  - P02 `a6048d892545c0b594c159937fa8f64342b1fa34c634e20f5fd693376fbccf4b`（945×1280）
  - P03 `bce7c8f0d43910761b238c13d9b5b99dba6cb2ca4241876aea79f0e07e42f656`（777×620）
  - P04 `790f2725259deb054a6c7b0db4b7daa8d3bb7b79948b318f9a0502d5b7d88c4d`（1105×1280）
- 报告内嵌图片不写外部链接，所有出处 URL 以纯文本显示（`span.url`），离线可读。

## 4. 离线双视口验收

脚本：`docs/atlas-texts-r8b/verify_offline_run.js`（与 cache 内副本一致；将最终报告复制到新建空目录、Chrome CDP `Network.emulateNetworkConditions{offline:true}` 且 `Network.setCacheDisabled{true}`，对 1280 与 390 视口逐图 `img.decode()`）。

命令：

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-texts-r8
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-texts-r8b/report/atlas-texts-r8b-report.html").resolve())) + "; const expectedImages = 4;")'
  cat docs/atlas-texts-r8b/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-texts-r8b/report/offline-qa.json evidence/cache/atlas-texts-r8b/offline-qa.json
```

回执（`offline-qa.json`，任务 `文献图版离线验收 offline-4d9X8b`）：

```json
{
  "task": "文献图版离线验收 offline-4d9X8b",
  "checks": [
    {"onLine": false, "images": 4, "embedded": 4, "decoded": 4, "externalLinks": 0, "externalResources": 0, "viewport": 1280, "width": 1280},
    {"onLine": false, "images": 4, "embedded": 4, "decoded": 4, "externalLinks": 0, "externalResources": 0, "viewport": 390, "width": 390}
  ]
}
```

结论：1280/390 两视口均断网 `navigator.onLine=false`、4/4 为 `data:image/jpeg` 内嵌并逐一 decode 成功、外部链接 0、外部资源请求 0、无横向溢出（`viewport==width`）。最终报告生成后重跑离线验收并覆盖回执；报告内嵌离线说明取自前一次相同检查数值（4/4、0/0/0）。

## 5. 来源文本与图版逐条核对

1. **HQZGT-XIESUI-1769（清宫彩绘本《職貢圖》第140幅）**：Commons 文件页核授权 Public domain/PD-100、日期 1769、来源 Gallica BnF 四册本（cb444768402）；下载 3840×2211 档目视，第140幅右题「景東等府白人」、左题「景東等府白人婦」，右汉文题记、左满文题记；题记逐字与文渊阁本、r8 薈要本对读（「後居」「纏頭」「舊」等文系一致）；原档 9000×5183（Commons 记录），本地采用 3840 档并在 limits 注明。
2. **HQZGT-SIKU-WENYUANGE（文渊阁四库全书 0594册 页645）**：Commons 文件页核「影印文淵閣四庫全書 史部 地理類 第0594冊…皇清職貢圖」与 Public domain；下载 DjVu page645 1920px（1920×2602）目视：上图下文，右白人（斗笠/短衣/跣足/杖）、左白人婦（包头/长衣/提篮），下为白人说文，版心「欽定四庫全書 皇清職貢圖 卷七 十六」、影印叶码594-640；Wikisource《皇清職貢圖 (四庫全書本)/卷7》proofread 页645 与页637目录逐字对读；确认页637目录列「景東等府白人」「景東等府白人婦」。
3. **HQZGT-WUYINGDIAN-NLC（武英殿本，止点）**：NLC 记录页核「皇清職貢圖 九卷／清乾隆武英殿刻本 六冊」、六冊 bid 262018.0–262023.0、封面 `GBZX0301013425_001..005.jpg`（307×526 可下载）；阅读器页 `OutOpenBook?aid=892&bid=262018.0` 与 `static/webpdf/indexnobj.html` 核需权限/登录；以页面 token 调 `getReaderNew`（不带登录会话）返回 HTTP 200、Content-Length 0，判定未登录不可取正文，未绕、未再试；北京市东城区图书馆「服装古籍资料库」公开页录卷七白人条与四库本互证（第三方录文，未冒充武英殿原叶）。
4. **YIREN-TUSHUO-NLC（夷人圖說）**：Commons PDF 元数据核 4,947,700 bytes、21 页、Public domain、描述列粮道/迤东/迤西/迤南各府属；PDFKit 渲染 21 页，p.3 右半叶目视核字：「糧道所轄／雲南府／子間…普特…白人，古白國之支流，舊訛僰為白，遂稱為一類，而實不相通。力穡知禮，又謂之民家子。雲南府及大理有之。」；识典古籍同文录文对读。确认该扫描为文字册、无彩图。
5. **BODLEIAN-MS-CHIN-C37（雲南三迤百蠻圖 卷二页3）**：Digital Bodleian 物件页 `fa83b7ac-821f-4824-84dc-d1a18d5d99a8` 元数据核题名「雲南三迤百蠻圖：全部」、4卷、经折装、244 plates、19th or early 20th century、Photo © Bodleian Libraries（CC BY-NC 4.0）；API `digital2.bodleian.ox.ac.uk/objects/...` 返回 surfaceCount 259；IIIF manifest 核卷次 58/56/76/62 页，卷二 `2: p. 3` canvas `cdfbc019-ec81-439a-b5ed-7f3eecc03d91`；下载 1280px 影像目视：右上题「白人，古白國之支流也，舊訛僰為白，遂稱為一類，而實不相通。力穡知禮，又謂之民家子。雲南府及大理府有之」，图绘二牛耕作、斗笠短衣挽裤跣足扶犁；与 NLC《夷人圖說》p.3 对读。权利明确标注原著 PD、Bodleian 数字影像 CC BY-NC 4.0，本地非商业研究、未再发布，publishable=0。
6. **GARNIER-1873-V2**：Commons PDF 元数据核 37,718,349 bytes、542 页、Public domain（IA gri_33125013762295，Commission d'exploration du Mékong）；下载页面缩略 p.336–349 并 OCR 定位 printed p.329 = PDF page 341（header「POPULATIONS MIXTES DU SUD DE LA CHINE. 329」）；目视该页页中木刻图题「TYPES DE MIN-KIA (ENVIRONS DE TA-LY).」，图绘三人；r8 缓存 IA OCR 核 `voyagedexplorati02fran` pp.329–330 正文与「Table des gravures」图题/绘者；与 r8 Atlas 2e partie pl. XLIII（gri 33125013762170）为不同图版，已注明区分。
7. **HOSIE-1890**：Project Gutenberg #44842 下载 HTML/text（775,485/577,397 bytes）；HTML page anchors 核 `id="Page_130"`（Shang-kuan 北村 Min-chia）与 `id="Page_136"`（Min-chia maidens 黑布帽缀白珠）；索引核「Min-chia tribe, 130; maidens, 136」；全文仅 3 处 [Illustration]（卷首/宜昌峡/地图），确认无 Min-chia 图版；Commons PDF 文件页元数据核对。
8. **JOHNSTON-1908-R8B**：r8 缓存 IA OCR（`frompekingtoman00johngoog_djvu.txt`）检索「turbans / straw sun / silver knob」定位上下文，页眉 OCR「268 LI-CHIANG TO TALI-FU」（OCR 作 t68）、章节「Li-chiang to Tali-fu」；索引核 Min-chia 261, 289–292；本环境 IA 直连超时，未重下原书，已在 limits 注明页眉 OCR 需原叶再核。
9. **DALI-XIANZHI-1917-R8B**：Commons 文件 `NLC403-312001079871-102273 大理縣誌稿 民國6年(1917) 卷四.pdf` 元数据核 11,114,657 bytes、49 页、Public domain、描述「卷之三 建設部 沿革 開化起因 城市 鄉鎭 署所 戶籍 文通」，确认 NLC「卷四」即书卷之三；PDFKit 渲染 49 页，目视叶35（p035_R）与叶36（p035_L）：「土籍…水僰夷…旱僰夷…白民有阿白、白兒子、民家子等名，縣中土籍亦多民家子。又白國之後，即滇中之土著，婦女出門，攜傘障面，謂之避嫌…女鑲邊衣，以銀花、銀吊為飾」；与识典古籍对读，确认识典「慎中」原叶作「滇中」、「多民家」原叶作「多民家子」；原叶无服饰插图。
10. **TIANQI-DIANZHI / MIAOMAN-ALBUMS / WELLCOME / FITZGERALD / HATHITRUST**：`天啓滇志(一).djvu` Commons 文件页 HTTP 200，但未逐册定位；RSL《百苗圖》文件描述明言 Guizhou 82-entry、Harvard《苗蠻圖說》/《滇苗圖說》与上海图书馆《苗蠻圖一卷》著录为苗图系统，未用作白人证据；Wellcome L0031309 目视题字「白汆人」、英文目录「Bai Sharen couple」，明确排除，未混同白人/民家；Fitzgerald 沿用 r8 止点（版权未过/无公开全文）；HathiTrust babel/catalog 本环境 curl/web_fetch 均超时/403，未取原页。

## 6. 已知边界

- 「白人」「白民」「民家」「Min-kia/Min-chia」为历史称谓/外來分类，不能直线等同现代白族某一支系；所有图版 `branch_scope` 仅到 `dali-yunnan`/`yunnan/dali` 级，不作支系级归属。
- TX8B-P01–P03 原著属公有领域（1769/1761/1873）；TX8B-P04 原著公有领域但 Bodleian 数字影像 CC BY-NC 4.0，仅本地非商业研究使用、未再发布，`publishable=0`、`strict=0`。扫描/平台条款未逐项法律审查。
- 图版为彩绘本、抄本影印或木刻/刻版画，比例与细节可能经规范画法、传抄改绘或刻工简化；不作精确测量或婚况/年龄推断。
- 引文仅摘必要片段，无整书复制；OCR 引文已在核验中标注/校正明显错拼；Garnier 引文保留法文原文短句，未复制长段。
- 《大理縣志稿》引文据 NLC/Commons 铅印本原叶扫描（叶35–36），但原书其余卷及 NLC 阅读器未逐册核；《天啓滇志》未逐册定位；《皇清職貢圖》武英殿本原叶未取。
- 重建报告会更新生成时间与报告哈希；重建后须重跑离线脚本、核对 `report-image-map.csv` 并更新上文哈希（本轮最终哈希已在上文列出）。

## 7. 权利与操作合规

- 未 `git commit`/`git push`；未修改 `docs/atlas-texts-r8` 或 `evidence/cache/atlas-texts-r8` 旧账；仅新增 `docs/atlas-texts-r8b/` 与忽略目录 `evidence/cache/atlas-texts-r8b/`。
- 未登录任何平台/机构账号；未联系机构；未绕过 Cloudflare/403/登录/付费墙；NLC 阅读器无会话返回空即止，HathiTrust/Fitzgerald 超时或版权限制即止。
- 仅使用公有领域扫描、公开 CC 授权影像（已署名/标明条款）与可公开引用短摘录；图版原件、报告与缓存均留在 Git 忽略目录。
