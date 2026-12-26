# r20 验收记录（verification）

日期：2026-12-26 · 执行环境：Mac（`client:1072024`，Apple Silicon），Google Chrome headless + CDP
运行目录：`docs/atlas-collection-r20-textile-objects`

## 一、表结构一致性（逐条实测）

| 检查项 | 结果 | 说明 |
|---|---|---|
| `objects.object_id` 唯一 | PASS | 26 条（OB01–OB26） |
| `material-evidence.ev_id` 唯一 | PASS | 77 条（色名 17 行合 16 名 / 纹样 29 / 其他 31） |
| `sources.source_id` 唯一 | PASS | 23 条（R01–R23） |
| `material-evidence.source_id` 外键闭合 | PASS | 全部命中 sources |
| `process-steps.source_id` 外键闭合 | PASS | 全部命中 sources |
| `evidence.sha256` 与文件一致 | PASS | 30/30 重算比对 |
| `evidence.width/height` 与实际像素一致 | PASS | 30/30 |
| `review` 覆盖 `evidence` 全集 | PASS | 30 条 include + 6 条 exclude（SONS 鞋履，InC 无图） |
| 全部表头不含 `strict` / `publishable` / `tier` | PASS | 三者一律 0，不设列 |
| 正文与表内无“已授权”字样 | PASS | 统一写“版权状态/许可” |
| `objects.collection_no` 无空值 | PASS | 26/26（馆方未公开编号者写明“未标注”） |
| 色名按其类别非空、纹样名按其类别非空 | PASS | 色名 17 行（16 个不同名，`Indigofärgad` 出现 3 行）、纹样 29 条；其余为材质/工艺，两列空属正常 |
| `material-evidence` 每条均有 `quote_original` | PASS | 77/77，未用概述代替原文 |
| 每条藏品有题注原文或馆方原文 | PASS | 26/26 |

## 二、去重与净新（本轮已执行）

基线：`evidence/cache/atlas-collection-r19-material-color/baseline.json`（28 254 幅，唯一 SHA 18 840、唯一 dHash 15 114）。
判据：SHA-256 精确命中即判重；其余按 dHash64 汉明距离 ≤6 判近重复。

| 判定 | 幅数 |
|---|---|
| `baseline-sha`（逐字节相同） | 10 |
| `baseline-dhash`（汉明距离 0，同图不同编码） | 12 |
| `new-candidate`（最近邻距离 ≥10） | 8 |
| **净新** | **8** |

净新 8 幅：`EV01` SMVK 2012.02.0001、`EV02` SMVK 2012.02.0002、`EV15` 民博白族扭丝银手镯、`EV20` 喜洲染缸、`EV23` 白族扎染染色 02、`EV24` 扎染染料原料、`EV26` 各种扎染工艺品、`EV27` 大理喜洲扎染。

核对结论：12 条 `baseline-dhash` 的最近邻距离全为 0，属同一图不同编码，不是误判；8 条 `new-candidate` 的最近邻距离均在 10 以上，没有落在灰区。

## 三、双视口验收（1280 / 390）

用 Chrome DevTools Protocol 的 `Emulation.setDeviceMetricsOverride` 强制视口，读取文档宽度与破图数：

| 视口 | `clientWidth` | `scrollWidth` | 破图 | 结论 |
|---|---|---|---|---|
| 1280×1900（桌面） | 1280 | 1280 | 0 | 无横向溢出，九列宽表正常铺开 |
| 390×1400（手机，DPR 2） | 390 | 390 | 0 | 无横向溢出，表格转“标签＋值”卡片竖排 |

截图：`evidence/cache/atlas-collection-r20-textile-objects/shots/report-1280.png`、`report-390.png`。

踩坑记录：headless 的 `--window-size=390` 会得到约 500 的 `clientWidth`，直接截图会把正常布局误判成溢出；必须走 CDP 设备指标覆盖（脚本见交接说明）。

## 四、内容核对（人工逐条对照原文）

- 瑞典语题注保留原词形（`Indigofärgad`、`Förkläde`、`ryateknik`、`sammet`、`kypertvävt`），中文只作释义；引号内中文原文与抓取正文逐字一致。
- Commons 题注保留原语言（英文、日文、中文），`caption_original` 未改写；机构把扎染写作 `batik`，只在 `note` 说明，不改题注。
- 尺寸只在鹤庆县政府（R07）、大理州政府（R05）、大理州博物馆藏品接口（R20）出现，均核对到句；未做单位换算、未合成“典型尺寸”。
- 纹样名一律照原文（`马齿花（又叫城墙）`、`桂花辫纹`、`鹭鸶登莲`、`富贵三多`、`三叶菜`、`七星` 等），未改字。
- 判读性描述一律加“（判读）”前缀，只写在 `pattern` / `note` / `caption_zh`，不冒充原文。

## 五、仍未完成项

1. **云南省博物馆、云南民族博物馆的馆藏号**：两馆数字藏品检索页在本机网络仍不可达（`ynnmuseum.com`、`ynmuseum.org.cn` 无响应），这两馆的 7 件藏品只能记“未标注（馆方未公开编号）”，依据是 Commons 展厅实拍与题注。
2. **`Shoes or no shoes` 的 14 条鞋履**：In Copyright，仅元数据，未下载、不入库。
3. **`1986.16.*` 族属**：SMVK 题注只写 China，仍为 B 级，需回馆核对。
4. **Commons 泛类**（Shibori / Indigo dye / Chinese embroidery）已从采集脚本剔除，避免把日、印、汉地样本带进白族实物台账；若要做跨文化对照，应另开一轮并单列。
