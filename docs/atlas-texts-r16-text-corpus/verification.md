# atlas-texts-r16-text-corpus · 核验记录

本文件记录「怎么核的、核到什么程度、哪里核不到」。可复跑：`gen_tables.py` → `build_report.py`，后者的输出即本节数字的来源（`evidence/cache/atlas-texts-r16-text-corpus/report/qa.json`）。

## 一、总体校验结论

```text
== atlas-texts-r16-text-corpus 校验：OK
   passages=29 net_new=21 dup/reuse=8 grades={'B': 9, 'D': 5, 'C': 9, 'A': 6}
   branches=21 matrix=29
```

| 校验项 | 方法 | 结果 |
| --- | --- | --- |
| 列数与表头 | 六表按固定 `fieldnames` 写出，回读比对列数 | 24／9／10／11／13／12，通过 |
| 主键唯一 | `passages.passage_id`、`components (component_id,passage_id,excerpt)`、`matrix.cell_id`、`literature.lit_id`、`sources.source_id`、`review.review_id` | 无重复，通过 |
| 主外键 | `passages.source_id` 必须命中 `sources.csv`；`review` 引用的 `source_id`／`passage_id` 必须存在 | 通过（本轮修掉 1 处 `SRC-DLNZ-NEWS` 笔误） |
| `net_new` 合计 | `net_new=1` 的行数＝21；`net_new=0` 的 8 行必须能在 r15／r8 找到同一原文 | 通过 |
| 硬约束 | `strict`、`publishable` 两列全表扫描 | 全为 `0`，通过 |
| 原文回查 | 见第二节 | 23 pass／6 snippet-only／0 FAIL |
| 报告生成 | `build_report.py` 单文件输出，无外部依赖 | 通过 |

## 二、逐字回查（本支最重要的一项）

**方法**：把 `quote_verbatim` 与 `evidence/cache/.../raw/` 里的抓取件正文做比对——先去 HTML 标签、抽取正文，再把引文与正文都只做「空白归一化」（不删字、不改字、不动标点），然后判断引文是否为正文的**连续子串**。引文内含 `……` 删节号的，按 `……` 切段，逐段都必须是子串才算 pass。

这一条是本支的底线：它保证「没有一处是为了通顺而改过拼写的」。异体字与网页原生空格（例如政府网页里「60 道褶」「宽 5 公分」中间的空格、`（禮）`「繪」等）一律照原件保留，未做任何「纠正」。

| 结果 | 数量 | 段落 |
| --- | ---: | --- |
| pass（抓到全文并回查成功） | 23 | TX16-01～06、09、12～21、23～26、28、29 |
| snippet-only（只有检索片段，无可复现全文） | 6 | 见下表 |
| FAIL | 0 | — |

| 段落 | 回查不到的原因 | 处理 |
| --- | --- | --- |
| TX16-07（万历《云南通志》太和条） | `docin` 页面正文由 JS 注入，curl 只取到 2,373 字外壳 | 标 snippet-only，grade D，`review.csv` 记「原刊未核」 |
| TX16-08（康熙《大理府志》「男妇悉蒙青布帕」） | 同上 | 同上 |
| TX16-10（许烺光《祖荫下》喜洲 30 岁门槛） | 学术 PDF 下载超时（`sachina.edu.cn`） | 标 snippet-only，中译引文照录，注明「未核原著」 |
| TX16-11（1934 年全省视察报告） | `jds.cssn.cn` 返回 403 | 标 snippet-only，只作旁证，不单独立格主张 |
| TX16-22（《皇清職貢圖》卷七说文） | 摘句取自本库 r8 已核记录，本轮未重下扫描件 | 标 snippet-only 但注明「r8 已核」；`net_new=0` |
| TX16-27（洱源四地期刊 PDF） | `shturl.cc` 域名解析失败（curl 6） | 标 snippet-only，grade D |

另：本轮曾把 TX16-16 误指向 Garnier 章，造成「原文回查失败」；实际 Bonin 1897 全文在 r15 缓存里，已复制进本支 `raw/`（`fr_bonin1897_bsg.html`）后回查通过。TX16-17／18／19 同理由 r15 的 `en_cath_china.txt`、`en_morrison1895_pg19172.txt`、`en_anderson1876_pg67758.txt` 回查通过。这三处的教训一样：**回查件要指向真的含该句的文件，否则 FAIL 是映射错误，不是引文错误。**

## 三、净新与去重

`net_new=0` 共 8 条，逐条对得上前轮：

| 本支段落 | 与谁重复 | 判定 |
| --- | --- | --- |
| TX16-12（Garnier 1873 p.518，Min-kia 银珠帽／不缠足） | r15 `text-passages.csv` T06 同页同段 | 净新 0 |
| TX16-16（Bonin 1897） | r15 T09 | 净新 0 |
| TX16-17（Catholic Encyclopedia 1913） | r15 T10 | 净新 0 |
| TX16-18（Morrison 1895） | r15 T11 | 净新 0 |
| TX16-19（Anderson 1876） | r15 T12 | 净新 0 |
| TX16-20（亜東印画輯 頁179「明家の娘」） | r14／r15 T13 | 净新 0 |
| TX16-21（亜東印画輯 頁138「猓々の風俗」） | r15 排除性反证 | 净新 0（且不入证） |
| TX16-22（《皇清職貢圖》卷七白人／白人婦说文） | r8 `plates.csv` | 净新 0 |

