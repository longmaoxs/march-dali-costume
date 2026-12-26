# 抽样规则（visual-axes-v1）

本文件把本轮 49 张样本的**取法**写成可复现规则。任何人按本文重跑，应得到同一批 `record_id`。
目的不是"凑好看的图"，而是让"每轴可判率"这个数字有意义：分母怎么来的，必须能一眼复核。

## 一、候选池（分母的上游）

候选池 = `atlas-index-r2/docs/atlas-index-v6-coverage/records-v6.csv` 中同时满足三个条件的记录：

1. `counted_bai = 1`（README 口径：白族可用，1640 条）；
2. 本地存在原图，且原图**短边 ≥ 400 px**；
3. 能与本地图片建立**内容**对应（见下条）。

池子规模：**1334 张**。

### 为什么"本地存在"要单独做一步

仓库没有按 sha 命名的完整图库。`atlas-collection/evidence/cache/*/originals/*` 虽按 sha 命名，但只覆盖 1840 个文件，与 records-v6 命中的仅 3 条；manifest 里的 `local_path` 有大量指向已不存在的文件（1479 条 record→path 映射中仅 644 条仍存在）。所以唯一可靠的办法是：

1. 全仓遍历 jpg/png/webp，跳过 `thumbs/` `preview/` `display/` `crops/` `qa/` `montage/` `grids/` `contact` 等派生目录；
2. 对每个文件算**内容 sha256**（不按文件名，按字节）；
3. 建 `sha → 原图路径` 索引，再与 records-v6 的 `sha256` 做 join；
4. 取 join 到的记录，读原图像素尺寸，滤掉短边 <400 的。

本轮实测：哈希 23066 个 ≥20KB 图片文件（耗时约 16 s），得 15152 个唯一 sha；join 后进入 400px 过滤，余 1334 张。

### 池子按支系分布（抽样前的真实分母）

| branch_id | 张 | branch_id | 张 |
|---|---:|---|---:|
| （空 branch，未落支系） | 462 | jianchuan-jinhua | 13 |
| dali-yunnan | 141 | eryuan-cibihu | 12 |
| jianchuan | 79 | dali-shuanglang | 11 |
| heqing | 73 | jianchuan-shaxi-shilong | 11 |
| heqing-diannan | 66 | dali-wase-cun | 10 |
| dali-zhoucheng | 61 | lanping-jinding | 10 |
| binchuan | 49 | dali-shangguan | 9 |
| eryuan-fengyu | 42 | eryuan-xishan-qiaohou | 7 |
| eryuan-fengyu-villages | 33 | dali-wase | 6 |
| dali-yinqiao / dali-xizhou | 26 / 26 | lanping-yingpan | 6 |
| yunlong-guanping / eryuan-dengchuan | 25 / 25 | dali-haidong | 5 |
| jianchuan-shaxi | 23 | jianchuan-misha-mijing / lanping-shideng | 5 / 5 |
| binchuan-haocun | 17 | historical-plate | 5 |
| eryuan | 16 | yunlong-baishi / yunlong-changxin | 4 / 4 |
| yunlong | 15 | heqing-dianbei | **2** |

**必须点名的事实**：`heqing-dianbei` 在 record 层只有 **2** 条白族可用且过 400px 的记录（`AC3-f205d3a8a093d273-13b2a3`、`AC9-3c11b8341851b2fd-13b2a3`）。甸北的厚素材在另一条谱系（`atlas-r20-heqing-benzhu/01-evidence/photos/heqing-dianbei` 的 pNN-*.jpg + E-P*.yaml），不走 record 层，本轮**不许**越层取材。所以甸北本轮只有 2 张，其"可判率"没有统计意义，只能当个案读。

## 二、抽样层级：支系 × 视图类

第一版规则用的是"按 record_id 连续取"，结果周城的额度全部落在 FuJen 器物（`001124-01/02` 系列）上——人物一张没抽到，围腰、下装全成"不可见"。这暴露一个问题：**池子内部不是同质的**，器物照与人物照能回答的轴完全不同。

因此改为**两级分层**：

- 一级：支系（`branch_id`）；
- 二级：视图类（人物/现场 vs 器物平铺），**人物优先，器物在每支系内 ≤2 张**。

器物照保留少量是必要的：上衣的"门襟/袖型/下摆"和鞋的"鞋型"在平铺图上比在人身上更清楚（本轮 VA-06/VA-18 的若干可判行就来自器物照）。但不能让器物照吃掉人物额度。

## 三、支系内的取图顺序（"不挑好看的"的具体做法）

在每个 (支系, 视图类) 分层内，按下列键排序后**连续取前 N 张**，不跳不选：

```
sort key = (sha256, record_id)
```

用 sha 而不是"拍摄质量/画面完整性/是否有遮挡"排序，是为了让取样与"这张好不好看/好不好判"完全脱钩。排序键是哈希，等于随机化，且可复现。

### 跳过规则（只有这几条，且都不看画面内容）

1. **重复记录**：`dup_of` 非空的跳过（同一张图在 record 层被重复登记时，只取主记录）。
2. **同 sha 已入样**：同一 sha256 已在样本内的跳过（不同 record_id 指向同一张图时只算一次）。
3. **非图像派生件**：路径命中 `thumbs/` `preview/` `display/` `crops/` `qa/` `montage/` `grids/` `contact` 的跳过（这些是缩略或拼图，不能用于判读）。
4. **非服饰内容帧**：仅当画面主体明显不是人/服饰（如纯食物、纯建筑、纯文字牌）时跳过，并在 `sampled-images.csv` 之外单独记一笔剔除原因。

