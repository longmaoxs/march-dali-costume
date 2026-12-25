# handover — R15 年龄轴与礼仪轴补采

## 一句话交接

本轮把「年龄轴／礼仪轴」从几乎空白推到 **46 幅净新（A 11 / B 5 / C 30）**，全部为内部研究级（strict＝0、publishable＝0）；**形制仍不可定**，下一轮应先补「寿衣寿被」「老年男性传统服」「回门／婚礼盛装」三类明确缺图，再谈形制。

## 已落盘的位置

- 台账：`docs/atlas-collection-r15-age-ceremony/`（8 个 CSV ＋ README／handover／verification／build_report.py）
- 原图与中间产物：`evidence/cache/atlas-collection-r15-age-ceremony/`（`candidates/`、`pages/`、`lists/`、`qa/`、`report/`，均 git 忽略）
- 基线：`baseline.json`（13,463 SHA）／`baseline-dhash.json`（9,217 dHash），由 `extend_baseline.py` 在 R13 只读基线上增量生成

## 状态

| 项 | 状态 |
|---|---|
| 采集 | 完成，497 候选落盘、逐图判定（含 3 例近似／同篇重复的人工并置复核） |
| 去重 | 完成，67 EXACT／77 DHASH0／11 NEAR；抽样目检确认 DHASH0 非误判 |
| 登记 | 完成，46 幅逐图按 47 字段登记，缺项留空并写依据 |
| 形制 | **未做**（本轮只采集；且按项目约定形制未定不开画） |
| 绘图 | **未做**（无任务书；形制未定） |
| 推送／发布 | 未做，也无接口 |
| 双视口验收 | 1280／390 完成，见 `verification.md` |

## 下一轮建议（按优先级）

1. **寿衣寿被**：萂村八十岁寿服（红帽／长衫／红鞋）只有文字，需找实物或穿戴照；寿被（盖被）在白族丧俗中与寿衣配套，公开图几乎为零——建议改为「馆藏＋村史馆」定向检索，而非通稿检索。
2. **老年男性传统服饰**：本轮唯一候选（凤羽 78 岁施爷爷）着格纹衬衫便装，且与旧库同图；下一轮应按「白族男褂／对襟／包头」而非「老人」检索。
3. **回门与婚礼盛装**：本轮 7 幅婚礼图全部为 641×361 视频截图，分辨率不足以定形制；建议换「摄影博客／图集」渠道（这类图分辨率高、图注全）。
4. **开笔礼／成人礼**：大理文庙仪典着汉服式礼服，不属白族服饰；若要做「礼仪着装」轴，需先确认口径——是「礼仪场合的白族服饰」还是「礼仪场合的着装」。
5. **17 岁以下少年（13–17）**：只有萂村凉帽 1 幅跨段重叠，实质为空；建议专攻「白族少女成年礼／穿裙礼／头巾层数」的文字＋图证。

## 复现与依赖

- Python：`Pillow`、`requests`（本轮用工作区 venv `.venv-atlas`）。
- 顺序：`extend_baseline.py` → `scan_meta.py` → `dedup.py` → `contact.py` → `build_docs.py` → `build_report.py` → `qa_cdp.py`。
- `fetch.py`／`prepare_mapping.py`／`download.py` 只在重采时需要；`families.json` 记录了每个家族的真实取图 URL 与页面。

## 已知脆弱点

- 头条四篇的原图是**搜索代理**（1080px 级），非原页直链；若代理失效，这 5 张（光邑 2、周城 1、海印 1、挖色 1）需按 `dedup.csv` 的 `media_url` 重取。
- 萂村童帽的「帽型↔照片」是**图位就近**判定（原文按帽型标岁数、逐图无图注），已在 `evidence.csv` 的 `identity_basis` 与 `review.csv` 的 `review_note` 注明；若后期拿到水文或馆藏对照，应逐条复核后升级 grade。
