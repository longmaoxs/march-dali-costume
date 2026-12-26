# R20 判据②供给侧盘点 · atlas-dims-supply-r20

上一路（`atlas-texts-r20-costume-albums`）在图录里得到一个硬结论：**21 条白族条目、11 条带尺寸、其中 10 条是转引，一条也推不动判据②的 2＋**。

本轮不再问「我们有没有找」，只问一个供给侧的问题：**公开渠道到底有多少「厘米著录」可读、可抄、可落到支系。** 不采新图，不推送，不联系机构，不登录，不绕墙，不买书。

- 日期：2026-12-26（UTC+8）
- 口径：只计净新；**`strict = 0`、`publishable = 0`**；只用 `evidence_grade`（A/B/C/D）
- 与上游对齐：祖本判定**不重算**，一律照抄 `atlas-texts-r20-multisource/provenance.csv` 的 `text_family` / `role`

## 一、结论（先看这五句）

| # | 结论 | 数 |
|---|---|---|
| 1 | 逐馆清点 **24 家**（国内 15 · 海外 9） | 24 |
| 2 | 四态：**能读 5 / 只给目录 10 / 需机构授权 1 / 打不开 8** | 5·10·1·8 |
| 3 | 藏品页真有**厘米字段**的 **5 家**；其中**有白族对象且给厘米的只有 2 家**（贵州省民族博物馆、辅仁 CTCCC） | 5 / 2 |
| 4 | 全库厘米著录：**431 条记录、691 个厘米数值**（馆方 515 · 文本 178）；甸南一族 48 条里 **41 条是同一祖本的转写（85.4%）** | 431 / 691 / 41 |
| 5 | ②的理论上限：**按支系算是 0**——27 个 L3 支系里 5 个有可抄厘米（全是文本、全单腿），**馆方厘米一个支系也落不到**；22 个支系零厘米 | 5 / 0 / 22 |

第 5 句是本轮的核心。**供给侧的天花板不在「能不能抄到厘米」，而在「厘米能不能落到村」。** 两家真正给白族厘米的馆，地理层级最高只到大理州：CTCCC 209 件里 157 件只到「云南省」、52 件到「大理州」，**0 件到县、0 件到村**。

## 二、五个交付物彼此的关系

```
institutions.csv   逐馆清点（字段级：厘米/英寸、approx、量法、多视角、许可、四态）
      │
      ├─→ supply-matrix.csv   机构 × 判据②可用度（A 可直接抄 / B 仅英寸 / C 数在但单位或量法缺 / D 全无）
      │
dims-inventory.csv 全库厘米著录逐条（含 family/role/祖先标记，标出同一祖本转引）
      │
      └─→ theoretical-ceiling.md   按机构、按支系算上限
              │
              └─→ cost-options.md   花钱/跑现场清单（交给用户取舍）
```

## 三、文件

| 文件 | 内容 | 行数 |
|---|---|---|
| `institutions.csv` | 24 馆逐馆：`reach4`（能读/只给目录/需机构授权/打不开）、`size_field`、`unit_stated`、`approx_flag`、`method_stated`、`multiview`、`license`、白族条目数、带尺寸件数、`recheck`、`evidence_grade` | 24 |
| `supply-matrix.csv` | 机构 × 判据②可用度（A/B/C/D 四档）+ 一句为什么 | 24 |
| `dims-inventory.csv` | 全库厘米著录逐条：`route` 来源路、`holder` 发布者、`unit_kind`、`value_cm`、`n_cm`、`approx`、`method_stated`、`reg_no`、`family`、`role`、`ancestor_family`、`dup_of` | 431 |
| `theoretical-ceiling.md` | 按机构算能供几个支系、几个支系零厘米 | — |
| `cost-options.md` | 五类花钱/跑现场路线，逐条成本与换取物 | — |
| `summary.json` | 上述计数，供报告与下游引用 | — |
| `report/index.html` | 自包含一页式报告（无外链、无脚本外链） | — |
| `report/acceptance/report-1280.png` · `report/acceptance/report-390.png` | 1280 / 390 双视口整页截图 | — |
| `build_tables.py` / `build_report.py` / `verify_viewports.py` | 可复现构建与验收 | — |
| `verification.md` | 字段口径、四态定义、祖本对齐方法、验收回执 | — |
| `handover.md` | 交接与未完事项 | — |

