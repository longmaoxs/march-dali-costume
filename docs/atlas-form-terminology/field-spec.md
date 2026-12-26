# 形制判据字段规范（术语落地版）v1.0

> 2026-12-26 · 本文件把「形制判据三条」写成可执行字段，并规定每个字段的值必须落在**术语表**（`parts.csv` / `aliases.csv`）里，否则记录不成立。本文件不下任何形制结论。

## 0 这份规范解决什么

三条判据（①正／侧／背至少两面 ②可量比例参照 ③同代原文依据）在 `docs/atlas-branch-dossiers/README.md` 里只有一句话定义。没有统一字段时，各轮记录会出现三种退化：

| 退化 | 具体表现 | 本规范的拦截 |
|---|---|---|
| 面数冒充 | 45° 侧背当侧面、不同人不同件拼成「正＋侧」 | `faces.*.angle_deg` 容差 + `garment_key` 同件约束 |
| 量体冒充 | 由像素反推厘米、把「二丈四尺」当成可量参照 | `measure.scale_type` 白名单 + `pixel_to_cm` 必须为 false |
| 文本冒充 | 用元／明／清条或同支系另一条目的描述补当代图的缺 | `text.contemporaneous` + `text.era_window` 重叠年数 + `text.part_scope` 必须点名本部件 |

三条判据都过才是 `confirmed`；任何一条缺失即降级。术语层的作用是让「过」与「不过」都能被复算：部件名必须取自 `parts.csv`（`part_id`），原文用词必须取自 `aliases.csv`（`alias_id`），冲突必须挂在 `conflicts.csv`（`conflict_id`）上。

## 1 记录单位

一条记录 = **一个部件 × 一个支系 × 一个场合 × 一个身份档**。

- 记录粒度不能是「一套衣服」，也不能是「一个县」——那两种粒度都会把不同件的证据合成一件。
- 同一部件在同一支系的婚礼与日常是两个记录，不得合并。
- 记录文件名：`FG-<branch_id>-<part_id>-<seq3>.json`，例如 `FG-heqing-diannan-part-04-001.json`。

## 2 字段定义

### 2.1 身份段（必填）

| 字段 | 类型 | 取值 | 规则 |
|---|---|---|---|
| `record_id` | string | `^FG-[a-z0-9-]+-part-[0-9]{2}-[0-9]{3}$` | RV-01 |
| `part_id` | string | 必须存在于 `parts.csv` | RV-02 |
| `standard_name` | string | 必须等于 `parts.csv` 里该 `part_id` 的 `standard_name` | RV-03：防止用别名当部件名入库 |
| `alias_used_in_source` | string | 必须是 `standard_name` 本身，或 `aliases.csv` 中该 `part_id` 的 `alias_text` | RV-04：原文用词必须能回到别名表 |
| `alias_id` | string \| null | `aliases.csv` 的 `alias_id`；用标准名时填 `null` | RV-04 |
| `branch_id` | string | 必须存在于 `data/branches.csv` | RV-05 |
| `occasion` | enum | `daily` / `festival` / `wedding` / `mourning` / `labor` / `stage` | — |
| `identity` | enum | `child` / `girl` / `young` / `married` / `elder` / `unspecified` | 无原文依据时只能填 `unspecified` |
| `garment_layer` | enum | `inner` / `middle` / `outer` / `na` | 见 C03、C04：领褂/middle、长衣/outer、羊皮褂/outer 最外、围腰/na |
| `source_ids` | array\<string\> | `E-P…` / `E-L…` / `E-M…` / `E-S…` | 至少 1 项；`E-L` 只能进 `text.source_ids` 与总表 |
| `conflict_ids` | array\<string\> | `conflicts.csv` 的 `conflict_id` | 该部件在本支系存在术语冲突时必须非空 |
| `era_window` | string | 如 `2010后`、`1980-2010` | 单条记录只允许一个窗口 |
| `recorded_at` | string | `YYYY-MM-DD` | — |

### 2.2 判据一 · 角度齐（`faces`）

