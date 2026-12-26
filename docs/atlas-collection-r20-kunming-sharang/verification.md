# 验收记录（verification）

日期：2026-12-26　目录：`docs/atlas-collection-r20-kunming-sharang/`　分支：`longmaoxs/jinhua-lane-gov`

## 一、双视口验收（1280 / 390）

`python3 shots.py`，Playwright + 本机 Chrome（`channel='chrome'`），`device_scale_factor=2`。判定式：`document.documentElement.scrollWidth === window.innerWidth`，且不存在溢出 `.tw` 滚动容器之外的超宽元素。

| 视口 | innerWidth | documentElement.scrollWidth | body.scrollWidth | 页面高 | 分片数 | 溢出元素 | 结论 |
|---|---|---|---|---|---|---|---|
| 1280×900 | 1280 | **1280** | 1280 | 12397 | 14 | 无 | **PASS** |
| 390×844 | 390 | **390** | 390 | 16984 | 21 | 无 | **PASS** |

截图：`report/w1280.png`（2560×24794 设备像素）、`report/w390.png`（780×33968）；机器可读结果 `report/shots.json`。

**截图方法说明（可复现性）**：首版用 `full_page=True` 单张全页截图，因页面高 24556 设备像素超过 Chrome 全页截图约 16384px 上限，出现**内容重复的伪影**（来源列表 12–17 条被重复绘制）。改用 `full_page=True` + `clip` 分片（每片 2 个视口高）后拼接，伪影消失；第二版用「滚动 + 视口截图」也出现过整片重复（截图取到上一帧），故最终采用 clip 分片方案。`shots.py` 内为 clip 方案。

**移动端表格策略**：6 列以上的宽表包在 `.tw` 容器内，`overflow-x:auto` 横向滚动，表上给出“表较宽：左右滑动查看全部列”提示；文档级 `scrollWidth` 仍等于视口宽（不产生整页横向滚动）。`shots.py` 的溢出检测排除 `.tw` 内部元素，只拦文档级溢出。

## 二、表结构与行数

`build_tables.py` 内置 `W()` 断言：每写入一行，校验 `len(row) == len(header)`，不符即抛错。全表通过。

| 文件 | 行数 | 说明 |
|---|---|---|
| `sources.csv` | 24 | sid 唯一，无重复 |
| `text-passages.csv` | 35 | TP-K01—TP-K35，带 locator |
| `branch-profile.csv` | 18 | 街道 1／片区 2／社区 6／自然村 3／族源说 4／旁证 1／语言 1 |
| `parts.csv` | 23 | K-P01—K-P22 + K-P03b |
| `vs-dali.csv` | 15 | 同 1／部分同 5／异 4／无法比 5 |
| `bai-lexicon-km.csv` | 6 | 服饰词 5 + 地名旁证 1；IPA 全 `unknown`，`tone_marking` 全 `none` |
| `photos.csv` | 11 | 见下 |
| `review.csv` | 5 | RV-01—RV-05 |

证据等级分布：`parts.csv` B 22／C 1；`vs-dali.csv` B 10／C 5；`photos.csv` B 6／C 5。**无 A 级**（无国家级通讯社原发＋逐图图注齐备的组稿）。`strict=0`、`publishable=0`。

## 三、影像门槛与去重（11 帧逐帧）

| # | 尺寸 | 最短边 | 门槛 | 净新 | 处置 | 去重依据 |
|---|---|---|---|---|---|---|
| P-K01 | 1080×810 | 810 | ok | 1 | 入册 | dHash 最近 18（云龙关坪坐绣图） |
| P-K02 | 1920×1079 | 1079 | ok | 1 | 入册 | dHash 最近 16（沙朗状元及第帽） |
| P-K03 | 1080×721 | 721 | ok | 1 | 入册 | dHash 最近 18（鹤庆甸北两套） |
| P-K04 | 1094×730 | 730 | ok | 0 | 升版（同图更高清） | 对 r19 F05-07 / r20car-06 距离 0 |
| P-K04b | 640×427 | 427 | ok | 0 | 同图，不重复计 | 对 P-K04 距离 0 |
| P-K05 | 547×365 | **365** | **fail** | 0 | 未达门槛 | 对 P-K04 距离 0 |
| P-K06 | 640×427 | 427 | ok | 0 | 升版（同图更高清） | 对 r19 F05-04 距离 1 |
| P-K07 | 547×365 | **365** | **fail** | 0 | 未达门槛 | 对 P-K06 距离 0 |
| P-K08 | 553×737 | 553 | ok | 0 | 基线（同图） | 对 r19 F05-03 距离 0 |
| P-K09 | 640×853 | 640 | ok | 0 | 基线（升版） | 对 r19 F05-05 距离 1 |
| P-K10 | 400×300 | **300** | **fail** | 0 | 未达门槛 | 最近 10，独立帧但门槛不足 |

**净新合计 3 帧。** 去重基线：对全库 893 张已入库图建立 md5 + dHash 基线后逐帧比对。

关键判定：**同一张图多落点，净新只算一次，门槛按可达最高分辨率判。** 把被图有 1094×730 / 640×427 / 547×365 三个落点，故 P-K05 的“365 未达门槛”只描述该落点，不构成“此图不可入册”。

## 四、方向性约束自检

- 迁徙四说与形制证据分离：`branch-profile.csv` 中 4 条 `level=族源说` + 1 条 `level=族源说旁证`，`evidence_basis` 均为“文献／口碑”；`vs-dali.csv`、`parts.csv` 无任何年代断言。RV-04 明写“术语更全≠结构更全”。
- 不按大理补音：`bai-lexicon-km.csv` 6 条 IPA 全 `unknown`，`note` 列写明“原文未标音、未给白文”；BK-06 另注“仅说明为白语记音”。
- 未注不推断：族属、村籍凡原文未注一律“未注”；P-K10 村籍按“依页面主题推定”单列且不入册。
- 未推送远端：本轮仅本地提交（与兄弟轮一致），`git log` 可核。

## 五、复算

```sh
cd docs/atlas-collection-r20-kunming-sharang
python3 build_tables.py     # 8 张 CSV
python3 build_report.py     # report/index.html + report/thumbs/（4 张）
python3 shots.py            # 双视口，退出码 0 表示两视口均 PASS
```
