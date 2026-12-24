# 大理白族服饰 · 海外开放馆藏采编 第九轮（深挖与未覆盖入口）

本轮范围：**只做「深挖」与「未覆盖入口」**——在第八轮已交付 92 幅（可发布候选 80）的基础上，逐层展开
Wikimedia Commons 分类树（含子分类与旧版留痕文件）、Europeana → SMVK / EFHA、Wellcome IIIF 逐页，
并对第八轮未覆盖的图册页码做区间扫描。

- 不改旧账：`docs/atlas-overseas-r8/` 与 `evidence/cache/atlas-overseas-r8/` 一律只读，本轮不修改任何一行。
- 不推送图片、不联系任何机构、不登录、不绕墙；全部取用只经公开无登录端点。
- 严格计数与可发布计数分开；现代可辨识人像单列待肖像复核，**不计入 publishable**。

## 一、本轮净新与计数口径

| 口径 | 数 | 说明 |
| --- | --- | --- |
| 试取 | 142 | 四个入口合计发起取图 |
| 取得字节 | 131 | 解码成功且落盘 |
| 判重剔除 | 7 | 字节一致 6 + 近同一图 1 |
| 目检剔除（主题无关） | 10 | 建筑外景、无服饰信息的老汉肖像等，不入净新、不入候选 |
| 解码失败 | 1 | `wellcome_L0020856`（取回 502/截断），已弃用 |
| **净新** | **124** | 只计与第八轮 92 幅及全库固定索引都不同的图 |
| 其中许可清晰可对外复用 | 112 | 见下节，**不等于项目严格准入** |
| 待肖像复核 | 5 | 现代可辨识人像，单列 |
| 仅内部比对（InC） | 6 | 白族绣鞋，权利未清，不发布 |
| 许可不适配（GFDL） | 1 | `Bai female costumes.JPG`，传染性许可，不入候选 |

净新按机构：云南民族博物馆 66、瑞典民族博物馆 SMVK 26、云南省博物馆 17、Commons 大理/云南实景 6、
EFHA「鞋履博物馆」6、Wellcome Collection 3。

净新按许可：

| 许可 | 幅 | 可否对外复用 |
| --- | --- | --- |
| PD（公有领域） | 84 | 可 |
| CC0 1.0 | 26 | 可 |
| CC BY 4.0 | 3 | 可（须署名） |
| CC BY-SA 4.0 | 1 | 可（署名 + 同协议） |
| CC BY-SA 2.0 | 3 | 可（署名 + 同协议） |
| InC 1.0（权利未清） | 6 | **不可**，仅内部比对 |
| GFDL 1.2+ | 1 | **不可**，传染性，不入候选 |

## 二、两点必须说清的口径（本轮重点）

**(1) `publishable-candidates.csv` 的 112 条是「许可清晰、可对外复用的候选」，不等于项目严格准入。**

许可干净只是第一道闸。项目严格准入还要求**可核身份**与**支系归属**——馆藏标签、采集记录、图注三者能对上
具体民族与支系（白族内部还分甸南/甸北、喜洲/周城/沙溪等差异）。因此 112 条按 `is_bai` 再分三层：

| `is_bai` | 条 | 含义与用处 |
| --- | --- | --- |
| 是 | 6 | 馆藏明确标注 Bai，可计入白族服饰主账 |
| 否 | 45 | 明确是其他民族（傣、苗、彝、阿昌、纳西……），**支系对照参照**，不属白族主账 |
| 待核 | 61 | 许可清晰但馆藏未标族属（YNM 未标注器物 33、SMVK Lessing 云南序列 26、图册页 2），须先核身份 |

`ethnic_group`、`is_bai`、`subject` 三列在 `evidence.csv` 与 `publishable-candidates.csv` 里逐条给出，
可直接按条筛。白族 6 条为：`R9-C-007`（Bai child carrier，云南省博物馆）、`R9-C-008/009/010`
（Bai fabric tie-dyed 三张，云南省博物馆）、`R9-C-012/013`（云南民族博物馆白族绣衣、麻布贝壳饰衣）。

注意净新里标「白族」的有 17 条，但只有 6 条进可发布候选：另 4 条是现代可辨识人像（待肖像复核）、
6 条是 EFHA 白族绣鞋（InC 权利未清，仅内部比对）、1 条是 GFDL 不适配件；此外还有 1 条人像
（`R9-C-029`）馆藏未标族属、同样只进肖像复核。**「白族」≠「可发布」**，两本账不能混。

**(2) 阿昌等其他民族的织锦，本轮只作支系对照参照，不计入白族服饰主账。**

YNM/YPM 的阿昌筒裙织锦、傣锦、德昂织锦、景颇织锦、壮锦等，价值在于**织造结构、经纬密度、
纹样单元与配色**的横向对照——用来判断某件白族织物上的纹样是本土演化还是跨民族借用。
但它们不是白族服饰证据，引用时必须注明民族与馆藏，不得并入白族形制结论，也不得据此推断白族形制。

## 三、交付物