| 字段 | 类型 | 取值/容差 | 说明 |
|---|---|---|---|
| `faces.front.present` | bool | — | 正面，`angle_deg` 0±10 |
| `faces.side.present` | bool | — | 侧面，`angle_deg` 90±10（严格侧） |
| `faces.back.present` | bool | — | 背面，`angle_deg` 180±10 |
| `faces.*.angle_deg` | number | 见上 | 超出容差即视为 `present=false`，**不得四舍五入** |
| `faces.*.source_id` | string | `E-P…` | 一个面一条来源 |
| `faces.*.distance` | enum | `close` / `half` / `full` | 只描述取景，不作形制依据 |
| `faces.*.garment_key` | string | 同件标识 | 同一部件的多个面**必须 garment_key 相同**；跨人跨件不得合并 |
| `faces.near_face[]` | array | `{label, angle_deg, counts_as_face:false}` | 45°侧背、3/4 侧一律记 here，**永不计入面数** |

派生：`gate1_pass = (faces.front.present and faces.side.present and 同 garment_key) or (front+back) or (side+back)`，且三者 `present` 必须来自 `garment_key` 相同的记录。

### 2.3 判据二 · 可量比例参照（`measure`）

| 字段 | 类型 | 取值 | 规则 |
|---|---|---|---|
| `measure.scale_type` | enum | `ruler_in_frame` / `institution_record` / `known_object` / `none` | 白名单；`none` 即判据二未过 |
| `measure.scale_value` | number | — | `scale_type=none` 时必须为 `null` |
| `measure.scale_unit` | enum | `cm` / `mm` | — |
| `measure.scale_source_id` | string | 馆藏号 / `E-M…` / 照片 id | 必填 |
| `measure.measure_points` | array\<enum\> | `通长`/`通宽`/`摆宽`/`袖长`/`袖口宽`/`帽檐径`/`帽口径`/`腰带长`/`腰带宽`/`围腰高`/`围腰宽`/`鞋长`/`鞋头宽`/`鞋跟高`/`褶数`/`其他` | 至少 1 项，且必须是该部件**已有定义**的测点 |
| `measure.values` | array\<number\> \| null | — | 与 `measure_points` **等长一一对应**，不得只填总数 |
| `measure.tolerance_cm` | number | 默认 `0.5` | — |
| `measure.pixel_to_cm` | bool | **必须 false** | RV-06：由像素反推一律作废，不设例外 |
| `measure.holder` | string | 收藏机构 | `institution_record` 时必填 |

派生：`gate2_pass = scale_type != none and scale_value != null and measure_points.length >= 1 and len(values) == len(measure_points) and pixel_to_cm == false`。

注意：`measure_points` 的枚举与 `parts.csv` 的部位位置绑定——帽类只能取 `帽檐径/帽口径`，围腰只能取 `围腰高/围腰宽`，鞋只能取 `鞋长/鞋头宽/鞋跟高`。取错测点等于没量。

### 2.4 判据三 · 同代原文依据（`text`）

| 字段 | 类型 | 取值 | 规则 |
|---|---|---|---|
| `text.source_id` | string | `E-L…` | 必填 |
| `text.locator` | string | 节/页/段 | 必填，不得写「全文」 |
| `text.quote` | string | ≥1 句原文逐字 | RV-07：与 `aliases.csv` 的 `quote` 或 excerpts 逐字一致 |
| `text.part_scope` | enum | `逐部件` / `成套` / `仅提及` | 只有 `逐部件` 可过判据三 |
| `text.mentions_alias_id` | string | `aliases.csv` 的 `alias_id` | 该句必须点名本部件（用标准名或别名） |
| `text.era_window` | string | 同 2.1 | — |
| `text.era_basis` | string | 政府文件/学术文献/馆藏著录/田野笔记… | 必填 |
| `text.image_era_window` | string | 与本记录图像同一窗口 | — |
| `text.overlap_years` | number | 文本窗口与图像窗口的重叠年数 | RV-08：`overlap_years <= 0` 即 `contemporaneous=false` |
| `text.contemporaneous` | bool | 派生 | — |

