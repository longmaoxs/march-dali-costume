# 历史渊源数据层与校验架构

- 报告日期：2026-12-04
- 工作树：`wt-origin-framework`
- 范围：只读复核 `02-form/schema`、`02-form/stories/README.md`、`system/tools/validate.py`、`system/tests/smoke.sh`、`branches/components/outfits`、`sources` 与 `01-evidence`；本报告只新增当前 Markdown 文件。
- 结论：渊源数据应作为 `02-form` 的独立子层落地，而不是继续塞进 component 的形制 `claims`，也不进入 `drawing_contract`。渊源层负责“史料、归因、地方传统与假设”；形制仍只认照片、实物、同图比例和现有 component/outfit 契约。

## 1. 现状与必须保留的边界

### 1.1 当前实现

| 位置 | 现状 | 对渊源层的影响 |
|---|---|---|
| `02-form/schema/` | 已有 branch/component/outfit/source/subject/base/style 等 JSON Schema，没有 `story.schema.json`，也没有 origin/actor/transmission schema | 新层要做成独立 schema，不能复用 `component.schema.json.claims` 的 `field/value/src/conf` 形状 |
| `02-form/stories/README.md` | 已明确“标明是民间叙事而非史实，不许当证据用”，但目录中还没有 YAML 实例 | 保留这条硬边界，并把“不是证据”落实为 ID、schema 与 validator 规则 |
| `02-form/components/*` | `claims` 每条是形制字段 + `src` + `conf: recorded/inferred/unrecorded` | `recorded` 只适合“记录到了某个形制观测”，不能表达“史实/归因/地方传统/假设”四种渊源认识论 |
| `02-form/outfits/*` | `layers`、`items`、`sources`、`open_questions` 是套装组合与来源引用 | 渊源不得改变层序、件数、版型、颜色或长度 |
| `02-form/branches/*` | `id`、`parent`、`place`、`status`、`confidence` 是支系身份与边界 | origin claim 的 `branch` 应引用这里，不另造支系名称 |
| `02-form/sources/S*.yaml` | `source.evidence[]` 指证据卡；`S018`/`S032` 实际出现 `kind: archive-batch`/`composite`，与 `source.schema.json` 的 enum 已有漂移 | 新层不直接挂 `S*`，只挂 `evidence_ids`；在启用严格 JSON Schema 前先修 source schema 漂移 |
| `01-evidence/literature/E-L*.yaml`、`01-evidence/photos/E-P*.yaml` | `E-L`/`E-P` 有 `source` 回挂；`validate.py` 当前只装载 literature 与 photos | 若要记录故事讲述者，必须把 `01-evidence/oral/E-O*.yaml` 纳入 evidence index；否则“讲述者”只能留在文本里，无法校验 |
| `system/tools/validate.py` | 手工检查来源链、必填字段和交叉引用；没有扫描 stories/origin | 新层要在现有 `errs/warns` 模式上加检查，不能只写 JSON Schema 而不跑校验 |
| `02-form/drawing/contracts/*`、`02-form/outfits/*/drawing-contract.yaml` | 明确列出证据范围、view/4-view、proportion、禁止推演项 | 渊源和故事不得写进 `evidence_scope`、`slot_contract`、`view_contract`、`forbidden_inference` 之外的画法字段，也不得成为 `drawable: true` 的依据 |

### 1.2 不可打破的规则

1. **渊源不是形制。** “蓝巾被解释为蓝天”只能证明存在一种归因或地方说法，不能证明蓝巾的宽高、褶数、佩戴方式或年代。
2. **故事不是证据。** `story-*` 可以引用 `E-O*`/`E-L*`，但 `story-*` 本身不得出现在 `evidence_ids`、`photo_refs`、component `claims[].src`、outfit `sources`、`proportion_tasks.evidence` 或 `drawing_contract.evidence_scope`。
3. **渊源不改变画法。** `supports_form` 默认 `false`。即使某条渊源最后被标为 `true`，它最多作为已建立形制说法的旁注；出图仍需照片、实物、同图比例、四视图和现有 gate。
4. **来源等级不等于历史确定性。** `source.grade: A/B/C` 是资料等级；origin claim 的 `confidence: high/medium/low` 是对“这条说法在什么意义上成立”的信心，二者不可互相代填。
5. **每条主张拆到一个机制。** 一个 claim 只表达一个可审查的断言；如果同时包含迁徙、师徒、旅游化和文献转述，应拆成多条 claim，或用一条 transmission 记录承载路径、用多条 claim 分别表达其结论。

## 2. 推荐目录与文件名

采用“平铺 + 稳定 ID”的结构。平铺比按支系再开子目录更好：支系仍由文件字段校验，避免 `check_dirs.py` 为每个支系新增一层 README，也让跨支系说法（例如州域扎染史）有明确落点。

```text
02-form/
  origin/
    README.md                         # 说明来源、认识论、谁写、谁不能改
    _index.yaml                       # 自动生成的 evidence/source -> origin 反向索引
    claims/
      README.md
      oc-heqing-dianbei-lantian-baiyun-reading.yaml
      oc-heqing-diannan-yang-wenhuan-cloud-collar-2016.yaml
      oc-dali-zhoucheng-bride-mirror-apotropaic.yaml
    actors/
      README.md
      oa-dong-tangxiu.yaml
      oa-heqing-dianbei-community.yaml
      oa-yang-wenhuan.yaml
      oa-dali-zhoucheng-wedding-community.yaml
    transmissions/
      README.md
      ot-heqing-diannan-yang-wenhuan-cloud-collar-reconstruction.yaml
  stories/
    README.md                         # 已有；补写 ID、变体与禁止当证据规则
    story-dali-zhoucheng-bride-mirror-apotropaic.yaml
  schema/
    origin-claim.schema.json
    actor.schema.json
    transmission.schema.json
    story.schema.json

04-package/
  narrative/
    README.md
    watercolor/
      README.md
      07-heqing-dianbei.yaml          # 卡片/书稿叙事引用，不含画法
      08-heqing-diannan.yaml
```

文件名规则：

