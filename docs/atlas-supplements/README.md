# 四地两批补采交叉核对

据索引 `2bbfd4e`，只读 `atlas-form-pilot@63c5c8b` 的甸南周城交付与 `atlas-collection@811a2bd` 的宾川挖色交付。以续核输出的观察、证据和矩阵固定哈希校验基线。外部站点不参与运行。含图材料和生成表都在忽略目录 `build/atlas-four-local/`。

| 口径 | 本次净增 | 核算范围 |
| --- | ---: | --- |
| 确证新来源组 | 3 | 奚锡钧跟访 X18、孝感展 M24、上科大同团队网页与校报。另有《今日大理》图集 1 个新刊载入口，摄影归属及与县档案的关系待证 |
| 有研究或对照增量的刊载条目 | 17 | 馆卡按 3 个登记号，脉源按条目。高建辉、辅仁、伦敦展和县融媒均属基线已知来源 |
| 四地主要画面 | 55 | 周城 9、甸南 19、宾川 24、挖色村 3，宾川含 2 个拼版 |
| 旁支对照 | 12 | 孝感展及伦敦展 6、沙村和新华各 2、州域产地待核馆陈 2 |
| 挖色镇语境 | 2 | 范围未到村，合计研究、旁支和镇域对照 69 项 |
| 全量独立刊载画面 | 75 | 上述 69 加周城预告 5 幅现场语境及同一展位再取景 1 幅；扣 2 个拼版后为 73 幅单摄影画面 |
| 通用索引研究格 | 6 | 宾川特写与馆陈背面，挖色节庆、头饰与正背。逐格以基线矩阵核为未证 |
| 器物编号 × 平铺视角 | 6 | 辅仁三件各有正反。既有馆卡的同件图证，与真人年龄视角分开记账 |
| 专项结构观察 | 6 | 萂村原交付 4 项，甸南新增馆陈前侧袖缘及后腰系结 2 项 |
| 严格准入／可发布 | 0／0 | 基线维持 18／0。本轮逐图均为内部研究口径 |

**101 项嵌图差额。** 其中 21 幅为旧摄影（7 个原始 SHA 重合，其余按像面对读）。G17 图6为档存拼图，L25 三份展签属文字。G17 水仙花帽与资源库第7图为同画面，固定索引未见可核母图，保留待证且计零增量。其余 75 项为可审范围内独立刊载画面。原交付的 23 个主线及 6 个旁支来自甸南周城批次，另 40 个来自宾川挖色批次。孝感同对站立人台近照图3相对图2另取机位，计入摄影画面，展位研究观察仍计一次。

**高建辉甸南。** `m6203-01` 台座、`02` 斜侧、`03` 近正、`04` 另一侧、`05` 后向为 5 个不同摄影画面，转从采集批次原列旁支归入甸南。和前批孝感站立红衣、伦敦窗前展件及赵焕珍原刊逐对复核，画面交集为 0。玻璃柜、木凳、衣缘和腰前后位置可见，实物身份、尺标与看不清的展签内容待证。缓存刊载页确认附件5尾缀文件与附件1尾缀文件共用预览 URL，即交接表所记第6附件与第2附件相同。高建辉来源在基线已有挖色6202，同系列三河6197又是旧字节。后腰浅带观察归甸南，宾川人台背面另列。孝感的剑川三河和脉源的宾川三河也按各自原注分开。

**可画边界。** 对照册仅标可读外缘和结构位置。三件辅仁馆卡的厘米数独立抄录，只有 AF-120 图上见尺与色卡，未做像素换算。周城型是馆卡类型。纸样、展签、文献尺寸、人台与真人按证据种类独立登记。每件缺图及原注在册中并列，依补证价值列入清单。真正到村的采集地、同人同套的身份与背侧、围腰或披肩固定件均按各自出处补证。

## 复跑

```sh
python3 system/tools/atlas_index/verify_supplements.py --out build/atlas-four-local --sheets
python3 system/tools/atlas_index/verify_supplements.py --out build/atlas-four-local
python3 system/tools/atlas_index/verify_supplements.py --out build/atlas-four-local-repeat --sheets
python3 system/tools/atlas_index/verify_supplements.py --out build/atlas-four-local-repeat
python3 -m unittest discover -s system/tests -p test_atlas_index.py -v
```

`component-book.html` 收两批 101 幅及资源库第7图、基线 R2-S06 两幅附对照。`image-difference.csv` 含 101 项及 1 条媒体别名。`source-difference.csv`、`research-difference.csv`、`next-evidence.csv`、`summary.json` 提供来源、研究格、补证顺序和统计。`image-candidates.csv` 用全量旧 SHA 和 557 张旧缩览，另对 59 × 42 对跨批及两批各自图像计算 64 和 256 位差值哈希。用两种距离中较小者排序（64 位距离乘四），各池列前三。候选样张依次列目标、旧库前三、对批前二及批内第一。并排和定向原件核查给出人工判据，差值哈希仅用于排序。缺母图或深裁版本可能漏配。候选组和高建辉逐张并排均经人工校读。

```sh
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("build/atlas-four-local/component-book.html").resolve())) + "; const expectedImages = 103;")'
  cat system/tools/atlas_index/verify_offline.js
) | ego-browser nodejs
```

两份交付原件、原报告嵌图及新册嵌图均按 SHA 校验。宾川挖色批次有大图采用刊方交付报告的等比显示副本，原件 SHA 和显示 SHA 分列。Pillow 读取其中一幅约 9000 万像素原件时出现预警，完整解码和尺寸校验通过。

两次生成的 16 份输出逐字节一致，哈希见 `repeat-qa.json`。11 项既有索引测试通过。空目录只加载单文件，禁用缓存并模拟断网，1280 与 390 像素视口均解码 103/103 幅，外链和外部资源请求均为 0，页面无横向溢出。浏览器验收见 `offline-qa.json`。