派生：`gate3_pass = part_scope == 逐部件 and contemporaneous == true and quote != "" and mentions_alias_id 有效`。

### 2.5 派生状态（`status`）

按顺序判定，命中即停：

| 顺序 | 条件 | `status` | 含义 |
|---|---|---|---|
| 1 | `conflict_ids` 非空且未裁定 | `conflict` | 两说对立，并列不收 |
| 2 | `gate1 && gate2 && gate3` | `confirmed` | 三项齐 |
| 3 | `gate1 || 任意 faces.present` | `suspected` | 有图不齐 |
| 4 | `gate3` 且无图 | `text_only` | 有文无图 |
| 5 | 其余 | `missing` | 图、文、量皆无 |

`strict` 与 `publishable` 两列在本轮**恒为 0**：口径不变（全库迄今 0 条可量比例参照），本轮只做术语，不产生可发布形制。

## 3 校验规则（RV）

共 20 条。

| 编号 | 规则 | 不通过后果 |
|---|---|---|
| RV-01 | `record_id` 匹配且全局唯一 | 拒绝入库 |
| RV-02 | `part_id` 存在于 `parts.csv` | 拒绝入库 |
| RV-03 | `standard_name` 与 `parts.csv` 一致 | 拒绝入库 |
| RV-04 | `alias_used_in_source` 能回指 `aliases.csv` 或等于标准名 | 拒绝入库 |
| RV-05 | `branch_id` 存在于 `data/branches.csv` | 拒绝入库 |
| RV-06 | `measure.pixel_to_cm == false` | 判据二作废 |
| RV-07 | `text.quote` 非空且为逐字 | 判据三作废 |
| RV-08 | `text.overlap_years > 0` 时 `contemporaneous` 才可为 true | 判据三作废 |
| RV-09 | `faces` 多个面的 `garment_key` 必须一致 | 面数不成立（降为 `suspected`） |
| RV-10 | `near_face[].counts_as_face` 恒为 false | 记录非法 |
| RV-11 | `measure_points` 必须属于该部件允许集 | 判据二作废 |
| RV-12 | 存在术语冲突的部件，`conflict_ids` 必须非空 | 拒绝入库 |
| RV-13 | `occasion=stage` 的记录不得进入 `confirmed` | 强制 `suspected` 以下 |
| RV-14 | `identity=unspecified` 时不得填 `age_group` 具体值 | 拒绝入库 |
| RV-15 | `strict`/`publishable` 字段不得为 1 | 拒绝入库 |
| RV-16 | `occasion` ∈ {daily,festival,wedding,mourning,labor,stage} | 拒绝入库 |
| RV-17 | `garment_layer` ∈ {inner,middle,outer,na} | 拒绝入库 |
| RV-18 | `source_ids` 非空 | 拒绝入库 |
| RV-19 | `measure.scale_type` ∈ 白名单 | 判据二作废 |
| RV-20 | `measure.values` 与 `measure_points` 等长且无 null | 判据二作废 |

## 4 与既有台账的映射

| 本规范字段 | 既有字段 | 文件 |
|---|---|---|
| `status` | `branch-components.csv.status`（confirmed/suspected/text_only/conflict/missing） | `docs/atlas-branch-dossiers/` |
| `gate1_pass` / `gate2_pass` / `gate3_pass` | `faces_strict`+`faces_near` / `measurable_basis` / `same_era_text` | 同上 |
| `part_id` | `component_id`（C01–C12） | 同上 |
| `conflict_ids` | `conflict_ids` | `conflicts.csv` |

`branch-components.csv` 的 C01–C12 是**格位**（一套服装的十二个观察位），`parts.csv` 的 `part-01…part-37` 是**部件**（可穿戴物）。两者是多对多：C01 头饰 覆盖 `part-01…part-09`；C04 围腰／围裙 覆盖 `part-18/19/20/23`。写记录时两者都要填，不得只填一个。

## 5 最小可执行示例（两条）

