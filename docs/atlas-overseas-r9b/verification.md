# 核验记录（r9b）

日期：2026-12-25。全部核验只用公开、免登录端点；不推送、不联系机构、不登录、不绕墙；本轮**不下载任何新图片**。

## 一、端点清单

| 用途 | 端点 | 结果 |
|---|---|---|
| Commons 原始题注（32 条） | `https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo&iiprop=extmetadata` | 200，32/32 取到 `ImageDescription` |
| SMVK 物件原始著录（31 件） | `https://kulturarvsdata.se/SMVK-EM/objekt/<id>`（`Accept: application/json`，内容协商回 JSON-LD） | 200，31/31 |
| SMVK 批次（delobjekt 型） | `https://kulturarvsdata.se/SMVK-EM/delobjekt/<id>`（4 件 1986.16 为子记录，`/objekt/` 路径 303→空） | 200，4/4 |
| SMVK 采集批次档 | `https://kulturarvsdata.se/SMVK-EM/samling/1008325`、`/1025927` | 200，取到采集说明（含「marknadsdagarna i Dali, Yunnan」） |
| Wellcome 著录 | `https://api.wellcomecollection.org/catalogue/v2/works/{tkw2acnm,g7a9yq65,dyxv9qvy}` | 200，取到 `title`／`description` |
| Wellcome 册页结构 | `https://iiif.wellcomecollection.org/presentation/v2/dyxv9qvy` | 200，147 张 canvas，著录 `[Wellcome Chinese Collection 100]` |

## 二、被拦截、未绕行的端点（如实记录）

| 端点 | 现象 | 处理 |
|---|---|---|
| `kulturnav.org/<uuid>`（Da-ming-an 地点档） | Cloudflare 403 | 放弃定位，`Da-ming-an` 保持未判 |
| `ksamsok.se/api/sru`（瑞典文博聚合检索） | 400／refused | 未重试 |
| `nominatim.openstreetmap.org`（地名地理编码） | 拒绝 | 未重试 |
| `zh.wikipedia.org/w/api.php` | 拒绝 | 不用 |
| `html.duckduckgo.com` | 连接失败 | 不用；`general_search` 也无结果返回，故本轮不依赖搜索引擎结论 |
| `collections.smvk.se` 网页本体（JS 渲染） | 仅取 JSON-LD 即可满足，未强爬网页 | — |

因此：**没有任何一条判定建立在搜索引擎摘要或二手转述之上**，全部来自机构自身著录原文。

## 三、逐机构核验

### 1. 云南民族博物馆（32 条）

- Commons 元数据的 `ImageDescription` 就是作者 Daderot 在展柜前写下的题注，绝大多数是「`<民族> <器物>. … exhibited in the Yunnan Nationalities Museum`」句式——第九轮把它丢了，只留文件名（`Fabric - … - DSC04141.JPG`），所以 32 条全被标成「族属未标」。
- **复核**：把 32 条的元数据全部重新拉一遍，与第九轮缓存逐字比对——`32/32 一致，0 处差异`。首轮 14 条被 Wikimedia 限流（返回非 JSON），按 4 s／8 s／12 s 退避重试成功 13 条，最后 1 条（DSC04133）延迟 20 s 后单独取到，同样一致。
- 题注中含族名的 23 条，族名落在 `Bai / Dai / Blang / Tibetan / Shui / De'ang / Wa / Yi / Zhuang / Hani / Hui` 等词上，按表映射为中文标准族名；含 `Bai` 的 2 条（DSC04141、DSC04145）判白族。
- 9 条无族名（8 顶帽子 + 1 件「未识别女装」）：`Hat exhibit …` / `Unidentified woman hemp clothes …`，作者的题注本身就没写族属。

### 2. 瑞典民族博物馆（26 条，SMVK）

第九轮只取了 Europeana 的 `title`／`desc`，而族称在后来的著录层里：

- `itemKeyWord`：如 `Miao`、`Lolo [brukare]`、`tai-kaw [brukare]`；
- `Beskrivning`（旧档摘录）：如「`Hsio Lo-lo`」「`Tai-kaw`」「`H.3829-3842 utgör en dräkt för en annamitisk bondkvinna`」；
- `Context.placeName`：`Yunnan`／`Damian`／`Indokina/Annam`；`countryName`：`Kina`／`Vietnam`。

**复核方法**：31 件物件 JSON-LD 全部落盘（`evidence/cache/atlas-overseas-r9b/jsonld/`），用 `extract_smvk_fields.py` 摊平为 `smvk_jsonld_flat.json`，判定脚本只读结构化字段，不做自由文本猜测。

- 彝族 6 件：H.3843、H.3846、H.3844、H.3845（银手镯／项圈，`Lolo`／`Hsio Lo-lo`）、H.3721、H.3722（女童帽，`Hsi-o Lo-lo`）。
- 傣族 1 件：H.3761（耳饰，`Tai-kaw`）。
- 京族（越南安南）1 件：H.3840（耳饰，`annamitisk … enligt förteckningen över F. Lessings samling`；`countryName=Vietnam`、`placeName=Indokina/Annam`）。
- 苗族 10 件：1986.16.0001、0002.A、0002.B、0004、0007、0008、0009、0010.A、0010.B、0011，`itemKeyWord=Miao`。
- 未标 7 件：H.3731、H.3738（只有 `Damian`）、H.3806（只有 `Indokina`）、H.3847（原档自述「utan närmare uppgifter om ursprunget」）、H.3733／H.3752／H.3758（只有 `Yunnan`）。
- 记载冲突 1 件：1935.50.1006 画册，MLK 记「Lolo-bok」，英文著录记「various Miao tribes」。