## 四、一条纪律（写进流程，不只是写进本文件）

> **英寸换算进厘米，必须同时保留原值与原文单位，不得只写换算结果。**

出处就在本次盘点的 MET 记录里：`H. 5 1/8 in. (13 cm)`——英制给的是 **5 1/8 英寸**（= 13.0175 cm），页面写 `13 cm` 是四舍五入后的换算值。若照抄「13 cm」，库里就多一个**看起来精确、实则由换算得来**的数；一旦有人拿它去和「厘米原值」的另一条做互证，就会把一次换算当成第二次测量。

因此本轮 `dims-inventory.csv` 设两列并存：

- `unit_kind`：`cm-verbatim`（原文即厘米）／`inch`（原文英寸）／`unstated`（有数无单位）／`chi`·`cun`·`zhang`（尺制，需换算）／`m`·`count`·`mass`／`none`
- `value_cm` 只在 `cm-verbatim` 时填；**换算值不进 `value_cm`**，只写在 `note` 里并注明原值与原单位

判据②只认 `cm-verbatim`。英寸、尺制、无单位三类一律不作为「可量比例参照」的厘米源——它们的换算值可以作图参考，不能入账。

## 五、口径与边界

1. **四态定义**（`reach4`，一馆只归一态，四态相加 = 24）：
   - **能读**：单件/条目页可开，且页面含尺寸字段，数字可直接抄；
   - **只给目录**：有检索页或目录，但单件页没有尺寸位，或正文由前端渲染、静态请求取不到；
   - **需机构授权**：数据存在但原图/藏品档案要申请，公开页只给简目；
   - **打不开**：403／429／维护／超时／域名易主／机构年报登记无网址。
2. **`recheck` 区分本轮现场复核与承旧审计**：`yes-2026-12-26` 为本轮重开页面核对；`no-承 …` 为沿用该路已验证结论（不重算、不重爬）。
3. **不绕墙**：Cloudflare 403、Vercel 429、人机校验一律如实记「打不开」，不换 UA、不找镜像、不用第三方聚合页冒充馆方页面。
4. **`dims-inventory.csv` 的 `dup_of`** 只在「同一部件 + 同一厘米值」跨路重复时填写，指向首次出现的 `rec_id`；`inventory_unique`（425）即扣除这些重复行后的数目。
5. **`ancestor_family`** 标记该记录所属文本族是否为「有祖本的族」（由 `provenance.csv` 的 `role` 含「祖本」判定）；甸南族（`FAM-DN`）的 41 条转写行由此可一眼筛出。
6. **净新图像 0**：本轮不采图，`net_new_images = 0`。

## 六、复现

```sh
python3 build_tables.py            # 重写 institutions / supply-matrix / dims-inventory / summary.json
python3 build_report.py            # 重写 report/index.html
python3 verify_viewports.py        # 1280 / 390 断网验收 + 截图 + 回执 JSON
```

`build_tables.py` 只读上游 CSV/YAML（`--src-root` 可改），不改任何上游文件。

## 七、本轮明确没做的事

- 没有为任何一馆申请授权、发函、留言、加微信；
- 没有用聚合站（ef43、鸿蒙艺术云库等）冒充馆方页面，它们只能记 C 级；
- 没有把英寸/尺制换算值混进 `value_cm`；
- 没有为凑「上限」而把「有字段无对象」的馆（V&A、Wereldmuseum）算成覆盖。