- claim：`oc-<primary-branch>-<stable-slug>.yaml`；ID 与文件名一致。
- actor：`oa-<stable-slug>.yaml`；人物、社群、机构、出版物均可注册。
- transmission：`ot-<primary-branch>-<stable-slug>.yaml`；一条传播路径一条文件。
- story：`story-<primary-branch>-<stable-slug>.yaml`；故事变体不单独开文件，放在 `variants[]`。
- story variant：`stv-<story-slug>-<variant-label>`；变体 ID 全局唯一。
- 所有 ID 永不复用，改名只改 `title`/`names`，不改 ID；被取代时写 `superseded_by`。

## 3. 受控术语与认识论

### 3.1 `claim_type`

| 值 | 定义 | 可以证明什么 | 不能证明什么 |
|---|---|---|---|
| `documented` | 一手或权威记录直接记下了事件、制度、作品或实践及其时间地点 | “某文献记录了该事件/实践” | 不自动证明来源以外的因果起源；不证明未记录的形制细节 |
| `attributed` | 某个具名人物、社群、机构、作者或出版物把某种来源、意义或做法归给某对象 | “该主体作出过该归因” | 不证明归因本身是历史事实 |
| `local_tradition` | 地方社会以“相传、传说、老辈说、习俗认为”等方式讲述的记忆或解释 | “该地方传统被这样讲述和记录” | 不证明事件真实发生，不证明年代，不替代文献或实物 |
| `hypothesis` | 研究者/编辑基于现有线索提出的推断或待验证连接 | “这是一个有依据的假设” | 不当作 documented，也不得成为形制依据 |

卡片和书稿显示时建议使用固定标签：`documented` → “史实记录”，`attributed` → “来源归因”，`local_tradition` → “地方传统”，`hypothesis` → “研究假设”。标签由数据生成，不由编辑自由改词。

### 3.2 `transmission_mechanism`

建议 enum：

```text
kinship_household       亲属/家庭传承
apprenticeship          师徒/作坊传承
community_custom        村落礼俗与集体实践
ritual_performance      仪式/表演
market_trade            集市/商贸流通
migration_resettlement  迁徙/定居
heritage_reconstruction 非遗整理、复原与研究
publication_media       文献、媒体与出版转述
museum_exhibition       博物馆收藏、展签与展览
tourism_staging         旅游展演与舞台化
unknown                 来源未说明
```

一条 claim 只能填一个主机制。无法判断时填 `unknown`，不要用沉默或空字符串；同时把 unknown 写进 `limits`。

### 3.3 `period`

所有 claim、actor active period 和 transmission 都使用同一个 period object。它必须区分“来源什么时候写的”和“说法声称发生在什么时候”。

```yaml
period:
  label: 2016
  start_year: 2016
  end_year: 2016
  precision: year      # year | range | decade | century | undated
  dating: reported     # documented | reported | traditional | estimated | unknown
  note: 来源记录复原发生在 2016 年，不等于云肩最早起源年代
```

规则：

- `label`、`precision`、`dating` 必填；`start_year`/`end_year` 可空。
- 两端都有时 `start_year <= end_year`。
- `dating: traditional` 必须配合 `local_tradition` 或 `hypothesis`，不能静默升级成 documented。
- 文献出版年只放在 evidence/source 的日期字段，不拿去填 claim period；如确需表达“来源所述时段”，写 `dating: reported` 并在 `note` 说明。

### 3.4 `confidence`

建议值：`high | medium | low`。必须有 `confidence_basis`，说明为什么是这一档。建议判据：

- `high`：多个独立且上下文完整的一手记录直接支持该说法；没有未解释的冲突。
- `medium`：单一权威记录，或多条但不完全独立的记录；说法与范围清楚。
- `low`：只有转述、无讲述人、年代不明、证据可能同源，或存在未解决冲突。

`status: verified` 只表示“记录忠实、引用链接完整、认识论标签正确”，不表示地方传说已变成史实。`local_tradition` 可以 `status: verified`，但 `claim_type` 仍必须是 `local_tradition`。

## 4. Origin Claim 字段

### 4.1 必填字段

```yaml
schema_version: 1
id: oc-<branch>-<slug>
branch: <branch-id>
title: <短标题>
statement: <一条可审查的主张>
claim_type: documented | attributed | local_tradition | hypothesis
period: <period-object>
actor_refs: [oa-...]
actor_status: named | collective | unresolved
transmission_ids: [ot-...]
transmission_mechanism: <enum>
story_refs: [story-...]
evidence_ids: [E-L... / E-P... / E-O...]
confidence: high | medium | low
confidence_basis: <为什么是这个 confidence>
supports_form: false
form_links: []
limits: [<这条说法不能证明什么>]
open_questions: [<待核问题>]
status: draft | reviewed | verified | superseded
```

字段边界：

- `actor_refs`：主张中实际被记录的人物/社群/机构；不是来源编辑者时不要混用。
- `actor_status`：`unresolved` 允许 `actor_refs: []`，但必须写明无法识别；`named`/`collective` 时至少一个 actor ref。
- `transmission_ids`：可空，表示尚未建立独立路径；`transmission_mechanism` 仍必须填 `unknown` 或确定机制。
- `story_refs`：只关联叙事文本，不进入 `evidence_ids`。
- `evidence_ids`：只能放 evidence ID；不得放 `S*`、`story-*`、`oc-*`、`oa-*`、`ot-*`。
- `supports_form`：默认 false。`true` 时必须同时满足本报告第 10 节的 form bridge，否则 validator 报错。
- `form_links`：只有 `supports_form: true` 才可非空；每项形如 `{component: comp-id, claim_field: head.form.band}` 或 `{outfit: outfit-id}`，并最终落到已有 component claim，不能只写自由文本。
- `limits`：至少一项；`hypothesis` 必须明确写“缺什么、为什么仍是假设”。

### 4.2 建议可选字段

```yaml
attribution_note: <谁在什么文本中这样归因>
scope_note: <村寨/年龄/场合边界>
superseded_by: null
reviewed_at: YYYY-MM-DD
```

不要把 `form:`、`materials:`、`craft:`、`views:`、`measurements:`、`drawing_params:`、`photo_refs:` 放进 origin claim。JSON Schema 应使用 `additionalProperties: false` 拦掉这些字段。

## 5. Story 字段

