# 核验记录 · atlas-texts-r8

2026-12-20 CST。所有核验在本地完成；未推送、未改旧账、未联系机构、未登录、未绕限制。图版原件、显示副本、单文件报告与基线缓存均在 Git 忽略目录 `evidence/cache/atlas-texts-r8/`；安全文本与脚本在 `docs/atlas-texts-r8/`。

## 1. 数据表完整性

| 文件 | 行数 | 列数 | 校验 |
| --- | ---: | ---: | --- |
| `literature.tsv` | 17 | 18 | 表头/行宽一致；`record_id` 唯一；`family_id` 全部在 `sources.csv`；`plate_ids` 全部在 `plates.csv` |
| `plates.csv` | 5 | 35 | `plate_id` 唯一；`family_id`/`source_id` 全部在 `sources.csv`；SHA-256 与 dHash 均唯一 |
| `review.csv` | 12 | 19 | 5 条纳入图版、7 条排除/止点/重复别名；引用 `plate_id`/`record_id` 均存在 |
| `sources.csv` | 14 | 12 | `family_id` 唯一；`net_new_plates`/`literature_rows` 与表内逐家族计数一致（合计 5 / 17） |
| `report-image-map.csv` | 5 | 10 | 与 `plates.csv` 逐图对应；`original_sha256` 与原件一致；`embedded_sha256` 与报告内嵌显示副本一致 |

`build_report.py` 每次运行自动重做上述一致性校验、图版 SHA-256/dHash 校验、旧库基线命中检查、显示副本生成与报告构建；任一失败直接退出非零。

## 2. 图版原件哈希与去重基线

旧库基线：扫描同项目兄弟工作区与主仓共 **12,969** 个图像文件，得 **7,171** 个唯一 SHA-256、**5,721** 个唯一 dHash（脚本 `docs/atlas-texts-r8/scan_baseline.py`，输出 `evidence/cache/atlas-texts-r8/baseline.json`）。

| 图版 | 尺寸 | bytes | SHA-256 | dHash | 旧库 SHA 命中 | 旧库最近 dHash 距离 | 判定 |
| --- | --- | ---: | --- | --- | --- | ---: | --- |
| TX8-P01 | 1934×2757 | 406,964 | `c377d1f771745f14af6b951de2ca9d5fafd6538d7e29687a2f435d3e1f8ad508` | `8606373331333189` | 否 | 13 | net-new |
| TX8-P02 | 1971×2764 | 386,600 | `417684244fadaf1e0eb1f47540a9862af1c47abdd39e43dfd0fc9cda547a7905` | `2606363331321128` | 否 | 14 | net-new |
| TX8-P03 | 3000×2160 | 587,562 | `c22b1f2f3ab10477158ba5acb85b4cdbd237f08c2d48c3a25789d7da9bf9bbec` | `59c6c4ccc4c4c101` | 否 | 11 | net-new |
| TX8-P04 | 2654×2188 | 924,774 | `aa68d59e36c89bd15da231109ecb813b6495db27d42a54598f2ae2b617856c51` | `17e1c9d0d1f0d7e1` | 否 | 15 | net-new |
| TX8-P05 | 1795×3000 | 876,770 | `29753d8336392e137440924d8eb3e649e31224aff6644fc7575b1734c25f6922` | `012489c9c8d80000` | 否 | 15 | net-new |

- 5 图版原件 SHA-256 与 `plates.csv` 一致：**5/5**；图版间 SHA-256、dHash 均唯一。
- 旧库命中阈值按前轮口径 dHash 汉明距离 ≤6 提示复查；本轮最近距离 11–15，均未命中；旧库基线无相同 SHA-256。
- 注意：此处「净新」仅指本机旧库基线未命中，未做全网像面检索。

## 3. 报告与内嵌哈希核对

- 单文件报告：`evidence/cache/atlas-texts-r8/report/atlas-texts-r8-report.html`
- 大小：**995,566 bytes**
- SHA-256：`f610b63a66e0ad9250f8b67c5b390d692a981b33ad5ad02a6f5407fa74bc52ac`
- HTML 中 `src="data:image/jpeg;base64,` 计数：**5**
- HTML 中外部 `href="http` 计数：**0**；无外部脚本/样式/字体/图片引用
- 内嵌显示副本（`report/display/TX8-P01..P05.jpg`）SHA-256 与 `report-image-map.csv` 的 `embedded_sha256` 一致：**5/5**
- 报告内嵌图片不写外部链接，所有出处 URL 以纯文本显示（`span.url`），离线可读。

## 4. 离线双视口验收

脚本：`evidence/cache/atlas-texts-r8/verify_offline_run.js`（将最终报告复制到新建空目录、Chrome CDP `Network.emulateNetworkConditions{offline:true}` 且 `Network.setCacheDisabled{true}`，对 1280 与 390 视口逐图 `img.decode()`）。

命令：

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-texts-r8
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-texts-r8/report/atlas-texts-r8-report.html").resolve())) + "; const expectedImages = 5;")'
  cat evidence/cache/atlas-texts-r8/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-texts-r8/report/offline-qa.json evidence/cache/atlas-texts-r8/offline-qa.json
