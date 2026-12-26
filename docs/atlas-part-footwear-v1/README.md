# docs/atlas-part-footwear-v1 · 鞋履专册 v1

白族服饰图鉴的**部件专册·第五册（鞋履）**。前四册（围腰／上衣／头帕／下装）已立范式，本册完全沿用下装册（`docs/atlas-part-trousers-v1`）的做法：先证据、再变体、再逐支系、再尺寸，**只整理、不新采、不定案、不倒推**。

鞋是最后一个"几乎每支系都有记载、且器物量最可能成对"的部件：当代志书几乎必提"绣花鞋"，辅仁 CTCCC 有 5 件白族鞋（22–25.6 cm），重庆三峡博物馆有船形布鞋实物。本册要回答的不是"白族鞋长什么样"，而是**"现在能不能先定"**——结论见 `footwear.md`：**州域层能定型谱，支系层一支也定不了。**

## 目录

| 文件 | 内容 |
|---|---|
| `footwear-evidence.csv` | 92 条证据，按类别分栏逐条收（原句／出处／locator／等级／来源组） |
| `variants.csv` | 18 个变体，按六轴（鞋头／底厚／帮高／纹样位置／翘头／系带）分轴 |
| `by-branch.csv` | 32 行逐支系核（文／照／物／腿绑／附件／负面分计，J1／J2／J3） |
| `size-ranges.csv` | 31 行尺寸，三栏分开（实物量／文本值／零证据），鞋长与鞋宽严格分栏 |
| `footwear.md` | 专题："白族鞋履能不能先定" |
| `gaps.md` | 缺口与五处坑（船形鞋／绣花鞋通名／童鞋／裹腿／草鞋） |
| `readiness.md` | 逐支系一句 readiness |
| `build_tables.py` | 四张表的数据即常量，可一键重出 |
| `render_report.py`／`shoot.py` | 生成 `report/index.html` 与 1280／390 双视口截图 |
| `verification.md` | 验收记录（纪律项逐条打勾） |
| `handover.md` | 交接与 WORKER_DONE |

## 一、footwear-evidence.csv（28 列）

`fe_id｜branch｜branch_zh｜county_place｜item｜category｜age_group｜evidence_kind｜source_type｜head_shape｜sole｜shaft_height｜motif_pos｜upturned｜fastening｜size_text｜size_kind｜variant_id｜quote_verbatim｜source_id｜source_title｜url｜locator｜evidence_grade｜strict｜publishable｜note｜source_group`

- **category** 是唯一分类轴。任务书指定六类（绣花鞋／布鞋／船形鞋／靴／袜／裹腿鞋）为骨架；库内实际还出现四类，**单列以防混算**：
  - `未定型`：有名无形或件名只有一个"鞋"字（11 条）
  - `附件（非鞋）`：鞋垫／鞋楦／鞋样／沿条／袼褙（7 条）
  - `腿绑（非鞋）`：绞腿／绑腿布／护腿／裹腿布（6 条）
  - `凉鞋（敞口）`、`草鞋（编结）`、`现代替代`：各 2–3 条
  六类本体的条数见 `report` 的 KPI；**腿绑与附件永不计入鞋**。
- **age_group**：`成人／童／未注`。童鞋 6 条，**一律不进成人鞋长区间**（缺口 3）。
- **evidence_kind**：`文字／照片／器物著录／负面／内部（槽位）`。"负面"是"画面或文字提到鞋但鞋不可核"的记录（8 条），与零证据互为因果。
- **variant_id** 指回 `variants.csv`；`—` 表示该条不属于任何变体（现代替代、附件、工具、职业名等）。
- `quote_verbatim` 为**原句照录**；照片行为"（照片观测）…"，器物行为"（馆卡）…"，均在括号里标明观测层级，不冒充原文。
- `strict`、`publishable` 恒为 0；等级只用 `evidence_grade`（A 25／B 39／C 28）。

## 二、variants.csv（14 列）

六轴各一列：`head_shape｜sole_thickness｜shaft_height｜motif_position｜upturned｜fastening`；缺轴写"未注"，**不填推测**。
`status` 分五档：立型（2）／半立型（7）／存疑不立型（3）／不立型（5）／非鞋对照（1）。
`evidence_n`、`source_n` 由 `footwear-evidence.csv` 的 `variant_id` 汇总得出（自动计算，非手填）。

