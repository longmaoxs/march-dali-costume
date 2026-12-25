# 验收记录 verification · atlas-collection-r13-eyuan

验收日期 2026-12-24 · 验收对象：`docs/atlas-collection-r13-eyuan/` 全部交付物 + 忽略目录内离线报告

## 1. 交付清单核对

| 项 | 要求 | 实际 | 结果 |
|---|---|---|---|
| `evidence/evidence.csv` | 逐图登记 | 68 行，24 列 | 通过 |
| `evidence/dedup.csv` | 与旧库／批内重复判定 | 134 行（68 净新 + 66 重复） | 通过 |
| `evidence/review.csv` | 逐张判定与排除理由 | 736 行（候选全覆盖） | 通过 |
| `evidence/image-delta.csv` | 净新计数、严格／可发布分列 | 10 行（9 片区 + 合计） | 通过 |
| `evidence/sources.csv` | 来源台账 | 53 行 | 通过 |
| `evidence/literature.csv` | 文献依据 | 10 行 | 通过 |
| `evidence/search-log.csv` | 检索记录 | 25 行 | 通过 |
| `README.md` / `handover.md` | 说明与交接 | 已写 | 通过 |
| `build_report.py` | 报告生成脚本 | 可重复执行 | 通过 |
| 单文件离线报告 | 忽略目录、断网可开 | `evidence/cache/.../report/atlas-r13-eyuan-offline.html`，2.89 MB | 通过 |

## 2. 计数一致性（脚本核对，非手填）

```
evidence.csv        68 行（sha256 68 唯一，dhash64 68 唯一）
dedup.csv          134 行 = net-new 68 + old-duplicate 66
review.csv         736 行 = included-strict 65 + included-loose 3 + old-duplicate-exact 47
                          + old-duplicate-near 19 + below-threshold 358 + not-selected 244
image-delta 合计     frames 68 / strict 65 / loose 3 / old_duplicate 66
```

- 736 = 候选总数（`candidates_full.csv`），651 为成功下载数；未下载条目同样逐条记录判定。
- image-delta 各片区分项之和 = 68，与 evidence.csv 行数相等；严格 65、宽 3 与 `strict` 列分布一致。

## 3. 去重口径

- 基线：12 个姊妹工作区共 **18,712** 个图像文件，SHA-256 + dHash64（转 L → LANCZOS 9×8 → 横向相邻比较 64 bit）。
- 判重：SHA 精确命中，或 dHash64 汉明距离 ≤ 6。
- 结果：**47 幅 SHA 精确命中 + 19 幅距离 ≤6 = 66 幅**旧库同画面，分布 17 个来源组（S42 15、S34 9、S47 8、S44 6、S03 5、S19 4、S21 4、S35 4、S10 2、S22 2、S09／S12／S23／S36／S37／S39／S40 各 1）。
- 批内重复：S06_23 与 S06_14 同文件重复出现；S09 组为 S10 的 640px 版（dHash 0–5），保留 1080px 版。均已记入 `review.csv` 或 `dedup.csv`。
- 68 幅净新的最近邻旧库距离全部 >6，`dedup.csv` 逐行给出距离与最近邻路径。

## 4. 字段完备性

脚本检查 22 个必填列，空值为 0：

`record_id, township, village, occasion, subject, garment_notes, credit, media, publish_date, page_url, image_url, caption_original, locality_evidence, evidence_grade, strict, publishable, license, sha256, dhash64, width, height, local_path`

- `caption_original` 中 44 行为「原文未给单图说明；正文『…』」——即该页无单图说明时只引正文原句，不补写人物身份。
- `credit` 全部落到具体媒体或「通讯员 X 供图」；无署名的栏目照原页写法记媒体名，不虚构个人作者。
- `village` 中 5 行写「原文未注／行政村原文未注」，未用邻村推断。

## 5. 不推断核验

- 台账全文检索「岁／年龄／婚」，仅 1 处命中：EY13-058 原图注引述正文「今年30岁的张建美，是村里做乳扇的好手」。属**原文引述**，非本方推断，且未写入年龄字段。
- 族属：仅记录原文明确的白族村／白族服饰；同台出现彝族、傈僳等其他民族服饰的画面在 `garment_notes` 注明「勿据图推断族属」。
- 性别／婚况：无任何推断性字段。

## 6. 严格 vs 可发布

- `strict=1` 65 幅；`strict=0` 3 幅（S23_05 作坊工作装、S52_08 集市摊主围裙、S53_07 舞台远景）。
- `publishable=0` 全部 68 幅：来源均为媒体版权页面或平台 UGC，未见 CC／授权声明。`license` 列逐图写明。
- 报告顶部与卡片内均标注「不得再发布」。

