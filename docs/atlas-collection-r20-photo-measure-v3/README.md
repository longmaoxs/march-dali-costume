# R20 照片比例测量 v3 · 82 张候选穷尽轮

对 `atlas-collection` 全库照片做"以图内已知物定标"的比例测量，第三轮。
本轮只做一件事：把 v2 留下的 **IPD ≥ 50 px 的 82 张候选**逐张判读完，回答一个问题——
**这条路还有多少产能？**

**结论：82 张里只有 6 张过得了三关（可测率 7.3%），其中 1 张是 v2 已测过的同一张图，
净新 5 张 / 9 条。此方法在本库已到底，后续不再开扩容。**

## 一、结论摘要

| 项 | 数 | 说明 |
|---|---|---|
| 逐张判读 | **82** | v2 `pool-probed.csv` 中 `ipd_est ≥ 50 px` 全部 |
| 过三关可测 | **6** | 宾川 1 / 剑川 1 / 未注 4；其中 E3-001 是 v2 的 E2-006 同图复测 |
| 净新可测 | **5** | 扣除 E3-001 后：E3-002/003/004/005/006 |
| 测量条 | **10**（净新 9） | 头帕宽度 6、围腰高度 2、裤脚宽 2；无袖长、无背被 |
| 不可测（写理由） | **76** | 8 类理由码，新增 3 类（见 `pool-selection-v3.md`） |
| 参照 | **6** | 全部 R-A 瞳距（6.0–6.5 cm，u_ref 0.05） |
| 三方对照 | **5 组** | 无法比对 4 / 矛盾 1（跨县，不并入鹤庆结论） |
| strict / publishable | **0 / 0** | 全部 `evidence_grade = C` |

**本轮的硬发现：`IPD ≥ 50 px` 这一级筛选的精度极低。** 82 张里约 45 张根本不是可测人像——
书页/画册/报纸翻拍 14、白描图册与古籍版画 16、无人物（景物/食物/器物/猫/建筑）15。
v2 的 `autoprobe.py` 把大量肤色相近区域（书页底色、木墙、食物、织物）判成了脸，`ipd_est` 对这些图不可信。
这条经验应回写到探针工具的备注里，避免下一轮再按 `ipd_est` 排序浪费时间。

**第二个发现（复现性）**：本轮有 1 张（`gyshang-024`）与 v2 的 E2-006 是同一张图，两轮读数差 4 cm（25–30 vs 29–34，≈15%）。
原因不是误差模型，而是"头帕最宽层取哪一行"与"软质羽状流苏算不算"的口径分歧。
差值已登记进 `triangulation-v3.csv` 的 T3-02，并写入 `verification.md` §7：**下一步若继续用头帕宽度，
必须先把"最宽层"的取法写成可复算规则，否则同一张图两轮可以差 15%。**

## 二、文件

| 文件 | 内容 |
|---|---|
| `measurements-v3.csv` | 10 条测量（P001–P010），字段与 v2 完全同序 |
| `references-v3.csv` | 6 条参照（R-IPD-E3001…E3006，全 R-A） |
| `unmeasurable-v3.csv` | 76 条不可测，逐条带理由码与说明 |
| `triangulation-v3.csv` | 5 组三方对照（T3-01…T3-05） |
| `proofs/E3-001…006.jpg` | 6 张叠图（绿=参照线、青=目标线、红圈=端点） |
| `report/index.html` | 离线单页报告（含漏斗、三关表、四张表、叠图） |
| `report/view-1280.png`、`view-390.png`、`crop-view-*.png` | 双视口验收截图 |
| `pool-selection-v3.md` | 进池判据、三关判读顺序、理由码定义 |
| `verification.md` | 验收记录（复跑、门槛、自检反算、残余风险） |
| `handover.md` | 交接（净新、达成度、剩余产能、复用指引） |
| `landmarks-v3.yaml` | 人工输入的机器可读版本（端点坐标、u 分量、姿态） |
| `_work/obs.jsonl` | 6 张的端点像素坐标（唯一人工输入） |
| `_work/unmeas.jsonl` | 76 张的判定（cid/理由码/说明） |
| `_work/pool-82.csv` | 82 张候选锁定表（含 sha256、尺寸、支系、图注） |
| `tools/` | `select82 / facesheets / zoom / grid / pupil / build_v3 / build_preview_v3` + v2 的工具 |
| `shoot.py` | 双视口截图与横向溢出检测 |

## 三、怎么复算

```bash
cd docs/atlas-collection-r20-photo-measure-v3
python3 tools/select82.py          # 从 v2 pool-probed.csv 重新锁定 82 行（确定性）
python3 tools/build_v3.py          # 读 _work/obs.jsonl + _work/unmeas.jsonl → 四表 + proofs
python3 tools/build_preview_v3.py  # 生成 report/index.html
python3 shoot.py                   # 1280 / 390 双视口截图 + 溢出检测
```

`build_v3.py` 无随机项、无时间戳，连跑两次输出逐字节一致。

## 四、边界

① 方法与 v1/v2 完全一致：六类参照、同图内换算、只给区间不给点值、400 px 门槛未放宽、五部位判读定义照抄；
② 全部 `evidence_grade = C`（来源为公开图集，无机构授权），`strict = 0`、`publishable = 0`，仅供内部形制研究参考，不得直接引用为尺寸结论；
③ 支系只到县，村籍未注的一律标"未注"，不据本表推断村籍差异；
④ 不推送、不联系机构、不登录、不绕墙；
⑤ 矛盾项不修正、不外推，原样并列（见 `triangulation-v3.csv` 的 T3-03 / T3-04）；
⑥ 只计净新：与 v1 的 M001–M026、v2 的 N001–N019 无重号、无重图（按 basename + dhash≤6 复核）。