```

回执（`offline-qa.json`，任务 `文献图版离线验收 offline-5hhQLm`）：

```json
{
  "task": "文献图版离线验收 offline-5hhQLm",
  "checks": [
    {"onLine": false, "images": 5, "embedded": 5, "decoded": 5, "externalLinks": 0, "externalResources": 0, "viewport": 1280, "width": 1280},
    {"onLine": false, "images": 5, "embedded": 5, "decoded": 5, "externalLinks": 0, "externalResources": 0, "viewport": 390, "width": 390}
  ]
}
```

结论：1280/390 两视口均断网 `navigator.onLine=false`、5/5 为 `data:image/jpeg` 内嵌并逐一 decode 成功、外部链接 0、外部资源请求 0、无横向溢出（`viewport==width`）。

## 5. 来源文本与图版逐条核对

1. **HQZGT-1761（《皇清職貢圖》卷七）**：下载 IA `06078151.cn` 公开 PDF（4,242,101 bytes，157 页）与 n32/n33/n34 w600 页图；本地 PDFKit 逐页渲染核对页序、图题、叶码与说文；确认 n32=景東等府白人（第十六葉）、n33=景東等府白人婦、n34=說文（第十七葉）；Wikisource〈皇清職貢圖 (四庫全書本)/卷7〉录文逐字对读；NLC 记录页（data_892，fid=GBZX0301013425）核对书名/版本「清乾隆武英殿刻本 六冊」/藏处（天津圖書館）。
2. **GARNIER-1873**：下载 IA `voyagedexplorati01fran` OCR 与 `gri_33125013762170` Atlas PDF（108 页）；核 vol.1 pp.518–519 原文与脚注「Voy. Atlas, 2e partie, pl. XLIII」；Atlas〈Explication des planches〉Planche XLIII 文字与彩图 p102 逐一对读；图版经 OCR 校字（原 OCR 有错拼，已按可读题名与上下文校正，保留必要短引）。IA 元数据 `NOT_IN_COPYRIGHT`（Getty 本）。
3. **COLQUHOUN-1883**：下载 IA `acrosschrysbeing02colq` OCR；IA 全文定位 p.257–258、262、275 与图版 facing p.258；下载 `page/n286_w1600.jpg` 与 `page/n306_w1600.jpg` 逐图目视核对图题；图版清单（List of Illustrations）核「Types of Min-kia (or Min-chia) at Tali」「Min-chia women and children」。
4. **NANZHAO-YESHI**：Wikisource API 取〈南詔野史 (胡蔚本)〉raw（111,385 bytes），核〈白民〉条原字；与〈大理縣志稿〉卷三对读（「阿白、白兒子、民家」与「女鑲邊衣，以銀花銀吊為飾」基本一致）。
5. **YUNNAN-ZHILUE**：Wikisource API 取〈雲南志略〉wikitext（12,406 chars），核〈諸夷風俗〉白人条原字（含校记字）；与《蜀中廣記》所引李京文互证。
6. **DALI-XIANZHI-1917**：NLC 记录页核「民國6年[1917] 鉛印本 16冊 索取號 地350.319/41 責任者 張培爵/周宗麟」；识典古籍公开页取卷三〈土籍〉全文与 chapter metadata（卷三，chapterOrder 6，startPageNum 127）；引文逐字核。识典古籍 NLC 在线读书页需其阅读器，未自动下载，仅核目录与著录。
7. **XIAO-2005**：CNKI 期刊公开入口页核标题/作者单位/刊期 2005(04):99–101/出版日期 2005-12-30/摘要原文。
8. **DONG-2019**：下载西北师范大学机构库 PDF（2.7MB，8 页）并用 PDFKit 提取全文；核作者、摘要、民家支系分布、三腰带、内束腰尺寸与五色腰带段；万方公开页核 2019.22，与 CNKI 2019年14期并存，已在 limits 记录待核原刊。
9. **LAND-BLUE-POPPY-1913 / JOHNSTON-1908 / GERVAIS-1904**：IA 元数据核年份/出版者/扫描集合；OCR 检索核引文与页码/图版清单；均已记录非大理支系或泛称边界。
10. **止点**：NLC 方国瑜《滇西邊區考察記》在线阅读器权限脚本显示 `loginout` 登录检查，未登录、未绕，仅记录馆藏页；HathiTrust `babel.hathitrust.org` curl/web_fetch 直接访问 403/超时，未取得原页；Fitzgerald 1941 PAHAR HEAD 403、Open Library `no_ebook`、IA 无扫描；Gallica/BnF 图版页 Cloudflare 拦截未绕；中研院数字典藏目录被 Cloudflare challenge，未绕；《服裝學報》2026 罗罗论文已下载但主题为彝族罗罗，按范围排除。

## 6. 已知边界

- 「白人」「白民」「民家」「Min-kia/Min-chia」为历史称谓/外來分类，不能直线等同现代白族某一支系；图版归属均只到 `dali-yunnan` 级，Garnier pl. XLIII 明确为多族群混合场景。
- 5 图版原著属公有领域（1761/1873/1883），扫描来自 IA 公开页；未逐项法律审查平台条款；按内部研究管理（`strict=0`, `publishable=0`），未发布、未推送。
- 图版为刻本/石印/刻版画，比例与细节可能经规范化或刻工简化；不作精確测量或婚况/年龄推断。
- 引文仅摘必要片段，无整书复制；OCR 引文已在核验中标注/校正明显错拼。
- 早期文献中《大理縣志稿》卷三引文据识典古籍录文，原铅印本叶码与个别字（如「愼中」当「滇中」）待 NLC 原叶复核。
- 重建报告会更新生成时间与报告哈希；重建后须重跑离线脚本、核对 `report-image-map.csv` 并更新上文哈希。
