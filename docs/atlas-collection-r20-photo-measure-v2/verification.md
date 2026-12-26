# 验收记录（verification · v2）

验收日期：2026-12-26。环境：macOS / Bash，Python 3（numpy 2.5.5、Pillow 13.0.0、PyYAML、playwright+Chrome）。

## 1. 复跑一致性

```
python3 tools/screen_pool.py    → ledger rows 18712 / local & unique 11345 / v1 pool 69 / derived 5924 / >=400px 6979 / candidates 2080 / with kw hit 262
python3 tools/build_v2.py       → measures 19  refs 18  photos 18  unmeas 11
python3 tools/build_preview.py  → report/index.html（18 张叠图全部内联）
python3 shoot.py                → 1280: overflow=False  390: overflow=False  → OK: 无横向溢出
```

重复运行 `build_v2.py` 两次，`measurements-v2.csv` 与 `references-v2.csv` 逐字节一致（无随机项、无时间戳）。

## 2. 表结构核对（与 v1 同列）

| 表 | 行数 | 列 | 与 v1 差异 |
|---|---|---|---|
| `measurements-v2.csv` | 19 | 20 列，与 v1 `measurements.csv` 完全同序同义 | 无 |
| `references-v2.csv` | 18 | 11 列，同 v1 | 无 |
| `unmeasurable-v2.csv` | 11 | record_id/branch/file/title/reason/note | v1 为 record_id/reason_code/... 语义相同、列名对齐本轮判读记录 |
| `triangulation-v2.csv` | 7 | 14 列，同 v1 | 无 |

- `mid` 唯一：19/19（N001–N019，不与 v1 的 M001–M026 重号）；
- `ref_id` 唯一：18/18（R-IPD-E2001–R-IPD-E2018、R-ST-E2003）；
- `strict=0`、`publishable=0`：19/19 成立；`evidence_grade` 只有 C（19/19），`ref_grade` 只有 C（18/18）；
- 区间自洽：`lo < hi` 19/19；任何区间半宽 ≥ 5%（`build_v2.py` 内 `MIN_HALF` 强制）；
- 取整：<20 cm 到 0.5、20–50 cm 到 1（本表最大 41 cm，未触及 >50 档）。

## 3. 门槛核对

- **400 px 门槛未放宽**：18 张入池图的 `min(width,height)` 最小值 = **499 px**（`_work/obs.jsonl` 逐张 `Image.open().size` 复核，全部 ≥400）；
- 派生目录（crops/thumbs/preview/qc/...）一律未入池；
- 每张可测照片都有叠图：`proofs/` 文件数 = 18 = 可测照片数，无"无图数字"；
- 每张都记了参照依据：`references-v2.csv` 的 `basis` 列逐条写明参照物、取值来源与端点判读方式；
- `occlusion > 0.4` 不测、俯仰 >30° 不测、主体 <画面高 1/4 不测：本表 18 张遮挡值 0–0.15，未见超限。

## 4. 自检反算（帕宽/瞳距 解剖比）

R-A 定标的 16 条，用"目标像素 / 参照像素"复核解剖合理性（成人头宽约 2.3–2.6 倍 IPD，包帕后 2.3–3.0）：

| mid | 比值 | 判定 |
|---|---|---|
| N001 / N002 / N012 / N013 / N014 / N015 / N017 / N018 / N019 | 2.35–2.78 | 落在区间内 |
| N009 / N010 / N011 / N016 | 2.75–3.50 | 略高，因帕体含后脑外扩层，可接受 |
| N005 | 3.90 | 偏高：剑川硬质帕缘向两侧外撑，已按"中"档处理 |
| N007 | 5.10 | 正常：宾川新娘白帕含羽状流苏层，端点为流苏外缘 |
| N008 | 6.00 | 正常：云龙男装草帽帽檐，帽檐本宽于头部 |
| **N006** | **5.62** | **最大偏离项**：剑川近景，帕体为双层外扩檐；但仍提示 IPD 可能取在内眼角偏内，**下一轮须复核该张眼点**。本轮不移除、不改数，保留原判读并在本表留痕 |

被剔除的 `E2-U08 gyhq-027`（比值 4.4）与上表不同：它的黑帕端点与深色背景相融、端点本身不可判（±8 px），属"端点不可确定"而非"比值偏高"，故判 `ANATOMY_FAIL` 入不可测。

## 5. 双视口验收

| 视口 | scrollWidth | clientWidth | 横向溢出 |
|---|---|---|---|
| 1280×900 | 1280 | 1280 | 无 |
| 390×844 | 390 | 390 | 无 |

截图：`report/view-1280.png`、`report/view-390.png`（全页），`report/crop-view-1280.png`、`report/crop-view-390.png`（首屏）。两视口均目视复核：KPI 卡、漏斗条、四张表、18 张叠图均渲染正常，宽表在 390 下转为横向滚动容器而非挤压换行。

## 6. 口径自查（防"越界"）

- 没有把平铺件当穿戴件：`gys60-005` 等上衣近景只量头帕，未涉及围腰；
- 没有跨支系互推：任何一条的参照与目标都在**同一张照片内部**换算；
- 没有给点值：全部输出为区间；
- 没有把 R-D 当参照：本轮 R-D 合格仍为 **0 条**；
- 没有把展柜器物当 R-B/R-C：筛出 262 张关键词图里的展陈器物照，因与"穿戴在身上的人"不共面，全部未用于定标。

## 7. 已知残余风险

1. 18 张里 16 张靠 R-A，人脸像素跨度 72–200 px，`u_land` 占 1.5%–4.2%，因此 13 条只能到"高"档、6 条"中"档，**没有任何一条能到"可印刷"级别**（这是 v1 就写明的天花板）；
2. 2 条 R-E 定标（E2-003 / E2-008）依赖"滇西农村中老年女性 147–162 cm"先验，属本库自设参数，非引用测量，u_ref=0.05；
3. 县级归属来自专辑 `group` 字段，**村籍未注**；`gy100-*`（大理/洱源合辑）县级不可分，本轮未计入支系覆盖。
