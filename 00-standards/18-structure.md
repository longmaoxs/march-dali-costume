# 18 · 目录结构（v1.0 · 四根轴）

> 这份规范解决一个问题：**库长大了，东西找不到，也不知道做到哪了。**
> 答案有三条：目录按出土过程编号（00–04）、后厂目录不带号（qc/archive/docs/system）、每层目录都有 README 说明。
> 三根内容轴贯穿全库：**支系（branch）· 部件（part）· 变体（variant）**，出图再加第四根**风格（style）**。

## 一、顶层

```
march-dali-costume/
├── README.md  README.en.md  CHANGELOG.md  CITATION.cff  STATUS.md
├── CONTRIBUTORS.md  GOVERNANCE.md  ROADMAP.md  SUSTAINABILITY.md
├── LICENSE  LICENSE-DATA.md  LICENSE-ASSETS.md  LICENSE-FONTS.md  TK-NOTICE.md
├── 00-00-standards/   ⓪ 制度
├── 01-01-evidence/    ① 收集证据      S1 收资料 · S2 找实拍
├── 02-form/        ② 定形制与画法   S0 边界 · S3 量 · S4 形制 · S5 画法
├── 03-plate/       ③ 产出图片      S6，按风格分系列
├── 04-package/     ④ 组装封装      S8，按风格分系列
├── qc/             质检记录（横切轴）
├── archive/        归档与发布（S9）
├── docs/           给人看的文档与图
└── system/         机器：工具、渲染器、回归
```

规矩：

1. **00–04 带号，因为它们是出土顺序**；`ls` 时天然排在前面。后厂四个不带号，因为它们不参与流程排序。
2. **号不跳、不复用。** 新增阶段只能往 04 之后加 `05-`，不能插在中间。
3. **每层目录必须有 `README.md`**（用途 / 谁写 / 规矩 / 上一站与下一站）。`system/system/tools/check_dirs.py` 扫全库，缺一份 CI 报错。

## 二、四根轴

| 轴 | 取值从哪来 | 出现在哪些层 |
|---|---|---|
| 支系 branch | `02-form/branches/<branch>.yaml` | 01 / 02 / 03 / 04 |
| 部件 part | `02-form/parts-schema.yaml` 受控词表 | 01 / 02 / 03 / 04 |
| 变体 variant | `02-form/outfits/<branch>-<variant>.yaml` | 01 / 03 / 04（02 里写在组件内部） |
| 风格 style | `02-form/styles/<style>.yaml` | 03 / 04 |

### 部件受控词表

```
头组  head 头饰 · hair 束发
上装  collar 披领 · blouse 衬衣 · longcoat 长衣 · vest 领褂
下装  trousers 裤 · leggings 绑腿
腰腹  apron 围腰 · belt 腰带飘带
足部  shoes 绣花鞋
配饰  jewelry 首饰 · bag 挎包背扇
```

地方异名（围腰／围裙／系腰）在 `02-form/glossary/aliases.yaml` 里映射到同一个 id，不许另起新 id。

### 变体：身份 × 场合，只立已确证的那几套

```
identity 身份：child 儿童 · girl 少女 · young 青年 · married 已婚 · elder 老年
occasion 场合：daily 日常 · festival 节庆 · wedding 婚礼 · mourning 丧葬 · labor 劳作 · stage 舞台/景区
```

**变体是路径单位，identity 与 occasion 是它的属性**，写在 `outfits/<branch>-<variant>.yaml`。不按 `identity×occasion` 开目录——那是 30 条空路径。甸北实际只有 6 套：`young / bride / married / elder / labor / mourning`。

`stage` 必须标 `staged: true`，景区改良装不得当原形（G1 口径）。

### 部件分不分变体：`variant_scope`

```yaml
# 02-form/components/shoes/heqing-dianbei.yaml
variant_scope: shared        # 全变体共用一套形制
```
```yaml
# 02-form/components/head/heqing-dianbei.yaml
variant_scope: per-variant
variants: {young: …, bride: …, married: …, elder: …, mourning: …}
```

`shared` 部件在统计表里只占一格，`per-variant` 才按变体展开。甸北 6 部件塌缩成约 13 格，不是 36 格。

## 三、01-evidence

