<p align="center">
  <img src="assets/readme/hero.svg" width="100%" alt="march-dali-costume · 大理白族服饰图鉴：35 条支系，按证据档位逐一查证。把哪个村、什么年纪、什么场合、从头到脚穿什么一条条记下，每条注明出处。">
</p>

<p align="center"><sub>图打不开？README 用仓库相对路径，GitHub 上正常显示；离线预览见 <a href="docs/preview/README.html">docs/preview/README.html</a>。</sub></p>

## 先看图

### 35 条支系，27 个落点

全州 12 县市 ＋ 州外三支，一次看全。底色＝县级白族人口占比，圆点颜色＝证据档位（A 可写 / B 缺证据 / C 只有坐标）。

![大理白族服饰支系图](docs/figures/png/branches-map-web.png)

[矢量可读版](docs/figures/branches-map.html) ／ [印刷版 3000×4000](docs/figures/png/branches-map.png) ／ [逐条文字依据](docs/branches-report.md)

<details>
<summary>图版说明：坐标怎么校验，哪三处标签仍有偏移</summary>

图版 v3.3（2026-12-02）。实心圆＝有村点的支系（坐标取 OSM 地名节点，27 点已逐一校验落在所属县界内）；空心圆＝县域级待考（只有县名、没有村点，即 22–24）；虚线圆＝州外三支（丽江九河 / 怒江兰坪 / 保山阿石寨）；浅灰底＝邻县（玉龙、永胜、兰坪、隆阳），只为交代方位。标签按「必须落在所属县境内」逐条校验（`system/tools/branches_map.py --check-labels`）：24 条州内标签中 21 条完全入界，上关·双廊、银桥·湾桥·凤仪、六合·中江 三处为最小偏移，待下一版换引线或缩排方案。

</details>

### 六个支系，六种戴法

同样是白头巾、盘辫、帽花，换一个村就换一副样子。这六张是 v0 已出的成品（新娘档）；鹤庆一县有甸南与甸北之分，剑川一县之内新娘、婚后、老年三档也不同。

![六个支系的新娘头饰对照](docs/figures/branches-wall.png)

排布：周城（喜洲）满月帕花冠 · 剑川三河叠帕 · 鹤庆甸南盘盘帽 ／ 洱源凤羽凤凰帽 · 大理海东鼓钉帽 · 云龙山地黑布帕。

### 两张流程试跑卡（v1 暂时打回）

甸北从零建档，甸南补上装群后复用同一模板：流程通了，画面不通——两张卡都缺多角度实拍支撑，已按 `00-standards/12-photo-first.md` 打回 `draft`，等实拍重绘。

<p align="center">
  <img src="04-package/card/watercolor/07-heqing-dianbei.png" width="48%" alt="鹤庆·甸北 新娘头饰卡（draft）：蓝天白云一点红">
  <img src="04-package/card/watercolor/08-heqing-diannan.png" width="48%" alt="鹤庆·甸南 新娘头饰卡（draft）：一顶帽隔开姑娘与媳妇">
</p>

<details>
<summary>怎么重出这两张卡</summary>

```bash
.venv/bin/python system/renderers/cards/build.py 04-package/specs/watercolor/07-heqing-dianbei.yaml
```

过程记录（含偏差与踩坑、以及为什么会画错）：`docs/pilot/2026-11-30-heqing.md`。

</details>

## 这是什么

**march-dali-costume（大理白族服饰图鉴）** 是一个以证据为基础的白族服饰资料库。它只回答一个问题：哪个村的白族女子，什么年纪、什么场合，从头到脚穿什么——一条一条记下来，每条注明出处与年代。

