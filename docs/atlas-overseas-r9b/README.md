# 第九轮补（r9b）：61 条「族属未标」候选的族属判定

本轮不捞新图、不下载新素材。任务是把第九轮 `atlas-overseas-r9` 里 `is_bai=待核` 的 61 条候选，回到原始 landing page / 机构目录读原文题注，逐条判定族属与支系，并把结论回写到 `publishable-candidates.csv` 的 `is_bai` 与 `ethnic_group`。

## 结论速览

| 项目 | 条数 |
|---|---|
| 本轮判定 | 61 |
| **判为白族** | **2** |
| 判为其他民族（非白族） | 42 |
| 仍无法判定（保留未标） | 17 |
| 地理推断（题注含大理/喜洲/下关/洱海/邓川/剑川） | **0** |
| 仅外观猜测（本轮不使用该口径） | 0 |

`publishable-candidates.csv`（112 条）回写后：`是` 6 → **8**，`否` 45 → **87**，`待核` 61 → **17**。

## 两条白族

| record_id | 器物 | 原题注（英文原文） | 依据 URL |
|---|---|---|---|
| R9-C-037 | 白族绣背被 | `Bai embroidered baby-carrying quilt. Fabric exhibited in the Yunnan Nationalities Museum…` | https://commons.wikimedia.org/wiki/File:Fabric_-_Yunnan_Nationalities_Museum_-_DSC04141.JPG |
| R9-C-041 | 白族扎染布 | `Bai tie-dyed cloth. …` | https://commons.wikimedia.org/wiki/File:Fabric_-_Yunnan_Nationalities_Museum_-_DSC04145.JPG |

两条都是云南民族博物馆（昆明）展厅实物，Daderot 2011-08-13 摄；Commons 的 `ImageDescription` 直接写「Bai」，属于第九轮标题化处理时被丢掉的字段——第九轮只取文件名（`Fabric - …- DSC04141.JPG`），没取题注。

## 三个必须先讲清的判断口径

1. **「在大理买到」不等于白族。** 1986.16（Lantz, Jerry）这一批 12 件的采集记录原文是「Jerry Lantz förvärvade föremålen under marknadsdagarna i **Dali, Yunnan**」（在大理集市期间购得），但同批物件的馆藏关键词全部是 `Miao`（苗族）。**这是本轮唯一出现「大理」二字的地方，而它恰恰不是白族器物**——地名锚点不能顶替族属。
2. **Lo-lo 是彝族旧称，不是白族。** Lessing 序列里 6 件写着 `Hsi-o Lo-lo`／`Lo-lo`（银手镯 3 件、银项圈 1 件、女童帽 2 件），按旧民族学惯例归彝族。白族在同期西文记录里的旧称是 `Min-chia`（民家），本轮 33 份机构 JSON-LD 中「Min-chia」**零命中**。
3. **馆藏关键词 ≠ 采集时原始题注。** Lessing 序列的族称来自 MLK（博物馆旧档摘录的采集清单，采集人自己记的）；1986.16 的 `Miao` 是博物馆后来加的 `folkgrupp`／`Brukad` 字段。两者都记「原文直指」，但在 `basis_type` 里分开标注，便于以后按可信度分级引用。

## Lessing 1933 云南序列：有没有大理段实拍？

**没有。** 26 条瑞典记录逐条查证后：

- 全部是**器物与画册**（耳饰、手镯、项链、刀、女童帽、包袋、荷包、腰带、外衣、画册），**没有任何照片**——「实拍」在本序列里根本不存在；
- 在 31 份物件 JSON-LD 中检索 `大理／Ta-li／Tali／喜洲／Hsi-chou／Xizhou／下关／Hsia-kuan／洱海／Erh-hai／邓川／Teng-chuan／剑川／Chien-chuan／Min-chia／民家`，物件级**零命中**；
- 唯一具体地名是 `Da-ming-an（Damiang）`，出自 H.3729-3736 组的旧档描述「Kvinnodräkt från Da-ming-an (Damiang)」（Da-ming-an 的女装），涉及 2 条（H.3731 耳饰、H.3738 颌饰）。该地名**本轮未能定位**：kulturnav.org 地点档返回 Cloudflare 403，按规矩不绕行，故两条只能保留未标；
- Lessing 序列的实际地理粒度止于「Yunnan」与「Indokina／Annam」。族属能定的 7 条，靠的是采集清单里的族称（Lo-lo／tai-kaw／annamite），不是地名。
- 先纠正一个口径：这 26 条并不全是 Lessing 序列。按 `collection_id` 拆开是 **Lessing（H.3714-3847，1935.50 序列）15 条 + 1986.16（Lantz, Jerry）10 条 + 1935.50.1006 画册 1 条**。真正属于 Lessing 1933 年云南—印支采集的只有那 15 条：6 条彝族（Lo-lo）、1 条傣族（tai-kaw）、1 条京族（Annamite），另 7 条无族称（其中 2 条只给采集地 Da-ming-an）。

## 判定分布

