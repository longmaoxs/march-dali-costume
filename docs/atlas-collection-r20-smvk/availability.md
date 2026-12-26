# 馆藏号可得性结论 · R20 / 2026-12-26

一句话：**"馆藏号在公开渠道不可得"这个结论是错的。** 瑞典世界文化博物馆群（SMVK）三个馆的公开藏品库都直接给完整馆藏号，并逐图给出许可；荷兰世界博物馆（含莱顿民族学博物馆）同样给号。真正不给号的是维也纳世界博物馆——它只给内部 Objekt-ID。剩下七个馆这一轮根本没打开。

本文件是 objects.csv 之外的第二份结论件：哪家给号、哪家只给内部编号、哪家要登录或密钥、哪家 403。

---

## 1. 方法与边界

| 项 | 做法 |
|---|---|
| 主库 | SMVK 三馆（民族志 EM／世界文化 VKM／地中海 MM）公开藏品库 |
| 接口 | 站点自身前端所用的 JSON：`GET /api/objects?search=…&page=&pageSize=200&language=sv`、`GET /api/object/<masidn>?language=sv` |
| 词表 | `Bai` `Pai` `Min-chia` `Minchia` `Minjia` `民家` `Tali` `Dali` `Yunnan` `Baifolket`（后两个为补充写法，前八个为任务指定） |
| 翻页 | 每个词在该馆的全部命中页都翻完（单馆单词最多 6971 条也翻完），不做抽样 |
| 收录判据 | 记录自身题注／地名含词表词或 Yunnan，**且**物件属于衣物、织物、首饰、帽、鞋、背被；手稿、铜镜、马勒、刀具、渔具、照片、人名词条一律不进 |
| 族属 | 只抄馆方 `Etnisk grupp / ursprung` 字段，空缺就写"未注"，不推断 |
| 许可 | 只抄馆方记录页所示；无 CC/PD 明示的一律 `unknown` |
| 边界 | 不推送、不联系机构、不登录、不绕 WAF；403/429 一律如实记录后停手 |

SMVK 的公开记录页本身可读（`/object/<id>`），但记录字段由前端异步取；因此本轮的字段全部来自上表两个接口，而不是页面截图。

## 2. 逐馆结论（四类）

### A. 给馆藏号，且能机器读到（可用）

| 馆 | 端点 | 给号 | 给许可 | 本轮收录 |
|---|---|---|---|---|
| SMVK-EM 民族志博物馆（斯德哥尔摩） | `samlingar.etnografiskamuseet.se/api/…` | ✅ `Inventarienummer`（如 `1935.50.3721`） | ✅ 逐图 `licenseName`/`licenseUri`，本轮所见为 CC BY 4.0 | 23 件 |
| SMVK-VKM 世界文化博物馆（哥德堡） | `samlingar.varldskulturmuseet.se/api/…` | ✅ `2012.02.0001` 等 | ✅ CC BY 4.0 | 2 件 |
| SMVK-MM 地中海博物馆（斯德哥尔摩） | `samlingar.medelhavsmuseet.se/api/…` | ✅ 同构接口 | ✅ | 0 件（Yunnan 命中 0） |
| NMWC／世界博物馆（含莱顿） | `collectie.wereldmuseum.nl/en/…`（HTML 内 `<dt>Object number</dt>`） | ✅ `WM-77404`、`TM-60045163`、`RV-5923-2` | ⚠️ 部分记录才有 `Rights` | 2 件 |

### B. 可开，但不给馆藏号

| 馆 | 现象 |
|---|---|
| Weltmuseum Wien 维也纳世界博物馆 | 列表与检索可用（`/en/objects/search?type=686&q=Bai` 命中 129），记录页 `<title>` 就是「Objekt 761241」，全页检索 `Inventar`/`Material`/`Maße` 均为 0 次命中——字段由 htmx 客户端渲染，公开 HTML 里没有馆藏号。要取号只能人工看展签或问馆方。 |
| Pitt Rivers Museum（牛津） | 站点 200，`/collections-online` 只有站内全文检索表单；`database.prm.ox.ac.uk`、`collections.prm.ox.ac.uk` 均 NXDOMAIN。等于没有公开对象库。 |
| Te Papa（新西兰国家博物馆） | 页面 200，但搜索结果纯 JS 渲染，静态 HTML 里 0 条记录；`api.tepapa.govt.nz` 需密钥。 |

### C. 要登录／要密钥

- Te Papa：仅 API 需密钥（未申请，不属"登录"，但同样拿不到）。
- 本轮**没有遇到**"必须登录才能看记录"的馆；SMVK 与 NMWC 均无需登录。

### D. 打不开（含状态码与时间，详见 blocked.csv）

| 馆 | 状态码 | 时间（UTC） | 说明 |
|---|---|---|---|
| Horniman Museum | 500 | 2026-12-26T02:11:42Z | `/collections/` 被 CMS 重定向到 project 页并 500 |
| Rautenstrauch-Joest-Museum | 0（NXDOMAIN） | 2026-12-26T02:11:42Z | `rjm-digital.de` 不存在；`rjm.koeln` 无响应 |
| Smithsonian NMNH | 403 | 2026-12-26T02:11:45Z | WAF 拦截，未绕 |
| Peabody Museum（哈佛） | 403 | 2026-12-26T02:11:47Z | 同上 |
| Brooklyn Museum | 429 | 2026-12-26T02:12:06Z | 限流，未重试绕过 |
| Auckland Museum | 403 | 2026-12-26T02:12:07Z | 同上 |
| Te Papa | 200（无数据） | 2026-12-26T02:12:54Z | JS 渲染 |
| Pitt Rivers | 200（无库） | 2026-12-26T02:11:45Z | 见 B |

