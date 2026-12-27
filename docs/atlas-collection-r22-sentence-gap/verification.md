# verification · R22 一句话专项

自检脚本：`python3 verify.py`（末行须为 `RESULT: ALL PASS`）。以下为 2026-12-27 实跑结果。

## 1. 行数

| 文件 | 行数（不含表头） | 应为 | 实测 |
|---|---|---|---|
| `sentences.csv` | 12 | 12（每格一行） | PASS |
| `not-found.csv` | 12 | 12（每格都要交代） | PASS |
| `sources.csv` | 4 | 4 | PASS |

## 2. 12 格覆盖

- 底册 `docs/atlas-form-master-v1/master-parts.csv` 中共 **19** 个「可定级别＝只有名」的格。
- 本任务锁定其中 **头帕 7 ＋ 鞋履 5 ＝ 12 格**，与任务书清单**逐格同号同名**：
  `lanping-headwrap`、`jinhua-headwrap`、`eryuan-laping-headwrap`、`dali-haidong-headwrap`、`dali-wase-headwrap`、`dali-shangguan-headwrap`、`binchuan-headwrap`、`dengchuan-shoes`、`heqing-shoes`、`eryuan-xishan-qiaohou-shoes`、`dali-shangguan-shoes`、`xiangyun-shoes`。
- 未覆盖的 7 个「只有名」格全部属**其他部件**（围腰、上衣、下装），本任务不越界：`fengyu-apron`、`fengyu-trousers`、`dengchuan-apron`、`dengchuan-jacket`、`jinhua-trousers`、`eryuan-laping-trousers`、`dali-shangguan-apron`。
- `sentences.csv` 与 `not-found.csv` 的格号集合一致（脚本断言 PASS）。

## 3. 等级取值

- `grade` 只出现 `B`（1）、`C`（3）、空（8，即 0 格）。断言：每个值 ∈ {A,B,C,D,空}，PASS。
- `sentences.csv` 全文检索 `strict` / `publishable`：**0 次命中**（PASS）。二者在本目录中不作为等级，凡出现即视为错误；报告 KPI 里固定写 0。
- 0 格的 8 行**没有**任何原句与 URL（脚本逐行断言 PASS），不留「疑似」内容。

## 4. 抽 3 条原句回查（另 1 条被拦，如实记录）

| 格 | 来源 | 回查方式 | 结果 |
|---|---|---|---|
| `lanping-headwrap` | 金锄头文库 docx | 打开 `https://m.jinchutou.com/shtml/694242999651835ebc1a48b594f31418.html` 全文 | **逐字一致**：「……头顶包长条黑布帕子;」；同段另有女性「包裹头部」句 |
| `dali-shangguan-headwrap` | 中国经济网 | 打开 `http://travel.ce.cn/gdtj/201306/24/t20130624_940992.shtml` 全文 | **逐字一致**：「最突出的是头饰，平日就扎块头巾，到了过年过节和重要的日子，就会戴上华丽的头饰。」 |
| `dengchuan-shoes` | 文旅头条／大观周刊 | 打开 `http://m.wenlvnews.com/p/2769.html` 全文 | **逐字一致**：「儿童“虎鞋”棉布底，红色绒面……构图十分讲究。」 |
| `dali-wase-headwrap` | 豆丁／原创力／道客巴巴 | 三站直连：豆丁被站点拦截、原创力与道客巴巴只放首页预览 | **未能回查全文**。句取自搜索索引片段，已在 `sources.csv` 备注并降为 C；不冒充实读原文 |

## 5. 双视口与溢出

```
1280  scrollWidth 1280  clientWidth 1280  pageHeight 3002  no-overflow
390   scrollWidth 390   clientWidth 390   pageHeight 4697  no-overflow
overflow_count 0
```

- 判定口径：`document.documentElement.scrollWidth > clientWidth + 1` 即溢出。
- 两档均为 0；窄屏宽表在卡片内**横向滚动**（`.tw{overflow-x:auto}`），不撑破文档。
- 截图：`report/view-1280.png`（1280×3002）、`report/view-390.png`（390×4697）。

## 6. 底册未改

`git status --porcelain -- docs/atlas-form-master-v1 docs/atlas-part-headwrap-v1 docs/atlas-part-footwear-v1 02-form` 输出为空（脚本断言 PASS）。
本目录之外无任何写入：五册计数（79／84／84／56／92）、120 格、4 格口径均未触碰。

## 7. 内容性核对（人工）

- 四句均为**逐字**摘录，未改写、未删节中段、未调换语序。
- 每句都在「命中要素」列标了四要素中命中的几项，在「缺的要素」列标了缺的几项；两列合起来必须能对上原句，逐句核对通过。
- 三处「同一性命题」均未越用：甸南↔甸北「鞋一样」没有用来把甸南的船形／三层牛皮底填进 `heqing-shoes`；「大理型」「剑川型」「洱源型」没有用来填镇村格；萂村「帽」没有当「帕」。
- 「补充句」列的三句（兰坪女性布包头部、挖色少女叠成长条＋缠绕、右所猪鞋造型）都**只列不入引**，且各自写明了不能入引的理由（部位词不达标／部位作头饰／非本轴）。
