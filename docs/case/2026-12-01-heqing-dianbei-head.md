# 实例 01 · 鹤庆·甸北 头饰：一条支系走完 S0–S9

> 日期：2026-12-01 ｜ 对象：`head-heqing-dianbei`（甸北折扇包头）｜ 流程：`00-standards/PIPELINE.md`
> 图片打不开时改看自带内嵌图的 [`2026-12-01-heqing-dianbei-head.html`](2026-12-01-heqing-dianbei-head.html)。
> 用途：这是**流程样板**。后面每一条支系的头饰都照这条路走，产出物路径与闸门判定照这份对。

![从三面实拍到四视图](../figures/png/case-dianbei-head-board.png)

---

## 总表：八段各交出什么

| 段 | 做了什么 | 产出（可点） | 判定 |
|---|---|---|---|
| S0 | 定边界：谁算甸北 | `02-form/branches/heqing-dianbei.yaml` | 建档 |
| S1 | 收资料：文献＋口述＋原文 | `02-form/sources/S014`…`S016`、`S004`；`components/head/head-heqing-dianbei.yaml` 的 `claims` | G2 双来源 → `verified` |
| S2 | 找实拍：正/侧/背三面 | `01-evidence/photos/E-P009`（背）、`E-P010`（侧·器物）、`E-P012`/`E-P013`（正） | **G1.5 PASS** |
| S3 | 读片＋矫正＋量比值 | `02-form/proportions/P-heqing-dianbei-girl.yaml`＋`02-form/measure/heqing-dianbei/*.png` | **G1.6 PASS** |
| S4 | 定形制 | `02-form/components/head/head-heqing-dianbei.yaml`（含 `views` 三面） | 形制审通过 |
| S5 | 定画法（参数化） | `02-form/drawing/_legacy/heqing-dianbei-front.png`＋`drawing_params` | 参数可核 |
| S6 | 出图：四视图 | `03-plate/watercolor/parts/head/full/heqing-dianbei-head-girl-{front,side,back,three-quarter}.png` | **G1.8 PASS** |
| S7 | 成图自检 | `qc/checks/fig-heqing-dianbei-card-v1.yaml`（13 轮） | **G1.7 PASS（pass_with_gap）** |
| S8 | 版式组装 | `04-package/specs/watercolor/07-heqing-dianbei.yaml` → `04-package/card/watercolor/07-heqing-dianbei.png` | G3 出处审 |
| S9 | 归档发布 | `CHANGELOG.md` 0.8.0、`errata.yaml` 13 条 | 进行中（缺 LICENSE／alt 文本） |

---

## S0 定边界

**动作**：先把「谁算甸北」写死，再谈穿戴。甸北与甸南只隔一道沙河堤，边界不定死，部件必然串支系。

**产出**：`02-form/branches/heqing-dianbei.yaml`

| 字段 | 值 |
|---|---|
| id / level | `heqing-dianbei` / L3（父级 `heqing`，组 `bazi-eryuan-heqing`） |
| 地名 | 鹤庆县 草海镇／板桥一带（坝子北），三面环山、漾弓江横穿，与甸南以积德村沙河堤为界 |
| 人群 | 女子（+ 男子，另档） |
| 状态 | `verified`，confidence A |

**遗留开放问题**（4 条，写进 `open_questions`，不许在画里瞎猜）：24 纵子是编结还是缝缀、365 圈起止点、狗牙边宽度、黑帕／白头巾／圆帽三者的并行年代。

---

## S1 收资料（含原文）

**动作**：文献只回答「有哪些件」，不回答「长什么样」。每条摘录都落成一条 `claim`，带出处 ID。

**产出**：

| 来源 | 类型 | 级 | 用在哪 |
|---|---|---|---|
| `S014` | 微信公众号《"蓝天白云一点红"——藏在鹤庆甸北白族头饰中的美学智慧》，口述对象：草海镇太平村手艺人董塘秀 | B | 结构、工艺、六簪、垂穗（E-P009–P011） |
| `S004` | 期刊《鹤庆甸南与甸北白族服饰的差异》 | B | 支系差异、婚后改黑长帕 |
| `S015` | 图虫·甸北组照 | C | 正面全身、上装、围腰（E-P012–P014） |
| `S016` | 图虫·甸北组照 | C | 新娘档配饰 |

