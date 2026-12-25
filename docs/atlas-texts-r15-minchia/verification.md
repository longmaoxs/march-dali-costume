# 核验记录 · atlas-texts-r15-minchia

本文件只记**可复核的事实**：原文回查、哈希与去重、双视口断网验收、来源逐条、止点。结论性文字在 `README.md`。

跑数环境：macOS，建表用沙箱 `python3`（仅标准库），报告与图片哈希用 `/usr/bin/python3`（Pillow 11.3.0）。

## 一、构建校验（`build_report.py`）

```
$ /usr/bin/python3 docs/atlas-texts-r15-minchia/build_report.py
{
 "passages": 11, "passages_net_new": 10,
 "hits_minchia": 7, "hits_minjia": 2, "hits_mingjia": 1,
 "plates": 5, "plates_net_new": 0,
 "bytes": 577915,
 "sha256": "deac76bc3fc6c80351f208cdd1152282757bf4e5f811d5d3e334f8839dac39b1"
}
WARNINGS:
  TX15-T04 / T05 / T06 / T07 / T10 / T11: 页码未经带页核验（电子本，无印刷页码）
OK
```

- **errors = 0**。首轮 14 项一致性错误已全部消除（详见第七节「修了什么」）。
- **warnings = 6**，全部是同一类：6 条段落取自 Project Gutenberg 或 Wikisource 现代转录的**电子本**，无印刷页码。这是如实暴露，不是缺陷；`page_verified=no` 写进表内，`page_locator` 只给章节／节次，不冒充页码。
- `strict = 0`、`publishable = 0`：11 段 + 5 图共 16 行，逐行核对全为 0（脚本断言）。
- 键集校验：`record_id` 全部能在 `literature.csv` 找到（上一轮的 11 条不匹配已改为 work 级 record_id，细分位置移到 `passage_id` / `page_locator`）；`family_id` ∈ `sources.csv` 的 `family_id`；`source_id` ∈ `sources.csv`；每个 `plate_id` 在 `review.csv` 有复核行；每个 `stop_point` 在 `review.csv` 有对应条目。
- 报告规模：577,915 bytes，单文件，5 幅 base64 内嵌图 + 11 段卡片 + 三张全表。

## 二、原文回查（逐字，不看译文）

`build_report.py` 对 11 段逐条执行：取 `text-passages.csv` 的 `quote_original` → 去空白（`\s+`→空）→ 在对应 `raw/` 原件的全文（同样去空白）里做 `in` 断言。

- **11/11 命中**，0 条失败。
- 建表侧另有一道独立自检（`gen_tables.py`）：切段时只做空白规范化（换行→单空格、CJK 内去空格、去 `\s+` 与 `（，。）》` 之间空白），并对每条断言「规范化前后**非空白字符序列完全一致**」。11/11 通过。
- 因此：**没有改过一个字母、一个重音符、一个连字符**。原件的拼写差异（`Min-kia` / `Minchia` / `Minkia` / `明家` / `民家`）原样保留在 `term_form` 与 `quote_original` 里，不做统一。`term_normalized` 是**另一列**，只用于统计。
- 抓到过两个真问题并修掉：① 锚点必须在**规范化后的全文**里查（PG 文本有硬换行，直接在原文查会漏）；② Morrison chap.XVII 那句句首是小写 `the third is a courageous native…`（承前句，非句首大写），按大写锚点查会 0 命中。

## 三、图版哈希与去重（净新 = 0 的算法依据）

基线合并：`atlas-texts-r8b/baseline.json`（13,323 项，7,525 SHA）＋ `atlas-collection-r13-yunlong-lanping/baseline.json`（18,514 项）＋ `atlas-texts-r14-plates/plates_hash_check.json`（17 幅）→ 去重后 **11,705 个 SHA-256 / 9,168 个 dHash64**。判重阈值：dHash 汉明距离 **≤ 6**。

| 图 | 尺寸 | 字节 | SHA-256（前 8/后 6） | dHash64 | 精确命中 | 最近距离 | 判定 |
| --- | --- | ---: | --- | --- | :-: | :-: | --- |
| TX15-P01（頁179 明家） | 1123×816 | 214,576 | `770a22cf…aa166` | `32e6b433c3cbaac6` | 是 | 0 | 与 r14 TX14-P07 **同一底片** |
| TX15-P02（頁120 税金取立） | — | 205,065 | `d0b6927f…546c1` | `89cbb6840646668e` | 是 | 0 | 即 r14 TX14-P06 |
| TX15-P03（頁122 菅笠姿） | — | 165,886 | `884d1bae…737fc4` | `c1d9dad696d6c10c` | 是 | 0 | 即 r14 TX14-P04 |
| TX15-P04（頁186 雲南女刺繍） | — | 128,397 | `dc3da067…fd596b9` | `1773f1a28081c0c0` | 是 | 0 | 即 r14 TX14-P08 |
| TX15-P05（頁138 猓々） | 1118×786 | 177,183 | `368ecf18…9d99b4` | `b7b71f3f3f0f9fce` | 是 | 0 | 与 r14 同批调查底片重复 |