故事文件只负责叙事和变体，不负责形制断言。每条 story 至少有一个变体；每个变体至少能回溯到一个 evidence ID，或明确标为编辑改写并说明限制。

```yaml
schema_version: 1
id: story-<branch>-<slug>
branch_refs: [<branch-id>]
title: <标题>
language: zh-Hans
narrative_type: origin_legend | etiological | ritual_explanation |
                place_name | migration_memory | craft_origin |
                personal_anecdote | other
summary: <不替代原文的一句话摘要>
variants:
  - variant_id: stv-<story-slug>-<label>
    label: <讲述者/版本名>
    text_status: verbatim | translation | paraphrase | summary | editorial_retelling
    text: <故事文本；长文可用 text_ref>
    text_ref: 01-evidence/oral/transcripts/E-Oxxx.md
    teller_actor_refs: [oa-...]
    teller_status: named | collective | unresolved
    recorder_actor_refs: [oa-...]
    recorded_at: YYYY-MM-DD
    place: <讲述/采集地点>
    evidence_ids: [E-Oxxx / E-Lxxx]
    origin_claim_refs: [oc-...]
    relationship: primary | parallel | elaboration | contradiction
    differs_from: [stv-...]
    differences: [<与哪个变体在人物、因果、地名、年代上的差异>]
    limits: [<这个版本不能证明什么>]
origin_claim_refs: [oc-...]
transmission_ids: [ot-...]
supports_form: false
limits: [<整体限制>]
open_questions: [<待核问题>]
status: draft | reviewed | verified | superseded
```

故事规则：

- `supports_form` 在 story schema 中固定为 `const: false`，不是普通 default。
- `text_status: verbatim` 时优先用 `text_ref` 指向 `01-evidence/oral/` 的不可变转写，YAML 中的 `text` 只作短摘；`editorial_retelling` 必须在 `limits` 说明改写范围。
- 每个 variant 的 `teller_status` 必须显式；没有姓名时用 `unresolved`，不要伪造人物。
- variant 的 `origin_claim_refs` 与 claim 的 `story_refs` 必须双向一致；validator 负责闭合。
- 故事中的神异、因果和象征不能被写成 `component.claims`；如果某故事最终产生了一个可审查的来源说法，应另建 `oc-*`，仍保持 `supports_form: false`。

## 6. Actor 与 Transmission 字段

### 6.1 Actor

```yaml
schema_version: 1
id: oa-<slug>
kind: person | community | household | workshop | institution |
      publication | unknown_group
names:
  zh: <中文名/工作名>
  local: <地方名/白语名，可不填>
  en: <英文名，可不填>
  aliases: [<别名>]
roles: [practitioner, teller, transmitter, collector, author,
        heritage_holder, institution, other]
active_period: <period-object>
places: [<采集地/活动地>]
identity_visibility: public | pseudonym | anonymous
evidence_ids: [E-Oxxx / E-Lxxx / ...]
limits: [<身份、年代、授权上的限制>]
open_questions: [<待核问题>]
status: draft | reviewed | verified | superseded
superseded_by: null
```

actor 不是“来源作者”的别名集合。一个人既可能是讲述者又可能是记录者时，用 `roles` 区分；不要把编辑者自动填成故事 `teller`。

### 6.2 Transmission

```yaml
schema_version: 1
id: ot-<branch>-<slug>
branch_refs: [<branch-id>]
title: <路径名称>
direction: one_way | reciprocal | unknown
from_actor_refs: [oa-...]
to_actor_refs: [oa-...]
carrier_actor_refs: [oa-...]
mechanism: <transmission_mechanism enum>
period: <period-object>
path_steps:
  - n: 1
    place: <地点>
    actor_refs: [oa-...]
    action: <取绣样/学艺/复原/展陈/转述>
    note: <边界说明>
origin_claim_refs: [oc-...]
story_refs: [story-...]
evidence_ids: [E-Lxxx / E-Oxxx]
confidence: high | medium | low
confidence_basis: <依据>
limits: [<路径不能证明什么>]
open_questions: [<待核问题>]
status: draft | reviewed | verified | superseded
```

路径规则：

- `path_steps[].n` 从 1 连续递增，不能重复。
- 至少要有一个起点/载体/终点 actor；来源完全不明时显式 `from_actor_refs: []` 并在 `limits` 说明。
- `period` 是路径发生或来源声称发生的时段，不是采集日期。
- `transmission_ids` 在 claim 中出现，或 `origin_claim_refs` 在 transmission 中出现，至少一个方向要显式；validator 生成另一方向并检查闭合。

## 7. YAML 示例：三支各一条 claim

以下示例使用现有证据 ID；文字只演示字段粒度，正式落库时仍以 `E-L002`、`E-L016`、`E-L018` 原句和 locator 复核。

