# verification · R23-W1 原句回补专项

> 自检日期：2027-01-01。以下断言均由实际文件与公开原页核对得出。

## 1. 覆盖与行数

| 文件 | 实测数据行 | 应为 | 结果 |
|---|---|---|---|
| `original-sentences.csv` | 5（4 条目标＋1 行必要附行） | 4＋必要附行 | PASS |
| `search-log.csv` | 42（逐单元格检查无空值） | 逐条记录、不许留空 | PASS |
| `sources.csv` | 15（无空值） | 来源清单 | PASS |

- 4 条目标全覆盖：`R23-01`（EW31／EW32 大理·海东）、`R23-02`（EW45 洱源·腊坪）、`R23-03`（EW35 大理·挖色）、`R23-04`（EW67 兰坪）。
- 必要附行 1 条：`R23-01-APP`（省博展签「海东老年赶会服」原句，库内未列，不替代 EW31／EW32）。
- `original-sentences.csv` 列名与任务书一致（15 列）：`id/branch/branch_zh/part/status_before/claim_summary/found_sentence_verbatim/source_title/url/fetch_date/source_type/evidence_grade/verdict_suggestion/missing_elements/notes`。
- `search-log.csv` 列名与任务书一致（6 列），`result` 取值只出现 `found`／`not_found`／`blocked`。
- `sources.csv` 列名与任务书一致（6 列）：`source_title/site/type/一手还是二手/license_or_access/how_verified`。
- 未新增支系、未新增格号。

## 2. 所有 URL 实际打开状态

逐条结果同时写入 `raw/http-status.txt`。

| URL | HTTP／结果 | 用途与结论 |
|---|---|---|
| https://www.cctv.cn/lm/121/14/21629.html | 200（GBK 解码） | R23-03 原页；逐字原句；只落「洱海东岸」不落挖色 |
| https://www.cctv.com/geography/mfms/20010627/266.html | 404 | 旧链失效，未取 |
| https://www.kunming.cn/news/c/2020-06-09/12968995.shtml | 200 | R23-02 腊坪原句；R23-01-APP 海东老年赶会服原句 |
| http://ccwy.kunming.cn/c/2020-06-09/3572659.shtml | 200 | 同昆明信息港；两句逐字一致 |
| http://wl.km.gov.cn/c/2020-06-09/3572659.shtml | 200 | S035 原 URL；与春城文艺同页；两句逐字一致 |
| https://minzu.yunnan.cn/system/2020/06/09/030705352.shtml | 200 | 同展报道；只有图注，无腊坪展签句、无海东展签文字 |
| https://www.baike.com/wikiid/7281613135030419517 | 200 | R23-04 兰坪词条原页；逐字原句；参考条目[61]指向兰坪在线微信 |
| https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886790038327296/content_1968886790038327296.html | 200 | S006 原文；全文「海东」「挑花帕」「宽檐」「罩网」「鼓钉」均 0 次 |
| https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html | 200 | 州政府《白族服饰》；「大理海东挖色服饰」仅图注 |
| https://view.inews.qq.com/k/20260108A025ZP00 | 200，跳转 news.qq.com | S012 原文《大理新娘服饰，看得我想“恋爱”了》；「海东」0 次、「鼓钉帽」0 次 |
| https://www.chinaqikan.com/thesis/view/3804203 | 200「安全访问确认」 | S004 原页需安全验证，未读正文；库内摘录只写鹤庆甸南／甸北 |
| https://dalibaizu.com/forum.php?mod=viewthread&action=printable&tid=1066 | 000（连接超时） | 《海东服饰韵风月》原页未打开；未取索引片段作引 |
| https://baike.baidu.com/item/白族服饰/1209871 | 403（百度安全验证） | 未取 |
| https://baike.baidu.com/item/兰坪白族普米族自治县 | 403（百度安全验证） | 未取；wapbaike 200 但无目标正文 |
| https://mp.weixin.qq.com/s/EekWf-lUCChIFjt0YOt_4Q | 200→验证码「环境异常」 | 兰坪在线原页未读正文；未取作引 |
| 微信转载页（MzA4NzgxMDEwNg 等，详见 `raw/wechat-blocked.txt`） | 200→验证码「环境异常」 | 未读正文；未取作引 |
| https://baike.so.com/doc/5988992-6201959.html | 200「无法找到此ID」 | 未取 |

## 3. 逐字原句抽检

抽检方法：把 `original-sentences.csv` 的 `found_sentence_verbatim` 逐字与对应公开页下载的 HTML（按实际编码解码、去标签）做字符串包含判断；对快懂百科则从其页面内嵌段落 JSON 拼接后比对。

