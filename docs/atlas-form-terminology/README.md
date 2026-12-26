# atlas-form-terminology · 术语与部件清单

2026-12-26 · 这一层不采集、不判形制，只**把「部件叫什么」定死**，让各轮记录能互相对齐。

## 〇 一句话结论

白族女装部件收 **37 件**（含形制分档与材质支派），别名／地方称／白语名／馆藏名 **141 条**（每条带出处与原文），术语冲突 **20 条**（4 条待判、1 条明确不得合并），形制判据落成 **4 组字段（身份／faces／measure／text，共 40 个字段名）+ 20 条校验规则（RV-01…RV-20）+ 5 个派生状态**。全部记录 `strict=0`、`publishable=0`：本轮不产出任何可发布形制。

## 一 为什么先做术语

`docs/atlas-branch-dossiers/` 的 108 格已经暴露问题：同一个「围腰」在甸南是扇形、在甸北是整幅满绣；同一个「坎肩」在鹤庆是藏青布三扣、在云龙是整张羊皮；同一个「凤凰帽」在洱源是两片鱼尾形帽帮、在宾川只有一句「标志性」。**名不同不等于形不同，名相同更不等于形相同。** 若不先把称法与部件切开，下一轮的形制判断会把两件不同的东西合成一件，或把一件东西拆成两件。

本层的做法是：部件一个 id、称法一条记录、冲突一条台账，三者都带出处。凡库里没有原文的称法，一律标 `库内词表（无原文）`，不冒充文献。

## 二 文件

| 文件 | 行数 | 说明 |
|---|---|---|
| `parts.csv` | 37 | 部件清单：标准名、类别（部件／形制分档／材质支派）、父部件、部位位置、常见材质／配色／纹样、见于哪些县村、依据 id、别名数、冲突 id、证据状态、`strict`／`publishable` |
| `aliases.csv` | 141 | 别名与地方称：每条带 `source_ref`（E-L／E-P／馆藏／库内文件）、`source_locator`、`quote` 原文、`quote_status`（原文逐字／要点转写／照片观测／库内词表） |
| `conflicts.csv` | 20 | 术语冲突：同名异物、同物异名、层级混淆、层级／范围不一致；每条给项目采用名、理由、影响面、裁定状态 |
| `field-spec.md` | — | 形制判据三条的字段落地版：4 组字段（40 个字段名）、RV-01…RV-20 校验规则、5 个派生状态、两条可执行示例 |
| `build_terminology.py` | — | 唯一构建脚本：写三张表 + 离线审阅页（`build/atlas-form-terminology/review.html`） |
| `validate.py` | — | 可执行校验器：校验三张表的外键／枚举；`--record` 模式校验形制判据记录并派生 `gate1/2/3` 与 `status` |
| `fixtures/` | 2 | 两条示例判据记录，供 `validate.py --record` 复算 |
| `verification.md` | — | 1280／390 双视口验收与数据一致性记录 |

## 三 收录口径

1. **只收已采集帐里有依据的部件。** 全部来源限于仓库内既有文件：`01-evidence/literature/E-L*.yaml` 与 `excerpts/`、`01-evidence/objects/E-M*.yaml`、`01-evidence/photos/E-P*.yaml`、`02-form/components/*/*.yaml` 的 `claims[].quote`、`docs/atlas-collection-r13-festival-craft/*.csv`、`docs/atlas-furen-form-r3*/evidence.tsv`、`docs/atlas-branch-dossiers/*.csv`、`data/branches.csv`。**本轮未联网、未新增任何采集。**
2. **原文优先。** 141 条称法里 97 条是原文逐字，20 条是文献要点转写（原句待补），4 条是照片观测，20 条是库内词表。四类在后表里分列，不许混算。
3. **悬空部件只占槽位。** `三角围腰`、`散腿裤`、`抱裙`、`项圈`、`麂皮褂` 五件在库内无原文（或只有采集计划／设计稿提到），`evidence_status=待证`，材料／配色／纹样留空——不给名字补形制。
4. **县村只回引已采集帐。** `branches_evidence` 写的是证据实际指向的县／村，不是该县「应该有」的部件。云龙、兰坪等证据薄的支系，条目里只出现被原文点到的那几件。
5. **一件一号，别名不加号。** `part-01 头帕` 下面挂 21 条称法，仍然只有 37 个部件；分档（短围腰／长围腰、绣花鞋／船头鞋）才另立 id，因为它们要分别定形制。

## 四 怎么用

```bash
# 重建三张表 + 离线审阅页
python3 docs/atlas-form-terminology/build_terminology.py

# 校验表与外键（应输出 OK）
python3 docs/atlas-form-terminology/validate.py

# 校验一条形制判据记录，并派生 gate1/2/3 与 status
python3 docs/atlas-form-terminology/validate.py \
  --record docs/atlas-form-terminology/fixtures/FG-heqing-diannan-part-04-001.json
```

写新记录前先查 `parts.csv` 拿 `part_id`，再查 `aliases.csv` 确认原文用词落在哪条称法上，最后查 `conflicts.csv` 看这件在本文系是否有未裁定的冲突。三步缺一步，记录不入库。

## 五 与本轮之外的关系

- 上游：`01-evidence`（文献／实物／照片）、`02-form/glossary`（旧词表 T001–T010）、`02-form/parts-schema.yaml`（14 个槽位）。
- 下游：`02-form/components/`（部件卡）、`03-plate`（绘图）、`04-package`（图注用词）。
- 与 `02-form/parts-schema.yaml` 的关系：本表是它的**上位术语层**。旧 schema 的 14 个槽位（head/apron/vest…）继续管文件路径；本表的 37 个部件管称法与形制分档。两套 id 不互替，映射写在 `field-spec.md` §4。
- 与 `02-form/glossary/terms.csv` 的关系：旧词表 10 条（T001–T010）全部并入本表，冲突处按 `conflicts.csv` 裁定；例如 T001「盘盘帽」别名「月帽」保留，T004「围腰」正名并入 `part-18`。

## 六 本轮不做什么

- 不判断任何部件的形制、不填 `form_*`、不写画法。
- 不因为一个地方叫法特别就把它升为部件（例：`围腰绣` 是品类称，仍挂在 `part-18` 下）。
- 不把「同物异名」当「同形」：`C08`（鱼尾帽六名）与 `C09`（宾川凤凰帽）就是反例，后者形制仍空。
- 不给任何部件或记录标 `strict=1`、`publishable=1`。