| 机构 | 原文直指 | 无依据 | 合计 |
|---|---|---|---|
| 瑞典民族博物馆 Etnografiska museet（SMVK） | 19 | 7 | 26 |
| 云南民族博物馆（昆明） | 23 | 9 | 32 |
| Wellcome Collection（伦敦） | 3 | 0 | 3 |
| 合计 | 45 | 16 | 61 |

按民族（42 条非白族）：苗族 13、彝族 9、傣族（含 tai-kaw 支系）4、德昂族 4、壮族 3、藏族 2、佤族 2、布朗族 1、水族 1、哈尼族 1、回族 1、京族（越南安南）1。

苗族 13 条来源：1986.16（Lantz）10 条 + 1935.50.1006 画册**不计**（记载冲突，见下）+ Wellcome 苗图册 3 条。
彝族 9 条 = Lessing 6 + 云南民族博物馆 3。

## 17 条仍无法判定（保留未标）

| 组 | 条数 | 原因 |
|---|---|---|
| 云南民族博物馆「帽子」展柜 8 条（DSC04114/04131/04132/04133/04134/04139/04159/04189） | 8 | 题注只写「Hat exhibit」；展签在 1920px 原图上字符高约 8–10px，OCR 返回空、目视不可判读 |
| 云南民族博物馆「未识别女装」1 条（DSC04312） | 1 | 作者自己就标为 `Unidentified woman hemp clothes` |
| Lessing 序列 7 条（H.3731、H.3738、H.3806、H.3847、H.3733、H.3752、H.3758） | 7 | 无族称；H.3731/H.3738 只有未定位地名 Da-ming-an，H.3806 只给使用地 Indokina，H.3847 原档自述「utan närmare uppgifter om ursprunget」（来源无更详细记录），余 3 件只记 Yunnan |
| 1935.50.1006 画册 | 1 | 两名著录互斥：MLK 记「Lolo-bok」，英文著录记「various Miao tribes」，不取其一 |

`R9-S-095` 的 `confidence` 记「原文直指」但 `verdict` 为「未标（苗族/彝族记载冲突）」——有原文，只是原文自相矛盾，所以不进主账。

## 文件

| 文件 | 内容 |
|---|---|
| `ethnic-review.csv` | 61 条判定表：record_id、原题注、拍摄地/采集地、序列号、判定、confidence、依据类型、依据原文、依据 URL、回写值、备注 |
| `ethnic-review-supplement.csv` | 同序列但未进候选的 7 条（SMVK 5 件 + Wellcome 1 + 大理 2007 实景合影 1），供后续并账 |
| `publishable-candidates.csv` | 第九轮 112 条的更新版（仅改 61 条的 `is_bai`、`ethnic_group`，其余字段与行序不动） |
| `review-summary.json` | 计数与口径（机器可读） |
| `verification.md` | 逐源核验记录：端点、查询、失败原因、双视口验收 |

离线单文件报告（无外链资源，断网可读）：`evidence/cache/atlas-overseas-r9b/report/atlas-r9b-offline.html`（在 `evidence/cache/` 忽略目录内，不入库）。

## 与第九轮的关系

- 第九轮目录 `docs/atlas-overseas-r9/` **未做任何改动**，本轮所有产物在 `docs/atlas-overseas-r9b/`。
- 第九轮的两条缺环在本轮补上：①YNM 32 条只取了文件名、丢了 `ImageDescription`，族称其实全在题注里；②SMVK 26 条只取了 Europeana 的 `title_orig/desc`，丢了 kulturarvsdata 的 `Beskrivning`、`itemKeyWord` 与 `Context.placeName`——`Miao`／`Lo-lo`／`tai-kaw`／`annamite` 全在后者。
- 口径差异如实记：第九轮 handover 写「待核 61 = YNM 未标器物 33 + SMVK 26 + 图册页 2」，候选表内实际是 YNM 32 + SMVK 26 + Wellcome 3（W-122/123/124）。总数同为 61，分项在图册与 YNM 之间各差 1 条，本轮以候选表实际为准；evidence 表内另有 7 条同批待核（SMVK 5、Wellcome W-125、大理 2007 实景合影 C-029），已单列附表。
- 第九轮 handover 记「1986.16 序列只写 China，不得据此宣称云南」，与本次读到的 JSON-LD 有出入：物件级 `Context.placeName` 已是 `Yunnan`，且采集记录明写大理集市。已按「采集地≠族属」处理，不据此宣称白族，也不据此宣称云南白族分布。

## 下一步建议（不改本轮结论）

1. Da-ming-an 定位是唯一的扩展点：若能查到 Lessing 行程记录（昆明—大理—丽江—腾冲一线的具体停靠点）中该地名的中文原名，H.3729-3736 那一组女装（含 H.3731、H.3733、H.3738）才可能进「地理推断」；地名未定位前不得推定。
2. 云南民族博物馆 8 顶帽子需要馆方藏品的书面著录（编号对照）才能判族属，图内展签分辨率不够。
3. 白族样本仍偏少：本轮只在云南民族博物馆补到 2 条织物，大理本地（喜洲、周城、剑川）的一手影像仍是缺口。
