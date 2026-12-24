# 核验记录（docs/atlas-museum-numbers）

2026-12-24 CST。全部核验在本机完成；未推送、未改旧账；图片只落在 Git 忽略目录 `evidence/cache/atlas-museum-numbers/`，`docs/atlas-museum-numbers/` 仅安全文本。

## 1. 数据表完整性

| 文件 | 行数 | 列数 | 校验 |
| --- | ---: | ---: | --- |
| `museum-index.csv` | 29 | 16 | 列对齐；`record_id` 唯一 29；`record_type`：target 9、media_variant 4、series_entry 4、column_caption 3、tour_label 9；`accession_no` 空 29/29 |
| `exhibitions.csv` | 14 | 14 | 列对齐；`exhibition_id` 唯一 14；有双日期的行 `start_date ≤ end_date` 全部成立，无逆序 |
| `sources.csv` | 33 | 13 | 列对齐；`source_id` 唯一 33（S01–S33 连续）；全部为公开、无需登录来源 |
| `review.csv` | 39 | 9 | 列对齐；`check_id` 唯一；判定 pass 11、partial 6、fail 2、pending 20 |

- 目标口径：云南省博物馆 7、大理州博物馆 28、云南民族博物馆 1、桂林博物馆 1，合计 37；`record_type=target` 的逐条记录为 9（省博 7 + 凤凰帽 1 + 桂林 1），大理 28 套因公开来源无逐套清单而未生成占位行（见 `review.csv` 的 `RV-DZB-28-01`，判定 fail）。
- 引用完整性：`museum-index.csv` 与 `exhibitions.csv` 的 `source_ids` 逐个拆分后全部命中 `sources.csv`，**缺失 0**。
- 重复：`record_id` 重复 0；`source_id` 重复 0。

## 2. 编号诚实性检查（本任务核心）

| 检查 | 方法 | 结果 |
| --- | --- | --- |
| 是否有任何编号被填入 | `accession_no` 全列判空 | **29/29 为空**，无一条“看着像编号”的字符串 |
| 是否出现 18 位普查登记号 | 正则 `\b\d{18}\b` 扫描四表 | 0 命中 |
| 是否出现“5301…”式机构前缀拼写 | 正则 `5301\d*` 扫描四表 | 1 命中，位于 `review.csv` 的 `RV-GLB-01` 说明文字“无‘5301…’式拼写”本身；数据列 0 命中 |
| 是否据外观/形制补名 | 人工复核 `record_type` 与 `notes` | 未新增凭图像命名的条目；图像只用于读取图内既有标签 |
| 同名是否被当作同件 | 检索 `notes` 中的“未核同件” | 省博 2 组、大理—桂林 1 组均显式标“未核同件” |

说明：`YNM-2020-03`、`YNM-2020-07` 的展签名标 P 级，原因是 2026-12-24 复核时云南网正文只剩 5 条图注；未把旧存档记忆写成“已可核”。

## 3. 来源与日期核对

- 馆方公开页面字段核对：云南省博物馆（名称/年代/介绍，规格写在介绍正文）、云南民族博物馆（名称/族属·产地/材质/描述）、大理州博物馆（8 个材质门类，无服饰专类、无公开藏品页）、桂林博物馆（新闻 + 线上展厅图内标签），**这些页面均无“藏品号/总登记号”字段**。
- 展期核对：EX-01（2020-06-13–08-16）、EX-02（2017-08-01 开幕，闭展日未载）、EX-03（2019-03-06–04-16）、EX-04（2021-04-22–05-24）、EX-06（2022-03-24–05-24）、EX-09（2023-11-01–12-26）、EX-10（2024-02-06–03-31）、EX-11（2025-05-18–08-17）、EX-12（2025-08-22–11-24）均有来源原文；EX-05/07/08/13/14 仅有报道日或“近日”，`start_date` 留空，未用推算日期。
- 件数口径未合并：24 / 26 / 28 / 30 / 60 余 / 71 / 80 / 81 / 200 余分别按展次记录，未强行归并为“28 套总目”。

## 4. 报告与哈希

- 报告：`evidence/cache/atlas-museum-numbers/report/atlas-museum-numbers-report.html`，**47,139 字节**，SHA-256 `1ade0cc30fc0d50a4aa0ae54ae34bb45e8cea421b6313362f6769d3f07fe6f86`。
- 报告构成：9 张表（逐馆结论、7 支、28 套、凤凰帽、桂林、展次、来源、复核、哈希）；无图片、无外部样式/脚本、无可点击外链（URL 仅作文本展示）。
- 安全文本 SHA-256：

```text
museum-index.csv   9447aed845a9f6469e751377c2de64ce44c16221baf85a6177ffbc789e2ac78e
exhibitions.csv    f42caa74f21576becc96586ae0e09e8e1ea76778edf946b7f08c8fa745948e81
sources.csv        b8a64620f0b32fd4b3c3996e20f9bf4193e1144329d8ef3a2fcd3b309dcf9398
review.csv         656f48ad7cb3366e46f7a00355a25c4b45853bb7f751838c74a85cdb3fcbc5a0
build_report.py    86dcb49fe89f2d94b48822a6f5e56a66e68e994c529d42979fbd9328761e70fc
```

## 5. 断网双视口验收

- 脚本：`evidence/cache/atlas-museum-numbers/verify_offline.js`（复制报告到空目录，Chrome CDP 设 `offline:true` 与 `Network.setCacheDisabled{true}`，在 1280 与 390 视口各跑一遍）。
- 命令：

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-archive-r8
cat evidence/cache/atlas-museum-numbers/verify_offline.js | ego-browser nodejs
```

- 回执（`evidence/cache/atlas-museum-numbers/report/offline-qa.json`，任务 `馆藏编号核查离线验收 offline-amQFdM`）：

```json
{
  "task": "馆藏编号核查离线验收 offline-amQFdM",
  "checks": [
    {"onLine": false, "images": 0, "embedded": 0, "decoded": 0, "externalLinks": 0, "externalResources": 0, "tables": 9, "textLength": 14487, "viewport": 1280, "width": 1280},
    {"onLine": false, "images": 0, "embedded": 0, "decoded": 0, "externalLinks": 0, "externalResources": 0, "tables": 9, "textLength": 14487, "viewport": 390, "width": 390}
  ]
}
```

- 结论：1280/390 两视口均 `navigator.onLine=false`；图片 0（报告本就不放图）；外部链接 0、外部资源请求 0；`document.documentElement.scrollWidth` 与 `innerWidth` 相等（1280=1280、390=390），无横向溢出。表格在窄屏内自身横向滚动，页面不溢出。

## 6. 图片与边界

- 忽略目录内共 14 个图片文件（云南网 2020 展品图 4 张、桂林线上展厅图 10 张），仅用于读取图内标签；**未嵌入报告、未推送、未进入 `docs/`**。
- 全程未登录任何平台，未使用需要账号的数据库；国家文物局“全国馆藏文物数据库”的接口需页面签名参数，未作为可核来源使用，也未用猜测参数绕过。

## 7. 与旧账的关系

- 未修改 `docs/atlas-collection-archive/`、`docs/atlas-bookplates/` 等既有目录的任何文件；仅在 `docs/atlas-museum-numbers/` 新增 7 个文件：6 个安全文本（README、4 张 CSV、verification）与 1 个生成脚本 `build_report.py`。
- 图录书影只引用既有公开书影信息（S31），未复制旧账图片。
