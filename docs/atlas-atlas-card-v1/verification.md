# 验收（verification）

验收方式：**三条实跑 + 一张逐项断言表 + 一份未核清单**。所有数字都是跑出来的，不是写的。

## 一、实跑输出

### 1. 卡片自检 `python3 check_cards.py`

```
VERDICT: PASS
  卡片 11 张；gaps-priority 11 行
```

检查项（脚本内逐条执行）：六栏齐全、每栏不为空（③ 允许更短但须有理由词）、每卡有「本卡可画格数」且与 CSV 一致、许可档位词在卡内出现、四格开画支系逐字含 `caption-fixed.md` 四句固定句、鹤庆含「同源两格」句、禁用词（`比例表`／`已定形`／`定案`／`大概`／`大约`）零命中、`strict`／`publishable` 只出现在「未过／＝0／恒 0／不写」语境、`cards/` 下无未入索引的卡片、`gaps-priority.csv` 支系集合与索引一致。

### 2. 报告构建 `python3 build_report.py`

```
wrote report/index.html
tables: 8（总表 11 行／计数 11／四格 4／缺口 11／两说 8／口径差 7／纪律 8）
```

### 3. 双视口离线验收 `python3 verify_viewports.py`

```
{"verdict": "PASS", "failures": [], "expect": [11, 11, 4, 11, 8, 7, 11, 8]}
1280: cw=1280 sw=1280 overflow=0 表 8 行 [11, 11, 4, 11, 8, 7, 11, 8] 高 4700px 外链 0
390:  cw=390  sw=390  overflow=0 表 8 行 [11, 11, 4, 11, 8, 7, 11, 8] 高 13212px 外链 0
```

报告 sha256 `c7d1565a7e4b9afadeeb556a75c0180ca38bcac2b5ccd2800464217e98882784`（见 `report/qa.json`；若改内容需重跑，sha 会变）。

## 二、逐项断言

| # | 断言 | 怎么验的 | 结果 |
| --- | --- | --- | --- |
| A1 | 11 张卡片，一支一文件 | `ls cards/*.md` 11 个；`cards-index.csv` 11 行；脚本比对集合一致 | 通过 |
| A2 | 每卡六栏齐全、无空栏 | `check_cards.py` 按 `①…⑥` 六个标题切段，逐段检查存在与长度 | 通过 |
| A3 | 六栏之外无第七栏 | 人工核 11 张卡：栏后只有"另记／登记口径"类**同栏内**说明，无独立编号新栏 | 通过 |
| A4 | 四格开画支系逐字照抄固定句 | `check_cards.py` 对 `zhoucheng`／`diannan`／`heqing-dianbei` 逐字比对 4 条通用句 | 通过 |
| A5 | 鹤庆"同源两格"写死 | `heqing-dianbei.md` ④ 栏含「同源两格」句，并把另一格名与形态填进去 | 通过 |
| A6 | `strict`／`publishable` 恒 0 | 脚本扫描 11 卡；命中语境全部为"未过／＝0／恒 0／不写"；无一处"通过" | 通过 |
| A7 | 不判 ready | 全目录 grep `ready`：仅出现在页首「ready 不判」与 `status_v3 = not-ready`（照抄上游） | 通过 |
| A8 | 无图、无比例表、无图注成品 | 目录内无图片文件（`report/` 只有 2 张验收截图）；卡片 ④ 栏只引用固定句，未新写图注；无比例表 | 通过 |
| A9 | 一套 10 件≠10 条证据 | `diannan.md` ① 栏写"一套 10 件＝1 个来源组（WS-H03）"；② 栏未按件拆条 | 通过 |
| A10 | 同源两格≠两源 | `heqing-dianbei.md` ① 与 ④ 双处声明；`report/index.html` 第 3 节表下同句 | 通过 |
| A11 | 两处不一致照抄标两说 | 8 条 X 条目逐条在卡内与报告内并列，未取中／未取严／未取宽 | 通过 |
| A12 | 零证据分"未查／确认无" | 甸南头帕标"确认无"（引 `EW17` 硬否定）；六合／喜洲／兰坪标"未查" | 通过 |
| A13 | 族属／性别／村籍／年代不推断 | 无依据处写"未注"（如邓川下装"未注型"、云龙黑布帕下装槽位）；无一处补推 | 通过 |
| A14 | 报告离线、无外链 | `qa.json`：`img=0`、`link=0`、`script=0`、`iframe=0`、`a=0`、`external_requests=[]`（两视口各一） | 通过 |
| A15 | 1280／390 overflow 0 | 两视口 `scrollWidth − clientWidth = 0`；`device_scale_factor=2` 截图 | 通过 |
| A16 | 报告表格行数＝CSV 行数 | 期望 `[11,11,4,11,8,7,11,8]` 与 DOM 实测一致 | 通过 |
| A17 | CSV 可被机器读 | 两份 CSV 均 UTF-8、`csv.DictReader` 直读无异常；中文括号内无未转义逗号（`csv.writer` 生成） | 通过 |

## 三、可以挑刺、但已如实登记的地方

1. **15 个扩支行没出卡**：见 `README.md`「范围与一个明确的取舍」。这不是遗漏，是取舍，且理由引自上游"扩支（单行支系）不得写成已认领支系"。
2. **甸北/六合是拆一支为两卡**：`maturity-v3.csv` 只有一行「鹤庆（松桂六合，含甸北）」，本目录按分格拆成两卡。拆开只让"0 条"落在正确的那一半上，**不改变上游任何 status**。
3. **`FE75` 的三处不一致未裁**（X8）：行字段、行 note、C-06 各说一套；本卡只登记、不选边。若下游要据 `FE75` 画凤羽鞋，必须先裁这一条。
4. **喜洲 32 帧 vs 0 条未核**（K2）：本轮没有逐帧回看那 32 帧是否含可判部件。**这是本轮最大的未核项**，登记在案，未用索引帧数去顶形制端结论。
5. **索引帧数按 `branch_id` 前缀匹配**：云龙（4 个子 id）、兰坪（6 个子 id）为前缀合计，若上游改 id 规则，此数会漂移；卡片内每次都写了用的是哪个前缀。
6. **`records 数（五册）` 有 4 条共用行在两侧各计 1**（甸南／甸北），已逐卡标"含共用行 n"，未在合计里重复扣除。

## 四、文件清单与体积

| 文件 | 行数 |
| --- | --- |
| `cards/zhoucheng.md` | 97 |
| `cards/diannan.md` | 95 |
| `cards/heqing-dianbei.md` | 102 |
| `cards/heqing-liuhe.md` | 72 |
| `cards/xizhou.md` | 70 |
| `cards/jinhua.md` | 71 |
| `cards/fengyu.md` | 76 |
| `cards/yunlong.md` | 80 |
| `cards/eryuan-xishan-qiaohou.md` | 71 |
| `cards/dengchuan-yousuo.md` | 71 |
| `cards/lanping.md` | 66 |
| `cards-index.csv` | 12（表头＋11） |
| `gaps-priority.csv` | 12（表头＋11） |

报告：`report/index.html`、`report/view-1280.png`（2560×9400，2×）、`report/view-390.png`（780×13212＋，2×）、`report/qa.json`。