```yaml
# 02-form/origin/claims/oc-heqing-dianbei-lantian-baiyun-reading.yaml
schema_version: 1
id: oc-heqing-dianbei-lantian-baiyun-reading
branch: heqing-dianbei
title: 甸北包头“蓝天白云”象征解释
statement: 甸北青年女子包头以蓝巾、白狗牙边和红头绳，被解释为蓝天、白云与吉祥。
claim_type: attributed
period:
  label: 2000s–2020s
  start_year: 2000
  end_year: 2020
  precision: range
  dating: reported
  note: 来源所述时段，不是头饰起源年代
actor_refs: [oa-heqing-dianbei-community]
actor_status: collective
attribution_note: S004/E-L002 记录并归属为当地解释，未见具名讲述人。
transmission_ids: []
transmission_mechanism: community_custom
story_refs: []
evidence_ids: [E-L002]
confidence: medium
confidence_basis: 有一手地方论文转述，但未见独立口述或早期地方志互证。
supports_form: false
form_links: []
limits:
  - 不能证明蓝白红三色的实际起源年代
  - 不能由象征解释推出褶数、绕线圈数、宽度或佩戴方式
  - 不能把“蓝天白云”当作所有甸北变体的共同解释
open_questions:
  - 该解释在甸北各村的接受范围有多大
  - 是否与丧葬改绿头绳共享同一套象征体系
status: draft
superseded_by: null
---
# 02-form/origin/claims/oc-heqing-diannan-yang-wenhuan-cloud-collar-2016.yaml
schema_version: 1
id: oc-heqing-diannan-yang-wenhuan-cloud-collar-2016
branch: heqing-diannan
title: 2016 年甸南云肩复原事件
statement: 杨文焕于 2016 年根据收集到的老绣品，复原过甸南新娘云肩。
claim_type: documented
period:
  label: 2016
  start_year: 2016
  end_year: 2016
  precision: year
  dating: reported
  note: 来源记录的是复原事件，不是云肩最早出现的年代
actor_refs: [oa-yang-wenhuan]
actor_status: named
attribution_note: E-L016 的报道文本直接记录复原者、年份和依据。
transmission_ids: [ot-heqing-diannan-yang-wenhuan-cloud-collar-reconstruction]
transmission_mechanism: heritage_reconstruction
story_refs: []
evidence_ids: [E-L016]
confidence: medium
confidence_basis: 有媒体转述的地方文旅稿作直接记录，但缺独立档案或作品实物编号。
supports_form: false
form_links: []
limits:
  - 2016 年复原物不是当前原生实物
  - 复原事件不能证明云肩在今日新娘装中的实际层序
  - 无实物照或测量时不得把“两层荷花瓣”画成已证形制
open_questions:
  - 老绣品的来源、年代、尺寸与现存地点
  - 复原物和当前穿戴之间是否还有未被记录的版本
status: reviewed
superseded_by: null
---
# 02-form/origin/claims/oc-dali-zhoucheng-bride-mirror-apotropaic.yaml
schema_version: 1
id: oc-dali-zhoucheng-bride-mirror-apotropaic
branch: dali-zhoucheng
title: 周城新娘小镜与墨镜的避邪说法
statement: 周城婚礼叙事把新娘胸前挂的小镜解释为“心心相印”，也把镜与墨镜解释为避邪。
claim_type: local_tradition
period:
  label: 当代
  start_year: null
  end_year: null
  precision: undated
  dating: traditional
  note: 来源记录的是地方说法，不是可断代的起源事件
actor_refs: [oa-dali-zhoucheng-wedding-community]
actor_status: collective
attribution_note: E-L018 以“表示”和“相传”记录该地婚礼解释。
transmission_ids: []
transmission_mechanism: community_custom
story_refs: [story-dali-zhoucheng-bride-mirror-apotropaic]
evidence_ids: [E-L018]
confidence: medium
confidence_basis: 有地方媒体对婚礼习俗的完整转述，但未见具名讲述人或独立民俗志互证。
supports_form: false
form_links: []
limits:
  - 不能证明小镜或墨镜的形制、尺寸、材质和固定方式
  - 不能把“避邪”解释当作服饰起源证据
  - 不能推广到周城所有年龄档或所有婚礼年代
open_questions:
  - 小镜与墨镜说法分别从何时开始流行
  - 说法是否有家族或村落差异
status: draft
superseded_by: null
```

## 8. Actor、Transmission 与 Story 示例

```yaml
# 02-form/origin/actors/oa-yang-wenhuan.yaml
schema_version: 1
id: oa-yang-wenhuan
kind: person
names:
  zh: 杨文焕
  local: null
  en: null
  aliases: []
roles: [practitioner, heritage_holder, transmitter]
active_period:
  label: 2016
  start_year: 2016
  end_year: 2016
  precision: year
  dating: reported
  note: 本轮只记录来源所述的复原事件
places: [鹤庆县金墩乡]
identity_visibility: public
evidence_ids: [E-L016]
limits:
  - 未建立完整生卒年与传承谱系
open_questions:
  - 老绣品来源与复原工艺细节
status: reviewed
superseded_by: null
---
# 02-form/origin/actors/oa-heqing-dianbei-community.yaml
schema_version: 1
id: oa-heqing-dianbei-community
kind: community
names:
  zh: 甸北头饰解释的实践与讲述群体
  local: null
  en: Dianbei headdress community
  aliases: []
roles: [teller, transmitter, heritage_holder]
active_period:
  label: 2000s–2020s
  start_year: 2000
  end_year: 2020
  precision: range
  dating: reported
  note: 对应 E-L002 所述青年女子头饰，不表示该群体的起源年代
places: [鹤庆县草海镇/板桥一带]
identity_visibility: anonymous
evidence_ids: [E-L002]
limits:
  - 来源未列具体讲述人，actor 是集体指称，不是已核实的单一人物
open_questions:
  - 该解释在各村与各年龄档的接受范围
status: draft
superseded_by: null
---
# 02-form/origin/actors/oa-dali-zhoucheng-wedding-community.yaml
schema_version: 1
id: oa-dali-zhoucheng-wedding-community
kind: community
names:
  zh: 周城婚礼实践群体
  local: null
  en: Zhoucheng wedding practitioners
  aliases: []
roles: [teller, transmitter, heritage_holder]
active_period:
  label: 当代
  start_year: null
  end_year: null
  precision: undated
  dating: traditional
  note: 指讲述并实践该婚礼说法的群体，不是单一具名个人
places: [大理市喜洲镇周城村]
identity_visibility: anonymous
evidence_ids: [E-L018]
limits:
  - 来源未列出具体讲述人
open_questions:
  - 不同家庭是否存在不同版本
status: draft
superseded_by: null
---
# 02-form/origin/transmissions/ot-heqing-diannan-yang-wenhuan-cloud-collar-reconstruction.yaml
schema_version: 1
id: ot-heqing-diannan-yang-wenhuan-cloud-collar-reconstruction
branch_refs: [heqing-diannan]
title: 老绣品到 2016 年云肩复原的路径
direction: one_way
from_actor_refs: []
to_actor_refs: [oa-yang-wenhuan]
carrier_actor_refs: [oa-yang-wenhuan]
mechanism: heritage_reconstruction
period:
  label: 2016
  start_year: 2016
  end_year: 2016
  precision: year
  dating: reported
  note: 记录复原事件本身
path_steps:
  - n: 1
    place: 鹤庆县金墩乡
    actor_refs: [oa-yang-wenhuan]
    action: 收集老绣品
    note: 老绣品的原作者与制作年代未详
  - n: 2
    place: 鹤庆县金墩乡
    actor_refs: [oa-yang-wenhuan]
    action: 按老绣品复原云肩
    note: 复原物不同于当前原生实物
origin_claim_refs: [oc-heqing-diannan-yang-wenhuan-cloud-collar-2016]
story_refs: []
evidence_ids: [E-L016]
confidence: medium
confidence_basis: 来源明确记录人物、年份和“据老绣品复原”，但路径起点无具名对象。
limits:
  - 不能证明所有甸南云肩都由同一路径传下
  - 不能把复原物当成照片形制证据
open_questions:
  - 老绣品现存何处
status: reviewed
superseded_by: null
---
# 02-form/stories/story-dali-zhoucheng-bride-mirror-apotropaic.yaml
schema_version: 1
id: story-dali-zhoucheng-bride-mirror-apotropaic
branch_refs: [dali-zhoucheng]
title: 周城新娘的小镜与墨镜
language: zh-Hans
narrative_type: ritual_explanation
summary: 周城婚礼叙事以胸前小镜和墨镜解释“心心相印”与避邪。
variants:
  - variant_id: stv-zhoucheng-bride-mirror-el018-a
    label: E-L018 媒体转述版
    text_status: summary
    text: 周城新娘胸前用红毛线拴挂一面小镜，婚礼叙事把它解释为与新郎“心心相印”，也把它当作避邪的“照妖镜”；新娘还有戴墨镜的习俗，相传同样是为了避邪。
    text_ref: null
    teller_actor_refs: [oa-dali-zhoucheng-wedding-community]
    teller_status: collective
    recorder_actor_refs: []
    recorded_at: 2019-12-19
    place: 大理市喜洲镇周城村
    evidence_ids: [E-L018]
    origin_claim_refs: [oc-dali-zhoucheng-bride-mirror-apotropaic]
    relationship: primary
    differs_from: []
    differences: []
    limits:
      - 媒体摘要不是逐字口述转写
      - 未提供小镜和墨镜的形制、尺寸或佩戴近景
origin_claim_refs: [oc-dali-zhoucheng-bride-mirror-apotropaic]
transmission_ids: []
supports_form: false
limits:
  - 该故事不能进入 component claims，也不能补任何形制或比例
open_questions:
  - 小镜和墨镜说法分别从何时开始
  - 是否有不同家庭版本
status: draft
superseded_by: null
```

