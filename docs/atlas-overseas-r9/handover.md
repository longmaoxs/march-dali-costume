# 第九轮交接（handover）

## 结论一句话

第九轮在不动旧账的前提下补出 **净新 124 幅**（可发布候选 112、待肖像复核 5、仅内部 6、GFDL 不适配 1），
全部经 SHA-256 + dHash 与第八轮 92 幅及全库固定索引（19,175 图 / 14,229 唯一 SHA / 4,585 dHash 组）去重。
本轮的价值集中在三处：YNM/YPM 的**器物级分项**（头饰、腰带、耳饰、手镯、鞋履、织物可分组比对）、
SMVK 的 **Lessing 1933 云南序列**（记录原文可证采集地与年代）、以及 Commons 分类树上第八轮未走的
**未覆盖子分类**（`Clothing in the Yunnan Nationalities Museum`、`Fur clothing of Yunnan people` 等）。

## 目录

```
docs/atlas-overseas-r9/            # 交付：纯文本 + 脚本，可提交
  README.md  handover.md  verification.md  offline-qa.json
  evidence.csv  image-delta.csv  dedup.csv  review.csv  sources.csv
  publishable-candidates.csv
  build_report.py

evidence/cache/atlas-overseas-r9/  # 忽略目录，不提交
  originals/                       # 131 份原件/缩略
  review/                          # 接触表 A/B/C/D/E（人工目检用）
  report/atlas-r9-offline.html     # 单文件离线报告
  report/qa_cdp.py                 # CDP 断网双视口验收脚本
  harvest_commons.py  harvest_commons2.py  select_commons.py  finalize_commons.py
  download_commons.py  dl.sh  dl_list.tsv
  harvest_europeana.py  fetch_eur_records.py  harvest_smvk.py
  harvest_wellcome.py  wellcome_pages.py  wellcome_titles.py  wc_titles.py
  baseline_db.py  baseline_dhash.py  dedup_r9.py  build_datasets.py  build_tables.py
  *.json                           # 中间数据，见下
```

中间 JSON：`baseline.json`、`baseline-dhash.json`、`commons_tree_r9.json`、`commons_meta_r9.json`、
`commons_selected.json`、`commons_final.json`、`commons_downloads_r9.json`、`europeana_r9.json`、
`europeana_records_r9.json`、`smvk_r9.json`、`wellcome_r9.json`、`wellcome_pages_r9.json`、
`wc_range_titles.json`、`dedup_rows_r9.json`、`records_r9.json`（131 条）、`counts_r9.json`。

## 复现顺序

在**工作区根目录**执行（`atlas-overseas-r8/`）：

1. 采集（网络，慢）：`harvest_commons.py` → `select_commons.py` → `finalize_commons.py` → `dl.sh`（前台分批下载）
   → `harvest_europeana.py` → `fetch_eur_records.py` → `harvest_smvk.py` → `wellcome_pages.py` → `harvest_wellcome.py`
2. 建索引与去重（纯本地）：`/usr/bin/python3 baseline_db.py` → `/usr/bin/python3 baseline_dhash.py` → `dedup_r9.py`
3. 出表（纯本地）：`build_datasets.py` → `build_tables.py`
4. 出报告：`/usr/bin/python3 docs/atlas-overseas-r9/build_report.py`
5. 验收：起 Chrome `--remote-debugging-port=9222 --headless=new`，再
   `python3 evidence/cache/atlas-overseas-r9/report/qa_cdp.py "file://<abs>/atlas-r9-offline.html" 1280 900` 与 `390 844`

## 已知坑（都已踩过，别重踩）

- **解释器**：沙箱默认 `python3` **无 PIL**；算 dHash / 嵌图必须用 `/usr/bin/python3`（PIL 11.3.0）。
  做 API 与 CSV 用默认 `python3` 更顺手。混用会直接 `ModuleNotFoundError: PIL`。
- **baseline 脚本路径**：第八轮脚本里 `CACHE = ROOT/SELF/'evidence/cache'/SELF`，移植时必须改成
  `HERE = Path(__file__).resolve().parent; CACHE = HERE`，否则静默写到不存在的路径。
- **Commons 原图 429**：`upload.wikimedia.org` 原图直取被限流，官方提示改用缩略；实测只有 1920 与 1280 可用，
  其余尺寸 400。策略固定为 1920 → 1280 → 原图，间隔 2.2 秒。100 条里 11 条拿到原图，89 条为 `thumb-1920`。
- **`pkill -f` 不可用**（Cannot get process list）：改用 `ps -ef | grep "[名字]" | awk '{print $2}' | xargs -I{} kill -9 {}`。
- **后台长跑会被流断开杀掉（exit 137）**：采集一律**前台分批**，一批 30–50 条最稳。
- **`timeout` 命令 macOS 不存在**：需要时用 `gtimeout` 或 Python 侧的超时。
- **`collections.smvk.se` 对象页是 JS 渲染**，curl 取回 0 字节；字段一律以 Europeana 记录为准。
- **`setBlockedURLs(["*"])` 会连 `data:` URI 一起拦**，导致图片全不解码；断网验收要只拦 http/https/ws/wss 并开
  `Network.emulateNetworkConditions(offline=true)`。
- **Chrome headless 最小窗口宽度约 500px**，`--window-size=390` 会得到 `innerWidth=500`；390 档必须走 CDP
  `Emulation.setDeviceMetricsOverride`，不能靠命令行窗口尺寸。
- **ethnic 正则要词边界**：早期用 `'Bai '`（带尾空格）漏掉 `Yunnan, Bai.jpg` 与 `Bai child carrier`，
  已改 `\bBai\b`，改后记得重建 `build_datasets.py` 与 `build_tables.py`。

## 下一步建议（按用户既定工序：先证据 → 再形制 → 形制定了才画）

1. **先补身份，不动图**：`is_bai=待核` 的 61 条需要逐条核馆藏标签与采集记录（YNM 未标器物 33、SMVK Lessing 序列 26、
   图册页 2）。SMVK 可用 `H. 3714-3847 insamlade av professor Ferdinand Lessing 1933 i Yunnan och Indochina` 作为
   序列级证据；`1986.16` 序列只写 “China”，**不得**据此宣称云南。
2. **肖像口径**：`review.csv` 里 5 条现代人像（Bai 3 节庆群像、Bai Women 三名女性、Dali 2007 182 舞台表演、
   Xizhou Town 三女一童、Yunnan, Bai 老人+儿童）需先定「是否用、如何用、是否需打码/裁切」，未定前不计入可发布。
3. **InC 6 条白族绣鞋**（EFHA）保留在 `research_only`，只作形制比对；若将来要用，须单独取得授权，本轮不发起任何请求。
4. **形制未定前不画图**：绘图任务书可先写、可留档，但不开始绘制（用户已明确此工序，2026-12-24）。
5. **入口尚缺**：Smithsonian OA、Flickr Commons、Internet Archive、Gallica、LoC、British Museum、Harvard IIIF 等
   在本机网络下均 403 或超时；若后续网络条件变化可重试，但不要在本轮基础上重复试探同一端点。