## 7. 来源与合规

- 53 个来源页全部为公开可访问页面：县融媒与文旅、州政府与州媒体、云南网／云新闻／新华网／央视地方／中新网、风花雪月网、中国民族宗教网、中国长安网、开屏新闻、文旅头条、环球网、澎湃、腾讯／搜狐转载、携程与哔哩哔哩公开图文。
- 全程**未登录、未使用代理或绕墙工具、未联系任何机构或个人、未向任何平台推送**；仅以普通 UA 抓取公开 HTML 与原图。
- 已知失效：`m.yunnan.cn` 2024 及更早稿件图片域名 404；搜狐／腾讯转载页图片为加密占位；简书反爬返回 0 图。均已在 `handover.md` 记录，未以旧闻或占位图替代。

## 8. 断网双视口验收

方法：报告为单文件，图片以 base64 内嵌（`data:image/jpeg;base64` 共 68 处，`src="http…"` 0 处，`url(` 0 处，无 `<link>`），断网可直接打开。用 iframe 固定宽度承载，规避 Chrome 窗口最小宽度对窄视口的钳制：

| 视口 | 承载方式 | 截图 | 结果 |
|---|---|---|---|
| 1280 | `verify-1280.html`，iframe 1280×1750 | `report/vp-1280.png` | 5 列 KPI、3 列卡片网格、文字与表格不溢出；68 幅缩略图全部渲染 |
| 390 | `verify-390.html`，iframe 390×1750 | `report/vp-390.png` | 单列卡片、KPI 两列、`dt/dd` 改为上下排；无横向溢出，无文字截断 |
| 390（缺口段） | `verify-390-gaps.html`，iframe 390 定位 `#gaps` | `report/vp-390-gaps.png` | 缺口清单、文献表（三列保留）与页脚完整可读 |

渲染命令：

```bash
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CH" --headless=new --disable-gpu --hide-scrollbars --window-size=1320,1760 \
  --screenshot=vp-1280.png "file://$PWD/verify-1280.html"
"$CH" --headless=new --disable-gpu --hide-scrollbars --window-size=520,1760 \
  --screenshot=vp-390.png "file://$PWD/verify-390.html"
```

- 报告 SHA-256 前 12 位：`c90ec68fdabb`（2.89 MB，68 处 base64 内嵌图）。
- 缩略图为 460px 宽 JPEG q72，长边自适应，保持原图比例（`object-fit:contain`），不裁切证据画面。

## 9. 图片位置与仓库卫生

```
git check-ignore -v evidence/cache/.../report/atlas-r13-eyuan-offline.html
→ .gitignore:3:evidence/cache/    （命中，已忽略）
git check-ignore -v evidence/cache/.../originals/S04_02.jpg
→ .gitignore:3:evidence/cache/    （命中，已忽略）
git status --short docs/atlas-collection-r13-eyuan
→ ?? docs/atlas-collection-r13-eyuan/   （仅文档与 CSV 入库）
```

原图、候选 CSV、contact sheet、离线报告、截图全部在 `evidence/cache/atlas-collection-r13-eyuan/` 下，不随仓库发布。

## 10. 复现

```bash
python3 evidence/cache/.../scripts/baseline_index.py   # 旧库 18,712 图哈希基线
python3 evidence/cache/.../scripts/crawl.py            # 按 sources.tsv 抓公开图
python3 evidence/cache/.../scripts/make_ledgers.py     # evidence.csv + dedup.csv
python3 evidence/cache/.../scripts/fix_ledgers.py      # review.csv 全候选 + dedup 复核
python3 evidence/cache/.../scripts/make_docs.py        # image-delta/sources/literature/search-log/README/handover
python3 docs/atlas-collection-r13-eyuan/build_report.py
```

## 11. 保留限制（不视为缺陷）

1. 三营镇、牛街乡（净新）、乔后镇（净新）为 0，原因已在报告与 handover 写明，未用其他乡镇画面顶替。
2. 凤羽老年节日全套（凤凰帽＋银饰）仍缺；现有凤羽老年素材为日常包头装。
3. 邓川本镇日常成套服饰仍缺，仅得作坊与集市劳作装（宽口径）。
4. 走秀台（S16/S17/S18）为舞台化搭配，`garment_notes` 已注明「T 台服饰，非日常」语义，供后续形制判断时降权。
5. 授权均为媒体版权，后续若要发布须逐幅取得许可；本轮不做联系。