| 文件 | 内容 |
| --- | --- |
| `README.md` | 本轮范围、口径、计数、入口结论（本文件） |
| `handover.md` | 交接说明：目录、脚本、可复现步骤、已知坑 |
| `verification.md` | 断网双视口验收记录与逐项核对 |
| `build_report.py` | 生成单文件嵌图报告（`evidence/cache/atlas-overseas-r9/report/atlas-r9-offline.html`） |
| `evidence.csv` | 131 行逐图记录：馆藏号、原图注、年代、摄影者、来源 URL、落地页、许可与许可 URL、可否发布、民族、是否白族、肖像提示、去重结论、SHA-256、字节、尺寸、本地文件 |
| `image-delta.csv` | 四入口 + 合计：试取/下载/判重/净新/可发布/待肖像/仅内部 |
| `dedup.csv` | 142 行逐图去重裁决（new / suspect-near / dup-sha / dup-near / 目检剔除 / 解码失败）与最近旧图、dHash 距离 |
| `review.csv` | 28 条复核队列（R9-Q-001…028）：肖像复核、相似度提示、InC、GFDL、文件异常 |
| `sources.csv` | 14 条入口实测：端点、方法、状态、HTTP、取回量、限制 |
| `publishable-candidates.csv` | 112 条可发布候选（含 `is_bai` 分层） |

单一离线报告：`evidence/cache/atlas-overseas-r9/report/atlas-r9-offline.html`，单文件、图片全部 data URI 内嵌、
正文无任何 http(s) 外链、无外部字体/脚本/样式。原件与中间产物在 `evidence/cache/atlas-overseas-r9/`，
该目录被 `.gitignore` 的 `evidence/cache/` 覆盖，天然不提交、不推送。

## 四、入口可达性结论（可复现，勿重试死路）

可用：

- **Wikimedia Commons MediaWiki API**（`commons.wikimedia.org/w/api.php`）：分类树 BFS 命中 62 个分类、
  2211 条文件元数据。代价：高频 429，需 2–3 秒间隔；分类搜索偶发 `cirrussearch-too-busy`。
- **Europeana Search API**（`api.europeana.eu/record/v2/search.json`，api2demo 公共 key）：19 组关键词、
  去重 500+ 条；记录详情 `/record/v2{id}.json` 可用。注意 `rows` + `profile=rich` 组合偶发 400。
- **Wellcome Collection Catalogue API** 与 **Wellcome IIIF**（`iiif.wellcomecollection.org/image/{ID}/…`）：
  info.json 区间扫 101 页、命中 96 页。
- **SMVK 图像**（`collections.smvk.se/carlotta-em/web/image/zoom/…`）：图幅约 490–590px，字段须以 Europeana 记录为准
  （`web/object/{id}` 页面是 JS 渲染，curl 取回 0 字节）。
- **EFHA「Shoes or no shoes」**（`repos.europeanafashion.eu/sons/images/ethno/{n}.jpg`）。

确认不可用（本轮已实测，不必再试）：Smithsonian Open Access（403，需 api_key）、Flickr Commons（TLS 超时）、
Internet Archive / OpenLibrary / Wayback（超时）、Gallica（全域 403）、Library of Congress（403）、
British Museum、Harvard IIIF、Art Institute、dp.la、HathiTrust、BDH、Cleveland OA、Met（403 或超时）。

**Commons 原图 429 的降级**：`upload.wikimedia.org` 直取原图被 429，官方提示改用缩略。实测可用尺寸只有
**1920px 与 1280px**（320/640/800/1024/2560 均 400）。故下载策略为 1920 缩略 → 1280 缩略 → 原图，
每条约 2.2 秒间隔。结果 100 条候选中 11 条取到原图字节，其余 89 条为 `thumb-1920`（`commons_downloads_r9.json`
的 `variant` 字段逐条记录）。此为按官方提示降级，未用镜像、未绕墙。

**Wellcome 逐页**：Miao-Man 图册正页 L0031300–L0031318 已被第八轮全覆盖；`L0031311/1313/1315/1317/1319`
**稳定 404（未数字化）**。曾出现一次全部 200 的瞬时假象，复核确认是误报，仍按 404 记录。
新见未覆盖入口：`L0020855/856`（17 世纪 Miaozi Album）、`L0020900/902`（Chinese Miao-tzu album 人物页，CC BY 4.0）、
`L0032632`（Lolo tribesmen）。其中 `L0032632` 与旧库 `AC11-8a8b0ea1f8a20f81-08de63.jpg` 字节完全一致 → 判重剔除；
`L0020856` 取回 502，未计入。

## 五、红线复核

- 未修改 `docs/atlas-overseas-r8/`、`evidence/cache/atlas-overseas-r8/` 任何文件。
- 未推送、未上传任何图片到外部服务；报告只落本地忽略目录。
- 未向任何机构发信、未填写任何申请表单。
- 全程无登录态、无 cookie 携带，未使用镜像站、代理或任何绕墙手段。
- 本目录只含文本与脚本，无二进制图片，可直接提交。
