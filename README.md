![march-dali-costume · 大理白族服饰图鉴](assets/brand/logo-lockup.png)

# march-dali-costume

**大理白族服饰图鉴 · Dali Bai Costume Atlas** — 一个以证据为基础的白族服饰资料库。

> march：三月，也是「启程／行进」。这是 march 项目族里第一个服饰专项：把「哪个村的白族女子，什么年纪，什么场合，从头到脚穿什么」一条一条记下来，每条都注明出处与年代。

## 六个支系，六种戴法

同样是白头巾、盘辫、帽花，换一个村就换一副样子——**鹤庆有甸南与甸北之分，剑川一县之内新娘、婚后、老年三档也不同**。这六张是 v0 已出的成品（新娘档）：

![六个支系的新娘头饰对照](docs/figures/branches-wall.png)

排布：周城（喜洲）满月帕花冠 · 剑川三河叠帕 · 鹤庆甸南盘盘帽 ／ 洱源凤羽凤凰帽 · 大理海东鼓钉帽 · 云龙山地黑布帕。

## 已经跑通的两条支系（v1 样板）

不是样板间的效果图，是全链路走完的产物：甸北从零建档（原句→部件→新绘→出卡），甸南补上装群后复用同一模板。两张卡由 `renderers/cards/build.py` 依 spec 生成，文字块取自部件 claims，卡脚落依据。

![鹤庆·甸北：蓝天白云一点红](assets/plates/cards-v1/07-heqing-dianbei.png)

![鹤庆·甸南：一顶帽隔开姑娘与媳妇](assets/plates/cards-v1/08-heqing-diannan.png)

```bash
.venv/bin/python renderers/cards/build.py renderers/cards/specs/07-heqing-dianbei.yaml
```

过程记录（含偏差与踩坑）：`docs/pilot/2026-11-30-heqing.md`。

## 这个库在做什么

**证据 → 数据 → 母版 → 输出，四段一条链。**

![图例 02：一条断言要走完的路](docs/figures/legend-pipeline.svg)

不是作品集：小红书图文、系列专辑、图书、视频、动画，都只是这套数据的输出形式；换的是版式，不是形制。

## 一张卡怎么读

![图例 01：怎么读一张卡](docs/figures/png/legend-card.png)

## 目录里的状态怎么读

`verified` 可出图（≥2 份独立来源 + 实拍对照）；`reviewed` 有一处待核；`draft` 缺第二份证据，暂不出图；`index` 只登记，不硬画。

![图例 03：支系状态与证据等级](docs/figures/legend-status.svg)

## 三条硬原则

1. **先有证据才准画。** 一个母版对应一个证据包（`evidence/packs/`），形制证据 ≥2 份独立来源才可 `verified`。
2. **形制不带时间就是错的。** 每条记录必须写 `era`：观测时间与流行时段。
3. **AI 辅助复原图不得冒充实物照片。** 一律标 `ai_assisted: true` 与「非实物照片」。

## 现状（v0.3.0 · 2026-11-30）

| 层 | 已有 |
|---|---|
| 支系 | 35 条：L1 2（含州外附录）、L2 6、L3 27。`verified` 4（周城、甸南、凤羽、甸北）、`reviewed` 9、`draft` 6、`index` 16 |
| 部件 | 27 条：头饰 13、上装/下装/围腰/银饰 14（鹤庆两支系已按文献逐条带原句） |
| 套装 | 16 条：含甸北新娘/婚后/劳作/丧葬四档、九河未婚档 |
| 证据 | 来源 13、文献 12（E-L002/E-L003 原句已补）、实拍 7（外链，不入库分发）、证据包 7（全部过 G1 闸门） |
| 中间层 | 风格 1（19C 博物水彩）、base 1（`superseded`）、v0 成品卡 6、v1 数据驱动卡 2、头饰特写 10 |
| 输出 | 版式 2（v0 手拼 / v1 spec 驱动）、平台规格 1、发布台账 1 |

未闭合四处：**剑川新娘口径混用**（`errata.yaml` `status: open`）、**甸南 v1 主图仍用 v0 侧脸、待重绘正面**、**甸北白狗牙边齿形待实拍核对**、**字体未换思源宋体**。

## 快速导航

| 你想找 | 去哪 |
|---|---|
| 生产规范（证据/绘制/审核/输出/伦理） | `standards/`（12 篇 + 3 张 checklist） |
| 文献、实拍、馆藏、口述、证据包 | `evidence/` |
| 支系、部件、套装、术语、年代 | `data/core/` |
| 母版与风格 | `data/core/bases/`、`data/core/styles/` |
| 版式与平台规格 | `data/outputs/` |
| 发布台账与勘误 | `releases/`、`data/core/errata.yaml` |
| 设计过程（v1–v7） | `docs/design/` |
| 候选支系与待办 | `research/backlog.yaml` |
| 标志与图例 | `assets/brand/`、`docs/figures/` |

## 校验

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python tools/validate.py
.venv/bin/python tools/gate.py evidence/packs/P-2026-1201-heqing-dianbei
```

CI：`.github/workflows/validate.yml`，每次 PR 都跑这两条。

## 许可

代码 MIT｜数据 CC BY 4.0｜图像 CC BY-NC-SA 4.0（AI 图强制标注）｜字体与品牌标识保留权利。详见 `LICENSE*`、`TK-NOTICE.md`。

## 引用

见 `CITATION.cff`；按版本引用，例如 `march-dali-costume v0.2.0`。