第 4 条是唯一"看了画面"才跳的规则，因此必须留痕：本轮共剔除 1 张——`AC15-b8d9b2854f59`（蒸笼食物帧，原定为第 42 号），剔除后全部重编号，最终 1..49 与 `build/view/NN.jpg` 一一对应。

## 四、各支系配额与实际

| 支系 | branch_id | 池子 | 配额 | 实抽 | 备注 |
|---|---|---:|---:|---:|---|
| 周城 | dali-zhoucheng | 61 | 人物5 + 器物2 | **9** | 第二波 +2（婚仪、新娘） |
| 喜洲 | dali-xizhou | 26 | 5 | **5** | 单支系一次抽足 |
| 甸南 | heqing-diannan | 66 | 人物5 + 器物2 | **13** | 第二波 +6（整身/半身补外廓） |
| 甸北 | heqing-dianbei | 2 | 全部 | **2** | 池子只有 2 张 |
| 鹤庆（未落支系） | heqing | 73 | 2 | **2** | 支系未定，只作对照 |
| 凤羽 | eryuan-fengyu | 42 | 3 | **3** | |
| 邓川 | eryuan-dengchuan | 25 | 3 | **3** | |
| 剑川 | jianchuan | 79 | 2 | **2** | |
| 金华 | jianchuan-jinhua | 13 | 2 | **2** | |
| 宾川 | binchuan | 49 | 人物2 + 器物1 | **3** | |
| 云龙关坪 | yunlong-guanping | 25 | 2 | **3** | 多取 1 张（长新/关坪混编，留余量） |
| 兰坪金顶 | lanping-jinding | 10 | 2 | **2** | |
| **合计** | | **1334** | | **49** | 第一波 41 + 第二波 8 |

`dali-yunnan`（141）、`jianchuan-shaxi`（23）、`(空 branch)`（462）本轮**不进样本**：前者是州级混编（支系不明），后两者支系或归属未定；空 branch 的 462 张连支系都没有，进样本只会污染"每支系每轴"的分母。

### 第二波为什么加抽（缺口驱动，不是补好看）

第一波 41 张抽完后，逐图预判一遍，发现两类缺口：

- **周城**：9 张里没有一张能看清围腰系带与头帕垂带（多为半身或群像远景）→ 加抽 `AC15-cf1acadba9d5`（婚仪）、`AC4-8b2675fb1f8cee29`（新娘），补系带与顶饰。
- **甸南**：7 张里 6 张是工艺特写（刺绣手部、银器、鞋篮、店景），围腰外廓一张都判不了 → 加抽 6 张整身/半身：`AC4-1954…`、`AC4-2f6e…`、`AC4-532d…`、`AC4-8146…`、`AC4-cf04…`、`AC4-9f80…`。

加抽仍走同一条排序键，只把"视图类=人物/现场"的额度提高，没有按画面内容挑选。**结果也要如实写**：甸南 13 张里，围腰外廓（VA-01）可判 **0** 张——加抽没有救回来，这是本轮的真实结论，不是抽样失误。

## 五、扩样规则（本轮不做，留接口）

- 扩样时**不改**本文的分层与排序键，只增加配额；
- 每加一层，`sampled-images.csv` 追加行（`no` 连续，`wave` 标 `w3`…），已入样者不动、不重排；
- 扩样后必须重跑 `axis-tally.csv`，但**不得**回头修改已提交的 `visual-axis-labels.csv` 行（新图新行）；
- 判读口径与原因码不变（`OCC/CROP/DIST/BACK/HALF/ID/BLUR`），见 `visual-axis-definition.csv` 的 `unjudgeable_cases`。

## 六、样本表字段

`sampled-images.csv` 一行一图：`no`（图序，= `build/view/NN.jpg`）、`record_id`、`branch`、`county/town/village`、`occasion`、`angle`、`record_kind`、`pixels`、`short_edge_px`、`sha256_16`（前 16 位）、`local_path`、`source_url`、`wave`、`view_class`。

判读用的副本一律是 `build/view/NN.jpg`（长边 ≤1600、quality 88）：原始图常有 >5MiB 的，直接读会失败；副本只缩不放，不裁剪、不调色，判读结论对原图成立。

## 七、判读的计数口径（与 tally 对齐）

- 一行 = 一图 × 一轴，共 49 × 20 = 980 行；
- 状态三档：`可判`（能落到某个枚举档）、`不可判`（该部件在画面里，但受遮挡/裁切/远距/背身/只半身/身份不明/虚焦影响，落不到档）、`不可见`（该部件根本不在画面里）；
- **同框多人不同款时**（如群像里头帕有帽圈也有长条盘绕），标注主体取"画面中心、且该部件无遮挡的那一位"，其余人只在 `basis` 里注明；因此 `可判` 计数是"每图计一次"，不是"每人计一次"。这条口径对 VA-11/VA-12/VA-13 尤其要紧；
- 冲突列只在"同一张图同一部件的两个轴给出互斥读法"时标 `yes`（例如围腰既像整幅又像扇形），本轮共 7 行。
