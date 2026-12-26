# 验收与口径 · atlas-dims-supply-r20

## 一、本轮做了什么（可核对的清单）

| 动作 | 对象 | 结果 | 证据（可复现的判据） |
|---|---|---|---|
| 重开单件页 | 贵州省民族博物馆 `collection_show.html?ID=3882` | HTTP 200 | 页内字段「尺寸(厘米cm)重量(克g)： 长69宽128」＋「藏品登记号: GM.1.3897」 |
| 重开单件页 | 云南省博物馆 `…/dcc4ce33-…html` | HTTP 200 | 页内「规格：头饰：44*15 上衣：通高88 宽117 摆55 褂 通高57 摆55 裤子 腰25 长98 围腰57*46」；**全页「厘米」出现 0 次** |
| 重开单件页 | 昆明市博物馆 `s_info.asp?96.html`（白族背被） | HTTP 200 | 正文只有标题与「已被阅读」计数，**无尺寸字段、无馆藏号** |
| 重开检索页 | 昆明市文博馆藏数据库查询系统 `116.52.6.67:8848/search.html` | HTTP 200 | 检索结果前端渲染，静态请求取不到单件字段样张 |
| 重开官网 | 楚雄州博物馆 `cxbw.org.cn` | HTTP 200 | 首页为 Vue 单页（`chunk-*.js` 预取），无服务端渲染正文 |
| 查年报登记 | 丽江市博物院 | — | 全国博物馆年度报告信息系统该馆页「**互联网址：无**」 |
| 重开官网 | 大理州博物馆 `www.dlzbwg.com`、`/index.php` | **403 ×2** | Cloudflare 拦截，未绕 |
| 域名核查 | `dlbwg.com` | HTTP 200 但**内容为无关站点** | 标题为乱码营销词，非馆方页面 → 记「域名易主」 |
| 重开官网 | 北京服装学院民族服饰博物馆 `biftmuseum.com` | HTTP 200 | 首页仅「参观预约办法」（`service.bift.edu.cn/reservation/...`），素材库检索入口不可达 |
| API 取字段 | V&A `api.vam.ac.uk/v2/museumobject/O87705` | 200 | `dimensions=[{dimension:"Length", value:"13.5", unit:"cm", qualifier:"", part:""}]` |
| API 取字段 | MET `collectionapi.metmuseum.org/public/collection/v1/objects/26633` | 200 | `dimensions="H. 5 1/8 in. (13 cm)"`；`isPublicDomain=true`；v1 `search` 已于 2026-10-01 退役（响应体自带说明） |
| API 探测 | SMVK `samlingar.varldskulturmuseet.se/api/search?q=yunnan` | **404** | 站点改 Next.js，检索接口未公开（承旧审计结论一致） |
| 承接不重爬 | 云南民族博、贵州省博、广西民博、中国民族博、国博、大英、Brooklyn、Rietberg、quai Branly、Pitt Rivers、Wereldmuseum、中央民族大学 | — | 沿用 `atlas-collection-r20-object-sizes/museum-audit.csv` 与 `atlas-collection-r20-ctccc/` 的已验证结论，`recheck` 列标 `no-承 …` |
| 不重算祖本 | 全部文本源 | — | `family` / `role` 原样取自 `atlas-texts-r20-multisource/provenance.csv`；`independent-count.csv` 的 2＋ 判定原样引用 |

**没有做**：申请授权、发函、留言、加微信、买书、登录、绕墙、换 UA 骗过 403/429。

## 二、字段口径

### 2.1 `institutions.csv`

| 字段 | 含义 | 取值 |
|---|---|---|
| `reach4` | 四态，一馆只归一态，四态相加 = 24 | `能读` 5 / `只给目录` 10 / `需机构授权` 1 / `打不开` 8 |
| `reach` | 原始观察（可带修饰语，如「能读；原图需授权」） | 自由文本 |
| `size_field` | 藏品页是否给尺寸字段 | `有-厘米` / `有-未标单位` / `有-英寸在前＋厘米括注` / `无` / `部分` / `未取到` |
| `unit_stated` | 页面是否明写单位 | `yes` / `no` / `both` / 空 |
| `approx_flag` | 是否有约数标注（「约」「左右」或结构化 `qualifier`） | `yes` / `no` / `有字段（…）` / 空 |
| `method_stated` | 是否说明量法（起止点、部位定义） | `yes` / `no` / `unknown` / 空 |
| `multiview` | 是否多视角 | `yes` / `no` / `有限` / 空 |
| `license` | 许可状态（只记站点可见声明；未声明就写「未声明」） | 自由文本 |
| `recheck` | 本轮是否现场复核 | `yes-2026-12-26` / `no-承 …` |
| `has_bai_cm` | 是否「有白族对象 **且** 页给厘米」 | `yes` 仅 2 家（贵州省民族博物馆、辅仁 CTCCC） |

### 2.2 `supply-matrix.csv`

`usability` 四档（按判据②的可用性，不按站点好坏）：