**5/5 精确命中、dHash 距离全为 0 → `plates_net_new = 0`。** P01、P05 是本轮新下载并入库的两幅（`originals/` 内自存副本，SHA 由本地实算）；P02–P04 直接复用 r14 原件路径，SHA 已复核相符，未重复下载。

图版侧证据级：A×1（P01 明家少女）、B×1（P03 大理城外菅笠妇女，族属未注）、C×2（P02 行政场景、P04 只写「雲南」）、D×1（P05 猓々，**排除性反证**）。P02 由 `include=0`＋`decision=exclude`（一长衫男子＋行政场景，不足以判形制），P03／P04 为 `include_prior`（前轮已录，仅作同地／同级对照）。

## 四、双视口断网验收

方法：把报告复制到临时目录，`ego-browser` 起任务、`Network.emulateNetworkConditions {offline:true}`、`setCacheDisabled`，再 `Emulation.setDeviceMetricsOverride` 到 1280×900 与 390×900，逐视口 `page.goto(file://…)`，在页内 `document.images` 全量 `decode()`，并统计 `href` 与 `performance.getEntriesByType("resource")` 的外部条目。

```json
{ "task": "文献图版离线验收 offline-FddqEl",
  "checks": [
    {"onLine": false, "images": 5, "embedded": 5, "decoded": 5,
     "externalLinks": 0, "externalResources": 0, "viewport": 1280, "width": 1280},
    {"onLine": false, "images": 5, "embedded": 5, "decoded": 5,
     "externalLinks": 0, "externalResources": 0, "viewport": 390, "width": 390}
  ]}
```

判据与结果：`onLine=false`（确为断网）✔；`images=embedded=decoded=5`（5 幅全为 `data:image/jpeg` 且解码成功）✔；`externalLinks=0`、`externalResources=0`（无联网依赖）✔；`scrollWidth == viewport` 于 1280 与 390（**无横向溢出**）✔。回执 `evidence/cache/atlas-texts-r15-minchia/offline-qa.json`。

## 五、来源逐条（可达性实测）

| source_id | 站点 | 语种 | 状态 | 取到什么 |
| --- | --- | --- | --- | --- |
| SRC-GARNIER-WS | fr.wikisource.org | fr | open | 校对页 HTML 含 `<pages index=…>` 转写，可按 `pagenum` span 切到**印本页** → p.518 / p.525 页核成立 |
| SRC-BONIN-WS | fr.wikisource.org | fr | open | 同上 → p.203 页核成立 |
| SRC-CATH-WS | en.wikisource.org | en | open | 全文，无页码（1913 百科全书条目） |
| SRC-MORRISON-PG | gutenberg.org #19172 | en | open | 电子本，chap.XVII / XVIII，无印刷页码 |
| SRC-ANDERSON-PG | gutenberg.org #67758 | en | open | 电子本，无印刷页码 |
| SRC-AJG3 | commons.wikimedia.org（API + 原图） | ja | open | 頁179、頁138 说明段全文＋extmetadata＋原图；全册标题 1,422 条 |
| SRC-LAOSHE-WS | zh.wikisource.org | zh | open | 《滇行短記》第23–24 节全文，电子本无页码 |
| SRC-PERSEE-BEFEO | persee.fr | fr | **blocked** | 检索页可见命中条目 id；`docAsPDF` 403「protected by altcha」，doc 页正文前端加载 → **无逐字正文** |
| SRC-GALLICA | gallica.bnf.fr | fr | **blocked** | 含 ark 与 IIIF 全部 403 |
| SRC-IA | archive.org / ia*.us.archive.org | en | **blocked** | 直连 000 超时 |
| SRC-DIGIHUB | digi-hub.de | fr/de | **blocked** | Anubis 人机校验页拦 viewer/api；检索片段有 Min-kia 段但**落不到页** |
| SRC-NDL | dl.ndl.go.jp / ndlsearch | ja | **blocked** | 只回 JS 骨架／OpenSearch超时；日本线改走 Commons |
| SRC-TBCAS | tbcas.jp | ja | **blocked** | 直连超时 |

6 条受阻来源全部记 `blocked` 并在 `sources.csv` 写明失败形态，**未重试绕行**（`n_login`、`n_proxy`、`n_push` 均成立）。

## 六、检索路径与零命中的处理（可复查）