```
01-01-evidence/
  README.md
  raw/<SID>/{meta.yaml,text.md,shot.png}   原文快照，链接只是索引
  literature/E-Lxxx.yaml                   文献摘录
  oral/E-Oxxx.yaml                         口述（含录音与转写）
  photos/<branch>/
    p01-back-full.jpg …                    全身/半身照：一张覆盖多个部件，只存一份
    <part>/p09-head-detail.jpg             近景照：天然属于某个部件
    E-Pxxx.yaml                            登记：parts: [head,vest] · variants: [married]
    _index-by-part.yaml                    自动生成：部件 → 照片、三视角齐否
    _index-by-variant.yaml                 自动生成：变体 → 照片、缺哪个角度
  packs/P-<date>-<branch>/                 证据包（一次审查的输入清单）
```

一张全身照同时是头饰、领褂、围腰、绣花鞋的证据，**不许复制到四个目录**；靠 `parts: [多个]` 与索引解决检索。

## 四、02-form

```
02-form/
  README.md
  parts-schema.yaml                部件槽位词表 + 场合词表 + 别名
  candidates.yaml                  待立支系（原 research/backlog）
  branches/<branch>.yaml           S0 这一支是谁
  sources/<SID>.yaml               S1 来源登记（snapshot 指回 01/raw）
  claims/<C-xxx>.yaml              S1 论断 + 独立来源数
  outfits/<branch>-<variant>.yaml  变体：穿哪些槽位、各穿哪件、是否 staged
  components/<part>/<branch>.yaml  S4 形制（含 views 三面 + variant_scope）
  components/<part>/README.md      部件规范 + 常见错法
  proportions/<branch>/index.yaml  S3 基准：H、px_per_H、身长、肩宽、腰节
  proportions/<branch>/<part>.yaml S3 分部件比值
  measure/<branch>/<part>/         S3 格网叠图
  drawing/<branch>/<part>/sketch.png   S5 骨架稿（按部件，与风格无关）
  drawing/<branch>/_body/sketch.png    S5 全身骨架（七头身打桩）
  origins/<branch>.yaml             历史渊源：claims / actors / transmission_paths
  stories/story-<branch>-<slug>.yaml 故事与变体，只作叙事材料
  styles/<style>.yaml              风格定义：纸、颜料、边缘、配色、渲染参数
  profiles/<part>-<形制>.yaml      画法参数：26 褶 / 11 齿，跨支系复用
  bases/  glossary/  subjects/  crafts/  motifs/  taxonomy/  stories/  schema/
```

判据一句话：**换风格只该动 `styles/` 与 `03-plate/<style>/`，不该动 `components/` 与 `proportions/`。** 换画风要改形制，说明形制还没抽干净。

### 历史渊源层与形制层的边界

`origins/` 记录“谁在什么材料里说这件衣服从哪里来”，把 `documented / attributed / local_tradition / hypothesis` 分开；`stories/` 保存有讲述者、记录者、变体和限制的叙事。两者可以给书稿、卡片文案、图注和研究问题提供材料，但不得充当照片、同图测量、部件裁片或四视图证据。渊源与故事文件不进入 `drawing_contract`、`proportion_tasks`、component `claims[].src` 或 gate 的 `evidence_scope`。

## 五、03-plate

```
03-plate/
  README.md
  <style>/
    README.md
    parts/<part>/<branch>-<part>[-<variant>]-<view>.png    单件图
    figure/<branch>-<variant>-<view>.jpg                   人像（多件组合）
    _wip/<part>/<branch>/                                  同风格上色迭代稿
```

- `parts/` 与 `figure/` 必须分开：**人像是“多件组合”的成品，不是某个部件的图。**
- `<view>`：`front / side / back / three_quarter`（部件四视图）；`bust / half / full / three_quarter`（人像）。
- 风格只出现在目录层；`shared` 部件不带变体词，`per-variant` 才带。
- 骨架稿不在这里：它在 `02-form/drawing/`，因为锁的是结构与比例，与上色无关。

## 六、04-package

