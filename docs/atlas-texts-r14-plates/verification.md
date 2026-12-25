# verification.md · atlas-texts-r14-plates 核验记录

核验日期：2026-12-25（Asia/Shanghai）。所有核验均在本机离线可复跑；未登录、未绕限制、未推送、未联系机构。

## 1. 表完整性与口径

| 检查项 | 方法 | 结果 |
| --- | --- | --- |
| 四表齐备 | `ls docs/atlas-texts-r14-plates/` | plates 17 行 × 47 列；literature 16 × 13；sources 15 × 13；review 22 × 13；README / verification / build_report.py 齐备 |
| plate_id 唯一 | `build_report.py` 校验 | 通过（17 个唯一 id） |
| 图版↔来源 | 每行 `source_id` 必须存在于 sources.csv | 通过（SRC-AJG3 / SRC-DQ1925 / SRC-YNSZ / SRC-ZETLAND） |
| 图版↔复核 | review.csv 的 `plate_id` 集合与 plates 一致 | 通过（17 幅逐幅有复核行，另 5 条止点行） |
| 题注非空 | 每行 `caption_original.strip()` 非空 | 通过 |
| strict / publishable | 逐行断言 = 0 | 通过（17/17 为 0） |
| 族属断言与依据匹配 | `bai_attested=1` 的行必须 `evidence_kind` 含 `bai_named` | 通过（仅 P07） |
| 看图核对标记 | 每行 `caption_verified_by_image=yes` | 通过（17/17） |
| 级值合法 | `evidence_grade ∈ {A,B,C,D}` | 通过（A1 / B2 / C4 / D10） |

复跑：`/usr/bin/python3 docs/atlas-texts-r14-plates/build_report.py`（无 ERROR、无 WARNING，末行 `OK`）。

## 2. 逐字题注核对方法

1. 亜東印画輯（8 幅）：Commons 逐叶 JPG 的文件名引号内即印刷题注；文件页 description 的 `{{quote}}` 块按原页排版录有「●题注＋说明段」。两者与图像三者对齐后抄录，保留原日文旧字（「既婚女」「段通」「菅笠」「明家」）、原括注「（印畫の複製を嚴禁す）」与间隔号「●」，不改写、不译写。
2. 震災報告（6 幅）：题注为图版下的村名／校名，照录原字，如「大理中鄕小衣庄村」保留「鄕」（不改为「鄉」）、「大理馬久邑村」保留「馬」。
3. 《地震志》翻印（2 幅）：题注为志书图版说明「大理南门施粥厂之灾民」等，简体照录（原书为简体印刷）。
4. Zetland（1 幅）：题注 `The southern gateway, Tali Fu.` 三处一致（Commons `ImageDescription`、Commons 文件名、英文维基文库 Page 307 转录），英文照录、不补门名。
5. 译文只出现在 `notes` 与报告正文的评注栏，不与原文混排。

## 3. 哈希与去重复核

- 逐图重算 SHA-256 与 dHash64，与 plates.csv 内值比对：**17/17 一致**（`/usr/bin/python3`＋Pillow；沙箱 `python3` 无 PIL）。
- 基线合并：`evidence/cache/atlas-texts-r8b/baseline.json`（13,323 项）＋ `evidence/cache/atlas-collection-r13-yunlong-lanping/baseline.json`（18,514 项）＝ 31,837 项资源；去重后 **11,694 个唯一 SHA-256**、**9,159 个唯一 dHash**。阈值：dHash 汉明距离 ≤6 视为近似重复（沿用 r13/r8b 口径）。
- 结果：

| 判定 | 图版 | 依据 |
| --- | --- | --- |
| SHA 精确命中（完全重复） | P01、P02、P03、P06、P08、P17 | 旧库已有同字节文件 |
| dHash 距离 0（近似重复） | P13、P14 | 旧库已有同图不同编码 |
| 净新 | P04、P05、P07、P09、P10、P11、P12、P15、P16 | SHA 未命中，最近 dHash 距离 12–16（P16=12、P11/P15=13、P04/P05/P09=14、P07/P10=16） |

`plates_hash_check.json` 记录每幅的实算 sha256／dhash64／是否精确重复／最近 dHash 距离／文件字节。

**P17 的特殊性**：SHA 命中说明旧库二进制层早已下载过这张 Zetland 图版，但历轮从未把它著录为图版（`docs/` 内检索「southern gateway」「Zetland」在 r14 之前为 0 命中）。本轮按「只计净新」口径补录为图版行但 `net_new=0`，并在此明示，避免下游把 17 行误读为 17 幅净新。

## 4. 报告与离线双视口验收

- 报告：`evidence/cache/atlas-texts-r14-plates/report/atlas-texts-r14-plates-report.html`
  **2,278,733 bytes**，SHA-256 `6dc7457850e69a30459b3887adbb80f3bfbef2f816109ade6dcad665e8009550`（`qa.json` 记录同值）。
