# handover.md —— R21-W1（索引第二版总合并 v6 → v7）交接

## 一句话

v6 的 2456 条**一行未删**，九路增量 **新增 365 行、净新 296 条**，白族可用 **1640 → 1790**、入格 **1586 → 1736**；
**图像层一格没动**（426 格、村 176／镇 131／县州外 114／场地 5 与 v6 完全相同、0 丢失），因为本主 20 帧 `sha256` 全在库内。
`strict`／`publishable`／`ready` 恒 **0**。

## 交付物（`docs/atlas-index-v7-merge/`）

| 文件 | 说明 |
| --- | --- |
| `records-v7.csv` | 2821 行 × 51 列（v6 41 列 ＋ 10 列：`unit_type/unit_level/src_url/source_group/recall_value/recall_note/net_new/count_reason/errata/verify_note`） |
| `counted-rule.md` | 逐类判定口径（全局 6 条 ＋ 9 路细则 ＋ 新单元入格规则） |
| `errata-v7.md` ＋ `errata-applied.csv` ＋ `dims-inventory-v7.csv` | 勘误 3 处 13 行；补丁版可直替换上游 `dims-inventory.csv` |
| `rb-recheck.csv` | 416 条（RB06 344／RB04 33／RB05 30／RB02 9），翻案 0 |
| `county-ethnic-fill.csv` ＋ `.summary.json` | 115 条覆盖 53 个归零县级格，补「白族」0 |
| `coverage-v7.csv` | 72352 格 × 26 列 |
| `locations-v7.csv` | 133 地点 × 25 列 |
| `stats-v7.json` | 全部计数 ＋ `invariants` |
| `v6-v7-diff.csv` | 31 个变动格 ＋ 11 项汇总对账 |
| `verification.md` | 同键、复算、双视口、已知瑕疵 |
| `report/index.html` ＋ `view-1280.png`／`view-390.png` ＋ `offline-qa.json` | 离线单文件报告，overflow 0 |

## 复算顺序（必须按序，后者依赖前者）

```bash
cd docs/atlas-index-v7-merge
python3 build_v7.py        # records-v7 / coverage-v7 / locations-v7
python3 build_stats.py     # stats-v7.json / v6-v7-diff.csv
python3 build_recheck.py   # rb-recheck.csv / county-ethnic-fill.csv
python3 build_errata.py    # errata-applied.csv / dims-inventory-v7.csv
python3 gen_report.py      # report/index.html
python3 shots.py           # 双视口截图 + offline-qa.json（PASS 需 overflow=0）
```
`build_v7.py` 依赖同目录 `adapters.py`；两个脚本都用 `lineterminator='\n'`（CSV 不得出现 CRLF）。
上游带 BOM 的表（mourning `roles/role-dress/text-passages`）一律 `encoding='utf-8-sig'` 读。

## 留给下一轮的四件事

1. **文本层太薄**：150 单元／21 格，填充率仍在 0.45% 量级，不能当覆盖改善来报。
2. **53 个归零县级格仍为 0**：上游未存任何写明白族的题注原文；要动只能靠新一轮采集补原文，不得推村、不得推族。
3. **白族侧带克重实物 0 件、带数值实长 0 条**：`MF01` 撤后归零；银饰全是换算／工艺侧路。
4. **`record_id` 不唯一**（继承 v6 的 11 个），行键用 `row_uid`；若下游要按 id 关联，需先建 id→row_uid 映射。

## 边界（本轮已守）

不采集、不检索外网；不推送、不联系机构、不登录、不绕墙、不买书；上游只读不改；
不新增地点（133 不变）；村籍／族属／性别／婚况／年龄只认原文，无原文记「未注」；数据不倒推。

WORKER_DONE: yes  296  docs/atlas-index-v7-merge
