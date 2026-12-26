# R20 · SMVK 馆藏号核查（atlas-collection-r20-smvk）

上一路（`docs/atlas-collection-r20-textile-objects`）的结论是"馆藏号在公开渠道不可得"。斯德哥尔摩的一件扎染方巾推翻了它：SMVK 的公开记录页不仅给完整馆藏号 `2012.02.0001`，还给逐图许可。这一路把那条路走通：**先系统翻 SMVK 全库，再逐馆问"给不给号"。**

本目录只做证据，不做形制、不做绘图。strict 与 publishable 一律 0，只用 `evidence_grade`。

## 交付件

| 文件 | 内容 |
|---|---|
| `objects.csv` | 27 件（SMVK 25 + 世界博物馆 2），净新 21 件 |
| `institutions.csv` | 13 家机构的可得性：是否给号、给许可、命中量、状态码 |
| `blocked.csv` | 8 条打不开／拿不到的记录，含状态码与 UTC 时间 |
| `availability.md` | 结论表：谁给号、谁只给内部编号、谁要密钥、谁 403；含前路 26 件反查 |
| `report.html` | 自包含阅读页（1280 / 390 双视口已验） |
| `qc/` | 双视口截图 + `viewport.json` 度量 |
| `images/` | 21 张馆方缩略图（CC BY 4.0，署名见 csv 的 `copyright`/`photographer`） |
| `scripts/` | 可复现脚本：`smvk_search.py` → `smvk_details.py` → `smvk_bai_full.py` → `build_tables.py` → `build_csv.py` → `build_availability.py` → `build_report.py` → `check_viewports.py` |
| `cache/` | 原始响应（搜索页 + 逐件详情），可离线重算；体积大，未全部入库 |

## objects.csv 字段

| 字段 | 说明 |
|---|---|
| `object_id` | 本轮编号（SM=SMVK，WM=世界博物馆） |
| `institution_code` / `institution` | EM／VKM／MM／NMWC，及馆名全称 |
| `collection_no` | **机构自己的登记号**，逐字照抄，不改格式 |
| `object_name_zh` / `object_name_orig` | 中文物件名（本轮拟名，非馆方）/ 馆方原语标目 |
| `object_type` | 器类：衣／围腰／头饰·帽／领饰／腰带／包袋／鞋袜／首饰／织物 |
| `ethnic_group` | 馆方 `Etnisk grupp / ursprung` 原值；空即"未注" |
| `bai_relation` | `direct`（记录自身写 Bai/Baifolket）／`other:<族>`／`unknown` |
| `caption_original` | 题注原文，**保留原语不译不改写**（含原件的排印怪字如 `¿snibb¿`） |
| `caption_zh` | 中文直译；过长者标"（…从略）"，删的是馆方考述，不删物件描述 |
| `material` / `technique` / `dimensions` | 馆方 `Material / tillverkning`、`Teknik / tillverkning`、`Höjd/Bredd/Diameter` |
| `acquired_year` / `field_year` / `collector` | 入藏年 / 采集年 / 采集人或批次原文 |
| `license` / `license_uri` / `copyright` / `photographer` | 逐图许可，原样抄；无明示即 `unknown` |
| `page_url` / `kms_uri` | 馆方记录页 / K-samsök 永久 URI |
| `thumb_url` / `image_url` | 馆方影像地址（`/api/blob?href=…`） |
| `evidence_grade` | 见下 |
| `net_new` / `prior_object_id` | 是否净新；非净新指回前路 OB 号 |

### evidence_grade

- **A**：记录自身明写 Bai／Baifolket，且有馆藏号 + 影像。本轮 2 件（`2012.02.0001`、`.0002`）。
- **B**：馆藏号与著录齐备，但族属是其他族（Miao／Yi）或未注。本轮 21 件。
- **C**：有馆藏号但著录极简（无描述或无影像）。本轮 4 件。

不使用 strict／publishable 两个字段：本轮不做形制判定，任何"A 级"也只表示"馆方自己说是白族"，不表示已可入图鉴。

## 复现

```bash
cd docs/atlas-collection-r20-smvk
python3 scripts/smvk_search.py      # 三馆 × 10 词，全量翻页 → cache/search-*.json
python3 scripts/smvk_details.py EM VKM
python3 scripts/smvk_bai_full.py    # 补全 Bai 全命中（列表层不带族属字段）
python3 scripts/build_tables.py     # → objects-raw.json（含收录判据）
python3 scripts/build_csv.py        # → objects.csv（中文名与直译在此表内）
python3 scripts/build_availability.py  # → institutions.csv / blocked.csv
python3 scripts/build_report.py && python3 scripts/check_viewports.py
```

`cache/` 里已有的响应会让脚本跳过网络请求，重跑只花几秒。

## 三条硬结论

1. 号是有的，SMVK 三馆和荷兰世界博物馆都给；上一路是渠道错，不是数据不存在。
2. 维也纳世界博物馆可开、可搜，但记录页只给 `Objekt 761241` 这类内部 ID，不给馆藏号。
3. 前路 26 件里 6 件有号、20 件 missing；6 件里 4 件族属写错（Miao 记成 Bai）、2 件机构与许可都写错。详见 `availability.md`。