### 3. Wellcome Collection（3 条）

- W-123（L0020900）、W-124（L0020902）：著录 `Chinese Miao-tzu album … representations of 28 non-Chinese tribes` → 苗族（图册级）。
- W-122（L0020855）：著录只有 `[Wellcome Chinese Collection 100]`（147 叶合订卷），但**图内题记**可读：「洪州苗在黎平境内…故有洪州葛布之名」——记的是苗族一支「洪州苗」，地在贵州黎平。故按题记判苗族，并注明与大理无关。
- 说明：这一条依据的是「图内题记文字」，不是器物外观；转写由人工目视完成，未做族属外观推断。

## 四、关键词审计（大理是否出现在任何一条记录里）

对 `evidence/cache/atlas-overseas-r9b/jsonld/` 下全部 33 份 JSON-LD（31 件物件 + 2 份批次档）做正则检索：

```
大理|Dali|Ta-li|Tali|喜洲|Hsi-chou|Xizhou|下关|Hsia-kuan|洱海|Erh-hai|
邓川|Teng-chuan|剑川|Chien-chuan|Min-chia|民家
```

- 命中文件：仅 `jsonld/samling_1025927.json`（Lantz 批次档），命中词 `Dali`。
- **物件级 31 份：0 命中**。即：Lessing 序列（H.3714-3847）里没有任何一条写着大理、喜洲、下关、洱海、邓川、剑川或民家。
- `Min-chia`（白族旧称）在全部 33 份中 0 命中——这也是「本轮没有一条能按地名／旧称归到白族」的直接证据。
- 因此 `confidence=地理推断` 为 **0 条**；`Da-ming-an` 在定位前不得进入地理推断。

## 五、图像只作辅助：可读性检查

- 对云南民族博物馆帽子展柜（DSC04131）做三次尝试：①原图直接 `mediakit-cli image image-ocr` → 空结果；②裁出展签区域（约 180×60 px）放大 3 倍再 OCR → 空结果；③放大 10 倍目视 → 只见蓝色标签条与编号，族名不可判读。
- 结论：展签在 1920 px 原图上字符高度约 8–10 px，低于可判读下限；不据此转写族名，8 顶帽子保留未标。
- 本轮所有判定均未使用「纹样／器形像白族」这类推断，故 `仅外观猜测` 为 0 条。

## 六、数据一致性自检

| 检查 | 结果 |
|---|---|
| `ethnic-review.csv` 行数 | 61（无表头重复、无空 record_id） |
| 计数自洽 | 白族 2 + 非白族 42 + 未标 17 = 61；原文直指 45 + 无依据 16 = 61 |
| 分机构 | SMVK 26（19/7）、云南民族博物馆 32（23/9）、Wellcome 3（3/0） |
| `publishable-candidates.csv` 行数／表头／行序 | 112 行，表头与第九轮逐列一致，`record_id` 顺序完全一致 |
| 回写范围 | 实际变动 45 行：44 行同时改 `is_bai` 与 `ethnic_group`，1 行（R9-S-095）只改 `ethnic_group` 描述；其余 67 行零变动 |
| 未标条目的原有标注 | 保留第九轮原值（`族属未标（Lessing 云南序列）` 等），不因本轮复核而被抹平 |
| `is_bai` 分布 | 是 8 / 否 87 / 待核 17 = 112 |
| 白族 8 条 | 第九轮原有 6 条（C-007/008/009/010/012/013）+ 本轮新增 2 条（C-037/041） |
| 附表 | `ethnic-review-supplement.csv` 7 条（SMVK 5、Wellcome W-125、大理 2007 实景合影 C-029），不回写候选表 |

## 七、双视口与断网验收

离线报告：`evidence/cache/atlas-overseas-r9b/report/atlas-r9b-offline.html`（单文件，无外链资源）。

用 CDP 在 `file://` 下强制断网（`Network.emulateNetworkConditions offline:true` + `Network.setBlockedURLs http/https/ws`）后测量：

| 视口 | innerWidth | scrollWidth | 越界元素 | 外链资源 | 外链（引文锚点） | 图片 |
|---|---|---|---|---|---|---|
| 1280×900 | 1280 | 1280 | 0 | 0 | 68 | 0 |
| 390×844 | 390 | 390 | 0 | 0 | 68 | 0 |

- 两视口 `scrollWidth == innerWidth`，`overflowEls = 0`：无横向滚动、无裁切。
- `extRes = 0`、`imgs = 0`：断网可读，报告不依赖任何远端资源；68 个外链只是「依据 URL」锚点，不参与渲染。
- 整页截图（1280 宽 10825 px 高、390 宽 36362 px 高）落盘于 `report/display/`，两宽度均已目视检查：卡片在 390 下为单列，KPI 两列，表格自适应不溢出。

## 八、本次明确没做的事

- 未推送任何内容到小红书／飞书／任何渠道；
- 未向 SMVK、Wellcome、云南民族博物馆发信或提交申请；
- 未登录任何账号，未使用代理或缓存绕过 403；
- 未下载任何新图片（本轮只用已存在的原件与元数据）；
- 未改动 `docs/atlas-overseas-r9/` 内任何文件。