## 3. SMVK 词表命中（全量翻页后的条数）

| 词 | EM | VKM | MM |
|---|---:|---:|---:|
| Bai | 842 | 924 | 145 |
| Pai | 3204 | 1535 | 6971 |
| Min-chia | 0 | 0 | 0 |
| Minchia | 0 | 0 | 0 |
| Minjia | 0 | 0 | 0 |
| 民家 | 0 | 0 | 0 |
| Tali | 1167 | 948 | 2817 |
| Dali | 126 | 91 | 2679 |
| Yunnan | 232 | 40 | 0 |
| Baifolket | 0 | 2 | 0 |

两点必须说清：

1. **`Min-chia`／`Minchia`／`Minjia`／`民家` 全库命中 0。** SMVK 的族属字段用的是 `Bai`，历史上"民家"这个他称在其记录里不出现。所以这四个词不是"没走对"，是真的没有。
2. **`Pai`／`Tali`／`Dali` 的高命中是噪声。** `Pai` 会命中瑞典语里大量无关词，`Tali` 会命中 `Talisman`，`Dali` 混入人名地名。这三个词的命中全部落到了详情层，再按族属/地名过滤；过滤后不增加任何一件白族服饰——最终 25 件里没有一件是只靠这三个词找到的。

## 4. 反查：上一路 26 件

判定口径：**馆藏号**指机构自己的登记号；Europeana/Commons 的聚合 ID 不算。

| 前路号 | 前路机构 | 前路馆藏号 | 本轮结果 |
|---|---|---|---|
| OB01 | 民族志博物馆（斯德哥尔摩） | 2012.02.0001 | **有号，但机构与许可都错**：实物在 **VKM 哥德堡**；许可是 **CC BY 4.0**，非 CC0。题注原文逐字核对无误 |
| OB02 | 同上 | 2012.02.0002 | 同上 |
| OB03 | 同上 | 1986.16.0001 | **有号，族属错**：馆方 `Etnisk grupp = Miao`，不是 Bai；许可 CC BY 4.0 |
| OB04 | 同上 | 1986.16.0003 | 同上（Miao） |
| OB05 | 同上 | 1986.16.0004 | 同上（Miao） |
| OB06 | 同上 | 1986.16.0008 | 同上（Miao） |
| OB07–OB12 | Shoes or no shoes（比利时） | `europeana_fashion_144` 等 | **missing**：这是 Europeana 聚合 ID，非馆藏号；该馆无公开在线目录 |
| OB13 | East-West Center（夏威夷） | 未标注 | **missing**：Commons 影像，无号；且与前路 OB14 疑为同一件背婴带 |
| OB14–OB17 | 云南省博物馆 | 未标注 | **missing**：本轮未取得；该馆无公开对象库接口 |
| OB18–OB20 | 云南民族博物馆 | 未标注 | **missing**：同上 |
| OB21 | 私人藏品 | 未标注 | **missing** |
| OB22–OB23 | 云南民族博物馆 | 未标注 | **missing** |
| OB24 | 国立民族学博物馆（大阪） | "2001 年采集" | **missing**：那是采集年，不是馆号；Minpaku 本轮未查 |
| OB25 | 普洱市博物馆 | 未标注 | **missing** |
| OB26 | 大理白族自治州博物馆 | 未标注 | **missing**：馆方页面未列编号 |

合计：**6 件有号（全部 SMVK，全部需更正机构或许可），20 件 missing**。这 6 件本轮不重复计数（objects.csv 里 `net_new=no`、`prior_object_id` 指回 OB 号）。

## 5. 三条必须回写的更正

1. **机构归属**：`2012.02.0001/.0002` 在 VKM（哥德堡），不在斯德哥尔摩民族志博物馆。前路把三个馆统称"Statens museer för världskultur / 民族志博物馆"，把 VKM 的号记到了 EM 名下。
2. **许可**：前路写 CC0 1.0。SMVK 记录页逐图给的是 **CC BY 4.0（Erkännande）**，署名权保留，商用需署名。这一条直接影响能不能上图鉴。
3. **族属**：`1986.16.0001/.0003/.0004/.0008` 是 **苗族（Miao）**，不是白族。前路把它们当白族服饰收进图鉴底账，等于给形制判断喂了错样本。

## 6. 本轮没做的事（不要误读为"已核查"）

- 没有查 Minpaku（大阪）、云南省博物馆、云南民族博物馆、大理州博物馆、普洱市博物馆的公开目录——前路这几项一律 missing，不是"核实后确认无号"。
- 没有对 SMVK 做族属反查（如按 `Miao`、`Naxi`、`Yi` 全库扫一遍）。本轮只回答"白族有没有号"，不回答"云南其他族属有多少"。
- 没有做图像比对，没有判断形制；objects.csv 的 `object_type` 是器类标注，不是形制结论。