r14 的结论「《白族社会历史调查》《喜洲志》《剑川／洱源／云龙县志》民族志章节无公开无登录全文」本轮复验一遍，仍成立，不重记。

## 四、文件哈希（SHA-256，生成时为 2026-12-25 14:20 UTC+8）

| 文件 | SHA-256 |
| --- | --- |
| `passages.csv` | `0fd2afec69763fe854d69a26d339f0891ee5869de9533edd2fa0b02c9e7d3412` |
| `components-text.csv` | `bdb846402102bf36ab63e95efbe6410b08e6d970e2a776dbfc9e6a35f8a97f72` |
| `age-marriage-matrix.csv` | `4aa4362d517fe3634b2787d393b62d6f0a6e374f492d708d9a92e2fdc05d735e` |
| `literature.csv` | `9fd97e9910628dcad3e8acb87be380c64967f0e893767778c1d1fd11cb558663` |
| `sources.csv` | `8d418078e244131acdcc9241d204f2fa0680db54b596f2e386c3de37c71747e0` |
| `review.csv` | `e6767b266f4dcc712d30dc4afcfdc56de6c33867ca0e021ded6ee022bab17ea3` |

（README／verification 落盘后哈希不再变；表若有改动，以 `qa.json` 的 `sha256` 为准。）

## 五、双视口验收（1280 / 390 CSS px）

报告为单文件、无脚本、无外链资源，用 Chrome DevTools 协议强制设定 CSS 视口后整页切片截图（不是「窗口宽度」截图——Chrome 的窗口最小宽度 500px 会骗过肉眼）。

| 视口 | 探测值（`innerWidth` / `scrollWidth` / 文档高） | 横向溢出元素 | 切片 | 结论 |
| --- | --- | ---: | --- | --- |
| 1280×900 | `1280 / 1280 / 21101` | 0 | 12 张（`viewport-1280-s00…s11.png`） | 通过：无横向滚动，卡片与 chips 正常回流 |
| 390×844 | `390 / 390 / 31741` | 0 | 17 张（`viewport-390-s00…s16.png`） | 通过：大标题降级到 19px、KPI 两列、卡片单列、引文块自动换行 |

溢出探测是逐元素 `getBoundingClientRect().right > innerWidth` 全表扫描，两视口 `bad=[]`。肉眼另核了首屏、段落卡、矩阵卡、部件卡与末尾哈希段，未见截断、重叠或跳动。

**设计取舍**：正文不用宽表格，改用「段落卡片」。11 列宽的《段落表》在 390 下即便能横向滚动也不可读，而卡片在两个视口都自然回流；矩阵与部件同样卡片化。数据仍在 CSV 里，报告只做阅读视图。

## 六、离线验收

| 检查 | 结果 |
| --- | --- |
| `<script>` 数量 | 0 |
| `<img src>` / `<link href="http…">` | 0 |
| `@font-face` | 0 |
| CSS 内 `url(...)` 外链 | 0 |
| 断网打开 | 页面与样式完整（字体走系统 `-apple-system / PingFang SC` 回退栈） |

## 七、来源可达性（逐条）

| 来源 | 状态 | 说明 |
| --- | --- | --- |
| 识典古籍（《云南通志稿》卷三十、《续云南通志稿》卷一百六十） | 可达 | 免登录、正文直出 |
| cnkgraph（《古今图书集成·职方典》卷一四九九／一四六八） | 可达 | 类书全文 |
| 名古屋大学东洋史学研究室（《云南志略》校点） | 可达 | 校点页 |
| fr.wikisource（Garnier t.1 整章渲染页） | 可达 | 198,151 bytes；按 `pagenum` 切出印刷页 489–522 |
| Wikisource／PG（Bonin、Catholic 1913、Morrison、Anderson） | 可达 | 纯文本／校对页 |
| Wikimedia Commons（亜東印画輯 頁179／頁138 图说元数据） | 可达 | JSON 含 `ImageDescription` |
| 大理市政府、大理州政府、宾川融媒、腾讯新闻 | 可达 | 政府/媒体网页 |
| `shturl.cc`（洱源期刊 PDF） | **不可达** | DNS 解析失败（curl 6）；仅检索片段 |
| `docin`（万历《云南通志》转引页） | **半可达** | 正文 JS 注入，curl 只取外壳 |
| `jds.cssn.cn` | **不可达** | HTTP 403 |
| `sachina.edu.cn`（许烺光 PDF） | **不可达** | 下载超时 |

处理原则：不可达一律**如实记为不可达并降档**，不换域名重试、不模拟登录、不绕访问控制、不凭记忆补文。

## 八、未做与止点

1. 康熙《鹤庆府志》卷十一葉二的原刻本叶码未核（只用类书转录＋《滇略》同文互证），`literature.csv` 记「转引层」。
2. 《白族社会历史调查》《大理白族服饰调查》《喜洲志》与剑川／洱源／云龙县志民族志章节，本轮未取得全文（`sources.csv` 记 `failed`／`review.csv` 记止点）。
3. 民国期刊（《民俗》《西南边疆》等）零收获，只有两处二次转引。
4. `build_report.py` 的原文回查只覆盖「本地有抓取件」的段落；6 条 snippet-only 无法回查，这是记录在案的已知极限，不是遗漏。
5. 未执行任何推送、未联系任何机构或个人、未登录任何平台、未绕过任何访问控制；六表逐项提交（`git log` 可见），未 `push`。