## 三、by-branch.csv（19 列）

32 行 = 27 个 L3 支系＋沙坪（单列）＋云龙山地（通层）＋鹤庆县（通层）＋大理州域（L1）＋附录贵州。
`text_n｜photo_n｜object_n` 为全部条数（含腿绑与附件）；`legwear_n｜aux_n` 是其中的子集；`neg_n` 为负面条数。
三个判据：`j1_form`（形制能否说出两项以上）｜`j2_measure`（有无数值且量法可辨）｜`j3_image`（有无该支系可判影像）。
`has_word` 是"有无'鞋'字"。`footwear_state` 是鞋履定性（可定分项／半／仅名／仅影／仅童／零／未注）。

## 四、size-ranges.csv（14 列）

`item_part` 是"哪一件／哪一组"，`dim` 才是"量哪一维"，分六种：`鞋长｜鞋宽｜鞋头宽｜鞋高｜鞋底厚｜鞋帮高`（另有 `鞋跟高` 零证据行）。
**一件物三值拆三行**：CTCCC 五件各占鞋长、鞋宽、鞋高三行，行数看着多，是为了不让长宽高挤在一个单元格里互相倒推。
`measure_method` **必须写明量法**：`通长／底长／帮长／未注（馆卡只给长宽高）`。本册出现的实际量法只有两种：沙坪"通长"、馆卡"未注"，**底长与帮长一条也没有**。
`basis_kind` 三栏（＋一个结构值）：实物量（20）／文本值（1 行，记 0 条）／零证据（9）／结构值（1 行，鞋底 3 **层**）。
`unit` 列专为"层"设：**三层 ≠ 3 cm**。

## 五、来源

33 个来源组（`source_group`），三类：

1. **本库文献／照片／器物著录**：`01-evidence/literature`（E-L002／007／015／017／018／021／022／023／024／026／027／028／030／046）、`01-evidence/photos`（E-P018／023／036／046／049／056／058／065／078–081）、`01-evidence/objects`（E-M002／008）、`01-evidence/jianchuan-jinhua-branch`。
2. **`02-form` 与上游尺寸表**：`parts-schema.yaml`（shoes 槽）、`outfits/*`（legwear 槽 unresolved）、`object-dimensions-2026-12-05.yaml`（ODN-SHOE-01）。
3. **`docs/atlas-texts-r20-shoes`（库内既有轮次，git 只读取用）**：本工作树未检出该目录，本册经 `git log --all` 从历史提交只读取用，未改动其任何文件。含 `sizes.csv`（辅仁 5 件＋北服＋三峡＋沙坪）、`shoe-forms.csv`、`photo-shoes.csv`（P01–P20 逐帧观测）、`shoe-nouns.csv`（白语 31 条）、`craft-chain.csv`、`rites.csv`、`sources.csv`。凡取自该轮的，`source_id` 加 `R20:` 前缀，可一眼分辨。
4. 白语一律用《白汉词典》2022 修编本，按印刷页＋PDF 页双定位。

## 六、纪律（逐条自查见 verification.md）

只整理不新采｜不定案｜不倒推｜照片估算与文本值不互校｜同名不合并（沙坪型≠沙坪村；翘头≠船形；分头≠船形；领褂≠上衣）｜净新只计新采＝**0**｜不改任何上游表｜strict 与 publishable 恒 0｜只用 evidence_grade。

## 七、复现

```bash
cd docs/atlas-part-footwear-v1
python3 build_tables.py      # 重出四表 + report/_stats.txt
python3 render_report.py     # 出 report/index.html
python3 shoot.py             # 出 1280 / 390 双视口截图
```

## 八、与前四册的关系

- 下装册的"裤长 0／裤脚宽 0"与本册的"鞋帮高 0／鞋跟高 0"是同一种缺：**文字多、数值零**。
- 上衣册的"三滴水＝男式三件套"别名坑与本册"沙坪型≠沙坪村"同类：**同名不合并**。
- 围腰册的"银泡位置"与本册 P02 的"鞋面银泡串"可对照：**同一材质跨部件复现**，但各自计数、不互相补证。
