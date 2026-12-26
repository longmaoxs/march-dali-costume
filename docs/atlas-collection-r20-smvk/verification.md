# 验收 · R20 / SMVK 馆藏号核查

验收时间 2026-12-26（UTC+8）。分四块：数据完整性、场馆事实回验、双视口渲染、已知局限。

## 1. 数据完整性（`objects.csv`）

| 检查 | 结果 |
|---|---|
| 行数 | 27 |
| `collection_no` 为空 | 0 |
| `collection_no` 重复 | 0 |
| `page_url` 为空 | 0 |
| `kms_uri` 为空 | 0 |
| `caption_zh` 为空 | 0 |
| `caption_original` 为空 | 2（`WM-77404`、`WM-77405`：荷兰世界博物馆记录页本身无描述字段，已在 `caption_zh` 注明"无题注文字"） |
| 缩略图为空 | 6（4 件 SMVK 无影像 + 2 件荷兰无影像；`license` 相应为 `unknown`） |
| 按馆 | EM 23 / VKM 2 / NMWC 2 |
| 按 `evidence_grade` | A 2 / B 21 / C 4 |
| 按许可 | `Erkännande`（CC BY 4.0）21 / `unknown` 6 |
| 按族属 | 未注 15 / Miao 9 / Bai 2 / Yi 1 |
| `net_new` | yes 21 / no 6（no 的 6 件 `prior_object_id` 指回前路 OB01–OB06） |

无 strict、无 publishable 字段，按本轮约定一律 0。

## 2. 场馆事实回验（重新取一次现场数据，不是读缓存）

从 `kms_uri` 解出 masidn，重新请求 `GET /api/object/<masidn>?language=sv`，逐件比对：

| 馆藏号 | 库里写的号 | 复取号 | 一致 | 复取到的许可 | 复取到的族属 |
|---|---|---|---|---|---|
| 1935.50.3721 | 1935.50.3721 | 1935.50.3721 | ✅ | `creativecommons.org/licenses/by/4.0/` | 空 |
| 2012.02.0001 | 2012.02.0001 | 2012.02.0001 | ✅ | `creativecommons.org/licenses/by/4.0/` | Bai |
| 1986.16.0008 | 1986.16.0008 | 1986.16.0008 | ✅ | `creativecommons.org/licenses/by/4.0/` | Miao |

三条都顶到两处核心更正：许可不是 CC0 而是 CC BY 4.0；`1986.16.0008` 族属是 Miao 不是 Bai。这一条不是从上一路的二手结论推的，是重新请求回来的。

## 3. 双视口渲染（1280 / 390）

用 Playwright + 本机 Chrome，headless，`report.html` 直接以 `file://` 打开，等全部图片 load/error 落定后再量。

| 视口 | scrollWidth | clientWidth | 横向溢出 | 卡片 | 图片 | 断图 |
|---|---:|---:|---|---:|---:|---:|
| 1280 × 900 | 1280 | 1280 | 无 | 27 | 21 | 0 |
| 390 × 844 | 390 | 390 | 无 | 27 | 21 | 0 |

截图：`qc/report-1280.png`（8800 px 高）、`qc/report-390.png`（24 400 px 高）。度量原始值见 `qc/viewport.json`。

390 宽度下表格改为标签式卡片（`thead` 隐藏、`td::before` 取 `data-l` 作行标签），避免列被压成竖排单字——第一版就有这个问题，截图看出来的，已改。

## 4. 已知局限

1. **题注中文是人工直译，过长者标"（…从略）"。** 略去的是馆方考述（如童帽辟邪习俗的整段文献引述），物件描述本身不删。
2. **没有做图像比对。** 缩略图只用于核对"馆方确实有影像"，不用于形制判断。
3. **族属只抄不推。** 15 件 `未注` 就是馆方没填。其中 `1935.50.3714–3847`（Lessing 1933 云南—印度支那批次）的几件在旧档案里出现过 `Hsi-o Lo-lo`、`Lolo`、`Tai-kaw` 等字样，我照抄进 `caption_original` 与 `note`，但没有据此改写 `ethnic_group`。
4. **词表四个写法（Min-chia／Minchia／Minjia／民家）全库 0 命中**，这是实测，不是没查。
5. **7 家机构本轮没打开**（500/403/429/DNS/JS），`blocked.csv` 逐条记了状态码与 UTC 时间。别把这些当成"核实后无白族藏品"。
6. **前路 20 件 missing 里，有 5 家馆（云南省博、云南民族博物馆、大理州博、普洱市博、Minpaku）本轮没去查**，只标 missing，不标"确认无号"。