## 9. JSON Schema 草案要点

### 9.1 公共 definitions

四个 schema 共用以下定义（可复制，或用本地 `$ref` 指向一个公共 definitions 文件；当前仓库习惯把 draft-07 schema 平铺，建议先复制以免新工具依赖解析器）：

- `period`：required `label`、`precision`、`dating`；`start_year`/`end_year` 为 integer 或 null；`precision` enum 见 3.3；`dating` enum 见 3.3。
- `evidence_id`：`pattern: "^E-(L|P|O|S)\\d{3,}$"`。`E-S` 若未来启用也要先登记到 evidence index，不能只凭 ID 形状通过。
- `actor_id`：`pattern: "^oa-[a-z0-9]+(-[a-z0-9]+)*$"`。
- `claim_id`：`pattern: "^oc-[a-z0-9]+(-[a-z0-9]+)*$"`。
- `story_id`：`pattern: "^story-[a-z0-9]+(-[a-z0-9]+)*$"`。
- `transmission_id`：`pattern: "^ot-[a-z0-9]+(-[a-z0-9]+)*$"`。
- 所有 `*_refs` 使用 `uniqueItems: true`。

### 9.2 `origin-claim.schema.json`

必填字段按第 4 节；关键约束：

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": [
    "schema_version", "id", "branch", "title", "statement", "claim_type",
    "period", "actor_refs", "actor_status", "transmission_ids",
    "transmission_mechanism", "story_refs", "evidence_ids", "confidence",
    "confidence_basis", "supports_form", "form_links", "limits",
    "open_questions", "status"
  ],
  "properties": {
    "claim_type": {
      "enum": ["documented", "attributed", "local_tradition", "hypothesis"]
    },
    "confidence": {"enum": ["high", "medium", "low"]},
    "supports_form": {"type": "boolean", "default": false},
    "evidence_ids": {
      "type": "array", "minItems": 1, "uniqueItems": true,
      "items": {"type": "string", "pattern": "^E-(L|P|O|S)\\d{3,}$"}
    },
    "limits": {"type": "array", "minItems": 1, "items": {"type": "string", "minLength": 1}},
    "open_questions": {"type": "array", "items": {"type": "string"}}
  },
  "allOf": [
    {
      "if": {"properties": {"claim_type": {"const": "hypothesis"}}},
      "then": {"properties": {"limits": {"minItems": 1}}}
    },
    {
      "if": {"properties": {"supports_form": {"const": true}}},
      "then": {"properties": {"form_links": {"minItems": 1}}}
    }
  ]
}
```

JSON Schema 本身不检查跨文件引用、actor 是否有实体、period 两端顺序、`supports_form` 是否有照片依据；这些必须放进 `validate.py`。不要把 `additionalProperties: false` 省掉，否则历史渊源很容易慢慢长成第二套形制 schema。

### 9.3 `story.schema.json`

- `additionalProperties: false`。
- `variants`：minItems 1；每个 variant required `variant_id`、`text_status`、`teller_status`、`recorded_at`、`place`、`evidence_ids`、`relationship`、`limits`。
- `text`/`text_ref`：`anyOf` 至少一项；verbatim 优先要求 `text_ref`。
- `supports_form`: `{"const": false}`。
- `origin_claim_refs`、`story_refs`、`teller_actor_refs` 全部用全局唯一 ID pattern。
- `narrative_type`、`text_status`、`relationship` 使用 enum，不接受自由词。

### 9.4 `actor.schema.json` 与 `transmission.schema.json`

- Actor required：`id`、`kind`、`names`、`roles`、`active_period`、`places`、`identity_visibility`、`evidence_ids`、`status`。`names.zh` 非空；`places` 至少一个。
- Transmission required：`id`、`branch_refs`、`title`、`direction`、`from_actor_refs`、`to_actor_refs`、`carrier_actor_refs`、`mechanism`、`period`、`path_steps`、`origin_claim_refs`、`story_refs`、`evidence_ids`、`confidence`、`limits`、`status`。
- Transmission 的 `path_steps` minItems 1；step required `n`、`place`、`actor_refs`、`action`。
- Story/actor/transmission 的 evidence IDs 均不得使用 story/claim/actor/transmission 前缀。

## 10. `validate.py` 新增校验

### 10.1 装载新层

在现有 `load_all` 后增加：

```python
origin_claims = load_all("02-form/origin/claims/*.yaml")
actors = load_all("02-form/origin/actors/*.yaml")
transmissions = load_all("02-form/origin/transmissions/*.yaml")
stories = load_all("02-form/stories/*.yaml")