| 行 | 原句来源 | 抽检方式 | 结果 |
|---|---|---|---|
| `R23-02` | 昆明信息港／春城文艺／wl.km.gov.cn | 三页 HTML 均做逐字包含判断 | 三页均 **True**（逐字一致） |
| `R23-02` | 云南网 | 查「头戴多层挑花带绒球包头」 | **False**（本页无展签句，只有图注） |
| `R23-03` | 央视网 `cctv.cn/lm/121/14/21629.html` | GBK 解码后逐字包含判断 | **True**（逐字一致） |
| `R23-04` | 快懂百科词条页 | 内嵌 JSON 段落 text 拼接后比对 | **True**（逐字一致） |
| `R23-01-APP` | 昆明信息港／春城文艺／wl.km.gov.cn | 三页 HTML 均做逐字包含判断 | 三页均 **True**（逐字一致） |
| `R23-01` | —（确认无原句） | 精确检索 6 组短语；核 S012／S006／S004 | 均 0 命中；**无逐字原句**（不填造句子） |

补充核对：
- `R23-04` 快懂百科词条参考条目 [61] 在页面 JSON 中对应的原始 URL 为 `https://mp.weixin.qq.com/s/EekWf-lUCChIFjt0YOt_4Q`，标题《兰坪•民族团结丨(民族) 白族》，站点「兰坪在线微信公众平台」，日期 `2023-09-27`；与 `raw/lanping-baike-excerpt.txt` 一致。
- `R23-01` 来源归属：S012 原页 0 次「海东／鼓钉帽」；S006 原页 0 次「海东／挑花帕／宽檐／罩网／鼓钉」；S004 库内摘录仅鹤庆甸南／甸北。三处挂源均不含目标句。
- `raw/cctv-21629-excerpt.txt`、`raw/km-12968995-excerpts.txt`、`raw/ccwy-3572659-excerpts.txt`、`raw/lanping-baike-excerpt.txt` 均保存了与 CSV 一致的逐字句。

## 4. 等级与 strict／publishable

- `original-sentences.csv` 的 `evidence_grade` 取值：`R23-01` 空（无原句，不评级）、`R23-02` B、`R23-03` B、`R23-04` C、`R23-01-APP` B；全部 ∈ {A,B,C,D,空}，PASS。
- 未出现「未知」作为等级值（无原句的行留空并在 notes 说明）。
- `strict`、`publishable` 不作为证据等级使用：三张 CSV 中 0 次出现；全目录扫描无非 0 值（仅 README／handover／本文件以「＝0」出现）。**strict＝0，publishable＝0**，PASS。

## 5. 库内文件未被改

- 暂存区文件全部在本产出目录：`git diff --cached --name-only` 仅含 `docs/atlas-collection-r23-original-sentence/`（17 个文件，含本 `verification.md`）；非本目录文件 0 个。
- 未暂存改动：`git diff --stat` 为空。
- `git status --porcelain` 只显示本目录新增（`A` 或 `??`），无任何 `M`／`D`。
- 未改 `docs/atlas-part-headwrap-v1/`、`docs/atlas-form-master-v1/master-parts.csv`、五册与底册计数（120 格 25／29／18／48）、4 格口径、`02-form/` 下任何 yaml。
- 本目录未下载／保存任何图片（`raw/` 仅 `.txt`）。

## 6. 纪律断言

- **逐字引文均来自实际打开的页面**：3 条原句与 1 条附行均有 HTTP 200 原页与逐字抽检 True；未用搜索索引片段冒充原文。
- **不编造 URL**：`original-sentences.csv` 中出现的 URL 均在 `raw/http-status.txt` 有实际打开记录。
- **地名不推村**：`R23-03` 原句只写「洱海东岸妇女」，未点名挖色，已明确不得直接当挖色村级句；`R23-04` 是兰坪县级词条通述，未下沉到村。
- **帽不等于帕**：EW31／EW32 鼓钉帽只有名称级线索、无原句，未当作帕类形制句；未把勒子／凤凰帽／八角包头当帕。
- **不拼不补**：未把附行「蓝色围巾／黑色纱帕包头」拼成 EW32 的「蓝布帕外包黑色宽檐帽」；EW32 的「帕外包帽」双层关系（V05）未成立。
- **拦截即停**：403（百度）、验证码（微信「环境异常」）、安全验证（中国期刊网）、404（央视旧链）、连接超时（dalibaizu.com）均记 URL 与状态后停手；未遇 429，未重试绕行。
- **未联系机构／未私信／未登录／未绕墙／未买书／未下付费内容**。

RESULT: ALL PASS