| 档 | 判据 | 例 |
|---|---|---|
| **A** 可直接抄厘米 | 页面明写厘米、值可直接入 `value_cm` | 贵州省民族博物馆、CTCCC、V&A、Wereldmuseum、北服（入口失效） |
| **B** 仅有英寸（厘米为换算） | 英制原值 + 厘米括注 | MET |
| **C** 数在但单位或量法缺 | 有数字，但单位未标或只有二手转载 | 云南省博物馆、中央民族大学、SMVK、北服（按入口失效另记） |
| **D** 全无 | 无字段 / 无对象 / 不可达 | 15 家 |

### 2.3 `dims-inventory.csv`

| 字段 | 含义 |
|---|---|
| `unit_kind` | `cm-verbatim` 361 · `unstated` 23 · `none` 19 · `chi` 12 · `zhang` 8 · `count` 3 · `cun` 2 · `mass` 2 · `m` 1 |
| `value_cm` | **只在 `cm-verbatim` 时填**；换算值不填 |
| `n_cm` | 该记录承载的厘米测量值个数（`object-sizes` 取 `value_cm`/`value2_cm`，CTCCC 取长/宽/高中的非零项） |
| `family` / `role` | 原样取自 `provenance.csv`（不重算） |
| `ancestor_family` | 该文本族是否「有祖本」的族 |
| `dup_of` | 同一部件 + 同一厘米值的跨路重复，指向首次记录 |
| `strict` / `publishable` | 全 0 |

**计数恒等式**（`summary.json` 自校验）：

- `inventory_rows` 431 = 各 `route` 行数之和；
- `inventory_unique` 425 = 431 − `dup_of` 非空 6 行；
- `cm_values_total` 691 = `cm_values_museum` 515 + `cm_values_text` 176；
- `inv_cm_verbatim` 361 + `inv_unstated` 23 + `inv_chi` 22 + 其余 25 = 431。

## 三、已知偏差与自我更正

| # | 事项 | 处置 |
|---|---|---|
| 1 | 首版把 `mourning-firsthand` 的 MF02「整幅 ÷3／÷2」、MF03「两幅」误标为 `cm-verbatim`（原表 `unit` 列为「份（幅宽等分）」「幅」） | 已改为 `count`，`cm_values_total` 由 693 更正为 **691**；README 与报告同步 |
| 2 | `object-sizes` 的 `n_cm` 首版误按整段 `dims_raw` 计（一段含全部部位，会重复计数） | 改为按 `value_cm`／`value2_cm` 计，馆方值由虚高的 640 更正为 **515** |
| 3 | 图录条目 `E01` 与 `exact-widths` 的 `E01` 同号 | 图录侧记录号加前缀 `ALB-`，消除歧义 |
| 4 | 云南省博「规格」行数字连写、无单位 | 记 `unstated`，不推定、不入 `value_cm`；仅在 `note` 说明「按体例应为厘米」 |
| 5 | CTCCC 的 `0.0` | 视为「未量／不适用」，不计入 `n_cm`（沿用该路 209/209 `method=unknown` 的结论） |
| 6 | V&A、Wereldmuseum「有字段无对象」 | 在 `supply-matrix` 记 A 但 `has_bai_cm=no`，**不计入可落支系**，避免把「字段能力」冒充「对象覆盖」 |

## 四、双视口验收

```
python3 verify_viewports.py
```

回执见 `qa/offline-qa.json`：

| 视口 | docScrollW / docClientW | 无横向溢出 | 无外链 | 无脚本外链 | 表数 |
|---|---|---|---|---|---|
| 1280×900 | 1280 / 1280 | true | true | true | 8 |
| 390×900 | 390 / 390 | true | true | true | 8 |

报告表行数与 CSV 行数一致：`institutions` 24 ✓、`supply-matrix` 24 ✓。

截图：`report/acceptance/report-1280.png`、`report/acceptance/report-390.png`（断网 `full_page`）。

> 注：390 视口下 `逐馆字段级清点` 表按「横向滚动、单行不折」处理（`.dense`），这是宽表在窄屏的既定做法——页面本身无横向溢出，表内可横滑。

## 五、复现路径

```sh
python3 build_tables.py          # 431 / 425 / 361 / 691 自查
python3 build_report.py
python3 verify_viewports.py      # PASS 才收尾
```

上游只读：`jinhua-lane-academic/docs/atlas-texts-r20-{dimensions,dimensions-v2,measures-field}`、
`jinhua-lane-overseas/docs/atlas-collection-r20-object-sizes`、
`atlas-overseas-r8/docs/atlas-collection-r20-ctccc`、
`atlas-form-pilot/docs/atlas-texts-r20-multisource`、
`02-form/proportions/_sources/object-dimensions-2026-12-05.yaml`、
`docs/atlas-texts-r20-costume-albums`。

## 六、评级与边界声明

- 评级只用 `evidence_grade`：A = 本轮在馆方原页/结构化 API 复核；B = 承上游已验证的馆方页但本轮未重开；C = 只见二手转载、需授权或不可达。
- `strict = 0`、`publishable = 0`，净新图像 0。
- 本文件所有「公里数级」判断（谁能落支系）都以 `place` 字段的**原文地理层级**为准，不做行政区推定：写「大理地区」就记州级，不擅自落到县。