| 检索 | 结果 | 处理 |
| --- | --- | --- |
| fr.wikisource `insource:"Min-kia"` | **0 命中**（`insource` 对含连字符词失效） | 改引号短语检索 |
| fr.wikisource `"Min-kia"` | 全库 3 页 | 3 页全部利用：Garnier 两章 + Bonin |
| en.wikisource `"Min-chia"` | 1 页 | Catholic Encyclopedia 1913 |
| zh.wikisource `民家` | 8,734 命中，绝大多数为「民家子／民家屯／民家电」 | 逐条辨义，只取老舍两节；余者记 review TX15-R17（方法条目） |
| Gutenberg 站内检索（gutendex 不通，改 `ebooks/search`→`/ebooks/NNNN`→`pgNNNN.txt`） | Morrison #19172、Anderson #67758 命中；Bird《Yangtze Valley》#77853、Andrews《Camps and Trails》#12296 **0 命中** | 0 命中如实记为不采，不臆补 |
| Commons `list=allpages&apnamespace=6&apprefix=亜東印画輯`（按 01–08 册前缀） | 1,422 页（170/180/181/180/180/182/178/171） | 见下表 |

《亜東印画輯》全册枚举（回答「第36–53回之外有无大理／明家图版」）：

| 关键词 | 命中 | 落点 |
| --- | ---: | --- |
| 雲南 | 70 | **全部在第3冊 頁118–187** |
| 大理 | 8 | 全部在第3冊 |
| 明家 | 1 | 03 179 |
| 民家 | 2 | `05 004 民家の源流（浙江省・寗波）`、`05 092 民家の竈（江西省）`——**民居义，非族称，排除** |
| 猓 | 3 | 03 138 / 03 163 / 03 166 |
| 苗 | 6 | 均在 03 冊 |

结论：**除第3冊（第36–53回）外，01/02/04–08 冊无大理图版、无「明家」图版**。标题表 `raw/ja_ajg_all_titles.json` 逐条可查。

## 七、首轮 14 项一致性错误：修了什么

| 错项 | 原因 | 修法 |
| --- | --- | --- |
| T01–T11 `record_id` 不在 `literature.csv`（11 条） | 段落表用了「作品-页」细粒度 id，`literature.csv` 是作品级 id，两表键集不对齐 | 段落 `record_id` 统一为作品级（`GARNIER1873-T1` / `BONIN1897` / `CATH1913` / `MORRISON1895` / `ANDERSON1876` / `AJG1927` / `LAOSHE1939`），细分位置留在 `passage_id` 与 `page_locator`，不丢信息 |
| T10／T11 `bai_attested=1` 但 `evidence_kind` 为 `name_etymology_no_costume` / `name_research_question`（2 条） | 命名未带 `bai_named` 标记，`bai_attested` 的推导链断裂 | 统一改为 `bai_named_name_only`（族称成立、服饰未及），`bai_attested` 与 kind 自此一致 |
| P02／P03／P04 复核表缺条目（3 条） | 图版表 5 行，复核表只覆盖 P01、P05 | 补 `TX15-R12b`（P02，exclude，D 级）、`TX15-R12c`（P03，include_prior，B）、`TX15-R12d`（P04，include_prior，C），复核表 20 行 |

改后 `errors=0`；改动全部经 `gen_tables.py` 重跑生成，避免脚本与 CSV 脱节。

## 八、行尾与提交

- 仓库 `.gitattributes` 为 `* text=auto eol=lf`；五张表初版由 `csv` 默认 `\r\n` 写出，git 已按 LF 入库，但工作区留 CRLF。已把 `gen_tables.py` 五处 `DictWriter` 加 `lineterminator='\n'` 重生成，工作区与索引一致。
- 提交记录（每表落盘即提交）：

```
39c93e1 r15: add text-passages.csv (Min-chia/民家 text entry)
2c06f61 r15: add plates.csv (Min-chia/民家 text entry)
f60aa00 r15: add literature.csv (Min-chia/民家 text entry)
99789b1 r15: add sources.csv (Min-chia/民家 text entry)
248218b r15: add review.csv (Min-chia/民家 text entry)
```

原件、`raw/`、`originals/`、`qa.json`、`plates_hash_check.json`、`offline-qa.json`、报告 HTML 均在 `evidence/cache/atlas-texts-r15-minchia/`，被 `.gitignore` 忽略（按要求「忽略目录」）。

## 九、未达成与如实标注

1. **净新图版 0 幅**——这是结果，不是失败：本轮入口是文字，图版只作复核，5 幅全部与既有基线精确重复。文字侧 11 条中净新 10 条。
2. **法文与英文的带页扫描全部被墙**（Gallica／IA／HathiTrust／Persée 正文）。故 Garnier、Bonin 只能用 Wikisource **校对转录**（带印本页标，页核成立）；Morrison、Anderson、Catholic、老舍只能用电子本（**无页码**，`page_verified=no`）。要拿印刷页码，须等墙外渠道或纸本。
3. **BEFEO 1910／1908 两篇**只锁到 Persée 条目 id，正文未取到，故**不入表**——宁缺不臆。digi-hub 那本含 Min-kia／Mong-houa 段的专著同理。
4. **「民家／明家」不等于现代白族某一支系**：本轮只做「旧称→今族属」的一级对应，并逐条写明依据（见 README 第五节）；Lo-lo／猓々＝彝族、Pen-ti＝元代汉移民后裔，均未记作白族。
