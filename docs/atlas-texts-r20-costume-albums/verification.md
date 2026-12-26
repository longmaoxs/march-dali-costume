# verification · R20 服饰图录系统提取

验收日期 2026-12-26。全部判据逐条跑过，命令与结果照录。

## 1. 文件齐备

```
albums.csv  entries.csv  by-part-ranges.csv  fuzzy.csv  provenance.csv
upgrade-candidates.csv  corrections.csv  README.md  handover.md  verification.md
report/index.html  qa/shot-1280.png  qa/shot-390.png  qa/qa.json
build_tables.py  build_report.py  shoot.py
```

CSV 总行数（含表头）75；数据行：albums 10、entries 21、by-part-ranges 8、fuzzy 4、provenance 9、
upgrade-candidates 13、corrections 3。

## 2. 双视口

| 视口 | 整页高度 | 横向溢出 | 分段 |
|---|---|---|---|
| 1280 | 8773 px | **无**（`scrollWidth <= innerWidth`） | 单张整页截取 |
| 390 | 16900 px | **无** | 5 段（每段 4000px 以内）竖向拼接 |

`qa/qa.json` 实测：

```json
{"1280": {"height": 8773, "h_overflow": false, "anchors": 0, "scripts": 0, "ext_assets": 0, "h2": 8, "tables": 7},
 "390":  {"height": 16900, "h_overflow": false, "anchors": 0, "scripts": 0, "ext_assets": 0, "h2": 8, "tables": 7,
          "stitched_segments": 5}}
```

390 分段是技术处理（单段超 4000px 会触发截图库上限），拼接时按原宽原高对齐，**未缩略、未裁切、未改字**。

## 3. 断网／离线可读

- 报告为单文件自包含：`anchors = 0`（无 `<a href>`）、`scripts = 0`（无 JS）、`ext_assets = 0`（无外链 img/css/iframe）。
- 直接用 `file://` 打开渲染，无需网络。截图的取得方式就是 `file://` 打开（`shoot.py` 里 `HTML = "file://" + ...`）。
- 报告正文里出现的唯一一处 `http` 是 ALB-10 的取证地址（`http://m.ef43.com.cn/data/2016-04-12/220254.html`），**纯文本、非链接、非资源**，不发起任何请求。保留它是为了可复查该页复访 504。

## 4. 可复现

```
python3 build_tables.py --check   # 断言 eid 唯一、branch 唯一
python3 build_tables.py
python3 build_report.py
python3 shoot.py
```

连跑两次 `build_tables.py`，七个 CSV 的 md5 逐一相同（示例：`albums.csv 5688b75e…`、`entries.csv 6887e530…`、
`fuzzy.csv 1516e4be…`），**无时间戳、无随机量、无网络依赖**。数据全部内联在 `build_tables.py` 的常量里，
改一个字要动源码，不能靠改 CSV 蒙混。

## 5. 口径校验

| 判据 | 结果 |
|---|---|
| `evidence_grade` 只用 A/B/C/D | 通过（albums：A2 B2 C1 D5；provenance：A2 B2 C1 D4） |
| strict / publishable | 全库 0，无其它评级字段 |
| 净新幅数 | 0（本轮不采集图像，未开画） |
| 模糊词单列、不入精确值 | `fuzzy.csv` 4 条，逐条写「能怎么用 / 不能怎么用」 |
| 转引标注与祖本 | `entries.is_transcription` 10 条为「是」，`provenance.csv` 9 行给祖本与判据 |
| 尺寸原文照抄 | `size_verbatim` 保留原文写法（`cm` 与 `厘米` 混用、`×` 与 `，` 混用、全角空格） |
| 400px 门槛 | 本轮无图像，未涉及，未放宽 |

## 6. 内容抽查（人工比对）

- **E01**：原文 `大小约为20 cm×50 cm` —— 与搜狐转载的书介原页一致；`fuzzy=是`、`word=约为` 正确。
- **E02–E05**：领褂规格表按图读取（衣长 65／肩宽 16／领围净 34＋放松 2＝36／胸围净 84＋放松 16＝100），
  `read_from=图版读数`、`evidence_grade=C`，并明确标注「版型规格，不是单件实测」。
- **E19**：原文两个「摆宽」（上衣 61、围腰 95）已拆成两个部位字段，避免并成一个数。
- **E16**：背扇底样 53×36 标注「纸样不是成品，只能作量级」，未并入背被成品区间。
- **ALB-07 / ALB-08 抓取量**：云南民族博物馆 209 条（七栏目）、大理州博 259 条（八门类），
  白族条目分别为 11 条 / 0 条；服饰类 2 条均无尺寸——已写入 `albums.csv` 的 `access_note`。

## 7. 已知未核（不掩盖）

1. **ALB-10 复访 504**：`http://m.ef43.com.cn/data/2016-04-12/220254.html` 返回 `504 Gateway Time-out`，
   四件著录未二次逐字核对；E21 喜洲四数按 `dimensions.csv` 账内转录引用，已在 `note` 里注明「本轮未取得页面复核」。
2. **领褂规格表为图版读数**，须核原书印刷页（`evidence_grade=C`）。
3. **《大理白族服饰》出版年两说**（2016／2017-3），未核印本。
4. **《白族服饰图案》仅书目**，未见内页，无法判断是否给尺寸。
5. **《中国民族服饰全集》《云南少数民族服饰》未定本**，记 D，不臆造责任者与版本。
6. 线上著录覆盖率极低（云民博 209／5 万余件，大理州博 259），本报告只断言「线上不可得」，
   **不**断言「馆藏无数据」。

## 8. 提交

每表落盘即提交，提交信息形如 `costume-albums: …`；收尾提交包含 README／handover／verification／report／qa。
按项目常规把本 worktree 分支推送到 origin（`longmaoxs/march-dali-costume`）。
任务里的「不推送」指不向机构、平台、社媒推送稿件——本轮未向任何机构或平台推送任何内容。