# 现有 evidence index 只有 literature/photos；渊源层需要口述和实物。
evidence |= load_all("01-evidence/oral/**/*.yaml")
evidence |= load_all("01-evidence/objects/**/*.yaml")
```

同时把这些 ID 加入 `uniq` 检查；建议新增一次跨类型全局 ID 唯一性检查，至少保证 `oc/oa/ot/story` 之间不冲突。

### 10.2 字段与引用检查

按文件逐条检查并追加到 `errs`：

1. required 字段与 enum 与 schema 一致；新增 `REQ` 条目不能漏 `period`、`actor_refs`、`transmission_mechanism`、`supports_form`、`limits`。
2. `branch`/`branch_refs` 必须存在于 `branches`。
3. `period` 的 `label`/`precision`/`dating` 必填；数值端有序；`dating: traditional` 的 claim 不能是 `documented` 以外又声称精确年份而无解释。
4. `actor_refs` 全部存在；`actor_status` 与空数组规则一致。
5. `transmission_ids` 全部存在；`transmission.origin_claim_refs`/`story_refs` 全部存在。
6. `story_refs` 全部存在；claim `story_refs` 与 story `origin_claim_refs` 双向闭合。
7. `evidence_ids` 全部在 `evidence_records`；不得是 `story-*` 或任何 origin 实体 ID。
8. `attributed` 与 `local_tradition` 必须有非空 `attribution_note` 和至少一个 actor 或 `actor_status: unresolved`；`local_tradition` 至少要有 `story_refs` 或 `evidence_ids` 中一条口述/地方记录。
9. `hypothesis` 必须有至少一条 `limits`，并建议 `confidence` 不为 `high`；如果要允许 high，必须写明独立证据和反证。
10. `supports_form: true` 必须满足第 11 节 form bridge；否则报 `ERROR`，不能只 WARN。
11. story/actor/transmission 的 `supports_form` 不允许出现 true；story 的 schema 已固定 false，validator 仍要防手工 YAML 绕过。
12. 变体 ID 全局唯一；同一 story 的 `differs_from` 必须指向本 story 已存在的 variant。
13. `path_steps[].n` 必须从 1 连续递增；`actor_refs` 在路径步骤中存在。
14. 保留现有 source/evidence 链规则：新层引用的每个 evidence 必须已经满足 `evidence.source -> source` 和 `source.evidence` 回挂。

### 10.3 反向索引

生成 `02-form/origin/_index.yaml`，不手写。建议形状：

```yaml
version: 1
generated_from:
  - 02-form/origin/claims/*.yaml
  - 02-form/origin/actors/*.yaml
  - 02-form/origin/transmissions/*.yaml
  - 02-form/stories/*.yaml
evidence:
  E-L002:
    claims: [oc-heqing-dianbei-lantian-baiyun-reading]
    stories: []
    actors: []
    transmissions: []
  E-L016:
    claims: [oc-heqing-diannan-yang-wenhuan-cloud-collar-2016]
    stories: []
    actors: [oa-yang-wenhuan]
    transmissions: [ot-heqing-diannan-yang-wenhuan-cloud-collar-reconstruction]
sources:
  S004:
    claims: [oc-heqing-dianbei-lantian-baiyun-reading]
    stories: []
    actors: []
    transmissions: []
```

validator 每次重建期望索引，和磁盘上的 `_index.yaml` 做结构比较；索引过期报 `ERROR`。这样既保留双向查询能力，又不用手工修改不可再生的 evidence 卡，避免双写漂移。

### 10.4 污染防线

在现有交叉引用循环外增加一个扫描器，检查下列字段中不得出现 `story-`、`oc-`、`oa-`、`ot-`：

- `02-form/components/**/*.yaml`：`claims[].src`、`variants[].src`、`era` 中的追加证据。
- `02-form/outfits/**/*.yaml`：`sources`、`layers[].src`、`items[].evidence_ids`、`evidence_ids`。
- `02-form/proportions/**/*.yaml` 与 `02-form/outfits/**/proportion-tasks.yaml`：任何 evidence 列表。
- `02-form/drawing/contracts/*.yaml`、`02-form/outfits/**/drawing-contract.yaml`：`evidence_scope`、`view_contract.*.evidence`、`slot_contract.*.views`。
- `04-package/specs/**/*.yaml`：`photo_refs`、`head_views`、`figure_check`。

报错文案固定为：`<file>: <field> 引用了非证据 ID <id>；渊源/故事不得进入形制或比例链`。如果只是叙事字段 `narrative_refs`，允许 origin/story ID，但该字段不能命名为 evidence/photo/drawing。

## 11. `supports_form` 的 form bridge

原建议是“默认 false”。为了可审计，建议 validator 采用以下更严格规则：

- 缺省或 `false`：永远不进入画法输入。
- `true`：必须同时满足：
  1. `claim_type: documented`；
  2. `evidence_ids` 至少包含一个 `E-P` 或 `E-O` 直接形制证据；
  3. `form_links` 至少一项，并指向现存 component/outfit；
  4. 被指向 component 的同一字段已有 `claims[]`，其 `src` 与该 origin claim 的证据有交集，且该 component claim `conf: recorded`；
  5. `story_refs` 不参与该 form link；
  6. `drawing_contract` 仍保持 blocked/可行状态由原有 gate 判定，不得因为 `supports_form` 自动放行。

例子：`head-heqing-dianbei.yaml` 的 `head.form.band` 已经有 `E-P010` 的 `recorded` claim。某条 documented 渊源只有当它也引用 `E-P010`、指向 `head.form.band`，并且文本只描述该字段时，才可 `supports_form: true`。即使成立，它也只是“说法与已证形制相容”的桥，不是新的形制证据。

第一阶段建议所有新 origin 数据都用 `supports_form: false`；等 form bridge 和 validator 有 golden case 后再允许 true。

## 12. `smoke.sh` 反例建议

每个反例都在 `mktemp -d` 的独立 `ATLAS_ROOT` 中构造最小文件，断言 `validate.py` 返回 2、日志含 `ERROR` 和目标字段，且无 traceback。

| # | 反例 | 期望输出 |
|---|---|---|
| 1 | claim 删掉 `claim_type` | `ERROR ... 缺必填字段 claim_type` |
| 2 | `claim_type: oral` 非法值 | `ERROR ... claim_type 非法` |
| 3 | `evidence_ids: [E-L999]` | `ERROR ... E-L999 未登记` |
| 4 | `evidence_ids: [story-test]` | `ERROR ... 不是证据 ID` |
| 5 | cycle：claim `story_refs` 指向 story，但 story 不回首 | `ERROR ... origin_claim_refs 未闭合` |
| 6 | story 放 `supports_form: true` | `ERROR ... story 不得 supports_form: true` |
| 7 | claim `supports_form: true` 但 `form_links: []` | `ERROR ... supports_form=true 缺 form_links` |
| 8 | claim 只有 story/文献而无 `E-P/E-O` 却 `supports_form: true` | `ERROR ... 缺直接形制证据` |
| 9 | actor ref 指向不存在的 `oa-nobody` | `ERROR ... actor 未登记` |
| 10 | transmission `path_steps` 的 `n` 为 1、3 | `ERROR ... path_steps.n 不连续` |
| 11 | period `start_year: 2026, end_year: 1980` | `ERROR ... period 起止倒置` |
| 12 | hypothesis `limits: []` | `ERROR ... hypothesis 必须有 limits` |
| 13 | story variant 无 teller 且无 `teller_status` | `ERROR ... variant 缺讲述者状态` |
| 14 | component `claims[].src: story-test` | `ERROR ... 渊源/故事不得进入形制或比例链` |
| 15 | drawing contract 的 `evidence_scope` 用 `oc-test` | 同上，且错误文件名必须是 drawing contract |
| 16 | `_index.yaml` 缺一条新 claim 的映射 | `ERROR ... origin 反向索引过期` |

正向最小 fixture 至少包含：一条 `attributed` claim、一个 actor、一个 transmission、一个 story variant、一个真实 literature evidence，并生成 `_index.yaml` 后退出 0。建议同时在 `system/tests/golden/` 增加一份 `origin-minimal/`，避免每次 smoke 从字符串拼 YAML。

## 13. 与现有 source/evidence 的双向引用规则

### 13.1 定单向，生成反向

保留现有链条：

```text
origin/story/actor/transmission --evidence_ids--> E-* --source--> S*
S* --evidence[]--> E-*
```

规则：

1. **新层只写 `evidence_ids`，不直接写 `source_ids`。** 来源由 evidence 的 `source` 字段派生。
2. **新层不得把 `S*` 塞进 `evidence_ids`。** 需要核对来源时从 evidence 反查 source。
3. **现有 `source.evidence[]` 与 evidence `source` 的规则不变。** 新层不复制、不改写这两个字段。
4. **反向引用放在自动生成的 `02-form/origin/_index.yaml`。** 这样 evidence 卡保持证据单一事实源，不出现手写 `origin_refs` 与 origin 文件双写不一致。
5. 如果未来确实要在 evidence YAML 上加 `origin_refs`，只能由同一个生成器写入，禁止人工编辑；并在 `validate.py` 检查与 `_index.yaml` 完全一致。
6. 所有 evidence 引用必须能到达 source；孤立 evidence、孤立 source、缺失回挂仍是 ERROR，而不是被 origin 层“补一个来源”。
7. 同一原始来源的多篇转载不能因为出现在多个 origin claim 中就自动成为独立证据。来源独立性仍按 `00-standards/01-evidence.md` 合并计数。

### 13.2 口述证据的缺口

现有 `01-evidence/oral/README.md` 规定了 `E-Oxxx.yaml`，但 `validate.py` 尚未装载 oral；本轮复核也没有 oral 实体。要支持故事讲述者，迁移第一步应：

1. 把 `01-evidence/oral/**/*.yaml` 纳入 evidence index；
2. 为 S014 的董塘秀口述补 `E-O001`（或下一个可用号）及录音/转写/同意字段；
3. story 和 actor 引用 `E-O001`，而不是把 S014 的来源 note 当成口述证据。

没有 `E-O*` 时，可以用 `E-L*` 记录“地方媒体这样写”，但 `teller_actor_refs` 不能凭空升级为具名讲述者。

## 14. 迁移与兼容策略

### 14.1 分阶段落地

**Phase 0：修基础漂移，不引入业务失败**

- 修 `02-form/schema/source.schema.json`，至少加入实际存在的 `kind: archive-batch`、`composite`，并列出可选 `composite`、`availability`、`snapshot` 字段；否则未来启用严格 schema 会先把现有 33 个来源卡打红。
- 把 `01-evidence/oral/` 和 `01-evidence/objects/` 加入 evidence 装载范围；先允许空目录。
- 在 `00-standards/ids.md` 增补 `oc-`、`oa-`、`ot-`、`story-`、`stv-` 前缀，避免新 ID 再靠口头约定。

**Phase 1：只加结构，不迁业务**

- 新增 `02-form/origin/README.md` 和三个子目录 README，满足 `check_dirs.py`。
- 新增四份 JSON Schema；`validate.py` 先只在新文件存在时校验，空目录不报错。
- 新增 `02-form/stories` 规则说明与一个最小 golden fixture；不把现有卡片文案自动转成 story。
- 新 `_index.yaml` 由 validator 生成；如果目录为空，生成空结构。

**Phase 2：三支试点**

- 只落 `heqing-dianbei`、`heqing-diannan`、`dali-zhoucheng` 三条 claim，以及真实 actor/transmission/story。
- 每条 origin claim 必须写 `limits`；无法定位 actor 时写 `actor_status: unresolved`，不要用假人物。
- 对现有 S014 先补口述证据卡，再启用具名 `teller`。

**Phase 3：强制校验**

- 对新增文件强制 schema、交叉引用、反向索引和污染防线全部 ERROR。
- 对历史故事文件（当前无实例）允许 `legacy: true` 一季迁移；每次读取打印 WARN，但不让 legacy 进入 narrative renderer。
- 更新 `system/tests/smoke.sh` 的反例与 golden。

**Phase 4：叙事输出**

- 新增 `04-package/narrative/...`，卡片/书稿只读 `narrative_refs`，不读 origin 生成 drawing。
- 在 build/renderer 中分离 `form_fields` 与 `copy_fields`，先只支持 append block/footnote，不支持覆盖 `hero`、`thumbs`、`photo_refs`、`head_views`。

### 14.2 兼容规则

- 旧 component `claims` 继续有效；不要求批量加 origin 字段。
- 旧 source/evidence ID 永不复用；新 origin 只引用现有 evidence。
- 旧 story 若存在，先给 `legacy: true` 与 `id`，迁移完成后再纳入强制 schema。
- `status` 独立于 `claim_type`；没有证据核对前保持 `draft`，不要为了展示把地方传统写成 `verified`。
- schema 升级只增可选字段；删除/重命名字段要走一个版本，并用 `superseded_by` 保留旧记录。

## 15. 映射到 book/卡片叙事，不污染 drawing_contract

### 15.1 输出层边界

建议新增 `04-package/narrative/<style>/<serial>-<branch>.yaml`，它只描述“哪条 claim/story 以什么标签进入哪个文字槽位”。例如：

```yaml
id: narrative-watercolor-07-heqing-dianbei
target_spec: 04-package/specs/watercolor/07-heqing-dianbei.yaml
branch: heqing-dianbei
units:
  - id: origin-note
    slot: append_block
    label: 渊　源
    text: 地方文献把手艺人所说的蓝巾、白狗牙边和红头绳解释为“蓝天、白云、吉祥”。
    claim_refs: [oc-heqing-dianbei-lantian-baiyun-reading]
    story_refs: []
    epistemic_label: 来源归因
    source_ids: [S004]
    allowed_targets: [card.block, book.side_note]
    forbidden_targets: [drawing_contract, photo_refs, head_views, proportion_tasks]