> **身份先说清：省级非遗，不是国家级。** 白族服饰于 2017 年 6 月由云南省人民政府公布，列入第四批省级非物质文化遗产代表性项目名录（云政发〔2017〕33 号，序号 128，类别「民俗」；属地大理州，保护责任单位大理州非物质文化遗产保护中心）。云南入选国家级非遗名录的少数民族服饰只有「苗族服饰（昌宁）」「彝族服饰」两项。
> 本库以省级名录的「白族服饰（大理州）」为上位概念，向下拆成 **35 条支系**；支系划分是本库的工作粒度，不是官方分类。
> 来源：[云政发〔2017〕33 号](https://www.yn.gov.cn/zwgk/zcwj/yzf/201706/t20170608_143103.html) · [云南省非遗保护中心 · 第四批省级名录](https://www.ynich.cn/news/new/2431.html) · [云南省 2019 年新闻发布会（国家级仅苗族、彝族服饰）](https://www.yn.gov.cn/ynxwfbt/html/2019/shengzhengfuxinwenbanfabuhui_0215/468_2.html) · [大理州文旅局《穿在身上的"风花雪月"》](https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886790038327296/content_1968886790038327296.html)

march＝三月，也是「启程／行进」；这是 march 项目族的第一个服饰专项。**不是作品集**：小红书图文、系列专辑、图书、视频、动画都只是这套数据的输出形式——换的是版式，不是形制。图没过自检，就不进版式。

## 方法：证据不到，笔不下

1. **证据不到，笔不下。** 一个母版对应一个证据包（`01-evidence/packs/`），形制证据 ≥2 份独立来源才可 `verified`；文献只定「有哪些件」，照片才定「长成什么样」。详见 `00-standards/12-photo-first.md`。
2. **照片分三层准入。** `single_set` 要求同人同套正/侧/背齐全；`composite_verified` 允许同支系、同年龄档、同核心变体、同场合的不同人物照片组成代表性证据集；`partial_visible` 只画照片锚定的局部。三层都不能补未见视角，完整四视图仍须四个真实锚点（`00-standards/12-photo-first.md`）。
3. **先分层，再量。** 测量之前先读片分层（正面到底是「整面 / 一圈边 / 一条线」），再矫正、再按同图头宽量比值，过 G1.6 比例闸；尺寸不交给形容词。
4. **四面画。** 主件必须出正/侧/背/斜侧**四张**（肩头胸像，斜侧加长到腰）：前三张是证据，斜侧是输出张；缺一张 `G1.8 BLOCKED`（`00-standards/16`）。
5. **画完必须自检，不过返工。** 视角可见性＋成图复量比例＋计数＋画风，四项过 G1.7 才准进版（`00-standards/14`）。
6. **先画人、后排版。** 版式只排列已被检查过的图，不用排版遮掩画面错误。
7. **AI 辅助复原图不得冒充实物照片。** 一律标 `ai_assisted: true` 与「非实物照片」；形制不带 `era` 即为错。

全流程八段 S0–S9 与六道闸，见 [`00-standards/PIPELINE.md`](00-standards/PIPELINE.md)。

![证据 → 数据 → 母版 → 输出，以及 G0–G6 闸门](docs/figures/png/pipeline-v1.png)

## 结构：五段出土，四根轴

目录按**出土顺序**编号，`ls` 一眼看出先后；后台四个不带号，因为它们不参与流程排序。**每个目录里都有一份 `README.md`，写清用途、谁写、规矩、上一站与下一站。**

```
00-standards/   ⓪ 制度     规范、闸门、清单、模板、命名与 ID
01-evidence/    ① 收证据   S1 收资料 · S2 找实拍（原文快照、原图、口述、证据包）
02-form/        ② 定形制    S0 边界 · S1b 渊源/故事 · S3 比例 · S4 形制 · S5 画法
03-plate/       ③ 出图      S6，按风格分系列：<风格>/parts/<部件>/ 与 <风格>/figure/，各含 full/ 与 thumb/
04-package/     ④ 组装      S8，按风格分系列：specs / card / xhs / book / cover
qc/             质检记录    rules（闸门阈值）· runs（闸门运行）· checks（成图自检）· errata
archive/        归档发布    releases（发行包）· legacy（旧版与未过闸）· rejected（判死留证）
docs/           文档与图    case / figures / preview / design / copy
system/         机器        renderers（出卡）· tools（闸门校验状态表）· tests（回归）
data/           CSV 出口    branches / coverage / evidence（由 system/tools/index.py 生成）
```

四根轴贯穿全库：**支系 × 部件 × 变体 × 风格**。

| 轴 | 从哪来 | 用在哪 |
|---|---|---|
| 支系 | `02-form/branches/` | 全部四段 |
| 部件 | `02-form/parts-schema.yaml`（14 槽位：头饰、束发、衬衣、长衣、领褂、围腰、腰带、裤、绑腿、鞋、银饰…） | 01 近景照 / 02 形制比例 / 03 单件图 |
| 变体 | `02-form/outfits/<支系>/<变体>.yaml`（身份 × 场合：少女/新娘/已婚/劳作/丧葬） | 02 组合 / 03 人像 / 04 整套卡 |
| 风格 | `02-form/styles/` | 03 与 04 的系列目录 |

**支系认定到哪一步**：先看 [`docs/branches-report.md`](docs/branches-report.md)（35 条支系：位置、人口、白族占比、生计、形制分档，2026-12-02）；分组与推进顺序看 [`docs/branches-groups.md`](docs/branches-groups.md)（坝区/山区二分 → G1–G7 七个地理单元 → P1–P5 五个证据批次）；分布图见 [`docs/figures/branches-map.html`](docs/figures/branches-map.html)。

**证据全不全**，看 [`docs/coverage-matrix.md`](docs/coverage-matrix.md)（十二个轴：支系×部件×场合×年龄×性别×变体×视角×景别×穿着状态×年代×地域层级×反证；`python system/tools/matrix.py --csv` 出体检单）。下一步做什么见 [`docs/ROADMAP.md`](docs/ROADMAP.md)；全库入口见 [`INDEX.md`](INDEX.md)；可下载的结构化数据见 [`data/`](data/)；逐目录细则与 `variant_scope` 口径见 [`00-standards/18-structure.md`](00-standards/18-structure.md)。

## 一条支系走完 S0–S9：鹤庆·甸北 头饰

这是走完全流程的样板，后面每条支系照这条路抄。完整记录（每段的产出、数值、闸门判定、踩过的坑）见 [`docs/case/2026-12-01-heqing-dianbei-head.md`](docs/case/2026-12-01-heqing-dianbei-head.md)。

![从三面实拍到四视图](docs/figures/png/case-dianbei-head-board.png)

<details>
<summary>九段产出与闸门判定（点开看）</summary>

| 段 | 甸北这一支交出的东西 | 闸 |
|---|---|---|
| S0 定边界 | `branches/heqing-dianbei.yaml`：草海镇／板桥，与甸南以积德村沙河堤为界 | — |
| S1 收资料 | `S014` 口述＋`S004` 期刊＋`S015/S016` 组照；结构写成 `claims` | G2 双来源 |
| S2 找实拍 | `E-P012/E-P013` 正面、`E-P009/E-P011` 背面；`E-P010` 是卸下平放器物的侧视，不计穿戴侧面 | 旧版曾 **PASS**；按三层准入的新口径为 **G1.5 BLOCKED** |
| S3 读片与测量 | `P-heqing-dianbei-girl`：蓝弧 1.50H、箍宽 1.05H、箍高 0.30H、齿 0.02H；格网叠图存档 | **G1.6 PASS** |
| S4 定形制 | `components/head/head-heqing-dianbei.yaml`：立式折扇冠，非缠头巾；含 `views` 三面 | 形制审 |
| S5 定画法 | 骨架稿（代码保比例）＋物理关系句「扇面大面朝背后，正面只见外缘一圈」 | — |
| S6 出图 | 正／侧／背／斜侧四张 900×1200；斜侧加长到腰为输出张 | **G1.8 PASS** |
| S7 成图自检 | `checks` 13 轮：视角错 2 轮、比例错 9 轮、第 13 轮 pass | **G1.7 PASS** |
| S8 版式组装 | `04-package/specs/watercolor/07` → 07 卡（左全身、右 2×2 四视图、下四段文案可溯源） | G3 出处 |
| S9 归档发布 | CHANGELOG、`errata` 13 条；**LICENSE 与 alt 文本仍缺** | — |

三句中肯话：闸门有反向测试、能真拦住人；错误全部留档（13 轮＋13 条勘误）；`pass_with_gap` 如实标了「头饰仍偏大 1.3–1.4 倍」。

</details>

## 现在做到哪了（v0.9.3 · 2026-12-02）

| 层 | 已有 |
|---|---|
| 支系 | 35 条：L1 2（含州外附录）、L2 6、L3 27。`verified` 4（周城、甸南、凤羽、甸北）、`reviewed` 9、`draft` 6、`index` 16 |
| 部件 | 27 条：头饰 13、上装/下装/围腰/银饰 14（鹤庆两支系已按文献逐条带原句） |
| 套装（变体） | 17 条 canonical 套装：含甸北 girl/bride/married/labor/funeral 五档、九河未婚档；比例任务与绘图合同不计入套装数 |
| 证据 | 来源 33、文献证据 26、**登记照片 81**（三支系 35：甸北 21、甸南 4、周城 10；三支可分发均为 0）、证据包 7 |
| 出图（`03-plate/watercolor`） | 甸北头饰四视图 4 张＋人像 2 张；其余支系空 |
| 组装（`04-package/watercolor`） | 卡面 2（07 `reviewed`／08 `draft`）、版式 2、封面 1 |
| 质检（`qc`） | 自检 1 份（13 轮）、勘误 13 条、闸门运行记录已自动落盘（`qc/runs/`） |

**v0.9.3 的关键变化：证据分两条腿走路。** 出远门拍摄成本高，改为「**网上先找干净图、田野只补网上没有的**」——方法、许可两档、检索命令与首批台账见 [`docs/ONLINE-SOURCING.md`](docs/ONLINE-SOURCING.md)。首批 11 张已入库（`01-evidence/photos/dali-yunnan/`，`w01`–`w11`），一次补齐了原先根本没有格子的地方：未穿戴人台（ghost 全身）、老年、已婚、男装、鞋、扎染面料、1963 年年代照。

代价也说清楚：**这批图定不了支系**（最细只到「Yunnan」），所以全部落州域通用层 `dali-yunnan`，不许冒充甸北；而 **甸北 12 张全是公众号转引，可分发证据是 0 张**——出书线卡在这里，只能自己拍。

**未闭合**：甸南已以 `composite_verified` 通过 **G1.5**（年轻新娘头饰正/侧合成），周城已以 `partial_visible` 通过（新娘正面局部）；甸北仍因平放器物不能充当穿戴侧面而 **G1.5 BLOCKED**。三支都未过 **G1.6**（甸南仅有 9 个物件内尺寸比）、**G1.5b** 与完整四视图 **G1.8**，整装出版图仍为 0。另有**剑川新娘口径混用**、**甸北「白蝴蝶」与「六银簪」是否同物待田野**、**字体未换思源宋体**。

<details>
<summary>按支系的自动进度表（system/tools/status.py 生成，不手抄）</summary>

<!-- STATUS:BEGIN -->
| 支系 | 部件 | 变体 | 已出图 | 质检过 | 版式 |
|---|---|---|---|---|---|
| binchuan | 1 | 1 | 0 | 0 | 0 |
| dali-haidong | 1 | 1 | 0 | 0 | 0 |
| dali-zhoucheng | 1 | 1 | 0 | 0 | 0 |
| eryuan-fengyu | 1 | 1 | 0 | 0 | 0 |
| eryuan-laping | 1 | 1 | 0 | 0 | 0 |
| eryuan-xishan-qiaohou | 1 | 1 | 0 | 0 | 0 |
| heqing-dianbei | 9 | 5 | 1 | 1 | 1 |
| heqing-diannan | 7 | 1 | 0 | 0 | 1 |
| jianchuan-jinhua | 1 | 1 | 0 | 0 | 0 |
| jianchuan-sanhe | 1 | 1 | 0 | 0 | 0 |
| lijiang-jiuhe | 1 | 1 | 0 | 0 | 0 |
| yunlong-guanping | 1 | 1 | 0 | 0 | 0 |
| yunlong-heibupa | 1 | 1 | 0 | 0 | 0 |

完整分部件进度见 [`STATUS.md`](STATUS.md) · 由 `system/tools/status.py` 生成
<!-- STATUS:END -->

</details>

## 怎么读一张图、一个状态

![图例 01：怎么读一张卡](docs/figures/png/legend-card.png)

![图例 03：支系状态与证据等级](docs/figures/legend-status.svg)

`verified` 可出图（≥2 份独立来源 + 实拍对照）；`reviewed` 有一处待核；`draft` 缺第二份证据，暂不出图；`index` 只登记，不硬画。

## 本地校验

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python system/tools/validate.py
.venv/bin/python system/tools/gate.py 01-evidence/packs/P-2026-1201-heqing-dianbei
```

CI：`.github/workflows/validate.yml`，每次 PR 都跑这两条。

## 导航

<details>
<summary>目录、规范、数据与参与方式（点开看全表）</summary>

| 你想找 | 去哪 |
|---|---|
| 总流程与闸门 | `00-standards/PIPELINE.md`（八段 + 六闸），图见 `docs/figures/png/pipeline-v1.png` |
| 存储、目录与命名（含设计/扩展性/架构优化） | `00-standards/17-storage.md` |
| 生产规范（证据/绘制/审核/输出/伦理） | `00-standards/` |
| 文献原文快照（不只链接） | `01-evidence/raw/<来源ID>/`（`meta.yaml`＋`text.md`） |
| 文献、实拍原图、馆藏、口述、证据包 | `01-evidence/`（原图在 `01-evidence/photos/<支系>/<部件>/`） |
| 支系、历史渊源、故事、部件形制、套装变体、比例、骨架 | `02-form/`（渊源与故事只作叙事，不作形制依据） |
| 历史渊源、人物、传播路径与研究假设 | `02-form/origins/`（固定 `supports_form: false`） |
| 地方故事、礼俗由来和媒体转述 | `02-form/stories/`（保留变体与讲述限制） |
| 母版与风格 | `02-form/bases/`、`02-form/styles/` |
| 目录结构与四根轴 | `00-standards/18-structure.md` |
| **出图成品（单件四视图／人像）** | **`03-plate/<风格>/{parts/<部件>,figure}/`**：只由脚本写，不许手改 |
| **组装成品（卡面／成套图文／书页）** | **`04-package/<风格>/{card,xhs,book}/`** |
| 进度总表（做到哪一步） | `STATUS.md`，由 `system/tools/status.py` 生成 |
| 总索引（谁能点进去） | [`INDEX.md`](INDEX.md) |
| 许可矩阵与引用 | [`docs/licensing.md`](docs/licensing.md)、`CITATION.cff` |
| 参与方式 | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| 外部对标 | [`docs/benchmark.md`](docs/benchmark.md) |
| 实拍扩量方案 | [`docs/PLAN-evidence-expansion.md`](docs/PLAN-evidence-expansion.md) |
| 田野拍摄任务书 | [`docs/fieldwork/`](docs/fieldwork/) |
| 质检记录（闸门与自检） | `qc/runs/`、`qc/checks/` |
| 版式配方 | `04-package/specs/<风格>/` |
| 发布台账与勘误 | `archive/releases/`、`qc/errata.yaml` |
| 设计过程（v1–v7） | `docs/design/` |
| 候选支系与待办 | `02-form/candidates.yaml` |
| 标志与图例 | `docs/figures/brand/`、`docs/figures/` |
| 实拍先行硬规 | `00-standards/12-photo-first.md` |
| P1 六支全量证据清单 | [`docs/p1-full-inventory-2026-12-03.md`](docs/p1-full-inventory-2026-12-03.md) |

</details>

## 许可

代码 MIT｜数据 CC BY 4.0｜图像 CC BY-NC-SA 4.0（AI 图强制标注）｜字体与品牌标识保留权利。详见 `LICENSE*`、`TK-NOTICE.md`。

## 引用

见 `CITATION.cff`；按版本引用，例如 `march-dali-costume v0.2.0`。