```
04-package/
  README.md
  specs/<style>/<序号>-<branch>-<part|variant|set>.yaml   版面配方（含 branch/style）
  card/<style>/<序号>-<branch>-<part|set>.png             2160×2880
  xhs/<style>/<set>/                                      小红书成套
  book/<style>/                                           书页/图册页
  cover/                                                  封面
  assets/hero/                                            卡片预合成主图（660:718）
  registry/                                               成图登记（哪个文件进了哪张卡）
  MANIFEST.yaml                                           本批成品 + 生成命令 + sha256
```

## 七、qc / archive / docs / system

```
qc/
  README.md
  runs/<date>-<branch>/gate.yaml   每次闸门运行：输入 sha256、六闸判定、时间、执行者
  checks/<figure-id>.yaml          成图自检（rounds / gaps）
  rework.yaml                      返工台账
  errata.yaml                      内部勘误（对外仍导 ERRATA.md）
  reports/<date>-<branch>.md       人读质检报告

archive/
  README.md
  archive/releases/<version>/              发行包
  legacy/                          v0 旧图、旧 schema、旧 outputs、未过闸的图
  rejected/                        判死的图（留证，不删）

docs/
  README.md
  case/  figures/{svg,png,brand}/  preview/  design/  copy/  pilot/  postmortem/

system/
  README.md
  system/renderers/  system/tools/  system/tests/  requirements.txt  ci/
```

**质检记录是证物，不是描述**：`runs/*.yaml` 必须绑定输入 hash，改完图再补记录等于造假。`04-package` 出卡前先查 `qc/runs/` 有本次输入的通过记录，没有即拒绝出图。

## 八、STATUS.md：库做到哪了

根目录 `STATUS.md` 由 `system/system/tools/status.py` 生成，三张表：

| 表 | 行 × 列 | 回答 |
|---|---|---|
| 一 · 支系总览 | 支系 × 变体 | 这一支做了几套，哪套还空 |
| 二 · 产出进度 | 支系 × 变体 × 部件 × 七段 | 每格做到形制/比例/骨架/出图/质检/版式的哪一步 |
| 三 · 证据视角 | 支系 × 变体 × 部件 × 三视角 | 缺哪个角度 |

图例：`·` 未开始 ／ `…` 进行中 ／ `✓` 完成 ／ `✘` 卡闸 ／ `—` 不适用或 `absent`。

状态**由文件事实推导**，不许手填：证据看 `_index-by-*.yaml`、形制看 `components/`、比例看 `proportions/`、骨架看 `drawing/`、出图看 `03-plate/`、质检看 `qc/checks/`、版式看 `04-package/card/`。手填的状态一定会腐烂。

README 顶部只嵌**按支系聚合的一行**，数字由 `docgen` 从 STATUS.md 生成，不手抄。

## 九、迁移顺序（可回滚）

1. 建空壳 + 每层 README。
2. `00-standards/ → 00-00-standards/`、`01-evidence/ → 01-01-evidence/`、`02-form/* → 02-form/`。
3. `out/ → 03-plate/ + 04-package/`，规格与卡面按风格分目录。
4. `system/tools/system/tests/renderers → system/`、`checks/errata → qc/`、`archive/releases/archive → archive/`。
5. 全库路径改写 → `smoke.sh`、`validate.py`、重出卡面 → 提交。

每步单独提交，任一步闸不过就回滚该步。

## 十、已知的待办（不在结构迁移范围）

1. `proportions/<branch>.yaml` 拆成 `index.yaml + <part>.yaml`（现在仍是单文件混合）。
2. `components/*.yaml` 补 `variant_scope` 与 `variants:`（现在只有 head 有 `views`）。
3. `outfits/*.yaml` 补 `identity` / `occasion` 字段。
4. ~~`E-Pxxx.yaml` 补 `parts:` / `variants:` 多值字段，并生成两份索引。~~ 已完成（v0.9.2：字段扩到十项，`photos.py` 生成两份索引）。
5. `claims/` 独立目录与索引（现在内嵌 components）。
6. ~~`qc/runs/` 自动留档：`gate.py` 落盘而不是只打印。~~ 已完成（v0.9.1：`gate.py`/`build.py` 落 JSON，绑定输入 hash）。
7. `system/tools/status.py`、`system/tools/check_dirs.py`、`system/tools/docgen.py` 三个生成器。
8. LICENSE 在根目录已有，卡面 `img alt` 仍为空。