**形制断言（`claims` 节选）**：`head.form.type＝立式折扇头冠（非缠头巾）`、`head.form.edge＝白连续锯齿镶边`、`head.form.band＝红毛线宽箍`、`head.form.pins＝6 枚银花簪坠粉蓝珠`、`head.form.tassel＝右侧红毛穗`、`head.era＝1980s 素黑 → 近二十年蓝白红 → 2020s 圆帽`。

**闸门**：G2 —— 结构类断言有 S014（口述＋实物照）与 S004（期刊）两条独立来源，才允许 `verified`。

---

## S2 找实拍：三面必须齐

**动作**：按 G1.5 找齐正面／侧面／背面，另加关键件近景；原图不裁、单独归档。

| 视角 | 证据 | 图 | 能定什么 |
|---|---|---|---|
| 正面 | `E-P012`、`E-P013` | `p05-head-detail.jpg`、`p06-head-detail.jpg` | 正面只有「蓝弧外缘＋细白齿线＋红箍」三层，无扇面大面 |
| 侧面 | `E-P010` | `p02-object-side.jpg`（器物平放侧俯） | 蓝板厚度、红箍环的走向、齿线位置 |
| 背面 | `E-P009`、`E-P011` | `p01-back-worn.jpg`、`p03-back-worn2.jpg` | 整面粉褶圆盘、白齿、六银簪、右垂穗 |
| 斜侧 | `E-P014` | `p04-front-seated.jpg` | 3/4 角下蓝弧如何从头顶转过去 |

**G1.5 判定：PASS**（三面齐全，含近景）。**限制（必须写明）**：甸北没有「真人纯侧面佩戴照」，侧面是靠器物侧视图＋正面照推演的，已在 `checks.views.side.note` 登记。**这条限制不是免责，是待办**——补拍后要重画侧面。

---

## S3 读片与测量

**动作分三步，顺序不能换**：

1. **分层读片**：正面先认清有哪几层 —— 外圈宽蓝弧 / 极细白锯齿线 / 厚红箍，再取点。这一步不做，就会拿错对象去量。
2. **矫正**：正面对正、去透视倾斜；量头宽取「两耳外缘」，全表只用这一个 H。
3. **量比值**：格网叠图逐点取数，写成比值区间。

**产出**：`02-form/proportions/P-heqing-dianbei-girl.yaml`

| 量项 | 比值 | 允差 | 依据 |
|---|---|---|---|
| 正面蓝弧外缘总宽 | **1.50 H** | 1.40–1.60 | E-P012/E-P013（180px / 120px） |
| 红箍横向宽 | **1.05 H** | 1.00–1.10 | E-P012（127/120） |
| 蓝弧露出厚度 | **0.21 H** | 0.18–0.24 | E-P012 |
| 红箍高 | **0.30 H** | — | E-P009 |
| 白齿线 | **0.02 H** | — | E-P010 逐齿点 |
| 背面扇盘直径 | **1.16 H** | — | E-P009（与正面 1.50 差异记 open） |
| 垂穗长 | **0.41 H** | — | E-P009 |
| 全身 | 7.3 头长 | — | E-P012 |

**`drawing_params`（落笔前抄在稿旁）**：可见褶 26、齿 11、簪 6、穗挂 0.41 H。
**正面铁律**（写进表里，防止再犯）：只画「蓝弧外缘 1.5H ＋ 细白锯齿线 ＋ 宽红箍」，**不得画扇面大面，也不得只画一条细边**。

**曾踩的坑（保留在 `proxy_error`）**：早期用「红箍宽」代头宽，箍宽恰约 1.05 H，导致所有比值被系统性压低约 15%，据此画成「正面只有一条细边」。

---

## S4 定形制

**产出**：`02-form/components/head/head-heqing-dianbei.yaml`