- 结构：图片全部 `data:image/jpeg;base64` 内嵌（900px 缩略、quality 70）；出处 URL 以纯文本 `span.mono` 显示，**不写 `<a href>`**，因此离线不产生任何外部请求；无外部 CSS/JS/字体。
- 验收脚本：`verify_offline_run.js`（与 `docs/atlas-texts-r14-plates/` 同源；把报告复制到新建空目录 → CDP `Network.emulateNetworkConditions{offline:true}` ＋ `Network.setCacheDisabled{true}` → 1280 与 390 两视口逐图 `img.decode()`）。
- 命令与回执：

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-texts-r8
(
  /usr/bin/python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-texts-r14-plates/report/atlas-texts-r14-plates-report.html").resolve())) + "; const expectedImages = 17;")'
  cat evidence/cache/atlas-texts-r14-plates/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-texts-r14-plates/report/offline-qa.json evidence/cache/atlas-texts-r14-plates/offline-qa.json
```

```json
{"task":"文献图版离线验收 offline-uAxWlv","checks":[
 {"onLine":false,"images":17,"embedded":17,"decoded":17,"externalLinks":0,"externalResources":0,"viewport":1280,"width":1280},
 {"onLine":false,"images":17,"embedded":17,"decoded":17,"externalLinks":0,"externalResources":0,"viewport":390,"width":390}]}
```

- 判定：两视口 **17/17 内嵌、17/17 decode 成功**；外部链接 0、外部资源 0；`scrollWidth == innerWidth`（1280=1280、390=390），无横向溢出。
- 截图留证：`report/viewport-1280.png`、`report/viewport-390.png`（同一次 ego-browser 会话，1280×1000 / 390×1000 视口首屏）。

## 5. 来源逐条核对与未入表候选

| 来源 | 核对动作 | 结论 |
| --- | --- | --- |
| Commons `File:亜東印画輯 第3冊.pdf` | 列全冊图版（181 幅）＋取 8 幅逐叶 JPG，比对第 5 冊确认無雲南段 | 可用；8 幅入表 |
| Commons NLC511 震災報告 PDF | 取 6 幅图版 JPG（12/19/20/21/22/24）逐幅看圖 | 可用；6 幅入表（均 D 级） |
| Commons《地震志》两图 | dHash 比对旧库 | 重复；入表不计净新 |
| Commons `File:A_wandering_student_in_the_Far_East_vol.1_-_The_southern_gateway,_Tali_Fu.jpg` | API `imageinfo` 取 url/size/extmetadata；原件下载 832,447 bytes / 2989×1983；题注三处比对 | 可用；入表 P17 |
| Internet Archive | `curl` 直连（25 s 超时，`000`）；`web_fetch` 返回「site not supported」 | 不可达；不绕 |
| Gallica | HTML 与 SRU 端点均 403 | 不可达；不绕 |
| HathiTrust | babel/catalog 超时／403（同 r8b） | 不可达；不绕 |
| NLC `read.nlc.cn` | 超时；且需登录 | 不登录、不绕；改走 Commons NLC511 镜像 |
| Wikisource / Gutenberg 站点页 | 页面可读；Gutenberg 搜索页注释明令改用 `catalog.rdf.bz2`，故未抓搜索页 | 文本层可用，未批量抓取 |
| Commons 全文检索（`list=search`） | 多次返回 `cirrussearch-too-busy` | 改用 `list=allcategories` / `list=allimages&aiprefix` / `list=categorymembers` 枚举 |

未入表候选（按硬要求「无原文依据不入证据」处理）：

- `originals/candidate-unidentified.jpg`（1,160,997 bytes，1128×1597）：内容为震灾废墟、无人物；下载成功但**未锁定出处页与直链**，无题注原文可引，故不入表，仅留档。
- `TX14-D01.jpg`（0 字节）：抓取失败残留，已删除。
- 震災報告圖版 10「大理縣崇文街北」、圖版 18「大理北大街」：因 Commons 限流（429）未取到图像，未核看、未入表；下一轮补齐。
- 「Tour de la Victoire, Dali (1900)」明信片：卡片印字为「Yunnanfou - Tour de la Victoire」，上传者德文注记称大理塔，**地点表述存在歧义**，未入表。

## 6. 止点清单（review.csv 内 5 条 stop_point）

1. 《雲南大理鳳儀等屬地震區域圖說》（童振藻编，1925.4，14 页）：文件页可达，14 页未逐页核。
2. 《雲南大理等屬地震報告》（NLC511-023031404023547-9905）：文件页可达，未逐页核。
3. 《良友》1926–1945（正刊 172 期＋特刊 2 期）：无免登录全期影像。
4. 《東方雜誌》1904–1948：Commons 仅零散期，未见云南服饰图版。
5. 《白族社會歷史調查》一—五、《喜洲志》、南洋勸業會／雲南出品展覽會／巴拿馬賽會图录：仅书目或展會史，无公开图版页。

## 7. 每完成一张表即落盘

按顺序落盘并各自即时校验：

1. `plates.csv`（`gen_tables.py`）→ 17 行，列数 47。
2. `literature.csv`、`sources.csv`（`gen_tables2.py`）→ 16 行 / 15 行，列数 13。
3. `review.csv`（`gen_tables3.py`）→ 22 行（入证 10、排除重复 7、止点 5）。
4. `build_report.py` → 校验 + 报告 + `qa.json` + `plates_hash_check.json`。
5. `verify_offline_run.js` → `offline-qa.json` + 双视口截图。

每步均在落盘后立即读取行数／列数或回执确认，未出现「先写多表、最后统一校验」的批量落盘。