```json
{
  "record_id": "FG-heqing-diannan-part-04-001",
  "part_id": "part-04",
  "standard_name": "盘盘帽",
  "alias_used_in_source": "帽",
  "alias_id": "a030",
  "branch_id": "heqing-diannan",
  "occasion": "wedding",
  "identity": "young",
  "garment_layer": "na",
  "source_ids": ["E-L001", "E-L013", "E-P001"],
  "conflict_ids": ["C06"],
  "era_window": "2010后",
  "recorded_at": "2026-12-26",
  "faces": {
    "front": {"present": true, "angle_deg": 4, "source_id": "E-P001", "distance": "half", "garment_key": "heqing-diannan-bride-head-A"},
    "side": {"present": false, "angle_deg": 88, "source_id": "E-P002", "distance": "half", "garment_key": "heqing-diannan-bride-head-A"},
    "back": {"present": false, "angle_deg": null, "source_id": null, "distance": null, "garment_key": null},
    "near_face": [{"label": "45°侧背", "angle_deg": 45, "counts_as_face": false}]
  },
  "measure": {
    "scale_type": "institution_record",
    "scale_value": 30,
    "scale_unit": "cm",
    "scale_source_id": "E-L013",
    "measure_points": ["帽檐径", "帽口径", "褶数"],
    "values": [30, 15, 60],
    "tolerance_cm": 0.5,
    "pixel_to_cm": false,
    "holder": "鹤庆县门户（县政府发布）"
  },
  "text": {
    "source_id": "E-L001",
    "locator": "第二节「帽子」",
    "quote": "帽檐径约三十厘米",
    "part_scope": "逐部件",
    "mentions_alias_id": "a030",
    "era_window": "2010后",
    "era_basis": "县政府门户",
    "image_era_window": "2010后",
    "overlap_years": 16,
    "contemporaneous": true
  }
}
```

这条记录的结果：`gate1_pass=false`（只有正面一面）→ `gate2_pass=true`（馆方著录 30 cm，非像素反推）→ `gate3_pass=true`（同代逐部件原文）→ `status=conflict`（`conflict_ids` 非空且 C06 未裁定）。**三项齐不了的记录，即便文与量都硬，也只能停在 `conflict`/`suspected`。**

```json
{
  "record_id": "FG-yunlong-shandi-part-19-001",
  "part_id": "part-19",
  "standard_name": "长围腰",
  "alias_used_in_source": "宽长大围腰",
  "alias_id": "a086",
  "branch_id": "yunlong-guanping",
  "occasion": "daily",
  "identity": "girl",
  "garment_layer": "na",
  "source_ids": ["E-L022"],
  "conflict_ids": ["C01", "C02"],
  "era_window": "2010后",
  "recorded_at": "2026-12-26",
  "faces": {"front": {"present": false, "angle_deg": null, "source_id": null, "distance": null, "garment_key": null}, "side": {"present": false, "angle_deg": null, "source_id": null, "distance": null, "garment_key": null}, "back": {"present": false, "angle_deg": null, "source_id": null, "distance": null, "garment_key": null}, "near_face": []},
  "measure": {"scale_type": "none", "scale_value": null, "scale_unit": null, "scale_source_id": null, "measure_points": [], "values": null, "tolerance_cm": 0.5, "pixel_to_cm": false, "holder": null},
  "text": {"source_id": "E-L022", "locator": "云龙山区少女服（逐件）", "quote": "腰系黑色宽长大围腰，围腰的下摆绣大朵的牡丹花和美丽的山茶花", "part_scope": "逐部件", "mentions_alias_id": "a086", "era_window": "2010后", "era_basis": "民族文化资源网转载州政府稿", "image_era_window": "2010后", "overlap_years": 16, "contemporaneous": true}
}
```

结果：`gate1=false`、`gate2=false`、`gate3=true` → `status=conflict`（C01/C02 未裁定的术语冲突优先级高于 text_only）。

## 6 本轮不做什么

- 不判任何部件的形制（不填 `form_*` 字段，本规范也不设这些字段）。
- 不把 `aliases.csv` 的地方称当形制差异依据：名不同不等于形不同，反之亦然（C08、C09 就是反例）。
- 不给任何部件写 `strict=1` 或 `publishable=1`。