```
type: 立式折扇头冠——不是缠头巾，是深蓝布折密褶后在脑后立起的扇面
fan:   深蓝布竖褶展开成半圆～整圆扇面，脑后、后倾约 20°
edge:  下缘白连续锯齿（W 形），齿尖朝下
band:  红毛线一圈圈绕成的宽箍，压前额发际线，高度≈扇径 1/5
pins:  箍上一排银花簪，实拍 6 枚，各坠粉蓝小珠
tassel: 右侧一束红毛穗，长过耳
hair:  中分、编两股盘顶插小梳
views: 正面＝蓝弧外缘＋白齿＋红箍；侧面＝蓝板窄边＋红箍侧影；背面＝整面粉褶圆盘＋六簪＋垂穗
```

**变体（同一形制的不同档，不是另起一顶）**：未婚／新娘（配色更鲜＋胸前银链）／婚后（黑长帕）／劳作（白头巾）／丧葬（红绳改绿绳，文献无照，`inferred`）／2020s（改造圆帽）。

**形制审要点**：每条结构都能指回某张照片的某个位置；指不出来的进 `open_questions`。甸北最后留 4 条未决，不硬画。

---

## S5 定画法（参数化，不定风格）

**产出**：`02-form/drawing/_legacy/heqing-dianbei-front.png`（`system/tools/sketch.py` 按比例表画，比例由代码保证，不靠手估）

**三条写法（已验证有效）**：

1. **尺寸不交给形容词**。写「蓝弧 1.5H、箍高 0.3H」，不写「小一点、像小折扇」。实测：形容词控制连续 5 版失效，主件稳定放大 1.3–1.8 倍。
2. **物理关系句 ＋ 反例**。甸北的钥匙句是：*「扇面大面朝她背后、背对镜头，因此正面只能看到它外缘的一圈布。」* 反例同时给：*「不是整面粉褶圆盘，也不是一条细边。」*
3. **参考图按视角分工**。正面只喂正面照，背面照绝不喂给正面 —— 喂错必把圆盘搬到正面（第 1 轮就是这么错的）。

风格（水彩／写实／线描）只是最后套的皮，换风格不改参数。

---

## S6 出图：四视图

**产出**：

| 张 | 文件 | 作用 |
|---|---|---|
| 正面 | `heads/heqing-dianbei-front.png` | 证据：三层结构 |
| 侧面 | `heads/heqing-dianbei-side.png` | 证据：蓝板只剩「红箍外缘一圈窄蓝边」 |
| 背面 | `heads/heqing-dianbei-back.png` | 证据：整面圆盘＋六簪＋垂穗 |
| 斜侧 | `heads/heqing-dianbei-three-quarter.png` | **输出**：加长到腰，肩头＋上臂 |

四张统一 900×1200、肩头胸像。

**侧面这一张的写法（四张里最容易错）**：*「板的正反两面朝向左右两侧，不朝镜头，所以蓝色只出现耳后一条两指宽的竖边」*；脸必须是单只眼楔形侧影，眼睛画成正面杏仁形即废。

**G1.8 判定：PASS**（`head_views` 四键齐全）。smoke 里两例反向断言：缺全部、只缺斜侧，都必须 BLOCKED。

---

## S7 成图自检（13 轮）

**产出**：`qc/checks/fig-heqing-dianbei-card-v1.yaml`，逐轮记 `what / verdict / issue_type`。

| 轮 | 问题 | 类型 | 结果 |
|---|---|---|---|
| 1 | 正面头顶画整面粉褶圆盘（把背面构件贴到正面） | 视角／可见性 | fail |
| 2 | 蓝弧偏宽 1.36H、红箍偏薄 0.17H | 比例 | fail |
| 3 | 白齿落到 0.06H（低于 0.09H） | 比例 | fail |
| 4 | 蓝弧 1.11H、箍 0.27H | 比例 | fail（矫枉过正成细边） |
| 5–12 | 正面反复过薄／过厚、侧面画成锥形尖角等 | 视角／比例 | 逐轮 fail |
| 13 | 宽蓝弧＋细白齿线＋厚红箍，三层一致 | — | **pass** |