```

关键做法：

- `narrative` 是 package spec 的同级字段，不是 `drawing_contract` 的子字段。
- build 只允许把 narrative 文本送进 `kicker`、标题副句、`blocks` 的新增/追加文字、`sources`、caption/side-note 等 copy slot。
- `hero.img`、`thumbs`、`photo_refs`、`figure_check`、`head_views`、drawing contract、component/outfit 和比例值全部由原形制链提供，narrative 读写器无权改写。
- 文本中的事实句必须能回溯到 `claim_refs`；不能在一段 narrative 中把“相传”删掉后变成“史实”。
- 书稿和卡片可复用同一 `narrative unit`，但每个 target 必须声明 `epistemic_label`；卡片空间不足时省略渊源，不得把它压进形制句。

### 15.2 对现有卡片的落点

- `07-heqing-dianbei`：把象征/来源归因放到 `append_block` 或 footnote，不把它塞进 `head-heqing-dianbei` 的 `form`。现有 `blocks[1].tx` 中的形制描述继续由 component/outfit 生成。
- `08-heqing-diannan`：把“2016 复原因云肩已失传”放到 narrative footnote；`blocks[1].tx` 的盘盘帽结构仍只由 `head-heqing-diannan` 与照片/文献形制 claim 支撑。`drawing-contract` 继续 `drawable: false`。
- `04-package/specs/watercolor/08-heqing-diannan.yaml` 的 `photo_refs: []` 和 `photo_note` 保持原样；narrative 不能为了让文字好看而增加照片引用。

### 15.3 三类文本的展示规范

| 数据 | 卡片/书稿写法 | 必须显示 | 禁止 |
|---|---|---|---|
| `documented` claim | “某年，某人据……复原/记录……” | `epistemic_label: 史实记录` + 来源 | 写成“这就是该服饰自古以来的起源” |
| `attributed` claim | “地方文献/作者把……解释为……” | 归因主体与来源 | 去掉“把/称/解释”变成客观事实 |
| `local_tradition` claim | “当地相传/婚礼叙事认为……” | `地方传统` 标签 | 进入形制、比例、图注、prompt 或“已证实”列表 |
| `hypothesis` claim | “一种尚待核验的解释是……” | `研究假设` + `limits` | 作为 book 正文中的定论或卡片标题 |
| story variant | 显示故事文本及讲述者/版本 | 变体来源、讲述者状态 | 作为 `evidence_ids`、alt text 或形制 claim 的证据 |

## 16. 验收清单

落地后至少通过：

```bash
python3 system/tools/validate.py
bash system/tests/smoke.sh
python3 system/tools/check_dirs.py
git diff --check
```

并确认：

- [ ] `02-form/origin/claims/`、`actors/`、`transmissions/` 三个目录都有 README；`02-form/stories/` 规则已补。
- [ ] 三条试点 claim 的 `claim_type`、`period`、`actor_refs`、`transmission_mechanism`、`evidence_ids`、`confidence`、`supports_form`、`limits` 全部可读且可校验。
- [ ] 每条 evidence 都能到 source，且 `source.evidence` 已回挂；`_index.yaml` 可重建且无漂移。
- [ ] `story-*`/`oc-*`/`oa-*`/`ot-*` 不出现在 components、outfits、proportions、drawing contracts 或 `photo_refs`。
- [ ] story 和 origin claim 都不能改变 `drawable`、`four_views`、`proportion_contract` 或 `status: blocked`。
- [ ] `smoke.sh` 对缺 `claim_type`、假 evidence、story 当证据、`supports_form=true` 无 form link、period 倒置、路径断点和 stale `_index` 均退出 2。
- [ ] card/book narrative 只进入 copy slot；现有 `04-package/specs/watercolor/07-heqing-dianbei.yaml` 与 `08-heqing-diannan.yaml` 的图、照片引用和 drawing gate 不变。
