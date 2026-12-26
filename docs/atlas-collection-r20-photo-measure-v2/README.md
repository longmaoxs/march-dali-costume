# atlas-collection-r20-photo-measure-v2（照片比例测量 · 扩容轮）

**一句话**：方法一个字没改，只把样本池从 v1 的 89 张可判读扩到全库 11345 张唯一图里去捞；结果捞出 **18 张可测 / 19 条测量 / 11 条不可测**，并说明为什么到不了 40 张 / 70 条。

- 方法母本（不改）：[`../atlas-collection-r20-photo-measure/method.md`](../atlas-collection-r20-photo-measure/method.md)
- 本轮只做一件事：**扩样本**。六类参照物、五个可测部位、误差五分量、区间不给点值、五条硬规矩全部沿用。
- `strict = 0`、`publishable = 0` 全程保持；只用 `evidence_grade`（本轮全部 C）。
- 只到县（专辑 `group` 字段），**村籍未注**的不进村，不作支系内形制推断。
- 不推送、不联系机构、不登录、不绕墙。

## 交付物

| 文件 | 内容 |
|---|---|
| `measurements-v2.csv` | 19 条测量（18 张照片），含参照、像素、比例尺、区间、误差、档位 |
| `references-v2.csv` | 18 条参照（R-A 瞳距 16 / R-E 身高 2），每条带 u_ref 与依据 |
| `unmeasurable-v2.csv` | 11 条不可测，逐条写理由码（沿用 v1 13 类 + 新增 `NO_TARGET_V2`） |
| `triangulation-v2.csv` | 7 组三方对照：一致 1 / 矛盾 1 / 无法比对 5 |
| `pool-selection.md` | 进池判据（照抄 v1）+ 机器筛漏斗 + 判读结果 + 达成度 |
| `landmarks-v2.yaml` | 唯一人工输入（每张照片的参照与目标端点像素坐标），改这里重跑即得新表 |
| `proofs/E2-0xx.jpg` | 18 张叠图（绿=参照、青=目标、红点=端点） |
| `report/index.html` | 离线单页报告（漏斗 + 四张表 + 全部叠图） |
| `report/view-1280.png` / `view-390.png` | 双视口全页截图；`crop-view-*.png` 首屏 |
| `verification.md` | 验收记录（复跑、双视口、反算自检、口径核对） |
| `handover.md` | 交接（含 `WORKER_DONE` 行） |

## 复现

```sh
cd docs/atlas-collection-r20-photo-measure-v2
python3 tools/screen_pool.py     # 全库初筛 → _work/pool-all.csv / pool-candidates.csv
python3 tools/autoprobe.py      # 肤色探针 → _work/pool-probed.csv
python3 tools/build_v2.py       # 读 _work/obs.jsonl → 两张主表 + landmarks-v2.yaml + proofs/
python3 tools/build_preview.py  # → report/index.html
python3 shoot.py                # 1280 / 390 双视口截图与横向溢出检测
```

`_work/obs.jsonl`（逐张判读记录）与 `_work/unmeas.jsonl`（不可测理由）是人工输入的原始落盘；`build_v2.py` 只做算术与画线，不含任何人工插值。

## 结论边界

1. 本表**不是尺寸**，是尺寸区间；低档数字只能说明量级。
2. 不产出"形制已定"，不产出可印刷的绝对尺寸，不做跨支系排名。
3. 与文本/实物对照时只标一致／矛盾／无法比对；矛盾项不修正、不外推（见 `triangulation-v2.csv` T2-03）。