**四项检查**：视角可见性（正面不许出现背面件）、成图复量（±5%）、计数（齿 9–11 对 11、簪 6）、画风（无文字、无美化）。

**`gaps` 如实记**：头饰整体仍偏大 1.3–1.4 倍（蓝弧 1.80H vs 1.50H、箍高 0.66H vs 0.30H）→ `pass_with_gap`，不是 pass。这比假称合格诚实，也给下一版留了口子。

---

## S8 版式组装

**产出**：`04-package/specs/watercolor/07-heqing-dianbei.yaml` → `04-package/card/watercolor/07-heqing-dianbei.png`（2160×2880）

- 左：正面全身主图（预合成为 660:718 入框，避免 cover 裁掉头饰）；
- 右：**2×2 四格**——正面／侧面／背面／斜侧·出图；
- 下：地区、头饰、上装、下装四段文案，每段都能对回 S1 的 `claim`；
- 脚：依据（S014／S004／S015）＋ `credit`（褶数与绕线圈数不计数；丧葬绿绳无照未绘）。

**G3 出处审**：卡上每句形制描述都有出处；未定项在 `credit`／`errata` 里写明，不藏在图里。

---

## S9 归档发布

| 项 | 状态 |
|---|---|
| 版本与变更 | `CHANGELOG.md` 至 0.8.0 |
| 勘误 | `qc/errata.yaml` 13 条（fixed 与 open 并列，open 不隐藏） |
| 图—证据双向 ID | `checks.views.*.photo` 逐张挂证据号；`components.claims.src` 逐条挂来源 |
| 许可 / alt 文本 | **未完成** —— 仓库无 `LICENSE`，卡内 `alt` 为空，是下一版要补的两项 |

---

## 这份样板证明的三件事

1. **闸门能拦人**，不是文档摆设：G1.5／G1.7／G1.8 都有 reverse test，缺东西直接 BLOCKED。
2. **错误有账可查**：13 轮、13 条勘误、3 条 gap，全部留档；同一个错不会悄悄过。
3. **能开源的底气来自「可指回」**：每张图能指回照片，每句话能指回来源，每个数能指回格网。

**下一步照抄这份的，是甸南**——它现在卡在 S2（只有 1 张侧照），必须先补三面实拍。

## 附 · 各段落盘位置（v0.8.4 口径）

| 段 | 落盘位置 | 甸北这条的实例 |
|---|---|---|
| S0 | `02-form/branches/` | `heqing-dianbei.yaml` |
| S1 | `02-form/sources/` ＋ **原文快照 `01-evidence/raw/<sid>/`** | S004 `excerpt`（期刊正文照录）、S014 `failed`（微信反爬）、S016 `excerpt`（截 6401/21215） |
| S2 | `01-evidence/photos/E-Pxxx.yaml` ＋ **原图 `01-evidence/photos/<支系>/`** | p01–p10 共 10 张（背 3／正 4／近景 2／合影 1） |
| S3 | `02-form/proportions/` ＋ 测量叠图 `02-form/measure/heqing-dianbei/` | `P-heqing-dianbei-girl.yaml`（px_per_H 435） |
| S4 | `02-form/components/` | `head/heqing-dianbei.yaml`（含 `views` 三面） |
| S5 | `02-form/drawing/_legacy/` ＋ `drawing_params` | 骨架稿＋26 褶／11 齿／6 簪 |
| S6 | **`out/heqing-dianbei/head/`** | `heqing-dianbei-head-{front,side,back,three-quarter}.png` |
| S7 | `qc/checks/` | `fig-heqing-dianbei-card-v1.yaml`（13 轮） |
| S8 | `04-package/specs/watercolor/` → **`out/heqing-dianbei/card/`** | `07-heqing-dianbei.png` 2160×2880 |
| S9 | `CHANGELOG.md`／`errata.yaml`／`archive/releases/` | 版本 0.8.4、13 条勘误 |

两条口径要记住：**过程稿在 `assets/`，成品在 `out/`**；**原文在 `01-evidence/raw/`，链接只是索引。**
